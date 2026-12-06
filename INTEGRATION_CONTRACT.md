# Actions Rank integration contract

## Purpose

Actions Rank is Testagram's scheduled orchestration and cross-repository contract guard. The Testagram runtime is fused into `Trendyzima/blogger-and-GitHub-`. This repository is not a second publisher or production service.

## Component boundaries

| Component | Owns | Must not do |
|---|---|---|
| Testagram frontend | Discovery signals over public posts already loaded in the client | Fetch a second feed or expose private data |
| Existing Worker | Authenticated social APIs, personalized feed ranking, and production federation HTTP routes | Delegate member-specific ranking or identity to scheduled jobs |
| Blogger | Canonical public posts and media | Become a source for synthetic member activity |
| GitHub Actions in Testagram | Scheduled editorial execution, read-only health, weekly report, CI | Run a VPS, access D1/PostgreSQL, or create a new API |
| `actions-rank` repository | Cross-repository contract and CI verification | Host duplicate application, publisher, API, database, or deployment runtime |
| `federation` repository | ActivityPub protocol primitives, profile contract and conformance tests | Host a second production Worker, database, member identity, or delivery service |

## Discovery signal contract

- Hashtags are derived from Blogger labels on the currently loaded posts.
- Topics use bounded English, Swahili, French, and Spanish stop-word cleanup plus adjacent title-phrase extraction; this is not language detection or translation.
- Momentum compares the latest three days with the preceding eleven days.
- Public place trends come only from place names explicitly present in public post titles or Blogger labels. They never use GPS or member profile locations.
- No engagement counters are fabricated.
- Suggestions use existing hashtag filtering and unified search.
- Personalized ranking remains in the existing Worker and respects member-specific relationships and preferences.

## Editorial safety contract

- New editorial items start in `pending_review`.
- Publishing requires a human approval identity and explicit confirmation of the configured Blogger account.
- Global automation and editorial publishing switches are separate and default off.
- The scheduler observes Nairobi local hours, a two-hour minimum gap, a six-successful-post daily ceiling, category rotation and a fourteen-day content reuse exclusion.
- Every attempt is reserved in the committed ledger before the Blogger write.
- Stable markers support reconciliation. Ambiguous outcomes are never blindly retried.
- Only definite rate-limit rejections may retry, with backoff and the same job identity.
- No production database access, member impersonation, or synthetic engagement.

## Federation safety contract

- The production runtime owns all actor routes, identity, follow state, moderation, storage and delivery queues.
- Federation protocol code is a library and test contract only; no separate service or VPS is permitted.
- Federation is opt-in per account and per public post.
- Private, followers-only, blocked, deleted or moderated content must not leak to public recipients.
- Inbound activities are authenticated, validated, deduplicated and subject to local moderation.
- Outbound delivery is queued, idempotent, SSRF-safe and retried with bounded backoff.
- Remote content is untrusted and sanitized before display.
- No synthetic follows, likes, boosts, replies or engagement.

## Cross-repository enforcement

The Actions Rank workflow checks out the authoritative Testagram main branch and the federation protocol repository read-only. It validates repository ownership, required runtime files/workflows, editorial safety wiring, federation contract files, and the absence of competing runtime/deployment assets.

The checkout introduces no API endpoint, service, VPS, database connection, or production credentials.

## Source of truth and release process

- `Trendyzima/blogger-and-GitHub-` is the only repository authorized to deploy `testagram.site` and `www.testagram.site`.
- Runtime changes are reviewed and verified there through automation tests, frontend/Worker CI, build, and deployment checks.
- `actions-rank` validates integration contracts but never owns runtime deployment or publishing.
- `federation` supplies protocol primitives and conformance tests; it is not independently deployed.
