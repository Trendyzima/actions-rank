import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(process.argv[2] || "/tmp/testagram-six");
const read = (repo, file) => fs.readFileSync(path.join(root, repo, file), "utf8");
const main = read("blogger-and-GitHub-", "worker/index.ts");
const schema = read("blogger-and-GitHub-", "worker/schema.sql");
const migration = read("blogger-and-GitHub-", "worker/migrations/20261218_mobile_blogger_oauth_transactions.sql");
const web = read("blogger-and-GitHub-", "src/main.tsx");
const flutter = read("testagram-flutter-client-", "lib/features/main_blogger/main_blogger_shell.dart");
const flutterApi = read("testagram-flutter-client-", "lib/core/main_blogger_api.dart");
const api = read("testagram-api", "contracts/openapi/testagram-v1.yaml");
const apiDoc = read("testagram-api", "docs/SIX_REPOSITORY_INTEGRATION.md");
const actions = JSON.parse(read("actions-rank", "integration-contract.json"));
const federation = read("federation", "docs/SIX_REPOSITORY_INTEGRATION.md");
const cdn = read("cdn-", "docs/SIX_REPOSITORY_INTEGRATION.md");

for (const [label, source, patterns] of [
  ["Main Worker", main, [
    '"/api/mobile/blogger/authorization/start"',
    "mobile_blogger_oauth_transactions",
    "notifyBloggerOnboarding",
    "auto_connect_pending",
    "https://www.googleapis.com/auth/blogger",
    "testagram://oauth/callback?flow=blogger",
    "listAllBloggerBlogs",
    "persistConnectedBloggerBlogs",
  ]],
  ["Main D1 schema", schema, ["mobile_blogger_oauth_transactions", "encrypted_code_verifier"]],
  ["Main migration", migration, ["mobile_blogger_oauth_transactions", "expires_at"]],
  ["Web client", web, ["blogger_onboarding", "blogger_setup_required", "setAccountOpen(true)"]],
  ["Flutter client", flutter, [
    "startMobileBloggerAuthorization",
    "auto_connect_pending",
    "_handleBloggerCallback",
    "flow'] != 'blogger'",
    "didChangeAppLifecycleState",
    "blogger_setup_required",
    "_openBloggerOnboardingNotification",
  ]],
  ["Flutter Main API adapter", flutterApi, ["/api/mobile/blogger/authorization/start"]],
  ["API OpenAPI", api, ["/api/mobile/blogger/authorization/start", "testagramMobileBearer", "authorizationUrl"]],
  ["API architecture contract", apiDoc, ["Automatic Blogger onboarding contract", "auto_connect_pending"]],
  ["Federation boundary", federation, ["does not participate", "Google/Blogger credentials"]],
  ["CDN boundary", cdn, ["not involved", "OAuth"]],
]) {
  for (const pattern of patterns) {
    assert.ok(source.includes(pattern), `${label} is missing required onboarding contract: ${pattern}`);
  }
}

assert.equal(actions.blogger_onboarding.authority, "Trendyzima/blogger-and-GitHub-");
assert.equal(actions.blogger_onboarding.mobile_authorization_start, undefined);
assert.ok(actions.blogger_onboarding.mobile.includes("Main bearer-protected mobile Blogger authorization start"));
assert.ok(actions.blogger_onboarding.provider_credentials.includes("never sent to Flutter"));
assert.ok(!flutter.includes("googleapis.com/auth/blogger"), "Flutter must never request Blogger provider scopes directly");
assert.ok(!flutter.includes("refresh_token\":tok"), "Flutter must never receive provider refresh tokens");
console.log("PASS: automatic Blogger onboarding is aligned across all six repositories.");
