# Actions Rank — Testagram integration contract

**Status: fused into Testagram's authoritative repository.**

Actions Rank is the automation and discovery initiative for Testagram. Its production implementation is maintained in the authoritative application repository:

**[Trendyzima/blogger-and-GitHub-](https://github.com/Trendyzima/blogger-and-GitHub-)**

The integration was introduced in [PR #8](https://github.com/Trendyzima/blogger-and-GitHub-/pull/8). The latest implementation work is tracked in the main repository; this repository is deliberately not a second runtime.

## What runs where

| Capability | Authoritative implementation |
|---|---|
| Scheduled editorial publishing | GitHub Actions in the main Testagram repository, reusing Blogger OAuth |
| Publishing safety and idempotency | Editorial JSON library and Git-versioned ledger in the main repository |
| Hashtag suggestions | Existing frontend, computed from posts already loaded |
| Topic momentum | Existing frontend, recent-vs-baseline post-title signals |
| Personalized recommendations | Existing Testagram Worker ranking engine |
| Operational health and weekly report | GitHub Actions in the main repository |

## Non-negotiable boundaries

- No VPS or always-on automation server.
- No new Testagram API endpoints or external feed fetcher.
- No duplicate publishing workflow or duplicate production secrets in this repository.
- No direct D1, PostgreSQL, or private member-data access from Actions Rank.
- No synthetic likes, views, comments, follows, reposts, or member impersonation.
- Scheduled publication remains disabled until a human verifies the Testagram Editorial Blogger identity and explicitly enables both repository Actions variables.

## Machine-readable contract and guardrails

[`integration-contract.json`](integration-contract.json) defines the source repository, production domains, ownership, allowed companion capabilities and prohibited duplicate runtime. The `Actions Rank integration contract` workflow validates that contract on every pull request and push. It also rejects application, Worker, API, database and deployment runtime files in this repository.

## Contributor workflow

1. Implement runtime changes in [the authoritative Testagram repository](https://github.com/Trendyzima/blogger-and-GitHub-).
2. Run its automation tests and full CI.
3. Update this README only when the ownership contract or integration status changes.
4. Never configure this repository as a production deployment target for `testagram.site` or `www.testagram.site`.

This repository is intentionally a small architecture pointer. Keeping one source of truth prevents duplicate posts, divergent algorithms, and competing production deployments.
