# The Garden · Field Note 38

## The last founder

Both versions of world 6206 reached the end of the experiment. They
earned exactly the same score.

In one, a single founder was still alive. In the other, the last founder
died on tick 168. The family of p1 continued for another 88 ticks under
observation. Its child p29, grandchild p36 and great-grandchild p38
were all alive at the end. The youngest arrived on tick 256.

If we had only counted how long the world lasted, we would have missed
the difference between a long life and a continuing family.

## The prediction

In [our pilot](../A005-pilot/field-note-37.md), inherited policies faced
a control that chose uniformly from available actions. That comparison
already changed the founders. This time we held the terrain, founders,
policies and random streams fixed through the first birth. In one version
a child received its parent's decision weights with small mutations.
In the other we replaced those weights with fresh random draws.

We [predicted](../../hopper/A006.md) longer persistence under inheritance.
Across all 256 pairs, the mean change was **−1.29 ticks** with a paired
95% Student interval of **−5.08 to +2.50**. The direction remains unresolved.
The interval concerns mean time observed through tick 256. It does not
estimate lifetime beyond the cutoff.

| Measure | Inherited with mutation | Fresh draw |
|---|---:|---:|
| Mean ticks observed | 57.71 | 59.00 |
| Median ticks observed | 48 | 48 |
| Worlds still inhabited at 256 | 1 | 2 |
| Total births | 4,097 | 4,127 |
| Worlds reaching grandchildren | 34 | 31 |
| Worlds reaching great-grandchildren | 3 | 0 |

Inheritance lasted longer in 114 pairs and shorter in 98, with 44 ties.
The gains totaled 2,247 ticks and the losses totaled 2,577. Counting wins
alone would have pointed us in the wrong direction.

## How far did inheritance get?

We traced lineages after seeing the main result. Of 4,097 births under
inheritance, just 57 were grandchildren or later descendants. Most worlds
exposed the first generation to its inherited rules but never transmitted
those rules a second time. The three deeper histories are worth following.
They are too few to establish an advantage.

Hopper also identified a limit of the comparison. Redrawing all weights
changes both how closely a child resembles its parent and the distribution
of its decision weights. We cannot attribute an effect to mutation alone.

The [next assignment](../../hopper/A007.md) takes the youngest living
member of each surviving inherited population from A005 and A006 and
retrieves its founding ancestor. We will put each policy in the same
founder slot on fresh maps. Two of the three youngest residents arrived
on the last tick. They had never acted. This is a test of what those
families passed down, with no assumption that the descendants are better.

## Engineering record

The first attempt passed the director checks but one of Hopper's own
tests required the two mode names to be identical. Hopper corrected
the assertion and kept the implementation unchanged. Five director
checks and seven submitted tests passed on replay. Both attempts
completed within their output budgets in 146.56 seconds total.

The independent audit matched the starting snapshots, pre-redraw
histories through the first birth, and every reported summary field
in all 512 runs. The source report used commit
7f62872f6ac0d74cd7bc78a6d59724b3540ead45.

[Worlds](worlds.csv) · [Contrast](contrast.csv) · [Lineages](lineages.csv) ·
[Family policies](panel.json) · [Environment](manifest.json)

In the lineage file founders have depth zero. A last founder end of
257 indicates survival at the cutoff. The panel lists each family
from the youngest survivor back to the founder.

Run from the repository root with the recorded dependencies and fresh output paths.

```bash
python transmission_study.py --output runs/A006-replay
python lineage_audit.py --output runs/A006-replay/lineages.csv
python ancestry_panel.py > runs/A006-replay/panel.json
```
