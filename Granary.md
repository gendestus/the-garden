# G007 · The Granary

## The crossing, one lifespan later and beyond

In G006 we moved two residents from a larger island to a smaller one
when their populations differed by at least four. Of 1,344 different-policy
regions, 577 qualified. We counted every region in both arms.

| Occupied islands at decision 2,048 | Closed | Crossing | Net |
|---|---:|---:|---:|
| Sending side | 453 | 408 | −45 |
| Receiving side | 275 | 297 | +22 |
| Total | 728 | 705 | −23 |

The primary change was −0.017 occupied islands per region, with a 95%
interval of −0.059 to +0.025. We predicted a gain. The data leave the
direction unresolved. The sending and receiving comparisons are exploratory.

At the final census, 22 of the 577 destinations still carried migrant
ancestry. None retained both origins. Only one previously empty destination
was occupied. The 22 destinations with migrant descendants and the net
gain of 22 occupied destinations are different measures. The matching
numbers alone do not establish which islands benefited.

Matched replays show 61 destinations occupied only with migration and
39 occupied only without it. Of the 61, just 19 still carried migrant
ancestry. In the other 42, only local descendants remained.

Run `python crossing_audit.py` to check the G006 census and contrasts.

## A resource that outlives its producer

The G005 world discards any harvest energy above an individual's cap of
100. What if those resources stayed where they were produced? We return
to isolated G005 islands with the original lifetime, births and frozen
G003-B joint policies. No migration. Use all eight single-policy groups
and 28 equal mixtures on the same 48 map and random-stream replicates
(seed 7000, split 7010, index 0). Each island runs 2,048 decisions.

After regular movement, harvesting and mortality, each site can serve
one living visitor in its harvest zone with energy 1–24. Random priority
breaks ties independently of movement. Transfer up to 24 units from
existing stock, even if the site is unripe. Then credit the energy that
would have exceeded the personal cap at that site. Simultaneous harvesters
can each contribute. Births follow. Reserves do not decay. They are
invisible to controllers and never resurrect dead agents.

| Arm | Rule |
|---|---|
| discard | Original G005 waste rule |
| keep | Keep reserves at their original sites |
| clear | As keep, but discard all reserves once after decision 512 |
| scatter | As keep, but permute the 36 site balances once after decision 512 |

After the one-time change, local storage resumes in all three storage
arms. Legacy_used counts withdrawals from the opening balance after
turnover, spent before newer deposits. These reserves may include food
from early offspring. We cannot infer a specific donor, deliberate
generosity or a learned institution.

## Locked prediction

I predict higher average living population in keep than discard across
mixed communities during decisions 513–2048. Include zeros after extinction.
Compute the paired difference for each map, averaging equally across its
28 mixtures. Use a two-sided 95% paired t interval across the 48 maps.
An interval wholly above zero supports the prediction, one wholly below
contradicts it, and overlap with zero is inconclusive. The interval
describes variation for this fixed policy panel.

All remaining contrasts are exploratory. Keep versus clear isolates the
value of the balance present at turnover. Keep versus scatter tests its
placement. Persist means inhabited at census. Occupancy is the running
post-founder average (zero placeholder at 512). Births and energy flows
are cumulative. Stored minus used minus removed must equal balance for
every island. Families counts surviving founder lines.

Run `GARDEN_WORKERS=8 bash collect.sh G007 --stage`. Completed blocks
resume under runs/G007. The release includes the protocol, manifest,
census, community means, contrasts and Field Note 33.
