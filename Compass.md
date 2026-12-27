# G002-D · The Accidental Compass

In [G002-C](artifacts/G002-C/field-note-12.md), harmless random walkers improved dispersed survival by 9.31 ticks on average across four seeds. Did a response learned around competitors help inhabitants explore?

## Design

Use the 72 frozen G002-B controllers in their native habitats. Silence speech. Pair 96 new islands per policy across seven conditions, for 48,384 rollouts. Split 51 separates these maps from G002-C. Reuse starts, maps and focal action draws across arms. The 15 ghosts never block movement or eat. As in G002-C they can overlap and the focal square hides any body on it.

| Arm | Intervention |
|---|---|
| solo | Hide the walkers. Log their positions for matched encounter times. |
| random | Each walker attempts a uniform cardinal step each tick and stays on a rejected boundary step. |
| stationary | Hold the initial positions. |
| teleport | Redraw positions independently across the grid before decisions 8, 16, 24 and so on, counting from zero. |
| disabled | Keep walkers visible and set the directional body weight to zero. |
| inverted | Negate that weight. |
| noise | Rotate the body direction features by a fresh uniform quarter-turn multiple per island per tick, including zero. |

The last three arms use the same walker paths as random. They retain nearby-body presence and its memory trace. Noise preserves the magnitude of the directional input at each observation. It can point into a wall. It does not guarantee equal realized movement or encounter rates after paths diverge.

## Questions in order

1. Does random improve dispersed lifetime over solo on fresh maps?
2. Does it increase distinct cells visited in the first 63 actions and reduce short cycles? Starting energy is 64 so every policy gets this window. Lifetime totals alone favor longer-lived agents.
3. Do the survival and coverage gains shrink under disabled, inverted and noise? Compare random directly with each. A similar gain under noise weakens the case for accurate direction. Inversion tests the learned sign, which can vary between policies.
4. Use stationary, teleport, clustered results and remaining metrics as exploratory checks. Static and jumping bodies also change the distribution of encounters.

Average paired island differences within each controller, then nine equally weighted histories per layout within each training seed. Report all four seeds and their equal-weight mean. New maps test generalization for the same policies. This is exploratory evidence about a possible mechanism, with no independent replication of training.

## Measurement

- Lifetime counts ticks ending alive, up to 512. Paths include the start and the destination of each action taken while alive, including the final action.
- Moves count successful steps. Revisits count steps into previously visited cells. Distinct cells equal one plus moves minus revisits. The revisit fraction uses pooled steps per controller in the first 63 actions.
- Loop ticks mark endpoints of two consecutive identical nonconstant path cycles of length two or four. Overlapping windows count once per tick. Longer loops may go undetected.
- Discoveries count distinct sites seen ripe in the crop before acting. Divide discoveries63 by 63 for the common-window discovery rate. Gap distance totals successful steps between consecutive meals. Divide by completed gaps, excluding partial intervals.
- First encounter is the first zero-based decision with a body in view, including hidden reference walkers in solo. Post64 counts ticks ending alive over the next 64 actions including that decision. Minus one denotes absent or insufficient observation time. Compare only matched walker arms with a full available horizon. An encounter is selected by the path and does not itself establish causation.

## Collection

Follow the [README](README.md). The collector checks the source policy digest and caches complete policy jobs locally under runs/G002-D. It writes island records, controller contrasts (A minus B, undefined rates blank), seed summaries, a manifest, compass.svg and Field Note 13. Review the [predictions](PREDICTIONS.md) alongside the results.
