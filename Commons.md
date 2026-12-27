# G003 · The First Commons

A berry feeds one inhabitant. A tree feeds two, provided they harvest together. Can individual survival pressure produce more successful joint action? Do messages help?

## The orchard

Sixteen inhabitants start in the central 18 × 18 area of a 32 × 32 island. Thirty-six sites form a six-by-six grid with three cells between centers. Randomly permute twelve of each kind per island. Everyone starts with 64 energy, spends one per tick and can store up to 100. An episode lasts at most 512 ticks.

| Site | Required harvesters | Energy per winner |
|---|---:|---:|
| Berry | 1 | 24 |
| Fruit tree | 2 | 48 |
| Large harvest | 3 | 72 |

A living inhabitant can choose the ordinary eat action on the site or one cardinal step away. All required participants must choose it on the same tick. Each zone belongs to a single site. If too many try, the island's random priority picks exactly the required number. A successful harvest starts a 32-tick cooldown. Failed attempts leave food available. A tree counts once regardless of how many mouths it feeds.

The G002 controller sees ripe food, bodies and walls in a five-by-five crop. The eat-here bit now covers the whole harvest zone. Food type and required headcount are hidden. This tests a general response to nearby food and company. Free local speech uses the existing eight unlabeled marks. Only individual lifetime enters the learning update. All occupants share a controller within a training run.

## Matched worlds

Each seed starts two controllers at identical weights. Both train for 128 updates of eight islands with matched maps and random streams. In the independent control every site requires just one participant and pays that winner the same per-person amount. This changes aggregate supply and ease of access. It provides a baseline for coincident action by trained foragers, not an exact chance model.

Freeze both controllers. Evaluate on the same 32 fresh joint-rule islands per seed across six conditions.

- **joint** uses the intact joint-trained policy.
- **independent** transfers the independent-trained policy.
- **initial** uses the shared starting weights.
- **cut** prevents delivery while preserving free speech decisions.
- **shuffle** permutes symbols among speakers within each island and tick. A lone speaker cannot be shuffled. Check altered delivery counts.
- **blind** cuts delivery and hides bodies while keeping collisions.

All reported contrasts subtract the named control from joint. Higher joint harvest counts could reflect increased persistence or clustering. A response to cut messages could reflect a distribution shift. Neither comparison establishes intentional coordination or symbolic meaning.

## Analysis locked before the pilot

1. Primary prediction — at least one additional successful joint harvest per island over the first 63 actions versus independent training. Everyone survives this window. Count tree and large events together. We chose one whole event as a practical gain during the common survival window.
2. Conditional prediction — at least five additional lifetime ticks per starting inhabitant with intact messages versus cut. This is about 1% of the episode horizon.
3. All other comparisons are exploratory. Full-episode tree and large counts include survival opportunities. Attempts count eligible actor actions, failed quorum counts unsuccessful actor actions due to insufficient participants, and meals count winners.

Average paired island differences within seed. Use a two-sided paired t-test across independent training seed pairs with 95% t intervals. The first prediction requires p below .05 and the observed mean at least the threshold. Only then test the second by the same rule. This fixed sequence controls familywise error for the two zero-effect tests. Crossing the threshold with a point estimate does not establish a lower confidence bound at that threshold. Zero estimated variance is inconclusive. Report all estimates and unadjusted exploratory p-values even when the gate closes.

### Sample plan

Use seeds 3101–3108 only for the exploratory pilot. Estimate the primary paired SD and use its one-sided 80% upper chi-square bound in a two-sided noncentral t power calculation. The normal approximation for seed differences is a planning assumption. Select the smallest count from 24 through 128 with at least 80% power to reject zero at the one-event effect. This does not guarantee 80% probability of clearing the additional magnitude rule or power for communication.

If variance is zero or the budget is insufficient, stop and document a new plan. Otherwise use consecutive fresh seeds starting at 3201. Keep the design fixed regardless of pilot direction. Do not pool pilot and confirmation or stop on interim results. Changes to the design require a fresh pilot and updated prediction before confirmation.

## Reproduction

Use the [README](README.md) commands in the same environment for both stages. Each stage publishes eight files including the plan, code and runtime manifest, training history, final policies, individual island outcomes, paired seed differences, estimates and a field note. The confirmation collector checks the pilot manifest and recomputes the plan from its seed differences. Local training checkpoints resume every 16 updates. The software smoke test uses unrelated seeds and reduced budgets.
