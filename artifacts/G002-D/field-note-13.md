# The Garden · Field Note 13

## The Accidental Compass

In [The Company We Keep](../G002-C/field-note-12.md), wandering ghosts
gave inhabitants of dispersed islands an average of 9.31 extra ticks.
Could dodging a stranger help an inhabitant find new ground?

On fresh dispersed islands the survival difference was **-0.55 ticks**.
It was positive in 2 of 4 training seeds.
During the first 63 steps, when everyone had the same time to explore,
the difference was **+0.27 distinct cells**, +0.12 ticks
in short cycles and -0.00 newly sighted food sites.

![Paired changes by seed](compass.svg)

### Does direction matter?

Read each row as the first condition minus the second. Survival covers
the full episode. All other columns stop at step 63. Returns count moves
into previously visited cells. Food counts distinct ripe sites seen.

| Habitat | Comparison | Survival | Cells | Moves | Returns | Loop ticks | Food |
|---|---|---:|---:|---:|---:|---:|---:|
| clustered | random − solo | -4.64 | -0.18 | +0.04 | +0.21 | +0.13 | -0.10 |
| clustered | random − stationary | -2.35 | +0.27 | +0.33 | +0.06 | +0.01 | +0.01 |
| clustered | random − teleport | -0.49 | +0.07 | +0.08 | +0.01 | +0.04 | -0.01 |
| clustered | random − disabled | +0.88 | +0.16 | +0.19 | +0.02 | +0.03 | +0.02 |
| clustered | random − inverted | +0.64 | +0.20 | +0.32 | +0.12 | +0.05 | +0.04 |
| clustered | random − noise | +0.28 | +0.10 | -0.02 | -0.11 | +0.02 | +0.02 |
| clustered | stationary − solo | -2.28 | -0.45 | -0.30 | +0.15 | +0.12 | -0.11 |
| clustered | teleport − solo | -4.15 | -0.25 | -0.04 | +0.21 | +0.09 | -0.09 |
| clustered | disabled − solo | -5.52 | -0.34 | -0.15 | +0.19 | +0.10 | -0.12 |
| clustered | inverted − solo | -5.28 | -0.38 | -0.28 | +0.09 | +0.08 | -0.14 |
| clustered | noise − solo | -4.92 | -0.28 | +0.05 | +0.33 | +0.11 | -0.12 |
| dispersed | random − solo | -0.55 | +0.27 | +0.98 | +0.71 | +0.12 | -0.00 |
| dispersed | random − stationary | +2.19 | +0.39 | +0.20 | -0.20 | -0.06 | +0.03 |
| dispersed | random − teleport | -1.25 | +0.07 | +0.06 | -0.01 | -0.00 | -0.00 |
| dispersed | random − disabled | +2.63 | -0.09 | -0.11 | -0.02 | -0.02 | -0.02 |
| dispersed | random − inverted | +3.27 | -0.15 | -0.39 | -0.24 | -0.06 | -0.02 |
| dispersed | random − noise | -1.24 | -0.03 | -0.02 | +0.01 | -0.00 | -0.00 |
| dispersed | stationary − solo | -2.74 | -0.13 | +0.78 | +0.91 | +0.18 | -0.03 |
| dispersed | teleport − solo | +0.71 | +0.20 | +0.92 | +0.72 | +0.13 | +0.00 |
| dispersed | disabled − solo | -3.18 | +0.36 | +1.09 | +0.73 | +0.14 | +0.01 |
| dispersed | inverted − solo | -3.82 | +0.42 | +1.37 | +0.95 | +0.19 | +0.02 |
| dispersed | noise − solo | +0.69 | +0.30 | +1.00 | +0.71 | +0.13 | +0.00 |

If random beats solitude but performs similarly to noise, a disturbance
may suffice. A directional explanation gains support if the advantage also
shrinks when we remove or reverse the response to nearby bodies.
More cells alone could simply mean more moves. Check the revisit fractions
in [contrasts.csv](contrasts.csv).

These are new maps for the same four training seeds. See [seed differences](seeds.csv)
and the [protocol](../../Compass.md) before drawing conclusions about generality.
