# G008 · Who Pays?

## Where the food was left

G007 recovered energy that would otherwise have been lost at harvest.
In every one of the 28 mixed pairings, average population after founder
turnover was higher with local storage than with waste. The average
gain was 4.43 residents per island (95% interval 4.14 to 4.71).

| Rule | Mean residents after turnover | Inhabited at decision 2048 out of 1,344 |
|---|---:|---:|
| Discard surplus | 3.33 | 341 |
| Keep it locally | 7.75 | 809 |
| Clear reserves once at turnover | 6.27 | 677 |
| Redistribute reserves once at turnover | 6.95 | 730 |

In the exploratory placement test, scattering preserved the quantity
available at turnover. Yet islands subsequently drew only 239 energy
units on average from that balance, compared with 581 where it stayed
in place. Placement affected access even though the controllers could
not see the stores. This does not establish intentional settlement.
Run `python granary_audit.py` to verify the tables and energy ledger.

## Can a costly practice persist?

The granary was compulsory and free. Now place eight contributors and
eight noncontributors together. Contributors automatically deposit
overflow and spend two units of personal energy per positive deposit.
Noncontributors discard overflow and pay nothing. Both can withdraw
on identical terms. No new energy is created. One unit is the ordinary
cost of living for one tick.

Use each of the eight frozen G003-B joint policies separately, so all
inhabitants on an island have identical movement and speech controllers.
Contribution is a separate inherited binary trait, independent of the
controller. No mutation or teaching. Use G005 births and aging and G007
local storage. Fees apply after the harvest cap and before retirement,
withdrawals and reproduction. An agent reaching the age limit can
deposit on its final decision but cannot withdraw afterward.

Use 96 common map and random-stream replicates (seed 8000, split 8010).
Assign eight slots at random, then replay with the complementary eight
paying. Repeat both assignments at fees zero and eight. Also run all
contributors paying two and no contributors, giving eight histories per
controller and map, 6,144 in total. A zero fee still leaves contributors
and noncontributors creating different amounts of public stock.

## Primary prediction

At fee two, I predict **more living descendants of contributors than
noncontributors per starting island at decision 2048**. Births occur
next to parents, so descendants may disproportionately benefit from
the food their families leave behind. The opposite result is plausible
because every deposit costs the contributor and access is unrestricted.

Subtract noncontributor count from contributor count. Average over both
assignments and all eight controllers within each map. Include extinct
islands as zero for each group. Use a two-sided paired t interval over
the 96 map differences. An interval wholly above zero supports the
prediction, wholly below contradicts it and overlap with zero leaves
it unresolved. The interval covers map variation for these controllers.
The measure combines differential survival and reproduction across and
within islands. It cannot identify a within-island competitive advantage
on its own. All other comparisons are exploratory.

Census rows record living counts, persistence and cumulative births,
deposit events, fees, stored and withdrawn energy by decision. The two
use columns split withdrawals by recipient trait. Balance equals stored
minus used. Occupancy averages population from decision 513 to census
with a zero placeholder at 512. Flip identifies the reversed assignment.

Run `GARDEN_WORKERS=8 bash collect.sh G008 --stage`. Completed controller
blocks resume under runs/G008. The six files include the protocol,
manifest, census, population means, contrasts and Field Note 34.
