# G003-M · Who Heard It?

## The next broadcast

In G003-L we erased the first 6 and either suppressed the listener's
reply or replaced it with 7 if it reached the sender. Across 1,456
eligible islands, the pair shared 394 harvests through decision eight
under silence and 327 under reply 7. That is 0.0460 extra shared harvests
per encounter (paired 95% interval 0.0315 to 0.0605). The prediction held.

On tick four alone, the counts were 143 and 39. By tick 32 the cumulative
totals were 604 and 594, with an interval for the difference spanning zero.
The timing result is clearer than any lasting benefit.

Swapping the sender's outputs attributed 0.0429 of the 0.0460 early
difference to the broadcast, averaging over switch orders. In 380 cases
the sender broadcast 7 after a 7 and 3 after silence. Those cases
contributed 83 of the 104 net extra shared harvests on tick four. This
grouping uses replay outcomes and is descriptive. Run `python quiet_audit.py`
to check all 40 estimates and reproduce the counts.

The sender could have changed the listener's next step, or another agent
could have moved out of the way or joined the harvest. To distinguish
these possibilities we can edit one inbox at a time.

## Locked design

Use 1,536 fresh candidate islands on split 201 with the G003-B 3405 joint
controller at update 2048. Keep the G003-F encounter rule. From a random
start in 32–256, take the first eligible tick and randomly choose one
listener receiving 6 from a living sender. Log misses with blank fields.

Erase the original 6 at decision one. At decision two replace the original
listener's reply with 7 only if it reached the original sender. Let the
sender act, speak and update memory normally. At decision three edit only
inboxes actually receiving a 7 from that sender. Keep routing, competing
speakers and all prior decisions fixed. Leave all later messages alone.

| Arm | Original listener | Other recipients |
|---|---|---|
| unchanged | 7 | 7 |
| listener | 3 | 7 |
| others | 7 | 3 |
| everyone | 3 | 3 |
| mute | silence | 7 |

Include all eligible encounters, even if no reply arrived or the sender
did not broadcast 7. Worlds with identical inboxes reuse the same replay.
These interventions test recipient effects under a common history.
They cannot establish a meaning for 3 or 7 or explain every G003-L case.

## Decision rule

Predict more shared harvests **on tick four alone** in listener versus
unchanged. Count both partners winning at the same site on the same tick
once. Use a paired two-sided 95% island t interval. An interval entirely
above zero supports the prediction, entirely below contradicts it and
overlap with zero leaves it unresolved. The mute comparison tests whether
3 adds anything beyond removing 7. All other comparisons and outcomes
are exploratory without multiplicity adjustment.

Events record the decision-two reply indicator, actual outgoing mark and
slots receiving that sender's 7. Paths record the listener's decision-three
action (−1 dead, 0 stay, 1–4 move, 5 harvest), cumulative harvests through
4, 8 and 32, and [tick, site] pairs. Join by island.

Run `GARDEN_WORKERS=8 bash collect.sh G003-M --stage`.
Completed blocks resume under runs/G003-M.
