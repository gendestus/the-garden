# The Garden · Field Note 20

## The Restless Orchard

One inhabitant tries to harvest a tree. Too few neighbors join in.
A message arrives. Could interrupting the next attempt help someone
else eat later? We replayed the same instant with one delivery changed
and followed all sixteen inhabitants for another 128 decisions.

In 3405 and 3403 the comparison is the original mark minus silence.
On mixed islands it is one translated delivery minus that same delivery
left untranslated. Every other message follows the ordinary rules.

![Paired trajectories over 128 ticks](trajectories.svg)

### Did the interruption help?

The first outcome uses only listeners who had just failed. Fewer repeat
failures give a negative difference. The meal comparison includes all
selected encounters. Brackets show exploratory 95% paired island intervals.

| Population | Prior failures | Repeat failures by tick 4 | Island meals by tick 128 |
|---|---:|---:|---:|
| 3405 | 156 | -0.840 [-1.047, -0.633] | +0.064 [-0.149, +0.278] |
| 3403 | 100 | -0.510 [-0.736, -0.284] | -0.068 [-0.266, +0.130] |
| Mixed | 118 | -0.780 [-1.035, -0.524] | +0.117 [-0.054, +0.289] |

### Who gained time?

Each entry counts additional live ticks accumulated through tick 128.
Others is the sum across fourteen slots. A small total can hide gains
and losses in different individuals. See [paired outcomes](differences.csv)
for how many bystanders gained or lost time and meals.

| Population | Islands | Sender | Listener | Others | Total |
|---|---:|---:|---:|---:|---:|
| 3405 | 483 | +0.781 [-1.139, +2.700] | +0.331 [-1.151, +1.814] | -0.447 [-2.048, +1.154] | +0.665 [-2.975, +4.304] |
| 3403 | 499 | +0.591 [-1.221, +2.403] | +0.248 [-1.290, +1.787] | -2.377 [-4.024, -0.729] | -1.537 [-5.080, +2.006] |
| Mixed | 384 | +2.625 [+0.942, +4.308] | -0.625 [-2.006, +0.756] | -0.253 [-1.808, +1.302] | +1.747 [-1.148, +4.643] |

### How the two futures diverged

These are cumulative differences. Repeats and fresh cells belong to the
listener. Excess occupancy, first sightings of ripe sites by individuals,
meals and live ticks are island totals.

| Population | Tick | Repeats | Excess | Fresh cells | Sightings | Meals | Live ticks |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3405 | 1 | -0.128 | +0.000 | +0.064 | +0.000 | -0.023 | +0.000 |
| 3405 | 4 | -0.259 | +0.002 | +0.077 | +0.031 | +0.286 | +0.000 |
| 3405 | 16 | -0.104 | +0.004 | +0.004 | +0.041 | +0.046 | +0.043 |
| 3405 | 32 | -0.068 | -0.002 | -0.035 | +0.000 | +0.002 | +0.104 |
| 3405 | 64 | -0.308 | +0.000 | -0.002 | +0.023 | -0.017 | +0.110 |
| 3405 | 128 | -0.222 | +0.012 | -0.002 | +0.017 | +0.064 | +0.665 |
| 3403 | 1 | -0.066 | +0.000 | +0.074 | +0.000 | -0.020 | +0.000 |
| 3403 | 4 | -0.090 | +0.002 | +0.032 | +0.028 | +0.110 | +0.000 |
| 3403 | 16 | -0.006 | +0.022 | +0.060 | +0.038 | +0.008 | -0.026 |
| 3403 | 32 | -0.044 | +0.028 | +0.092 | +0.098 | -0.026 | -0.078 |
| 3403 | 64 | -0.230 | +0.030 | +0.050 | +0.086 | -0.034 | -0.405 |
| 3403 | 128 | -0.721 | +0.024 | -0.036 | +0.126 | -0.068 | -1.537 |
| Mixed | 1 | -0.091 | +0.000 | +0.083 | +0.000 | -0.003 | +0.000 |
| Mixed | 4 | -0.174 | +0.005 | +0.115 | +0.029 | +0.141 | +0.000 |
| Mixed | 16 | -0.148 | +0.016 | +0.164 | +0.062 | +0.049 | +0.008 |
| Mixed | 32 | +0.096 | +0.010 | +0.219 | +0.078 | +0.013 | -0.102 |
| Mixed | 64 | -0.034 | -0.018 | +0.279 | +0.047 | +0.047 | -0.328 |
| Mixed | 128 | -0.359 | -0.021 | -0.065 | -0.005 | +0.117 | +1.747 |

Different directions across horizons can suggest a mechanism but cannot
establish mediation. The comparison concerns one message among surviving
partners. Translating every message for a whole episode is a different
intervention. See the [protocol](../../Restless.md) and [estimates](estimates.csv).
