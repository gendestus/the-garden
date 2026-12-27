# G003-I · The Second Knock

## The signal we erased only once

In G003-H the prediction held. In population 3405, changing the listener's
direction preferences added 0.0090 shared harvests per encounter on tick
two (paired 95% interval 0.0068 to 0.0113). The full first-action change
added 0.0972. Direction contributed about 9% under this ordering. The
larger change was how often listeners moved, stayed or tried to harvest.
Their mean probability of trying to harvest fell from 72.3% to 24.7%.

Then we followed those pairs. Take the sampled paths where the pair shared
a harvest at tick two with the target but did not share at tick two in the
comparison. How often did the same two agents share at that exact site
during ticks 3–32 in the comparison?

| Population | Eligible | Tick-two leads | Later same-site harvests |
|---|---:|---:|---:|
| 3405 | 492 | 58 | 51 |
| 3403 | 491 | 26 | 23 |
| Mixed | 400 | 19 | 11 |

Run `python catchup.py` to reproduce the counts and check the 63 published
mean differences. This is a retrospective subset selected by outcomes.
It counts gross leads and omits reversals. Mixed compares translation
with the raw foreign mark. The two native populations compare delivery
with silence. In both, we erased just **one** delivery. The sender could
still reach the listener again.

## Test on fresh islands

Use both native G003-B joint policies at update 2048, 512 candidate islands
each on split 161. Keep the G003-F encounter rule and matched random streams.
From a random start tick in 32–256, select one listener at random on the
first eligible tick with a live sender delivering the population's mark
(6 for 3405, 8 for 3403). Log misses with blank event fields.

Replay six futures for 32 decisions from the identical delivery state.
Erase messages only from this listener's inbox after normal routing.
No replacement speaker is selected. Leave other symbols intact. Later
means decisions 2 through 32 inclusive. The sender is identified by slot.

| Arm | First delivery | Later copies erased |
|---|---|---|
| natural | kept | none |
| silent | erased | none |
| once | kept | original sender |
| blocked | erased | original sender |
| others | erased | other senders |
| all | erased | any sender |

The primary contrast is **silent minus blocked in 3405**, measured in
shared harvests per eligible island through tick 32. A shared harvest
requires both agents to win at the same site on the same tick. Include
every eligible island, even if no later copy arrives. Predict a positive
difference. Use a two-sided paired island t interval at 95%. An interval
wholly above zero supports the prediction, wholly below contradicts it,
and one containing zero is inconclusive.

Explore earlier windows, 3403, and the other contrasts without multiplicity
adjustment. Compare natural with once to see whether repeats also help
after a successful delivery. Other speakers can differ in frequency and
timing. The others arm cannot establish speaker recognition.

For description only, freeze the tick-two lead subset from natural and
silent, then count same-site catch-up in each branch during ticks 3–32.
An earlier harvest in a branch is outside that window. Do not use this
selected subset to infer a causal effect. A benefit from repeats would
not show intentional retries or awareness of a missed signal.

Run `GARDEN_WORKERS=8 bash collect.sh G003-I --stage`.
The paths file stores shared [tick, site] pairs and later matching
[decision, source, erased] triples before filtering in each branch.
The manifest identifies the code and policies. Completed blocks resume
under runs/G003-I.
