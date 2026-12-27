# Testagram fusion mesh event transport

## Ten-node CI control plane

The canonical graph and event/receipt schemas live in `Trendyzima/testagram-api`. The integration mesh has exactly ten nodes: nine core product repositories—Main, Flutter, API contracts, Actions Rank, Federation, CDN compatibility, Algorithm, Community Notes and bounded video staging—plus `Trendyzima/Testagram-data-centre-` as the tenth supporting source/conformance repository. Data Centre is not a tenth product runtime.

Actions Rank publishes immutable, metadata-only event records to its isolated public ledger branch `testagram-mesh-events` at `mesh/events/{event_id}.json`. Each receiver validates membership in a read-only job, then a separate scheduled/manual polling job receives `Contents: write`, polls that ledger, validates the event against the pinned API schema and commits its own receipt to its own `testagram-mesh-acknowledgments` branch. Pull-request and push conformance jobs remain read-only. A receiver never writes to another repository. Actions Rank reads all ten public receipt branches and reconciles the same event UUID and SHA-256 digest.

Main remains the only production runtime, identity, authorization, D1 and deployment authority. A mesh event cannot deploy production, mutate production state, access Blogger credentials, or control the temporary video-staging VPS. Data Centre preserves historical source and runs boundary checks only; its standalone database, media, video, notification, platform, node-control-plane, Android storage-node and maintenance-worker services are archive-only.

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

## Historical controlled test evidence (2026-12-23)

The controlled event `f3b9c1a4-7e26-4d85-9a31-6c0e2f8b4d57` was published with correlation ID `mesh-rollout-20261223-controlled-01` and source commit `3cdcbffe6a049ef1ecac5516897b6c0b48865db9`. Nine repository-local acknowledgment files were fetched from the nine then-registered receipt branches. Each reported `accepted` and carried the same event ID, SHA-256 digest `9c4e63f09db83fd0cee8566992c87f3b17ab6bedfc8994e2d5aacd3984d389b6`, and correlation ID, with a distinct registered node and repository.

The scheduled read-only reconciler completed that historical nine-node event in Actions Rank run `51481898288` at source commit `f91ecc2d23ff12afa66280a361d741e2db5ecacb`: one event checked, nine accepted receipts, zero missing nodes, zero conflicts, zero pending events and zero unverified events. This is valid evidence for the previous nine-node topology only. It is not a ten-of-ten receipt for the expanded graph.

## Current ten-node controlled test

A fresh controlled test event has been appended to the ledger:

- Event ID: `5e4670a3-09e3-4425-af24-438b44161a51`
- Correlation ID: `actions-rank:mesh-rollout:20261224:10`
- Source commit: `69b3bba62a9e592246751a18d8211f662352f4e3`
- Producer: `actions-rank`
- Event type: `repository.changed`
- Published: `2026-12-24T16:05:20Z`

The event is a metadata-only controlled test, not a production event. The ten repository-local receipts have now been independently fetched and checked: all ten distinct registered nodes report `accepted`, all carry the same event ID, SHA-256 digest `d069f78590479d6169234e0f612d1ef46a7b0bb5866e798532990fe802f7f968` and correlation ID, and no node is missing or duplicated. Actions Rank reconciliation run `51920797226` (2026-12-26, head `87a9c1a4a4ea9a0e822188f155935b33e86fcfdf`) completed successfully after fetching all ten receipt branches and reconciling the ledger. The corresponding reconciliation artifact is `testagram-mesh-ack-reconciliation-51920797226`.

These receipts prove that each repository's scheduled receiver fetched the immutable record, validated its metadata against the pinned schema and recorded its repository-local receipt. They do **not** prove that a product-domain action was executed by that organ (for example, a Blogger publication, Flutter API request, ActivityPub delivery, ranking computation or video-ingestion job). Runtime event transport remains inactive; the controlled test does not activate production dispatch.

## Ten-node controlled-test reconciliation evidence (2026-12-26)

A direct inspection of the two event records and all twenty corresponding repository-local acknowledgment files confirms:
- Event `5e4670a3-09e3-4425-af24-438b44161a51`: 10/10 distinct accepted receipts, one shared digest and correlation ID, zero missing nodes and zero duplicate identities.
- Event `f3b9c1a4-7e26-4d85-9a31-6c0e2f8b4d57`: 10/10 distinct accepted receipts, one shared digest and correlation ID, zero missing nodes and zero duplicate identities.

The current scheduled reconciler run `51920797226` completed successfully. Its job fetched the event ledger, fetched all ten repository-local acknowledgment branches, reconciled every event and passed the final conflict/unverified gate. This is a ten-node **metadata receipt** result, not proof of domain-level work execution or production event activation.

## Current delivery model

- Publisher: Actions Rank `workflow_dispatch`, append-only event file, repository-scoped token.
- Receivers: ten scheduled adapters, 15-minute polling cadence, repository-local acknowledgment branch; Data Centre's acknowledgment branch is repository-local and metadata-only.
- Reconciler: scheduled read-only inspection of all ten branches; reports per-event pending/complete/conflict.
- Retry: scheduled polling naturally retries missing events; duplicate event processing is idempotent.
- No cross-repository write token, App private key, PAT, production deployment permission, production D1 permission or VPS control permission is used by this mesh.
- The VPS remains limited to bounded temporary video-feed metadata ingestion/staging. Blogger remains the durable origin for member-published media.

## Remaining acceptance requirements

The ten-node receiver-adapter sweep has passed, but this is not equivalent to ten-of-ten event receipt. The current controlled event must be reconciled with ten matching acknowledgments. Retention/archival acceptance, operational alerting and a separate security/activation review also remain outstanding. Keep production runtime event transport inactive until those requirements are demonstrated and reviewed. CI green status, a successful publisher run, or the previous nine receipt files alone must never be treated as production transport activation.

## Authenticated GitHub webhook intake

The project-wide webhook gateway publishes the normalized `webhook.received` event through the same immutable event ledger. It carries only a stable event ID, source repository, delivery correlation ID, and the SHA-256 digest of the exact signed request bytes; the digest is carried in the immutable event payload reference. Raw webhook bodies and credentials are not copied into the mesh. All ten receiver adapters accept this event family and acknowledge the same immutable event digest in their repository-local receipt branch.

## Post-merge receiver rollout state

The ten default-branch adapters now accept `webhook.received`. Nine repositories pin the shared reusable verifier to immutable commit `87996483c5d489eb17c1308ce62318f939f741b8`; Actions Rank uses its checked-in reusable workflow with the triggering commit as its verifier identity. The default-branch sweep must be green after the final receiver merges before the live webhook preview is considered ready.
