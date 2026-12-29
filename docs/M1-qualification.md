# M1 qualification · Food supply and scripted reproduction as environment controls

**Decision.** Can the [approved 64-spring world](M1-revision.md) support
the comparator and a feasible linear policy before training? This is a
prerequisite for a later evolutionary pilot. The original pilot failure
stands. The paired architecture run stays on hold.

**Prediction before either panel.** I predict both controllers will
survive on at least 58 maps in each panel, linear late occupancy will
reach at least 90% of the script's and all seven checks will pass.
The sharp linear cutoff should approximate the revised script. Whether
descendant mutation preserves performance and whether births are
blocked by the cap are empirical questions.

## Run after merge on Debian

Use the Garden environment with the repository requirements installed.

```bash
git pull --ff-only
bash qualify_m1.sh
```

Allow several minutes. The process uses eight CPU workers. It does not
run the old pilot, train, search for weights or use a GPU. Keep the
terminal open or use a persistent session. If interrupted, repeat the
launcher on the same commit and environment. Completed four-map chunks
are cached under runs/M1/qualification/. The launcher locks concurrent
runs. A recorded decision prevents a rerun. A scientific failure writes
a summary and exits normally. A software error exits nonzero.

## Two panels, one candidate

1. Evaluate the script and the single candidate on development seeds
   810000–810063. All seven checks must pass. On failure record
   `development_failed` and stop without generating qualification maps.
2. Record the exact genome, development table digest and manifest digest
   in frozen.json. No edits or tuning between stages. Evaluate both arms
   on 820000–820063. Record `qualification_failed` or `qualified`.
   No replacement panel. A pass only permits proposing a training PR.

The two 64-map panels are disjoint from prior pilots, the held paired
study and the short software fixtures. The map is the paired unit.
Each arm starts from the same seed and uses the same slot priorities
and action uniforms by tick. Use the unchanged Agency costs, inventory
limit of two, and 64 random distinct founder cells with one food unit
and 32 energy each. Sample 64 distinct spring cells uniformly on a
32 × 32 grid before placing founders. Each spring starts with one unit
and replenishes only if empty after every eighth tick. No wrapping.
The starting live count determines available birth slots up to 96.
Both arms run up to 2,048 ticks. Count zeros after extinction.

## Locked policies

The script and its children use only local observations. If energy
is at least 32 and a free adjacent cell exists, bud. Otherwise eat
if carrying food, then take if standing on food, then move into a free
adjacent cell, otherwise wait. For both budding and moving, prefer
food then springs and break remaining ties uniformly. Directions use
the existing Agency order. No census or forced replacement.

The linear arm uses the unchanged 56-parameter softmax and action menu.
All founders have the same genome. Use E = energy/16, P = inventory/2,
L = food present underfoot, F = target food present and S = target spring.
Other coefficients are zero. **Multiply every listed score coefficient
by 16 once for founders.** Apply normal independent additive mutation
with SD 0.1 to all 56 inherited weights at each birth. Never reapply
the multiplier to descendants.

| Verb | Score before scaling |
|---|---:|
| Wait | 0 |
| Take | −2 + 6L |
| Drop | −4 |
| Eat | −2 + 16P |
| Move | 1 + F + 0.5S |
| Give | −4 |
| Bud | 8 + 20(16E − 31.5) + F + 0.5S |

At energy 31 a bud scores at most −0.5. At 32 it scores at least 18,
above even a full pack's eat score of 14. Below threshold, one carried
unit yields an eat score of 6, ahead of taking at 4 and moving at most
2.5. This construction addresses the new script, which eats whenever
carrying food after the bud check. It does not invalidate the old
three-state proof. Ties and mutation can separate the two trajectories.

The largest absolute founder coefficient is 9,952. This deliberate
construction can demonstrate representability under the approved
test. It gives no assurance that random initialization in [−1,1]
and mutation at SD 0.1 will reach comparable policies. Do not seed
training from it or infer a social result.

## Seven checks on each panel

All occupancy counts are post-step. Late means ticks 1,025–2,048.
Compute means over all 64 maps, including extinct worlds.

1. At least 58 scripted maps inhabited at tick 2,048.
2. At least 58 linear maps inhabited at tick 2,048.
3. Linear late mean ≥0.90 × script late mean. Use the ratio of panel
   means, never the mean of map ratios.
4. Script late mean ≥40. Report distance from the target of 48 descriptively.
5. Zero late script births denied solely by the cap. Count only eligible
   buds winning the vacant-cell priority contest but exceeding the
   starting birth quota. Report late peak and ticks at 96 separately.
6. At least 58 scripted maps each have a final resident, a late death
   and a late birth to a nonfounder parent. Founder depth is zero.
7. Script mean on ticks 1,537–2,048 ≥0.95 × its mean on ticks 1,025–1,536.
   Report per-map changes. A zero denominator fails the relevant check.

Publish **artifacts/M1-qualification/** including manifest.json,
development.json, summary.json and, if reached, frozen.json and
qualification.json. The two small tables pair rows by seed and include
survivors, founding residents and families, birth counts by parent
depth, maximum depth, deaths, cap interference and quarter means.
Keep local recovery chunks out of Git. Report every failed condition
to Zach before further work. Qualification never closes M1.
