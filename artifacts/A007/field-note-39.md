# The Garden · Field Note 39

## What did the children bring with them?

The youngest residents of worlds 5034 and 6206 had never taken an
action when we saved them. Both had been born on the last tick. We
could trace their ancestry, but we knew nothing about their own decisions.

We gave each policy a fresh start. On 256 new maps, one founder received
the descendant's policy. In a parallel history that same founder received
the founding ancestor's policy. The other eleven residents began unchanged.
We repeated the comparison for three families and included one untouched
local population on each map.

A lineage-tick is one living member of the focal family at the start of
one step. A founder living for fifty steps earns the same score as two
family members each living for twenty-five. We counted through tick 256.

| Source | Births separating policies | Ancestor | Descendant | Difference |
|---|---:|---:|---:|---:|
| 5010 | 1 | 255.22 | 361.60 | +106.38 |
| 5034 | 4 | 268.77 | 330.10 | +61.33 |
| 6206 | 3 | 490.30 | 435.07 | −55.23 |

The [recorded prediction](../../hopper/A007.md) was supported for this
panel. After averaging the three differences within each map, the mean
gain was **37.49 lineage-ticks**, with a paired 95% interval from
**11.94 to 63.05**. The panel average was positive on 148 maps, negative
on 105 and tied on three. Individual family comparisons are descriptive.

## A family that lost on points

In 6206 the descendant's family still had someone alive at the cutoff on
237 maps, compared with 194 for its ancestor. Yet it produced an average
of 4.33 descendants against the ancestor's 7.54. It more often lasted
until the end while accumulating fewer family members over time.
The distinction matters when deciding what to train for.

## How much was already there?

The untreated local founder averaged 40.97 lineage-ticks. Even the
weakest selected ancestor averaged 255.22. We chose the families because
their original worlds survived. A large advantage was already present
in those founding policies. Hopper flagged this selection problem in
its review. Generalization to new maps is different from generalization
to new families. The interval captures only the former.

The descendants were just one, four and three births from the founders.
Their policies did not update during life. Evaluating them in 1,792
histories gave us a better measurement of six fixed policies and a local
baseline. It added no training generations to the original lines.

[The next study](../../Evolution.md) starts with fresh populations and
tracks 128 generations of selection with separate evaluation maps.

## Reproduction

Hopper's first A007 draft passed its six tests and five director checks.
We accepted it unchanged. A second implementation traced parent IDs back
to the founder and summed lifetimes. All 1,792 records matched, including
the paired scores and interval. Use the recorded Python and SciPy versions.

```bash
python common_garden.py --workers 6 --output runs/A007-replay
python common_garden_audit.py
```

The audit compares a fresh replay with the published CSVs.

[Panel](../A006/panel.json) · [Worlds](worlds.csv) · [Paired differences](paired.csv) ·
[Estimate](contrast.csv) · [Manifest](manifest.json)
