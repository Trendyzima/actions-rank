#!/usr/bin/env python3
"""Read-only verifier for one node in the canonical Testagram fusion mesh."""
from __future__ import annotations

import argparse
import json
import os
import re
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
    if len(nodes) != 9 or len(by_id) != 9:
        errors.append("Canonical registry must contain exactly nine unique repository nodes.")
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
        errors.append("Event producer allow-list must match the exact nine registered node IDs.")
    if any(name in properties for name in ("token", "secret", "private_content", "oauth_grant", "cookie")):
        errors.append("Event schema must not define secret or private-content payload fields.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--node-id", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--caller-repository", required=True)
    parser.add_argument("--source-commit", required=True)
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
    summary = [
        "## Testagram fusion mesh node verification",
        f"- Node: `{args.node_id}`",
        f"- Repository: `{args.repository}`",
        f"- Source commit: `{args.source_commit}`",
        f"- Result: **{'FAIL' if errors else 'PASS'}**",
    ]
    if errors:
        summary.extend(f"- Error: {error}" for error in errors)
    else:
        summary.append("- Canonical nine-node graph, communication edges and closed event schema are valid.")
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
    print(summary_text)
    if errors:
        raise SystemExit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
