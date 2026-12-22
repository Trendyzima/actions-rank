#!/usr/bin/env python3
"""Verify a repository's checked-in Testagram fusion event receiver."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

EXPECTED_EVENTS = {
    "contract.released",
    "repository.changed",
    "compatibility.requested",
    "compatibility.completed",
    "evaluation.requested",
    "evaluation.completed",
}
DEFAULT_ORCHESTRATOR_REF = "be6e4b46849aaef31475b5a07ab88e0bb2ae1039"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def capture(pattern: str, content: str, label: str) -> str:
    match = re.search(pattern, content, flags=re.MULTILINE)
    require(match is not None, f"fusion receiver is missing {label}")
    return match.group(1).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--node-id", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--expected-actions-rank-ref", default=DEFAULT_ORCHESTRATOR_REF)
    args = parser.parse_args()

    path = args.source / ".github/workflows/fusion-mesh-adapter.yml"
    require(path.is_file(), f"{args.repository} is missing {path.relative_to(args.source)}")
    content = path.read_text(encoding="utf-8")

    node_id = capture(r"^\s*node_id:\s*([^\s#]+)", content, "node_id")
    repository = capture(r"^\s*repository:\s*(Trendyzima/[^\s#]+)", content, "repository")
    require(node_id == args.node_id, f"receiver node_id mismatch: expected {args.node_id}, found {node_id}")
    require(repository == args.repository, f"receiver repository mismatch: expected {args.repository}, found {repository}")

    for trigger in ("pull_request:", "push:", "repository_dispatch:", "workflow_dispatch:"):
        require(trigger in content, f"receiver is missing the {trigger[:-1]} trigger")
    missing_events = sorted(event for event in EXPECTED_EVENTS if not re.search(rf"^\s*-\s*{re.escape(event)}\s*$", content, re.MULTILINE))
    require(not missing_events, "receiver is missing event types: " + ", ".join(missing_events))
    require("event_payload:" in content and "dispatch_action:" in content,
            "receiver must forward the event payload and GitHub dispatch action")
    require("github.event.client_payload" in content and "github.event.action" in content,
            "receiver must pass the original untrusted dispatch envelope to the shared validator")
    require(re.search(r"(?m)^permissions:\s*\n\s+contents:\s*read\s*$", content) is not None,
            "receiver must remain read-only (contents: read)")
    require("contents: write" not in content and "secrets." not in content,
            "receiver must not request write permissions or repository secrets")

    uses = capture(r"^\s*uses:\s*(.+)$", content, "reusable workflow")
    orchestrator_ref = capture(r"^\s*orchestrator_ref:\s*(.+)$", content, "orchestrator_ref")
    if args.node_id == "actions-rank":
        require(uses == "./.github/workflows/reusable-fusion-check.yml",
                "Actions Rank must call its local reusable verifier")
        require(orchestrator_ref == "${{ github.sha }}",
                "Actions Rank must verify its own immutable triggering commit")
    else:
        expected_uses = (
            "Trendyzima/actions-rank/.github/workflows/reusable-fusion-check.yml@"
            + args.expected_actions_rank_ref
        )
        require(uses == expected_uses, f"receiver uses the wrong Actions Rank verifier: {uses}")
        require(orchestrator_ref == args.expected_actions_rank_ref,
                "receiver orchestrator_ref does not match the immutable Actions Rank verifier pin")

    print(f"PASS: {args.node_id} ({args.repository}) has the read-only, version-aligned fusion receiver.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
