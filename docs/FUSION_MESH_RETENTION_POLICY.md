# Testagram fusion-mesh event retention and activation review

**Decision: production event transport remains disabled.** The current GitHub Actions ledger is a CI/control-plane notification mechanism, not a production event bus. Ten-receiver acknowledgments prove controlled CI receipt only; they do not authorize production dispatch, database writes, deployment or runtime side effects.

## Current behavior

- Actions Rank appends metadata-only event JSON files to the isolated `testagram-mesh-events` branch.
- Ten repository-local adapters poll on a schedule and write only their own acknowledgment branch.
- Reconciliation reads the event ledger and all ten receipt branches and validates event ID, canonical SHA-256 digest, source commit, correlation ID, repository identity and receipt schema.
- Delivery is eventual. GitHub scheduled workflows can be delayed; no real-time SLA or bounded dispatch worker is claimed.
- Event payloads must never contain credentials, OAuth grants, private user data, private posts, raw behavioral histories or media bytes.
- A missing repository, missing receipt, malformed receipt, conflicting digest or fetch failure is not success.

## Retention policy (fail closed)

1. **No automatic event deletion or branch pruning is permitted.** The publisher ledger is append-only; existing event files remain immutable.
2. An event is eligible for archival only after a reconciliation report proves all ten accepted receipts for the exact event ID and digest, with zero missing nodes, zero conflicts and zero repository fetch failures.
3. Archival must preserve the original event bytes, canonical digest, source commit, all ten acknowledgment documents, reconciliation report, workflow run ID and verifier/contract SHAs.
4. The archive must be independently retrievable and integrity-checked against the original digest before any future compaction is considered.
5. No event or receipt may be removed merely because it is old, already acknowledged, or present in a workflow artifact. GitHub Actions artifacts have finite retention and are not the sole durable archive.
6. Until an independently retrievable archive mechanism and restore/integrity test exist, retain the complete ledger and all receipt branches and keep general event publishing disabled.

## Activation gates

Production transport may be considered only after all of the following are separately reviewed and evidenced:

- A versioned retention/archive implementation with idempotent archival, immutable evidence, integrity verification, restore test and documented recovery procedure.
- Automated tests for incomplete events, rejected receipts, duplicate receipts, conflicting digests, inaccessible repositories, archive corruption and interrupted archival.
- A security review of publisher/receiver permissions, branch protection, payload allow-lists and workflow injection boundaries.
- A bounded delivery/retry policy with visible pending/blocked/fail states and operational alerting.
- Explicit owner approval of a separate activation change.
- Proof that the transport cannot deploy production, mutate Main D1, alter Blogger content or bypass Main authorization.

## Current acceptance

Two controlled events have previously reconciled with ten of ten accepted receipts, zero missing nodes and zero conflicts. This remains CI-only evidence. The current ledger has no accepted permanent archive/restore mechanism; therefore the retention gate is **not passed**, and production event transport must remain disabled.

The authoritative source lock and fusion mesh both contain exactly ten platform repositories. Federated Content is the tenth protocol-processing organ. Data Centre is auxiliary read-only conformance support outside the ten; it is not a mesh node or receiver.
