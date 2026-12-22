# Testagram fusion mesh event transport

## Nine-node control plane

The canonical graph and event/receipt schemas live in `Trendyzima/testagram-api`. The mesh contains exactly nine repositories and nine receiver adapters: Main, Flutter, API contracts, Actions Rank, Federation, CDN compatibility, Algorithm, Community Notes and bounded video staging.

Actions Rank publishes immutable, metadata-only event records to its isolated public ledger branch `testagram-mesh-events` at `mesh/events/{event_id}.json`. Each receiver validates membership in a read-only job, then a separate scheduled/manual polling job receives `Contents: write`, polls that ledger, validates the event against the pinned API schema and commits its own receipt to its own `testagram-mesh-acknowledgments` branch. Pull-request and push conformance jobs remain read-only. The receiver never writes to another repository. Actions Rank reads the nine public receipt branches and reconciles the same event UUID and SHA-256 digest.

Main remains the only production runtime, identity, authorization, D1 and deployment authority. A mesh event cannot deploy production, mutate production state, access Blogger credentials, or control the temporary video-staging VPS.

## Secret-minimized permissions

The event publisher uses only the Actions Rank workflow's automatically supplied repository-scoped `GITHUB_TOKEN` to append an immutable event to the isolated Actions Rank ledger branch. Each receiver uses only its own automatically supplied `GITHUB_TOKEN`, with Contents write scoped to that receiver repository, to append its own acknowledgment branch record. The reconciler uses read-only access to inspect public ledger and receipt records.

The mesh does not require manually maintained `TESTAGRAM_MESH_APP_ID` or `TESTAGRAM_MESH_APP_PRIVATE_KEY`. This is not a claim that all Testagram integrations have zero secrets: Blogger OAuth and other product integrations retain their own separate security requirements.

## Event and acknowledgment invariants

- Events are metadata-only, schema-versioned, UUID-addressed and immutable by unique path.
- The SHA-256 digest is computed over canonical JSON (sorted keys, compact separators, UTF-8).
- A receipt binds event UUID and digest to exactly one registered node and repository, with source, receiver and verifier commit SHAs.
- Same event UUID plus same digest is an idempotent duplicate and does not create a second receipt.
- Same event UUID with a different digest, or a different receiver identity, is a hard conflict.
- Rejected receipts never count as accepted.
- Reconciliation reports `complete` only for nine distinct accepted receipts with the same event UUID and digest. Missing receipts remain `pending`; conflicts fail closed.
- Polling is scheduled and therefore eventual, not real-time. GitHub schedule delays are possible.
- Event publication and acknowledgment writes are separate commits. A successful publisher run is not proof of receiver completion.

## Controlled test while runtime remains inactive

The canonical registry remains `ci-control-plane-active-runtime-event-transport-not-implemented`. The publisher allows only an explicitly marked controlled test while that status remains inactive. Such a test exercises the ledger and receipts; it does not activate production runtime transport. Normal event publication remains blocked until a separate reviewed activation decision after evidence and security review.

## Current delivery model

- Publisher: Actions Rank `workflow_dispatch`, append-only event file, repository-scoped token.
- Receivers: nine scheduled adapters, 15-minute polling cadence, repository-local acknowledgment branch.
- Reconciler: scheduled read-only inspection of all nine branches; reports per-event pending/complete/conflict.
- Retry: scheduled polling naturally retries missing events; duplicate event processing is idempotent.
- No cross-repository write token, App private key, PAT, production deployment permission, production D1 permission or VPS control permission is used by this mesh.
- The VPS remains limited to bounded temporary video ingestion/staging. Blogger remains the durable origin for member-published media.

## Operational limitations before acceptance

The controlled event must be published, all nine adapters must run successfully, and nine independently committed receipts must be fetched and reconciled for one exact event UUID and digest. The workflow changes and CI checks alone do not prove those runtime steps. Keep the registry inactive until the controlled test yields nine verified receipts and the evidence is reviewed.
