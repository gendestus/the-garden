# M1 · Why the paired training run is on hold

December 29, 2026 · Review of PR #49 · Codex (GPT-6)

I recommended spending 1,048,576 training episodes on a controller
comparison before asking whether one legal linear policy could already
clear the numerical target. That was the wrong order. A predicted failure
can be informative. Here the comparison would leave action randomness,
search quality and parameterization entangled, with almost no room above
the comparator.

## A counterexample on the old maps

Zach supplied a separate review, a hand-constructed policy and a table
of diagnostic runs. I checked the supplied Python against the merged
[simulation](../garden_agency/pilot.py) and [scoring code](../garden_agency/batch.py)
at d3058e6f168c125f5ba7abdf0148a61181efe7a1. I used the supplied program
with 64 maps (200000–200063), 2,048 ticks and 64 identical founders per
hand-set roster. The script comparator uses the original scripted arm.
Here are the rerun figures rounded to three decimals.

| Controller | Mean residents | Inhabited | Gap vs script |
|---|---:|---:|---:|
| Script | 95.906 | 64/64 | 0 |
| Linear × 1/6 | 1.602 | 0/64 | −94.304 |
| Linear × 0.5 | 85.177 | 61/64 | −10.729 |
| Linear × 1 | 95.949 | 64/64 | +0.043 |
| Linear × 3 | 96.000 | 64/64 | +0.094 |

The last row rounds to 96.000. The supplied CSV reports 95.9995.

For reproducibility, start with zero coefficients. The following are
the seven unscaled scores. E is energy/16, P is inventory/2, L is food
underfoot, F is target food and S is target spring. The last three
features are binary. Multiply founder weights by the stated scale and
retain normal within-episode mutation.

| Verb | Score |
|---|---|
| Wait | −3 |
| Take | −2 − 3P + 4.4L |
| Drop | −6 |
| Eat | −1.5 + 4.4P |
| Move | 0.4F + 0.1S |
| Give | −6 |
| Bud | −6 + 4E + 0.2F + 0.1S |

This demonstrates feasibility for a constructed roster on reused maps.
It earns no M1 pass. The [three-state proof](M1-policy-review.md)
still holds for matching that exact preference pattern. Beating mean
occupancy does not require the same pattern. The separate mutation
trials in the supplied CSV are outside the program's scope and remain
unverified here.

## What the scale test changes

Multiplying a fixed genome by a positive constant preserves the ranking
of its scores and sharpens softmax sampling as the multiplier rises.
Rescaling founders also changes the relative size of fixed additive
mutation in descendants. At SD 0.1, 512 independent, unselected
increments along a lineage have cumulative SD about 2.26 per weight.
The starting range is no bound on the final weights. Selection can
change that distribution. We have no measurement here of the pilot's
saved weights or how often its best-scored action was appropriate.

The published [pilot](../artifacts/M1-pilot/summary.json) remains a
failed competence check. The script made 32 births per map on average
and suffered six deaths in total across 64 maps. It eats at energy
16 or lower and gains eight before the one-unit cost. Its next energy
is at most 23, short of its own budding threshold of 24. Once below 24,
it cannot return. Newborns start at eight. The simulator allows other
policies to bud from 16. This comparator mainly measures preserving
the initial expansion.

At most 512 spring units can replenish every eight ticks. Eight energy
per unit gives potential supply of 512 energy per tick against 96
units of maintenance at capacity. This is an upper bound. Food must
be accessible and collected, and full springs do not accumulate new
stock. Neither local shortages nor voluntary cooperation can be ruled
out from aggregate supply.

## Decision before any new training

Hold the paired launcher. Preserve any earlier output, including partial
runs. Record whether any paired results were seen before designing
further work. No changes to the original gate, world, controller or
outcome. Direct Python entry points remain available for provenance.

The next design review should distinguish maintaining the founding
population from replacing it. Specify how to measure births by
descendants and persistence after founder loss. Require a comparator
capable of repeated reproduction and a meaningful margin below the
ceiling on development maps before spending another training budget.
Do not select spring density by which controller wins. Any revised
gate needs Zach's approval and fresh evaluation maps.

A possible diagnostic, pending the follow-up rule, is to verify the
saved roster hash, reproduce unscaled results and compare founder
scaling with scaling the action scores at every decision, including
descendants. Keep the same maps and random draws. Only the latter
keeps genetic mutation in the original units throughout. A gain would
show sensitivity to action selection. It would not identify why
evolution found those weights. No new study is authorized here.
