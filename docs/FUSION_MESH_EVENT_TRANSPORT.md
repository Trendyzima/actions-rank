# Testagram fusion mesh event transport

## Control plane

The canonical graph and event envelope live in `Trendyzima/testagram-api`. The fusion mesh has **nine receiver adapters**, one in each registered repository: Main, Flutter, API contracts, Actions Rank, Federation, CDN compatibility, Algorithm, Community Notes and the bounded video-staging worker. The nine-node scheduled matrix verifies all nine adapters. Actions Rank owns reusable, read-only receiver validation and the optional event publisher. Main remains the only production runtime, identity, authorization, D1 and deployment authority.

The receiver validates:
- exact nine-node registry membership and strong directed connectivity;
- caller repository identity and immutable receiver commit;
- closed event fields, UUID event ID, allow-listed event type and producer;
- full immutable producer commit, bounded contract version, timezone-aware timestamp and correlation ID;
- exact match between GitHub's `repository_dispatch` action and the event's `event_type`.

Unknown fields—including secrets, cookies, OAuth grants and private content—are rejected. The optional `payload_ref` is never fetched or trusted by the receiver. Event data is metadata-only.

## Delivery and retry

The receiver population is nine repositories; this is distinct from the number of direct outgoing graph edges for a particular producer. The current Actions Rank publisher selects its six direct outgoing neighbours from the pinned graph, not all nine nodes. This six-target route is a graph-topology detail, **not** a six-repository architecture or a six-adapter limit. Delivery is at-least-once with at most three attempts per target and bounded backoff. A successful dispatch response proves request acceptance only, not receiver completion.

Receivers currently perform read-only conformance checks. Duplicate event deliveries can therefore safely repeat the same checks. `event_id` is included for traceability; this version does not claim a durable cross-run deduplication store. Any future state-changing consumer must add durable idempotency before it is enabled.

## Dispatch authority is deliberately gated

The publisher remains blocked until all of these conditions are true:
1. All nine receiver adapters are merged and their repository-dispatch validation checks pass.
2. The scoped GitHub App credentials are configured as `TESTAGRAM_MESH_APP_ID` and `TESTAGRAM_MESH_APP_PRIVATE_KEY`.
3. A controlled end-to-end delivery test succeeds for the direct graph edges, including receiver acceptance and failure/retry behavior.
4. Only then is the canonical API registry deliberately moved from its current `ci-control-plane-active-runtime-event-transport-not-implemented` status to the agreed active runtime-transport status.

The current App-based publisher is limited to the six direct recipients of Actions Rank's graph edges (Main, Flutter, Federation, CDN compatibility, Algorithm and Community Notes), with only `Contents: write` permission for `repository_dispatch`. It does not currently fan out to API contracts or video staging, nor does it prove nine-of-nine acknowledgments. The intended replacement is a secret-minimized pull-based event ledger with repository-scoped acknowledgments; do not activate the current publisher as a substitute for that design. No personal access token is used.

If any prerequisite is absent, the publisher records a visible `blocked` state and sends no event. It does not fall back to broad credentials, production API calls, D1 writes, Worker deployments, Blogger mutations or VPS control.

## Current status

- Nine receiver adapters and nine-node scheduled/read-only mesh sweep: implemented and previously passed CI.
- Reusable receiver: validates repository identity and incoming event envelopes.
- Current direct-edge publisher: six recipients only; blocked by the CI-only registry status and missing App configuration. Dispatch acceptance is not a receiver acknowledgment.
- Nine-of-nine receiver acknowledgments: not yet implemented or demonstrated.
- Production side effects: none; repository events cannot deploy production or write production data.
