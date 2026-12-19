import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const source = resolve(process.cwd(), "testagram-source/src/social-feed-ranking.ts");
const { rankSocialFeed } = await import(pathToFileURL(source).href);
const rankingSource = readFileSync(source, "utf8");
const now = Date.parse("2026-12-08T12:00:00.000Z");
const published = new Date(now - 2 * 60 * 60 * 1000).toISOString();

const candidates = Array.from({ length: 36 }, (_, index) => {
  const author = Math.floor(index / 3);
  const topic = Math.floor(author / 3);
  return {
    id: "post-" + index,
    title: "Public discovery item " + index,
    labels: ["Topic " + topic],
    published,
    authorKey: "https://creator-" + author + ".example/profile",
    sourceKey: author < 6 ? "blogger" : "federation",
  };
});
const diversified = rankSocialFeed(candidates, { now, maxPerAuthor: 2, maxPerTopic: 4 });
assert.equal(diversified.length, candidates.length, "provider identity must not cause eligible posts to be dropped");

// One unified discovery pool should retain text, image and video posts together.
const mixedMediaInventory = Array.from({ length: 24 }, (_, index) => ({
  id: "mixed-media-" + index,
  title: "Independent community update " + index,
  labels: ["Mixed topic " + index],
  published,
  authorKey: "mixed-creator-" + index,
  sourceKey: index % 2 ? "blogger" : "federation",
  mediaType: ["text", "image", "video"][index % 3],
}));
const mixedMediaRanked = rankSocialFeed(mixedMediaInventory, { now, maxPerAuthor: 2, maxPerTopic: 4 });
assert.equal(mixedMediaRanked.length, 24, "the unified ranker retains every eligible content type");
const mixedMediaLead = new Set(mixedMediaRanked.slice(0, 12).map(item => item.mediaType));
assert.deepEqual([...mixedMediaLead].sort(), ["image", "text", "video"], "text, image and video compete in one mixed discovery stream");

const providerNeutralInventory = [
  ...Array.from({ length: 10 }, (_, index) => ({
    id: "relevant-blogger-" + index,
    title: "Followed topic update " + index,
    labels: ["Followed topic " + index],
    published,
    authorKey: "blogger-creator-" + index,
    sourceKey: "blogger",
  })),
  {
    id: "unrelated-federated",
    title: "An unrelated public conversation",
    labels: ["Unrelated"],
    published,
    authorKey: "federated-creator",
    sourceKey: "federation",
  },
];
const providerNeutralRanked = rankSocialFeed(providerNeutralInventory, {
  now,
  followedTopics: Array.from({ length: 10 }, (_, index) => "Followed topic " + index),
});
assert.equal(providerNeutralRanked.length, 11, "provider-neutral ranking preserves all eligible inventory");
assert.equal(providerNeutralRanked.filter(item => item.sourceKey === "blogger").length, 10, "relevance may produce an asymmetric provider mix without a quota");
assert.equal(providerNeutralRanked[0].sourceKey, "blogger", "explicit topic relevance can outweigh source identity");

const lead = diversified.slice(0, 10);
const authorCounts = new Map();
const topicCounts = new Map();
const sourceCounts = new Map();
for (const item of lead) {
  authorCounts.set(item.authorKey, (authorCounts.get(item.authorKey) || 0) + 1);
  const topic = item.labels[0];
  topicCounts.set(topic, (topicCounts.get(topic) || 0) + 1);
  sourceCounts.set(item.sourceKey, (sourceCounts.get(item.sourceKey) || 0) + 1);
}
assert.equal(lead.length, 10, "benchmark must produce a full ten-item lead");
assert.ok([...authorCounts.values()].every(count => count <= 2), "no creator dominates the ten-item lead");
assert.ok([...topicCounts.values()].every(count => count <= 4), "no topic dominates the ten-item lead");
assert.ok(authorCounts.size >= 5, "top ten should contain at least five distinct creators");
assert.ok(topicCounts.size >= 3, "top ten should contain at least three distinct topics");

const fatigue = rankSocialFeed([
  { id: "seen", title: "Same topic", labels: ["Technology"], published, authorKey: "creator-a" },
  { id: "fresh", title: "Same topic", labels: ["Technology"], published, authorKey: "creator-a" },
], { now, recentlySeenIds: ["seen"] });
assert.equal(fatigue[0].id, "fresh", "a recent impression is downweighted against an equivalent unseen post");


const freshInventory = Array.from({ length: 8 }, (_, index) => ({
  id: "fresh-" + index,
  title: "New discovery " + index,
  labels: ["New topic " + index],
  authorKey: "fresh-author-" + index,
  sourceKey: index % 2 ? "federation" : "blogger",
  published,
}));
const repeatCooldown = rankSocialFeed([
  { id: "seen-favourite", title: "Previously viewed favourite", labels: ["Technology"], authorKey: "favourite-creator", sourceKey: "blogger", published },
  ...freshInventory,
], { now, recentlySeenIds: ["seen-favourite"], followedAuthors: ["favourite-creator"], followedTopics: ["Technology"] });
assert.ok(repeatCooldown.slice(0, 8).every(item => item.id !== "seen-favourite"), "eight fresh candidates outrank a strong previously seen favourite");
assert.equal(repeatCooldown[8].id, "seen-favourite", "previously seen content remains available after fresh inventory is exhausted");

const muted = rankSocialFeed([
  { id: "title-muted", title: "Artificial Intelligence in public services", labels: [], published },
  { id: "semantic-muted", title: "A public update", labels: [], aiTopics: ["Artificial Intelligence"], published },
  { id: "allowed", title: "A party in the city", labels: [], published },
], { now, mutedTopics: ["artificial intelligence", "art"] });
assert.deepEqual(muted.map(item => item.id), ["allowed"], "title and AI semantic mutes apply on whole topic boundaries");

const followed = rankSocialFeed([
  { id: "unrelated", title: "General update", labels: ["Music"], published },
  { id: "followed", title: "Farming insight", labels: ["Agriculture"], published: new Date(now - 20 * 60 * 60 * 1000).toISOString() },
], { now, followedTopics: ["Agriculture"] });
assert.equal(followed[0].id, "followed", "explicitly followed topics retain a meaningful relevance boost");

console.log(JSON.stringify({
  benchmark: "Testagram For You quality",
  mixedMediaTypes: [...mixedMediaLead].sort(),
  mixedMediaInventory: mixedMediaRanked.length,
  providerNeutralInventory: providerNeutralRanked.length,
  providerNeutralLead: providerNeutralRanked.slice(0, 10).reduce((counts, item) => ({ ...counts, [item.sourceKey]: (counts[item.sourceKey] || 0) + 1 }), {}),
  leadItems: lead.length,
  distinctCreators: authorCounts.size,
  distinctTopics: topicCounts.size,
  distinctSources: sourceCounts.size,
  maxCreatorExposure: Math.max(...authorCounts.values()),
  maxTopicExposure: Math.max(...topicCounts.values()),
  recentlySeenPostDownranked: fatigue[0].id === "fresh",
  freshInventoryCooldown: repeatCooldown.slice(0, 8).every(item => item.id !== "seen-favourite"),
  mutedTitleAndSemanticTopicsExcluded: muted.length === 1,
  followedTopicRankedFirst: followed[0].id === "followed",
}, null, 2));

if (/deduplicateNearDuplicates/.test(rankingSource) && /canonicalUrl/.test(rankingSource)) {
const duplicateInventory = [
  { id: "canonical-a", title: "A detailed canonical post", labels: ["Technology"], sourceKey: "blogger", canonicalUrl: "https://www.testagram.site/posts/1?utm_campaign=home", authorKey: "creator-a", published },
  { id: "canonical-b", title: "A different title from a duplicate delivery", labels: ["Technology"], sourceKey: "federation", canonicalUrl: "https://www.testagram.site/posts/1", authorKey: "creator-b", published },
  { id: "rewrite-a", title: "Kenyan creators are building a stronger digital economy with local technology", labels: ["Kenya", "Technology"], authorKey: "creator-c", published },
  { id: "rewrite-b", title: "Kenyan creators are building a stronger digital economy with local technology today", labels: ["Kenya", "Technology"], authorKey: "creator-c", published },
  { id: "independent", title: "Kenyan farmers are using mobile tools to improve crop yields across counties", labels: ["Kenya", "Agriculture"], authorKey: "creator-d", published },
  { id: "greeting-a", title: "Good morning", labels: [], authorKey: "creator-e", published },
  { id: "greeting-b", title: "Good morning", labels: [], authorKey: "creator-f", published },
];
const deduped = rankSocialFeed(duplicateInventory, { now });
assert.equal(deduped.filter(item => item.id === "canonical-a" || item.id === "canonical-b").length, 1, "canonical URLs are normalized before duplicate filtering");
assert.equal(deduped.filter(item => item.id === "rewrite-a" || item.id === "rewrite-b").length, 1, "near-identical posts by one creator are collapsed");
assert.ok(deduped.some(item => item.id === "independent"), "independent local reporting remains eligible");
assert.equal(deduped.filter(item => item.title === "Good morning").length, 2, "short generic titles are preserved");
assert.equal(rankSocialFeed(duplicateInventory.slice(2), { now, deduplicateNearDuplicates: false }).length, 5, "custom-feed callers can opt out of near-duplicate suppression");


  const crossSourceCopies = [
    { id: "blogger-copy", title: "Community volunteers organize a nationwide digital skills programme for young creators", labels: ["Community", "Technology"], sourceKey: "blogger", authorKey: "creator-x", published },
    { id: "fediverse-copy", title: "Community volunteers organize a nationwide digital skills programme for young creators", labels: ["Community", "Technology"], sourceKey: "federation", authorKey: "creator-y", published },
  ];
  assert.equal(rankSocialFeed(crossSourceCopies, { now }).length, 1, "strong cross-source copies collapse only when topics also agree");
  assert.equal(rankSocialFeed(crossSourceCopies, { now, deduplicateNearDuplicates: false }).length, 2, "custom feeds can opt out of near-duplicate suppression");

} else {
  console.log("Duplicate-suppression benchmark is waiting for the authoritative Testagram runtime upgrade.");
}


// Severe source imbalance must not trigger a compensating provider quota.
// Provider identity is attribution, never a minimum/maximum exposure target.
const sourceSkew = [
  ...Array.from({ length: 18 }, (_, index) => ({
    id: "source-skew-blogger-" + index,
    title: "Relevant community insight " + index,
    labels: ["Relevant subject " + index],
    published,
    authorKey: "source-skew-creator-" + index,
    sourceKey: "blogger",
  })),
  {
    id: "source-skew-federation",
    title: "Unrelated remote item",
    labels: ["Unrelated"],
    published,
    authorKey: "source-skew-remote",
    sourceKey: "federation",
  },
];
const sourceSkewRanked = rankSocialFeed(sourceSkew, {
  now,
  followedTopics: Array.from({ length: 18 }, (_, index) => "Relevant subject " + index),
});
assert.equal(sourceSkewRanked.length, 19, "all eligible providers remain in the candidate inventory");
assert.equal(sourceSkewRanked[0].sourceKey, "blogger", "relevant content wins even when it creates an asymmetric provider mix");
assert.equal(sourceSkewRanked.filter(item => item.sourceKey === "federation").length, 1, "the ranker does not manufacture a minimum remote-provider quota");

// A prolific creator cannot occupy the visible lead while independent creators
// are available; deferred posts remain eligible further down the timeline.
const creatorSkew = [
  ...Array.from({ length: 12 }, (_, index) => ({
    id: "prolific-" + index,
    title: "Prolific creator update " + index,
    labels: ["Creator updates"],
    published,
    authorKey: "one-prolific-creator",
    sourceKey: "blogger",
  })),
  ...Array.from({ length: 8 }, (_, index) => ({
    id: "independent-" + index,
    title: "Independent creator insight " + index,
    labels: ["Independent subject " + index],
    published,
    authorKey: "independent-creator-" + index,
    sourceKey: index % 2 ? "blogger" : "federation",
  })),
];
const creatorSkewRanked = rankSocialFeed(creatorSkew, { now, maxPerAuthor: 2, maxPerTopic: 4 });
const creatorLead = creatorSkewRanked.slice(0, 10);
assert.ok(creatorLead.filter(item => item.authorKey === "one-prolific-creator").length <= 2, "creator diversity protects the visible lead");
assert.ok(creatorLead.filter(item => item.authorKey !== "one-prolific-creator").length >= 8, "independent creators receive discovery opportunities");
assert.equal(creatorSkewRanked.length, creatorSkew.length, "diversity defers eligible posts rather than deleting them");

console.log(JSON.stringify({
  sourceSkewInventory: sourceSkewRanked.length,
  sourceSkewLead: sourceSkewRanked.slice(0, 5).map(item => item.sourceKey),
  creatorSkewLeadCreators: new Set(creatorLead.map(item => item.authorKey)).size,
  creatorSkewDeferredInventoryPreserved: creatorSkewRanked.length === creatorSkew.length,
}, null, 2));
