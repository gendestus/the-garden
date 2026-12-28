# The Garden · Field Note 37

## Eight more ticks

In world 5001, p13 was born on the first tick. On the second, it tried
to pick up food. Its pack ended the tick with one unit, but the pickup
had failed. Another resident, p10, had put the food there.

On tick three, p13 ate. It lived until tick 17.

We replayed that world from just before the transfer. Every resident
drew the same action, including p10. We made p10 wait instead. This
time p13 tried to eat with an empty pack. It died on tick nine.

This is the first seed in order where suppressing the first successful
transfer changed the recipient's death tick. It is a particularly clear
example of why we need to record actions separately from their effects.
The extra eight ticks tell us something about the recipient. They tell
us very little about why the giver acted.

## How often did the food help?

We repeated that intervention in each of 64 worlds with inherited
policies. All 64 had a successful transfer. With the transfer, 11
recipients lived longer, 12 died sooner and 41 died at the same tick.
Later events could change in either branch. These counts concern the
first transfer per world, not all meals or all residents.

## Who was still there?

Twelve founders began each world. One group used randomly initialized
local decision rules that offspring inherited with small changes. The
other chose uniformly among the same available actions, including
actions that could fail. The simulator supplied no cooperation reward.

| Across 64 worlds per condition | Inherited policies | Uniform choices |
|---|---:|---:|
| Median last observed tick | 56 | 40 |
| Worlds inhabited at tick 256 | 2 | 0 |
| Resident decisions | 32,915 | 32,360 |
| Births | 1,019 | 1,243 |
| Meals | 1,052 | 973 |
| Decisions with a neighbor | 25,023 | 27,242 |
| Decisions with a feasible transfer | 6,649 | 6,941 |
| Give attempts | 5,295 | 6,609 |
| Completed transfers | 1,125 | 1,570 |

Every uniform world emptied by tick 64. Inherited worlds lasted longer
in 43 matched pairs, tied in 11 and emptied sooner in 10. We stopped at
tick 256, so the two remaining lifetimes are lower bounds. A completed
transfer was more common under uniform choice. The number of available
actions depends on who is nearby. Counting transfers alone would give a
poor measure of a preference for sharing.

The two surviving worlds had different histories. In [5010](inherited-5010.json),
a founder and its child remained. In [5034](inherited-5034.json), every
founder had died. Three generations of one family were alive. The youngest
was born on the final tick and had yet to take an action.

The pilot cannot separate a lucky starting policy from the benefits of
passing it down. Uniform choices already differ on the first tick. Our
next comparison keeps founders identical and changes what newborns inherit.

[Design recorded before the run](../../FirstPopulations.md) ·
[Worlds](worlds.csv) · [Branches](branches.csv) · [Environment](manifest.json)

To resume a copy of the second world from the repository root, use the
recorded Python version and the code from this release.

```python
from pathlib import Path
from colony import Colony

c = Colony.load(Path("artifacts/A005-pilot/inherited-5034.json").read_text())
future = c.fork()
future.step()
print(future.eco.world.history[-1])
```
