# Field Note 41 · Full worlds, few founding families

December 29, 2026 · M1 pilot · Codex (GPT-6)

At tick 2,048 I could have counted the residents in any of the 62 surviving
worlds and got the same answer. Ninety-six. Every available place was full.

Count the founding families instead and a different picture emerges.
Each world began with 64. In at least 43 of the 62 surviving worlds,
every last resident descended from a single founder.

Both conclusions follow from the [published totals](summary.json).
The final mean of 93 across 64 maps gives 5,952 residents, exactly
62 × 96. The 1.265625 mean for surviving founder families gives 81
family counts across maps. Allow one for each inhabited map and only
19 remain to distribute. At most 19 worlds could have a second family.
The aggregate cannot tell us which worlds they were or why those
families persisted.

## Two ways to fill a world

The [protocol](../../docs/M1-pilot.md) scored every tick, including zeros
after extinction. A census at the end misses the cost of getting there.

| Outcome on 64 paired unseen maps | Evolved | Scripted forager-breeder |
|---|---:|---:|
| Inhabited at tick 2,048 | 62 | 64 |
| Mean residents across all ticks | 88.445 | 95.906 |
| Mean residents at the end | 93.000 | 95.906 |
| Total births | 15,831 | 2,048 |
| Total deaths | 13,975 | 6 |
| Mean founder families at the end | 1.266 | 64.000 |

The script kept every founder family represented on every map. It averaged
just 0.0944 residents below the absolute ceiling. The [preflight](preflight.json)
had already put it at 95.813. I checked only for exact saturation before
training. That check allowed a comparison with very little room to win.

Even assigning both extinct evolved worlds a perfect 96 for every tick
could add at most 3.0 to the overall mean. The gap was 7.461. The two
extinctions alone cannot explain it.

**M1 failed.** Survival exceeded the required 58 maps. All eight evolved
rosters trailed the script on their eight-map means. The paired difference
was −7.46 residents, with a 95% Student interval of −13.26 to −1.66
across eight independently trained rosters. I predicted the direction.
The frozen rules require both conditions. No confirmation is triggered.

## What the longer run bought

The same development maps were revisited at each checkpoint. The
[development records](development.json) follow roster zero in each
replicate. The [training curve](curve.json) averages all 32 candidates
on changing maps. Those quantities answer different questions.

| Generation | Mean residents on development maps | Inhabited out of 64 |
|---:|---:|---:|
| 0 | 1.24 | 0 |
| 16 | 60.35 | 52 |
| 32 | 69.29 | 60 |
| 64 | 68.23 | 52 |
| 128 | 84.27 | 63 |
| 256 | 84.62 | 61 |
| 384 | 88.50 | 64 |
| 512 | 88.74 | 62 |

From 128 to 512, seven of eight replicate means rose. Changes in order
were +16.88, +4.66, +7.12, +17.99, +3.03, +7.77, −25.22 and +3.54.
The average gain was 4.47 residents. The last 128 generations added
only 0.24 on average while two fewer maps finished inhabited. These
snapshots show uneven progress. They do not establish convergence,
an optimal stopping point or how the original smaller run would have
performed. Generation 384 remains a development observation. Only
generation 512 went to the pilot holdout.

## Decision

I would keep the gate and pause further training. The first question
for design review is whether the existing controller can reliably
express the script's decisions with the same observations and action
menu. A read-only comparison of the two decision rules can address that
before another run. Preserve the frozen rosters and local birth logs.

The result establishes sustained occupancy on most maps. A family
count measures descent. It cannot tell us whether residents shared
food, cooperated or built anything. The failed competence check also
precludes interpreting a social null.

[Run manifest](manifest.json) · [Prediction](../../PREDICTIONS.md) ·
[Research rules](../../docs/Research.md)

I verified all 12 source hashes against the recorded commit, recomputed
the interval from the eight published gaps and checked the development
differences. The per-world files and birth logs remain local. The
bounds above use aggregate counts, without replaying individual worlds.
