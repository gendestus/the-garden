# G003-L · The Quiet Fourth Tick

## The reply that never arrived

In G003-K we asked whether a 7 helped two partners recover from a lost
6. It certainly got the sender talking again. With reply 7, the chance of
another 6 was 20.94%, compared with 4.67% for reply 3. But erasing the
reply entirely gave 20.24%. That makes a different reading plausible.
Perhaps 3 suppresses repetition and 7 leaves it close to the silent baseline.

Our primary prediction concerned shared harvests through tick eight.
Reply 7 gained 16 over reply 3 across 1,450 eligible encounters. The
paired difference per island was +0.0110 (95% interval −0.0030 to
+0.0251), leaving the prediction unresolved. Intercepting the next 6
reduced the gap by nine harvests in an exploratory comparison.

Then we looked at the silent control. These are counts after the initial
loss, with the intervention restricted to replies reaching the sender.

| Reply | Tick 4 alone | Through tick 8 | Through tick 32 |
|---|---:|---:|---:|
| Unchanged | 56 | 328 | 608 |
| 3 | 51 | 300 | 580 |
| 7 | 48 | 316 | 611 |
| Erased | 148 | 393 | 607 |

The early difference between silence and 7 was concentrated in one tick.
By tick 32 the totals were close. We cannot conclude that each pair caught
up or that longer-term outcomes are equivalent. Run `python reply_audit.py`
to check the 83 published contrasts and reproduce this table.

## Locked replication

Use the 3405 joint controller at update 2048 and 1,536 fresh candidate
islands on split 191. Keep the G003-F selection rule, a random start from
32 to 256 and one randomly chosen eligible listener on the first qualifying
tick with a live sender of 6. Log misses. Erase that 6 at the listener.
At decision two, intervene only if that listener's message reached the
original sender. Replace it with 7 or erase it after routing. Include all
eligible islands, even those with no reply.

Primary comparison is **silence minus 7 in shared harvests through tick
eight**. Both agents must win at the same site on the same tick. Predict
a positive difference. Use a paired island t interval at 95%. A wholly
positive interval supports the prediction, a wholly negative one
contradicts it and overlap with zero leaves it unresolved. This tests a
new prediction motivated by the exploratory control in G003-K.

## What changes at the sender?

Draw the two decisions with the same random numbers. Exchange three outputs
of the sender at decision two in all eight combinations. In paths.csv the
mask sums the values of the outputs taken from the silent branch.

| Value | Output |
|---:|---|
| 1 | Requested action, including staying or attempting to harvest |
| 2 | Outgoing mark, including silence, affecting all recipients |
| 4 | Updated memory carried into the next decision |

Mask 0 reproduces reply 7. Mask 7 reproduces silence. Other agents make
identical decisions before the exchange. Apply normal collisions, harvests
and routing, then let the islands run freely. Reuse identical combinations.
Action codes 0–5 mean stay, north, south, west, east and harvest. Raw is
the sender's inbox before editing. Shared events are [tick, site] pairs.

Compute each contribution by averaging the gain from switching that output
over all six possible switch orders (Shapley values). The sum must equal
the full difference on every island. Also report switching each component
first (alone) and last. Interactions can make those estimates differ.
All component analyses, tick four alone and cumulative windows through
four and 32 are exploratory. Hybrid decisions can fall outside natural play.

Run `GARDEN_WORKERS=8 bash collect.sh G003-L --stage`. Blocks resume under
runs/G003-L. The manifest records code, policy digest and software versions.
