> **HISTORICAL / SUPERSEDED — NOT THE CURRENT INTEGRATION SCOPE.** This filename is retained for repository history only. The current platform has exactly ten authoritative repositories, including Federated Content. Data Centre is auxiliary read-only conformance support outside the ten. The current architecture, source pins and ownership boundaries are defined by `integration-contract.json`, `INTEGRATION_CONTRACT.md`, and the central API registry in `Trendyzima/testagram-api/contracts/registry/repository-fusion-mesh-v1.json`. Do not use the six-repository list below to determine current runtime ownership or deployment.

# Historical six-repository Actions Rank boundary

This document records the former six-repository scope. Its enduring boundary remains: Actions Rank is GitHub Actions orchestration, immutable contract validation and offline evaluation only. It is not a production API, identity authority, database, media origin, ingestion service or product runtime.

## Historical topology (superseded; not the current ten-node mesh)

1. `Trendyzima/blogger-and-GitHub-` — sole production webapp and Main Worker/Pages/D1 runtime; identity, authorization, product data, feeds, media metadata and releases.
2. `Trendyzima/testagram-flutter-client-` — Android/native client; consumes Main APIs.
3. `Trendyzima/testagram-api` — OpenAPI, schemas, SDKs and compatibility contracts; no runtime.
4. `Trendyzima/actions-rank` — this repository; GitHub Actions orchestration, immutable source pins, integration validation and offline quality evaluation only.
5. `Trendyzima/federation` — ActivityPub/WebFinger protocol primitives and conformance; Main owns execution and state.
6. `Trendyzima/cdn-` — Blogger-origin media compatibility and range/cache/playback tests; no production byte-serving data plane.
7. `Trendyzima/the-algorithm` — ranking research and deterministic/offline evaluation; no standalone public ranker.
8. `Trendyzima/communitynotes` — contextual-note methodology and scoring research; Main owns product records and moderation.
9. `Trendyzima/Testagram-backend-` — optional bounded Blogger video-feed metadata ingestion/injection and staging worker only; not a general backend, identity authority, database or media origin.
10. `Trendyzima/Testagram-data-centre-` — supporting data-lifecycle, migration, retention, deletion, recovery, privacy and resource-boundary conformance; no production runtime.

## Current ownership boundaries

- Main is the only durable product/backend and authorization authority.
- Each member publishes through their own connected Blogger blog. Blogger remains the durable binary media origin; D1 stores verified metadata and references only.
- The optional VPS worker handles only metadata manifests for connected public Blogger feeds, downloads zero video bytes and has a maximum four-hour scratch TTL. It is not part of Actions Rank's runtime.
- Actions Rank may check out repositories at immutable commits, run compatibility tests and evaluate privacy-minimized synthetic/public fixtures. It must never access production secrets or D1 directly, publish content, mutate production data or become a runtime.
- Legacy Go Backend/PostgreSQL, Data Centre, object-storage, CDN-byte-proxy and standalone ranking-service designs are not current production infrastructure.
