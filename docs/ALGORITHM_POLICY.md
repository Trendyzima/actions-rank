# Testagram feed algorithm policy

## Product objective

Testagram's primary discovery experience is one continuously mixed social stream. Text updates, image posts, native video posts, replies and other eligible public social objects compete in the same recommendation inventory. A post's media type or publishing provider is attribution/context, not a reason to hide it behind a separate lane.

"Mix indiscriminately" means **do not partition the main feed by content type or impose arbitrary provider ratios**. It does not mean ignore relevance, user controls, safety, privacy, rights or content eligibility.

## Ranking responsibilities

- The authoritative Main Worker owns live per-member feed ordering and all access-control decisions.
- The shared deterministic ranker scores eligible candidates using freshness, explicit follows, followed topics, meaningful reading/watch signals, modest real engagement, conversation quality and bounded discovery signals.
- Creator and topic diversity prevent a small number of accounts or subjects from monopolizing the lead.
- Exposure cooldown and fresh-inventory handling reduce repetitive recommendations.
- Canonical and near-duplicate suppression reduce repeated copies without collapsing independent reporting.
- Provider identity is retained for attribution and diagnostics, but must not create a fixed Blogger/Fediverse/other-provider quota in the general For You feed or video discovery.
- Latest remains chronological. Following remains chronological and relationship-scoped.
- Specialized surfaces may filter by a member's explicit choice (for example, a video-only view); the primary Home/For You stream must not silently become a category silo.

## AI's role

Gemini is a semantic assistant to the ranker, not the ranker itself.

1. It may annotate bounded public post metadata with concise subject/topic labels.
2. Annotations are validated, cached and treated as weak evidence.
3. AI subject affinity may reinforce a member's explicitly followed or meaningfully engaged topics; it must not invent a private profile or infer sensitive traits.
4. Gemini must not choose final feed order, override follows/mutes/blocks/privacy/safety, fabricate engagement, or publish content.
5. If AI is unavailable, invalid or rate-limited, deterministic ranking continues without delaying feed rendering.

## Privacy and automation boundary

- Public content metadata only is sent for semantic annotation.
- No private posts, DMs, member IDs, OAuth tokens, GPS, personal feed history or engagement histories are sent to Gemini for shared annotation.
- The Main Worker may send Actions Rank a bounded aggregate signal (counts, timestamp, fixed source/type and model alias) after an annotation batch.
- Actions Rank GitHub Actions performs scheduled, manual and AI-triggered quality evaluation. It does not access production databases or member feeds and is never on the per-request feed path.
- No VPS, always-on ranking service or duplicate production runtime is introduced.

## Evaluation gates

Every algorithm change should be evaluated against:
- mixed text/image/video inventory in one candidate pool;
- provider neutrality (no fixed ratio or provider preference);
- chronological Latest and Following behavior;
- creator/topic diversity and exposure fatigue;
- freshness, followed-topic relevance and meaningful engagement;
- negative feedback, mutes, blocks, privacy and duplicate suppression;
- deterministic fallback when Gemini is unavailable;
- privacy-minimized AI-to-Actions-Rank dispatch.

A passing benchmark demonstrates the tested contract only; production behavior still requires the authoritative Main CI and live acceptance where relevant.
