#!/usr/bin/env python3
"""Read-only collection and reconciliation of Testagram's nine receiver receipts."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from argparse import Namespace

from tool.mesh_ledger import reconcile


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_fetch_failures(path: Path | None) -> dict[str, str]:
    if path is None or not path.exists():
        return {}
    failures: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        node, separator, detail = line.partition("\t")
        if separator and node:
            failures[node] = detail or "acknowledgment branch could not be fetched"
    return failures


def _event_error_report(event_path: Path, expected: dict[str, str], message: str) -> dict:
    return {
        "event_id": event_path.stem,
        "event_digest": None,
        "expected_receivers": len(expected),
        "accepted_receivers": 0,
        "missing_nodes": sorted(expected),
        "conflicts": [message],
        "repository_fetch_failures": [],
        "status": "conflict",
    }


def reconcile_all(
    events_dir: Path,
    ack_sources_dir: Path,
    registry_path: Path,
    ack_schema_path: Path,
    output_dir: Path,
    fetch_failures_path: Path | None = None,
) -> dict:
    registry = read_json(registry_path)
    nodes = registry.get("nodes", [])
    expected = {node["id"]: node["repository"] for node in nodes}
    if len(nodes) != 9 or len(expected) != 9 or len(set(expected.values())) != 9:
        raise ValueError("Reconciliation requires nine unique registered receivers.")

    fetch_failures = read_fetch_failures(fetch_failures_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    event_reports: list[dict] = []

    for event_path in sorted(events_dir.glob("*.json")):
        try:
            event = read_json(event_path)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            report = _event_error_report(event_path, expected, "event ledger record is unreadable")
            report_path = output_dir / f"{event_path.stem}.json"
            report_path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            event_reports.append(report)
            continue

        event_id = event.get("event_id") if isinstance(event, dict) else None
        if not isinstance(event_id, str) or event_path.stem != event_id:
            report = _event_error_report(event_path, expected, "event ID does not match its ledger filename")
            report_path = output_dir / f"{event_path.stem}.json"
            report_path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            event_reports.append(report)
            continue

        ack_dir = output_dir / "inputs" / event_id
        ack_dir.mkdir(parents=True, exist_ok=True)
        for node_id in expected:
            source_dir = ack_sources_dir / node_id / ".testagram" / "mesh" / "acks"
            if not source_dir.exists():
                continue
            for ack_path in sorted(source_dir.rglob("*.json")):
                include = ack_path.name == f"{event_id}.json"
                if not include:
                    try:
                        candidate = read_json(ack_path)
                        include = isinstance(candidate, dict) and candidate.get("event_id") == event_id
                    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                        include = False
                if include:
                    relative = ack_path.relative_to(source_dir).as_posix().replace("/", "__")
                    destination = ack_dir / f"{node_id}__{relative}"
                    shutil.copyfile(ack_path, destination)

        report_path = output_dir / f"{event_id}.json"
        try:
            reconcile(Namespace(
                event=str(event_path),
                registry=str(registry_path),
                ack_schema=str(ack_schema_path),
                ack_dir=str(ack_dir),
                output=str(report_path),
            ))
        except ValueError:
            # The reconciler writes its detailed conflict report before raising.
            pass

        report = read_json(report_path)
        report["repository_fetch_failures"] = [
            {"node_id": node, "repository": expected[node], "error": detail}
            for node, detail in sorted(fetch_failures.items()) if node in expected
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
        event_reports.append(report)

    statuses = [report["status"] for report in event_reports]
    if not statuses:
        overall = "no_events"
    elif "conflict" in statuses:
        overall = "conflict"
    elif "unverified" in statuses:
        overall = "unverified"
    elif "pending" in statuses:
        overall = "pending"
    else:
        overall = "complete"

    summary = {
        "status": overall,
        "events_checked": len(event_reports),
        "complete_events": sum(status == "complete" for status in statuses),
        "pending_events": sum(status == "pending" for status in statuses),
        "unverified_events": sum(status == "unverified" for status in statuses),
        "conflict_events": sum(status == "conflict" for status in statuses),
        "events": [
            {
                "event_id": report["event_id"],
                "event_digest": report.get("event_digest"),
                "accepted_receivers": report.get("accepted_receivers", 0),
                "expected_receivers": report.get("expected_receivers", 9),
                "missing_nodes": report.get("missing_nodes", []),
                "conflicts": report.get("conflicts", []),
                "repository_fetch_failures": report.get("repository_fetch_failures", []),
                "status": report["status"],
            }
            for report in event_reports
        ],
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")

    step_summary = Path(__import__("os").environ.get("GITHUB_STEP_SUMMARY", ""))
    if str(step_summary) not in ("", "."):
        lines = [
            "## Testagram nine-repository acknowledgment reconciliation",
            "",
            f"**Overall status:** {overall}",
            "",
            "| Event ID | Accepted | Expected | Missing nodes | Conflicts | Fetch failures | Status |",
            "|---|---:|---:|---|---|---:|---|",
        ]
        for report in event_reports:
            missing = ", ".join(report.get("missing_nodes", [])) or "—"
            conflicts = "; ".join(report.get("conflicts", [])) or "—"
            lines.append(
                f"| {report['event_id']} | {report.get('accepted_receivers', 0)} | "
                f"{report.get('expected_receivers', 9)} | {missing} | {conflicts} | "
                f"{len(report.get('repository_fetch_failures', []))} | {report['status']} |"
            )
        with step_summary.open("a", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-dir", type=Path, required=True)
    parser.add_argument("--ack-sources-dir", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--ack-schema", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--fetch-failures", type=Path)
    args = parser.parse_args()
    summary = reconcile_all(
        args.events_dir, args.ack_sources_dir, args.registry,
        args.ack_schema, args.output_dir, args.fetch_failures,
    )
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
