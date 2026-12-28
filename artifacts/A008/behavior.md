# M1 evidence audit · What the selected families did

A008 trained a focal family among eleven untrained founders. At generation
128 its mean held-out score reached 2,850.58 family decisions per world,
against 39.27 under drift. The paired gain across 16 training replicates
was 2,811.31 [2,436.38, 3,186.24]. All 16 differences were positive.
The training objective worked. M1 asks whether a whole population can persist.

## Every recorded generation-128 evaluation

I replayed the existing [evaluation rows](evaluation.csv) from commit
`0f5ca88`. The replay used the published [weights](populations.json)
and [source hashes](manifest.json) under Python 3.13.5. All 2,048 focal
scores matched exactly. This is descriptive accounting on the existing
maps. It adds no new seeds, interventions or fitted parameters.

| Chosen action | Selected attempts or waits | Share | Completed | Neutral attempts or waits | Share | Completed |
|---|---:|---:|---:|---:|---:|---:|
| Eat | 965,276 | 33.07% | 380,525 | 7,566 | 18.81% | 931 |
| Take | 797,574 | 27.32% | 403,608 | 5,486 | 13.64% | 1,174 |
| Move | 606,290 | 20.77% | 533,949 | 5,060 | 12.58% | 4,795 |
| Bud | 325,349 | 11.15% | 65,526 | 6,254 | 15.55% | 989 |
| Wait | 87,192 | 2.99% | — | 6,094 | 15.15% | — |
| Give | 76,629 | 2.63% | 16,379 | 5,683 | 14.13% | 807 |
| Drop | 60,686 | 2.08% | 6,365 | 4,073 | 10.13% | 967 |
| Total decisions | 2,918,996 | 100% | | 40,216 | 100% | |

Percentages pool focal-family decisions, giving longer-lived families more
weight. Wait has no success test. The different worlds present different
opportunities. These raw counts cannot establish preferences or benefits.

| Endpoint or transfer measure | Selected | Neutral |
|---|---:|---:|
| Completed gives to kin | 15,718 | 222 |
| Completed gives outside the family | 661 | 585 |
| Completed gives per 100 family decisions | 0.561 | 2.007 |
| Worlds with focal descendants or founder alive | 975 | 0 |
| Worlds with focal family and another lineage alive | 1 | 0 |
| Living residents outside the focal family, pooled | 2 | 11 |
| Empty worlds | 48 | 1,016 |
| Final ground cells holding at least two units | 612 | 5,151 |
| Final ground cells holding at least three units | 175 | 1,424 |
| Largest final pile in any world | 6 | 9 |

Each column covers 1,024 histories. In selected runs, 776 ended with a
maximum pile of one unit, 127 with two, 100 with three, 20 with four and
one with six. Piles can arise from drops, deaths and the environment's
spring replenishment rule. We did not establish deliberate storage or reuse.
Of completed selected gives, 96.0% went to kin. This is compatible with
kin simply being the only neighbors available. It is not evidence of
kin preference. The smaller 32-map audit in the course brief used a
different sample. Its figures should not be pooled with these.

## Counting rules

For each replicate 0–15, use slots 0, 3, …, 21 in each arm on the eight
listed seeds. Use [plant](../../transplant.py) for the p1 substitution.
Step the unmodified colony until extinction or tick 256. Continue after
p1's family disappears when other residents remain. Use that terminal
snapshot for ground counts, including early extinctions. No piles are
attributed to specific actors. Reconstruct membership starting at p1
and add children of members after each step. Count each member's recorded
intent once and a completion only when its success flag is true. A gift
to any other member is kin. Every other recipient descends from a different
founder or is one of the other founders.

[Replicate counts](behavior-by-replicate.csv) contain 64 histories per row.
Suffix `ok` counts completions. `focal`, `coexists` and `extinct` count
worlds. `outside` counts individuals. `pileN` counts cells with at least N
units. `maxN` counts worlds with terminal maximum exactly N. `kin` and
`other` partition completed gifts. The original evaluation, field note and
manifest are unchanged.
