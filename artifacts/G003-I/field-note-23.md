# The Garden · Field Note 23

## The Second Knock

In [Which Way?](../G003-H/field-note-22.md), we erased one signal. In 51
of 58 early leads in population 3405, the pair still ate together at the
same site later in the silent replay. We had left the sender free to try again.

This time both columns start with the first delivery erased. In the first,
all later messages get through. In the second, we remove every later copy
of that mark from that sender to that listener through decision 32.

| Population | Outcome | Islands | Repeats allowed | Repeats blocked | Difference and 95% interval |
|---|---|---:|---:|---:|---:|
| 3405 | by32 | 490 | 0.445 | 0.418 | +0.027 [+0.005, +0.048] |
| 3405 | by4 | 490 | 0.186 | 0.169 | +0.016 [+0.005, +0.028] |
| 3405 | by8 | 490 | 0.276 | 0.229 | +0.047 [+0.028, +0.066] |
| 3405 | by16 | 490 | 0.353 | 0.308 | +0.045 [+0.023, +0.067] |
| 3405 | catchup | 47 | 0.915 | 0.936 | -0.021 [-0.096, +0.053] |
| 3403 | by32 | 494 | 0.277 | 0.237 | +0.040 [+0.016, +0.065] |
| 3403 | by4 | 494 | 0.101 | 0.047 | +0.055 [+0.034, +0.076] |
| 3403 | by8 | 494 | 0.162 | 0.077 | +0.085 [+0.059, +0.111] |
| 3403 | by16 | 494 | 0.229 | 0.162 | +0.067 [+0.040, +0.093] |
| 3403 | catchup | 36 | 0.917 | 0.667 | +0.250 [+0.081, +0.419] |

The by32 row for 3405 is the primary test. It counts shared harvests per
eligible island through tick 32. A wholly positive interval supports a
benefit from later deliveries after the first was missed. An interval
including zero leaves that benefit unresolved. Earlier windows show timing.

Catchup is a fraction among cases where only the natural pair shared at
tick two. Did the pair share that same site during ticks 3–32? This subset
depends on replay outcomes and is descriptive. Rows are omitted if empty.
A repeat can help without the sender knowing whether anyone heard it.

[Protocol](SecondKnock.md) · [All comparisons](estimates.csv) ·
[Encounters](events.csv) · [Delivery and meal records](paths.csv)
