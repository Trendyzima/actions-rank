# Actions Rank integration contract

## Purpose

Actions Rank is the automation and discovery initiative for Testagram. Its runtime is fused into `Trendyzima/blogger-and-GitHub-`. This repository is a cross-repository integration guard, not a second publisher or production service.

## Component boundaries

| Component | Owns | Must not do |
|---|---|---|
| Testagram frontend | Discovery signals over public posts already loaded in the client | Fetch a second feed or expose private data |
| Existing Worker | Authenticated social APIs and personalized feed ranking | Delegate member-specific ranking to scheduled jobs |
| Blogger | Canonical public posts and media | Become a source for synthetic member activity |
| GitHub Actions in Testagram | Scheduled editorial execution, read-only health, weekly report, CI | Run a VPS, access D1/PostgreSQL, or create a new API |
| `actions-rank` repository | Cross-repository contract and CI verification | Host duplicate application, publisher, API, database, or deployment runtime |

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
- The scheduler observes Nairobi local hours, daily/category limits, and a content cooldown.
- Every attempt is reserved in the committed ledger before the Blogger write.
- Stable markers support reconciliation. Ambiguous outcomes are never blindly retried.
- Only definite rate-limit rejections may retry, with backoff and the same job identity.
- No production database access, member impersonation, or synthetic engagement.

## Cross-repository enforcement

The Actions Rank workflow checks out this public repository and the authoritative Testagram `main` branch. It validates:

- The exact source repository, branch, production domains, and companion role.
- A strict allowlist of files in this repository.
- The existence of the discovery implementation and editorial automation scripts.
- The scheduled publisher, activity monitor, weekly intelligence, automation tests, and primary CI workflow.
- Required safety switches and Blogger secret wiring in the scheduled publisher workflow.
- The no-new-Testagram-API and no-direct-database boundary.

The checkout is read-only. It introduces no API endpoint, service, VPS, database connection, or second set of production credentials.

## Source of truth and release process

- `Trendyzima/blogger-and-GitHub-` is the only repository authorized to deploy `testagram.site` and `www.testagram.site`.
- Runtime changes are reviewed and verified there through automation tests, frontend/Worker CI, build, and deployment checks.
- The companion repository validates the integration contract but never owns runtime deployment or publishing.
