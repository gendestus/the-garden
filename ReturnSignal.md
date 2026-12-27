# G003-J · Return Signal

## Two ways to get a second message

After we erased the first delivery in G003-I, allowing the original sender's
later copies produced 218 shared harvests versus 205 through tick 32 in
3405. That is 0.0265 more per eligible island (paired 95% interval 0.0050
to 0.0480). The exploratory 3403 comparison was 137 versus 117.

The story that prompted the experiment held up less well. Among the
47 early leads in 3405, 43 pairs caught up at the same site with repeats
and 44 without. In 3403 the counts were 33 and 24 out of 36. Those subsets
depend on outcomes. We cannot generalize their differences to all islands.

Then we counted later copies delivered from that sender to that listener,
leaving all subsequent communication alone. Run `python repeat_audit.py`
to reproduce these counts and verify the G003-I estimates.

| Population | First delivery | Decision 2 | Decision 3 | Total, decisions 2–32 |
|---|---|---:|---:|---:|
| 3405 | kept | 75 | 13 | 461 |
| 3405 | erased | 75 | 58 | 560 |
| 3403 | kept | 186 | 179 | 2289 |
| 3403 | erased | 186 | 172 | 2301 |

A listener who misses the message might stay close enough to hear another.
Or its response might change what the sender broadcasts. We can separate
these possibilities at the first opportunity for feedback.

## Locked test

Use split 171, 512 candidates per native G003-B joint controller at
update 2048. Reuse the G003-F encounter rule, one random eligible listener
on the first qualifying tick from a random start in 32–256. Log misses.
Match the two worlds on all random streams. Change only the first delivery
to the listener, keeping it intact or erasing it.

1. At decision one, agents act simultaneously. Check that the sender emits
   the same mark or silence and stores identical memory in both worlds.
2. At decision two the sender can observe changes. Measure its probability
   of emitting the original mark, including the probability of speaking.
   Count dead senders as zero. Record sampled speech as a cross-check.
3. In a separate copy force just this broadcast at decision two. Keep the
   other speakers, actions, routing ties and listener survival unchanged.
   Record whether it reaches the listener for decision three. Multiply
   this indicator by the probability of sending to integrate over the
   sender's speech draw. Verify sampled deliveries against this gate.

**Primary prediction.** In 3405, erasure increases the probability of
sending mark 6 at decision two. Average erased minus intact over every
eligible island, without filtering on subsequent survival or reception.
Use a paired two-sided 95% t interval across islands. A wholly positive
interval supports the prediction, a wholly negative one contradicts it,
and overlap with zero leaves it unresolved.

## Exploratory diagnostics

Let p be send probability and g the forced delivery indicator. The change
in p × g equals the change in p times mean g (voice_part) plus the change
in g times mean p (route_part), using the two worlds within each island.
The route includes competing speakers, range, ties and survival.

Separately, exchange only the sender's incoming symbol at decision two.
In probes.csv, ab is the intact scene with the erased world's inbox and ba
the converse. Average the effect of changing the inbox in each scene
(inbox_part). The remainder of the send change is other_part. These
synthetic combinations diagnose the controller and may be unusual in play.
They do not identify intentional replies. The inbox can contain any sender's
message. The reply indicator records a delivery from the listener to the
sender at decision two, regardless of symbol. Distance is Manhattan distance
before decision two. All diagnostics and 3403 results are exploratory.

Run `GARDEN_WORKERS=8 bash collect.sh G003-J --stage`. Completed blocks
resume under runs/G003-J. The manifest identifies the policies and code.
