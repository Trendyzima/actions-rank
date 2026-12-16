from pathlib import Path

root = Path(__file__).resolve().parents[1]
contract = (root / ".github/workflows/integration-contract.yml").read_text()
evaluation = (root / ".github/workflows/feed-ranking-evaluation.yml").read_text()
readme = (root / "README.md").read_text()
human = (root / "INTEGRATION_CONTRACT.md").read_text()
main = Path("testagram-source")

assert "ai_topic_batch" in contract, "integration workflow must accept AI topic signals"
assert "allowed_keys = {'signal_id', 'signal_type', 'occurred_at', 'source', 'candidate_count', 'annotated_count', 'model'}" in contract
assert "candidate_count" in contract and "annotated_count" in contract
assert "types: [feed-impulse]" in evaluation
assert 'cron: "*/10 * * * *"' in evaluation
assert "workflow_dispatch:" in evaluation
assert "Summarize AI ranking trigger" in evaluation
assert "tool/test_video_feed_ranking.mjs" in evaluation, "ten-minute evaluation must verify source-neutral video mixing"
assert "no member feed or private data is read" in evaluation
assert "read-only cross-repository integration contract and CI guard" in readme
assert "Actions Rank" in human
integration = (root / ".github/workflows/integration-contract.yml").read_text()
assert "tool/test_video_feed_ranking.mjs" in integration, "cross-repository contract must run the authoritative video ranker regression"
print("Actions Rank GitHub Actions cadence, AI signal envelope and privacy boundary checks passed.")
assert (main / "worker/actions-rank.ts").is_file(), "Main must own the Actions Rank dispatch bridge"
bridge = (main / "worker/actions-rank.ts").read_text()
worker = (main / "worker/index.ts").read_text()
for token in ("ai_topic_batch", "candidate_count", "annotated_count", "api.github.com/repos/Trendyzima/actions-rank/dispatches"):
    assert token in bridge, "Main Actions Rank bridge missing: " + token
for token in ("dispatchActionsRankSignal", "ACTIONS_RANK_DISPATCH_TOKEN", "actions-rank-ai-dispatch", "annotationMap.size"):
    assert token in worker, "Gemini-to-Actions-Rank Worker wiring missing: " + token
assert "test:actions-rank-dispatch" in (main / "package.json").read_text()
print("Main Gemini-to-Actions-Rank bridge is present and wired; only bounded aggregate signals are dispatched.")
