# The Garden · Field Note 27

## Who Heard It?

In [The Quiet Fourth Tick](../G003-L/field-note-26.md), the strongest
clue was a change in what the sender broadcast next. But a broadcast
can reach several neighbors. Which of them mattered?

After the original 6 went missing, we set the listener's reply to 7 if
it reached the sender. Across 1456 eligible encounters the sender's
next 7 reached the listener in 927 and at least one other agent in
183. These groups can overlap. We changed that 7 into a 3 for the
listener, others or everyone who heard it. Mute erased it for the listener.

| Comparison | Outcome | Paired difference and 95% interval |
|---|---|---:|
| listener − unchanged | tick4 | +0.0962 [+0.0810, +0.1113] |
| listener − unchanged | by4 | +0.0845 [+0.0692, +0.0998] |
| listener − unchanged | by8 | +0.0529 [+0.0399, +0.0659] |
| listener − unchanged | by32 | -0.0027 [-0.0113, +0.0058] |
| listener − unchanged | move3 | +0.3104 [+0.2866, +0.3342] |
| listener − unchanged | eat3 | -0.3104 [-0.3342, -0.2866] |
| others − unchanged | tick4 | +0.0034 [+0.0004, +0.0064] |
| everyone − unchanged | tick4 | +0.1010 [+0.0855, +0.1165] |
| everyone − others | tick4 | +0.0975 [+0.0823, +0.1128] |
| listener − mute | tick4 | +0.0797 [+0.0657, +0.0936] |
| mute − unchanged | tick4 | +0.0165 [+0.0082, +0.0247] |

The first row tests whether changing only what the listener heard helped
the pair share a harvest on tick four. A positive interval supports this
prediction. An interval containing zero leaves it unresolved. All eligible
islands count. The by rows count cumulative shared harvests. Move3 and
eat3 measure the listener's movement and harvest requests on decision three.

[Protocol](Audience.md) · [All estimates](estimates.csv) ·
[Events](events.csv) · [Replays](paths.csv)
