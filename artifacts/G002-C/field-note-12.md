# The Garden · Field Note 12

## The Company We Keep

A neighbor arrives at a patch of food and waits. You can see the neighbor.
You can walk through it. It will leave every meal for you.

We took the inhabitants of The Long Winter and gave them that neighbor.
In clustered terrain the average change from solitude was **+1.53 survival ticks**.
Foragers improved the mean in 3 of 4 training seeds.
Against a wandering neighbor the difference was +0.32 ticks.
Against a neighbor visiting empty patches it was +0.83.

![Paired survival differences by seed](company.svg)

### Did the neighbors point anywhere useful?

In clustered terrain, food was in view on 67.5% of encounters with foragers, 47.0% with walkers and 46.5% with dry guides. With visible competitors, inhabitants attempted to close the distance on 30.7% of nearby ticks and widen it on 28.2%. With the same competition rules and invisible bodies those rates were 26.4% and 29.2%.

In dispersed terrain, food was in view on 31.5% of encounters with foragers, 20.2% with walkers and 20.6% with dry guides. With visible competitors, inhabitants attempted to close the distance on 28.8% of nearby ticks and widen it on 50.7%. With the same competition rules and invisible bodies those rates were 30.6% and 45.4%.

These are local snapshots. A policy can respond to a stationary body.
The observations cannot establish that it tracked a particular neighbor over time.

### What happened when the guides were wrong?

We gave two copies of each selected policy equal practice. One lived with guides
visiting empty patches. The other lived with guides visiting renewable patches.
Both then faced the same empty destinations. The last two rows separate a change
relative to solitude from a change in actual survival. A better relative score
can come from getting worse alone.

| Change in focal survival ticks | Clustered | Dispersed |
|---|---:|---:|
| Foragers minus solitude | +1.53 | -3.88 |
| Foragers minus walkers | +0.32 | -13.19 |
| Foragers minus dry guides | +0.83 | -3.26 |
| Dry guides minus solitude | +0.70 | -0.62 |
| Seeing competitors | +6.01 | -4.17 |
| Visibility across conditions | +3.98 | -4.19 |
| Blocking across conditions | -4.65 | -6.47 |
| Consumption across conditions | -49.58 | -53.70 |
| Learned peers minus solitude | -25.36 | -55.32 |
| Dry minus solo before training | +11.31 | +8.31 |
| Dry minus solo after dry training | +4.93 | +1.48 |
| Dry minus solo after forager training | -6.11 | -3.45 |
| Difference between those trained gaps | +11.04 | +4.93 |
| Dry test after dry vs forager training | +16.95 | +8.17 |

The final five rows cover only the 12-site, quarter-price training histories.
All other rows average the nine histories per layout within each of four seeds.
One island lasts at most 512 ticks. The seeds are the replication units.
The learned peers can die, while the scripted neighbors persist.
See the [protocol](../../Company.md) and [individual contrasts](contrasts.csv).
