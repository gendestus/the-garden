# G009 · A Changing Inheritance

## What survived in G008

In [Who Pays?](https://github.com/gendestus/the-garden/blob/main/artifacts/G008/field-note-34.md), eight founders paid to
fill a granary and eight could draw from it for free. We swapped their
roles and ran each map again. By the final census every founder was dead.

| Energy per deposit | Living contributors | Living others | Mean gap per island and 95% interval |
|---|---:|---:|---:|
| 2 (primary) | 3.53 | 2.40 | +1.134 [+0.770, +1.498] |
| 0 | 4.22 | 2.16 | +2.056 [+1.688, +2.424] |
| 8 | 1.23 | 2.88 | −1.654 [−1.980, −1.329] |

All eight controllers had a positive average gap at two and a negative
one at eight. The additional fees were exploratory. We cannot locate a
tipping point from these observations.

A visitor might have had trouble finding the competition. Of 1,536
histories at two, 681 islands were empty, 396 had only contributor
descendants and 303 had only the others. Just 156 still had both.
Those counts describe endpoints. They cannot tell us whether contributors
outcompeted their neighbors or sustained larger settlements.

The most consequential choice we made happened before the first harvest.
We decided who would always contribute and who never would. What happens
if everyone starts with the same odds and those odds can evolve?

## Before the run

Use eight frozen G003-B joint controllers from decision 2048, each on
the same 96 fresh maps (9000, split 9010). Retain G008 movement,
births, retirement and local distribution. Run four matched conditions
for 2,048 decisions each, giving 3,072 histories.

Every founder carries two probabilities, both 50%. At each surplus the
first determines whether to deposit and pay the fee. The second never
affects behavior. At birth both copy from the parent and independently
move up 25 percentage points with probability 20%, down with probability
20%, otherwise staying put. Clip to [0,1]. The neutral trait can drift
along with successful families. It gives us a comparison on the same
genealogy. Neither trait enters the controller.

Run this rule at fees 2, 0 and 8. Also run fee 2 with both probabilities
fixed at 50% throughout. Match random streams across arms, with separate
draws for deposit decisions, mutation, births and ration priority.

**Prediction.** At fee 2 with mutation, the contribution trait will
exceed the neutral trait at decision 2048. Sum the differences over
living individuals per island and divide by 16 starting slots.
Extinctions score zero. Average across controllers within map, then
use a two-sided 95% Student interval over 96 map scores. A lower bound
above zero supports the prediction. An upper bound below zero opposes
it. Otherwise leave it unresolved.

The other conditions, survivor averages, persistence and earlier
censuses are descriptive. A positive gap can occur even if both traits
end below 50%. This measures selection on an imposed heritable
probability, with no inference about learning or motivation.

Run from the repository root with Python and the existing dependencies.

```bash
python contributors_audit.py
GARDEN_WORKERS=8 bash collect.sh G009 --stage
```

Review the six files under `artifacts/G009` before committing. Cached
controller blocks resume under `runs/G009`.
