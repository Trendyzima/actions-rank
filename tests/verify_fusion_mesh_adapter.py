#!/usr/bin/env python3
"""Verify a repository's Blueski fusion event receiver and ledger permissions."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

EXPECTED_EVENTS = {
    "contract.released", "repository.changed", "compatibility.requested",
    "compatibility.completed", "evaluation.requested", "evaluation.completed",
    "webhook.received",
}
DEFAULT_ORCHESTRATOR_REF = "d3567d6488fc48e8510b80ed0ddad9ccb058275b"
LEDGER_ORCHESTRATOR_REF = "d3567d6488fc48e8510b80ed0ddad9ccb058275b"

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
    parser.add_argument("--expected-main-orchestrator-ref", default="")
    parser.add_argument("--require-ledger", action="store_true")
    parser.add_argument("--require-current-verifier", action="store_true",
                        help="reject legacy verifier pins; use for live main-branch mesh sweeps")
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

    read_only = re.search(r"(?m)^permissions:\s*\n\s+contents:\s*read\s*$", content) is not None
    ledger_writer = re.search(r"(?m)^permissions:\s*\n\s+contents:\s*write\s*$", content) is not None
    require(read_only or ledger_writer, "receiver must declare a single Contents permission level")
    if args.require_ledger:
        require(ledger_writer, "ledger receiver must use repository-scoped contents: write")
        require("schedule:" in content and 'cron: "*/15 * * * *"' in content,
                "ledger receiver must poll on the documented 15-minute schedule")
    if ledger_writer:
        require("schedule:" in content and "workflow_dispatch:" in content,
                "ledger receiver must include scheduled polling and manual recovery")
    require("secrets." not in content, "receiver must not require repository secrets")

    uses = capture(r"^\s*uses:\s*(.+)$", content, "reusable workflow")
    orchestrator_ref = capture(r"^\s*orchestrator_ref:\s*(.+)$", content, "orchestrator_ref")
    if args.node_id == "actions-rank":
        require(uses == "./.github/workflows/reusable-fusion-check.yml",
                "Actions Rank must call its local reusable verifier")
        require(orchestrator_ref == "${{ github.sha }}",
                "Actions Rank must verify its own immutable triggering commit")
    else:
        expected_prefix = "Trendyzima/actions-rank/.github/workflows/reusable-fusion-check.yml@"
        allowed_refs = {args.expected_actions_rank_ref}
        if not args.require_current_verifier:
            allowed_refs.update({LEDGER_ORCHESTRATOR_REF, "0ea2dbe0bcd87fa60d08cd55d2d316522e4c5f07"})
        require(uses.startswith(expected_prefix) and uses[len(expected_prefix):] in allowed_refs,
                f"receiver uses an unknown Actions Rank verifier pin: {uses}")
        require(orchestrator_ref in allowed_refs and uses.endswith(orchestrator_ref),
                "receiver orchestrator_ref does not match its immutable reusable-workflow pin")

    if args.expected_main_orchestrator_ref:
        main_pattern = re.compile(
            r"Trendyzima/blogger-and-GitHub-/.github/workflows/"
            r"blueski-event-orchestrator\.yml@([a-f0-9]{40})"
        )
        main_refs: list[str] = []
        for relative in (
            ".github/workflows/fusion-mesh-adapter.yml",
            ".github/workflows/blueski-mesh-push.yml",
        ):
            candidate = args.source / relative
            if candidate.is_file():
                main_refs.extend(main_pattern.findall(candidate.read_text(encoding="utf-8")))
        require(main_refs, f"{args.repository} is missing its Main event orchestrator pin")
        require(
            all(ref == args.expected_main_orchestrator_ref for ref in main_refs),
            f"{args.repository} has mismatched Main event orchestrator pins: {sorted(set(main_refs))}",
        )

    print(f"PASS: {args.node_id} ({args.repository}) has version-aligned Actions Rank and Main mesh pins.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
