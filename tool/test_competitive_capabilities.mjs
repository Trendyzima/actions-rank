import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const contract = JSON.parse(read("../integration-contract.json"));
const runtime = path => read("../testagram-source/" + path);
const federation = path => read("../federation-source/" + path);

assert.equal(contract.contract_version, 71);
assert.equal(contract.federation_commit, "d126c1cbdbe16b1e0d2d82ebe53f4bd06e8e507d");
for (const path of ["src/advanced-search.ts", "tool/test_advanced_search.mjs", "tool/test_federation_hashtags.mjs"]) assert.ok(contract.required_runtime_files.includes(path), "contract must require " + path);
const search = runtime("src/advanced-search.ts");
for (const operator of ["from", "to", "topic", "since", "until", "media", "video", "image", "link", "source"]) assert.ok(search.includes(operator), "advanced search engine missing " + operator);
const explore = runtime("src/explore-studio.tsx");
assert.ok(explore.includes("matchesAdvancedSearch(search"));
assert.ok(explore.includes("parseAdvancedSearchQuery(query)"));
assert.ok(explore.includes("Filters apply to the loaded discovery window"));
const worker = runtime("worker/federation.ts");
assert.ok(worker.includes("hashtags:"));
assert.ok(worker.includes("post.labels"));
assert.ok(worker.includes("rawContent.matchAll"));
const packageManifest = JSON.parse(runtime("package.json"));
assert.ok(packageManifest.dependencies["@testagram/federation"].includes(contract.federation_commit));
const mainCi = runtime(".github/workflows/testagram-ci.yml");
for (const step of ["npm run test:advanced-search", "npm run test:explore-studio", "node --test tool/test_federation_hashtags.mjs"]) assert.ok(mainCi.includes(step), "Testagram CI missing " + step);
const protocol = federation("src/index.js");
for (const symbol of ["normalizeHashtags", "validateActivityPubTags", 'type: "Hashtag"']) assert.ok(protocol.includes(symbol), "Federation protocol missing " + symbol);
for (const token of ["normalizeHashtags", "validateActivityPubTags"]) assert.ok(contract.required_federation_protocol_tokens.includes(token));
console.log("Competitive feature integration contract passed: X-style advanced search and Mastodon hashtag protocol are pinned across all three repositories.");
