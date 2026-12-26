#!/usr/bin/env python3
"""Read-only verifier for Testagram mesh membership and repository events."""
from __future__ import annotations

import argparse
import json
import os
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


def validate(
    registry: dict[str, Any],
    schema: dict[str, Any],
    *,
    node_id: str,
    repository: str,
    caller_repository: str,
    source_commit: str,
) -> list[str]:
    errors: list[str] = []
    nodes = registry.get("nodes", [])
    by_id = {node.get("id"): node for node in nodes if isinstance(node, dict)}
    if len(nodes) != 10 or len(by_id) != 10:
        errors.append("Canonical registry must contain exactly ten unique integration nodes.")
    node = by_id.get(node_id)
    if not node:
        errors.append(f"Unknown fusion mesh node: {node_id}")
    elif node.get("repository") != repository:
        errors.append(f"Node {node_id} is registered as {node.get('repository')}, not {repository}.")
    if caller_repository != repository:
        errors.append(f"Workflow caller {caller_repository} does not match declared repository {repository}.")
    if not re.fullmatch(r"[a-f0-9]{40}", source_commit):
        errors.append("Source commit must be a full immutable 40-character Git SHA.")

    ids = set(by_id)
    edges = registry.get("edges", [])
    connected: set[str] = set()
    adjacency: dict[str, set[str]] = {node_id: set() for node_id in ids}
    for edge in edges:
        if not isinstance(edge, dict):
            errors.append("Every communication edge must be an object.")
            continue
        source, target = edge.get("from"), edge.get("to")
        if source not in ids or target not in ids or source == target:
            errors.append(f"Invalid mesh edge: {source!r} -> {target!r}.")
        else:
            connected.update((source, target))
            adjacency[source].add(target)
        if not edge.get("channel"):
            errors.append(f"Mesh edge {source!r} -> {target!r} has no channel.")
    if connected != ids:
        errors.append("Every registered node must participate in at least one communication edge.")
    for origin in ids:
        reached: set[str] = set()
        pending = [origin]
        while pending:
            current = pending.pop()
            if current in reached:
                continue
            reached.add(current)
            pending.extend(adjacency.get(current, set()) - reached)
        if reached != ids:
            errors.append(
                f"Directed mesh is not strongly connected from {origin}; "
                "every node must be able to reach every other node."
            )
            break

    main = by_id.get("main", {})
    if main.get("role") != "sole-product-runtime-and-production-state-authority":
        errors.append("Main must remain the sole production runtime and state authority.")

    if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
        errors.append("Repository event schema must be a closed JSON object.")
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))
    for field in ("schema_version", "event_id", "event_type", "producer", "source_commit", "contract_version", "occurred_at", "correlation_id"):
        if field not in required or field not in properties:
            errors.append(f"Event schema is missing required field {field}.")
    if properties.get("source_commit", {}).get("pattern") != "^[a-f0-9]{40}$":
        errors.append("Event source_commit must require a full immutable Git SHA.")
    producer_ids = set(properties.get("producer", {}).get("enum", []))
    if producer_ids != ids:
        errors.append("Event producer allow-list must match the exact ten registered integration node IDs.")
    if any(name in properties for name in ("token", "secret", "private_content", "oauth_grant", "cookie")):
        errors.append("Event schema must not define secret or private-content payload fields.")
    return errors


def validate_event(schema: dict[str, Any], payload: dict[str, Any], dispatch_action: str) -> list[str]:
    """Validate an untrusted repository_dispatch envelope against the pinned schema."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["Repository dispatch client_payload must be a JSON object."]
    properties = schema.get("properties", {})
    allowed = set(properties)
    required = set(schema.get("required", []))
    unknown = set(payload) - allowed
    missing = required - set(payload)
    if unknown:
        errors.append("Event contains fields not allowed by the closed schema: " + ", ".join(sorted(unknown)))
    if missing:
        errors.append("Event is missing required fields: " + ", ".join(sorted(missing)))
    if unknown or missing:
        return errors

    if payload.get("schema_version") != 1:
        errors.append("Event schema_version must equal 1.")
    event_id = payload.get("event_id")
    try:
        parsed_id = uuid.UUID(str(event_id))
        if str(parsed_id) != str(event_id).lower():
            errors.append("Event event_id must be a canonical UUID.")
    except (ValueError, TypeError, AttributeError):
        errors.append("Event event_id must be a valid UUID.")

    event_type = payload.get("event_type")
    event_types = properties.get("event_type", {}).get("enum", [])
    if event_type not in event_types:
        errors.append("Event event_type is not allow-listed by the pinned schema.")
    if dispatch_action and event_type != dispatch_action:
        errors.append("repository_dispatch action does not match client_payload.event_type.")
    if not dispatch_action:
        errors.append("A repository dispatch must include its GitHub event action.")

    producer = payload.get("producer")
    if producer not in properties.get("producer", {}).get("enum", []):
        errors.append("Event producer is not one of the ten registered mesh nodes.")
    source_commit = payload.get("source_commit")
    if not isinstance(source_commit, str) or not re.fullmatch(r"[a-f0-9]{40}", source_commit):
        errors.append("Event source_commit must be a full immutable 40-character Git SHA.")

    contract_version = payload.get("contract_version")
    if (
        not isinstance(contract_version, str)
        or not 1 <= len(contract_version) <= 64
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", contract_version)
    ):
        errors.append("Event contract_version is invalid.")

    occurred_at = payload.get("occurred_at")
    occurred_at_max = int(properties.get("occurred_at", {}).get("maxLength", 128))
    if not isinstance(occurred_at, str) or len(occurred_at) > occurred_at_max:
        errors.append("Event occurred_at must be a bounded ISO-8601 date-time string.")
    else:
        try:
            parsed_time = datetime.fromisoformat(occurred_at.replace("Z", "+00:00"))
            if parsed_time.tzinfo is None:
                errors.append("Event occurred_at must include a timezone.")
        except ValueError:
            errors.append("Event occurred_at must be a valid ISO-8601 date-time string.")

    correlation_id = payload.get("correlation_id")
    if (
        not isinstance(correlation_id, str)
        or not 16 <= len(correlation_id) <= 128
        or not re.fullmatch(r"[A-Za-z0-9._:-]+", correlation_id)
    ):
        errors.append("Event correlation_id is invalid.")

    payload_ref = payload.get("payload_ref")
    payload_ref_schema = properties.get("payload_ref", {})
    if payload_ref is not None:
        if not isinstance(payload_ref, str) or len(payload_ref) > int(payload_ref_schema.get("maxLength", 2048)):
            errors.append("Optional event payload_ref exceeds the canonical schema length or is not a string.")
        else:
            payload_ref_pattern = payload_ref_schema.get("pattern")
            if payload_ref_pattern and not re.fullmatch(payload_ref_pattern, payload_ref):
                errors.append("Optional event payload_ref must be an opaque Blueski metadata reference, never a URL or media locator.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--node-id", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--caller-repository", required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--event-payload", default="{}")
    parser.add_argument("--dispatch-action", default="")
    parser.add_argument("--registry", default="api-contracts/contracts/registry/repository-fusion-mesh-v1.json")
    parser.add_argument("--schema", default="api-contracts/contracts/schemas/repository-event-v1.schema.json")
    args = parser.parse_args()

    registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    errors = validate(
        registry,
        schema,
        node_id=args.node_id,
        repository=args.repository,
        caller_repository=args.caller_repository,
        source_commit=args.source_commit,
    )
    event_payload = json.loads(args.event_payload)
    event_received = bool(args.dispatch_action or event_payload != {})
    if event_received:
        errors.extend(validate_event(schema, event_payload, args.dispatch_action))

    summary = [
        "## Testagram fusion mesh node verification",
        f"- Node: `{args.node_id}`",
        f"- Repository: `{args.repository}`",
        f"- Source commit: `{args.source_commit}`",
        f"- Event received: **{'yes' if event_received else 'no (push/PR/scheduled conformance)'}**",
    ]
    if event_received and isinstance(event_payload, dict):
        summary.append(f"- Event ID: `{event_payload.get('event_id', 'invalid')}`")
        summary.append(f"- Event type: `{event_payload.get('event_type', 'invalid')}`")
        summary.append(f"- Producer: `{event_payload.get('producer', 'invalid')}`")
    summary.append(f"- Result: **{'FAIL' if errors else 'PASS'}**")
    if errors:
        summary.extend(f"- Error: {error}" for error in errors)
    else:
        summary.append("- Canonical ten-node graph, immutable source and closed event contract are valid.")
    summary_text = "\n".join(summary) + "\n"
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(summary_text)
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as handle:
            handle.write(f"node_id={args.node_id}\n")
            handle.write(f"source_commit={args.source_commit}\n")
            handle.write(f"mesh_status={'fail' if errors else 'pass'}\n")
            if event_received and isinstance(event_payload, dict):
                handle.write(f"event_id={event_payload.get('event_id', '')}\n")
    print(summary_text)
    if errors:
        raise SystemExit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
