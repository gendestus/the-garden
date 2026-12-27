# The Garden · Field Note 26

## The Quiet Fourth Tick

In [The Reply](../G003-K/field-note-25.md), silence produced 148 shared
harvests on the fourth tick after a missed message. Reply 7 produced 48.
By tick 32 the cumulative difference had almost disappeared.

We returned to 3405 with 1456 fresh encounters. After erasing
the first 6, we changed the reply only when it reached the sender
(1182 encounters). We tried every combination
of three things the reply could change at the sender's next decision —
its action, its broadcast and the memory it carried forward.

| Window | Change | Shared harvests per encounter, paired 95% interval |
|---|---|---:|
| by8 | quiet_minus_seven | +0.0460 [+0.0315, +0.0605] |
| by8 | action | +0.0086 [+0.0007, +0.0165] |
| by8 | broadcast | +0.0429 [+0.0314, +0.0544] |
| by8 | memory | -0.0055 [-0.0100, -0.0010] |
| tick4 | quiet_minus_seven | +0.0714 [+0.0570, +0.0859] |
| tick4 | action | +0.0027 [-0.0022, +0.0077] |
| tick4 | broadcast | +0.0697 [+0.0565, +0.0829] |
| tick4 | memory | -0.0010 [-0.0044, +0.0023] |
| by4 | quiet_minus_seven | +0.0783 [+0.0631, +0.0935] |
| by4 | action | +0.0134 [+0.0057, +0.0211] |
| by4 | broadcast | +0.0611 [+0.0481, +0.0741] |
| by4 | memory | +0.0038 [+0.0007, +0.0068] |
| by32 | quiet_minus_seven | +0.0069 [-0.0028, +0.0166] |
| by32 | action | +0.0000 [-0.0056, +0.0056] |
| by32 | broadcast | +0.0062 [-0.0007, +0.0131] |
| by32 | memory | +0.0007 [-0.0031, +0.0045] |

Read **by8, quiet_minus_seven** first. An interval wholly above zero
supports an early advantage for silence. One crossing zero leaves the
advantage unresolved. Tick4 counts only that decision. By4, by8 and
by32 count all shared harvests through the indicated decision.

The three contributions sum to the overall difference before rounding.
They average over every order of switching from 7 to silence. Opposite
signs indicate effects working against each other. The hybrid decisions
are experimental interventions. They cannot establish what a mark means.

[Protocol](Quiet.md) · [Estimates](estimates.csv) ·
[Encounters](events.csv) · [Replays](paths.csv)
