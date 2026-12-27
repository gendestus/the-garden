# G003-K · The Reply

## What came back

In G003-J, we erased the first mark 6 from the listener's inbox. The
sender had no direct way to see our edit. One decision later, its chance
of broadcasting another 6 rose from 4.28% to 15.54% across 487 encounters.
The paired change was +11.26 percentage points (95% interval +9.38 to
+13.15). In 3403 the exploratory change for mark 8 went the other way,
from 49.84% to 48.63%.

In 3405 the sender's inbox accounted for 11.07 points of the change under
the G003-J swap analysis. And one particular exchange stood out. In 267
encounters, the listener reached the sender in both worlds. It replied
with 3 when the first mark arrived and 7 when we erased it. Those cases
contributed 10.40 points to the overall inbox effect. One additional
3-to-7 switch involved a different source. Run `python feedback_audit.py`
to check the published estimates and counts.

It is tempting to gloss 3 as “got it” and 7 as “say it again.” But a
controller can produce this pattern by reacting to whatever it hears.
If a 7 brings another 6, does that actually help the pair eat?

## Locked design

Use the 3405 joint policy at update 2048 from G003-B. The observed reply
pattern motivates focusing on this policy. Use 1,536 fresh candidate
islands on split 181. Follow the G003-F selection rule with a random start
from 32 to 256, first eligible tick and one randomly chosen eligible
listener receiving 6 from a live sender. Log misses with blank fields.
Keep random streams matched. Each eligible island contributes once per
comparison regardless of whether a reply arrives.

1. At decision one, either erase the original 6 or leave it intact.
2. At decision two, check who reached the original sender. Only if the
   original listener reached it, replace that single incoming mark with
   7, 3 or silence. Also preserve a natural branch. Keep other speakers
   and all other recipients untouched. Record the sender's probability
   of broadcasting 6 and the sampled outcome.
3. For each 7 and 3 branch, also replay a cut version. If the original
   sender's 6 reaches the original listener at decision three, erase
   just that delivery. Leave all subsequent decisions free.

The substitutions operate after routing. They do not change the
listener's decision-one action or insert a reply where none existed.
Identical inboxes within a first-delivery condition reuse the same path.

## Decision rule

Primary comparison is **seven minus three after initial erasure**, counting
shared harvests through decision eight. Both partners must win at the same
site on the same tick. I predict a positive difference. G003-I showed an
early repeat benefit at this horizon. Use a two-sided 95% paired island
t interval. An interval wholly above zero supports the prediction, one
wholly below contradicts it, and overlap with zero leaves it unresolved.

All remaining comparisons are exploratory, without multiplicity correction.
The gap lost on cut is (seven − three) − (seven_cut − three_cut) within
each island. A positive value indicates that intercepting the next 6
reduces the advantage of 7. Actions, memory and other recipients can also
change after a reply. The interaction compares the seven-minus-three gap
after loss with the same gap after receipt. Neither contrast establishes
intent, a universal meaning or an ability to identify the other speaker.

In paths.csv, reply identifies the source, raw is the original sender
inbox before substitution, and inbox is its final value. Sent counts a
repeat 6, arrived counts delivery to the listener before interception
and heard counts receipt afterward. Shared events are [tick, site] pairs.
The event file and paths join on island. The manifest identifies the
code, policies and split. Run `GARDEN_WORKERS=8 bash collect.sh G003-K --stage`.
Completed blocks resume under runs/G003-K.
