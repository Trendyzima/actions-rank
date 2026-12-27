#!/usr/bin/env python3
"""Secret-minimized Testagram immutable event ledger and receiver receipts."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import uuid
import shutil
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
    require(len(registry.get("nodes", [])) == 10, "Registry must contain exactly ten integration nodes.")
    ids = {n["id"] for n in registry["nodes"]}
    repos = {n["repository"] for n in registry["nodes"]}
    require(len(ids) == len(repos) == 10, "Registry node and repository identities must be unique across ten integration nodes.")
    require(set(schema["properties"]["producer"]["enum"]) == ids, "Event producer allow-list differs from registry.")
    require(registry.get("status") == "active" or args.controlled_test,
            "Runtime transport is inactive; only an explicit controlled test event may be published.")
    require(args.event_type in schema["properties"]["event_type"]["enum"], "Event type is not allow-listed.")
    require(re.fullmatch(r"[a-f0-9]{40}", args.source_commit), "Source commit must be a full immutable SHA.")
    require(re.fullmatch(r"[A-Za-z0-9._:-]{16,128}", args.correlation_id), "Invalid correlation ID.")
    event = {
        "schema_version": 1,
        "event_id": getattr(args, "event_id", None) or str(uuid.uuid4()),
        "event_type": args.event_type,
        "producer": "actions-rank",
        "source_commit": args.source_commit,
        "contract_version": "v1",
        "occurred_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "correlation_id": args.correlation_id,
    }
    payload_ref = getattr(args, "payload_ref", None)
    if payload_ref:
        require(re.fullmatch(r"blueski:[A-Za-z0-9._:-]{1,180}", payload_ref), "Invalid payload_ref.")
        event["payload_ref"] = payload_ref
    require(re.fullmatch(r"[0-9a-f-]{36}", event["event_id"]), "Invalid event UUID.")
    require(str(uuid.UUID(event["event_id"])) == event["event_id"], "Event ID is not canonical UUID.")
    Path(args.output).write_text(json.dumps(event, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(event["event_id"])

def make_ack(args):
    event, schema, ack_schema = load(args.event), load(args.schema), load(args.ack_schema)
    require(schema.get("additionalProperties") is False, "Event schema must be closed.")
    require(set(event) <= set(schema["properties"]), "Event contains unknown fields.")
    require(set(schema["required"]) <= set(event), "Event is missing required fields.")
    require(event.get("schema_version") == 1, "Unsupported event schema.")
    require(event.get("event_type") in schema["properties"]["event_type"]["enum"], "Unknown event type.")
    require(event.get("producer") in schema["properties"]["producer"]["enum"], "Unknown producer.")
    require(event.get("producer") == "actions-rank", "Central event ledger accepts only Actions Rank publisher events.")
    require(re.fullmatch(r"[a-f0-9]{40}", str(event.get("source_commit", ""))), "Invalid source commit.")
    require(str(uuid.UUID(event["event_id"])) == event["event_id"], "Event ID is not canonical UUID.")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", str(event.get("contract_version", ""))), "Invalid contract version.")
    require(re.fullmatch(r"[A-Za-z0-9._:-]{16,128}", str(event.get("correlation_id", ""))), "Invalid correlation ID.")
    parsed_time = datetime.fromisoformat(str(event.get("occurred_at", "")).replace("Z", "+00:00"))
    require(parsed_time.tzinfo is not None, "Event timestamp must include a timezone.")
    if "payload_ref" in event:
        require(isinstance(event["payload_ref"], str) and len(event["payload_ref"]) <= 2048, "Invalid payload_ref.")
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

def reconcile(args):
    event = load(args.event)
    registry, ack_schema = load(args.registry), load(args.ack_schema)
    digest = hashlib.sha256(canonical(event)).hexdigest()
    expected = {n["id"]: n["repository"] for n in registry["nodes"]}
    require(len(expected) == 10, "Reconciliation requires exactly ten registered integration receivers.")
    ack_properties = ack_schema.get("properties", {})
    require(ack_schema.get("additionalProperties") is False, "Acknowledgment schema must be closed.")
    accepted = {}
    seen_nodes = set()
    conflicts = []
    for path in sorted(Path(args.ack_dir).glob("*.json")):
        try:
            ack = load(path)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            conflicts.append(f"unreadable acknowledgment in {path.name}")
            continue
        if not isinstance(ack, dict):
            conflicts.append(f"acknowledgment is not an object in {path.name}")
            continue
        node = ack.get("node_id")
        if not isinstance(node, str) or node not in expected:
            conflicts.append(f"unknown receiver in {path.name}: {node}")
            continue
        # Count every receiver claim before validating the rest of the
        # receipt. Malformed or schema-invalid duplicates must fail closed.
        if node in seen_nodes:
            conflicts.append(f"duplicate receipt for node {node}")
            continue
        seen_nodes.add(node)
        if set(ack) - set(ack_properties):
            conflicts.append(f"unknown acknowledgment fields in {path.name}")
            continue
        if ack.get("event_id") != event.get("event_id") or ack.get("event_digest") != digest:
            conflicts.append(f"event ID or digest mismatch for node {node}")
            continue
        if ack.get("repository") != expected[node] or ack.get("ack_status") != "accepted":
            conflicts.append(f"repository identity or acknowledgment status invalid for node {node}")
            continue
        if ack.get("source_commit") != event.get("source_commit"):
            conflicts.append(f"source commit mismatch for node {node}")
            continue
        if ack.get("correlation_id") != event.get("correlation_id"):
            conflicts.append(f"correlation ID mismatch for node {node}")
            continue
        if "rejection_code" in ack:
            conflicts.append(f"accepted receipt carries a rejection code for node {node}")
            continue
        if not set(ack_schema["required"]) <= set(ack):
            conflicts.append(f"receipt schema incomplete for node {node}")
            continue
        if ack.get("schema_version") != 1 or not re.fullmatch(r"[a-f0-9]{64}", str(ack.get("event_digest", ""))):
            conflicts.append(f"receipt version or digest invalid for node {node}")
            continue
        if not re.fullmatch(r"[a-f0-9]{40}", str(ack.get("source_commit", ""))) or not re.fullmatch(r"[a-f0-9]{40}", str(ack.get("receiver_commit", ""))) or not re.fullmatch(r"[a-f0-9]{40}", str(ack.get("verifier_commit", ""))):
            conflicts.append(f"receipt commit reference invalid for node {node}")
            continue
        try:
            if str(uuid.UUID(ack.get("event_id", ""))) != ack.get("event_id"):
                raise ValueError("noncanonical UUID")
            if datetime.fromisoformat(str(ack.get("received_at", "")).replace("Z", "+00:00")).tzinfo is None:
                raise ValueError("timestamp lacks timezone")
        except (ValueError, TypeError, AttributeError):
            conflicts.append(f"receipt UUID or timestamp invalid for node {node}")
            continue
        accepted[node] = ack
    missing = sorted(set(expected) - set(accepted))
    result = {
        "event_id": event["event_id"],
        "event_digest": digest,
        "expected_receivers": len(expected),
        "accepted_receivers": len(accepted),
        "missing_nodes": missing,
        "conflicts": conflicts,
        "status": "complete" if len(accepted) == len(expected) and not conflicts else "pending" if not conflicts else "conflict",
    }
    Path(args.output).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))
    if conflicts:
        raise ValueError("Acknowledgment reconciliation found a conflict.")
    return result



def read_fetch_failures(path):
    failures = {}
    if path is None or not Path(path).exists():
        return failures
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        node, separator, detail = line.partition("\t")
        if separator and node:
            failures[node] = detail or "acknowledgment branch could not be fetched"
    return failures


def reconcile_all(events_dir, ack_sources_dir=None, registry=None, ack_schema=None, output_dir=None,
                  fetch_failures=None, event_id=None):
    """Read-only reconciliation across every event and all ten local receipt branches.

    Accept either the CLI Namespace or explicit paths so the same implementation
    is directly testable without invoking a subprocess.
    """
    if isinstance(events_dir, argparse.Namespace):
        args = events_dir
    else:
        args = argparse.Namespace(
            events_dir=events_dir, ack_sources_dir=ack_sources_dir,
            registry=registry, ack_schema=ack_schema, output_dir=output_dir,
            fetch_failures=fetch_failures, event_id=event_id,
        )
    registry = load(args.registry)
    nodes = registry.get("nodes", [])
    expected = {node["id"]: node["repository"] for node in nodes}
    require(len(nodes) == 10 and len(expected) == 10 and len(set(expected.values())) == 10,
            "Reconciliation requires ten unique registered integration receivers.")
    failures = read_fetch_failures(getattr(args, "fetch_failures", None))
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    reports = []

    for event_path in sorted(Path(args.events_dir).glob("*.json")):
        if getattr(args, "event_id", None) and event_path.stem != args.event_id:
            continue
        try:
            event = load(event_path)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            report = {
                "event_id": event_path.stem, "event_digest": None,
                "expected_receivers": len(expected), "accepted_receivers": 0,
                "missing_nodes": sorted(expected),
                "conflicts": ["event ledger record is unreadable"],
                "repository_fetch_failures": [], "status": "conflict",
            }
            (output_dir / f"{event_path.stem}.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
            reports.append(report)
            continue

        event_id = event.get("event_id") if isinstance(event, dict) else None
        if not isinstance(event_id, str) or event_path.stem != event_id:
            report = {
                "event_id": event_path.stem, "event_digest": None,
                "expected_receivers": len(expected), "accepted_receivers": 0,
                "missing_nodes": sorted(expected),
                "conflicts": ["event ID does not match its ledger filename"],
                "repository_fetch_failures": [], "status": "conflict",
            }
            (output_dir / f"{event_path.stem}.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
            reports.append(report)
            continue

        ack_dir = output_dir / "inputs" / event_id
        ack_dir.mkdir(parents=True, exist_ok=True)
        for node_id in expected:
            source_dir = Path(args.ack_sources_dir) / node_id / ".testagram" / "mesh" / "acks"
            if not source_dir.exists():
                continue
            for ack_path in sorted(source_dir.rglob("*.json")):
                include = ack_path.name == f"{event_id}.json"
                if not include:
                    try:
                        candidate = load(ack_path)
                        include = isinstance(candidate, dict) and candidate.get("event_id") == event_id
                    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                        include = False
                if include:
                    relative = ack_path.relative_to(source_dir).as_posix().replace("/", "__")
                    shutil.copyfile(ack_path, ack_dir / f"{node_id}__{relative}")

        report_path = output_dir / f"{event_id}.json"
        try:
            reconcile(argparse.Namespace(
                event=str(event_path), registry=args.registry, ack_schema=args.ack_schema,
                ack_dir=str(ack_dir), output=str(report_path),
            ))
        except ValueError:
            pass
        report = load(report_path)
        report["repository_fetch_failures"] = [
            {"node_id": node, "repository": expected[node], "error": detail}
            for node, detail in sorted(failures.items()) if node in expected
        ]
        if report["conflicts"]:
            report["status"] = "conflict"
        elif report["repository_fetch_failures"]:
            report["status"] = "unverified"
        elif report["missing_nodes"]:
            report["status"] = "pending"
        else:
            report["status"] = "complete"
        report_path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        reports.append(report)

    statuses = [report["status"] for report in reports]
    overall = (
        "no_events" if not statuses else "conflict" if "conflict" in statuses else
        "unverified" if "unverified" in statuses else "pending" if "pending" in statuses else "complete"
    )
    summary = {
        "status": overall,
        "events_checked": len(reports),
        "complete_events": sum(status == "complete" for status in statuses),
        "pending_events": sum(status == "pending" for status in statuses),
        "unverified_events": sum(status == "unverified" for status in statuses),
        "conflict_events": sum(status == "conflict" for status in statuses),
        "events": [
            {
                "event_id": report["event_id"], "event_digest": report.get("event_digest"),
                "accepted_receivers": report.get("accepted_receivers", 0),
                "expected_receivers": report.get("expected_receivers", len(expected)),
                "missing_nodes": report.get("missing_nodes", []),
                "conflicts": report.get("conflicts", []),
                "repository_fetch_failures": report.get("repository_fetch_failures", []),
                "status": report["status"],
            } for report in reports
        ],
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    summary_path = __import__("os").environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        lines = [
            "## Testagram ten-node acknowledgment reconciliation", "",
            f"**Overall status:** {overall}", "",
            "| Event ID | Accepted | Expected | Missing nodes | Conflicts | Fetch failures | Status |",
            "|---|---:|---:|---|---|---:|---|",
        ]
        for report in reports:
            missing = ", ".join(report.get("missing_nodes", [])) or "—"
            conflicts = "; ".join(report.get("conflicts", [])) or "—"
            lines.append(
                f"| {report['event_id']} | {report.get('accepted_receivers', 0)} | "
                f"{report.get('expected_receivers', len(expected))} | {missing} | {conflicts} | "
                f"{len(report.get('repository_fetch_failures', []))} | {report['status']} |"
            )
        with Path(summary_path).open("a", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")
    print(json.dumps(summary, sort_keys=True))
    return summary

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create-event")
    for name in ("registry", "schema", "source-commit", "correlation-id", "event-type", "output"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--controlled-test", action="store_true")
    c.add_argument("--event-id")
    c.add_argument("--payload-ref")
    c.set_defaults(func=create_event)
    a = sub.add_parser("make-ack")
    for name in ("event", "schema", "ack-schema", "registry", "node-id", "repository", "receiver-commit", "verifier-commit", "output"):
        a.add_argument("--" + name, required=True)
    a.set_defaults(func=make_ack)
    r = sub.add_parser("reconcile")
    for name in ("event", "registry", "ack-schema", "ack-dir", "output"):
        r.add_argument("--" + name, required=True)
    r.set_defaults(func=reconcile)
    all_r = sub.add_parser("reconcile-all")
    for name in ("events-dir", "ack-sources-dir", "registry", "ack-schema", "output-dir"):
        all_r.add_argument("--" + name, required=True)
    all_r.add_argument("--fetch-failures")
    all_r.add_argument("--event-id")
    all_r.set_defaults(func=reconcile_all)
    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
