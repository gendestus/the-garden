# G003-O · Other Partners

## The lead changed hands

G003-N left the history of each island untouched until a selected mark
arrived. Keeping a naturally delivered 3 instead of substituting 7 gave
119 shared harvests against 20 on the second decision in 1,003 encounters.
That is a gain of 9.87 percentage points (paired 95% interval 8.00 to
11.74). The primary prediction held. The listener requested movement in
62.2% of those encounters with 3 and 6.6% with 7.

The exploratory comparisons complicate that story. Each cell below
counts shared harvests with 3 versus 7 in matched replays.

| Original | Eligible | Decision 2 alone | Through 8 | Through 32 |
|---|---:|---:|---:|---:|
| 3 | 1,003 | 119 vs 20 | 285 vs 250 | 465 vs 475 |
| 7 | 1,022 | 33 vs 17 | 120 vs 144 | 581 vs 611 |
| 6 | 969 | 165 vs 18 | 275 vs 231 | 408 vs 391 |

When 7 arrived naturally, replacing it with 3 gained 16 shared harvests
on decision two but lost 30 cumulatively by decision 32. Silence produced
610 by then, just one fewer than preserving 7. The counts alone cannot
establish equivalence or tell us whether the agents ate less overall.
Run `python wild_audit.py` to reproduce the counts and 144 estimates.

## Locked test

Use 2,048 fresh candidate islands on split 221 with the published G003-B
3405 joint controller at update 2048. Reuse G003-N selection for natural
7. From a random start in 32–256 through tick 384, choose a listener
uniformly on the first tick with a 7 delivered from a living sender.
Record misses with blank event fields. Keep every eligible encounter.

Replay the same moment with 7, 3 or silence (0) in that listener's inbox.
Change nothing else. Match random draws and leave all later deliveries free.
Follow the original sender and listener even if other partners join them.

**Primary prediction.** Preserving 7 gives more shared harvests through
decision 32 than substituting 3. Use a paired island t interval at 95%
for 7 minus 3. A wholly positive interval supports the prediction, a
wholly negative one contradicts it and overlap with zero is inconclusive.
This is a fresh test of an exploratory result. All other outcomes,
horizons and silence comparisons are exploratory.

## Where the meals went

Each path lists [decision, site, winning slots] for every harvested site.
Join by island to identify the original sender and listener. A shared
harvest counts once if both win at the same site on the same decision.
A third participant does not change that count. If exactly one original
partner wins, count one other_partner meal when another agent wins there
too, or one solo meal otherwise. Separate sites on the same decision
are separate events. Count all winners in island_meals.

The identity pair_meals = 2 × shared + other_partner + solo holds for
each replay. It distinguishes changes in who ate together from changes
in how many meals they received. It does not measure calories, survival,
deliberate preferences or population-wide learning.

Run `GARDEN_WORKERS=8 bash collect.sh G003-O --stage`.
Completed blocks resume under runs/G003-O.
