#!/usr/bin/env python3
"""Build a metadata-only, direct-edge repository_dispatch envelope."""
from __future__ import annotations

import argparse
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def build_event(
    registry: dict[str, Any],
    schema: dict[str, Any],
    *,
    producer: str,
    source_commit: str,
    event_type: str,
    contract_version: str,
    correlation_id: str,
) -> tuple[dict[str, Any], list[str]]:
    if registry.get("status") != "active":
        raise ValueError("Mesh registry is not active; event publication is blocked.")
    properties = schema.get("properties", {})
    producer_ids = set(properties.get("producer", {}).get("enum", []))
    if producer not in producer_ids:
        raise ValueError("Producer is not registered in the pinned event schema.")
    if event_type not in properties.get("event_type", {}).get("enum", []):
        raise ValueError("Event type is not allowed by the pinned event schema.")
    if not re.fullmatch(r"[a-f0-9]{40}", source_commit):
        raise ValueError("Source commit must be a full immutable 40-character Git SHA.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", contract_version):
        raise ValueError("Contract version is invalid.")
    if not re.fullmatch(r"[A-Za-z0-9._:-]{16,128}", correlation_id):
        raise ValueError("Correlation ID is invalid.")

    nodes = {node["id"]: node["repository"] for node in registry.get("nodes", [])}
    if set(nodes) != producer_ids or len(nodes) != 10:
        raise ValueError("Registry nodes do not match the exact ten-node event producer allow-list.")
    recipients = sorted({
        nodes[edge["to"]]
        for edge in registry.get("edges", [])
        if edge.get("from") == producer and edge.get("to") in nodes and edge.get("to") != producer
    })
    if not recipients:
        raise ValueError("Producer has no direct recipients in the canonical communication graph.")

    event = {
        "schema_version": 1,
        "event_id": str(uuid.uuid4()),
        "event_type": event_type,
        "producer": producer,
        "source_commit": source_commit,
        "contract_version": contract_version,
        "occurred_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "correlation_id": correlation_id,
    }
    return event, recipients


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", required=True)
    parser.add_argument("--schema", required=True)
    parser.add_argument("--producer", required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--event-type", required=True)
    parser.add_argument("--contract-version", required=True)
    parser.add_argument("--correlation-id", required=True)
    parser.add_argument("--event-output", required=True)
    parser.add_argument("--targets-output", required=True)
    args = parser.parse_args()

    registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
    event, recipients = build_event(
        registry,
        schema,
        producer=args.producer,
        source_commit=args.source_commit,
        event_type=args.event_type,
        contract_version=args.contract_version,
        correlation_id=args.correlation_id,
    )
    Path(args.event_output).write_text(json.dumps(event, separators=(",", ":")) + "\n", encoding="utf-8")
    Path(args.targets_output).write_text("\n".join(recipients) + "\n", encoding="utf-8")
    print(f"Built event {event['event_id']} for {len(recipients)} direct recipients.")
    for recipient in recipients:
        print(f"- {recipient}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
