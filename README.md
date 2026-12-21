# TESTAGRAM-ACTIONS-RANK — orchestration, CI and evaluation

## Purpose in the Testagram ecosystem

The GitHub Actions control plane for cross-repository CI, immutable source pinning, integration validation, bounded ingestion scheduling, worker resource guardrails and offline ranking evaluation.

**Boundary:** It is automation and evaluation only. It does not host the app, APIs, databases, identity, member secrets or an always-on service.


## Testagram's current nine-repository architecture (owner-approved)

This current contract supersedes older README references to six, seven or eight repositories and any conflicting historical deployment topology.

| Repository | Responsibility | Runtime boundary |
|---|---|---|
| blogger-and-GitHub- | Main webapp, sole production API, identity, authorization, D1 video catalogue, feeds, Blogger integration and releases | Sole product runtime |
| testagram-flutter-client- | Android/mobile UX, device media selection, native playback and client state | Client only; consumes Main APIs |
| testagram-api | Versioned API contracts, event schemas, OpenAPI, SDKs and compatibility rules | Contract authority; no runtime |
| actions-rank | Cross-repository CI, bounded ingestion orchestration, resource-policy checks and offline ranking evaluation | GitHub Actions control plane |
| federation | ActivityPub/WebFinger protocol primitives and serialization | Library; Main owns execution and identity |
| cdn- | Media-origin compatibility, HTTP range, cache and playback conformance tests | Compatibility tooling; no canonical media store |
| the-algorithm | Deterministic ranking logic, research and offline evaluation | No independent public ranking runtime |
| communitynotes | Community context/notes methodology, scoring research and offline evaluation | Main owns notes and moderation state |
| Testagram-backend- | Isolated temporary InstaBox video-discovery/validation worker and reusable ingestion logic | Optional bounded worker; not a second product backend |

### Unified video ingestion and delivery

The temporary InstaBox worker scans only public `blogspot.com` Atom feeds; custom-domain Blogger blogs remain supported through Main's normal synchronization path.

1. Main is authoritative for member identity, Google/Blogger grants, connected blog IDs, ownership, public visibility, the durable D1 video catalogue, feed APIs and deployment.
2. Actions Rank schedules or dispatches bounded jobs. The dedicated InstaBox worker in Testagram-backend- fetches Blogger post metadata and validates eligible video references; it does not own users, sessions, social records or the permanent catalogue.
3. Worker results use a versioned Testagram API contract. Main independently revalidates the member/blog/post relationship, visibility, canonical source and idempotency before upserting metadata.
4. Blogger remains the canonical binary host for public Blogger videos. D1 stores durable metadata and stable pagination keys, not video bytes. No temporary worker URL may enter a public feed.
5. The webapp and Flutter consume Main's public video/feed APIs. CDN and Flutter tests verify byte-range playback, seeking, buffering and Blogger's native video.g player.
6. Federation carries eligible public activity references without copying media. Ranking can reorder only Main-authorized candidate IDs. Community Notes adds separately attributed context and never silently edits source posts.
7. When InstaBox is idle or unavailable, previously indexed feed entries remain available. New discovery waits for the next successful run. Playback still depends on the canonical Blogger source being reachable.

### InstaBox resource and lifecycle policy

**No always-on VPS or general-purpose product runtime is introduced.** InstaBox is used only for optional, bounded metadata-discovery jobs; Main remains the sole production runtime.

- Run only a dedicated video-ingestion workload, not the retired general-purpose Go API/PostgreSQL/MinIO stack. Before enabling it, the operator must label the selected machine `testagramRole=video-worker`; the workflow reads that label and fails closed before any wake/start if it is absent. It also requires provider auto-pause between 120 and 1,800 seconds (30 minutes maximum), refusing to wake a machine configured as always-on. Do not use the metadata-update API casually: provider metadata updates replace the complete label set.
- Wake only for real bounded jobs; no artificial keepalive probes or endless resume loops.
- Enforce job deadlines, concurrency limits, feed-byte caps, CPU/memory/PID limits and disk watermarks. Scratch is confined to a 64 MiB tmpfs; the container is `--rm` with no persistent volume. The only disk cleanup is removal of the exact unused worker image tag when the 80% threshold is reached; no broad prune or log-volume deletion is permitted.
- Main persists accepted video metadata in D1; the worker stores no durable checkpoint, catalogue or media. Its one-shot container and 64 MiB temporary filesystem are removed after the job. Never delete persistent databases, volumes or user media during cleanup.
- Allow provider auto-pause after each bounded batch. The orchestration runs hourly so even the default 30-minute idle policy can suspend the machine between jobs; it never wakes an operator-stopped machine. Disposable-machine deletion is allowed only after proving no durable state is stored on that machine.
- Keep secrets in approved GitHub Actions/Worker secret stores. Never put InstaBox credentials, Google grants or service tokens in client code, logs or committed files.
- Existing authentication, member-owned Blogger ownership and canonical production domains remain unchanged.

### Integration acceptance

Prove duplicate-safe discovery; Main-side ownership and visibility enforcement; durable feed availability while InstaBox is stopped; stable pagination; transient-fetch recovery; cleanup after success and crash; resource-limit enforcement; Blogger-native playback and HTTP range behavior; and no authentication regression. A green repository build alone is not system acceptance.

**This repository owns:** GitHub Actions workflows coordinating the nine-repository build/test matrix, pinning source revisions, contract and integration checks, scheduling bounded video discovery, inspecting worker resource-policy outputs and running offline ranking/evaluation jobs. It does not host a product API or persistent service.

**Video integration:** dispatch only when eligible blogs are due; prevent overlapping runs; bound wall-clock time and batch size; apply concurrency groups and cancellation rules; never print secrets; collect machine-readable cleanup/resource results; remove the one-shot worker container after each batch and let the provider auto-pause the machine between hourly runs. Never send artificial health traffic to keep a machine awake.

---

# Binding media policy retained from v91 (included in v92)

Testagram-authored videos are Blogger-only: each member uses their own connected Blogger blog and its native editor. Main verifies the exact owner-scoped draft and player before publication. YouTube is optional read-only external metadata/link discovery only; it is never an upload destination, embed, iframe, player, fallback or canonical media host. No fixed Blogger/YouTube/Fediverse exposure ratio is permitted. Main owns live ranking and publication; Actions Rank evaluates asynchronously through GitHub Actions only.

> Historical version notes below are retained for audit context. Any older YouTube upload/embed or fixed-ratio experiment is superseded by v91 and is not an implementation instruction.

## Provider-neutral mixed-media ranking (v91)

Actions Rank now benchmarks one unified video candidate pool: provider identity is attribution only, not a fixed ranking preference. Main ranks eligible videos with shared relevance, freshness, followed-creator/topic, mute, not-interested and creator/topic-diversity signals. Following filters before deduplication; Latest remains chronological across all eligible sources. Duplicate YouTube assets are collapsed while preserving the owner's Blogger post when appropriate. The benchmark checks mixed text/image/video inventory without adding a provider quota or changing Blogger-only publishing/native playback.

## AI-assisted algorithm orchestration (v91)

Gemini operates inside the authoritative Main Worker and annotates only bounded public post metadata. On a successful new annotation batch, Main can dispatch a privacy-minimized `feed-impulse` signal to this repository. GitHub Actions evaluates ranking quality on Main pushes, pull requests, a ten-minute cadence, manual dispatch, and AI-triggered `feed-impulse` events. Every cycle runs the synthetic mixed-media/provider-neutral quality benchmark plus Main's personalization, organic-feed, video Following/Latest and federation regressions. The signal carries aggregate counts and a model alias only—never post text, topic names, member IDs, private reading history, engagement histories, tokens or database access. Actions Rank reports and validates algorithm quality; Main remains responsible for immediate per-member feed ordering and all privacy/safety constraints. This is intentionally asynchronous and requires no always-on VPS; the only optional machine use is the bounded metadata-only InstaBox worker.

# Actions Rank — Testagram integration contract

> **Repository tag: `TESTAGRAM-ACTIONS-RANK`** — read-only cross-repository integration contract and CI guard. It does not own the production ranking runtime or publish content.


## Historical six-repository baseline (superseded by the nine-repository architecture)

This README belongs to the exact repository **`Trendyzima/actions-rank`**, permanently tagged **`TESTAGRAM-ACTIONS-RANK`**.

The owner-directed integration set is exactly:

1. **[Trendyzima/blogger-and-GitHub-](https://github.com/Trendyzima/blogger-and-GitHub-) — `TESTAGRAM-MAIN`:** sole production application, Worker/D1, member identity, authorization, Blogger publishing, media lifecycle and production deployment authority.
2. **[Trendyzima/testagram-flutter-client-](https://github.com/Trendyzima/testagram-flutter-client-) — `TESTAGRAM-FLUTTER`:** native Android/mobile client, device UX and native Blogger playback; consumes Main APIs only.
3. **[Trendyzima/testagram-api](https://github.com/Trendyzima/testagram-api) — `TESTAGRAM-API-CONTRACTS`:** versioned OpenAPI, schemas, SDKs and compatibility checks; no runtime gateway.
4. **[Trendyzima/actions-rank](https://github.com/Trendyzima/actions-rank) — `TESTAGRAM-ACTIONS-RANK`:** immutable source pins and cross-repository CI assertions only; no product runtime.
5. **[Trendyzima/federation](https://github.com/Trendyzima/federation) — `TESTAGRAM-FEDERATION`:** ActivityPub protocol primitives and conformance tests; Main owns production identity, persistence and delivery.
6. **[Trendyzima/cdn-](https://github.com/Trendyzima/cdn-) — `TESTAGRAM-CDN-COMPAT`:** Blogger-origin delivery compatibility specifications and regression fixtures only; no competing media origin, cache or proxy.

**Repository-selection rule:** Use the nine exact `Trendyzima/` repositories listed in the current architecture table above. Do not substitute similarly named legacy repositories, forks or unrelated services. Main remains the authoritative application repository, the only production application/runtime and source of truth. No always-on VPS or general-purpose product runtime is introduced; the optional InstaBox worker is restricted to bounded public Blogger metadata discovery. Blogger remains each member's canonical public media host; each member publishes through their own connected Blogger blog.

**Change ownership:** Implement product/runtime changes in Main; native client changes in Flutter; versioned schemas and SDK contracts in API; cross-repository assertions and immutable source pins in Actions Rank; protocol-only changes in Federation; and Blogger-origin compatibility tests in CDN. Actions Rank, API, Federation and CDN must not become competing production runtimes or binary stores.

Before merging, inspect the complete diff, current base, immutable dependency pins and required CI. A successful companion workflow is not proof of a merged or deployed product. Production deployment, secrets, DNS and live provider acceptance remain separately gated.

The canonical ownership policy is maintained in [Main's repository ownership document](https://github.com/Trendyzima/blogger-and-GitHub-/blob/main/docs/REPOSITORY-OWNERSHIP.md). If an old branch or document conflicts with this owner-directed six-repository scope, the six repositories and their explicit responsibilities above take precedence.

**Status: fused into Testagram's authoritative repository.**

Actions Rank is the automation and discovery initiative for Testagram. Its production implementation is maintained in the authoritative application repository:

**[Trendyzima/blogger-and-GitHub-](https://github.com/Trendyzima/blogger-and-GitHub-)**

The runtime is not duplicated here. Pull-request, push, scheduled and manually dispatched validation always check the authoritative Testagram production `main` branch and the immutable Federation package commit; feature branches are never treated as production runtime. The current authoritative Testagram mainline regression preserves verified Blogger native-player embeds as `text/html` links, distinct from verified raw `video/mp4` attachments. Testagram-authored video publishing is Blogger-only: each member uploads through their own connected Blogger blog and Blogger's native editor. The shared player supports both Blogger-native playback modes: direct Blogger CDN files and Blogger's opaque video.g native player; YouTube/Vimeo uploads, embeds and playback fallbacks are disabled. Optional read-only YouTube discovery is metadata-only external-link information and never enters the native video inventory. The organic community feed remains relevance-ranked and does not impose a fixed provider ratio. Blogger video delivery validation requires direct browser-to-creator-owned Blogger CDN playback, no Worker video-byte relay, and no-store handling for opaque native player tokens. The machine-readable integration contract is version 91, and the human-readable specification carries the same explicit version marker. Contract v91 preserves the Blogger-only media policy and adds the privacy-minimized Gemini-to-Actions-Rank event loop: Main sends aggregate-only AI topic-batch signals, and GitHub Actions evaluates feed quality asynchronously without reading member data or blocking live feeds. Contract v91 supersedes the historical v81-v84 dual-provider experiments: the only Testagram-authored video destination is each member's own Blogger blog, and the only Testagram video playback modes are direct Blogger CDN files and Blogger's native video.g player. Legacy YouTube upload endpoints return HTTP 410; YouTube embeds and fallback players are forbidden. Optional read-only external-source metadata never becomes a Testagram-hosted video or player dependency. Version 79 makes avatar synchronization explicit: the main Worker owns the canonical Blogger-backed `avatar_url`, mounted first-party views refresh after a successful save, Worker queries prefer custom branding over the Google fallback, and federated followers receive an ActivityPub actor Update with the refreshed icon while the stable actor identity remains unchanged. and includes the profile publication studio, marketplace discovery, source-attributed News editorial desks, Sports and Entertainment media layouts, X-style Explore category navigation, complete route-registry/deep-link parity, cold-load and browser-history feed-mode restoration, the protected moderator report and seller-verification workspace, and real desktop/mobile browser coverage. Version 55 adds rights-gated inbound Fediverse media import into the member's connected Blogger blog, verified Blogger draft reconciliation, and the rule that federation protocol code remains metadata-only. Version 58 pins the production immutable actor/WebFinger origin in the protocol profile and requires an RFC9421 empty-query signature regression. Version 61 adds a manually triggered, read-only production federation smoke against Mastodon and Misskey, verifies canonical WebFinger and actor documents, checks Testagram resolver parity and inbox signature rejection, and preserves the separate public WebFinger route-ownership gate. Version 60 prevents automatic loads of unimported remote Fediverse media and avatars, embeds only verified Blogger-hosted copies, and adds privacy regression coverage and makes the outgoing media regression mandatory in Testagram CI; it also retains bounded polling of the authenticated, owner-scoped Fediverse media import-status endpoint, with distinct verified, pending, manual-editor and failure feedback in the federated feed card; it never treats Gmail acceptance as completed media import. Version 56 requires authenticated, rate-limited Mastodon instance discovery through the public v2/v1 instance APIs, NodeInfo and a validated bounded peer list, with release verification and no automatic crawling or following. Version 54 additionally pins provider-independent native text publishing: the Worker advertises capabilities at `/api/capabilities`, the composer fails closed until `nativeTextPublishing: true` is observed, and CI requires `tool/test_native_post_publishing.mjs`. The v53 media contract standardizes one reusable `BloggerMediaPicker` across profile avatars/covers, post composition, threaded replies, public community discussions, the media library, Marketplace product photos and Page branding. The picker delegates local-file preparation, member-authorized Gmail API Mail2Blogger image ingestion, Blogger-native video-editor handoff, exact draft-marker reconciliation, upload-status recovery and owner-verified asset registration to the shared media orchestrator. Every public attachment is bound to an existing owner- and connected-blog-verified Blogger asset ID; arbitrary URL registration remains disabled. Private communities reject new public Blogger attachments and suppress existing public media URLs, while private-message history remains read-only; new sends are disabled until a separate verified end-to-end encrypted delivery protocol is implemented. Version 51 expanded owner-only asset selection and feature-specific media controls. Version 50 requires the profile-avatar verification regression in Testagram CI and validates that the UI publishes only owner-verified Blogger media. Version 49 pins the shared Blogger media orchestrator used by profile avatars, post composition and threaded replies; it preserves Blogger-only permanent storage, owner-verified media references, metadata-only D1 and Cloudflare routing/delivery. This repository is an active integration guard: on every pull request and push, its GitHub Actions workflow checks out the authoritative Testagram repository and the merged federation protocol contract at immutable commit `7020bc4e1185d978b1ad7419e9f64d0c0b974585`, then verifies that the promised runtime files, two-minute community feed mixer, authenticated federation discovery API, Mastodon-compatible Create/Update handling, Authorized Fetch and RFC9421 signatures, Blogger-only media metadata, and scheduled workflows actually exist and remain wired together. The v48 contract verifies permanent Blogger-independent public handles, the Blogger-native upload-session and selected-post synchronization workflow, per-user media identity, owner-scoped idempotency and stale-session recovery, monotonic post-to-media reconciliation, and the no-binary-in-D1 storage boundary. Supported local JPEG/PNG/GIF images are sent through the documented Gmail API Mail2Blogger path and registered only after the exact Blogger draft and Blogger-hosted image are verified. Videos remain editor-mediated through a metadata-only Blogger draft and the native Blogger editor. Threaded replies retain parent-aware text composition, ordered verified Blogger media references and reply reactions. Production media-upload acceptance still requires an authenticated real-account test.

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

- No always-on VPS or general-purpose automation server; only the optional bounded InstaBox metadata worker may use temporary machine compute.
- No user-facing navigation to Blogger; Blogger is backend only.
- No new Testagram API endpoints or external feed fetcher.
- No duplicate publishing workflow or duplicate production secrets in this repository.
- No direct D1, PostgreSQL, or private member-data access from Actions Rank.
- No synthetic likes, views, comments, follows, reposts, or member impersonation.
- Scheduled publication remains disabled until a human verifies the Testagram Editorial Blogger identity and explicitly enables both repository Actions variables.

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

The main Worker enables Cloudflare Workers Caching for cacheable GET/HEAD responses. Public Blogger feed responses remain cache candidates; registered Blogger media binaries are explicitly `no-store` and bypass Cache API/CDN storage. Personalized, authenticated, private, and write responses must remain non-cacheable. Cloudflare Workers Caching supplies lower- and upper-tier cache plus request collapsing for cacheable Worker responses. The Worker's explicit Cache API fresh/stale entries are a separate per-data-center fallback and are not treated as globally replicated or tiered. The two-hour integration workflow runs the main repository's cache/scaling regression suite and checks that the cache configuration, stale fallback, batched engagement reads, and D1 indexes remain wired together.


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

AI-triggered `feed-impulse` events run only the lightweight ten-minute ranking evaluator. The heavyweight cross-repository contract suite remains on pull requests, main pushes, its two-hour schedule and manual dispatch, preventing every Gemini annotation batch from launching the full six-repository test matrix.

## Unified mixed-feed algorithm policy

The primary For You stream is content-type neutral and provider-neutral: there are no fixed Blogger/Fediverse or media-type exposure quotas. Provider mix is an outcome of candidate availability, relevance, freshness and creator/topic diversity, not a predetermined ratio. Text, images, videos and eligible social conversations compete in one ranking inventory. Provider identity is attribution, not a fixed ranking ratio. Gemini supplies bounded semantic annotations as weak evidence; Main's deterministic ranker retains final ordering and safety authority. Actions Rank evaluates mixed-media quality, provider neutrality, freshness, creator/topic diversity and AI fallback through GitHub Actions. The full policy is enforced by the companion contract tests.

## Frontend product direction

Testagram is **X.com-first**: Home and Following timelines, a prominent composer, compact conversation posts, engagement actions, search, notifications, profiles, trends and public video discovery form the primary experience. Bluesky is a secondary reference for custom feeds and open social-web/federation capabilities only. The global Action Hub, canonical deep links and PWA shell are implemented in the authoritative application repository and are validated by contract v47. Testagram's identity, Blogger publishing, privacy and production runtime remain exclusively owned by the main repository.


Version 62 makes the signed inbound/outbound federation lifecycle a mandatory Testagram CI and pre-deployment gate. The test uses an in-memory SQLite D1 adapter and mocked remote endpoints, verifies RSA signatures in both directions, checks Follow/Accept/Undo state transitions, duplicate suppression and a recoverable 503 retry, and never touches production data or credentials.


Version 63 preserves all existing deployment ownership and D1 migration checks while adding the signed federation runtime test as a pre-deployment gate. No prior deployment requirements are replaced.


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


Contract version 72 adds owner-scoped saved search persistence and Explore controls, with D1 uniqueness/cascade tests, a gated migration and cross-repository API/UI wiring validation.


The federation signature contract pins the protocol library to `7020bc4e1185d978b1ad7419e9f64d0c0b974585`: RSA and Ed25519 RFC 9421 support, digest-free Authorized Fetch GET signatures, and mandatory body-bound `Content-Digest` on POST delivery. Actions Rank validates the protocol/runtime boundary but does not operate a federation service.


Version 76 pins decentralized media creation end to end: member-selected photos are ingested into the authenticated member's own Blogger through the verified Mail2Blogger workflow; newly selected device videos are uploaded through resumable 8 MiB chunks to that member's own authorized YouTube channel. The Worker verifies channel ownership, processing completion, public visibility and embeddability before a public video can enter unified feeds. D1 stores only owner-scoped upload metadata and encrypted resumable-session capabilities, never media bytes. The controlled Worker release must apply and verify `20261215_youtube_resumable_uploads.sql`, require the `youtube_upload_jobs` table, and run `npm run test:youtube-resumable-upload`. Profile avatars and covers must both use the shared Blogger picker and submit verified owner-scoped media asset IDs; profile editing, fallback, privacy and account ownership regressions remain mandatory. Actions Rank validates these contracts without becoming a media runtime or publisher.


Version 74 also requires a verified public YouTube upload to flow into the member's own Blogger post: the composer embeds the canonical privacy-enhanced YouTube player, the Worker independently verifies that the video ID belongs to the authenticated member's connected channel and is a processed, public, embeddable Testagram upload, and only then may Blogger publishing proceed. YouTube embeds are provider-owned references, not Blogger media-library assets. Private/unlisted videos are never attached to public Blogger posts. Publishing retries remain idempotent and recoverable.


Version 77 hardens the shared media and profile workflows: Blogger photo transfers expose real byte progress before provider reconciliation, and profile avatar/cover clear operations are explicit, ownership-checked and persisted atomically with profile details. The profile editor distinguishes a custom Testagram avatar from the Google sign-in fallback.


Version 78 also pins the primary post-composer upload path: byte-transfer progress is visible during both explicit photo upload and publish-time photo upload, while Blogger verification remains a distinct stage. Completing one YouTube video upload removes only that local file and preserves other selected media.
