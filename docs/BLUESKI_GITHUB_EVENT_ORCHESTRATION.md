# Blueski GitHub event orchestration

## Purpose

GitHub Actions is the control-plane event runner for the ten-repository Blueski/Testagram mesh. It is used for low-volume engineering and integration events: repository changes, API contract releases, compatibility requests/results, and offline ranking evaluation. The entry point is `.github/workflows/blueski-event-orchestrator.yml`.

This workflow is deliberately not a per-user event bus. Likes, views, follows, posts, comments, notifications, commerce callbacks, federation inbox deliveries and other high-volume product traffic must not create one GitHub Actions run per event.

## Event path

1. An authorized producer sends GitHub `repository_dispatch` to `Trendyzima/actions-rank`, using one of the event types in the canonical `testagram-api` event schema. Operators can use `workflow_dispatch` for controlled recovery and diagnostics.
2. The entry job validates the complete payload against the canonical closed schema and the ten-node registry before fan-out.
3. The verifier checks event ID, event type, producer, immutable source SHA, contract version, timestamp, correlation ID and optional payload reference. Unknown fields are rejected.
4. A ten-node matrix checks the current registered source repositories in parallel. The matrix is read-only, has per-job timeouts and does not deploy or mutate production.
5. Every job records the event ID and correlation ID in its workflow summary. Failed nodes remain failed; a missing node is never counted as success.

## Payload and trust rules

- Send only the canonical metadata envelope. Do not send account IDs, email addresses, OAuth grants, cookies, access tokens, private posts, private feed history, user behavior or media bytes.
- Do not treat payload fields as shell commands, workflow names, repository names, checkout refs or URLs.
- Repository and node targets are resolved from the checked-in ten-node matrix and canonical registry, never from event input.
- Event IDs are canonical UUIDs. Duplicate event IDs are expected under at-least-once delivery; consumers must be idempotent. A repeated ID with a different digest is a conflict.
- The event's source SHA is evidence about the producer, not a command to check out or execute untrusted code.
- The workflow uses read-only repository permissions and checkout credentials are not persisted.

## Scale boundary

GitHub Actions is appropriate for repository-level automation and bounded fan-out, not high-frequency application traffic. GitHub enforces workflow trigger, queue, runner concurrency and concurrency-group limits. A control-plane event should fan out once across the mesh, not start a separate run for every node and every user action.

For live product events, Main remains the only runtime authority. Use Cloudflare Worker admission controls and durable asynchronous processing (with idempotency, bounded retries, backpressure and dead-letter/reconciliation) for traffic-facing events. Keep Blogger as each member's durable media origin and D1 as metadata/state storage. The optional video worker remains metadata-only and bounded.

## Existing mesh transport

The existing immutable ledger and receiver adapters remain as a recovery/reconciliation path. They are not real-time delivery: scheduled polling is eventual and may be delayed by GitHub scheduling. The new repository-dispatch workflow provides an immediate control-plane entry point when an authorized GitHub integration is configured. Do not claim runtime transport is activated merely because this workflow exists.

## Operational activation

An external producer needs an authenticated GitHub API caller with narrowly scoped permission to dispatch workflows/events in Actions Rank. Never put a broad personal access token in event payloads. Keep the token in the producer's secret store, rotate it, and grant only the minimum repository permission. A successful workflow run proves contract compatibility, not product event delivery or production readiness.
