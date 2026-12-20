# Capacity and social quality evaluation

Actions Rank is an asynchronous evaluation and CI repository, never a live feed API or production ranking runtime.

## Capacity benchmark inputs
Use synthetic, privacy-safe datasets at increasing sizes (100k, 1m and 10m synthetic members/posts) and graph shapes (ordinary creator, hot creator, sparse and dense follow graph). Measure ranking candidate count, runtime, memory, duplicate suppression and creator/topic diversity. Do not include real member IDs, private feed history, post text, OAuth data or production database credentials.

## Social quality invariants
- Relevance, freshness, creator discovery, conversation quality and media quality are evaluated together.
- Raw likes, follower counts and viral spikes are not quality definitions.
- Following is newest-first after eligibility filtering; Latest is chronological.
- For You balances creator/topic diversity without fixed provider ratios or excluding eligible inventory.
- Provider identity is attribution, not a hidden score boost.
- Blocks, mutes, not-interested, deleted, private and moderated content are excluded before ranking.
- X-style replies/quotes/reposts, Q&A answer quality, communities/events and federated posts enter the same safety and quality evaluation only through Main's approved candidate contract.

## Operational rule
Benchmarks must be reproducible and report hardware/runner, dataset size, candidate count, warm/cold state, p50/p95/p99 and memory. A green synthetic ranking benchmark does not prove Main API capacity or live user experience.
