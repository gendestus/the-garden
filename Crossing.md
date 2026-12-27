# G006 · The Crossing

## What survived the founders?

In G005, a mixed island averaged 3.59 inhabitants after founder turnover.
The matched single-policy controls averaged 4.07. The difference was
−0.479 residents (95% interval −0.827 to −0.131). The primary prediction
held. Blocking communication throughout left a gap of −0.439. The
difference between those gaps was −0.040 [−0.442, +0.362]. This gives
us little basis for attributing the gap specifically to incompatible
signaling. The intervals describe map variation for eight fixed policies.

With ordinary communication, we counted all 1,792 mixed islands at each
census, including those that had already emptied.

| Decision | Inhabited | Both policies present |
|---|---:|---:|
| 512 | 1,662 | 962 |
| 1,024 | 1,086 | 164 |
| 1,536 | 705 | 43 |
| 2,048 | 507 | 14 |

At the end, 493 islands retained just one policy and 1,285 had no
inhabitants. Even among the 160 surviving single-policy islands, only
25 retained multiple founding families. Demographic chance and the
birth rules could eliminate lineages without any behavioral advantage.
Run `python generations_audit.py` to check the G005 tables.

## What if people could cross between islands?

We now start each population on its own island. The question is whether
moving two residents once can leave more communities alive long after
the travelers themselves have died.

Use the G005 Commons, frozen G003-B update 2048 policies, ordinary
communication and all G005 aging and energy-funded birth rules. Use
48 independent two-island map pairs (seed 6000, split 6010, index 0).
Each region hosts each of 28 different-policy pairings and eight
same-policy controls. Alternate policy placement by region parity.
Replay each region with and without a crossing, matching initial
conditions and random draws by slot. This gives 3,456 regional histories.

After decision 512 and births, record the census. Designate the larger
island as donor (first island on ties). In the crossing arm only, if
the difference is at least four residents, move two uniformly sampled
donor residents to the first two vacant slots on the smaller island.
Choose a random vacant east-west adjacent pair in the central 18 by 18
starting area. Preserve age, energy, policy, family, generation and
memory. Clear in-transit inboxes. No food, energy or new residents are
created. An empty destination is eligible. Close the route permanently.
This is imposed relocation, not a learned decision to travel.

## Primary prediction

At decision 2048, the crossing arm will have more occupied islands per
region (0–2) than the closed arm. Include regions without a transfer.
Average paired differences over the 28 different-policy pairs within
each map pair. Use the 48 resulting differences for a two-sided 95%
paired t interval. A wholly positive interval supports the prediction,
a wholly negative one contradicts it, and overlap with zero is
inconclusive. Generalization is limited to these controllers and rules.

All other analyses are exploratory. Distinguish the number of occupied
islands from total residents. Examine both sides of the transfer and
the eight same-policy controls. At the destination, migrant_line and
local_line count residents by island of ancestry. Both_origins counts
islands with both ancestries, even when policies are identical.
Repopulated indicates an initially empty destination now occupied.
Moves is cumulative since the pre-transfer census. Meals and joint
harvests are regional totals since the start. Census rows join on a,
b, region and tick across arms. At decision 2048 only descendants
can carry the travelers' ancestry.

Run `GARDEN_WORKERS=8 bash collect.sh G006 --stage`. Cache blocks
resume under runs/G006. The protocol, manifest, censuses, community
means, contrasts and Field Note 32 are staged together.
