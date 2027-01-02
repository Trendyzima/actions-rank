import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
contract = (root / ".github/workflows/integration-contract.yml").read_text()
integration_verifier = (root / "tool/verify_integration_contract.py").read_text()
evaluation = (root / ".github/workflows/feed-ranking-evaluation.yml").read_text()
readme = (root / "README.md").read_text()
human = (root / "INTEGRATION_CONTRACT.md").read_text()
main = Path("testagram-source")

assert "ai_topic_batch" in evaluation, "lightweight evaluator must accept AI topic signals"
assert "allowed_keys = {'signal_id', 'signal_type', 'occurred_at', 'source', 'candidate_count', 'annotated_count', 'model'}" in evaluation
assert "candidate_count" in evaluation and "annotated_count" in evaluation
assert "types: [feed-impulse]" in evaluation
assert 'cron: "*/10 * * * *"' in evaluation
assert "workflow_dispatch:" in evaluation
assert "Summarize AI ranking trigger" in evaluation
assert "tool/test_video_feed_ranking.mjs" in evaluation, "ten-minute evaluation must verify source-neutral video mixing"
assert "tool/test_feed_quality.mjs" in evaluation, "every ranking evaluation must run the synthetic mixed-media quality benchmark"
assert "Main pushes, pull requests" in readme, "README must document continuous ranking evaluation triggers"
assert "Machine-readable integration contract is version 128" in readme, "README must describe the current v128 integration contract"
assert "Machine-readable contract version: 128" in human, "human-readable integration contract must match machine-readable version 128"
assert "push:" in evaluation and "pull_request:" in evaluation, "quality evaluation must run on Main changes and PRs as well as the ten-minute and AI schedules"
assert "ref: 220a5b621b5fc7378c829bf98a2a3405fd468bf0" in evaluation, "ten-minute evaluator must use the same immutable Federation protocol pin as the integration contract"
assert "repository_dispatch:" not in contract, "AI feed impulses must not trigger the heavyweight cross-repository integration suite"
assert "types: [feed-impulse]" not in contract, "feed-impulse events belong only to the lightweight ten-minute ranking evaluator"
assert "python3 tool/verify_integration_contract.py" in contract, "integration workflow must run the extracted verifier"
assert len(contract.encode()) < 64000, "GitHub Actions workflow must remain below the 64 KB file limit"
assert "ref: 3ae89e89eba03f93a8e6fe38167b9eb2c746bfae" in contract, "integration contract must inspect the current immutable Main source snapshot"
assert "ref: 8f1210f6a626eb8954ce97fc3b79411ee8745393" in contract, "integration contract must inspect the merged Flutter client source snapshot"
assert "without a fixed provider ratio" in integration_verifier, "integration verifier must validate the provider-neutral Main feed policy"
assert "no member feed or private data is read" in evaluation
assert "read-only cross-repository integration contract and CI guard" in readme
assert "Actions Rank" in human
assert "tool/test_video_feed_ranking.mjs" in contract, "integration workflow must run the authoritative video ranker regression"
print("Actions Rank GitHub Actions cadence, AI signal envelope and privacy boundary checks passed.")
worker = (main / "worker/index.ts").read_text()
assert not (main / "worker/actions-rank.ts").exists(), "the optional Main-to-Actions-Rank PAT bridge must remain retired"
for token in ("dispatchActionsRankSignal", "actions-rank-ai-dispatch", "ai_topic_batch"):
    assert token not in worker, "obsolete optional Gemini-to-Actions-Rank dispatch remains in Main: " + token
d1_journal = (main / "worker/d1-journal.ts").read_text()
assert "BLUESKI_ACTIONS_WEBHOOK_TOKEN" in d1_journal and "dispatchVpsWakeSignal" in d1_journal, "bounded VPS wake dispatch must use the approved BLUESKI_ACTIONS_WEBHOOK_TOKEN repository-dispatch credential"
assert "CF-Access-Client-Id" in d1_journal and "CF-Access-Client-Secret" in d1_journal and "X-Testagram-Nonce" in d1_journal, "D1 journal requests must use scoped Access credentials and one-use nonce validation"
video_ingest = (main / "worker/video-ingest-vps.ts").read_text()
assert "VIDEO_INGEST_HMAC_KEY" in video_ingest and "D1_JOURNAL_HMAC_KEY" in d1_journal, "Main must use separately scoped video-ingest and D1 journal HMAC keys"
for source in (video_ingest, d1_journal):
    assert "X-Testagram-Signature" in source and 'crypto.subtle.sign("HMAC"' in source, "Main must sign exact continuity requests with HMAC-SHA256"
assert "nonce" in video_ingest and "nonce" in d1_journal, "signed continuity requests must retain one-use nonce replay protection"
assert "https://api.github.com/repos/" in d1_journal and "/dispatches" in d1_journal, "the bounded VPS wake path must dispatch only through the approved repository-scoped GitHub event"
print("VPS wake dispatch uses BLUESKI_ACTIONS_WEBHOOK_TOKEN; D1 journal and video-ingest use separate scoped Access credentials.")

video_ranker = (main / "src/video-feed-ranking.ts").read_text()
video_test = (main / "tool/test_video_feed_ranking.mjs").read_text()
assert "youtubeFront>=20" not in video_test and "bloggerFront>=20" not in video_test, "provider-neutral ranking must not reintroduce fixed front-page provider quotas"
assert "youtubeRanked.length>0&&bloggerRanked.length>0" in video_test, "both provider pools must remain eligible without a fixed ratio"
assert "followedChronology.map(video=>video.id)" in video_test, "Following must preserve cross-source chronological order"
for token in ("sourceKey: videoProvider(item)", "Provider identity is attribution metadata", "maxPerAuthor: 2", "maxPerTopic: 4", "deduplicateNearDuplicates: true"):
    assert token in video_ranker, "Main provider-neutral video ranker missing: " + token
assert "maxPerSource" not in video_ranker and "prioritizeBloggerVideos" not in video_ranker, "provider quotas must not override relevance"
assert "if (preferences.mode === \"latest\" || preferences.mode === \"following\")" in video_ranker, "video Following and Latest must be chronological"
assert "feedTopicCandidateId" in (main / "src/feed-topic-ai.ts").read_text(), "Gemini client cache must use content-sensitive topic keys"
for token in ("youtubeRanked.length>0&&bloggerRanked.length>0", "mixedRanked.length,90", "latestMixed.every", "latestMixed.length,90", "followedChronology.map(video=>video.id)"):
    assert token in video_test, "Main mixed-provider video regression missing: " + token
print("Provider-neutral video ranking, cross-provider Latest chronology and mixed-media quality contract passed.")


contract_data = json.loads((root / "integration-contract.json").read_text())
assert contract_data["contract_version"] == 128
ci_workflow_tokens = contract_data["required_runtime_workflows"][".github/workflows/testagram-ci.yml"]
assert "Verify built SPA and static assets with HTTP-only smoke checks" in ci_workflow_tokens
assert not any("Chromium" in token or "Playwright" in token for token in ci_workflow_tokens)
assert contract_data["api_contract_revision"] == "277a15045378157eb5f85e3eb2958ab0e5bcea0e"
route_one = contract_data["vps_blogger_publishing"]
route_two = contract_data["route_two_direct_blogger"]
assert route_one["source_commit"] == "19c9159efeee11a148f38dca1ca8212d4e139d19"
assert route_one["enabled_by_default"] is False and route_one["production_enabled"] is False and route_one["writes_d1"] is False
assert route_one["max_state_files"] == 10000 and route_one["terminal_record_retention_seconds"] == 2592000
assert route_one["shared_idempotency"] == route_two["shared_idempotency"] == "Blogger customMetaData.blueskiPublishKey"
assert route_two["bypasses_vps"] is True and route_two["requires_main_admission_and_reconciliation"] is True
assert route_two["provider_attempt_id_fences_one_attempt"] is True
assert route_two["supported_content"] == "text and links only; no media attachments"
assert route_two["supports_media"] is False and route_two["supports_drafts"] is False
assert route_two["retry_after_recorded_provider_429"] == "Only on a later user retry after the shared Blogger quota window has recovered; never an immediate alternate-route retry or quota bypass."
assert route_two["media_posts_require"] == "validated Route 1 hybrid relay or Blogger-native editor"
assert set(route_two["main_endpoints"]) == {"/api/posts/direct-admit", "/api/posts/direct-provider-claim", "/api/posts/direct-provider-failure", "/api/posts/direct-reconcile"}
assert "Blogger provider quota or rate limit" in route_one["never_handoff_for"]
assert "Blogger provider quota or rate limit" in route_two["may_not_bypass"]
assert contract_data["blogger_cloudflare_media_authority"]["metadata_database"] == "blueski-core"
assert contract_data["repository_count"] == 10 and contract_data["integrated_repository_count"] == 10 and contract_data["core_repository_count"] == 10
assert contract_data["integration_repository_count"] == 10 and contract_data["mesh_node_count"] == 10
assert contract_data["supporting_integration_repositories"] == ["Trendyzima/Testagram-data-centre-"]
assert "supporting_legacy_repositories" not in contract_data
assert contract_data["data_centre_integration"]["production_runtime"] is False
assert contract_data["data_centre_integration"]["status"] == "auxiliary-read-only-conformance-support-outside-authoritative-ten"
assert contract_data["data_centre_integration"]["counts_as_mesh_receiver"] is False
assert "acknowledgment_branch" not in contract_data["data_centre_integration"]
assert "auxiliary read-only conformance support outside the authoritative ten" in readme.lower()
assert "ten integration receiver acknowledgments" in human.lower()
mesh_transport = (root / "docs/FUSION_MESH_EVENT_TRANSPORT.md").read_text()
assert "exactly ten" in mesh_transport and "data-centre" in mesh_transport
assert "5e4670a3-09e3-4425-af24-438b44161a51" in mesh_transport
assert contract_data["federation_commit"] == "220a5b621b5fc7378c829bf98a2a3405fd468bf0"
assert set(contract_data["federated_content_integration"]["required_files"]) == set(contract_data["required_federated_content_files"])
assert "go.mod" in contract_data["required_federated_content_files"]
assert "internal/store/store.go" in contract_data["required_federated_content_files"]
assert ".github/workflows/fusion-mesh-adapter.yml" in contract_data["required_federated_content_files"]
assert contract_data["validation_source_branch"] == "main"
assert contract_data["dual_provider_video_policy"]["providers"] == ["blogger"]
media_boundary = contract_data["shared_media_ingestion_policy"]["video_upload_boundary"]
assert "Blogger" in media_boundary and "read-only external metadata" in media_boundary
assert "no YouTube upload" in media_boundary and "playback fallback" in media_boundary, "external YouTube must remain metadata-only without upload or playback"

adapter = (root / ".github/workflows/fusion-mesh-adapter.yml").read_text()
assert "main-push-verification:" in adapter
assert "if: github.event_name == 'push'" in adapter
assert "Trendyzima/blogger-and-GitHub-/.github/workflows/blueski-event-orchestrator.yml@8623b9bca79fa84cc4266af3caefcbbe099ec414" in adapter
assert "producer: actions-rank" in adapter
assert "source_commit: ${{ github.sha }}" in adapter
push_job = adapter.split("main-push-verification:", 1)[1]
assert "permissions:\n      contents: read" in push_job
mesh = (root / ".github/workflows/fusion-mesh.yml").read_text()
assert "expected_actions_rank_ref: 29e8b7fd1832996b630a112c437a592b4c241d38" in mesh
assert "expected_main_orchestrator_ref: 8623b9bca79fa84cc4266af3caefcbbe099ec414" in mesh
assert "--expected-main-orchestrator-ref" in mesh
assert "ref: 277a15045378157eb5f85e3eb2958ab0e5bcea0e" in mesh
assert "github.head_ref == 'fix/authoritative-ten-repository-registry-20270102'" in mesh
assert "candidate_ref: fix/ten-repository-authority-docs-20270102" in mesh
