# Testagram fusion mesh event transport

## Nine-node control plane

The canonical graph and event/receipt schemas live in `Trendyzima/testagram-api`. The mesh contains exactly nine repositories and nine receiver adapters: Main, Flutter, API contracts, Actions Rank, Federation, CDN compatibility, Algorithm, Community Notes and bounded video staging.

Actions Rank publishes immutable, metadata-only event records to its isolated public ledger branch `testagram-mesh-events` at `mesh/events/{event_id}.json`. Each receiver validates membership in a read-only job, then a separate scheduled/manual polling job receives `Contents: write`, polls that ledger, validates the event against the pinned API schema and commits its own receipt to its own `testagram-mesh-acknowledgments` branch. Pull-request and push conformance jobs remain read-only. The receiver never writes to another repository. The tenth node is Data Centre, a read-only data-lifecycle and migration/resilience conformance participant; it is not a production data runtime. Actions Rank reads all ten public receipt branches and reconciles the same event UUID and SHA-256 digest.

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
- Reconciliation reports `complete` only for ten distinct accepted receipts with the same event UUID and digest. Missing receipts remain `pending`; conflicts fail closed.
- Polling is scheduled and therefore eventual, not real-time. GitHub schedule delays are possible.
- Event publication and acknowledgment writes are separate commits. A successful publisher run is not proof of receiver completion.

## Controlled test evidence (2026-12-23); production transport remains inactive

The controlled event `f3b9c1a4-7e26-4d85-9a31-6c0e2f8b4d57` was published with correlation ID `mesh-rollout-20261223-controlled-01` and source commit `3cdcbffe6a049ef1ecac5516897b6c0b48865db9`. Nine repository-local acknowledgment files were subsequently fetched from the nine `testagram-mesh-acknowledgments` branches. Each reported `accepted` and carried the same event ID, SHA-256 digest `9c4e63f09db83fd0cee8566992c87f3b17ab6bedfc8994e2d5aacd3984d389b6`, and correlation ID, with a distinct registered node and repository.

This is evidence that the controlled ledger and receiver acknowledgment path produced nine matching receipts. The scheduled read-only reconciler then ran successfully in Actions Rank run `51481898288` at source commit `f91ecc2d23ff12afa66280a361d741e2db5ecacb`. Its machine-readable result was `complete`: one event checked, nine accepted receipts, zero missing nodes, zero conflicts, zero pending events and zero unverified events. This confirms automated reconciliation for the controlled event. It does not establish retention/archival acceptance or production runtime event-transport activation. The API registry records those distinctions explicitly.

The canonical status remains `ci-control-plane-active-runtime-event-transport-not-implemented`. Production activation remains disabled pending automated reconciliation evidence, tested retention/archival, operational alerting and a separate security/activation review. No workflow in this control plane may deploy production, mutate D1, access member credentials, or control the video-staging VPS.

## Current delivery model

- Publisher: Actions Rank `workflow_dispatch`, append-only event file, repository-scoped token.
- Receivers: ten scheduled adapters, 15-minute polling cadence, repository-local acknowledgment branch.
- Reconciler: scheduled read-only inspection of all nine branches; reports per-event pending/complete/conflict.
- Retry: scheduled polling naturally retries missing events; duplicate event processing is idempotent.
- No cross-repository write token, App private key, PAT, production deployment permission, production D1 permission or VPS control permission is used by this mesh.
- The VPS remains limited to bounded temporary video ingestion/staging. Blogger remains the durable origin for member-published media.

## Remaining acceptance requirements

The controlled receipt evidence and automated read-only reconciliation are complete for this event. Retention/archival acceptance, operational alerting and a separate security/activation review remain outstanding. Keep production transport inactive until those requirements are demonstrated and reviewed. CI green status, a successful publisher run, or nine receipt files alone must never be treated as production transport activation.
