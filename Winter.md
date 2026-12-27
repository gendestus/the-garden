# G002-B · The Long Winter

Read [the prediction](PREDICTIONS.md) and the [pilot mechanics](Island-Pilot.md). This exploratory follow-up asks whether an inhabitant benefits from social information, and whether the distribution of food matters more than its abundance. Winter is the title. There is no temperature or seasonal cycle.

## Design before the full run

We train 72 policies from scratch. Each of four paired seed blocks (2201–2204) crosses three food counts (6, 12, 36), two layouts (dispersed, clustered) and three energy prices per mark (0, 0.25, 1). Prices apply even with no audience. Everyone can speak. The three food counts are candidate levels of scarcity. Check survival, meals and extinction before interpreting them as such. Twelve sites need not be a biological optimum.

Within a seed and episode, all conditions start with the same inhabitants and action random streams. Dispersed sites use a uniform random ranking of unoccupied land. Clustered sites take the tiles nearest to three interior centers in distinct quadrants, using that same ranking to break ties. Centers sit in the middle eight cells of each quadrant along both axes. Sites are nested within a layout, so increasing food only adds sites. In dense clusters a broadcast may reach several competitors. In a sparse grove the nearest inhabitant may be far away. The geometry also changes search difficulty.

The pilot world, sensory encoder, fixed memory trace and individual survival objective are unchanged. All arms use intact delivery while training. Use 192 updates per policy, twice the pilot budget, with eight parallel islands per update. No early stopping or model selection. Evaluate final policies on 24 fresh matched islands per landscape. The PCG64 key convention is inherited from the pilot. Stream 20 ranks sites and selects centers. Stream 21 samples messages. The four training seeds are the replicate units. The other rows are repeated measurements.

## Comparisons

The outcome is live agent-ticks divided by 8,192. For each trained policy, evaluate all six landscapes with its training price held constant. On its native landscape, also replay with all delivery muted, mark identities shuffled as in the pilot, and neighbors hidden while keeping physical collisions. Transmission prices stay identical across interventions. Matched starting conditions do not prevent later paths diverging.

Use the signed normal-minus-muted effect as the primary measure of useful delivered information. Positive values mean higher survival with the original channel. Normal minus shuffled targets mark identity. Inspect the altered-delivery denominator because a lone speaker cannot be shuffled. Normal minus hidden tests visual occupancy information. Hiding observations may expose the learner to unfamiliar inputs. None of these tests establishes intent.

For each seed separately, average over prices and other balanced factors.

1. Compare the population standard deviation of the two layout means to that of the three abundance means for the hearing effect. A larger layout spread supports the placement prediction on these tested levels. Report clustered minus dispersed for direction. Small, inconsistent effects are weak evidence even if their ordering is repeatable.
2. Compare the hearing benefit at 12 sites to the mean of the 6- and 36-site benefits. Also inspect both extremes separately. A positive contrast alone cannot establish a peak. Repeat both comparisons for visibility as secondary analyses.
3. For repeated encounters, compare returns per 1,000 live decisions in clustered versus dispersed placement. Count an ordered observer-neighbor pair again only after at least one tick outside the visible crop. This includes brief crossings of its boundary.
4. For each evaluation landscape compare the locally trained policy with the mean of five policies trained elsewhere at that price and seed. This controls the test landscape when estimating home advantage. Inspect the full transfer matrix for asymmetry.

These comparisons describe this grid. They cannot establish how placement and abundance rank under arbitrary changes in their ranges. The study was designed after viewing the pilot.

## Behavioral probes

The normal home runs log the following diagnostics. No probe changes the original trajectory.

- A visible neighbor occupies another tile of the 5 × 5 crop. Classify an intended move by the change in minimum Manhattan distance to currently visible neighbors, keeping those neighbors stationary. Compare with the same policy, previous memory and action draw after hiding other bodies for this decision only. These are attempts before collision resolution. Shared food can also attract neighbors.
- For each decision with an inbox mark, clear that inbox only and recompute the physical action using the same random uniform. Count changes and accumulate total variation distance between the two action distributions. This measures immediate sensitivity. A reaction need not help.
- For each home island with any heard marks, use independent random priorities to sample one recipient-turn uniformly among the actual deliveries used for decisions. Replay from the beginning and remove just that delivery before the listener acts. Check that the mark was present. The original broadcast cost is unchanged. Record both actions, both recipient lifetimes, and the original minus replay total island ticks. All later consequences count. Each eligible island gets one sample, so this estimates an island-weighted effect, not the effect of a uniformly chosen message across all islands. Missing islands had no eligible deliveries. Check the number of nonzero changes before interpreting means.
- At emission time record whether any food is visible, including underfoot, and current energy. Predict each from speaking versus silence across all decisions, then separately from the specific mark among emissions. Fit category means on even-numbered islands and score odd ones, then reverse. Smooth with one observation at the training mean. Average the two held-out reductions in mean squared error relative to that mean. Positive values mean better prediction, in squared probability or squared energy units respectively. Empty cells mean insufficient data. The probe includes undelivered marks. Association with a sender's state does not show that a listener decoded it.

## Artifacts and recovery

| File | Contents |
|---|---|
| training.csv | 13,824 update rows. Counts are across eight islands. |
| islands.csv | 15,552 rows. Six normal test landscapes and three extra home interventions per policy and island. |
| effects.csv | 72 native survival fractions and paired effect sizes in percentage points. |
| behavior.csv | One row per trained policy. Counts or sums across the 24 native evaluation islands plus the four prediction gains. Divide changed_action and action_tv by hearing, and movement counts by visible. |
| signals.csv | Per native island and symbol counts, food-visible counts and energy sums. Mark 0 denotes silence. |
| messages.csv | Up to 1,728 individual delivery interventions. Subtract omitted_lifetime from original_lifetime for listener benefit in ticks. |
| policies.json | Frozen final weights indexed by seed, site count, layout and price. |
| summary.json | Configuration, source fingerprints and per-seed ecological contrasts. |
| winter.svg | Native survival chart. |
| field-note-11.md | Narrative draft. Check seed variation and denominators before posting. |

Checkpoints in runs/winter-cache are private to the local checkout. Each completed block of 16 updates saves the optimizer, policy and history atomically. Future maps and draws are keyed by update. Repeat the same command after interruptions. Evaluation runs again. Changing worker count alone does not invalidate the cache. Do not run two writers on the same cache. Generated releases refuse conflicting edits. Keep the cache until verification is complete.
