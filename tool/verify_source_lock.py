#!/usr/bin/env python3
"""Verify that the six-repository fusion checkout matches the API source lock."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/testagram-six")
lock_path = root / "testagram-api" / "contracts" / "sources.lock.json"
lock = json.loads(lock_path.read_text(encoding="utf-8"))
repos = lock["repositories"]

def git_head(path: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
    ).strip()

checkout_map = {
    "main": "blogger-and-GitHub-",
    "flutter-client": "testagram-flutter-client-",
    "federation": "federation",
    "cdn": "cdn-",
}
for key, folder in checkout_map.items():
    expected = repos[key]["ref"]
    actual = git_head(root / folder)
    if actual != expected:
        raise SystemExit(
            f"Stale source lock for {key}: expected {expected}, checked out {actual}"
        )
    print(f"PASS: {key} source pin {actual}")

expected_actions = repos["actions-rank"]["ref"]
remote_line = subprocess.check_output(
    ["git", "ls-remote", "https://github.com/Trendyzima/actions-rank.git", "refs/heads/main"],
    text=True,
).strip()
actual_actions = remote_line.split()[0] if remote_line else ""
if actual_actions != expected_actions:
    raise SystemExit(
        f"Stale source lock for actions-rank: expected {expected_actions}, main is {actual_actions or 'missing'}"
    )
print(f"PASS: actions-rank source pin {actual_actions}")

expected_api = os.environ.get("TESTAGRAM_API_SOURCE_REF", "")
actual_api = git_head(root / "testagram-api")
if not expected_api or actual_api != expected_api:
    raise SystemExit(
        f"API checkout pin mismatch: expected {expected_api or 'unset'}, checked out {actual_api}"
    )
print(f"PASS: testagram-api source pin {actual_api}")
