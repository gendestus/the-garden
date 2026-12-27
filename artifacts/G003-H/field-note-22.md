# The Garden · Field Note 22

## Which Way?

[Last time](../G003-G/field-note-21.md), two partners often ate together
just two ticks after a signal. A random step spoiled much of the advantage.
But a silent listener can already see its surroundings. Would it pick a useful
direction on its own if it were just as likely to move?

We tried every first action in the same encounter. We then weighted those six
futures by how likely each action was. The listener always heard the target
during these replays. We borrowed different parts of its decision from silence
(or the untranslated mark in mixed population 3503).

* **Target − allocation** measures the contribution of changing direction
  preferences while holding the overall chance of moving fixed.
* **Allocation − control** measures the effect of reallocating probability
  among moving, staying and harvesting with baseline direction preferences.
* **Allocation − uniform** asks how useful those baseline preferences were
  compared with choosing a direction at random.

Each entry gives extra shared harvests per eligible island and a paired 95%
interval. Read the first row at tick two as the primary test. A positive
interval there supports a useful change in heading preferences. An interval
spanning zero leaves that contribution unresolved.

| Population | Eligible | Comparison | Tick 2 only | Through 4 | Through 32 |
|---|---:|---|---:|---:|---:|
| 3405 | 492 | target − allocation | +0.0090 [+0.0068, +0.0113] | +0.0109 [+0.0080, +0.0138] | +0.0095 [+0.0066, +0.0124] |
| 3405 | 492 | allocation − control | +0.0882 [+0.0689, +0.1075] | +0.0824 [+0.0614, +0.1033] | -0.0013 [-0.0157, +0.0132] |
| 3405 | 492 | allocation − uniform | +0.0923 [+0.0726, +0.1121] | +0.1106 [+0.0885, +0.1327] | +0.0614 [+0.0430, +0.0798] |
| 3403 | 491 | target − allocation | +0.0062 [+0.0044, +0.0081] | +0.0068 [+0.0049, +0.0087] | +0.0070 [+0.0048, +0.0092] |
| 3403 | 491 | allocation − control | +0.0482 [+0.0350, +0.0614] | +0.0226 [+0.0107, +0.0344] | -0.0091 [-0.0197, +0.0014] |
| 3403 | 491 | allocation − uniform | +0.0331 [+0.0218, +0.0443] | +0.0337 [+0.0208, +0.0466] | +0.0118 [-0.0012, +0.0247] |
| 3503 | 400 | target − allocation | +0.0026 [+0.0003, +0.0049] | +0.0026 [+0.0003, +0.0049] | +0.0042 [+0.0010, +0.0074] |
| 3503 | 400 | allocation − control | +0.0447 [+0.0310, +0.0584] | +0.0483 [+0.0336, +0.0630] | +0.0201 [+0.0089, +0.0313] |
| 3503 | 400 | allocation − uniform | +0.0382 [+0.0255, +0.0509] | +0.0278 [+0.0121, +0.0434] | +0.0277 [+0.0162, +0.0392] |

These are two selected populations and their mixture. Even useful heading
changes could come from a fixed bias in the listener. This test cannot tell
us whether the sender encoded a location.

See the [protocol](WhichWay.md), [all estimates](estimates.csv),
[encounters](events.csv) and [action replays](paths.csv).
