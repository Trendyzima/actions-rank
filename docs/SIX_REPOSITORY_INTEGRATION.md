# Six-repository Actions Rank boundary

This repository is GitHub Actions orchestration and contract validation only. The owner-directed six-repository scope is Main, Flutter, API contracts, Actions Rank, Federation and CDN compatibility tooling.

Main (`blogger-and-GitHub-`) is the sole production runtime, public API, identity/authorization authority, D1 owner and media upload coordinator. Blogger is the canonical binary host for public member media. Each member uses their own authorized Blogger blog.

Actions Rank must:
- Check out each repository at immutable commit SHAs recorded in the integration registry.
- Validate Main's single shared media coordinator is used by every public upload surface.
- Validate Flutter uses only Main's contracted public API and never calls a competing backend or upload/storage service.
- Validate API OpenAPI matches actual Main Worker routes and media DTOs.
- Validate Federation consumes only verified public Blogger media references and never copies binaries.
- Validate CDN repository is non-deployed compatibility tooling and cannot become an origin, proxy, object store or upload service.
- Run image validation/Mail2Blogger reconciliation tests, Blogger-native video draft/sync/player tests, idempotency and failure-recovery tests, D1 metadata-only assertions, and private-media fail-closed tests.
- Never access production secrets or D1 directly, publish content, or act as a runtime.

Legacy contracts describing a separate Go Backend, Data Centre, object storage, CDN byte proxy or VPS are superseded for this six-repository workstream. Do not silently deploy or restore them.
