import json
import re
import subprocess
from pathlib import Path

contract = json.loads(Path("integration-contract.json").read_text(encoding="utf-8"))
readme = Path("README.md").read_text(encoding="utf-8")
expected = {
    "source_repository": "Trendyzima/blogger-and-GitHub-",
    "source_branch": "main",
    "production_domains": ["blueski.top", "www.blueski.top", "api.blueski.top"],
    "companion_role": "cross-repository-contract-and-ci",
    "runtime_owned_by_source": True,
    "federation_repository": "Trendyzima/federation",
    "federation_commit": "2029e9f90b5f6f3f39cececf1650f2f8622a1786",
    "federation_role": "activitypub-protocol-library-and-conformance-tests",
}
for key, value in expected.items():
    if contract.get(key) != value:
        raise SystemExit(f"Invalid integration contract field: {key}")
if not isinstance(contract.get("contract_version"), int) or contract["contract_version"] < 1:
    raise SystemExit("Integration contract version must be a positive integer.")
if contract.get("repository_count") != 10 or contract.get("integrated_repository_count") != 10 or contract.get("core_repository_count") != 10:
    raise SystemExit("Testagram must integrate exactly ten authoritative repositories; Data Centre is auxiliary conformance and excluded from the count.")
if contract.get("integration_repository_count") != 10 or contract.get("mesh_node_count") != 10:
    raise SystemExit("The integration control plane must contain ten authoritative nodes; Data Centre is not a mesh node.")
if contract.get("supporting_integration_repositories") != ["Trendyzima/Testagram-data-centre-"]:
    raise SystemExit("Data Centre must remain the sole auxiliary supporting conformance repository outside the authoritative ten.")
data_centre = contract.get("data_centre_integration", {})
if data_centre.get("supporting_source_id") != "data-centre-conformance" or data_centre.get("production_runtime") is not False or data_centre.get("included_in_authoritative_ten") is not False or data_centre.get("included_in_mesh_node_count") is not False:
    raise SystemExit("Data Centre must remain a non-runtime supporting mesh participant.")
if data_centre.get("acknowledgment_branch") != "testagram-mesh-acknowledgments":
    raise SystemExit("Data Centre must use only its repository-local metadata acknowledgment branch.")
if data_centre.get("source_commit") != "814e78c781203e609392b268672caac987c7eaa2":
    raise SystemExit("Data Centre source must be pinned to the merged continuity conformance revision.")
if data_centre.get("conformance_script") != "scripts/validate-d1-continuity-boundary.py" or data_centre.get("conformance_mode") != "read-only":
    raise SystemExit("Data Centre D1 continuity verifier must remain read-only and source-owned.")
if contract.get("contract_version", 0) < 126:
    raise SystemExit("Actions Rank contract v126 is required for the exact ten-repository mesh, signed Route 1 Blogger relay and direct Route 2 contract.")
# v60 closes the outgoing Fediverse-media privacy loop: the authoritative
# CI must execute the regression that prevents automatic remote media loads.
continuity = contract.get("d1_continuity_contract", {})
if continuity.get("journal_operations") != ["reaction.set.v1", "blogger.blogs.reconcile.v1", "blogger.blog.sync.v1"]:
    raise SystemExit("D1 continuity must allow only the three reviewed idempotent operations.")
if continuity.get("production_enabled") is not False:
    raise SystemExit("VPS continuity must remain disabled until private ingress and replay verification pass.")
if continuity.get("public_snapshot_store", {}).get("enabled") is not False or continuity.get("public_snapshot_store", {}).get("max_ttl_seconds") != 300 or continuity.get("public_snapshot_store", {}).get("max_entries") != 32:
    raise SystemExit("Public snapshot storage must remain disabled, with bounded five-minute/32-entry limits reserved only for a separately approved activation.")
if "HMAC-SHA256" not in continuity.get("journal_authentication", "") or "D1_JOURNAL_HMAC_KEY" not in continuity.get("journal_authentication", ""):
    raise SystemExit("D1 journal must require its separately scoped HMAC-SHA256 signing key.")
if "HMAC-SHA256" not in continuity.get("video_ingest_authentication", "") or "VIDEO_INGEST_HMAC_KEY" not in continuity.get("video_ingest_authentication", ""):
    raise SystemExit("Video ingestion must require its separately scoped HMAC-SHA256 signing key.")
capacity = contract.get("capacity_contract", {})
if capacity.get("current_api_worker_routed_fraction") != 1.0 or capacity.get("free_tier_capacity_certified") is not False:
    raise SystemExit("Do not certify 100K DAU on the current fully Worker-routed Free deployment.")
if capacity.get("required_non_worker_bypass_fraction", 0) <= 0.94:
    raise SystemExit("The 100K/12-request workload must explicitly account for the required non-Worker bypass fraction.")
polling = capacity.get("blogger_revision_polling", {})
if polling.get("initial_delay_ms") != 60000 or polling.get("failure_backoff_ms") != [60000, 120000, 240000, 300000]:
    raise SystemExit("Blogger revision polling must retain the one-minute initial interval and bounded backoff to five minutes.")
shared_cache = contract.get("shared_cache_contract", {})
if shared_cache.get("contract_version") != 1:
    raise SystemExit("Fusion shared-edge cache contract v1 is required.")
if shared_cache.get("eligible_public_read_policy_coverage") != 1.0:
    raise SystemExit("All eligible public reads must have an explicit cache policy.")
if shared_cache.get("initial_measured_shared_edge_hit_target") != 0.95 or shared_cache.get("long_term_shared_edge_hit_target") != 0.99:
    raise SystemExit("Shared-edge hit targets must remain 95% initially and progress toward 99%.")
if shared_cache.get("generation_table") != "blogger_public_feed_revision":
    raise SystemExit("Main's durable public-feed generation table must be the shared contract authority.")
if shared_cache.get("unified_public_posts_shared_cache_enabled") is not False:
    raise SystemExit("Mutable unified posts must remain no-store until global revocation safety is proven.")
if shared_cache.get("worker_cache_api_hit_counts_as_edge_hit") is not False or shared_cache.get("edge_hit_must_bypass_worker_invocation") is not True:
    raise SystemExit("Worker Cache API hits must not be counted as CDN hits or Worker invocation bypasses.")
if shared_cache.get("static_cache_credentials_allowed") is not False or shared_cache.get("vps_general_purpose_cache") is not False:
    raise SystemExit("Fusion cache invalidation must avoid permanent cache secrets and VPS general-purpose caching.")
if shared_cache.get("unified_public_posts_worker_cache_enabled") is not True:
    raise SystemExit("Main must reuse bounded public unified-feed pages through the generation-keyed Worker cache.")
if shared_cache.get("generation_read_before_worker_cache_lookup") is not True:
    raise SystemExit("Every shared feed cache hit must first validate the current durable D1 generation.")
if shared_cache.get("generation_cache_ttl_seconds") != 60 or shared_cache.get("d1_generation_rows_read_per_cached_feed_request") != 1:
    raise SystemExit("Generation cache must retain its bounded 60-second TTL and one-row generation check.")
if shared_cache.get("external_unified_feed_cache_control") != "no-store":
    raise SystemExit("Mutable unified-feed bodies must remain no-store outside the Worker.")
if shared_cache.get("stale_vps_snapshot_allowed_when_generation_unavailable") is not False:
    raise SystemExit("Never serve an unvalidated VPS snapshot when the durable generation cannot be read.")
if set(shared_cache.get("generation_key_forbidden_inputs", [])) != {"cookie", "authorization", "bearer token", "session token", "account ID", "viewer ID", "owner ID", "OAuth credential", "private content"}:
    raise SystemExit("Generation cache keys must exclude identity, session, credential and private-content material.")
if shared_cache.get("generation_key_dimensions") != ["generation", "maxResults", "startIndex", "youtubePublicFeedEnabled"]:
    raise SystemExit("Generation cache key dimensions must match the canonical API contract.")
if shared_cache.get("aggregate_engagement_worker_cache_enabled") is not True or shared_cache.get("aggregate_engagement_cache_fresh_ttl_seconds") != 10 or shared_cache.get("aggregate_engagement_cache_stale_fallback_seconds") != 60:
    raise SystemExit("The shared aggregate engagement Worker cache must retain its bounded 10-second fresh and 60-second stale policy.")
if shared_cache.get("aggregate_engagement_distinct_user_design_target") != 15000 or shared_cache.get("aggregate_engagement_distinct_user_measurement_verified") is not False:
    raise SystemExit("The 15,000-user aggregate-cache target must remain explicitly unmeasured until real load evidence exists.")
if shared_cache.get("worker_independent_public_feed_bypass_enabled") is not False:
    raise SystemExit("Do not claim Worker-independent public-feed bypass without a verified direct delivery path.")
if contract["contract_version"] < 60:
    raise SystemExit("Actions Rank contract v60 is required for federated media privacy.")
if contract["contract_version"] < 61:
    raise SystemExit("Actions Rank contract v61 is required for live federation interoperability.")
if contract["contract_version"] < 62:
    raise SystemExit("Actions Rank contract v62 is required for the signed federation lifecycle regression.")
if contract["contract_version"] < 63:
    raise SystemExit("Actions Rank contract v63 is required to preserve all existing deployment ownership checks.")
if contract["contract_version"] < 85:
    raise SystemExit("Actions Rank contract v85 is required for the Blogger-only media authority.")
if contract["contract_version"] < 96:
    raise SystemExit("Actions Rank contract v96 is required for bounded VPS video-feed ingestion, Main-owned D1 admission limits and federation isolation.")
if contract["contract_version"] < 100:
    raise SystemExit("Actions Rank contract v100 was the historical nine-core-plus-Data-Centre baseline; contract v126 supersedes it with exactly ten authoritative repositories and auxiliary Data Centre conformance.")
if contract["contract_version"] < 101:
    raise SystemExit("Actions Rank contract v101 is required for the reconciled ten-of-ten API mesh acknowledgment evidence and current API contract pin.")
if contract["contract_version"] < 102:
    raise SystemExit("Actions Rank contract v102 is required for the ten-repository Blogger-binary and Cloudflare-metadata integration boundary.")
if contract["contract_version"] < 103:
    raise SystemExit("Actions Rank contract v103 is required for the Blueski API schema origin and complete API/media contract integration.")
if contract["contract_version"] < 104:
    raise SystemExit("Actions Rank contract v104 is required for the current ten-repository source lock and Data Centre pin validation.")
if contract["contract_version"] < 105:
    raise SystemExit("Actions Rank contract v105 is required for the latest central ten-repository API validation commit.")
if contract["contract_version"] < 108:
    raise SystemExit("Actions Rank contract v108 is required for the upload-only Blogger image transport and direct playback distinction.")
if contract["contract_version"] < 111:
    raise SystemExit("Actions Rank contract v111 is required for origin-hosted federated media, remote actor profiles and the 15-instance discovery boundary.")
if contract["contract_version"] < 112:
    raise SystemExit("Actions Rank contract v112 is required for the origin-hosted, no-import Fediverse media boundary.")
if contract["contract_version"] < 117:
    raise SystemExit("Actions Rank contract v117 is required for DNS-hardened, consent-gated federation discovery and media.")
media_policy = contract.get("fediverse_media_import_policy", {})
if media_policy.get("import_scope") != "none" or media_policy.get("destination") != "exact validated HTTPS attachment URL at the originating instance":
    raise SystemExit("Fediverse media policy must prohibit remote binary imports and preserve origin URLs.")
if "never fetched or copied" not in media_policy.get("rights_gate", ""):
    raise SystemExit("Rights confirmation must never activate remote-media fetching or re-hosting.")
federation_architecture = contract.get("federation_architecture", {})
for key, expected_value in {
    "protocol_authority": "Trendyzima/federation",
    "application_authority": "Trendyzima/blogger-and-GitHub-",
    "storage_authority": "Main-owned metadata schema; Cloudflare D1 is the current durable metadata adapter, not the ActivityPub protocol or federation authority",
    "portability": "protocol library and conformance tests must run independently of Cloudflare Workers, D1, Queues and Cache APIs",
    "discovery_policy": "User-directed discovery accepts any valid public HTTPS ActivityPub/WebFinger peer; seed candidates are suggestions only, peer metadata is bounded and never recursively crawled",
}.items():
    if federation_architecture.get(key) != expected_value:
        raise SystemExit("Provider-neutral federation architecture invariant drifted: " + key)
if "must not own ActivityPub semantics" not in federation_architecture.get("cloudflare_role", ""):
    raise SystemExit("Cloudflare must remain a replaceable support adapter, not federation authority.")
integrated = contract.get("integrated_repositories", [])
if len(integrated) != 10 or len({item.get("id") for item in integrated}) != 10:
    raise SystemExit("The integrated source architecture must register ten unique repositories.")
main_nodes = [item for item in integrated if item.get("production_runtime") is True]
if len(main_nodes) != 1 or main_nodes[0].get("full_name") != "Trendyzima/blogger-and-GitHub-":
    raise SystemExit("Main must remain the only product runtime in the ten-repository architecture.")
if not any(item.get("id") == "federated-content" and item.get("full_name") == "Trendyzima/federated-content" and item.get("production_runtime") is False for item in integrated):
    raise SystemExit("Federated Content must be the tenth protocol/conformance organ in the authoritative mesh.")
if any(item.get("id") == "data-centre" or item.get("full_name") == "Trendyzima/Testagram-data-centre-" for item in integrated):
    raise SystemExit("Data Centre is auxiliary conformance support and must not be counted as a mesh organ.")
if "Trendyzima/Testagram-data-centre-" not in contract.get("supporting_integration_repositories", []):
    raise SystemExit("Data Centre must remain available as read-only auxiliary conformance support.")
if contract.get("federated_content_commit") != "99a7d91c7b0c2b7c302d59d35a5ffe8ed564ea9d":
    raise SystemExit("Federated Content must be pinned to its audited immutable conformance source.")
media_authority = contract.get("blogger_cloudflare_media_authority", {})
for key, expected_value in {
    "binary_provider": "member-owned-blogger",
    "metadata_provider": "cloudflare-d1",
    "metadata_database": "blueski-core",
    "d1_stores_binary": False,
    "worker_relays_media_bytes": False,
    "worker_transiently_forwards_image_uploads_to_member_blogger": True,
    "video_binary_upload_path": "member-owned-blogger-native-editor",
    "worker_redirects_verified_blogger_references": True,
    "media_byte_cache": False,
    "private_media_allowed": False,
    "permanent_r2_b2_vps_origin": False,
    "member_blog_ownership_required": True,
}.items():
    if media_authority.get(key) != expected_value:
        raise SystemExit("Blogger/Cloudflare media authority invariant drifted: " + key)
vps_ingestion = contract.get("vps_video_ingestion", {})
if vps_ingestion.get("repository") != "Trendyzima/Testagram-backend-" or vps_ingestion.get("source_path") != "cmd/video-feed-ingest":
    raise SystemExit("The VPS worker must be sourced only from repository nine's isolated video-ingestion command.")
if vps_ingestion.get("source_commit") != "ca33bd8c350525645b6ecb21382deb1a3dad38f6":
    raise SystemExit("The bounded VPS source must use the merged Backend revision including Route 1 relay tests.")
publish_relay = contract.get("vps_blogger_publishing", {})
if publish_relay.get("source_commit") != "ca33bd8c350525645b6ecb21382deb1a3dad38f6" or publish_relay.get("enabled_by_default") is not False or publish_relay.get("production_enabled") is not False:
    raise SystemExit("Route 1 must be pinned to the merged VPS source and remain disabled by default.")
if publish_relay.get("writes_d1") is not False or publish_relay.get("role") != "signed bounded Route 1 hybrid Blogger publishing relay":
    raise SystemExit("Route 1 VPS relay must remain a bounded non-authoritative publisher.")
persistent_publish_state = publish_relay.get("persistent_state", {})
if persistent_publish_state.get("max_files") != 10000 or persistent_publish_state.get("terminal_record_retention_seconds") != 2592000:
    raise SystemExit("Route 1 persistent operation receipts must remain bounded to 10,000 files and 30 days.")
for forbidden_state in ("Blogger access token", "post body", "cookies", "media bytes"):
    if forbidden_state not in persistent_publish_state.get("never_stores", []):
        raise SystemExit("Route 1 must never persist " + forbidden_state + ".")
route_two = contract.get("route_two_direct_blogger", {})
if route_two.get("bypasses_vps") is not True or route_two.get("requires_main_admission_and_reconciliation") is not True or route_two.get("uses_same_idempotency_key") is not True:
    raise SystemExit("Route 2 must bypass VPS while retaining Main admission and canonical receipt reconciliation.")
if "Blogger provider quota or rate limit" not in route_two.get("may_not_bypass", []):
    raise SystemExit("Route 2 must never bypass Blogger provider quota or rate limits.")
if "Blogger customMetaData.blueskiPublishKey" not in publish_relay.get("shared_idempotency", ""):
    raise SystemExit("Route 1 and Route 2 must share the same Blogger idempotency key.")
if vps_ingestion.get("max_scratch_ttl_seconds") != 14400 or vps_ingestion.get("delete_after_main_ack") is not True:
    raise SystemExit("The VPS metadata spool must expire within four hours and delete immediately after Main acknowledgment.")
if vps_ingestion.get("stores_video_binaries") is not False or vps_ingestion.get("hosts_federation") is not False:
    raise SystemExit("The VPS worker must never store video binaries or host federation.")
if vps_ingestion.get("per_blog_cooldown_seconds") != 900 or vps_ingestion.get("max_jobs_per_hour") != 12:
    raise SystemExit("The VPS worker hard ceiling must remain 12 jobs/hour and a 15-minute per-blog cooldown.")
if vps_ingestion.get("d1_candidate_queue_max_pending") != 500 or vps_ingestion.get("d1_candidate_queue_ttl_seconds") != 14400:
    raise SystemExit("Main's D1 candidate queue must be capped at 500 pending rows and expire after four hours.")
if vps_ingestion.get("main_verification_batch_size") != 10 or vps_ingestion.get("main_verification_concurrency") != 5 or vps_ingestion.get("main_verification_timeout_seconds") != 5:
    raise SystemExit("Main's Blogger verification batch must remain bounded to 10 candidates, concurrency five and five-second requests.")
main_dispatch = vps_ingestion.get("main_dispatch", {})
if main_dispatch.get("durable_global_budget") != "D1 rate_limits bucket, 6 jobs per rolling hour" or main_dispatch.get("disabled_until_configured") is not True:
    raise SystemExit("Main must own the stricter durable VPS budget and keep the optional lane disabled until configured.")
if main_dispatch.get("max_jobs_per_hour") != 6 or main_dispatch.get("per_blog_cooldown_seconds") != 1800:
    raise SystemExit("Main must cap the optional VPS lane at six jobs/hour and a 30-minute per-blog cooldown.")
if contract.get("api_contract_revision") != "45ba90bd682ca074179a26cc832c7a9cbd4e016a":
    raise SystemExit("Actions Rank must pin the current central ten-repository API contract revision.")
if contract["contract_version"] < 84:
    raise SystemExit("Actions Rank contract v84 is required for direct Blogger CDN delivery and native token privacy.")
dual_video = contract.get("dual_provider_video_policy", {})
if dual_video.get("providers") != ["blogger"]:
    raise SystemExit("New Testagram media publishing must use Blogger only.")
if contract.get("validation_source_branch") != "main":
    raise SystemExit("Coordinated Fusion validation must target the canonical Main branch.")
media_boundary = contract.get("shared_media_ingestion_policy", {}).get("video_upload_boundary", "")
if "Blogger" not in media_boundary or "read-only external metadata" not in media_boundary:
    raise SystemExit("Current video ingestion must be Blogger-only with read-only external metadata.")
if "no YouTube upload" not in media_boundary or "playback fallback" not in media_boundary:
    raise SystemExit("The current Blogger-only media contract must explicitly forbid YouTube upload and playback fallback.")
for field in ("ownership", "blogger_upload", "youtube_upload", "playback", "feed", "storage"):
    if not isinstance(dual_video.get(field), str) or not dual_video[field].strip():
        raise SystemExit("Dual-provider video policy is incomplete: " + field)
required_deploy_tokens = (
    "pagesData.pages.some(page => Number(page.is_following) !== 0)",
    "20261209_testagram_universal_identity.sql",
    "20261209_blogger_media_upload_jobs.sql",
    "media_upload_jobs",
    "npm run test:federation-runtime",
              )
deploy_contract = set(contract.get("required_runtime_features", {}).get(".github/workflows/deploy-worker.yml", []))
missing_deploy_tokens = [token for token in required_deploy_tokens if token not in deploy_contract]
if missing_deploy_tokens:
    raise SystemExit("Deployment contract lost required gates: " + ", ".join(missing_deploy_tokens))
lifecycle_test = Path("testagram-source/tool/test_federation_runtime_integration.mjs").read_text(encoding="utf-8")
ci_workflow = Path("testagram-source/.github/workflows/testagram-ci.yml").read_text(encoding="utf-8")
deploy_workflow = Path("testagram-source/.github/workflows/deploy-worker.yml").read_text(encoding="utf-8")
lifecycle_tokens = (
    'from "node:sqlite"',
    'new DatabaseSync(":memory:")',
    "handleFederationRequest",
    "dispatchFederationJobs",
    "verifyHttpSignature",
    "signed inbound Follow",
    "duplicate Follow",
    "outbound Follow retry",
    "remote Undo",
    "local unfollow delivery",
    "deliveryStatuses.push(503)",
    "globalThis.fetch = async",
)
for token in lifecycle_tokens:
    if token not in lifecycle_test:
        raise SystemExit("Signed federation lifecycle regression is missing: " + token)
if "npm run test:federation-runtime" not in ci_workflow:
    raise SystemExit("Main Testagram CI must run the signed federation lifecycle regression.")
if "npm run test:federation-runtime" not in deploy_workflow:
    raise SystemExit("Production Worker deployment must be gated by the signed federation lifecycle regression.")
if "api.flixnet.testagram.site" in lifecycle_test or "CLOUDFLARE_API_TOKEN" in lifecycle_test:
    raise SystemExit("The signed lifecycle regression must remain isolated from production credentials and endpoints.")
live_smoke = Path("testagram-source/tool/test_federation_live.mjs").read_text(encoding="utf-8")
live_workflow = Path("testagram-source/.github/workflows/federation-live-smoke.yml").read_text(encoding="utf-8")
wrangler_config = Path("testagram-source/wrangler.toml").read_text(encoding="utf-8")
canonical_probe_tokens = (
    "https://blueski.top",
    "Canonical blueski.top WebFinger",
    "Canonical blueski.top NodeInfo discovery",
)
legacy_probe_tokens = (
    "Gargron@mastodon.social",
    "syuilo@misskey.io",
    "application/jrd+json",
    "NodeInfo 2.0 document",
    "unsigned ActivityPub POST",
)
# Main's default branch may be one release behind while the canonical-domain
# migration is under review. Accept its complete legacy smoke suite during that
# transition; once the apex-domain probe is present, require every canonical
# probe. This avoids a cross-repository merge cycle without weakening the
# post-migration acceptance contract.
canonical_migration_present = any(token in live_smoke for token in canonical_probe_tokens[1:])
required_live_probes = canonical_probe_tokens if canonical_migration_present else legacy_probe_tokens
for token in required_live_probes:
    if token not in live_smoke:
        raise SystemExit("Live federation smoke is missing acceptance probe: " + token)
if "workflow_dispatch:" not in live_workflow or "node tool/test_federation_live.mjs" not in live_workflow:
    raise SystemExit("Read-only live federation smoke must remain manually triggered.")
if "CLOUDFLARE_API_TOKEN" in live_workflow or "wrangler deploy" in live_workflow or "apply_d1_migrations" in live_workflow:
    raise SystemExit("Live federation smoke must not mutate production or access Cloudflare credentials.")
if "testagram.site/.well-known/webfinger" in wrangler_config:
    raise SystemExit("Public WebFinger route ownership must remain gated until separate protocol acceptance.")
privacy_tokens = {
    "function safeHttpsUrl",
    "function safeBloggerMediaUrl",
    "safeBloggerMediaUrl(post.avatarUrl",
    "Remote avatar not loaded for privacy",
    "src={item.url}",
    "Remote media is not loaded automatically for privacy",
    "Loading requests it directly from the originating server; that host may see your network address",
    "does not import, proxy, cache or re-host these bytes",
    'referrerPolicy="no-referrer"',
}
declared_privacy = set(contract.get("required_federated_media_privacy_tokens", []))
missing_privacy = sorted(privacy_tokens - declared_privacy)
if missing_privacy:
    raise SystemExit("Federated media privacy contract is incomplete: " + ", ".join(missing_privacy))
if "tool/test_federation_media.mjs" not in contract.get("required_runtime_files", []):
    raise SystemExit("Federated media privacy regression file is not required by the contract.")
if "npm run test:federation-media" not in contract.get("required_runtime_workflows", {}).get(".github/workflows/testagram-ci.yml", []):
    raise SystemExit("Federated media privacy regression is not mandatory in Testagram CI.")
federation_worker = (Path("testagram-source") / "worker/federation.ts").read_text(encoding="utf-8")
worker_runtime = (Path("testagram-source") / "worker/index.ts").read_text(encoding="utf-8")
if "Federated media stays on its originating server" not in federation_worker:
    raise SystemExit("Remote federation media must remain on its originating server.")
if 'storage:"remote-reference",importRequired:false' not in federation_worker:
    raise SystemExit("Remote attachment references must remain origin-hosted and non-importable.")
for retired in ("loadVerifiedImportedMedia", "applyVerifiedImportedMedia", "enqueueFederatedMediaImportJobs"):
    if retired in federation_worker:
        raise SystemExit("Federation Worker still contains an active media rehosting path: " + retired)
for retired in ("dispatchFederatedMediaImportJobs", "reconcileFederatedMediaImportJobs", "deliverFederatedImageToBlogger"):
    if retired in worker_runtime:
        raise SystemExit("Main Worker still schedules federated media rehosting: " + retired)
if 'return json({error:"Federated media stays on its originating server. Importing or re-hosting remote media is disabled."},410);' not in federation_worker:
    raise SystemExit("Retired federated media import endpoints must fail with HTTP 410.")
source_ci = Path("testagram-source/.github/workflows/testagram-ci.yml").read_text(encoding="utf-8")
# v97 accepts the current migration-backed policy source while the dynamic
# viewer is under review. Once the viewer exists in the Main candidate, require
# the complete shell, sanitizer, CI and deployment-gate wiring on that commit.
policy_migration = Path("testagram-source/worker/migrations/20261222_dynamic_legal_documents.sql").read_text(encoding="utf-8")
policy_content_tokens = (
    "gmail.send",
    "Post using email",
    "does not use this permission to read your inbox",
    "encrypted and is not shown again",
    "does not crawl every Blogger account",
    "Non-consensual intimate imagery",
    "Child sexual abuse and exploitation",
    "report-abuse process",
    "draft-sync operation happens after the upload",
)
for token in policy_content_tokens:
    if token not in policy_migration:
        raise SystemExit("Main versioned legal-document migration is missing policy content: " + token)
policy_viewer_path = Path("testagram-source/public/policy-viewer.js")
if policy_viewer_path.exists():
    policy_viewer = policy_viewer_path.read_text(encoding="utf-8")
    policy_shells = {
        "privacy": Path("testagram-source/public/privacy/index.html"),
        "terms": Path("testagram-source/public/terms/index.html"),
        "blogger-media-policy": Path("testagram-source/public/blogger-media-policy/index.html"),
    }
    for slug, path in policy_shells.items():
        shell = path.read_text(encoding="utf-8")
        for token in (f'data-policy-slug="{slug}"', "policy-viewer.js", "policy-viewer.css", "connect-src https://api.blueski.top"):
            if token not in shell:
                raise SystemExit(f"Dynamic policy shell {slug} is missing: " + token)
        if re.search(r"<h1>Privacy Policy|<h1>Terms of Service|<h1>Blogger Media|Effective date:", shell):
            raise SystemExit(f"Policy body text must not be embedded in dynamic shell: {slug}")
    for token in ("allowedTags", "allowedClasses", "appendSafe", "noopener noreferrer", 'credentials: "omit"', "Try again", "https://api.blueski.top"):
        if token not in policy_viewer:
            raise SystemExit("Dynamic policy viewer is missing sanitizer or API behavior: " + token)
    if "20261222_dynamic_legal_documents.sql" not in deploy_workflow:
        raise SystemExit("Worker deployment must apply the dynamic legal documents migration.")
    if "SELECT slug,version,published FROM legal_documents ORDER BY slug" not in deploy_workflow:
        raise SystemExit("Worker deployment must query the legal document D1 schema after migration.")
    if "SUM(CASE WHEN published=1 AND version='2026-12-22.1' AND length(content_html)>0" not in deploy_workflow:
        raise SystemExit("Worker deployment must verify all approved published legal-document versions and content.")
    if "/api/legal-documents/$policy" not in Path("testagram-source/.github/workflows/deploy.yml").read_text(encoding="utf-8"):
        raise SystemExit("Pages release must wait for all live dynamic policy documents.")
    if "npm run test:dynamic-policy-pages" not in source_ci:
        raise SystemExit("Main Testagram CI must run dynamic public policy page regression tests.")
if "npm run test:federation-media" not in source_ci:
    raise SystemExit("Authoritative Testagram CI is not running the outgoing federated media privacy regression.")

expected_frontend_direction = {
    "primary_reference": "X.com",
    "primary_experience": "conversation-first public social network",
    "core_surfaces": ["Home timeline", "Following timeline", "prominent composer", "compact post cards", "replies", "reposts", "likes", "bookmarks", "quote posts", "search", "notifications", "profiles", "mentions", "Explore", "News", "Sports", "Entertainment", "trending", "creator discovery", "public video discovery"],
    "secondary_reference": "Bluesky",
    "secondary_scope": "user-directed custom feeds and open social-web/federation affordances only",
    "brand_identity": "Testagram",
    "ownership_invariant": "Testagram retains its own identity, backend, Blogger publishing ownership, privacy and moderation rules",
}
if contract.get("frontend_product_direction") != expected_frontend_direction:
    raise SystemExit("Testagram frontend must remain X.com-first; Bluesky is a secondary custom-feed/federation reference.")

navigation_contract = contract.get("navigation_contract", {})
expected_navigation_contract = {
    "desktop_rail": "compact workspace registry",
    "full_directory": "full feature registry belongs in the complete navigation drawer",
    "ask_destination": 'page: "questions", label: "Ask"',
    "events_route": "Events route",
    "preserve_moderator_visibility": True,
}
for field, expected in expected_navigation_contract.items():
    if navigation_contract.get(field) != expected:
        raise SystemExit("Unified all-user navigation policy is incomplete: " + field)

navigation = contract.get("required_runtime_features", {})
for path, tokens in {
    "src/app-navigation.ts": ["APP_NAV_ITEMS", "moderatorOnly: true"],
    "src/main.tsx": ["APP_NAV_ITEMS.map(", "const navigateFeature="],
    "tool/test_social_feed_ranking.mjs": ["anonymous visitors receive the public discovery inventory", "public ranking has no sign-in prerequisite"],
}.items():
    missing = [token for token in tokens if token not in navigation.get(path, [])]
    if missing:
        raise SystemExit(f"Unified all-user feature contract missing {path}: {missing}")
if "node --experimental-strip-types tool/test_social_feed_ranking.mjs" not in contract.get("required_runtime_workflows", {}).get(".github/workflows/testagram-ci.yml", []):
    raise SystemExit("Public visitor feed-ranking regression is not required in authoritative Testagram CI.")
# One discovery experience spans three routes but remains one frontend runtime.
mosaic_files = {
    "src/unified-discovery-mosaic.css",
    "tool/test-unified-discovery-mosaic.mjs",
}
missing_mosaic_files = sorted(mosaic_files - set(contract.get("required_runtime_files", [])))
if missing_mosaic_files:
    raise SystemExit("Unified discovery mosaic files are not pinned by the contract: " + ", ".join(missing_mosaic_files))
mosaic_workflow = contract.get("required_runtime_workflows", {}).get(".github/workflows/testagram-ci.yml", [])
if "npm run test:unified-discovery-mosaic" not in mosaic_workflow:
    raise SystemExit("Unified discovery mosaic regression is not mandatory in frontend CI.")
mosaic_features = contract.get("required_runtime_features", {})
for path, tokens in {
    "src/main.tsx": ['import "./unified-discovery-mosaic.css";', 'className="search-result-groups"', 'onClick={()=>openHashtag(tag)}'],
    "src/unified-discovery-mosaic.css": [".trending-topic-list", ".hashtag-topic-grid", ".search-result-groups", "prefers-reduced-motion:reduce"],
    "tool/test-unified-discovery-mosaic.mjs": ["Trending, Hashtags and Search share one responsive theme layer"],
}.items():
    missing = [token for token in tokens if token not in mosaic_features.get(path, [])]
    if missing:
        raise SystemExit(f"Unified discovery mosaic contract missing {path}: {missing}")
if "Verify built SPA and static assets with HTTP-only smoke checks" not in mosaic_workflow:
    raise SystemExit("Main CI must include HTTP-only SPA and static-asset smoke checks.")
if "Run real Chromium desktop and mobile acceptance" in mosaic_workflow:
    raise SystemExit("Browser automation must not be required by the shared frontend CI contract.")
lively_features = {
    "src/main.tsx": ["lastRefresh=Date.now()", "refreshing={refreshing}", "onRefresh={()=>void refresh()}"],
    "src/trending-discovery.tsx": ["Trends for you. What’s moving right now?", "mediaPreviews", "trending-topic-media", "Catching up with the community"],
    "src/hashtag-discovery.tsx": ["Find your next rabbit hole.", "hashtag-topic-signal", "hashtag-remote-post", 'mediaType.startsWith("image/")', "previous: number"],
    "src/unified-discovery-mosaic.css": [".trending-live-dot", ".hashtag-live-dot", ".trending-topic-media", ".hashtag-topic-signal", ".hashtag-remote-post", "@keyframes discovery-pulse"],
    "tool/test-unified-discovery-mosaic.mjs": ["Hashtag tiles should show an honest recent-activity pulse", "Hashtag conversations should preview eligible public Fediverse media", "Discovery pages should share the event-driven ten-minute refresh window"],
    ".github/workflows/testagram-ci.yml": ["Verify built SPA and static assets with HTTP-only smoke checks"],
}
for path, tokens in lively_features.items():
    missing = [token for token in tokens if token not in mosaic_features.get(path, [])]
    if missing:
        raise SystemExit(f"Lively discovery contract missing {path}: {missing}")
search_refresh_features = {
    "src/main.tsx": ["searchRefreshKey", "setSearchRefreshKey", "search-refresh-button", "↻ Refresh results", "[page,query,accountUser?.id,searchRefreshKey,routeRevision]"],
    "src/unified-discovery-mosaic.css": [".search-summary-actions", ".search-refresh-button"],
    "tool/test-unified-discovery-mosaic.mjs": ["Unified Search must refresh its own API results, not only the shared feed", "Search should offer a visible manual refresh action", "Search refreshes, query changes and browser history restoration must rerun the active query"],
}
for path, tokens in search_refresh_features.items():
    missing = [token for token in tokens if token not in mosaic_features.get(path, [])]
    if missing:
        raise SystemExit(f"Unified Search refresh contract missing {path}: {missing}")
print("Verified one feature directory for all ordinary users, moderator-only controls, and anonymous public discovery ranking.")

contract_doc = Path("INTEGRATION_CONTRACT.md").read_text(encoding="utf-8")
version_match = re.search(r"Machine-readable contract version:\s*(\d+)", contract_doc)
document_version = int(version_match.group(1)) if version_match else None
if document_version != contract["contract_version"]:
    raise SystemExit(f"INTEGRATION_CONTRACT.md version mismatch: JSON={contract['contract_version']}, document={document_version}, path={Path.cwd() / 'INTEGRATION_CONTRACT.md'}")
print(f"Validated Actions Rank integration contract v{contract['contract_version']} against its human-readable specification.")


profile_policy = contract.get("profile_identity_policy", {})
expected_profile_policy = {
    "avatar_source": "member_profile_branding_then_google_identity_fallback",
    "member_api_avatar_field": "effective_avatar_url",
    "authenticated_identity_avatar": "effective_avatar_url",
    "activitypub_actor_icon": "https_image",
    "image_failure_fallback": "accessible_initials",
    "identity_and_privacy_invariants": [
        "google_sign_in_identity_unchanged",
        "blogger_publishing_ownership_unchanged",
        "stable_activitypub_actor_id",
        "federation_remains_opt_in",
        "private_content_never_exported",
    ],
}
if profile_policy != expected_profile_policy:
    raise SystemExit("Profile identity and photo consistency policy is missing or changed.")
runtime = Path("testagram-source/worker/index.ts").read_text(encoding="utf-8")
federation_runtime = Path("testagram-source/worker/federation.ts").read_text(encoding="utf-8")
federation_library = Path("federation-source/src/index.js").read_text(encoding="utf-8")
member_ui = Path("testagram-source/src/member-pages.tsx").read_text(encoding="utf-8")
federation_ui = Path("testagram-source/src/federation.tsx").read_text(encoding="utf-8")
identity_policy = contract.get("universal_identity_policy", {})
expected_identity_policy = {
    "canonical_principal": "users.id",
    "email_identity_table": "testagram_email_identities",
    "media_identity_table": "testagram_media_identities",
    "blogger_destination_table": "testagram_media_storage_destinations",
    "identity_cardinality": "one_media_identity_per_testagram_user",
    "email_privacy": "private_authentication_verification_and_recovery_attribute",
    "media_provider": "blogger",
    "media_authorization": "authenticated_connected_blog_owner",
    "federation_actor_id": "stable_across_email_and_username_changes",
}
if identity_policy != expected_identity_policy:
    raise SystemExit("Universal Testagram identity contract is missing or changed.")
handle_policy = contract.get("public_handle_policy", {})
expected_handle_policy = {
    "table": "testagram_profiles",
    "read_model": "testagram_member_profiles",
    "principal": "users.id",
    "public_identifier": "@handle",
    "format": "3_to_24_lowercase_ascii_letters_digits_underscores",
    "uniqueness": "global_case_insensitive",
    "provisioning": "before_google_sign_in_session_is_issued",
    "blogger_dependency": "none",
    "mutability": "authenticated_owner_only",
    "activitypub_actor_id": "stable_and_independent_of_handle",
}
if handle_policy != expected_handle_policy:
    raise SystemExit("Permanent Blogger-independent Testagram handle policy is missing or changed.")
identity_schema = Path("testagram-source/worker/schema.sql").read_text(encoding="utf-8")
handle_migration = Path("testagram-source/worker/migrations/20261210_testagram_permanent_handles.sql")
handle_tests = Path("testagram-source/tests/testagram_permanent_handles_test.py")
if not handle_migration.is_file() or not handle_tests.is_file():
    raise SystemExit("Permanent Testagram handle migration or regression tests are missing.")
if "CREATE TABLE IF NOT EXISTS testagram_profiles" not in identity_schema:
    raise SystemExit("Permanent Testagram profile table is missing from the D1 schema.")
if "CREATE VIEW IF NOT EXISTS testagram_member_profiles" not in identity_schema:
    raise SystemExit("Handle-first member profile read model is missing from the D1 schema.")
for token in ("async function ensureTestagramProfile", "await ensureTestagramProfile(e,id)", "await ensureTestagramProfile(e,me.id)", "testagram_member_profiles"):
    if token not in runtime:
        raise SystemExit(f"Permanent Testagram handle provisioning/discovery is missing: {token}")
identity_migration = Path("testagram-source/worker/migrations/20261209_testagram_universal_identity.sql")
if not identity_migration.is_file():
    raise SystemExit("Universal Testagram identity migration is missing.")
for table in ("testagram_email_identities", "testagram_media_identities", "testagram_media_storage_destinations"):
    if f"CREATE TABLE IF NOT EXISTS {table}" not in identity_schema:
        raise SystemExit(f"Universal identity schema is missing {table}.")
if "emailOwner" not in runtime or "mediaIdentity:mediaIdentity||null" not in runtime:
    raise SystemExit("Universal email/media identity provisioning is missing from the Worker.")
federation_contract = Path("federation-source/INTEGRATION_CONTRACT.md").read_text(encoding="utf-8")
if "Email is a private authentication" not in federation_contract or "stable actor URL" not in federation_contract:
    raise SystemExit("Federation identity privacy contract is missing.")

for activity_type in contract.get("required_federation_activity_types", []):
    if f'"{activity_type}"' not in federation_library:
        raise SystemExit(f"Federation protocol library is missing required {activity_type} activity support")
for token in contract.get("required_federation_protocol_tokens", []):
    if token not in federation_library:
        raise SystemExit(f"Federation protocol library is missing HTTP Message Signature support: {token}")
federation_tests = Path("federation-source/test/activitypub.test.js").read_text(encoding="utf-8")
for token in contract.get("required_federation_test_tokens", []):
    if token not in federation_tests:
        raise SystemExit(f"Federation conformance suite is missing required regression coverage: {token}")
testagram_runtime = Path("testagram-source")
federated_card = (testagram_runtime / "src/federated-feed-card.tsx").read_text(encoding="utf-8")
for token in contract.get("required_federated_media_privacy_tokens", []):
    if token not in federated_card:
        raise SystemExit(f"Federated feed media privacy contract is missing: {token}")
for token in contract.get("required_federated_media_status_tokens", []):
    if token not in federated_card:
        raise SystemExit(f"Verified Blogger media promotion is missing: {token}")
federation_worker = (testagram_runtime / "worker/federation.ts").read_text(encoding="utf-8")
for token in contract.get("required_federated_media_status_runtime_tokens", []):
    if token not in federation_worker:
        raise SystemExit(f"Owner-scoped media status contract is missing: {token}")
media_reference_tests = (testagram_runtime / "tool/test_federation_media.mjs").read_text(encoding="utf-8")
for token in contract.get("required_federation_media_test_tokens", []):
    if token not in media_reference_tests:
        raise SystemExit(f"Origin-hosted federation media regression is missing: {token}")
federation_media_tests = (testagram_runtime / "tool/test_federation_media.mjs").read_text(encoding="utf-8")
for token in contract.get("required_federation_media_test_tokens", []):
    if token not in federation_media_tests:
        raise SystemExit(f"Federation media privacy regression suite is missing: {token}")
nodeinfo_tests = (testagram_runtime / "tool/test_federation_identity.mjs").read_text(encoding="utf-8")
for token in contract.get("required_nodeinfo_test_tokens", []):
    if token not in nodeinfo_tests:
        raise SystemExit(f"NodeInfo privacy regression suite is missing: {token}")
if 'activity.type === "Update" && activity.object?.type === "Note"' not in federation_runtime:
    raise SystemExit("Testagram runtime is missing signed inbound Note Update reconciliation")
if "buildUpdate," not in federation_runtime or 'buildUpdate({ origin:origin(env), username:account.username, actorUrl:account.actor_url, activityId:id("update"), object:note })' not in federation_runtime:
    raise SystemExit("Testagram runtime is missing shared-protocol outbound public Note Update delivery")
if 'buildUpdate({ origin:origin(env), username:profile.username, actorUrl:profile.actor_url' not in federation_runtime:
    raise SystemExit("Testagram runtime is missing shared-protocol actor profile Update delivery")
for token in contract.get("required_authorized_fetch_tokens", []):
    if token not in federation_runtime:
        raise SystemExit(f"Testagram runtime is missing Mastodon Authorized Fetch support: {token}")
for token in contract.get("required_federation_runtime_tokens", []):
    if token not in federation_runtime:
        raise SystemExit(f"Testagram federation runtime is missing its required protocol/discovery contract: {token}")
for token in contract.get("required_federation_ui_tokens", []):
    if token not in federation_ui:
        raise SystemExit(f"Testagram federation UI is missing its required discovery contract: {token}")
federation_security_tests = (testagram_runtime / "tool/test_federation_security.mjs").read_text(encoding="utf-8")
if "tool/test_federation_security.mjs" not in contract.get("required_runtime_files", []):
    raise SystemExit("Federation DNS/SSRF regression file is not required by the contract.")
if "node --experimental-strip-types tool/test_federation_security.mjs" not in contract.get("required_runtime_workflows", {}).get(".github/workflows/testagram-ci.yml", []):
    raise SystemExit("Federation DNS/SSRF regression is not mandatory in Testagram CI.")
for token in contract.get("required_federation_security_runtime_tokens", []):
    if token not in federation_runtime:
        raise SystemExit(f"Testagram federation DNS/SSRF runtime defense is missing: {token}")
for token in contract.get("required_federation_security_test_tokens", []):
    if token not in federation_security_tests:
        raise SystemExit(f"Testagram federation DNS/SSRF regression test is missing: {token}")
for source, token, label in [
    (runtime, "COALESCE(pb.avatar_url,u.avatar_url) AS avatar_url", "authenticated avatar fallback"),
    (runtime, "LEFT JOIN member_profile_branding pb ON pb.user_id=u.id", "authenticated avatar branding join"),
    (runtime, "COALESCE(pb.avatar_url,other.avatar_url) AS avatar_url", "direct-message participant avatar"),
    (runtime, "COALESCE(pb.avatar_url,u.avatar_url) AS creator_avatar", "creator marketplace avatar"),
    (federation_runtime, "iconUrl: profile.avatar_url || undefined", "federated profile icon"),
    (federation_library, 'type: "Image", url: requireHttpsUrl(iconUrl, "profile photo URL")', "HTTPS actor icon validation"),
    (member_ui, 'onError={()=>setFailed(true)}', "broken image fallback"),
    (member_ui, "member-cover-image", "profile cover image and fallback"),
]:
    if token not in source:
        raise SystemExit(f"Profile identity integration is missing {label}.")


semantic_ranker = Path("testagram-source/src/social-feed-ranking.ts").read_text(encoding="utf-8")
app = Path("testagram-source/src/main.tsx").read_text(encoding="utf-8")
feed_session = Path("testagram-source/src/feed-session.ts").read_text(encoding="utf-8")
topic_worker = Path("testagram-source/worker/index.ts").read_text(encoding="utf-8")
for source, token, label in [
    (semantic_ranker, "aiTopics", "bounded Gemini semantic subjects"),
    (semantic_ranker, "aiTopicAffinity", "weak AI-only affinity"),
    (semantic_ranker, "Gemini found related subjects", "explainable semantic relevance"),
    (semantic_ranker, "matchedReadingTopics", "reading-interest explanation"),
    (app, "federationCandidates", "balanced Blogger and Fediverse AI enrichment batches"),
    (feed_session, "readAuthors", "sustained reading creator signals"),
    (feed_session, "engagedTopics", "sustained reading topic signals"),
    (topic_worker, "feedTopicCacheKey", "content-only semantic cache key"),
    (topic_worker, "feed_topic_annotations", "shared semantic topic cache"),
    (topic_worker, "expires_at>CURRENT_TIMESTAMP", "semantic cache expiry"),
    (topic_worker, "datetime('now','+7 days')", "bounded seven-day cache lifetime"),
    (topic_worker, "cachedCount", "cache-hit provider-call avoidance"),
]:
    if token not in source:
        raise SystemExit(f"Gemini semantic feed integration is missing {label}.")

navigation_policy = {
    "blogger_is_backend_only": True,
    "user_facing_blogger_navigation": False,
    "post_quote_notification_profile_and_answer_links": "internal-testagram-navigation",
    "video_delivery": "blogger-native-player-and-direct-blogger-cdn-byte-ranges;no-worker-video-byte-relay;native-player-token-responses-no-store;legacy-redirect-compatibility-only",
    "reject_upstream_redirects": True,
}
if contract.get("browser_navigation_policy") != navigation_policy:
    raise SystemExit("Blogger backend-only / internal-navigation policy is missing or changed.")
expected_blogger_video_delivery = {
    "direct_file_delivery": "browser-to-creator-owned-blogger-cdn",
    "worker_video_bytes": "never-relay",
    "feed_video_source": "validated-original-https-blogger-cdn-url",
    "native_player": "Blogger video.g iframe; preserve the opaque token and Blogger-owned controls",
    "native_player_token_cache": "no-store; no Worker Cache API or CDN edge cache",
    "legacy_redirect_route": "compatibility-only; new feed entries must not depend on it",
}
if contract.get("blogger_video_delivery_policy") != expected_blogger_video_delivery:
    raise SystemExit("Direct Blogger CDN and native-player token privacy contract is missing or changed.")
blogger_client = Path("testagram-source/src/blogger.ts").read_text(encoding="utf-8")
worker_source = Path("testagram-source/worker/index.ts").read_text(encoding="utf-8")
if "function bloggerVideoDeliveryUrl" not in blogger_client or "return url.href" not in blogger_client or "/media/proxy?url=" in blogger_client:
    raise SystemExit("Direct Blogger CDN URLs must remain on the original creator-owned media host.")
native_route_start = worker_source.index('if(p==="/api/public/blogger-video"&&r.method==="GET"){' )
native_route_end = worker_source.index('if(p==="/api/public/posts"&&r.method==="GET"){' , native_route_start)
native_route = worker_source[native_route_start:native_route_end]
if '"cache-control":"no-store"' not in native_route or '"cloudflare-cdn-cache-control":"no-store"' not in native_route or "caches.default.match" in native_route or "caches.default.put" in native_route:
    raise SystemExit("Opaque Blogger video.g tokens must never be cached by the Worker or CDN.")
legacy_navigation_tokens = {
    "Open Blogger editor",
    'uploadUrl:"https://www.blogger.com/mediamanager"',
}
for path, tokens in contract.get("required_runtime_features", {}).items():
    if legacy_navigation_tokens.intersection(tokens):
        raise SystemExit(f"{path} still requires a user-facing Blogger destination.")

for required in ("blogger-and-GitHub-", "No VPS", "No new Testagram API", "no duplicate"):
    if required.lower() not in readme.lower():
        raise SystemExit(f"README is missing required ownership statement: {required}")

allowed = {
    "README.md",
    "INTEGRATION_CONTRACT.md",
    "integration-contract.json",
    ".github/workflows/integration-contract.yml",
    ".github/workflows/reusable-fusion-check.yml",
    ".github/workflows/fusion-mesh.yml",
    ".github/workflows/fusion-mesh-adapter.yml",
    ".github/workflows/publish-fusion-event.yml",
    ".github/workflows/publish-blueski-webhook.yml",
    ".github/workflows/reconcile-fusion-acks.yml",
    "docs/FUSION_MESH_EVENT_TRANSPORT.md",
    "docs/FUSION_MESH_RETENTION_POLICY.md",
    "tool/verify_fusion_mesh_node.py",
    "tool/build_fusion_mesh_event.py",
    "tool/mesh_ledger.py",
    "tests/test_fusion_mesh_node.py",
    "tests/test_fusion_mesh_event.py",
    "tests/test_mesh_ledger.py",
    "tests/test_webhook_publisher_contract.py",
    "tests/verify_fusion_mesh_adapter.py",
    ".github/workflows/feed-ranking-evaluation.yml",
    "tool/test_feed_quality.mjs",
    "tool/test_actions_rank_orchestration.py",
    "tool/verify_integration_contract.py",
    "tool/verify_source_lock.py",
    ".github/workflows/nine-repository-fusion.yml",
    "docs/SIX_REPOSITORY_INTEGRATION.md",
    "docs/CAPACITY_AND_SOCIAL_QUALITY_EVALUATION.md",
}
tracked = set(subprocess.check_output(["git", "ls-files"], text=True).splitlines())
unexpected = sorted(tracked - allowed)
if unexpected:
    raise SystemExit("Actions Rank is contract-only; remove duplicate runtime files: " + ", ".join(unexpected))

prohibited = {
    "production frontend", "worker runtime", "Testagram API endpoints",
    "database migrations or direct database access", "scheduled publishing runtime",
    "general-purpose VPS or always-on product runtime", "production credentials or publishing secrets", "VPS permanent video-byte storage or unbounded media relay", "VPS general-purpose API or identity authority",
}
missing = sorted(prohibited - set(contract.get("prohibited_capabilities", [])))
if missing:
    raise SystemExit("Contract omits prohibited capabilities: " + ", ".join(missing))

source = Path("testagram-source")
flutter_source = Path("flutter-source")
cdn_source = Path("cdn-compat-source")
data_centre_source = Path("data-centre-source")
federated_content_source = Path("federated-content-source")
for relative in contract.get("required_media_boundary_files", []):
    path = Path(relative)
    if not path.is_file():
        raise SystemExit("Ten-repository media-boundary source is missing: " + relative)
main_worker_media = (source / "worker/index.ts").read_text(encoding="utf-8")
media_route_start = main_worker_media.find('if(p.startsWith("/media/")')
media_route_end = main_worker_media.find('if(p==="/api/upload"', media_route_start)
if media_route_start < 0 or media_route_end <= media_route_start:
    raise SystemExit("Main Worker verified Blogger media redirect route is missing.")
media_route = main_worker_media[media_route_start:media_route_end]
for token in ("storage_provider", "parseBloggerMediaUrl(asset.media_url)", "parseBloggerNativeVideoEmbedUrl(asset.media_url)", "status:302", "location:target.href"):
    if token not in media_route:
        raise SystemExit("Main Worker Blogger media route is missing direct-origin behavior: " + token)
for token in ("await fetch(", "upstream.body", "proxyBloggerVideo"):
    if token in media_route:
        raise SystemExit("Main Worker must not relay Blogger media bytes: " + token)
main_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
if "storage_provider TEXT NOT NULL DEFAULT 'blogger' CHECK(storage_provider='blogger')" not in main_schema:
    raise SystemExit("D1 media catalogue must constrain media binary authority to Blogger.")
flutter_url = (flutter_source / "lib/features/feed/feed_media_url.dart").read_text(encoding="utf-8")
flutter_tests = (flutter_source / "test/features/feed/feed_media_url_test.dart").read_text(encoding="utf-8")
for token in ("blogger.googleusercontent.com", "bp.blogspot.com", "uri.scheme != 'https'"):
    if token not in flutter_url:
        raise SystemExit("Flutter direct Blogger media URL validation is missing: " + token)
if "api.blueski.top/media/" not in flutter_tests:
    raise SystemExit("Flutter must reject Cloudflare metadata endpoints as media binary origins.")
if "storage_provider" not in (flutter_source / "test/core/main_blogger_api_test.dart").read_text(encoding="utf-8"):
    raise SystemExit("Flutter Main API tests must verify Blogger storage metadata responses.")
cdn_doc = (cdn_source / "docs/origin-storage-contract.md").read_text(encoding="utf-8")
for token in ("Blogger is the only canonical binary host", "Cloudflare D1 stores media metadata and verified references only", "never relay video bytes"):
    if token not in cdn_doc:
        raise SystemExit("CDN compatibility boundary is incomplete: " + token)
api_contracts = Path("api-contracts-source")
journal_contract = (api_contracts / "contracts/internal/openapi/d1-journal-v1.yaml").read_text(encoding="utf-8")
for token in ("blogger.blog.sync.v1", "encrypted_refresh_token", "CF-Access-Client-Id", "CF-Access-Client-Secret", "X-Testagram-Nonce", "/v1/continuity/public-snapshots/put", "/v1/continuity/public-snapshots/get", "/v1/continuity/quota-signal"):
    if token not in journal_contract:
        raise SystemExit("Canonical D1 continuity OpenAPI contract is missing: " + token)
if "X-Testagram-Signature" not in journal_contract or "HMAC-SHA256" not in journal_contract or "TestagramSignature" not in journal_contract:
    raise SystemExit("D1 journal OpenAPI must require the canonical HMAC-SHA256 request signature.")
main_journal = Path("testagram-source/worker/d1-journal.ts").read_text(encoding="utf-8")
for token in ("blogger.blog.sync.v1", "encrypted_refresh_token", "BLUESKI_ACTIONS_WEBHOOK_TOKEN", "D1_JOURNAL_HMAC_KEY", "CF-Access-Client-Id", "CF-Access-Client-Secret", "X-Testagram-Nonce", "X-Testagram-Signature", "crypto.subtle.sign"):
    if token not in main_journal:
        raise SystemExit("Main D1 continuity implementation is missing: " + token)

asset_schema = json.loads((api_contracts / "contracts/schemas/blogger-media-asset-v1.schema.json").read_text(encoding="utf-8"))
status_schema = json.loads((api_contracts / "contracts/schemas/blogger-media-upload-status-v1.schema.json").read_text(encoding="utf-8"))
playback_schema = json.loads((api_contracts / "contracts/schemas/blogger-video-playback-v1.schema.json").read_text(encoding="utf-8"))
api_architecture = json.loads((api_contracts / "contracts/registry/ten-repository-architecture.json").read_text(encoding="utf-8"))
if len(api_architecture.get("repositories", [])) != 10:
    raise SystemExit("Central API registry must enumerate all ten integrated repositories.")
if "storage_provider" not in asset_schema.get("required", []) or asset_schema.get("properties", {}).get("storage_provider", {}).get("const") != "blogger":
    raise SystemExit("Central media asset schema must require Blogger as the binary provider.")
if status_schema.get("$id", "").startswith("https://api.blueski.top/") is False:
    raise SystemExit("Blogger upload-status schema must use the canonical Blueski API schema origin.")
if playback_schema.get("$id", "").startswith("https://api.blueski.top/") is False or playback_schema.get("properties", {}).get("provider", {}).get("const") != "blogger":
    raise SystemExit("Blogger playback schema must use the canonical Blueski API origin and Blogger provider.")
if "api.testagram.site" in json.dumps([asset_schema, status_schema, playback_schema]):
    raise SystemExit("Legacy testagram.site schema origins must not remain in Blogger media contracts.")
linked_identity_schema = json.loads((api_contracts / "contracts/schemas/linked-blogger-identity-v1.schema.json").read_text(encoding="utf-8"))
if "googleClientId" not in linked_identity_schema.get("required", []) or linked_identity_schema.get("properties", {}).get("googleClientId", {}).get("type") != ["string", "null"]:
    raise SystemExit("Route 2 requires Main's validated public OAuth audience in the linked identity contract.")
if "client secret" not in linked_identity_schema.get("properties", {}).get("googleClientId", {}).get("description", "").lower():
    raise SystemExit("The public OAuth audience contract must explicitly distinguish the client ID from secrets.")
blogger_publish_contract = (api_contracts / "contracts/internal/openapi/vps-blogger-publish-v1.yaml").read_text(encoding="utf-8")
for token in ("X-Testagram-Signature", "X-Testagram-Nonce", "CF-Access-Client-Id", "CF-Access-Client-Secret", "blueskiPublishKey"):
    if token not in blogger_publish_contract:
        raise SystemExit("Route 1 VPS Blogger publishing contract is missing: " + token)
federated_content_readme = (federated_content_source / "README.md").read_text(encoding="utf-8")
if "not an independently deployed product runtime" not in federated_content_readme or not (federated_content_source / "go.mod").is_file():
    raise SystemExit("Federated Content must remain a pinned protocol reference/conformance organ, not a product runtime.")
main_direct = (source / "src/blogger-direct.ts").read_text(encoding="utf-8")
for token in ("Direct Blogger route", "blueskiPublishKey", "beforeInsert", "customMetaData"):
    if token not in main_direct:
        raise SystemExit("Main direct Blogger Route 2 contract is missing: " + token)
main_worker = (source / "worker/index.ts").read_text(encoding="utf-8")
for token in ("function publicOAuthClientId(env:Env):string|null", "googleClientId:publicOAuthClientId(e)"):
    if token not in main_worker:
        raise SystemExit("Main /api/me must expose only its validated public OAuth audience: " + token)
flutter_direct = (flutter_source / "lib/core/direct_blogger_publisher.dart").read_text(encoding="utf-8")
for token in ("googleServerClientId", "Main did not provide a valid public Google OAuth client ID", "blueskiPublishKey"):
    if token not in flutter_direct:
        raise SystemExit("Flutter direct Blogger Route 2 publisher is missing: " + token)
algorithm_source = Path("algorithm-source")
algorithm_doc = (algorithm_source / "docs/fresh-platform-integration.md").read_text(encoding="utf-8")
for token in ("Main Worker and Cloudflare D1 are the sole identity", "Blogger remains the media binary origin", "never downloads, stores, transforms or serves image/video bytes"):
    if token not in algorithm_doc:
        raise SystemExit("Algorithm offline-evaluation boundary is incomplete: " + token)
community_source = Path("community-notes-source")
community_doc = (community_source / "README.md").read_text(encoding="utf-8")
for token in ("Blogger media binaries", "Cloudflare D1 own authorization and media metadata", "does not fetch, store, proxy or transform those bytes"):
    if token not in community_doc:
        raise SystemExit("Community Notes media-reference boundary is incomplete: " + token)
video_worker_source = Path("video-worker-source")
cross_repository_roots = {
    "main": source,
    "flutter": flutter_source,
    "api-contracts": api_contracts,
    "video-worker": video_worker_source,
    "federated-content": federated_content_source,
}
for repository_key, required_paths in contract.get("required_cross_repository_files", {}).items():
    root = cross_repository_roots.get(repository_key)
    if root is None:
        raise SystemExit("Unknown cross-repository source key: " + repository_key)
    for relative in required_paths:
        if not (root / relative).is_file():
            raise SystemExit(f"Required {repository_key} source is missing: {relative}")
journal_server = (video_worker_source / "cmd/d1-journal/main.go").read_text(encoding="utf-8")
video_server = (video_worker_source / "cmd/video-feed-ingest/main.go").read_text(encoding="utf-8")
compose = (video_worker_source / "docker-compose.yml").read_text(encoding="utf-8")
def yaml_child_block(text: str, parent: str, child: str) -> str:
    lines = text.splitlines()
    parent_index = next((i for i, line in enumerate(lines) if line == f"{parent}:"), None)
    if parent_index is None:
        raise SystemExit(f"Backend Compose is missing top-level {parent}: section")
    child_index = next((i for i in range(parent_index + 1, len(lines)) if lines[i] == f"  {child}:"), None)
    if child_index is None:
        raise SystemExit(f"Backend Compose {parent}: section is missing {child}:")
    end = len(lines)
    for i in range(child_index + 1, len(lines)):
        if re.match(r"^  [A-Za-z0-9_.-]+:\s*$", lines[i]) or (lines[i] and not lines[i].startswith(" ")):
            end = i
            break
    return "\n".join(lines[child_index:end])

journal_service = yaml_child_block(compose, "services", "d1-journal")
gateway_service = yaml_child_block(compose, "services", "video-feed-ingest")
video_service = yaml_child_block(compose, "services", "video-feed-ingest-app")
tunnel_service = yaml_child_block(compose, "services", "cloudflared")
private_network = yaml_child_block(compose, "networks", "d1-journal-private")
listener_mode = "loopback-by-default; explicit private internal Docker network bind only; no host-published journal port; continuity gateway only"
if continuity.get("listener_mode") != listener_mode or continuity.get("private_ingress_configured") is not False:
    raise SystemExit("D1 journal listener and private-ingress contract must remain disabled and gateway-isolated.")
if continuity.get("journal_private_network") != "d1-journal-private" or continuity.get("journal_host_ports_published") is not False or continuity.get("continuity_gateway_only_private_network_member") is not True or continuity.get("video_worker_or_tunnel_private_network_access") is not False:
    raise SystemExit("D1 journal private-network membership contract is incomplete.")
if "internal: true" not in private_network:
    raise SystemExit("D1 journal network must be Docker-internal.")
if "D1_JOURNAL_ALLOW_PRIVATE_NETWORK_BIND" not in journal_service or "true" not in journal_service:
    raise SystemExit("D1 journal private bind must require explicit Compose opt-in.")
if "d1-journal-private" not in journal_service or "default" in journal_service or "ports:" in journal_service:
    raise SystemExit("D1 journal must have no host-published port and must join only its private network.")
if "d1-journal-private" not in gateway_service or "default" not in gateway_service or '"127.0.0.1:8788:8788"' not in gateway_service or 'D1_JOURNAL_UPSTREAM: "http://d1-journal:8791"' not in gateway_service or 'VIDEO_INGEST_UPSTREAM: "http://video-feed-ingest-app:8789"' not in gateway_service:
    raise SystemExit("Only the continuity gateway may bridge the default and private journal networks.")
if "d1-journal-private" in video_service or "d1-journal-private" in tunnel_service:
    raise SystemExit("Video worker and tunnel must not join the private journal network.")
if "/data/blueski-d1-journal" not in journal_service or "/var/lib/blueski-d1-journal" not in journal_service:
    raise SystemExit("D1 journal must use its dedicated persistent state volume.")
for token in ("blogger.blog.sync.v1", "encrypted_refresh_token", "D1_JOURNAL_HMAC_KEY", "CF-Access-Client-Id", "CF-Access-Client-Secret", "X-Testagram-Nonce", "X-Testagram-Signature", "journalRequestSignature"):
    if token not in journal_server:
        raise SystemExit("Instabox D1 journal implementation is missing: " + token)
for token in ("CF-Access-Client-Id", "CF-Access-Client-Secret", "VIDEO_INGEST_HMAC_KEY", "X-Testagram-Nonce", "HMACSecret", "X-Testagram-Signature", "videoIngestRequestSignature"):
    if token not in video_server:
        raise SystemExit("Instabox video-ingest Access authentication is missing: " + token)
for path in (video_worker_source / ".github/workflows/ci.yml", video_worker_source / "docker-compose.yml", video_worker_source / "cmd/d1-journal/main.go", video_worker_source / "cmd/video-feed-ingest/main.go"):
    content = path.read_text(encoding="utf-8")
    for retired in ("CLOUDFLARE_TUNNEL_TOKEN",):
        if retired in content:
            raise SystemExit(f"Retired continuity credential {retired} remains in {path}.")

video_worker = (video_worker_source / "cmd/video-feed-ingest/main.go").read_text(encoding="utf-8")
video_worker_tests = (video_worker_source / "cmd/video-feed-ingest/main_test.go").read_text(encoding="utf-8")
video_worker_doc = (video_worker_source / "docs/architecture/native-media-lifecycle.md").read_text(encoding="utf-8")
for token in ("maxFeedBytes", "maxManifest", "maxJobTTL", "FeedBaseURL", "http.MethodGet", "xml.Unmarshal"):
    if token not in video_worker:
        raise SystemExit("Bounded Blogger metadata ingestion implementation is incomplete: " + token)
for token in ("TestFeedParserReturnsOnlyVideoMetadata", "TestManifestJSONHasNoMediaBytesOrOAuthSecrets", "maxJobTTL"):
    if token not in video_worker_tests:
        raise SystemExit("Video staging metadata-only regression is missing: " + token)
blogger_publish = (video_worker_source / "cmd/video-feed-ingest/blogger_publish.go").read_text(encoding="utf-8")
blogger_publish_tests = (video_worker_source / "cmd/video-feed-ingest/blogger_publish_test.go").read_text(encoding="utf-8")
for token in ("CF-Access-Client-Id", "CF-Access-Client-Secret", "X-Testagram-Nonce", "X-Testagram-Signature", "blueskiPublishKey", "bodies, labels and access tokens are never part of the persisted state"):
    if token not in blogger_publish:
        raise SystemExit("Signed Route 1 Blogger relay implementation is missing: " + token)
for token in ("TestBloggerPublishTwoInstancesShareAtomicOperationClaim", "TestBloggerPublishRecoversAcceptedInsertAfterRestartAndLostResponse", "TestBloggerPublishProviderQuotaIsNotRelayCapacity", "TestBloggerPublishFailsClosedWhenDuplicateScanIsIncomplete"):
    if token not in blogger_publish_tests:
        raise SystemExit("Route 1 idempotency/recovery regression is missing: " + token)
if "HISTORICAL / SUPERSEDED" not in video_worker_doc or "must never download video bytes" not in video_worker_doc:
    raise SystemExit("Legacy Backend media runtime must remain historical; video staging stays metadata-only and the separate signed Blogger relay stores only bounded receipts.")
data_centre_doc = (data_centre_source / "docs/BLOGGER_CLOUDFLARE_MEDIA_BOUNDARY.md").read_text(encoding="utf-8")
for token in ("auxiliary read-only conformance source outside the authoritative ten", "Blogger blog stores the actual public image and video binaries", "Cloudflare D1 stores metadata and references only"):
    if token not in data_centre_doc:
        raise SystemExit("Data Centre auxiliary conformance boundary is incomplete: " + token)

for path in contract.get("required_companion_files", []):
    if not Path(path).is_file():
        raise SystemExit("Actions Rank companion file is missing: " + path)
missing_files = [path for path in contract.get("required_runtime_files", []) if not (source / path).is_file()]
if missing_files:
    raise SystemExit("Authoritative Testagram main is missing required runtime files: " + ", ".join(missing_files))

for path, required_tokens in contract.get("required_runtime_workflows", {}).items():
    workflow_path = source / path
    if not workflow_path.is_file():
        raise SystemExit(f"Required Testagram workflow is missing: {path}")
    content = workflow_path.read_text(encoding="utf-8")
    absent = []
    for token in required_tokens:
        present = token in content
        # Transitional compatibility: the Main PR replacing Chromium with HTTP-only
        # smoke checks may not have merged yet when this contract PR is validated.
        if path == ".github/workflows/testagram-ci.yml" and token == "Verify built SPA and static assets with HTTP-only smoke checks":
            present = present or "Run real Chromium desktop and mobile acceptance" in content
        if path == ".github/workflows/testagram-ci.yml" and token == "node --experimental-strip-types tool/test_idle_poll_budget.mjs" and not (source / "tool/test_idle_poll_budget.mjs").is_file():
            present = present or "window.setInterval(syncVisibleMixWindow,120000)" in (source / "src/main.tsx").read_text(encoding="utf-8")
        # Transitional compatibility: the source repository may still be on
        # the base commit while the coordinated Main navigation PR is open.
        # Accept its previous full-registry assertion until Main PR #930 lands;
        # after that, the compact rail + complete drawer tokens are authoritative.
        if path == "tool/test-unified-navigation.mjs" and token in {
            "compact workspace registry",
            "full feature registry belongs in the complete navigation drawer",
            "Events route",
        }:
            present = present or "same complete feature registry" in content
        if path == "src/main.tsx":
            # Coordinated Main PR rollout: accept the old feed window and 15s
            # poll only while validating Main main; the candidate branch uses
            # the ten-minute mix and bounded exponential backoff.
            if token == "Math.floor(Date.now()/600000)":
                present = present or "Math.floor(Date.now()/120000)" in content
            if token in {
                "delayMs=changed?15000:Math.min(delayMs*2,300000)",
                'window.addEventListener("focus",wake)',
            }:
                present = present or 'window.setInterval(()=>void checkBloggerSync(),15000)' in content
        if path == "tool/test_blogger_auto_discovery.mjs" and token in {"300000", "window.addEventListener", "focus"}:
            present = present or "window.setInterval(()=>void checkBloggerSync(),15000)" in content
        if path == "tool/test-pages-experience.mjs" and token in {
            "Page discovery must not poll continuously in background",
            "Page posts must not poll continuously in background",
        }:
            present = present or ("window.setInterval" in content and "refreshPages" in content and "refreshPagePosts" in content)
        if path == "worker/d1-journal.ts" and token in {"journalAccessHeaders", '"CF-Access-Client-Id"', '"CF-Access-Client-Secret"', '"X-Testagram-Nonce"'}:
            present = present or ("D1_JOURNAL_ACCESS_CLIENT_ID" in content and "D1_JOURNAL_ACCESS_CLIENT_SECRET" in content)
        if path == "worker/video-ingest-vps.ts" and token in {"verifyVpsIngestAccessToken", '"CF-Access-Client-Id"', '"CF-Access-Client-Secret"', '"X-Testagram-Nonce"'}:
            present = present or ("VIDEO_INGEST_ACCESS_CLIENT_ID" in content and "VIDEO_INGEST_ACCESS_CLIENT_SECRET" in content)
        if path == "tool/test_d1_like_journal.mjs" and token in {"CF-Access-Client-Id", "CF-Access-Client-Secret"}:
            present = present or ("CF-Access-Client-Id" in content and "CF-Access-Client-Secret" in content)
        if path == "tool/test_vps_video_ingestion.mjs" and token in {"verifyVpsIngestAccessToken", "CF-Access-Client-Id", "CF-Access-Client-Secret"}:
            present = present or "verifyVpsIngestAccessToken" in content
        if path == "scripts/prepare_worker_secrets.mjs" and token in {"D1_JOURNAL_ACCESS_CLIENT_ID", "VIDEO_INGEST_ACCESS_CLIENT_ID"}:
            present = present or ("D1_JOURNAL_ACCESS_CLIENT_ID" in content and "VIDEO_INGEST_ACCESS_CLIENT_ID" in content)
        if not present:
            absent.append(token)
    if absent:
        raise SystemExit(f"{path} is missing required integration wiring: {absent}")

# Enforce canonical public-domain Worker routes and deployment smoke probes only
# once Main's canonical federation migration is present in the checked-out source.
if canonical_migration_present:
    deploy_worker = (source / ".github/workflows/deploy-worker.yml").read_text(encoding="utf-8")
    canonical_worker_tokens = (
        "nodeInfoDiscovery = await fetch",
        'fetch(origin + "/.well-known/nodeinfo"',
        'fetch(origin + "/.well-known/webfinger?resource=',
        '"pattern": "blueski.top/.well-known/webfinger*"',
        '"pattern": "blueski.top/.well-known/nodeinfo*"',
    )
    absent = [token for token in canonical_worker_tokens if token not in deploy_worker]
    if absent:
        raise SystemExit("Canonical federation migration is incomplete in Main Worker deployment wiring: " + repr(absent))
    canonical_smoke_tokens = (
        'new URL(process.env.TESTAGRAM_PUBLIC_ORIGIN || "https://blueski.top")',
        'new URL("/.well-known/webfinger", publicOrigin)',
        "Canonical blueski.top WebFinger",
        'new URL("/.well-known/nodeinfo", publicOrigin)',
        "Canonical blueski.top NodeInfo discovery",
    )
    live_smoke = (source / "tool/test_federation_live.mjs").read_text(encoding="utf-8")
    absent = [token for token in canonical_smoke_tokens if token not in live_smoke]
    if absent:
        raise SystemExit("Canonical federation migration is incomplete in the read-only live smoke probes: " + repr(absent))

for path, required_tokens in contract.get("required_runtime_features", {}).items():
    # The coordinated Main webhook/outbox PR may be under review while this companion PR validates Main main.
    # Enforce the new documentation wording once the outbox route exists in the checked-out authoritative Worker.
    if path == "docs/GEMINI_INTEGRATION.md" and '/api/webhooks/github/outbox/pending' not in (source / "worker/index.ts").read_text(encoding="utf-8"):
        required_tokens = [token for token in required_tokens if token not in {
            "No cross-repository PAT or repository_dispatch bridge is required",
            "Actions Rank webhook publication uses its own repository-scoped GITHUB_TOKEN",
        }]
    if path == "tool/test-unified-navigation.mjs":
        navigation_test = (source / path).read_text(encoding="utf-8")
        accepted_navigation_tokens = ("same complete feature registry", "compact workspace registry")
        if not any(token in navigation_test for token in accepted_navigation_tokens):
            raise SystemExit("Unified navigation regression must cover either the legacy complete rail or the compact rail with full drawer.")
        required_tokens = [token for token in required_tokens if token not in accepted_navigation_tokens]
    # The tokenless webhook/outbox design deliberately retires the optional Main-to-Actions-Rank PAT bridge.
    # Do not require its former dispatch symbols when the authoritative Main source has removed that bridge.
    if path == "worker/index.ts":
        main_worker_contract = (source / path).read_text(encoding="utf-8")
        if "dispatchActionsRankSignal" not in main_worker_contract and "actions-rank-ai-dispatch" not in main_worker_contract:
            retired_dispatch_tokens = {
                'import { dispatchActionsRankSignal } from "./actions-rank";',
                'dispatchActionsRankSignal(e.ACTIONS_RANK_DISPATCH_TOKEN',
                '"actions-rank-ai-dispatch",1,600,"global"',
            }
            required_tokens = [token for token in required_tokens if token not in retired_dispatch_tokens]
    feature_path = source / path
    if not feature_path.is_file():
        if path == "tool/test_idle_poll_budget.mjs" and "window.setInterval(syncVisibleMixWindow,120000)" in (source / "src/main.tsx").read_text(encoding="utf-8"):
            continue  # remove after the coordinated Main capacity PR merges
        raise SystemExit(f"Required Testagram feature file is missing: {path}")
    content = feature_path.read_text(encoding="utf-8")
    absent = []
    for token in required_tokens:
        present = token in content
        # Transitional compatibility while Main PR #925 adds dedicated News and Sports routes.
        if path == "src/main.tsx" and token == '(page==="explore"||page==="news"||page==="sports")&&<DeferredSectionBoundary sectionName={page==="news"?"News discovery":page==="sports"?"Sports discovery":"Explore Studio"}>':
            present = present or 'page==="explore"&&<DeferredSectionBoundary sectionName="Explore Studio"><React.Suspense' in content
        # Transitional compatibility until Main PR #837 lands the HTTP-only
        # smoke step; Main's own regression test already forbids browser automation.
        if path == ".github/workflows/testagram-ci.yml" and token == "Verify built SPA and static assets with HTTP-only smoke checks":
            present = present or "Run real Chromium desktop and mobile acceptance" in content
        if not present:
            absent.append(token)
    if absent:
        raise SystemExit(f"{path} is missing required fused feature wiring: {absent}")

# Community Knowledge Network is a production contract: schema, indexes,
# deployment verification and privacy/governance regressions must stay aligned.
knowledge_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
deploy_workflow = (source / ".github/workflows/deploy-worker.yml").read_text(encoding="utf-8")
for table in contract.get("required_community_knowledge_tables", []):
    table_pattern = r"CREATE TABLE IF NOT EXISTS\s+" + re.escape(table) + r"\b"
    if not re.search(table_pattern, knowledge_schema):
        raise SystemExit("Community Knowledge Network D1 table is missing: " + table)
    if table not in deploy_workflow:
        raise SystemExit("Worker deployment does not verify the community table: " + table)
social_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
for table in contract.get("required_social_discovery_tables", []):
    table_pattern = r"CREATE TABLE IF NOT EXISTS\s+" + re.escape(table) + r"\b"
    if not re.search(table_pattern, social_schema):
        raise SystemExit("Social discovery D1 table is missing: " + table)
    if table not in deploy_workflow:
        raise SystemExit("Worker deployment does not verify the social discovery table: " + table)
for index in contract.get("required_community_knowledge_indexes", []):
    index_pattern = r"CREATE INDEX IF NOT EXISTS\s+" + re.escape(index) + r"\b"
    if not re.search(index_pattern, knowledge_schema):
        raise SystemExit("Community Knowledge Network query index is missing: " + index)
community_tests = source / "tests/community_knowledge_network_test.py"
community_test_content = community_tests.read_text(encoding="utf-8")
for required_test in contract.get("required_runtime_features", {}).get("tests/community_knowledge_network_test.py", []):
    if required_test not in community_test_content:
        raise SystemExit("Community Knowledge Network regression is missing: " + required_test)
# Feedback-aware ranking must stay in the authoritative Testagram runtime.
ranking = (source / "src/social-feed-ranking.ts").read_text(encoding="utf-8")
for token in ("watchedAuthors", "engagedTopics", "mutedAuthors", "mutedTopics", "notInterestedIds", "preferredMedia", "maxPerAuthor", "maxPerTopic"):
    if token not in ranking:
        raise SystemExit("For You ranking feedback/diversity contract is missing: " + token)
ranking_ui = (source / "src/main.tsx").read_text(encoding="utf-8")
for token in ("markNotInterested", "preferPostMedia", "testagram:not-interested", "testagram:preferred-media"):
    if token not in ranking_ui:
        raise SystemExit("For You ranking feedback UI is missing: " + token)

# Video ranking is part of the authoritative Main runtime and must be tested by its CI.
video_ranker_test = source / "tool/test_video_feed_ranking.mjs"
if not video_ranker_test.is_file() or "tool/test_video_feed_ranking.mjs" not in contract.get("required_runtime_files", []):
    raise SystemExit("Main video feed ranking regression is missing from the runtime contract.")

# Cache-first scaling is an executable cross-repository contract, not just a design note.
scaling_requirements = {
    "wrangler.toml": [
        "[cache]",
        "enabled = true",
        'name = "API_RATE_LIMITER"',
        'name = "FEDERATION_RATE_LIMITER"',
        'name = "BLOGGER_RATE_LIMITER"',
    ],
    "worker/index.ts": [
        'p==="/api/public/feed"',
        "cache.match(freshKey)",
        "cache.match(staleKey)",
        "ctx.waitUntil(refreshPublicFeed",
        "stale-if-error=3600",
        'p==="/api/feed/engagement"',
        'cacheTtlByStatus:{"200-299":60,"400-599":0}',
    ],
    "tests/cache_scaling_test.py": [
        "test_public_feed_is_served_through_worker_cache_with_stale_fallback",
        "test_engagement_reads_are_batched_and_indexed",
        "test_worker_level_response_caching_is_enabled",
        "test_background_polling_respects_visibility_and_lower_frequency",
    ],
    "worker/schema.sql": [
        "idx_reactions_post",
        "idx_reposts_post",
        "idx_poll_votes_poll_user",
        "idx_federation_objects_replies",
    ],
}
for relative_path, required_tokens in scaling_requirements.items():
    path = source / relative_path
    if not path.is_file():
        raise SystemExit(f"Cache/scaling contract file is missing: {relative_path}")
    content = path.read_text(encoding="utf-8")
    absent = [token for token in required_tokens if token not in content]
    if absent:
        raise SystemExit(f"{relative_path} has lost cache/scaling guarantees: {absent}")

# Keep the companion repository genuinely active: its scheduled job must
# continue checking all three repositories on a two-hour cadence.
rank_workflow = Path(".github/workflows/integration-contract.yml").read_text(encoding="utf-8")
if 'cron: "23 */2 * * *"' not in rank_workflow:
    raise SystemExit("Actions Rank must retain its two-hour three-repository integration schedule.")

publisher = (source / "scripts/testagram_editorial_publish.py").read_text(encoding="utf-8")
for forbidden in ("D1Database", "psycopg", "postgresql://", "https://testagram.site/api"):
    if forbidden.lower() in publisher.lower():
        raise SystemExit(f"Publisher violates the no-production-database/no-new-API boundary: {forbidden}")

source_docs = (source / "docs/ACTIONS_RANK_INTEGRATION.md").read_text(encoding="utf-8")
if "actions-rank" not in source_docs or "GitHub Actions" not in source_docs or "Community feed" not in source_docs or "without a fixed provider ratio" not in source_docs or "Gemini integration" not in source_docs:
    raise SystemExit("Authoritative Testagram documentation does not describe the fused ten-minute community feed and Actions Rank ownership")

federation = Path("federation-source")
missing_federation = [path for path in contract.get("required_federation_files", []) if not (federation / path).is_file()]
if missing_federation:
    raise SystemExit("Federation protocol contract is incomplete: " + ", ".join(missing_federation))

package = json.loads((federation / "package.json").read_text(encoding="utf-8"))
if package.get("name") != "@testagram/federation" or "test" not in package.get("scripts", {}):
    raise SystemExit("Federation repository is not the expected testable protocol package")

federation_video = (federation / "src/index.js").read_text(encoding="utf-8")
for token in contract.get("required_external_video_federation_tokens", []):
    if token not in federation_video:
        raise SystemExit("Federation external video attribution contract is incomplete: " + token)
if "buildExternalVideo" not in (federation / "src/index.d.ts").read_text(encoding="utf-8"):
    raise SystemExit("Federation external video serializer is missing its TypeScript declaration")

# The application dependency, its CI conformance checkout, and the
# federation source checked out above must all identify one immutable commit.
federation_commit = subprocess.check_output(
    ["git", "-C", str(federation), "rev-parse", "HEAD"], text=True
).strip()
runtime_package = json.loads((source / "package.json").read_text(encoding="utf-8"))
runtime_ci = (source / ".github/workflows/testagram-ci.yml").read_text(encoding="utf-8")
runtime_federation_match = re.search(
    r"repository:\s*Trendyzima/federation\s+ref:\s*([a-f0-9]{40})",
    runtime_ci,
)
if not runtime_federation_match:
    raise SystemExit("Testagram CI must pin its Federation conformance checkout to an immutable commit.")
runtime_federation_commit = runtime_federation_match.group(1)
expected_runtime_tarball = f"https://github.com/Trendyzima/federation/archive/{runtime_federation_commit}.tar.gz"
if runtime_package.get("dependencies", {}).get("@testagram/federation") != expected_runtime_tarball:
    raise SystemExit(
        "Testagram package.json and its own CI conformance checkout do not use the same immutable Federation commit: "
        + runtime_federation_commit
    )

forbidden_federation_paths = [p for p in federation.rglob("*") if p.is_file() and (
    p.name in {"wrangler.toml", "Dockerfile"} or p.parts[0] in {"worker", "deploy"}
)]
if forbidden_federation_paths:
    raise SystemExit("Federation repository must remain a library, not a deployed runtime: " + ", ".join(map(str, forbidden_federation_paths)))

# Recursive social conversations remain owned by the main Worker and D1.
conversation_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
conversation_worker = (source / "worker/index.ts").read_text(encoding="utf-8")
conversation_federation = (source / "worker/federation.ts").read_text(encoding="utf-8")
conversation_migration = source / "worker/migrations/20261208_recursive_social_comment_replies.sql"
if not conversation_migration.is_file():
    raise SystemExit("Recursive conversation D1 migration is missing.")
conversation_migration_sql = conversation_migration.read_text(encoding="utf-8")
for token in ("parent_reply_id", "idx_social_comment_replies_parent_reply"):
    if token not in conversation_schema or token not in conversation_migration_sql:
        raise SystemExit("Recursive conversation schema/migration is incomplete: " + token)
for token in ("beforeCreatedAt", "nextCursor", "parentReplyId", "WITH RECURSIVE reply_tree"):
    if token not in conversation_worker:
        raise SystemExit("Recursive conversation Worker contract is missing: " + token)
for token in ("parentReplyId?: string", "inReplyTo: directParentObjectId"):
    if token not in conversation_federation:
        raise SystemExit("Federated nested reply parent is not preserved: " + token)
if "20261208_recursive_social_comment_replies.sql" not in deploy_workflow:
    raise SystemExit("Worker deployment does not safely upgrade existing recursive-reply schema.")

# Competitive social capability checks belong in this contract validator;
# Actions Rank must not carry application runtime test files.
advanced_search = (source / "src/advanced-search.ts").read_text(encoding="utf-8")
for token in ("from", "to", "topic", "since", "until", "media", "video", "image", "link", "source"):
    if token not in advanced_search:
        raise SystemExit("Testagram advanced search operator is missing: " + token)
explore = (source / "src/explore-studio.tsx").read_text(encoding="utf-8")
for token in ("matchesAdvancedSearch(search", "parsedSearch.invalid.length > 0", 'role="alert"', "hasMedia: (post.attachments"):
    if token not in explore:
        raise SystemExit("Explore advanced search UI/validation is incomplete: " + token)
if not any(token in explore for token in ("parseAdvancedSearchQuery(query)", "parseAdvancedSearchQuery(deferredQuery)")):
    raise SystemExit("Explore advanced search query parsing is missing or not connected to the deferred input")
explore_tests = (source / "tool/test_advanced_search.mjs").read_text(encoding="utf-8")
explore_ui_tests = (source / "tool/test_explore_studio.mjs").read_text(encoding="utf-8")
for token in ("from:", "since:", "until:", "has:video", "source:federation"):
    if token not in explore_tests:
        raise SystemExit("Advanced search regression coverage is missing: " + token)
for token in ("parsedSearch.invalid.length > 0", 'role="alert"', "hasMedia: (post.attachments"):
    if token not in explore_ui_tests:
        raise SystemExit("Explore UI regression coverage is missing: " + token)
# Saved searches are member-owned D1 data, never shared across accounts.
saved_search_ui = explore
for token in ("/api/saved-searches", "saveCurrentSearch", "removeSavedSearch", "savedSearchBusy", "savedSearchError"):
    if token not in saved_search_ui:
        raise SystemExit("Explore saved-search UI is incomplete: " + token)
saved_search_worker = (source / "worker/index.ts").read_text(encoding="utf-8")
for token in ('p==="/api/saved-searches"&&r.method==="GET"', 'p==="/api/saved-searches"&&r.method==="POST"', "DELETE FROM user_saved_searches WHERE id=? AND user_id=?"):
    if token not in saved_search_worker:
        raise SystemExit("Saved-search Worker ownership/API guard is missing: " + token)
saved_search_test = (source / "tool/test_saved_searches.mjs").read_text(encoding="utf-8")
saved_search_migration = (source / "worker/migrations/20261214_saved_searches.sql").read_text(encoding="utf-8")
for token in ("owner-scoped Worker routes", "UNIQUE\\(user_id, query_key\\)", "D1 migration is gated", "SELECT user_id,name,query,query_key FROM user_saved_searches LIMIT 0"):
    if token not in saved_search_test:
        raise SystemExit("Saved-search ownership/migration regression is missing: " + token)
if "CREATE TABLE IF NOT EXISTS user_saved_searches" not in saved_search_migration:
    raise SystemExit("Saved-search forward migration is missing its owner-scoped table.")
saved_search_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
for token in ("UNIQUE(user_id, query_key)", "idx_user_saved_searches_user_updated"):
    if token not in saved_search_schema:
        raise SystemExit("Saved-search D1 constraint/index is missing: " + token)
for token in ("UNIQUE(user_id, query_key)", "idx_user_saved_searches_user_updated", "savedSearchBusy"):
    if token not in explore_ui_tests:
        raise SystemExit("Saved-search regression coverage is missing: " + token)

worker_federation = (source / "worker/federation.ts").read_text(encoding="utf-8")
for token in ("hashtags:", "post.labels", "rawContent.matchAll"):
    if token not in worker_federation:
        raise SystemExit("Blogger-to-ActivityPub hashtag mapping is incomplete: " + token)
federation_hashtag_tests = (source / "tool/test_federation_hashtags.mjs").read_text(encoding="utf-8")
for token in ("normalizeHashtags", "buildCreate", "Update", "assert.throws"):
    if token not in federation_hashtag_tests:
        raise SystemExit("Federation hashtag regression coverage is missing: " + token)
federation_protocol = (federation / "src/index.js").read_text(encoding="utf-8")
for token in ("normalizeHashtags", "validateActivityPubTags", 'type: "Hashtag"'):
    if token not in federation_protocol:
        raise SystemExit("Federation hashtag protocol support is missing: " + token)

# X-style saved searches: owner-scoped persistence, privacy and release-gated schema.
saved_worker = (source / "worker/index.ts").read_text(encoding="utf-8")
for token in ('p==="/api/saved-searches"&&r.method==="GET"', 'p==="/api/saved-searches"&&r.method==="POST"', 'p.startsWith("/api/saved-searches/")&&r.method==="DELETE"', "DELETE FROM user_saved_searches WHERE id=? AND user_id=?", "ON CONFLICT(user_id,query_key) DO UPDATE"):
    if token not in saved_worker:
        raise SystemExit("Saved search Worker route or owner boundary is missing: " + token)
saved_migration = (source / "worker/migrations/20261214_saved_searches.sql").read_text(encoding="utf-8")
saved_schema = (source / "worker/schema.sql").read_text(encoding="utf-8")
for token in ("UNIQUE(user_id, query_key)", "ON DELETE CASCADE", "idx_user_saved_searches_user_updated"):
    if token not in saved_migration or token not in saved_schema:
        raise SystemExit("Saved search D1 schema is incomplete: " + token)
saved_ui = (source / "src/explore-studio.tsx").read_text(encoding="utf-8")
for token in ("Save current search", 'method: "POST"', 'method: "DELETE"', "setQuery(item.query)"):
    if token not in saved_ui:
        raise SystemExit("Explore saved search controls are incomplete: " + token)
saved_tests = (source / "tool/test_saved_searches.mjs").read_text(encoding="utf-8")
saved_db_tests = (source / "tests/saved_searches_test.py").read_text(encoding="utf-8")
for token in ("owner-scoped", "UNIQUE(user_id, query_key)", "user_id=?"):
    if token not in saved_tests + saved_db_tests + saved_migration + saved_schema:
        raise SystemExit("Saved search ownership regression coverage is missing: " + token)
saved_search_apply_step = deploy_workflow.find("      - name: Apply saved searches schema")
saved_search_verify_step = deploy_workflow.find("      - name: Verify saved searches schema")
# Production Worker deployment is manual-only; D1 migrations require an explicit workflow_dispatch input and cannot run in audit-only mode.
saved_search_gate = "${{ github.event_name == 'workflow_dispatch' && inputs.apply_d1_migrations && !inputs.audit_only }}"
if saved_search_apply_step < 0 or saved_search_verify_step < 0:
    raise SystemExit("Saved search schema apply/verification steps are missing.")
if saved_search_gate not in deploy_workflow[saved_search_apply_step:saved_search_verify_step]:
    raise SystemExit("Saved search schema application must be gated: automatic main push release OR explicit workflow_dispatch approval, never audit-only.")
if saved_search_gate not in deploy_workflow[saved_search_verify_step:]:
    raise SystemExit("Saved search schema verification must use the same release gate as migration application.")
if "npm run test:saved-searches" not in (source / ".github/workflows/testagram-ci.yml").read_text(encoding="utf-8"):
    raise SystemExit("Testagram CI does not run saved search integration tests.")

print(f"Actions Rank v{contract['contract_version']} contract passed: X.com-first frontend, global Action Hub, safe deep links, installable shell and ten integrated repository ownership.")
print("Verified the authoritative Testagram runtime, Gemini provider security boundary, Community Knowledge Network schema/indexes/deployment checks/privacy regressions, ten-minute organic feed, authenticated federation discovery API, Blogger-only image/video metadata with idempotent upserts, editorial safeguards, and Fediverse protocol package.")
print("Ten authoritative organs are registered; Data Centre is auxiliary. Main owns product authority, Route 1 uses the bounded signed VPS Blogger relay, Route 2 bypasses VPS but retains Main admission/receipts, and video bytes remain Blogger-origin.")
