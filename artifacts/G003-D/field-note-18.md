# The Garden · Field Note 18

## The Rosetta Stone

In the [previous study](../G003-C/field-note-17.md), population 3405 used
mark 7 for most of its speech. What would a listener do if the very same
moment brought a different mark?

At the sampled decisions in 3405, the mean probability of attempting
harvest was 91.5% with 7, 14.7% with 6, 29.5% with 3
and 60.5% with silence. Each comparison holds the listener's
surroundings, energy and memory fixed. [Watch the replay](replay.html)
by downloading the HTML and opening it locally.

### What does one substitution cost?

Each entry is the average survival lost in ticks per inhabitant when the
row mark becomes the column mark. Positive values mean the change hurt.
We fixed the original emission schedule for surviving speakers. New life
beyond that schedule adds silence. The replay therefore tests a fixed
conversation and can diverge from a live exchange.

### Population 3405

| Original / replacement | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | +0.0 | +3.6 | +0.0 | +1.2 | +2.3 | +1.3 | +3.8 | +3.0 |
| 2 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | -0.2 | +0.0 |
| 3 | +20.2 | +34.4 | +0.0 | +30.6 | +36.9 | +15.9 | +39.6 | +34.1 |
| 4 | +0.3 | +1.0 | -0.1 | +0.0 | +1.0 | +0.4 | +1.1 | +0.2 |
| 5 | +0.6 | +0.0 | +0.6 | +0.6 | +0.0 | +0.6 | +0.0 | +0.0 |
| 6 | +27.0 | +27.7 | +19.4 | +30.0 | +38.4 | +0.0 | +44.5 | +33.5 |
| 7 | +59.1 | +54.5 | +104.0 | +38.4 | +43.2 | +62.1 | +0.0 | +48.1 |
| 8 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |

### Population 3403

| Original / replacement | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| 2 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| 3 | +1.4 | +1.4 | +0.0 | +0.8 | +0.0 | +1.4 | +1.0 | +2.3 |
| 4 | +24.1 | +28.8 | +46.6 | +0.0 | +22.7 | +14.4 | +62.3 | +54.8 |
| 5 | +21.4 | +17.4 | +13.4 | +17.2 | +0.0 | +15.2 | +23.2 | +17.0 |
| 6 | -0.1 | -0.1 | -0.1 | +0.0 | -0.1 | +0.0 | -0.1 | +0.0 |
| 7 | -0.0 | +0.6 | +0.1 | +0.0 | +0.1 | +0.1 | +0.0 | +0.3 |
| 8 | +53.1 | +50.1 | +61.3 | +54.3 | +60.4 | +51.3 | +65.3 | +0.0 |

### Can a behavioral dictionary help?

The translation of marks 1 through 8 from 3405 to 3403 was
**2, 3, 7, 1, 6, 8, 5, 4**. We matched immediate changes
in action probabilities before testing on fresh islands.

| Survival comparison | Ticks | Paired 95% interval |
|---|---:|---:|
| translated minus raw | +20.10 | +8.39 to +31.80 |
| translated minus silent | +39.03 | +27.19 to +50.87 |
| translated minus home | -23.52 | -35.97 to -11.06 |
| translated minus arbitrary mean | +19.11 | +11.08 to +27.14 |
| raw minus home | -43.61 | -56.32 to -30.91 |

A translation claim needs a gain over raw contact and arbitrary dictionaries.
Even a gain would leave open whether the inhabitants share meanings.
Intervals describe island variation for two selected populations, with no
correction for multiple comparisons. See the [protocol](../../Rosetta.md),
[listener branches](listeners.csv) and [sender probes](senders.csv).
