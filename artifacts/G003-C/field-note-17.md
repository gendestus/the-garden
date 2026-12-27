# The Garden · Field Note 17

## The Meaning of Silence

At the end of [The Long Apprenticeship](../G003-B/field-note-16.md),
shuffling symbols barely changed what some populations heard.
We counted what each population actually said on fresh islands.

![Symbol shares by population and update](vocabulary.svg)

| Update | Mean top share | Mean entropy in bits | Seeds at or above 95% |
|---:|---:|---:|---:|
| 32 | 0.357 | 2.511 | 0 |
| 64 | 0.418 | 2.347 | 0 |
| 128 | 0.508 | 1.854 | 0 |
| 256 | 0.654 | 1.401 | 1 |
| 512 | 0.719 | 1.086 | 1 |
| 1024 | 0.929 | 0.409 | 5 |
| 2048 | 0.939 | 0.299 | 5 |

Shares exclude silence. Each seed contributes equally. A single repeated
symbol can still vary in timing and source.

### Which changes cost survival?

These are final joint-trained differences in ticks per inhabitant. Positive
values favor the first condition. Dominant95 selects populations on separate
calibration islands. The subset may differ from the evaluation counts above.
If none qualify, only the full group appears.

| Group | Comparison | Seeds | Difference | Exploratory 95% interval |
|---|---|---:|---:|---:|
| all | natural − silent | 8 | +16.39 | -7.875 to 40.655 |
| dominant95 | natural − silent | 5 | +8.99 | -16.080 to 34.054 |
| all | natural − collapse | 8 | +16.59 | -9.290 to 42.472 |
| dominant95 | natural − collapse | 5 | -0.53 | -4.289 to 3.235 |
| all | natural − timing | 8 | +0.11 | -10.487 to 10.715 |
| dominant95 | natural − timing | 5 | -5.99 | -18.094 to 6.124 |
| all | natural − speakers | 8 | -1.79 | -9.778 to 6.208 |
| dominant95 | natural − speakers | 5 | -0.90 | -10.611 to 8.809 |
| all | natural − continuous | 8 | +40.75 | -2.540 to 84.039 |
| dominant95 | natural − continuous | 5 | +40.64 | -38.946 to 120.218 |
| all | natural − random | 8 | +5.37 | -13.743 to 24.474 |
| dominant95 | natural − random | 5 | -0.79 | -18.459 to 16.871 |
| all | natural − delay | 8 | -2.61 | -10.867 to 5.646 |
| dominant95 | natural − delay | 5 | -5.17 | -17.146 to 6.816 |
| all | natural − shuffle | 8 | +1.19 | -4.837 to 7.210 |
| dominant95 | natural − shuffle | 5 | +0.72 | -2.880 to 4.321 |
| all | collapse − silent | 8 | -0.20 | -20.508 to 20.106 |
| dominant95 | collapse − silent | 5 | +9.51 | -16.724 to 35.752 |
| all | collapse − continuous | 8 | +24.16 | -20.706 to 69.024 |
| dominant95 | collapse − continuous | 5 | +41.16 | -38.015 to 120.341 |

Compare collapse against silence to see how much survives with one mark.
Compare it against continuous broadcast to test whether gaps matter.
A small estimated loss alone cannot establish equivalence. Retiming replays
a fixed schedule, so it also removes the ability to react to a changed world.

### When strangers meet

Across 28 population pairs, mixed islands differed from their home
controls by -39.44 ticks with speech and -30.99 in silence.
The difference between those gaps was -8.45 ticks. Pairs share populations.
A change could reflect movement or compatibility in harvesting as well as signaling.

See the [protocol](../../Silence.md), [profiles](profiles.csv),
[receiver actions](responses.csv) and [contact comparisons](contacts.csv).
