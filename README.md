# Current binding media policy (v115)

> Machine-readable integration contract is version 127.

> Version 127 pins the reviewed Backend worker source `3216b906c30770f1c45d1fc35602472cc3ae8adf` and verifies the private D1 journal network boundary: loopback by default, explicit internal-network bind only, no published journal host port, and continuity-gateway-only access. It preserves the three operation allowlist, HMAC/Access authentication, disabled production continuity and Main-owned authorization. The 15,000-user shared aggregate-cache design remains a target, not measured capacity. Data Centre is auxiliary read-only conformance support outside the authoritative ten; it is not a platform organ or mesh receiver.

> Version 117 hardens untrusted federation fetches with complete A/AAAA DNS preflight, fail-closed private/reserved-address rejection and manual redirect handling. Instance discovery remains user-directed and rate-limited, with at most 15 peer suggestions per checked instance. Remote attachments stay at their origin and load only after explicit member consent; remote bytes are never imported, proxied, cached or re-hosted.

Testagram-authored videos are Blogger-only: each member uses their own connected Blogger blog and its native editor. Main verifies the exact owner-scoped draft and player before publication. YouTube is optional read-only external metadata/link discovery only; it is never an upload destination, embed, iframe, player, fallback or canonical media host. No fixed Blogger/YouTube/Fediverse exposure ratio is permitted. Main owns live ranking and publication; Actions Rank evaluates asynchronously through GitHub Actions only.

> v97 moves public privacy/terms/Blogger policy bodies into Main-owned versioned D1 documents. GitHub Pages serves only CSP-restricted shells; the Main Worker API is the sole public content source, the HTML viewer sanitizes returned markup, and Pages deployment is gated on all three published documents. The Actions Rank contract validates the Main-owned D1 document schema, viewer, tests and release gates.

> Historical version notes below are retained for audit context. Any older YouTube upload/embed or fixed-ratio experiment is superseded by v95 and is not an implementation instruction. The former v55-v70 rights-gated Fediverse media-import experiment is superseded by v112: remote attachments remain on their originating servers, and no remote binary import, proxy, cache or re-hosting is permitted.

## Provider-neutral mixed-media ranking (v95)

Actions Rank now benchmarks one unified video candidate pool: provider identity is attribution only, not a fixed ranking preference. Main ranks eligible videos with shared relevance, freshness, followed-creator/topic, mute, not-interested and creator/topic-diversity signals. Following filters before deduplication; Latest remains chronological across all eligible sources. Duplicate YouTube assets are collapsed while preserving the owner's Blogger post when appropriate. The benchmark checks mixed text/image/video inventory without adding a provider quota or changing Blogger-only publishing/native playback.

## AI-assisted algorithm orchestration (v95)

Gemini operates inside the authoritative Main Worker and annotates only bounded public post metadata. Main keeps Gemini annotation and live feed ranking local; it does not dispatch Gemini batches to Actions Rank and needs no cross-repository PAT. Actions Rank evaluates ranking quality on Main pushes, pull requests, a scheduled cadence and manual dispatch. Separately, the signed webhook outbox poller reads only metadata from Main and publishes immutable event identities with Actions Rank's own repository-scoped `GITHUB_TOKEN` after the canonical API registry activates runtime mesh transport. It does not publish raw webhook bodies, member data or Gemini prompts. Actions Rank reports and validates algorithm quality; Main remains responsible for immediate per-member feed ordering and all privacy/safety constraints. This is intentionally asynchronous and Actions Rank itself requires no VPS. A separate, isolated worker in repository nine may use the Instabox VPS only for bounded Blogger video-feed metadata ingestion; it is not part of ranking or federation.

# Actions Rank — Testagram integration contract

> **Repository tag: `TESTAGRAM-ACTIONS-RANK`** — read-only cross-repository integration contract and CI guard. It does not own the production ranking runtime or publish content.


## Canonical ten-repository Testagram integration

This README belongs to the exact repository **`Trendyzima/actions-rank`**, permanently tagged **`TESTAGRAM-ACTIONS-RANK`**.

The platform comprises exactly ten authoritative integrated repositories. The CI mesh covers these ten; Data Centre is auxiliary conformance support outside the mesh:

1. **[Trendyzima/blogger-and-GitHub-](https://github.com/Trendyzima/blogger-and-GitHub-) — `TESTAGRAM-MAIN`:** sole production application, Cloudflare Worker/D1, identity, authorization, social graph, APIs, publishing, feeds, media lifecycle and deployment authority.
2. **[Trendyzima/testagram-flutter-client-](https://github.com/Trendyzima/testagram-flutter-client-) — `TESTAGRAM-FLUTTER`:** native Android/mobile client; consumes Main APIs only.
3. **[Trendyzima/testagram-api](https://github.com/Trendyzima/testagram-api) — `TESTAGRAM-API-CONTRACTS`:** canonical OpenAPI, schemas, SDKs, source pins and compatibility gates; no runtime.
4. **[Trendyzima/actions-rank](https://github.com/Trendyzima/actions-rank) — `TESTAGRAM-ACTIONS-RANK`:** GitHub Actions orchestration, cross-repository CI and offline ranking evaluation; no product runtime.
5. **[Trendyzima/federation](https://github.com/Trendyzima/federation) — `TESTAGRAM-FEDERATION`:** ActivityPub/WebFinger protocol primitives; Main owns production routes and state.
6. **[Trendyzima/cdn-](https://github.com/Trendyzima/cdn-) — `TESTAGRAM-CDN-COMPAT`:** Blogger-origin compatibility specifications and regression fixtures; no media origin, cache or proxy.
7. **[Trendyzima/the-algorithm](https://github.com/Trendyzima/the-algorithm) — `TESTAGRAM-ALGORITHM`:** ranking research and offline deterministic evaluation; no standalone runtime. AGPL-3.0 obligations must be reviewed before any source reuse.
8. **[Trendyzima/communitynotes](https://github.com/Trendyzima/communitynotes) — `TESTAGRAM-COMMUNITY-NOTES`:** note/rating/scoring research and offline evaluation; Main owns product records and authorization. Review Apache-2.0 and third-party artifact notices before reuse.
9. **[Trendyzima/Testagram-backend-](https://github.com/Trendyzima/Testagram-backend-) — `TESTAGRAM-VIDEO-STAGING`:** bounded optional Blogger video-feed metadata staging worker; archived standalone Go/PostgreSQL services are not part of the new platform. Not a general backend.
10. **[Trendyzima/federated-content](https://github.com/Trendyzima/federated-content) — `TESTAGRAM-FEDERATED-CONTENT`:** Go reference implementation for signed ActivityPub inbox/outbox processing, remote activity lifecycle and delivery-state conformance; no independent production runtime or local identity authority.

**Auxiliary support outside the ten:** `Trendyzima/Testagram-data-centre-` may provide read-only data-lifecycle, retention, deletion and recovery conformance fixtures. It is not a platform organ, does not occupy a receiver slot and is recorded only as auxiliary conformance metadata outside the authoritative peer pin map and ten-node acknowledgment count. Its historical PostgreSQL/B2/R2, FFmpeg/HLS, notification/platform APIs, VPS node-control-plane and node-agent sources remain forensic archive material, not product runtime dependencies.

**Repository-selection rule:** Exactly ten authoritative `Trendyzima/` repositories participate in the platform, including `federated-content`. `Testagram-data-centre-` is auxiliary read-only conformance support outside the ten. Main remains the sole production runtime and source of truth. No general-purpose VPS backend, persistent self-hosted production runner, second database, identity authority or media origin is introduced. The VPS has two narrowly bounded functions: temporary Blogger video-feed metadata staging and the signed Route 1 Blogger publish relay. Route 1 stores only bounded idempotency/terminal receipts and remains disabled by default; it never writes D1 or persists OAuth tokens, post bodies, cookies or media bytes. Route 2 publishes directly from the client to the member-owned Blogger blog, bypassing VPS for the provider call while retaining Main admission and canonical receipt reconciliation. Both routes share the Blogger operation marker; Blogger quotas are shared and ambiguous provider outcomes are never raced.

**Change ownership:** Product/runtime changes belong in Main; native client changes in Flutter; versioned schemas and SDK contracts in API; cross-repository assertions and immutable source pins in Actions Rank; protocol-only changes in Federation; Blogger-origin compatibility tests in CDN; ranking research in The Algorithm; and note/scoring research in Community Notes. Actions Rank, API, Federation, CDN, The Algorithm and Community Notes must not become competing production runtimes or data stores.

Before merging, inspect the complete diff, current base, immutable dependency pins and required CI. A successful companion workflow is not proof of a merged or deployed product. Production deployment, secrets, DNS and live provider acceptance remain separately gated.

The canonical ownership policy is maintained in [Main's repository ownership document](https://github.com/Trendyzima/blogger-and-GitHub-/blob/main/docs/REPOSITORY-OWNERSHIP.md). If an old branch or document conflicts with this ten-organ scope, the canonical ten-repository registry takes precedence; Data Centre remains outside the ten.

**Status: fused into Testagram's authoritative repository.**

Actions Rank is the automation and discovery initiative for Testagram. Its production implementation is maintained in the authoritative application repository:

**[Trendyzima/blogger-and-GitHub-](https://github.com/Trendyzima/blogger-and-GitHub-)**

The runtime is not duplicated here. Pull-request, push, scheduled and manually dispatched validation always check the authoritative Testagram production `main` branch and the immutable Federation package commit; feature branches are never treated as production runtime. The current authoritative Testagram mainline regression preserves verified Blogger native-player embeds as `text/html` links, distinct from verified raw `video/mp4` attachments. Testagram-authored video publishing is Blogger-only: each member uploads through their own connected Blogger blog and Blogger's native editor. The shared player supports both Blogger-native playback modes: direct Blogger CDN files and Blogger's opaque video.g native player; YouTube/Vimeo uploads, embeds and playback fallbacks are disabled. Optional read-only YouTube discovery is metadata-only external-link information and never enters the native video inventory. The organic community feed remains relevance-ranked and does not impose a fixed provider ratio. Blogger video delivery validation requires direct browser-to-creator-owned Blogger CDN playback, no Worker video-byte relay, and no-store handling for opaque native player tokens. The current machine-readable integration contract is version 127; the following v94 notes are historical change records, not the current contract. The former Gemini-to-Actions-Rank PAT dispatch bridge is retired; Main performs live annotation and ranking locally, while Actions Rank runs independent scheduled quality evaluation. The webhook outbox is a separate metadata-only transport with no cross-repository PAT. Contract v94 supersedes the historical v81-v84 dual-provider experiments: the only Testagram-authored video destination is each member's own Blogger blog, and the only Testagram video playback modes are direct Blogger CDN files and Blogger's native video.g player. Legacy YouTube upload endpoints return HTTP 410; YouTube embeds and fallback players are forbidden. Optional read-only external-source metadata never becomes a Testagram-hosted video or player dependency. Version 79 makes avatar synchronization explicit: the main Worker owns the canonical Blogger-backed `avatar_url`, mounted first-party views refresh after a successful save, Worker queries prefer custom branding over the Google fallback, and federated followers receive an ActivityPub actor Update with the refreshed icon while the stable actor identity remains unchanged. and includes the profile publication studio, marketplace discovery, source-attributed News editorial desks, Sports and Entertainment media layouts, X-style Explore category navigation, complete route-registry/deep-link parity, cold-load and browser-history feed-mode restoration, the protected moderator report and seller-verification workspace, and real desktop/mobile browser coverage. Version 55 adds rights-gated inbound Fediverse media import into the member's connected Blogger blog, verified Blogger draft reconciliation, and the rule that federation protocol code remains metadata-only. Version 58 pins the production immutable actor/WebFinger origin in the protocol profile and requires an RFC9421 empty-query signature regression. Version 61 adds a manually triggered, read-only production federation smoke against Mastodon and Misskey, verifies canonical WebFinger and actor documents, checks Testagram resolver parity and inbox signature rejection, and preserves the separate public WebFinger route-ownership gate. Version 60 prevents automatic loads of unimported remote Fediverse media and avatars, embeds only verified Blogger-hosted copies, and adds privacy regression coverage and makes the outgoing media regression mandatory in Testagram CI; it also retains bounded polling of the authenticated, owner-scoped Fediverse media import-status endpoint, with distinct verified, pending, manual-editor and failure feedback in the federated feed card; it never treats Gmail acceptance as completed media import. Version 56 requires authenticated, rate-limited Mastodon instance discovery through the public v2/v1 instance APIs, NodeInfo and a validated bounded peer list, with release verification and no automatic crawling or following. Version 54 additionally pins provider-independent native text publishing: the Worker advertises capabilities at `/api/capabilities`, the composer fails closed until `nativeTextPublishing: true` is observed, and CI requires `tool/test_native_post_publishing.mjs`. The v53 media contract standardizes one reusable `BloggerMediaPicker` across profile avatars/covers, post composition, threaded replies, public community discussions, the media library, Marketplace product photos and Page branding. The picker delegates local-file preparation, member-authorized Gmail API Mail2Blogger image ingestion, Blogger-native video-editor handoff, exact draft-marker reconciliation, upload-status recovery and owner-verified asset registration to the shared media orchestrator. Every public attachment is bound to an existing owner- and connected-blog-verified Blogger asset ID; arbitrary URL registration remains disabled. Private communities reject new public Blogger attachments and suppress existing public media URLs, while private-message history remains read-only; new sends are disabled until a separate verified end-to-end encrypted delivery protocol is implemented. Version 51 expanded owner-only asset selection and feature-specific media controls. Version 50 requires the profile-avatar verification regression in Testagram CI and validates that the UI publishes only owner-verified Blogger media. Version 49 pins the shared Blogger media orchestrator used by profile avatars, post composition and threaded replies; it preserves Blogger-only permanent storage, owner-verified media references, metadata-only D1 and Cloudflare routing/delivery. This repository is an active integration guard: its current integration-contract workflow checks out the reviewed Main integration source at `afc7865acf18dfd14069c313fe37f7bf0c083186`, API contracts at `59aa9300ee3b4d64d2951c658bd6c137f4b0a879` (central architecture contract revision `59aa9300ee3b4d64d2951c658bd6c137f4b0a879`), Flutter client at `8f1210f6a626eb8954ce97fc3b79411ee8745393`, Federation protocol package at `220a5b621b5fc7378c829bf98a2a3405fd468bf0`, bounded Backend worker at `3216b906c30770f1c45d1fc35602472cc3ae8adf`, Federated Content at `99a7d91c7b0c2b7c302d59d35a5ffe8ed564ea9d`, and auxiliary Data Centre conformance source at `74d19fe6ee28593bfca5b00ea6e0a78058f16912`. The reusable ten-node verifier consumed by companion adapters is pinned at `29e8b7fd1832996b630a112c437a592b4c241d38`. It then verifies that promised runtime files, the community feed mixer, authenticated federation discovery API, Mastodon-compatible Create/Update handling, Authorized Fetch and RFC9421 signatures, Blogger-only media metadata, and scheduled workflows actually exist and remain wired together. The v48 contract verifies permanent Blogger-independent public handles, the Blogger-native upload-session and selected-post synchronization workflow, per-user media identity, owner-scoped idempotency and stale-session recovery, monotonic post-to-media reconciliation, and the no-binary-in-D1 storage boundary. Supported local JPEG/PNG/GIF images are sent through the documented Gmail API Mail2Blogger path and registered only after the exact Blogger draft and Blogger-hosted image are verified. Videos remain editor-mediated through a metadata-only Blogger draft and the native Blogger editor. Threaded replies retain parent-aware text composition, ordered verified Blogger media references and reply reactions. Production media-upload acceptance still requires an authenticated real-account test.

## What runs where

| Capability | Authoritative implementation |
|---|---|
| Permanent public member identity | Every Google-authenticated Testagram user receives an owner-managed, globally unique `@handle` before Blogger is connected; `users.id` remains the stable principal and Blogger authorization remains optional |
| Scheduled editorial publishing | GitHub Actions in the main Testagram repository, reusing Blogger OAuth |
| Publishing safety and idempotency | Editorial JSON library and Git-versioned ledger in the main repository |
| Hashtag discovery | Dedicated responsive Hashtag Discovery Studio with Trending, Latest, Media and Following views, scoped conversations, related topics, Unicode tags and persistent account-level follows/mutes |
| Unified discovery experience | Trending, Hashtags and Unified Search share one responsive mosaic with visible freshness, real media previews, activity pulses and automatic refresh while active; each surface retains its existing data owner, ranking signals, deep links and privacy filtering |
| Notification center | Search and filter unread/social/content/community/commerce activity, sort by time, and preserve existing mark-read actions in the lazy-loaded authenticated notification studio |
| Private messaging inbox | Search conversations by member/message preview, filter unread conversations, and retain existing thread, read-receipt and composer handlers in the lazy-loaded inbox |
| Composer hashtag suggestions | Shared discovery ranker, excluding already-selected tags, from loaded Blogger + visible Fediverse posts |
| Community feed mixing | Authoritative frontend, one relevance-ranked pool across eligible creators and providers; no fixed Blogger/Fediverse ratio, with source attribution preserved |
| Federated discovery API | Authenticated, per-user rate-limited, public-root/moderation/block filtered, private no-store, SQL regression-tested |
| Blogger media storage | Blogger-only image/video binaries, idempotent D1 metadata upserts, stable asset IDs, direct browser-to-Blogger CDN video bytes and ranges, no Worker video-byte relay, no-store native player tokens, legacy registered-media redirects for compatibility only, no Cloudflare media cache/R2 or public direct-upload endpoint |
| Topic momentum and public place signals | Existing frontend discovery module |
| Gemini semantic feed enrichment | Shared seven-day content-only topic cache, weak explainable AI subject affinity, and sustained-reading creator/topic signals; Testagram retains final ranking authority |
| Live social action counts | Aggregate reply/like/repost/bookmark/quote counts with per-post D1 cache revisions and immediate invalidation; private bookmark identities and private-profile quotes remain protected |
| Community discussion discovery | Search discussions by text/member and sort by chronology while pinned posts stay first; filters reset between communities and private-community authorization remains server-side |
| Creator transaction ledger | Authenticated recent payment records with supporter/offer/ID search, status filters, date/amount sorting and visible-record CSV export with spreadsheet-formula injection protection; pending intents remain distinct from confirmed earnings |
| Question answer discovery | Search answers by contributor or text; sort featured/accepted, score or chronology; reset filters between questions; distinguish empty answers from no search matches |
| Personal video watch history | Device-local searchable and sortable viewing history, repeat-play counts, per-item removal, clear-all and JSON export; active-account isolation is enforced and no cloud sync is claimed |
| Member publication studio | Public creator identity, featured/pinned stories, topics derived from published labels, searchable chronological post/media archives, searchable connections and profile sharing; private-profile visibility remains enforced by the main Worker and existing profile API |
| Multi-route Pages experience | Shareable Overview, Posts, About, Followers, Team and Insights sections, backed by the existing Page API and team-role authorization; Main owns Page routes and data |
| Recursive social conversations | Nested replies use validated parent IDs, bounded chronological pagination and federation `inReplyTo` linkage; the existing Worker owns authorization, moderation and persistence |
| Marketplace discovery | Server-backed listings with KSh budget bounds, price/stock sorting, product quick view and up-to-three-product comparison; existing cart/order APIs remain the only commerce write path |
| Member identity photos | Effective profile-photo overrides across authenticated identity, discovery, replies, messaging, creator surfaces and HTTPS ActivityPub actor icons; Google identity fallback and privacy/actor-ID invariants remain intact |
| Personalized discovery and timelines | Account-scoped feedback and watch history; visible reading duration; fresh-first anti-repeat and Blogger/Fediverse source balance; Gemini topic velocity; a merged Home Discovery Studio that ranks followed Pages, communities and Questions by followed-topic affinity; creator suggestions and publication cards; Following remains chronological |
| Operational health and weekly report | GitHub Actions in the main repository |
| Cross-repository integration guard | This repository's GitHub Actions workflow |

## Non-negotiable boundaries

- No VPS or always-on automation server.
- No user-facing navigation to Blogger; Blogger is backend only.
- No new Testagram API endpoints or external feed fetcher.
- No duplicate publishing workflow or duplicate production secrets in this repository.
- No direct D1, PostgreSQL, or private member-data access from Actions Rank.
- No synthetic likes, views, comments, follows, reposts, or member impersonation.
- Scheduled publication remains disabled until a human verifies the Testagram Editorial Blogger identity and explicitly enables both repository Actions variables.

Historical version 121 record: the current machine-readable integration contract is version 127, matching `integration-contract.json`. The bounded VPS Backend organ performs temporary Blogger video-feed metadata staging and the signed Route 1 Blogger publishing relay; it stores no video binaries or post bodies, runs no ranking jobs and hosts no federation. Route 1 remains disabled by default. Route 2 bypasses the VPS for the provider call but still requires Main admission and canonical receipt reconciliation. Main/Cloudflare remains authoritative, and Actions Rank remains GitHub-Actions-only.

## Machine-readable contract and guardrails

[`integration-contract.json`](integration-contract.json) defines the source repository, production domains, ownership, required runtime files, required workflows, and prohibited duplicate runtime. The `Actions Rank integration contract` workflow checks both repositories: it rejects extra runtime files here, checks out the public authoritative Testagram source, and fails if the scheduled publisher, health monitor, weekly report, discovery module, or their CI wiring disappears or drifts.

The two-hour contract also runs Testagram's cache/scaling regression suite and rejects removal of the edge-feed cache, stale fallback, batched engagement reads, D1 indexes, or per-surface rate limiters. This is deliberately stronger than a documentation-only self-check: it verifies the other repository's actual current contents without adding a Testagram API, a service, or production credentials to Actions Rank.

## Contributor workflow

1. Implement runtime changes in [the authoritative Testagram repository](https://github.com/Trendyzima/blogger-and-GitHub-).
2. Run its automation tests and full CI.
3. Keep the machine-readable contract aligned with intentional runtime path changes.
4. Never configure this repository as a production deployment target for `blueski.top` or `www.blueski.top`.

One source of truth prevents duplicate posts, divergent algorithms, and competing production deployments.

## Cache-first capacity strategy

The main Worker enables Cloudflare Workers Caching for cacheable GET/HEAD responses. Public Blogger feed responses remain cache candidates; registered Blogger media binaries are explicitly `no-store` and bypass Cache API/CDN storage. Personalized, authenticated, private, and write responses must remain non-cacheable. Cloudflare Workers Caching supplies lower- and upper-tier cache plus request collapsing for cacheable Worker responses. These layers can reduce origin and D1 work, but a request routed through api.blueski.top still invokes the Worker and counts against the Worker request budget. The Worker's explicit Cache API fresh/stale entries are a separate per-data-center fallback and are not treated as globally replicated or tiered. The 15,000-user aggregate-cache target and 95% shared-edge hit target remain unmeasured; no Worker-independent dynamic API bypass or 100,000-DAU Free-tier capacity is claimed. The two-hour integration workflow runs the main repository's cache/scaling regression suite and checks that the cache configuration, stale fallback, batched engagement reads, and D1 indexes remain wired together.


## Community Knowledge Network contract (version 9)

The two-hour integration guard now runs the community regression suite and verifies the authoritative runtime's keyset-paginated discussions, immutable answer revisions, featured answers, contributor expertise and reputation, moderator appeals, reviewed submissions, and privacy-safe discovery/federation boundaries. It checks that the D1 tables and high-volume indexes exist in the schema and that the Worker deployment workflow probes those tables. The runtime remains exclusively in `blogger-and-GitHub-`; Actions Rank only enforces the contract.


### Internal navigation and media delivery

- Blogger remains the canonical post and media backend; Testagram post links, quoted posts, notifications, member-profile posts and Blogger links in answers resolve inside the Testagram application.
- User-facing screens do not link to Blogger Media Manager or the Blogger editor.
- Blogger-hosted video bytes remain on Blogger and are fetched directly by the browser with native byte-range support; the Worker is limited to control-plane discovery, ownership checks and token resolution, and never relays video bytes.
- The companion contract verifies the Testagram navigation regression, direct Blogger CDN delivery and no-store native-player tokens, community permission schema and Worker enforcement without creating a second runtime.


## Multi-route Testagram Pages contract

The authoritative Page experience now has shareable Overview, Posts, About, Followers, Team, and Insights sections. The main application owns the Page routes and presentation; its existing Worker owns the bounded public follower directory and its existing Page Studio continues to enforce team roles and analytics access. Actions Rank verifies these exact runtime files and the new Pages regression in the two-hour contract. Federation remains an ActivityPub protocol library and does not own Page content or routes.

## Social discovery and member-controlled timelines (contract version 11)

The authoritative runtime now treats Communities, Questions and timelines as first-class social destinations. Community discovery supports popular/active/newest pages; Questions supports popular/newest/unanswered/votes with bounded keyset pagination and private-community visibility guards. The Home timeline offers a transparent For You ranker, a separate chronological Following feed, and up to twelve account-persisted custom feed pins with reorder/default controls. The initial timeline reads bounded 30-item pages from Blogger and Testagram-owned posts in parallel, then appends later pages. A sticky desktop discovery rail surfaces real questions, communities and pinned feeds; medium and mobile layouts collapse before the rail can cause overflow.

Actions Rank remains a read-only GitHub Actions contract runner. Its two-hour schedule runs the main repository's social discovery and ranking regression tests, checks the new D1 preference table and deployment probes, and re-runs federation conformance. It does not calculate member profiles from private data, write to D1, or become a second ranking service.


The v16 engagement contract treats reply counts as a cross-source total: visible root comments, arbitrarily nested local replies, public non-hidden federated replies, and published Blogger-native comments. Bookmark counts are aggregate-only, public quote totals exclude private profiles, and every successful action advances the per-post cache revision.


The Testagram Home feed uses automatic, cursor-based infinite scrolling: 30-post batches, an IntersectionObserver sentinel, stable append/deduplication, and an explicit retry state. The contract verifies these behaviors rather than requiring a manual pagination button.


The v38 contract also requires one complete feature registry for the desktop rail and mobile navigation drawer, moderator-only moderation visibility, and public For You ranking for anonymous visitors. The main Testagram CI runs the navigation and public-ranking regressions as part of its UI suite.

The lightweight ranking evaluator runs on its own schedule. The heavyweight cross-repository contract suite remains on pull requests, main pushes, its two-hour schedule and manual dispatch; Gemini annotation batches do not trigger cross-repository workflows.

## Unified mixed-feed algorithm policy

The primary For You stream is content-type neutral and provider-neutral: there are no fixed Blogger/Fediverse or media-type exposure quotas. Provider mix is an outcome of candidate availability, relevance, freshness and creator/topic diversity, not a predetermined ratio. Text, images, videos and eligible social conversations compete in one ranking inventory. Provider identity is attribution, not a fixed ranking ratio. Gemini supplies bounded semantic annotations as weak evidence; Main's deterministic ranker retains final ordering and safety authority. Actions Rank evaluates mixed-media quality, provider neutrality, freshness, creator/topic diversity and AI fallback through GitHub Actions. The full policy is enforced by the companion contract tests.

## Frontend product direction

Testagram is **X.com-first**: Home and Following timelines, a prominent composer, compact conversation posts, engagement actions, search, notifications, profiles, trends and public video discovery form the primary experience. Bluesky is a secondary reference for custom feeds and open social-web/federation capabilities only. The global Action Hub, canonical deep links and PWA shell are implemented in the authoritative application repository and are validated by contract v47. Testagram's identity, Blogger publishing, privacy and production runtime remain exclusively owned by the main repository.


Version 62 makes the signed inbound/outbound federation lifecycle a mandatory Testagram CI and pre-deployment gate. The test uses an in-memory SQLite D1 adapter and mocked remote endpoints, verifies RSA signatures in both directions, checks Follow/Accept/Undo state transitions, duplicate suppression and a recoverable 503 retry, and never touches production data or credentials.


Version 63 preserves deployment ownership and D1 schema checks while adding the signed federation runtime test as a pre-deployment gate. No prior deployment requirements are replaced.


Version 64 adds mandatory owner-scoped verification of Blogger media imports, immediate promotion of verified Blogger copies in the same federated card, and NodeInfo 2.0 identity/privacy regression coverage. All version 63 signed federation lifecycle and Worker deployment ownership gates remain in force.


## Decentralized Blogger onboarding and ownership

On first sign-in, the production app prompts members who do not yet have a verified member-owned Blogger destination to authorize Blogger. The authoritative Worker discovers blogs only through that member's OAuth grant. If the authorized Google identity has no blog, the member completes blog creation in Blogger's own setup experience and Testagram rechecks the owned blog list after return. Blogger API v3 does not expose a Blogs.insert method, so the platform must not claim to create a Blogger blog programmatically. Every member publishes to their own connected blog; the platform Blogger account is never a member destination.

The Federation repository keeps ActivityPub actor identity rooted in the Testagram origin and handle, not a Blogger blog ID. Actions Rank enforces these boundaries through the versioned integration contract and CI. Existing unified-feed rendering and ranking remain owned by the production application and are not reimplemented here.


## YouTube source contract (v70)

YouTube is an external source, not a Testagram media host. The authoritative Worker owns OAuth, channel ownership, encrypted tokens, D1 metadata, bounded synchronization, member pause/exclude/disconnect controls, policy retention and feed serialization. This repository owns the cross-repository contract and source-aware indexing/ranking rules only: canonical video URL deduplication, explicit provider-derived `sourceKey` attribution, provider/source diversity, visibility and embeddability eligibility, and quality checks. Federation may serialize a public ActivityStreams Video object with the canonical YouTube watch URL and Testagram actor attribution; it must not expose copied media bytes or a substitute content URL. Blogger remains the permanent host for Testagram-authored media. No second runtime, database or credentials are introduced.


The v89 source-ranker contract removes fixed provider quotas: eligible source-attributed items compete by relevance and freshness, while tests only require that eligible pools remain represented when candidates exist.


The cross-repository contract now verifies the current rights-gated Blogger-native video handoff and its owner-scoped media completion regression, alongside the YouTube/Blogger source ranking tests.


The latest authoritative Testagram mainline revision also binds the YouTube OAuth state to the initiating Testagram member and reports authorization outcomes in the existing account panel.


The version 72 contract adds structured X-style search operators to the unified Explore surface and verifies Mastodon-compatible ActivityStreams hashtag export/import validation. The Worker remains the owner of topic follows, mutes and ranking; Federation remains protocol-only; Actions Rank validates the integration without becoming a runtime.


Contract version 72 adds owner-scoped saved search persistence and Explore controls, with D1 uniqueness/cascade tests, a schema gate and cross-repository API/UI wiring validation.


The federation signature contract pins the protocol library to `220a5b621b5fc7378c829bf98a2a3405fd468bf0`: RSA and Ed25519 RFC 9421 support, digest-free Authorized Fetch GET signatures, and mandatory body-bound `Content-Digest` on POST delivery. Actions Rank validates the protocol/runtime boundary but does not operate a federation service.


Version 76 pins decentralized media creation end to end: member-selected photos are ingested into the authenticated member's own Blogger through the verified Mail2Blogger workflow; newly selected device videos are uploaded through resumable 8 MiB chunks to that member's own authorized YouTube channel. The Worker verifies channel ownership, processing completion, public visibility and embeddability before a public video can enter unified feeds. D1 stores only owner-scoped upload metadata and encrypted resumable-session capabilities, never media bytes. The controlled Worker release must apply and verify `20261215_youtube_resumable_uploads.sql`, require the `youtube_upload_jobs` table, and run `npm run test:youtube-resumable-upload`. Profile avatars and covers must both use the shared Blogger picker and submit verified owner-scoped media asset IDs; profile editing, fallback, privacy and account ownership regressions remain mandatory. Actions Rank validates these contracts without becoming a media runtime or publisher.


Version 74 also requires a verified public YouTube upload to flow into the member's own Blogger post: the composer embeds the canonical privacy-enhanced YouTube player, the Worker independently verifies that the video ID belongs to the authenticated member's connected channel and is a processed, public, embeddable Testagram upload, and only then may Blogger publishing proceed. YouTube embeds are provider-owned references, not Blogger media-library assets. Private/unlisted videos are never attached to public Blogger posts. Publishing retries remain idempotent and recoverable.


Version 77 hardens the shared media and profile workflows: Blogger photo transfers expose real byte progress before provider reconciliation, and profile avatar/cover clear operations are explicit, ownership-checked and persisted atomically with profile details. The profile editor distinguishes a custom Testagram avatar from the Google sign-in fallback.


Version 78 also pins the primary post-composer upload path: byte-transfer progress is visible during both explicit photo upload and publish-time photo upload, while Blogger verification remains a distinct stage. Completing one YouTube video upload removes only that local file and preserves other selected media.


## Workflow scope and event-transport status

- `.github/workflows/nine-repository-fusion.yml` is a legacy compatibility snapshot. It is not the authoritative ten-node acceptance gate.
- `.github/workflows/fusion-mesh.yml` is the authoritative **ten-node CI/control-plane sweep**. It verifies the exact ten authoritative repositories, including federated-content, against the API registry.
- `.github/workflows/reconcile-fusion-acks.yml` reconciles repository-local acknowledgments for controlled CI events. Successful acknowledgments do not activate production event transport.
- Production event transport remains disabled until the retention/archive and security activation gates in [FUSION_MESH_RETENTION_POLICY.md](docs/FUSION_MESH_RETENTION_POLICY.md) pass.

## Reviewed immutable API source pin

The ten-node mesh and acknowledgment reconciler consume the merged API registry source at `59aa9300ee3b4d64d2951c658bd6c137f4b0a879`; its central architecture contract file revision is `59aa9300ee3b4d64d2951c658bd6c137f4b0a879`, merged through API PR #496. The source lock and mesh checks now verify this exact pair.
