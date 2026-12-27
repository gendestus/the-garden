# G003-N · In the Wild

## Who heard it?

G003-M started with a lost 6 and set the listener's reply to 7 if it
reached the sender. Then we changed who heard a 3 in place of the
sender's next 7. That 7 reached the listener in 927 of 1,456 encounters.
All 1,456 count in each comparison.

| Recipient of the change | Tick 4 only | Through 8 | Through 32 |
|---|---:|---:|---:|
| None | 36 | 339 | 600 |
| Listener | 176 | 416 | 596 |
| Others | 41 | 340 | 601 |
| Everyone | 183 | 419 | 597 |
| Listener, erased instead | 60 | 357 | 597 |

Editing the listener's inbox gained 140 shared harvests on tick four,
or 9.62 percentage points (paired 95% interval 8.10 to 11.13). No
tick-four successes were lost in these paired replays. In 115 gains the
listener switched from trying to harvest to requesting an eastward step.
In 21 it requested a westward step instead. In four it requested west
in both worlds. These are requested actions and may be blocked.

Run `python audience_audit.py` to verify the 36 paired estimates and
reconstruct these transitions. The listener comparison was primary.
The small gain from changing other recipients is exploratory. The early
advantage was no longer clear at 32 decisions.

## Does 3 work in ordinary exchanges?

The earlier test gave the pair an unusual history. This time there is
no intervention before the focal delivery. Use the published G003-B
joint 3405 controller at update 2048. Assign 3,072 fresh islands on
split 211 by index modulo three to seek 3, 7 or 6 respectively. Each
cohort has 1,024 candidates. Keep the G003-F random start in 32–256
and search through tick 384. On the first tick with an eligible
delivery of the assigned mark from a live sender, choose one eligible
listener uniformly. Log misses with blank event fields.

Replay each selected moment four times. Place 3, 7, 6 or silence (0)
in that listener's inbox after routing. One arm preserves the actual
delivery. All later communication proceeds freely. Match random draws
and keep the same sender and listener for scoring.

**Primary prediction.** Where 3 arrived naturally, keeping it will
produce more shared harvests on the second decision after delivery
than replacing it with 7. This aligns with tick four in G003-M because
the edited inbox was read at decision three. Count a shared harvest
when both partners win at the same site on the same tick. Use a
two-sided 95% paired island t interval for 3 minus 7. A wholly positive
interval supports the prediction, a wholly negative one contradicts
it and overlap with zero is inconclusive.

Other contrasts and windows are exploratory. In particular, compare
3 with silence to distinguish helping from avoiding harm, and with 6
to test whether two marks that prompt movement have similar outcomes.
No equivalence claim follows from a small difference. The cohorts
sample different contexts from a single population.

Join events and paths by island. Raw and target both denote the
original mark. Heard is the intervention. Action codes 0–5 denote
stay, north, south, west, east and harvest. Shared events are [tick, site].
Run `GARDEN_WORKERS=8 bash collect.sh G003-N --stage`.
Completed blocks resume under runs/G003-N.
