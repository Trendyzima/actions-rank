> **Binding policy — contract v126:** Each creator's own Blogger blog stores the actual public media binaries. Cloudflare D1 stores metadata and verified Blogger references only. Main is the sole production runtime; the Worker returns no-store Blogger redirects and may perform only a bounded 64-byte signature/range probe that is immediately discarded. Flutter consumes direct Blogger URLs; API contracts require `storage_provider: blogger`; Federation, CDN compatibility, Algorithm and Community Notes never become media origins. All ten authoritative repositories are integrated in the CI mesh. Data Centre is auxiliary read-only conformance support outside the ten and is not a mesh receiver. YouTube is read-only external metadata/link discovery only.

> **Machine-readable contract version: 126**
>
> Gemini topic annotation and live feed ranking remain local to Main. The former cross-repository PAT dispatch bridge is retired. Signed webhook delivery uses a metadata-only Main outbox and an Actions Rank poller authenticated only with its own repository-scoped `GITHUB_TOKEN`.

## Version 125 — Private D1 journal network boundary and current Backend source pin

- Pins the bounded Backend journal/video-ingestion implementation to `d007497138ab4d8bd34f0441d7f8dbb1465de567`, including the explicit private-network bind guard and isolated Compose topology.
- The journal binds to loopback by default. Compose may opt into a private-network bind only on the Docker-internal `d1-journal-private` network. The journal has no published host port; only the continuity gateway joins that network. The video worker and Cloudflare tunnel do not join it.
- The existing tunnel remains loopback-bound to the continuity gateway. The gateway is the only path to the journal; the journal is never exposed directly to the host or tunnel.
- Private Access ingress remains unconfigured and production continuity remains disabled. No VPS deployment, tunnel route, DNS change, production secret provisioning or D1 migration is authorized by this contract update.
- The Data Centre conformance verifier and Actions Rank integration verifier now check the Compose network isolation, persistent journal volume, gateway-only bridge and absence of direct journal host ports.
- The three operation allowlist, HMAC/Access authentication, replay protections, bounded journal limits and Main-owned authorization remain unchanged.

## Version 124 — Signed continuity, shared public revisions and honest free-tier capacity

- Pins the coordinated canonical D1 continuity contract at API revision `59aa9300ee3b4d64d2951c658bd6c137f4b0a879`, the Instabox journal/video-ingest implementation at `ca33bd8c350525645b6ecb21382deb1a3dad38f6`, and the supporting Data Centre verifier at `74d19fe6ee28593bfca5b00ea6e0a78058f16912`.
- The only journal operations are `reaction.set.v1`, `blogger.blogs.reconcile.v1` and `blogger.blog.sync.v1`. Blogger reconciliation carries either verified member-owned blog metadata or Main-encrypted AES-GCM refresh-token ciphertext; Blogger sync carries only actor ID, verified Google subject and numeric blog ID. Main revalidates ownership and re-fetches canonical content from the creator's own blog.
- D1 journal and video-ingest authentication require both their own Cloudflare Access service-token pair and a separately scoped HMAC-SHA256 signature. The signatures bind method, exact path, timestamp, one-use nonce and exact request-body digest. `D1_JOURNAL_HMAC_KEY` and `VIDEO_INGEST_HMAC_KEY` are distinct required credentials; the obsolete `CLOUDFLARE_TUNNEL_TOKEN` remains forbidden. Durable nonce state survives backend restarts, preventing replay after process recovery. The optional Federation relay retains its own separate HMAC key and Access pair.
- The bounded VPS exposes only allowlisted journal, quota-signal and public-only snapshot operations. It is not an identity, authorization, payment, Blogger-ownership or D1-write authority. Public snapshots have a five-minute maximum TTL, 32-entry cap and 256 KiB payload cap; they remain disabled until privacy, deletion and moderation invalidation are verified. The video spool remains temporary and Blogger remains the permanent media store.
- The public Blogger feed-revision endpoint uses 15-second Worker Cache API freshness and 30-second shared-edge freshness. This applies only to the identity-independent revision representation; mutable unified post bodies remain externally `no-store`. Conditional requests and Worker Cache hits do not bypass Worker invocation, and local Cache API deletion is not proof of global revocation.\n- **Free-tier capacity is not certified.** The current `api.blueski.top` custom domain routes dynamic API requests through the Worker. Workers Cache hits still count as Worker requests. At 100,000 DAU and 12 API requests per DAU, the current route projects 1.2 million Worker requests/day against a 100,000/day Free allowance. A 70% operating budget requires at least 94.17% of those requests to bypass Worker invocation, and no such dynamic API bypass is currently configured. Do not present 100K genuine DAU as supported on the current all-free deployment.
- The minimum-cost release decision must compare an expanded Workers allowance against a separately approved, privacy-safe direct CDN/origin route. Do not expand VPS into a general API or unrestricted database mirror to hide the Worker ceiling.

## Version 121 — 100,000 genuine DAU free-tier capacity contract

- The capacity target is **at least 100,000 genuine daily active human users**, measured as distinct authenticated accounts with one meaningful user-initiated action in a rolling 24-hour window. Bots, health checks, passive impressions, background polling and duplicate events are excluded.
- This is a target, not a claim of measured capacity. Release acceptance must include realistic traffic mix, peak concurrency, per-DAU Worker invocation and D1 write budgets, quota-exhaustion recovery, and observed production telemetry.
- The organic feed mix window is ten minutes. The Home feed's Blogger revision refresh uses bounded exponential backoff from 15 seconds to five minutes and wakes on focus. Pages, Page posts, notifications, engagement, profile and community views refresh on initial entry, explicit user action, focus or visibility restoration; they do not run periodic background polling. Only pending Blogger media handoffs, Blogger recovery and active message threads retain bounded polling. Idle polling must not scale linearly with open tabs.
- Authentication and local logout are not allowed to depend on D1 writes. Read-only account bootstrap, session issuance and rate-limit fallback must continue when D1's daily row-write allowance is exhausted. Security-critical mutations must not be acknowledged without durable commit.
- The VPS remains a bounded continuity journal/video staging layer, not an authentication authority or unrestricted database mirror. Only explicitly approved, owner-scoped, idempotent operations may be journaled.
- Static assets must use the direct static/CDN path where eligible. A Cache API hit inside a Worker still invokes and bills a Worker request; it is not a Worker-request bypass.
- Journal and video-ingest service authentication uses separately scoped Cloudflare Access service tokens with timestamp/nonce validation. The named tunnel connector uses tunnel-scoped credentials JSON rather than a broad tunnel-token environment variable.

## Version 120 — API v119 D1 journal and no-loss VPS spool contract

- Pins the merged API v119 contract revision at `b39036465a369e7024be2c7325c15b1ebaec3b0b` and the Data Centre conformance workflow revision at `ba621105d4d7c6ccde581e1621ce918aaeb35c9b`.
- Requires the exact D1 journal operation allowlist: `reaction.set.v1` and `blogger.blogs.reconcile.v1`. Blogger reconciliation carries only a verified Google subject and normalized member-owned blog metadata; no OAuth tokens, post content or media bytes.
- Pins the 64 KiB request and 16 MiB total-state bounds while retaining the 1,000-command cap, 24-hour command TTL, two-minute lease, nonce limits and seven-day terminal retention.
- Requires no-loss temporary spool behavior: accepted unexpired manifests are never evicted; new admissions pause with 507 at quota while Main can still drain accepted work.
- Keeps Main as the only authorization, replay and D1 authority. Instabox remains a bounded worker and never becomes a SQL mirror, identity authority, generic API or permanent media origin.

## Version 119 — Data Centre D1 continuity, recovery and retention conformance

- Pins the merged Data Centre supporting repository at `8d1364895956fd9a369a7dca7ee6d0d607b8b93a` and the merged Backend journal source at `cc12b68e5b13520244459a2c395a94a24a9274e9`.
- Runs Data Centre's read-only `scripts/validate-d1-continuity-boundary.py` from the ten-repository integration workflow, against authoritative Main, the pinned Backend journal and the canonical API v118 schema.
- Requires exact parity between Main's event-type and metadata allowlists and the API schema; checks signed per-consumer delivery, digest-bound acknowledgments, lease fencing, retry/Retry-After handling, queue and acknowledgment metrics, seven-day acknowledged-event cleanup and 30-day dead-letter retention.
- Verifies the VPS journal's two explicitly approved operations, request/state/lease/nonce/retention bounds, failback proof and no-D1/no-SQL boundary.
- Data Centre remains a read-only conformance participant. It does not become a product runtime, independent database, identity authority, public API or durable media origin.

## Version 118 — Blogger and VPS continuity lifecycle webhook contract

- Pins the merged central API lifecycle schema revision `aeb60fc2ef7e5018c068fc1fbd0d3d1832a1920a`.
- Registers metadata-only Blogger reconciliation, D1 quota observation, VPS journal acceptance/acknowledgment/expiry, replay completion and verified failback events.
- Keeps the VPS journal command/lease protocol separate from event notifications. D1 remains the durable product authority; the VPS remains a bounded operation-specific continuity worker, never an unrestricted database mirror.
- Requires event identity and canonical digest stability, per-consumer acknowledgment, lease fencing, bounded retries and explicit dead-letter handling. Runtime delivery stays inactive until its consumer credentials and endpoints are separately approved.

## Version 117 — DNS-hardened, consent-gated Fediverse integration

- Every untrusted outbound federation fetch preflights all resolved A and AAAA addresses. Private, reserved, mapped, documentation, empty or mixed public/private answers fail closed; DNS resolution errors never fall back to an unvalidated request.
- Remote actor, NodeInfo, WebFinger and inbox requests use manual redirect handling. Redirects are not followed automatically, preventing a remote server from redirecting a validated public request into a private or reserved network.
- User-directed instance discovery remains open to valid public HTTPS ActivityPub/WebFinger peers. The 15 curated instances are suggestions only; discovered peer suggestions are bounded to 15 per checked instance and are never recursively crawled or automatically followed.
- Remote attachments remain at their originating server and are not requested automatically. A member must explicitly choose to load remote media; the origin may see the member's network address. No remote bytes are imported, proxied, cached or re-hosted.
- CI requires DNS address classification, complete A/AAAA validation, fail-closed behavior, manual-redirect assertions and the federation security regression suite. A passing static or mocked test is not represented as live federation delivery acceptance.

- Instance discovery is user-directed and accepts any valid public HTTPS ActivityPub-compatible instance domain, not a fixed seed-list allowlist. Seed instances are suggestions only; they do not constrain WebFinger resolution, actor resolution or delivery.
- Discovery probes are authenticated and rate-limited. Remote destinations pass public-HTTPS/SSRF validation, metadata responses are bounded, peer metadata is capped, and peers are never recursively crawled or automatically followed.
- Discovery reachability is not proof of successful signed delivery or feed ingestion. Inbox/outbox delivery, activity persistence, feed materialization and recovery remain separate acceptance tests.
- The ten-repository source architecture, member-owned Blogger media, remote-origin media policy, creator ownership and production deployment boundaries remain unchanged.

## Federation ownership and portability

- `federation` owns provider-neutral ActivityPub/WebFinger protocol behavior and protocol conformance; it must not depend on Cloudflare APIs.
- `blogger-and-GitHub-` owns product identity, Blogger member ownership, authorization, visibility, moderation, blocks, follow/interactions, activity records and delivery state.
- Cloudflare Workers, Queues, Cache and D1 are replaceable hosting, transport and durable metadata adapters. D1 is the current Main-owned metadata persistence implementation, not the protocol authority or the heart of federation.
- The former 15 curated instances are historical seed suggestions only, not a federation allowlist. User-directed discovery accepts public peers subject to Main's safety, moderation, SSRF and rate-limit controls.
- Remote media binaries remain on their originating instances; Testagram member-authored binaries remain on each member's own Blogger blog.

## Version 114 — Shared Explore, News and Sports route contract

- Main exposes dedicated `#/news` and `#/sports` destinations through the same lazy-loaded Explore Studio used by `#/explore`. Category-specific page headers and tab state are route-derived; they do not create duplicate discovery inventories, ranking engines or APIs.
- Main CI and cross-repository integration checks accept the shared category route boundary while preserving source attribution, privacy, ranking, moderation and pagination contracts.

## Version 113 — Origin-hosted federation media, remote profiles and curated instance discovery

- Remote ActivityPub attachments remain at their originating server. Main stores bounded object/actor/attachment metadata and exact canonical URLs; the client renders validated HTTPS media directly from the remote origin. Federation does not import, mirror, proxy, cache or re-host remote bytes in Blogger, D1, R2, CDN or VPS.
- The previous opt-in remote-media-to-Blogger ingestion experiment is retired. Main's import/status/complete endpoints return HTTP 410, and the Worker no longer imports, schedules or reconciles remote media import jobs. Historical migration tables and rows are retained untouched; the dormant legacy module is not imported by the runtime.
- The Home feed, discovery/search surfaces and cross-page Fediverse pulse show remote content alongside local/Blogger posts with source attribution. Remote actors open as remote profiles with canonical actor URL, handle, instance domain and explicit Follow action. They are never converted into local account records.
- Instance discovery is limited to 15 curated global candidates. Main checks public instance/NodeInfo metadata live before reporting reachability, intersects peer metadata with the same shortlist, and does not recursively crawl peers. This directory is not a network-wide allowlist: actor resolution and ActivityPub delivery to existing remote actors remain independent.
- Existing local account records, Blogger ownership, D1 data, production routes, secrets and webhook endpoints remain untouched. No production deployment is performed by the contract change.

## Version 112 — HTTP-only frontend validation and no-browser CI

Main CI validates the built SPA, viewport metadata, JavaScript bundle, manifest, icon and service worker using local HTTP requests only. Playwright/Chromium browser automation is not a required CI or release gate. Cloudflare preview verification runs only when deployable Worker/frontend source or configuration changes; documentation and workflow-only changes do not wait for a preview build.

## Version 109 — Blueski D1 metadata authority and GitHub push orchestration

- The canonical production metadata database is `blueski-core`; `flixnet-social` is not the production D1 binding.
- Repository pushes invoke a read-only reusable ten-node workflow hosted in Main. Main pins the Actions Rank verifier by immutable commit and validates the exact producer commit plus the ten-node mesh using only producer ID, commit SHA and contract version. The existing `fusion-mesh-adapter.yml` adds a read-only push caller to Main; Actions Rank remains contract-only and offline-evaluation focused, with no duplicate runtime workflow.
- GitHub Actions remains a repository control plane, not a per-member event bus. Public media binaries stay in each member's Blogger blog; D1 stores metadata only. No public-media R2/KV/Queue fallback is introduced.

## Version 108 — Upload transport versus media storage and direct playback

- Main may transiently forward selected image uploads through Mail2Blogger to the creator's own Blogger blog; no image bytes are persisted in Cloudflare. Video binaries upload directly in the Blogger native editor.
- The Worker may issue a bounded 64-byte signature/range probe, immediately discarded. It never serves or relays playback bytes; all playback and seek ranges go directly to Blogger.
- The ten-repository CI mesh, canonical API contract and metadata-only D1 ownership remain unchanged.

## Version 107 — Blogger binary origin, Cloudflare metadata and ten-repository source integration

- The central API contract is pinned to `6a7c8624e4c7f7da3f24b29dfb2c915ab4fa7ddc`; the registry enumerates all ten integrated repositories.
- Each creator's own Blogger blog is the binary origin for authored public images and videos. Main Worker and D1 own authorization, metadata, verified URLs, provider IDs, MIME, size, dimensions, duration, hashes, visibility and lifecycle. During image upload only, Main may transiently forward selected image bytes through Mail2Blogger to the creator's own blog; it does not persist them. Video binaries upload directly in Blogger's native editor. For playback, a bounded 64-byte signature/range probe is discarded immediately and all playback bytes/seek ranges go directly from the client to Blogger.
- The Worker never stores, caches, streams, transforms or relays complete media payloads. A bounded `Range: bytes=0-63` sample is allowed only for signature/range verification and is discarded immediately; all playback bytes and seek ranges go directly from the client to Blogger.
- The API asset contract requires `storage_provider: blogger`; Flutter rejects Cloudflare metadata endpoints as media byte origins. Native Blogger player tokens remain opaque and no-store.
- The Main CI checks all ten source repositories. All ten repository adapters use the immutable reusable verifier release `2dc808f30b15a59946f9df9b1e7410e56afd1ced`; the ten-node sweep requires ten matching acknowledgments. This is CI/control-plane integration only, not a production runtime event bus.

## Version 101 — Historical ten-node API contract and cross-repository pin alignment

- The central API contract revision is pinned to `59aa9300ee3b4d64d2951c658bd6c137f4b0a879` (API repository source snapshot `2de7e072e2c33209856634b1f4867d29f69e84bb`), which records the ten-node registry and updated acknowledgment tests.
- Two controlled event IDs were reconciled with ten of ten accepted receipts each, zero missing nodes and zero conflicts in read-only Actions Rank run `51633000014`.
- The evidence remains CI/control-plane only. Production event transport is not implemented; retention/archival acceptance and a separate activation review remain mandatory.


## Route 1 and Route 2 — shared Blogger publication identity

- **Route 1 (hybrid VPS relay):** Main authenticates the member, verifies the writable connected Blogger blog and authorizes one operation. Main sends a short-lived, signed, Cloudflare Access-protected request to the bounded Backend relay. The relay forwards the operation to that member's Blogger blog and returns a provider receipt; Main verifies and commits the canonical D1 receipt and feed indexes. The VPS does not authenticate members, choose blogs, write D1, or persist access tokens, post bodies, cookies or media bytes. Its persistent state is limited to bounded idempotency/terminal receipts.
- **Route 2 (direct Blogger):** Main first admits the operation and issues a one-attempt provider claim. The client then calls Blogger directly, without the VPS in the provider path, and submits the resulting post identity to Main for owner-scoped canonical reconciliation. Main never receives the Blogger token or post body through these admission/reconciliation requests. This direct route currently supports published text and links only; it does not support media attachments or drafts. Media posts and draft creation must use the validated Route 1 relay or Blogger's native editor.
- **One identity across both routes:** Both use Blogger customMetaData.blueskiPublishKey. A provider-attempt ID fences one direct attempt; it is not a replacement idempotency key.
- **Safe handoff:** Route 1 may hand off to Route 2 only when the relay is proven to have failed before contacting Blogger. A Blogger provider quota/rate-limit rejection is shared by both routes. An ambiguous provider outcome must be reconciled using the same operation key and must never trigger a competing insert.
- **Current production state:** Route 1 remains disabled by default. Route 2 remains governed by Main admission and canonical receipt reconciliation. Neither route is declared live end-to-end merely because its source and contract tests pass.

## Version 100 (historical; superseded by v126) — Nine-core plus one supporting Data Centre integration mesh and runtime boundary

- The canonical mesh registry and receiver-acknowledgment schema are pinned to the immutable API contract checkout recorded in `integration-contract.json`.
- The registry state is `ci-control-plane-active-runtime-event-transport-not-implemented`: CI ledger validation and receiver adapters are present, but production runtime event transport is not accepted.
- Only explicitly marked controlled test events may be created while runtime transport remains inactive. Normal production publication must fail closed.
- `Trendyzima/Testagram-data-centre-` is the tenth supporting integration repository, not a tenth product runtime. It preserves historical source and participates in read-only boundary conformance; its receiver may write only its own metadata acknowledgment branch.
- The standalone Data Centre PostgreSQL/B2/R2 media service, FFmpeg/HLS video platform, notification/platform APIs, VPS node-control-plane, Android removable-storage node, Linux node-agent/maintenance worker and historical realtime Worker remain archive-only. Blogger is the durable member-owned media origin; Main/Cloudflare owns production state.
- Ten integration receiver acknowledgments—one from each authoritative repository, including Federated Content—must match the event ID, digest, source commit and registered node identity. Data Centre is auxiliary read-only conformance support outside the ten and never acknowledges as a mesh node. Conflicts, duplicates, missing receipts and unreadable acknowledgments remain failures, not successful delivery.

## Version 97 — Dynamic Main-owned public policy documents

- Privacy, Terms and Blogger Media Policy content is stored as versioned Main D1 `legal_documents` records and served only through the Main public read-only API.
- GitHub Pages serves CSP-restricted shells with no embedded policy body text. The viewer fetches from `api.blueski.top`, sanitizes allowed HTML elements/classes/links and exposes a retry state.
- The Worker release applies/verifies the versioned D1 migration only through the explicit operator-approved migration workflow. Pages release waits until all three published policy documents are readable from the live Worker.
- The Main regression suite validates the shells, sanitizer, API contract and canonical migration; this contract no longer requires policy text to be embedded in public HTML.

## Version 96 — Blogger + Cloudflare + bounded VPS video-feed ingestion and canonical federation discovery

- The platform has three cooperating layers: each member's Blogger blog is the durable publishing/media origin; Main Worker/Pages and D1 are the product, identity, ownership, feed and federation authority; the Instabox VPS runs only the isolated video-feed metadata ingestion worker from repository nine.
- The VPS worker reads public Blogger Atom feed metadata for a specific connected blog and returns candidate post IDs/metadata to Main. Main accepts only candidates already matching the member-owned Blogger ownership ledger and writes metadata-only candidates into a D1 queue capped at 500 pending rows with a four-hour TTL. A separate Main verification batch re-fetches the exact Blogger post with that member's OAuth grant and verifies ownership, public blog/profile state, canonical URL, LIVE status and native video classification before public-feed promotion.
- The worker stores only bounded metadata manifests/job payloads/checksums, never video bytes, OAuth credentials, cookies, private content or playback URLs. Blogger remains the only durable binary media host; clients play directly from Blogger.
- Scratch TTL is at most four hours and successful Main/D1 acknowledgment requires immediate authenticated deletion. Default scratch ceiling is 10 MiB/100 files, max manifest 256 KiB, one concurrent job, one fetch per blog every 15 minutes and at most 12 jobs/hour; operators must configure lower limits if the provider plan requires it.
- Main's durable admission budget is six jobs per rolling hour with a 30-minute per-blog cooldown; verification batches are limited to 10 candidates, concurrency five and five-second requests. The VPS worker's independent ceiling remains 12 jobs/hour and a 15-minute per-blog cooldown. Main remains available when the VPS sleeps or fails. Verified D1 video metadata and Blogger playback continue; only new ingestion is deferred. No keep-alive traffic, fake requests or wake loops may defeat provider free-tier terms.
- Federation remains entirely on Main/Cloudflare: WebFinger, NodeInfo, actors, inbox/outbox, signing keys, persistence, remote fetch and delivery are never hosted on or routed through the VPS. `blueski.top` is the canonical public handle domain; `api.blueski.top` owns actor IDs and API endpoints. Cloudflare routes only apex `/.well-known/webfinger*` and `/.well-known/nodeinfo*` to the Main Worker, with route-ownership preflight and post-deploy verification.
- Actions Rank remains GitHub Actions-only evaluation; it does not use or operate the VPS. The historical full Go/PostgreSQL/Compose backend remains a non-production legacy stack.

## Version 94 — historical free-tier VPS containment guidance (superseded by v95)

- The Instabox Free-tier machine is not a host for the complete Testagram platform or the archived multi-service Compose stack. It may be used only as a short-lived, tightly bounded transitional bridge while the reported backend workload is inventoried and migrated.
- Do not run PostgreSQL + the full Go API + object storage + media services + Prometheus/Grafana + CI/ranking on the free-tier host. Keep video bytes on member-owned Blogger origins and run CI/offline evaluation on ephemeral GitHub-hosted runners.
- Measure provider CPU/RAM/disk/bandwidth quotas and real peak host telemetry before making any capacity claim. Preserve memory/disk headroom, cap concurrency/connections/queues, rotate logs, back up off-host and respect provider idle-pause limits. No keep-alive polling or repeated wake cycles.
- Historical no-VPS guidance is superseded by v94's narrow metadata-only video-ingestion worker. It does not authorize the archived full-stack backend.

## Version 92 — nine-repository integration and no-VPS production boundary

- The nine integrated repositories are Main, Flutter, API contracts, Actions Rank, Federation, CDN compatibility, ranking research, Community Notes and the legacy backend migration source.
- `Trendyzima/Testagram-backend-` is repository nine and the owner-reported current Instabox workload/source to inventory and migrate; it is not a target runtime. `Testagram-data-centre-` remains supporting/legacy.
- Main remains the sole production runtime and authorization/data authority on Cloudflare. GitHub Actions uses ephemeral hosted runners for CI and offline evaluation. No general-purpose VPS backend or persistent self-hosted production dependency is permitted; the only VPS allowance is the separate optional, bounded InstaBox Blogger video-metadata worker.
- Production domains are `blueski.top`, `www.blueski.top` and `api.blueski.top`.

## Version 90 — provider-neutral mixed-media ranking and chronological video discovery

- Video candidates from all eligible providers compete in one ranking pool using Main's shared relevance, freshness, followed-creator/topic, watched-author, mute, not-interested and creator/topic-diversity signals.
- Provider identity is attribution metadata, not a ranking boost or penalty. No fixed Blogger/YouTube or Blogger/Fediverse ratio is permitted.
- For You, diversity limits creator repetition and topic repetition without removing eligible inventory. Following filters to followed creators before deduplication and is strictly newest-first across followed creators. Latest is strictly chronological across every eligible provider.
- Duplicate YouTube assets are collapsed; when a creator's own Blogger post and connected-channel record represent the same asset, retain the creator-owned Blogger post. Cross-creator copies preserve original channel attribution.
- Text, image and video remain eligible in a unified social candidate pool. Provider mix is determined by candidate availability, relevance, freshness and creator/topic diversity; quality tests must not enforce provider quotas or minimum exposure ratios. Actions Rank evaluates quality using synthetic mixed-media fixtures and Main's authoritative regression; it never fetches member feeds or serves production ranking.
- Main's browser-side Gemini topic cache uses normalized content-sensitive keys so edited titles, labels or excerpts cannot retain stale semantic annotations. Shared server annotations remain public-content-only and content-addressed.
- Blogger remains the only Testagram-authored video destination and the only native playback path. External video metadata remains read-only; no external player, iframe, upload or media-host fallback is introduced.

## Version 86 — AI-assisted ranking orchestration through GitHub Actions

- Gemini remains a server-side Main Worker capability. When a bounded public-content topic batch is annotated, Main may send Actions Rank a privacy-minimized `feed-impulse` event.
- The event contains only a stable signal ID, timestamp, fixed source/type, model alias and aggregate candidate/annotation counts. It must never include post text, topic names, account IDs, private feed history, engagement history, profile attributes, OAuth tokens or production database access.
- The Actions Rank `feed-ranking-evaluation` workflow accepts these signals, writes a compact run summary, and executes relevance, freshness, creator/topic diversity, resurfacing, chronological-feed and Federation regressions. It also runs on a ten-minute GitHub Actions schedule and manual dispatch; no VPS or always-on runner is required.
- GitHub Actions evaluates and validates algorithm improvements asynchronously. Main's Worker remains the low-latency, per-member live ranking authority and applies privacy, blocks, mutes, following chronology, exposure fatigue and safety constraints before any feed item is returned.
- AI-triggered runs are globally throttled in Main to at most one dispatch per ten minutes. Missing/invalid dispatch credentials or GitHub Actions failures must never interrupt feed rendering.

## Version 85 — unified media upload coordination and cross-repository audience guards

- Testagram-authored video has one destination: the creator's connected Blogger blog. The native player resolves verified Blogger CDN media or Blogger's opaque native player token; YouTube source discovery is metadata-only and must never become an upload, storage, or playback fallback.
- The Main integration branch is the executable source for v85 validation; the Actions Rank suite must assert the redirect-only Blogger CDN handoff and exact owner-verified media-picker behavior rather than legacy Worker-proxy or YouTube-upload assumptions.
- v85 source validation is kept current with the Main integration head so cross-repository tests exercise the same Blogger-only media contract and do not preserve obsolete assertion text.

- Main owns the shared media upload coordinator and production upload routes. Composer, profile media, threaded replies, public community discussions, Pages branding, Marketplace product media and the media library must use the shared Blogger upload orchestration and attach only owner-verified Blogger assets.
- Public creator media is stored in the publishing member's own Blogger blog. Exact Blogger post/media reconciliation is required before an asset is selected or published; Gmail acceptance or a prepared video draft is not proof of completed media storage.
- Federation exports media metadata only and must preserve ActivityPub audience addressing. A followers-only Note with attachments remains addressed only to the actor's followers and must not be promoted to ActivityStreams Public.
- Actions Rank remains CI and contract only. Its integration workflow runs Main's shared orchestrator, every-surface Blogger-owned media-picker regressions, the retired Fediverse media-import endpoint and origin-reference regressions, plus Federation's protocol conformance suite. Rights confirmation never enables remote-media fetching or re-hosting.
- Private direct-message history is read-only: Main may display legacy encrypted history, but all new sends fail closed with `E2EE_NOT_READY`. Re-enable sending only after verified client-side encryption, device-key verification, recipient authorization, ciphertext persistence and membership-rechecked delivery pass end-to-end acceptance. Public Blogger URLs are never a private-media fallback.

## Version 84 — direct Blogger CDN video delivery and native token privacy

- Direct Blogger-hosted video files are assigned to the browser's native video element using the validated original HTTPS Blogger CDN URL. The feed must not rewrite them to a Worker proxy or redirect endpoint.
- The browser requests video bytes, byte ranges, seeks and buffering directly from the creator's Blogger CDN. The Worker is control-plane only for feed discovery, creator/post ownership checks and native `video.g` token resolution; it never relays video bytes.
- Blogger's opaque `video.g?token=` player remains in Blogger's native iframe with Blogger-owned controls. Token-bearing resolution responses must use `no-store` and must never enter Worker Cache API or CDN edge caches.
- The legacy registered-media redirect endpoint may remain only for compatibility with older references; new feed entries must not depend on it.
- Testagram CI and this contract require the direct-CDN parser regression, native token no-store regression, Blogger video discovery regression, and real Android/desktop provider acceptance to remain separate.

# Actions Rank integration contract

**Machine-readable contract version: 94**

## Contract version 85 — Blogger-only video publishing and playback

This v85 policy supersedes the historical v81–v84 dual-provider upload experiments and is the only active media rule.

- Testagram-authored videos are published only through the authenticated member's own connected Blogger blog and Blogger's native editor.
- Main prepares the owner-scoped Blogger draft, synchronizes the exact post and verifies the Blogger-native player before feed attachment.
- Direct Blogger CDN files use the native HTMLMediaElement/Flutter video_player with browser-to-Blogger byte-range requests. Opaque Blogger video.g tokens stay in Blogger's native player.
- No YouTube or Vimeo upload, embed, iframe, fallback player, media proxy or playback dependency is permitted. Legacy YouTube upload endpoints return HTTP 410.
- Optional read-only YouTube discovery, if enabled, is external metadata/link information only; it is excluded from Testagram-authored video inventory and never initializes a player.
- Blogger is the only canonical public media binary host. D1 stores metadata only; Worker, CDN and Actions Rank never store or relay media bytes.
- Acceptance covers both Blogger-native playback modes, one active Reel player at a time, seeking/range recovery where supported, fullscreen and Android/desktop behavior.



Version 83 makes Blogger-native editor upload the primary video publishing path in the member-owned composer. Testagram prepares the exact draft in the member's own Blogger blog; the member completes binary upload in Blogger's native editor; Testagram synchronizes and verifies the native player before attachment. This historical version 83 policy is superseded by contract v85: YouTube upload, embedding and playback are disabled; only Blogger-owned videos enter the native video inventory. Version 82 hardens the optional YouTube resumable path with file-fingerprint-bound recovery, provider processing/visibility verification, made-for-kids preservation and verified Blogger post attachment. Version 81's equal-destination priority is superseded by this Blogger-first contract. The active v85 player preserves both Blogger-native playback modes and creator attribution; YouTube is never a player provider. Version 80 closes the member-owned YouTube resumable-upload schema release gate. Actions Rank now requires the Main deployment workflow to apply or detect the resumable-upload base migration, the file-fingerprint migration and the made-for-kids declaration migration, then verify the complete owner/channel/idempotency/progress/encrypted-session/fingerprint/audience/status column set. The contract also checks that the Worker binds retries to the same file fingerprint and explicit audience declaration, and that uploaded videos are verified against the connected member-owned channel before they can be attached to a Blogger post. Actions Rank remains contract and CI only; all media runtime, D1 and publishing remain in Main.

Version 65 makes decentralized Blogger ownership an explicit production invariant. Each member publishes and manages content only through Blogger blogs discovered under that member's authenticated Google authorization; the configured platform Blogger blog is not a member publishing destination, upload target, media library, or creator-sync source. The unified public index continues aggregating eligible public posts from registered member-owned blogs, and historical platform-blog content is not deleted as a side effect of destination isolation. The frontend's existing feed rendering and central connected-blog management/composer experience remain unchanged. The account read endpoint exposes only member-owned blogs and derives stale onboarding status without repeatedly mutating Blogger connection or onboarding records. Runtime ownership checks, OAuth blog discovery, onboarding state, manual video synchronization, and scheduled shared ingestion must all enforce this boundary.

Version 69 scopes automatic Blogger onboarding to genuinely new Testagram identities. Existing members are not interrupted; a member returning from Blogger OAuth is prompted to finish setup only when their owned blog is still missing. The authoritative Worker discovers blogs only through the member's OAuth grant. If no blog exists, the member creates it in Blogger's own setup experience and Testagram rechecks the owned blog list. Blogger API v3 does not expose a Blogs.insert operation, so Testagram must not claim to create blogs programmatically. ActivityPub actor IDs remain rooted in the Testagram origin and handle, independent of Blogger blog IDs. Existing unified-feed rendering and ranking remain unchanged.

Version 57 adds end-to-end feedback for rights-gated Fediverse media imports. The authoritative federated feed card polls the authenticated, owner-scoped `/api/federation/media/import-status` endpoint with bounded retries and distinguishes verified Blogger-hosted copies from pending reconciliation, Blogger-native-editor video steps, unsupported external-host items and terminal failures. Actions Rank runs the UI/runtime regression against the authoritative main repository; Gmail acceptance alone is never reported as completed Blogger media storage.

Version 52 replaces the editor-only image handoff with documented Mail2Blogger image ingestion while retaining Blogger's native editor for video. The shared picker sends bounded JPEG/PNG/GIF bytes through the authenticated Testagram Worker to Gmail's documented `users.messages.send` media-upload URI using the member-authorized `gmail.send` scope, then reconciles the unique Blogger draft marker and verifies the exact Blogger-hosted image before selection. JPEG sources up to 12 MB are optimized to a 3 MB delivered limit; PNG/GIF are preserved and must be at most 3 MB. Gmail acceptance is never treated as Blogger storage. Pending upload keys are persisted by owner/blog/purpose and reconciled after reload before any retry; the Worker uses an owner-scoped upload job and byte fingerprint to prevent duplicate sends. The Mail2Blogger address and Gmail refresh token are encrypted at rest, the member must confirm Blogger's Save emails as draft posts setting, and unexpected immediate publication fails closed. Video remains a metadata-only Blogger draft followed by upload in Blogger's editor. The contract keeps D1 metadata-only for media binaries, disables arbitrary URL registration, rejects public Blogger media in private communities, and keeps private messages and federated media outside the public Blogger store. Testagram CI requires the shared Blogger media picker, private-message confidentiality guard, Mail2Blogger settings, MIME builder, migrations, regression tests and production OAuth configuration checks.\n\nVersion 53 standardizes one reusable `BloggerMediaPicker` component across post composition, threaded replies, profile avatars/covers, public community discussions, the media library, Marketplace product photos and Page logos/covers. The picker delegates all local-file preparation, Mail2Blogger image ingestion, Blogger-editor video handoff, exact draft reconciliation, upload-status recovery and owner-verified asset registration to `src/media-upload-orchestrator.ts`. Every selection returns a verified owner- and connected-blog-bound Blogger asset ID; composer attachment batches carry those IDs rather than caller-supplied public URLs. The legacy arbitrary URL registration route remains disabled. Private communities suppress existing public Blogger media and reject new attachments, and private-message history remains read-only; new sends are disabled until a separate verified end-to-end encrypted delivery protocol is complete. Profile, Marketplace and Page Worker routes resolve asset IDs against the authenticated owner's registered Blogger image assets; they do not trust arbitrary HTTPS URLs as proof of ownership. Public post attachment batches accept only existing owner-scoped Blogger media asset IDs and reverify the provider reference; the legacy direct URL registration endpoint is disabled. Private-message attachments and private-community attachments remain separate privacy workstreams because Blogger media is public; the Worker rejects Blogger media in private communities. Federated media remains hosted by its originating server. Direct image ingestion uses the member-authorized Gmail API Mail2Blogger path for JPEG/PNG/GIF; Gmail acceptance is not upload success until the unique Blogger draft and provider-hosted image are verified. Video remains on Blogger's native editor.

Version 50 adds an executable profile-avatar regression to the three-repository contract: the avatar UI must delegate to the shared Blogger media orchestrator, revoke local preview object URLs, and select only an owned, verified Blogger-hosted image. The test runs in authoritative Testagram CI and Actions Rank verifies its source and workflow wiring. Version 49 introduces one shared Blogger media orchestrator for profile avatars, post composition and threaded replies. It centralizes local-file metadata validation, owner-scoped idempotent upload-session creation, Blogger-editor handoff, exact post synchronization, upload-status reconciliation and owner-verified media-library attachment. It explicitly preserves the provider boundary: Blogger's native editor receives the binary file; Testagram does not send file bytes through an undocumented Blogger API upload route. The legacy Worker binary endpoint remains disabled (HTTP 410). CI guards the shared client contract and all feature integrations; real authenticated Blogger upload remains a provider acceptance check, not something CI can simulate. Version 48 aligned the recursive text-reply composer with the authenticated Blogger media lifecycle: replies retain the existing recursive Worker/D1 model, support up to four owner-verified Blogger references, refresh the media library only after verification, and expose the metadata-only upload-session → Blogger-native editor → draft-sync/status flow without claiming that Testagram transfers file bytes.

Version 47 adds the dedicated Testagram moderation workspace to the authoritative runtime contract. The report and seller-verification queues use the existing moderator-protected Worker endpoints, uncached authenticated reads, explicit decision notes and responsive route UI. The contract also requires the moderation route regression in Testagram CI, the open-ended infinite Home feed, direct/hash navigation to restore the correct Saved/Home feed mode, the complete search-refresh dependency signature including route revision, and a single authoritative route registry shared by navigation and deep-link parsing with round-trip coverage for every registered page. Desktop Chromium acceptance now exercises the anonymous restriction, authenticated moderator report queue, seller verification queue, decision mutations and responsive overflow. Moderation remains owned by the main Worker; Actions Rank remains a read-only validator.

Version 46 adds `worker/publishing.ts` to the required authoritative runtime inventory and keeps its Blogger publishing contract covered by the cross-repository validator. It also aligns the contract's exact source tokens with the UTF-8 runtime text so punctuation and loading-state assertions cannot drift through escaped-versus-literal representations.


## Version 82 — member-owned YouTube resumable upload and publication guarantees

The primary Testagram post composer supports device-video uploads to the authenticated member's own connected YouTube channel. Main owns the uploader (`src/YouTubeVideoUploader.tsx`), Worker routes (`worker/youtube-upload.ts`), OAuth scope, resumable sessions, upload state and provider reconciliation. The upload uses YouTube Data API v3 resumable transfer in bounded 8 MiB chunks, with a 2 GiB ceiling and explicit supported MIME types. Browser transfer progress is not provider processing completion.

Every upload job is owner-scoped and idempotent. Its identity is bound to the selected file's ordered SHA-256 block fingerprint, connected channel, MIME type and complete upload metadata. A retry must reconcile the existing job first and must use the same file, channel, MIME type and metadata. The resumable session capability is encrypted at rest in D1 and never returned to the browser. D1 stores metadata and lifecycle state only, never video bytes.

A video becomes eligible for a public feed only after YouTube confirms the same connected channel, `processingStatus=succeeded`, `uploadStatus=processed`, public visibility and `embeddable=true`. The member's explicit made-for-kids declaration is persisted and preserved. Private, unlisted, failed, deleted, blocked, moderated or non-embeddable videos are excluded from public feeds. The official privacy-enhanced YouTube player and canonical watch URL are used; Testagram never proxies or re-hosts YouTube bytes.

Attaching a new upload to a post must target the same member's connected Blogger blog and use the privacy-enhanced `youtube-nocookie.com` embed. Main independently verifies the owner-scoped upload row against the connected channel, the Testagram-upload marker, public visibility and embeddability. Arbitrary video IDs, another member's videos and unverified uploads are rejected. Existing Blogger post idempotency and unknown-outcome reconciliation remain mandatory. Blogger-native videos continue through the member's Blogger editor and native player as a separate first-class path.

Required real-provider acceptance remains separate from CI: Android and desktop member-owned uploads, channel ownership and processing verification, privacy/embeddability enforcement, retry/reload recovery, Blogger post attachment, unified-feed visibility and playback. Federation only serializes eligible verified public ActivityStreams Video references; it owns no YouTube OAuth, upload, storage, fetching or playback proxy.

## Version 81 — dual-provider member-owned video publishing

- Every member can choose either their own connected Blogger blog or their own authorized YouTube channel when publishing a video. Neither path is demoted to an obsolete fallback.
- Blogger video bytes are uploaded through the member's Blogger editor. Testagram synchronizes the exact post and verifies either a direct Blogger-hosted video or the tokenized native `www.blogger.com/video.g` player.
- YouTube video bytes use member-authorized resumable upload, fingerprint-bound recovery, connected-channel ownership checks and processing/embeddability verification.
- The shared visibility-aware player renders both Blogger's native player and YouTube's privacy-enhanced embed in the unified and vertical video feeds on Android and desktop.
- D1 remains metadata-only. Blogger and YouTube remain the permanent binary hosts. Private/unlisted YouTube media is excluded from public feeds.
- Actions Rank only enforces these contracts; all publishing, provider OAuth, upload execution and feed rendering remain in the authoritative Main repository.

## Mastodon and Fediverse instance discovery contract (version 56)

- The authoritative Testagram Worker owns authenticated, rate-limited per-domain instance discovery; the Federation repository remains a protocol library and Actions Rank remains a read-only validator.
- Discovery reads Mastodon v2/v1 instance metadata, NodeInfo schemas 2.1/2.0/1.1/1.0 and the optional public peer list. Mastodon v2 activity statistics are normalized from `usage.users.active_month`; absent fields remain null.
- User input and peer domains must pass public-hostname validation. HTTPS is required, redirects are rejected, JSON responses and peer counts are bounded, NodeInfo relations are allow-listed, and the NodeInfo target must remain on the requested host.
- Discovery is opt-in per domain. It is not a global directory, unbounded peer crawler, trust decision, automatic Follow, or automatic post export.
- Testagram CI must exercise discovery metadata normalization, cross-origin NodeInfo rejection, unsafe peer filtering, authentication, rate limiting and the discovery UI being available before a member enables their own actor.
- The manual Worker deployment workflow must verify that `/api/federation/instances?domain=mastodon.social` reaches the authenticated handler and returns HTTP 401 when unauthenticated, not a generic 404.
- Live Mastodon Follow acceptance, inbound delivery, outbound Create/Update/Delete and Blogger media round-trip still require a connected real account; passing static and mocked-response CI does not claim that live test has been completed.

## Fediverse media migration contract (version 55)

- When a member imports a public Fediverse post, Testagram must process every eligible attachment through the unified media-import lifecycle rather than leaving the media permanently dependent on the origin server.
- The initial destination is the importing member's connected Blogger blog, using the existing owner-scoped Testagram media identity and Blogger authorization. Each attachment retains the original ActivityPub actor, object ID, canonical URL, source media URL, caption and alt text.
- Re-hosting requires an explicit member confirmation that they have redistribution rights. Public addressing alone is not a license. Followers-only, private, deleted, blocked, moderated, encrypted, direct-message and private-community media must never be copied to public Blogger storage.
- JPEG, PNG and GIF are the currently automated Mail2Blogger formats, subject to the 3 MiB delivered-byte limit and exact Blogger draft reconciliation. WebP/AVIF/other image formats require a verified conversion path. Video remains on the supported Blogger native-editor path until automated binary ingestion is independently proven. Audio and documents require a separately approved Google-hosted provider and remain pending.
- The runtime must not store binaries in D1, KV, Durable Objects, Cache API, R2 or Worker static assets. New Blogger video-feed entries use the verified native Blogger player or a direct, validated Blogger CDN URL; the browser fetches video bytes, byte ranges, seeking and buffering from the creator's Blogger CDN without a Worker video proxy. A legacy registered-media redirect route may remain for older references, but new video playback must not depend on it. The Worker must reject unapproved hosts, must not persist or relay video bytes, and must not proxy unimported remote media or become a permanent media host. Cloudflare remains limited to authenticated control-plane operations, bounded upload orchestration and metadata.
- Jobs are idempotent by owner, connected blog, ActivityPub object and attachment fingerprint. Gmail acceptance is not upload success; only an exact, owner-verified Blogger asset marks the attachment verified. Uncertain sends are reconciled before retry.
- Actions Rank remains a read-only cross-repository validator. Federation remains a protocol library and conformance suite; the authoritative Worker owns import APIs, queues, permissions, provider delivery and media lifecycle.

## Purpose

The federation protocol checkout is immutable and must match the protocol revision pinned by the authoritative Testagram runtime and CI (`21905ff4f4bac9e3efe37d1a501f0cf425ecb8b3`). Testagram CI and Actions Rank CI use the same immutable revision so protocol conformance cannot drift independently between the three repositories.

Actions Rank is Testagram's cross-repository integration contract and CI guard; scheduled editorial execution remains in the authoritative Testagram repository. The Testagram runtime is fused into `Trendyzima/blogger-and-GitHub-`. This repository is not a second publisher or production service.

Version 45 upgrades the News, Sports and Entertainment discovery desks without creating a second news publisher. News promotes a lead story and recent conversations from the existing eligible public Blogger/Fediverse inventory, retains image/video previews, original creator and source attribution, canonical post navigation and safe remote links, and explicitly discloses that it is a community discovery feed rather than an independently verified newswire. No headlines, engagement or publisher claims may be synthesized. Sports and Entertainment retain category-aware public post filtering with distinct responsive media layouts. The shared two-minute refresh, ranking diversity, privacy gates, infinite pagination and all data ownership remain in the authoritative frontend; the dedicated editorial assertions are mandatory in frontend CI. Version 44 aligned the X-style Explore category navigation and category-aware content filters with the existing two-minute shared discovery freshness clock. Explore exposes Explore, Trending, News, Sports and Entertainment tabs; Trending routes to the authoritative Trending surface, while the editorial categories filter real loaded public posts and never synthesize headlines or activity. The compact mobile hierarchy, creator follow actions, mixed Blogger/Fediverse feed, media-first cards and infinite pagination remain owned by the main frontend. Version 43 aligned the contract with the two-minute shared discovery freshness clock and retains the Search freshness gap closure: the active authenticated /api/search query is re-requested on the shared visible-page refresh cadence, and Search exposes a manual Refresh results action. Desktop/mobile Chromium acceptance must exercise that action. Trending and Hashtags continue to share the same visible-page feed refresh, real topic media previews and honest loaded-window activity pulses. The authoritative frontend continues to own all discovery data, ranking, privacy decisions, API behavior and navigation.

## Component boundaries

| Component | Owns | Must not do |
|---|---|---|
| Testagram frontend | Discovery signals and deterministic two-hour 2:1 Blogger/Fediverse feed interleaving over authenticated, eligible public remote posts | Fetch an unbounded second feed or expose private data |
| Existing Worker | Authenticated social APIs, personalized feed ranking, authenticated federation discovery, Blogger media metadata and production federation HTTP routes | Delegate member-specific ranking or identity to scheduled jobs |
| Blogger | Canonical public posts and image/video binary media | Become a source for synthetic member activity or move binaries into a competing store |
| GitHub Actions in Testagram | Scheduled editorial execution, read-only health, weekly report, CI | Run a VPS, access D1/PostgreSQL, or create a new API |
| `actions-rank` repository | Cross-repository contract and CI verification | Host duplicate application, publisher, API, database, or deployment runtime |
| `federation` repository | ActivityPub protocol primitives, profile contract and conformance tests | Host a second production Worker, database, member identity, or delivery service |

## Blogger-native media synchronization contract (version 36)

- Blogger API v3 `posts.insert` is used only with its documented JSON `Post` resource and `isDraft=true`; generic client-library upload helpers are not evidence of binary-upload support.
- Testagram's authenticated `POST /api/media/upload-session` accepts bounded file metadata and an owner-scoped idempotency key, creates a labelled Blogger draft, and records a D1 lifecycle job. It never sends the selected file bytes.
- The member completes binary ingestion through Blogger's own editor. The composer labels local files as preview-only and never publishes them as verified media.
- `GET /api/media/upload-status?key=…` reconciles uncertain or stale draft creation by the stored Blogger post ID or unique marker. A job becomes verified only after a reference from the matching connected blog and post passes media verification.
- Draft discovery uses Blogger's documented lowercase `draft`, `live`, and `scheduled` status values, author view, bounded pagination, and metadata-only listing. Synchronization rechecks the selected post on the exact returned page before fetching its body.
- Media synchronization validates the exact blog/post identity, verifies Blogger-hosted image URLs, direct video references and native Blogger video embeds, and maintains idempotent `blogger_media_sources` relationships. Source timestamps are monotonic; failed, truncated or stale syncs cannot remove newer valid links.
- D1 stores upload lifecycle, ownership and media metadata only. It never stores media bytes. The legacy `POST /api/media/upload` endpoint remains disabled (HTTP 410); do not reintroduce guessed multipart upload or private Blogger editor endpoints.
- `tool/test_blogger_media_bridge.mjs`, `tests/media_upload_jobs_test.py`, and the Blogger media CI workflows guard the upload-session, interrupted-session recovery, bounded provider reads and synchronization contracts. Real authenticated Blogger image/video acceptance remains separate from deterministic CI.

## Threaded text replies, reply reactions and Blogger-hosted media (contract version 48)

- Nested text replies remain owned by the authoritative Testagram Worker and D1. The reply composer is keyboard-friendly, readable at mobile sizes, character-bounded, and preserves parent context and recursive thread hierarchy. The UI supports up to four ordered media references per reply; media-only replies remain disallowed while the existing reply body constraint requires text.
- Reply reactions are one-per-member, idempotent upserts with aggregate counts and the current member's selection. Existing visibility, block, ownership, rate-limit and deletion-cascade checks remain authoritative in the Worker; federation Likes are represented in the supported aggregate without inventing a custom outbound ActivityPub reaction type.
- Blogger remains the canonical binary store. Testagram stores only metadata and verified Blogger media references. The reply upload flow prepares an idempotent Blogger draft/session, guides the member to upload the same file using Blogger's native Insert image/video editor, then lists the member's drafts, synchronizes the selected post, verifies the resulting media, and attaches only owner-authorized registered media IDs. The UI explicitly discloses that selecting a file in Testagram does not transfer its bytes.
- The documented Blogger API v3 exposes post-resource operations, while Google's Blogger Help documents image/video upload through the Blogger editor. The contract therefore prohibits undocumented binary-upload endpoints, plaintext uploads through the Worker, R2 or any alternate permanent media store. See [Blogger API posts.insert](https://developers.google.com/blogger/docs/3.0/reference/posts/insert) and [Blogger image/video upload guidance](https://support.google.com/blogger/answer/41641).
- The new `20261212_social_comment_reply_media.sql` migration stores ordered references only. Dedicated social-engagement UI and conversation regressions remain required in the authoritative CI and the companion contract. Actions Rank verifies these guarantees; it does not own reply content, reactions, media binaries, member permissions, or production runtime.

## Universal identity contract

- The authoritative Testagram runtime owns the permanent `users.id` principal.
- Every principal has a permanent public `@handle` in `testagram_profiles`, keyed by `users.id`; it is provisioned before a Google sign-in session is issued and does not depend on Blogger authorization, a Blogger profile URL, or a blog ID.
- Handles are globally unique case-insensitively, constrained to 3–24 lowercase ASCII letters, digits or underscores, and may be changed only by the authenticated owner. Discovery and member-profile surfaces read them through `testagram_member_profiles`.
- The public handle is a presentation identity, not the canonical principal. Changing it must not change the Testagram user ID, email identity, media identity, Blogger ownership or ActivityPub actor ID.
- Each principal has one independently managed media identity and one verified primary email identity; secondary verified email identities may be added without changing the principal.
- Email is private authentication, verification and recovery data. It is never a ranking key, ActivityPub actor ID, public URL or public profile identifier.
- Blogger remains the binary media provider. Each media identity maps only to Blogger destinations authorized by that same Testagram user.
- Ranking, trending, recommendation and feed-impulse payloads use the permanent Testagram user ID or an approved pseudonymous key, never a login email.
- Federation actor IDs remain stable when a member changes their email address or username.


## Discovery signal contract

- Hashtags are derived from Blogger labels and explicit hashtag tokens in public post text; hashtag discovery is scoped to the posts currently loaded by Testagram.
- Topics use bounded English, Swahili, French, and Spanish stop-word cleanup plus adjacent title-phrase extraction; this is not language detection or translation.
- Momentum compares the latest three days with the preceding eleven days.
- Public place trends come only from place names explicitly present in public post titles or Blogger labels. They never use GPS or member profile locations.
- No engagement counters are fabricated.
- Suggestions use existing hashtag filtering and unified search.
- Personalized ranking remains in the existing Worker and respects member-specific relationships and preferences.

## Hashtag discovery studio contract

- The authoritative runtime implements the responsive Hashtag Discovery Studio in `src/hashtag-discovery.tsx` and `src/hashtag-discovery.css`.
- Discovery offers Trending, Latest, Media and Following views, topic detail pages, related tags, creator counts, rolling observed momentum and a hashtag-scoped conversation feed.
- Counts and momentum must be labelled as observations from the loaded discovery window; they are not platform-wide totals.
- Followed topics use the existing authenticated `/api/topics/follow` contract and are returned by `/api/topics` even when no current question uses the topic, so account-level ranking can apply them across devices.
- Mute actions use the existing member keyword-mute contract. Private content is never promoted into public hashtag discovery.
- Unicode hashtag parsing and stable keys must preserve non-Latin scripts; duplicate tags are normalized before aggregation.
- Federated posts remain attributed to their originating account and server. Testagram does not claim remote posts as Blogger-authored content.
- The hashtag discovery regression is `tool/test_hashtag_discovery.mjs`, invoked by the authoritative repository's `testagram-ci.yml` workflow.
- No second database, ranking runtime, or publishing service is introduced.

## Editorial safety contract

- New editorial items start in `pending_review`.
- Publishing requires a human approval identity and explicit confirmation of the configured Blogger account.
- Global automation and editorial publishing switches are separate and default off.
- The scheduler observes Nairobi local hours, a two-hour minimum gap, a six-successful-post daily ceiling, category rotation and a fourteen-day content reuse exclusion.
- Every attempt is reserved in the committed ledger before the Blogger write.
- Stable markers support reconciliation. Ambiguous outcomes are never blindly retried.
- Only definite rate-limit rejections may retry, with backoff and the same job identity.
- No production database access, member impersonation, or synthetic engagement.

## Blogger media storage contract

- Blogger is the canonical binary store for images and videos.
- Cloudflare D1 stores ownership, Blogger URLs, MIME type, captions/alt text, optional dimensions and duration; no R2 media origin is introduced.
- Blogger remains the canonical image/video binary store. The authenticated `POST /api/media/upload-session` route accepts bounded file metadata and an owner-scoped idempotency key, creates a labelled Blogger draft, and records a D1 lifecycle job; it does not transfer selected file bytes.
- Members complete binary ingestion with Blogger's own Insert image / Insert video editor controls. Testagram reconciles the resulting Blogger post and registers media only after provider-hosted references pass blog/post ownership, media-kind, MIME/signature and URL validation. The composer must not present a local preview as verified uploaded media.
- The legacy `POST /api/media/upload` route remains disabled (HTTP 410). Do not reintroduce guessed multipart `posts.insert`, generic client-library upload helpers, private Blogger editor endpoints or a competing binary store. Real authenticated Blogger image/video acceptance remains a separate non-production release gate.
- The Worker streams already-registered Blogger-hosted media with byte-range support for video and no-store image delivery; upstream redirects are rejected and media binaries are not persisted in Cloudflare Cache API or R2.
- Audio and arbitrary document uploads remain unsupported until a supported Blogger-native storage path is verified.

- Re-registering the same Blogger URL for the same member and blog updates supplied metadata without changing the stable media asset ID; omitted optional values do not erase existing metadata. The exact Worker upsert SQL is exercised by SQLite regression tests.

## Internal navigation contract

- Blogger is a backend and canonical content/media store, never a user-facing navigation destination.
- Post cards, images, quotes, notifications, member-profile posts and Blogger URLs embedded in answers must resolve inside Testagram.
- User-facing media screens must not link to Blogger Media Manager or the Blogger editor.
- Video delivery is streamed through the Worker with byte-range support; registered image delivery is streamed with `no-store`; neither media path persists binary data in Cloudflare cache or R2.
- If an internal Blogger post cannot be resolved, Testagram displays an in-app unavailable state instead of opening Blogger.

## Federation safety contract

- The ActivityPub profile must validate and reconcile signed `Create`, `Update`, `Follow`, `Accept`, `Reject`, `Undo`, `Delete`, `Like`, and `Announce` activities.
- Inbound Note updates must be attributed to the signing actor and must immediately clear public content when visibility is downgraded.
- Outbound edits preserve the original Note ID and use `Update`; unchanged posts are not redelivered.
- Mastodon Authorized Fetch actor GETs are signed with the actual local recipient actor key using `(request-target) host date`; POST deliveries continue to sign the SHA-256 body digest.
- Both legacy HTTP Signatures and RFC9421 HTTP Message Signatures are verified; outbound delivery retries RFC9421 after legacy HTTP 400/401 responses.
- The main Worker remains the only inbox/outbox, persistence and delivery runtime.

- The production runtime owns all actor routes, identity, follow state, moderation, storage and delivery queues.
- Federation protocol code is a library and test contract only; no separate service or VPS is permitted.
- Federation is opt-in per account and per public post.
- Private, followers-only, blocked, deleted or moderated content must not leak to public recipients.
- Inbound activities are authenticated, validated, deduplicated and subject to local moderation.
- Outbound delivery is queued, idempotent, SSRF-safe and retried with bounded backoff.
- Remote content is untrusted and sanitized before display.
- No synthetic follows, likes, boosts, replies or engagement.

## Cross-repository enforcement

The Actions Rank workflow checks out the authoritative Testagram main branch and the federation protocol repository read-only. It validates repository ownership, required runtime files/workflows, editorial safety wiring, Blogger media ownership and metadata wiring, federation contract files, and the absence of competing runtime/deployment assets.

The checkout introduces no API endpoint, service, VPS, database connection, or production credentials.

## Source of truth and release process

- `Trendyzima/blogger-and-GitHub-` is the only repository authorized to deploy `blueski.top` and `www.blueski.top`.
- Runtime changes are reviewed and verified there through automation tests, frontend/Worker CI, build, and deployment checks.
- `actions-rank` validates integration contracts but never owns runtime deployment or publishing.
- `federation` supplies protocol primitives and conformance tests; it is not independently deployed.


## Community Knowledge Network enforcement

Contract version 8 checks the community knowledge implementation across the authoritative runtime: bounded keyset discussion pagination, immutable answer revision history, featured answers, membership-scoped expertise/reputation, appeals, reviewed submissions, and private-community isolation from public discovery and federation outbox delivery. The guard validates required D1 tables and indexes against `worker/schema.sql`, verifies that `deploy-worker.yml` probes the tables, and runs the community regression tests on the two-hour schedule. No runtime or database ownership moves into Actions Rank.


## Community staff permissions

Version 9 adds per-community, owner-configurable permissions for admins and moderators. The owner retains full control, staff-role changes remain owner-only, and permission changes are audit logged.


## Social discovery and personalized timeline contract (version 11)

- Communities provide bounded, sorted discovery pages (popular, active, newest) with load-more metadata.
- Questions provide bounded keyset pages (popular, newest, unanswered, votes); cursors are sort-bound and malformed or mismatched cursors are rejected. Private community questions remain hidden from non-members.
- For You uses an explicit, bounded client-side score based on followed authors, followed topics, freshness, the existing personalized Fediverse signal and capped real engagement. Following remains chronological and is never silently re-ranked.
- Custom feeds retain their own topic/keyword/media rules. Up to twelve feeds may be pinned and reordered per account; the default is persisted in D1 and only feeds the member owns or follows are accepted.
- Initial timeline requests are bounded to thirty posts per source and fetched in parallel. Later pages append unseen post URLs.
- The wide desktop layout adds a sticky discovery rail. At medium desktop widths it collapses to two columns before the rail can become an implicit overflowing third column; mobile remains single-column with bottom navigation.
- Actions Rank adds read-only scheduled regression checks for these features. It does not own ranking runtime, member data, D1 writes, deployment, or production secrets.


## Transparent For You and strict chronological Following (contract version 12)

- For You cards disclose observable placement reasons: followed creator, followed topic, followed Fediverse network, recency and real engagement where present.
- The explanation is descriptive, not a promise that every signal independently determines a position. Engagement remains capped and never becomes paid placement.
- Following is strictly newest-first across Blogger and Fediverse sources. It does not use source interleaving or followed-network popularity priority.
- A custom feed explicitly configured as latest-first bypasses For You re-ranking.
- Actions Rank checks the explanation and chronological ordering functions and runs the organic-feed regression test from the authoritative repository.


## Feedback-aware and diverse For You ranking (contract version 13)

- For You combines explicit follows/topics with bounded recent watch-history, reading, engaged-topic and preferred-media signals when available.
- Explicit Not interested feedback and muted authors/topics are excluded from the candidate set. Muted accounts remain governed by the existing account-level mute/block controls.
- A diversity pass caps the leading ranked set at two posts per creator and four per topic before deferred eligible items are appended; relevance is not replaced by a rigid source quota.
- Following remains strictly chronological. Custom latest-first feeds bypass For You ranking.
- The runtime persists user feedback and preferences in its existing user-controlled preference mechanism; Actions Rank only verifies the contract and owns no runtime or user data.


## Member profile identity and photo consistency (version 15)

- The authoritative Worker owns the Testagram profile-photo override in `member_profile_branding`; Google sign-in avatar data remains the fallback.
- Authenticated identity and member APIs resolve the same effective avatar. Profile and cover images use accessible initials fallbacks when an image fails to load.
- ActivityPub actor documents publish the effective HTTPS profile photo as an actor icon through the Federation protocol library.
- Profile photos do not change actor IDs, Google sign-in identity, Blogger publishing ownership, privacy, or federation opt-in. Private content remains excluded from federation.


## Accurate post engagement counts and cache invalidation (version 16)

- The authoritative Worker returns aggregate replies, likes, reposts, bookmarks and public quote counts for visible feed posts.
- Reply totals include root comments, recursively nested local replies, public non-hidden federated replies and published Blogger-native comments.
- Bookmark identities remain private; only aggregate totals are exposed. Public quote totals exclude private profiles.
- A per-post D1 revision table invalidates aggregate cache entries after successful actions so counts do not remain stale.
- The production deployment applies the idempotent bookmark index and cache-version migrations; CI verifies the schema, API payload and UI count rendering.


## Gemini semantic feed enrichment and reading signals (version 18)

- Gemini classifies bounded metadata from public posts already eligible for the signed-in member's feed. It receives no private messages, private post bodies, member profile, location or engagement history.
- Semantic annotations are cached by a SHA-256 fingerprint of normalized public content, shared across members, and expire after seven days. Cache hits avoid provider calls; cache reads prune expired rows.
- Gemini subjects contribute only a small, bounded affinity when they match explicit followed or engaged topics. Testagram's deterministic ranker retains final ordering authority and continues to enforce mutes, safety and source visibility.
- Sustained visible reading contributes creator and topic signals; brief impressions do not become long-term interests. Following remains chronological.
- Gemini enrichment batches alternate Blogger and Fediverse candidates within the request limit so either source can contribute even when the other has a larger backlog.
- “Why this post?” explanations identify semantic matches to both followed topics and subjects the member has meaningfully spent time reading.


## Feature-route code splitting (contract version 19)

The authoritative frontend lazy-loads route and feature surfaces (Pages, member directory/profile, Marketplace, Curation, Composer discovery, Home discovery, Federation and product-experience components) behind a root React Suspense fallback. The Home discovery UI regression verifies the lazy-loading boundary. This keeps feature code out of the initial route bundle while preserving the same application-owned routes and behavior. Actions Rank checks the lazy imports, fallback and regression test; it does not own or serve the runtime.


## Member publication studio and marketplace discovery (contract version 22)

- Member profiles expose an About workspace built from the member's public identity, public profile links, published labels/topics, and an actual featured or pinned post. The runtime continues to use existing member/profile and Blogger post data; no profile content is fabricated.
- Profile posts and media can be searched, filtered by content type and sorted chronologically. The media tab uses a responsive gallery and opens the canonical post inside Testagram. Follower and following lists are searchable, and profile sharing uses the native share sheet with a clipboard fallback.
- Existing private-profile visibility checks remain authoritative: private post/media collections and derived topics are not exposed until the viewer is authorized to see the profile's content.
- Marketplace discovery adds client-side KSh budget bounds and sorting over the real server-returned product set, product quick view, and comparison of up to three listings by price, category, stock and seller. Compare and quick-view actions continue to use the existing cart and order APIs; no payment capability or new backend endpoint is introduced.
- The authoritative Testagram CI runs dedicated profile and marketplace regression tests. Actions Rank validates the required source files, UI contracts and CI wiring only; it owns no profile, product, cart, member or payment data.


## Personal video watch-history studio (contract version 23)

- The vertical video feed continues to use intersection-gated playback, pauses when hidden, and respects reduced-motion preferences. The watch-history workspace supports search by title/creator, newest/oldest/most-replayed sorting, individual removal, clear-all and JSON export.
- Repeat-play counts are recorded for native video playback. Local history parsing validates HTTP(S) post URLs and timestamps, bounds stored text and counts, and normalizes optional fields. The active account key gates history display and navigation counts to prevent cross-account display during identity transitions.
- Watch history remains device-local and is not represented as cloud-synchronized. Actions Rank checks the runtime and regression coverage; Main remains the sole runtime and personal-data owner.


## Question answer discovery (contract version 24)

- The authoritative Questions & Answers surface supports answer search by response text and contributor, with featured/accepted-first recommendation, highest-score and chronological sorting. Search/sort controls reset when the viewer opens another question so one question's filter does not leak into another question's answer list.
- Filtered and total answer counts are shown separately, with distinct empty states for questions that have no answers and searches with no matching answers. Existing server-provided vote, accepted-answer, featured-answer, comments, and revision history behavior remains authoritative.
- The runtime CI includes a dedicated Question answer discovery regression. Actions Rank checks the implementation contract only; Main owns the question and answer data and permissions.


## Creator transaction ledger studio (contract version 25)

- Creator Studio provides searchable recent ledger records by supporter, offer and transaction ID, filters by the actual statuses returned by the authenticated creator dashboard, and sorts by date or amount.
- CSV export includes only the currently visible recent records and contains transaction ID, supporter, offer, amount, platform fee, creator net, status and timestamp. It does not fetch or imply access to records outside the dashboard response.
- Existing payment activation and reconciliation invariants remain unchanged: pending intents are not earned income, payment confirmation still requires the existing validated provider callback and balanced journal, and no payout capability is introduced.
- Main owns the creator ledger and personal financial data. Actions Rank checks the UI and CI contract only.


## Community discussion discovery (contract version 26)

- Community discussion feeds support local search by post text and member display name, plus newest/oldest sorting. Pinned discussions remain ahead of unpinned posts regardless of chronological sort.
- Search and sort reset when the active community changes. The controls operate only on posts returned by the existing authorized API; private-community membership enforcement remains server-side and unchanged.
- A dedicated community discussion discovery regression is required in Testagram CI. Main owns the community data, permissions, moderation and runtime.


## Spreadsheet-safe creator ledger export (contract version 27)

- Creator ledger CSV serialization is implemented in the shared `src/csv-export.ts` utility and behaviorally tested. It quotes cells, doubles embedded quotes, and neutralizes spreadsheet formula triggers including equals, plus, minus and at-sign prefixes, including whitespace/control-character prefixes.
- Exports retain UTF-8 BOM and CRLF compatibility and revoke the temporary object URL after the browser has had time to start the download.
- The Creator Studio regression tests verify actual serializer output for malicious formula-like names, control-character prefixes, commas, embedded quotes and complete CSV output. The authenticated ledger scope and existing payment-state semantics remain unchanged.


## Marketplace runtime-file enforcement (contract version 28)

- The authoritative Testagram runtime must include both `src/marketplace.tsx` and `src/marketplace.css` alongside the existing profile publication studio and marketplace discovery regression tests.
- Actions Rank validates these runtime paths through the machine-readable `required_runtime_files` list; it does not own or duplicate marketplace UI, product data, cart/order APIs, or payment processing.


## Notification center and private messaging studios (contract version 32)

- Notifications are delivered by the existing authenticated notification API and can be searched by actor, activity and entity; filtered to unread, social, content, community and commerce categories; and sorted newest or oldest. Mark-one-read and mark-all-read continue to use existing server actions.
- The notification center is a lazy-loaded route component with its own CSS chunk. It does not change notification persistence, push delivery, aggregation or account authorization.
- Direct messages are presented by a separate lazy-loaded inbox/thread component. Conversation search checks participant display names and last-message previews; unread-only filtering uses the server-returned unread count. Member search and legacy read receipts remain wired to authenticated runtime handlers; new message sending is deliberately disabled until end-to-end encryption is verified. Internal hashtag/mention navigation remains available.
- The six notification and direct-message runtime/component/test files are required by the machine-readable contract, and dedicated regression tests run in both the authoritative Testagram CI and the Actions Rank integration guard. Main remains the only runtime and owner of messaging/notification data and permissions.


## Recursive social conversations and multi-route Pages (contract version 32)

- Public and authorized community discussions support nested replies through the existing `parent_reply_id` relationship and the `20261208_recursive_social_comment_replies.sql` migration. The Worker remains responsible for parent validation, membership/visibility enforcement, moderation and persistence; Actions Rank only verifies the migration and deployment contract.
- The Page experience provides shareable Overview, Posts, About, Followers, Team and Insights sections. The main application owns Page routes and presentation; its existing Worker owns the bounded public follower directory, while Page Studio continues to enforce team roles and analytics access.
- The dedicated `src/page-experience.tsx`, `src/page-experience.css` and `tool/test-pages-experience.mjs` files are required, and the Pages regression runs in both Testagram CI and the Actions Rank integration guard.
- The social action-count and feed-engagement version migrations remain explicit deployment-contract requirements. No discussion, Page, notification or messaging data ownership moves into Actions Rank.

## Automatic Home feed pagination

- The Home feed fetches cursor-based batches of 30 posts and appends them without duplicating already-loaded posts.
- An IntersectionObserver sentinel requests the next batch before the member reaches the end of the feed.
- Loading failures expose an explicit retry state; exhausted feeds expose a clear end state.
- The frontend remains the presentation and pagination owner; the authoritative Worker remains the authenticated feed source.


## Unified frontend navigation and Fediverse workspace (contract version 37)

The authoritative Testagram frontend now owns one typed route registry and shared desktop/mobile navigation registries. The Fediverse management and sharing panel is exposed as a first-class `#/federation` workspace rather than being hidden inside Account & Privacy settings. The same application shell continues to surface the shared Blogger/Fediverse feed, discovery and ranking features; no second frontend, API, or service is introduced. Actions Rank verifies the route registry, primary/mobile navigation use, first-class FederationPanel route, and that the unified navigation regression runs in the authoritative CI pipeline. Federation remains the pinned ActivityPub protocol package, while the main Testagram Worker owns identity, opt-in, moderation, persistence and delivery.


## Unified all-user feature access (contract version 38)

The authoritative Testagram frontend owns a complete sectioned `APP_NAV_ITEMS` registry. The desktop navigation rail and navigation drawer render from that same registry through one route handler, so feature destinations do not drift across desktop and mobile layouts. The compact mobile bottom bar remains a quick-access surface and opens the same full feature directory. Ordinary users share public discovery, posts, videos, communities, pages, questions, custom feeds, curation, Fediverse, marketplace and account destinations. Moderation remains explicitly role-gated. Public For You ranking is available to anonymous visitors; account-level follows, saves, watch history and feedback enrich the ranker but are not prerequisites for viewing public content. The authoritative UI test suite exercises anonymous ranking and shared navigation.

## X.com-first frontend and action-link contract

- X.com is the primary product and interaction reference: a conversation-first public network centered on Home and Following timelines, a prominent composer, compact posts, replies, reposts, likes, bookmarks, quote posts, search, notifications, profiles, mentions, trends, creator discovery and public video discovery.
- Bluesky is a secondary reference only for user-directed custom feeds and open social-web/federation affordances. It does not define the primary navigation or Home information hierarchy.
- Testagram retains its own brand, identity, Blogger publishing ownership, privacy rules, moderation policy, Worker and D1 runtime.
- The authoritative frontend exposes one global keyboard-accessible Action Hub, safe canonical deep links, route parsing and an installable PWA shell. The Action Hub may navigate to product surfaces and invoke existing frontend actions; authenticated mutations remain Worker-authorized.
- Deep-link parsing must preserve legacy hash routes, reject unknown destinations safely, and never trust an external origin as an internal Testagram route.
- The offline service worker may cache only the same-origin navigation shell. It must not cache authenticated API responses, private feeds, messages or other user-specific data.
- Desktop and mobile Chromium acceptance, Action Hub keyboard/focus behavior, deep-link safety, typechecking and production builds are release gates.


## Immutable Testagram actor URL protocol builder alignment (contract version 73)

The main Worker owns immutable `/ap/actors/{userId}` identities. The pinned Federation package accepts an explicit canonical same-origin `actorUrl` for Actor, Note, Create, Follow, Accept, Undo, Like and Announce serialization; it rejects cross-origin and query/fragment identity aliases. The Worker passes its stored actor URL directly into the builders, so initial Create and subsequent Update activities preserve one actor and Note identity. The runtime dependency, CI checkout, release preflight and this companion contract all pin Federation commit `21905ff4f4bac9e3efe37d1a501f0cf425ecb8b3`.

## Federation protocol origin and RFC9421 canonicalization (contract version 58)

The protocol profile must match the authoritative Worker configuration: immutable ActivityPub actors and WebFinger handles use `api.blueski.top`, while human-facing profiles remain on `blueski.top`. The pinned protocol verifier must canonicalize an absent RFC9421 `@query` component as the empty string, with a cryptographic regression vector in `test/activitypub.test.js`. The protocol package remains a library and conformance suite; it is not a production runtime.


## Remote Fediverse media privacy (contract version 60)

The federated feed must not automatically load arbitrary remote image, video, audio or document URLs, or arbitrary remote actor avatars. Only an attachment with a verified Blogger storage state and an approved Blogger media hostname may be embedded. Unimported remote media remains an explicit user-clicked external link; non-approved remote avatars use initials. The authoritative Testagram runtime must enforce this in `src/federated-feed-card.tsx`, with regression coverage in `tool/test_federated_media_import_ui.mjs` and `tool/test_federation_media.mjs`. This avoids third-party tracking and does not proxy unimported binaries through Cloudflare.


## Contract v60 — outgoing media privacy regression

The main Testagram CI must run `npm run test:federation-media` as a required regression. This test ensures that unimported remote Fediverse attachments and avatars are not automatically fetched, and that only verified Blogger-hosted imports are rendered as local media. The integration guard checks both the contract declaration and the authoritative workflow wiring.


Version 61 adds a manually triggered, read-only production federation acceptance workflow. It verifies the public WebFinger and actor documents of one Mastodon and one Misskey account, compares Testagram's resolver output with the canonical remote actor ID, enforces exact WebFinger subject binding and explicit JRD negotiation, verifies NodeInfo 2.0 registration metadata and checks that invalid inbox content types and unsigned ActivityPub requests are rejected before persistence. The workflow has no Cloudflare credentials, performs no follow/publish action, and does not alter D1, DNS or Worker routes. The public apex WebFinger route remains behind its separately reviewed ownership handoff gate.


Version 62 requires the full signed federation lifecycle regression to run in main Testagram CI and before any manual Worker deployment. The acceptance covers signed inbound Follow, duplicate suppression, signed Accept delivery, outbound Follow, retry after remote HTTP 503, inbound Accept, remote Undo and local unfollow/Undo delivery using the real Worker handler and dispatcher with an in-memory SQLite D1 adapter. Mocked remotes are cryptographically verified; production D1, credentials, routes and endpoints are excluded.


Version 63 is additive: all pre-existing Worker deployment, ownership, D1 migration and media-upload checks remain mandatory, with the signed federation runtime lifecycle regression added as another pre-deployment requirement.


## Immediate verified Blogger media promotion and NodeInfo privacy (contract version 64)

The current federated card must match owner-scoped import jobs by the original `source_media_url`, validate the verified `provider_media_url` against the Blogger allowlist, and immediately render the Blogger-hosted copy without requiring a feed refresh. Original remote URLs remain attribution-only; pending, failed or unmatched imports must never become embed sources. The contract requires regression coverage for owner scope, same-card promotion and media privacy. It also runs the NodeInfo 2.0 identity and aggregate-privacy regression in the Actions Rank integration workflow, while retaining the existing signed federation lifecycle and Worker deployment gates from version 63.


## Version 70 — YouTube source synchronization

YouTube is an external source, not a media-storage destination. The production runtime owns OAuth consent, channel ownership verification, encrypted token lifecycle, bounded API discovery, metadata retention, pause/exclude/disconnect controls, visibility enforcement and feed serialization. This repository owns only the machine-readable cross-repository contract and source-aware indexing/ranking policy. The Federation repository may serialize a source-attributed ActivityStreams Video link but does not own YouTube credentials or synchronization. Ranking must deduplicate by canonical YouTube URL, respect source diversity, and never imply that Testagram hosts the audiovisual content. Existing feed rendering remains unchanged.

Version 70 also requires an explicit public-feed release flag for YouTube API data. The flag must remain disabled until the cross-member aggregation/ranking model is reviewed against current YouTube API Services policies and any required approval is obtained. Scanned playlist IDs must be used to remove videos that become private, unlisted, deleted or non-embeddable; the runtime must invalidate feed caches after changes and reject metadata older than 30 days.

Version 70 also pins Mastodon interoperability: remote public posts and their bounded, HTTPS-validated media references are imported through signed ActivityPub activities; Testagram posts explicitly shared by members are exported to accepted Mastodon followers. The protocol package validates attachment type/MIME agreement and bounded metadata but never downloads media. Rights-confirmed binary import remains owned by the production Worker and the member's own Blogger destination.


## Competitive social capabilities (version 72)

- The authoritative Testagram application adds structured X-style search operators in Explore: `from:`, `to:`, hashtags, `topic:`, inclusive `since:`/`until:` dates, `has:media|image|video|link`, and `source:blogger|federation`. The current client-side filter explicitly applies to the loaded discovery window and must not be advertised as full-archive search.
- Mastodon interoperability exports Blogger labels and authored hashtags as ActivityStreams Hashtag tags. The Federation package bounds, normalizes and validates these tags on outbound serialization and inbound Create/Note Update parsing.
- Hashtag follow/mute state, moderation, ranking, D1 persistence and canonical content ownership remain in the main Testagram Worker. The Federation package does not own a second social graph; Actions Rank remains read-only.
- Testagram CI must run the advanced-search unit tests, Explore integration regression and federation hashtag regression. Actions Rank must verify the package pin, Worker mapping, protocol exports and all CI wiring across the three repositories.
- This version does not claim that X full-archive search, AT Protocol account/feed-generator hosting, live audio Spaces or scheduled Blogger publication have been implemented. Those remain separate product/engineering workstreams requiring their own runtime and provider acceptance.


## Saved search persistence (version 72)

- The authoritative Worker provides authenticated, rate-limited GET/POST/DELETE routes for saved searches. Every query belongs to its signed-in owner; IDs cannot be used to read or delete another member's search.
- D1 enforces per-owner query uniqueness, bounded names and query lengths, user-delete cascading and an indexed recent-update list. Duplicate normalized queries update the saved name instead of creating duplicate rows.
- Explore exposes save, load/run and delete controls only after the authenticated Worker route responds successfully. A 404 is treated as an unavailable capability and the UI stays hidden until the Worker release is complete; other API errors retain visible feedback. The search parser validates filters before a query can be saved. Saved searches are not public or shared by default.
- The D1 migration is included in the canonical schema and is gated behind the explicit Worker release migration input. CI validates the migration, owner scoping and frontend/API wiring; no production migration is run by this contract.


## Version 74 — decentralized member-owned media and profile branding

- The shared composer accepts local photos and videos from Android and desktop. Photos use the member's connected Blogger destination through the documented Mail2Blogger flow; the exact Blogger draft and provider-hosted image must be reconciled and verified before the asset can be attached.
- New device videos use the member's own authorized YouTube channel, never a central Testagram channel. OAuth must include the YouTube upload scope and channel ownership must be checked against the authenticated Testagram principal.
- YouTube uploads use owner-scoped idempotency, encrypted resumable session capabilities, bounded 8 MiB chunks, exact byte-range validation, progress reporting, interrupted-upload recovery and provider processing checks. D1 stores metadata only, never video bytes.
- Only videos confirmed by YouTube as processed, public and embeddable may enter public video feeds. Unlisted/private, failed, deleted, non-embeddable or otherwise restricted videos remain excluded. Existing Blogger-native video synchronization remains supported as a distinct legacy ingestion path.
- The controlled Worker deployment must apply `worker/migrations/20261215_youtube_resumable_uploads.sql` when migrations are explicitly approved, verify the `youtube_upload_jobs` table and its owner/idempotency/session fields, and run `npm run test:youtube-resumable-upload` before mutation. Main CI must run the same regression.
- Profile avatar and cover selection both use the shared Blogger media picker. The save endpoint accepts only owner-verified Blogger asset IDs; arbitrary URLs, another member's assets and local preview URLs are never accepted as profile media. The profile-avatar regression also checks cover selection, profile save payloads and Worker ownership enforcement.
- Actions Rank remains a read-only contract validator. Federation remains a protocol-only library that serializes verified public YouTube references without copying, proxying, caching or re-hosting media binaries.
- Automated tests and Chromium acceptance do not replace real Google OAuth, real Blogger photo ingestion, a real Android-to-YouTube upload, YouTube processing, production feed playback or privacy/retry acceptance. Those remain explicit production gates.


### Verified YouTube-to-Blogger post attachment

A successful public upload is not complete merely because it appears in the YouTube source table. The composer must carry the verified video ID into a Blogger post through the member's own connected blog. The post uses a privacy-enhanced YouTube embed; it does not claim the YouTube binary is a Blogger asset. The Worker extracts the video ID from the allow-listed embed URL and independently requires a matching owner-scoped `youtube_public_videos` record joined to the same member's connected `youtube_connections` channel, with `is_testagram_upload=1`, public visibility and embeddability. Arbitrary YouTube URLs, other members' videos and unverified uploads are rejected. Private and unlisted videos are not attached to public Blogger posts. The Blogger publishing request retains its existing idempotency/reconciliation boundary, so an uncertain provider result cannot silently create duplicate posts.


Version 75 binds member-owned YouTube resumable-upload recovery to a bounded-memory SHA-256 fingerprint over ordered 8 MiB file blocks, the authenticated member's current channel, MIME type and complete upload metadata. The Worker persists the fingerprint and made-for-kids declaration with the owner-scoped job, rejects mismatched idempotency replays, returns file/channel identity during recovery, and bounds its isolate-local YouTube token cache. The deployment workflow applies each additive D1 column only when its schema probe shows it is absent; production migration and Worker release remain explicitly manual. Actions Rank validates the authoritative hardening branch during this contract PR and pins the existing Federation protocol package by immutable commit.


Version 76 additionally binds every saved upload-recovery key and status check to the selected MIME type. A same-content file selected with a different media type cannot silently resume a resumable provider session created under another content type; the Worker returns the persisted MIME declaration and the browser fails closed on a mismatch.


## Version 77 — media transfer and profile image integrity

- Direct photo uploads expose actual multipart byte-transfer progress separately from the later Blogger draft reconciliation and ownership verification phase.
- Profile editing carries explicit avatar and cover clear intent. The Worker rejects conflicting set-and-clear requests, verifies selected assets belong to the signed-in member's Blogger media library, and persists profile details and avatar branding in one D1 batch.
- The account response distinguishes the custom Testagram avatar from the Google sign-in fallback so restoring the connected photo cannot accidentally re-select the old custom image.


## Version 78 — primary composer upload integration

The primary post composer now reports photo byte-transfer progress for both manual upload and publish-time upload. Provider reconciliation and verified asset registration remain separate phases. Completing one member-owned YouTube video upload removes only that selected file, preserving other local media in the composer.

## Canonical profile avatar synchronization (version 79)

- The authoritative Testagram Worker is the only owner of avatar upload, member-owned Blogger verification, persistence and fallback resolution.
- `member_profile_branding.avatar_url` is the canonical custom image; every member-generated Worker response must prefer it over `users.avatar_url`.
- After a successful profile save, mounted first-party views refresh through the `testagram:profile-updated` event and authoritative API revalidation.
- The Worker publishes an ActivityPub actor `Update` with the current icon to accepted followers and invalidates known actor-document cache variants. Stable actor IDs and signing keys remain unchanged.
- Avatar URLs are presentation metadata only and are never ranking signals.


## Version 82 — member-owned YouTube resumable upload guarantees

The primary post composer uploads newly selected device videos to the authenticated member's own YouTube channel through the YouTube Data API v3 resumable-upload protocol. The Worker creates the resumable session, forwards bounded 8 MiB chunks, and stores only an encrypted session capability and upload metadata in D1. The upload ceiling is 2 GiB; accepted MIME types are MP4, WebM, QuickTime, 3GPP and 3GPP2.

The upload identity is owner-scoped and bound to the selected file's ordered SHA-256 block fingerprint, connected YouTube channel, MIME type and complete upload metadata. Recovery must reconcile the existing job before retrying and reject a mismatched file, channel, MIME type or metadata. Browser byte-transfer progress is distinct from YouTube processing and verification.

A video is not complete merely because YouTube accepted the final chunk. The Worker must verify that the provider channel ID matches the member's current connected channel, processing succeeded, upload status is processed, and the video is public and embeddable before adding it to public feed discovery. Unlisted and private videos remain excluded from public feeds. The member's made-for-kids declaration must be persisted and preserved.

When attaching a newly uploaded video to a post, the composer carries the verified video ID into a Blogger post on the same member's connected blog using the privacy-enhanced YouTube embed. The Worker independently checks the owner-scoped YouTube source row, connected channel, Testagram-upload marker, public visibility and embeddability. Arbitrary YouTube URLs, another member's videos and unverified uploads are rejected. Blogger post idempotency and unknown-outcome reconciliation remain mandatory.

Legacy Blogger-hosted videos continue to use Blogger's native editor, exact-post synchronization and native player; that path remains a first-class, separate publishing destination. D1 stores metadata and encrypted resumable-session capabilities only, never audiovisual bytes. Federation remains protocol-only: it may serialize verified public references but owns no YouTube OAuth, uploads, binary transfer, storage or proxying.

Production acceptance remains incomplete until actual authenticated Android and desktop uploads, provider processing, channel ownership, visibility, retry/reload recovery, Blogger post attachment, unified-feed visibility and playback have been exercised.


## Ten-node scope clarification

The product source lock and fusion mesh contain exactly ten authoritative repositories, including `Trendyzima/federated-content`. `Trendyzima/Testagram-data-centre-` is auxiliary read-only conformance support outside the ten and is never a mesh receiver. The legacy nine-repository workflow is a compatibility wrapper only; `fusion-mesh.yml` is the authoritative ten-node CI sweep. Neither workflow activates a production event bus.

Retention and activation are governed by [FUSION_MESH_RETENTION_POLICY.md](docs/FUSION_MESH_RETENTION_POLICY.md). Until archival, restore, integrity and security gates pass, ledger events and receipts are not pruned and production transport stays disabled.


## Social workspace navigation evolution

The primary navigation is intentionally compact: Home, Explore, Feeds, Reels, Communities and Ask. The desktop rail exposes high-frequency destinations while the complete feature directory remains available in the accessible navigation drawer. Secondary routes must not be removed or duplicated to achieve a smaller visible navigation surface. The dedicated Events workspace reuses the existing community event service and preserves private-community membership checks.


## Compact social workspace navigation (v115)

The authoritative web application keeps the visible desktop rail focused on high-frequency destinations and retains the complete feature directory in the accessible More workspaces drawer. The Ask/Questions destination is first-class in primary and mobile navigation, and Community Events has its own route while reusing the existing community event API. Regression tests assert that the rail is compact, the full drawer remains complete, and the Events route mounts its dedicated workspace. This is a navigation and screen-composition change only; it does not change ranking signals, feed authorization, federation, or data ownership.
