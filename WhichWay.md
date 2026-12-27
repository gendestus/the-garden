# G003-H · Which Way?

## What happened on the second tick

In G003-G we followed the sender and listener after a single delivery.
For population 3405, the pair shared 136 harvests in the next four ticks
with mark 6 and 84 without it. Giving the silent listener just the first
movement request from the mark branch recovered 45 of those 52 extra
shared harvests. In 3403 the same intervention recovered 23 of 25.

The timing was striking. Here are same-site, same-tick shared harvests
from the G003-G timeline and windows, counting each pair once per harvest.

| Delivery vs comparison | Eligible | Tick 2 | Through tick 4 | Net pair meals through 4 |
|---|---:|---:|---:|---:|
| 3405 vs silence | 484 | 68 vs 28 | 136 vs 84 | +108 |
| 3403 vs silence | 493 | 49 vs 12 | 76 vs 51 | +53 |
| Mixed translation vs raw | 375 | 27 vs 7 | 40 vs 17 | +55 |

In 3403 the lead actually shrank between ticks two and four. By tick 32
the two native comparisons were close to zero. A signal might help two
partners eat sooner even when they would eventually have eaten together.
These totals cannot establish that the same pairs caught up at the same site.

In 3405, 373 of 376 first movement requests after the mark were horizontal.
A random compass direction throws away information the listener already
has. Can we preserve that information and remove just the mark's influence
on which way to step?

## Locked design

Use the published G003-B joint controllers at update 2048. Run 512 islands
per group on split 151. Keep the G003-F encounter rule, including a random
start from 32 to 256, first eligible tick, one randomly selected eligible
listener, and live sender. Mixed islands require cross-population delivery.
Keep misses in events.csv with blank event fields. Include every selected
island even if the listener stays or tries to harvest.

At this instant compute the listener's action probabilities under the target
(p) and comparison (q). Target means the listener's own mark, translated once
on mixed islands. Comparison means silence on native islands and the original
foreign mark on mixed islands. Leave all later deliveries alone.

Replay the target world six times, forcing stay, north, south, west, east
or harvest on the first decision. Consume the usual draws, keep outgoing
speech and the memory update intact, then let everyone act freely. Record
each shared [tick, site] in paths.csv, including shared wins with a third
participant. Average the six outcomes using these weights.

| Arm | Stay, total move, harvest | Direction given movement |
|---|---|---|
| target | p | p |
| allocation | p | q |
| heading | q | p |
| control | q | q |
| uniform | p | equal |

Only the first listener action is integrated exactly. Subsequent randomness
is paired across branches. Control still hears the target. Separate
sample_target and sample_control runs use actual sampled actions and their
respective inboxes to check the full delivery effect.

## Decision rule

Primary outcome is shared harvests **on tick two** in 3405, target minus
allocation. Predict a positive effect. A two-sided paired island t interval
entirely above zero supports that prediction, one entirely below contradicts
it, and overlap with zero is inconclusive. Report 95% intervals. Do not
treat six replays as six independent observations.

Allocation minus control completes the decomposition of target minus control.
It includes shifts between staying and harvesting. Heading minus control
checks whether the directional effect depends on the movement rate.
All other contrasts, populations and cumulative windows through 4 and 32
are exploratory, without multiplicity adjustment. A directional benefit
could arise from a fixed preference combined with local geometry. It would
not establish a word for east or west, or generalize beyond these policies.

Run with `GARDEN_WORKERS=8 bash collect.sh G003-H --stage`. The collector
checks the policy digest and caches completed blocks under runs/G003-H.
