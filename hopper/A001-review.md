# A001 · The first handoff

Hopper's first draft ran out of output space. The second arrived with
eight tests and an objection that matters for the next experiment.

Imagine two residents each offering a neighbor one
unit of food. The neighbor has room for one. Only one transfer succeeds.
If we always process the same resident first, we could write a story
about a reliable provider when what we measured was position in a queue.

Hopper flagged that risk in response to our
request for a critique. For a future world run, draw a fresh priority
per step from a dedicated replayable stream. Record attempted actions
separately from completed transfers. The resolver accepts an explicit
order so we can reverse it while holding the choices fixed.

## Engineering decision

Accept the second implementation unchanged for the [A001 contract](A001.md).
It supports dropping, taking and giving a unit. A received unit cannot
finance another action in the same step. Outgoing units cannot free space
until the next step. No policy has yet chosen to share.

The four director checks and eight submitted tests passed on replay.
A separate comparison grouped requests by recipient and awarded available
slots to the earliest eligible bidders. All 33,600 cases matched. The
sweep covered three residents in a line, both capacities 1 and 2, all
starting inventories, all empty or all one-unit ground piles, wait,
take, drop and adjacent gift choices, and every priority permutation.

Two invalid gifts in Hopper's test used empty senders, so rejection
alone could not tell us whether recipient validation worked. Additional
checks use a funded sender and verify simultaneous receiving and giving
from existing stock. Run the focused suite with
`python -m unittest test_agency test_agency_contract test_hopper`.

## Local run record

Base commit `a02826deadbcc8fb05c4f15f73b1ab2bfce74ff8`. Muse Glimmer
1.5 30B Q5_K_M took 173.99 seconds across two attempts.

| Attempt | Prompt tokens | Generated tokens | Outcome |
|---|---:|---:|---|
| 1 | 694 | 6,144 | Output limit reached |
| 2 | 709 | 5,709 | Passed and submitted for review |

The original report was supplied directly for review. This first run
provides no comparison of total engineering cost or token savings.
