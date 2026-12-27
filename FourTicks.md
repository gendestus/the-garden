# G003-G · The Four-Tick Mystery

[The Restless Orchard](artifacts/G003-F/field-note-20.md) found a short-lived increase in meals after one message. Almost all of the net increase went to the two participants. We now ask whether they earned food at the same site on the same decision, and how much the listener's first movement matters.

## Fresh encounters

Reuse the frozen G003-B joint controllers at update 2,048 and [G003-F sampling](Restless.md) on fresh split 141. Each of 3405, 3403 and mixed 3503 has 512 candidate islands. Start searching at a uniformly drawn decision from 32 to 256. Through decision 384, take the first eligible tick and randomly choose one eligible receiver. Require both participants alive and a routed 6 from 3405 or 8 from 3403. Mixed encounters require a foreign delivery. Alternate mixed slot order. Record islands without an encounter and exclude them from paired means.

Relative tick zero is transmission. Decisions −8 through zero are shared history. The mark reaches the listener at decision +1. Follow each branch through +32. Use identical controller memory, positions, energy, food and random stream state at the fork. All later communication is live and foreign messages after the focal delivery remain untranslated.

## The first action

| Condition | Focal inbox | Action intervention at +1 |
|---|---|---|
| Target | Native mark or single 6 ↔ 8 translation | None |
| Silent | Empty | None |
| Restore | Empty | Request the target branch's movement if it requested one |
| Block | Target | Replace a target movement request with stay |
| Random | Target | Average four worlds requesting north, south, west and east if target requested movement |
| Raw | Untranslated foreign mark, mixed only | None |

All overrides apply to the receiver alone. When target requests stay or eat, restore follows silent and block and the four directions follow target. Mark production and memory updates use the assigned inbox before the movement override. Wall and collision rules still apply. The randomized condition averages directions within island before inference. The four directions are not additional independent samples.

The main contrasts are target minus silent in native populations and target minus raw for translation. Target minus silent in mixed populations is also reported. Restore minus silent measures the effect of replaying the request under suppression. Target minus restore captures remaining differences. Target minus block and target minus random test whether initiating a step and choosing its direction matter. These interventions test the first request only. They cannot establish general necessity or sufficiency of movement.

## Scoring

- A shared harvest requires both participants to win at the same site on the same tick. A triple has another winner. Joined means a third winner started the observation window outside that site's zone. This cannot establish deliberate recruitment.
- Separate counts simultaneous meals at different sites. Disjoint requires both to have eaten during the window with no common winning site. An exchange records reversed starting coordinates at the end of a tick while both were alive at its start. It can persist across ticks.
- Replaced versus silent counts bystanders who won in silence and lost a slot where a pair member became a new winner at that same site. Score only sites harvested in both windows. The reverse column interchanges the worlds. The 32-tick cooldown permits at most one harvest per site per window. These are roster changes, not proof of physical eviction.
- Distance uses post-action Manhattan separation for pairs alive at decision start. Movement is realized. A failed attempt lacks quorum. Sent flags indicate nonzero marks. Pair delivery means at least one participant transmitted directly to the other for the next decision. Timeline means include inactive slots as zeros except distance.
- At four and 32 decisions count shared events, disjoint outcomes, pair and island meals. Other meals are island minus pair meals. Two times the paired shared-event difference is the contribution of simultaneous shared meals to the pair difference. Other pair meals may offset it.

Report paired island means and two-sided 95% t intervals, unadjusted across comparisons. Blank intervals indicate insufficient observations or zero sample variance. These are exploratory estimates conditional on the two selected policies and sampled encounters. A lack of detectable difference does not establish equivalence.

## Publication and replay

Follow the [README](README.md). Cache complete blocks of 16 islands locally, including full frames. Keep those caches outside the published bundle. Development checks used unrelated splits.

Seven files are published. Events records the candidate islands, absolute response decision, participants, and target action (0 stay, 1–4 north, south, west, east, 5 harvest). Windows stores island outcomes for each actual arm including the four directions. Timeline stores group means per tick, including the within-island random average. Estimates gives the contrasts. Manifest records provenance. Field Note 21 and casebook.html are the narrative and synchronized replay.

Download the casebook and open it offline. Both cameras follow the same pair. S and R indicate sender and receiver. Site numbers show required headcount. The detail panel identifies winning sites by zero-based index. In each group show the first eligible encounter, then the first remaining example of each available gain, loss or tie in shared harvests through tick four against silence. Selection favors visual comparisons. Use all eligible islands for inference.
