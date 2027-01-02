# Testagram ten-organ fusion mesh event transport

The canonical graph and event/receipt schemas live in `Trendyzima/testagram-api`. The integration mesh has **exactly ten authoritative nodes**:

1. Main — `Trendyzima/blogger-and-GitHub-`
2. Flutter — `Trendyzima/testagram-flutter-client-`
3. API contracts — `Trendyzima/testagram-api`
4. Actions Rank — `Trendyzima/actions-rank`
5. Federation — `Trendyzima/federation`
6. CDN compatibility — `Trendyzima/cdn-`
7. Algorithm — `Trendyzima/the-algorithm`
8. Community Notes — `Trendyzima/communitynotes`
9. Video staging — `Trendyzima/Testagram-backend-`
10. Federated Content — `Trendyzima/federated-content`

`Trendyzima/Testagram-data-centre-` is **auxiliary read-only conformance support outside the authoritative ten**. It is not a platform organ, mesh node, event receiver or acknowledgment source. It has no slot in the ten-node registry and no receipt branch is expected from it. Its historical source is inspected only for bounded lifecycle, retention, deletion, privacy and recovery conformance; it does not become a runtime, database, identity authority or media origin.

## Event and acknowledgment model

Actions Rank publishes immutable, metadata-only event records to its isolated public ledger branch `testagram-mesh-events` at `mesh/events/{event_id}.json`. Each of the ten registered receivers validates membership against the immutable API registry. Each receiver may write only its own repository-local `testagram-mesh-acknowledgments` branch. Actions Rank reconciles all ten receipt branches against the same event UUID, source identity and SHA-256 digest.

Main remains the sole production runtime, identity, authorization, D1 and deployment authority. A mesh event cannot deploy production, mutate production state, access Blogger credentials or control the temporary video-staging VPS. Event payloads contain bounded metadata and references only; raw webhook bodies, refresh tokens, access tokens and media binaries are not copied into the mesh.

## Receipt invariants

- The expected receiver set is exactly the ten authoritative repository identities above.
- A receipt is accepted only when its node ID, repository, event ID, source commit, verifier commit, correlation ID and event digest match the immutable event and registry.
- Same event UUID plus the same digest is an idempotent duplicate; it must not create a second receipt.
- A duplicate node receipt, unknown node, wrong repository, rejection code on an accepted receipt, unreadable receipt or digest mismatch is a conflict.
- Reconciliation reports `complete` only for ten distinct accepted receipts with the same event UUID and digest. Missing receipts remain `pending`; conflicting receipts fail closed.
- A successful publisher run, a green adapter job or a previous topology's receipts are not proof of current ten-of-ten receiver completion.
- CI conformance does not activate production event transport.

## Historical receipt evidence — superseded topologies

The controlled event `f3b9c1a4-7e26-4d85-9a31-6c0e2f8b4d57` and the nine repository-local acknowledgments from the earlier nine-node topology are retained as historical evidence only. They do not establish the current ten-node graph.

The 2026-12-26 controlled event and its ten receipt files were produced under the earlier topology, when Data Centre was counted as a supporting receiver and Federated Content was not yet the tenth authoritative organ. That evidence is superseded by the current registry. It must not be described as a current ten-of-ten receipt for the present ten nodes. The historical event identifier `5e4670a3-09e3-4425-af24-438b44161a51` is retained for traceability, not as current acceptance evidence.

## Current immutable source pins

- Canonical API event and acknowledgment registry: `2995cc1525990116971147c40d4ac6b3eb141812`.
- Shared reusable Actions Rank verifier used by non-Actions-Rank receivers: `d3567d6488fc48e8510b80ed0ddad9ccb058275b`.
- Main's reusable ten-organ event orchestrator: `8623b7e` (full immutable SHA is recorded in the ten-node matrix and receiver workflows).

Actions Rank validates its own node using its checked-in verifier. All other receivers pin the shared verifier to the same immutable SHA; the Main orchestrator pin is likewise harmonized across the non-Main receivers. The authoritative exact pins and candidate refs are maintained in `.github/workflows/fusion-mesh.yml` and the corresponding receiver adapters.

## Operational boundary

The ten-node mesh is a cross-repository conformance and acknowledgment mechanism. It is not a substitute for domain-level integration tests, production health checks, real user-flow verification or security review. Keep production event transport inactive until a fresh current-topology event is reconciled with ten matching receipts and the separate activation requirements are demonstrated and authorized.
