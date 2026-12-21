# Testagram eight-repository integration role

Actions Rank is GitHub Actions automation, cross-repository CI and offline evaluation—not a production service.

The eight repositories are Main (`blogger-and-GitHub-`), Flutter (`testagram-flutter-client-`), API contracts (`testagram-api`), Actions Rank (this repository), Federation (`federation`), CDN compatibility (`cdn-`), ranking research (`the-algorithm`) and Community Notes (`communitynotes`).

Main alone serves product APIs, owns identity and D1, authorizes feed candidates, applies privacy/safety rules and renders the live ranking decision. Algorithm components are evaluated offline and may only be promoted into Main after deterministic tests, bounded resource review and fallback verification. Actions Rank may run scheduled/manual workflows but must never require a VPS or persistent self-hosted runner.

Evaluation fixtures must be synthetic or explicitly public and privacy-minimized. Never export member private feed history, account IDs, email, OAuth tokens, private posts, report details or raw behavioral histories. Workflow failure must not interrupt feeds, login, publishing or messaging. Use immutable SHAs for every cross-repository checkout.

Community Notes evaluation must test contributor diversity, helpfulness, consensus stability, brigading resistance, reversals and appeals. No metric may be presented as production truth without measured evidence.
