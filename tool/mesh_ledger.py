#!/usr/bin/env python3
"""Secret-minimized Testagram immutable event ledger and receiver receipts."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def create_event(args):
    registry, schema = load(args.registry), load(args.schema)
    require(len(registry.get("nodes", [])) == 9, "Registry must contain exactly nine nodes.")
    ids = {n["id"] for n in registry["nodes"]}
    repos = {n["repository"] for n in registry["nodes"]}
    require(len(ids) == len(repos) == 9, "Registry node and repository identities must be unique.")
    require(set(schema["properties"]["producer"]["enum"]) == ids, "Event producer allow-list differs from registry.")
    require(registry.get("status") == "active" or args.controlled_test,
            "Runtime transport is inactive; only an explicit controlled test event may be published.")
    require(args.event_type in schema["properties"]["event_type"]["enum"], "Event type is not allow-listed.")
    require(re.fullmatch(r"[a-f0-9]{40}", args.source_commit), "Source commit must be a full immutable SHA.")
    require(re.fullmatch(r"[A-Za-z0-9._:-]{16,128}", args.correlation_id), "Invalid correlation ID.")
    event = {
        "schema_version": 1,
        "event_id": str(uuid.uuid4()),
        "event_type": args.event_type,
        "producer": "actions-rank",
        "source_commit": args.source_commit,
        "contract_version": "v1",
        "occurred_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "correlation_id": args.correlation_id,
    }
    Path(args.output).write_text(json.dumps(event, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(event["event_id"])

def make_ack(args):
    event, schema, ack_schema = load(args.event), load(args.schema), load(args.ack_schema)
    require(set(event) <= set(schema["properties"]), "Event contains unknown fields.")
    require(set(schema["required"]) <= set(event), "Event is missing required fields.")
    require(event.get("schema_version") == 1, "Unsupported event schema.")
    require(event.get("event_type") in schema["properties"]["event_type"]["enum"], "Unknown event type.")
    require(event.get("producer") in schema["properties"]["producer"]["enum"], "Unknown producer.")
    require(re.fullmatch(r"[a-f0-9]{40}", str(event.get("source_commit", ""))), "Invalid source commit.")
    require(str(uuid.UUID(event["event_id"])) == event["event_id"], "Event ID is not canonical UUID.")
    digest = hashlib.sha256(canonical(event)).hexdigest()
    node_map = {n["id"]: n["repository"] for n in load(args.registry)["nodes"]}
    require(node_map.get(args.node_id) == args.repository, "Receiver identity does not match canonical registry.")
    require(args.receiver_commit and re.fullmatch(r"[a-f0-9]{40}", args.receiver_commit), "Invalid receiver commit.")
    require(re.fullmatch(r"[a-f0-9]{40}", args.verifier_commit), "Invalid verifier commit.")
    ack = {
        "schema_version": 1,
        "event_id": event["event_id"],
        "event_digest": digest,
        "node_id": args.node_id,
        "repository": args.repository,
        "ack_status": "accepted",
        "received_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source_commit": event["source_commit"],
        "receiver_commit": args.receiver_commit,
        "verifier_commit": args.verifier_commit,
        "correlation_id": event["correlation_id"],
    }
    props = ack_schema["properties"]
    require(ack["node_id"] in props["node_id"]["enum"], "Node not allowed by acknowledgment schema.")
    require(ack["repository"] in props["repository"]["enum"], "Repository not allowed by acknowledgment schema.")
    Path(args.output).write_text(json.dumps(ack, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"event_id": ack["event_id"], "event_digest": digest, "node_id": args.node_id}))

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create-event")
    for name in ("registry", "schema", "source-commit", "correlation-id", "event-type", "output"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--controlled-test", action="store_true")
    c.set_defaults(func=create_event)
    a = sub.add_parser("make-ack")
    for name in ("event", "schema", "ack-schema", "registry", "node-id", "repository", "receiver-commit", "verifier-commit", "output"):
        a.add_argument("--" + name, required=True)
    a.set_defaults(func=make_ack)
    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
