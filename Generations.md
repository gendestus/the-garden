# G005 · After the Founders

## What the lean season taught us

In G004 we took away every source of food that an inhabitant could
harvest alone for 96 decisions. With ordinary communication, average
remaining lifetime fell from 233.44 to 197.28 ticks per original
inhabitant across the eight single-policy populations.

We predicted that losing communication would hurt more during scarcity.
The measured benefit of delivery over blocking was 5.90 ticks under
normal conditions and 2.93 during the shock, including recovery.
The change was −2.97 ticks with a 95% interval of −9.20 to +3.26.
That leaves the prediction unresolved. Five of eight changes were negative.

A different pattern stood out. Across the 28 mixed communities with
communication intact, remaining lifetime averaged 193.36 ticks normally
and 156.75 with the shock. Both were about 40 ticks below the respective
single-policy averages. The groups used different maps and repeated
founders. This descriptive comparison cannot identify a language barrier.

Run `python season_audit.py` to verify the 13,824 island histories against
the published contrasts and summary. See [Field Note 30](https://github.com/gendestus/the-garden/blob/main/artifacts/G004/field-note-30.md).

## A world that outlives its founders

We now ask whether that gap persists after every founder is gone.
Use the eight frozen G003-B joint policies at update 2048. Each of 64
map and random-stream replicates (seed 5000, split 5010, index 0)
hosts all eight single-policy populations and all 28 pairs, under
intact or blocked delivery throughout. That is 4,608 histories of
2,048 decisions. Each starts with 16 randomly placed inhabitants.
Mixed populations start eight and eight, lower seed in slots 0–7.
Use normal Commons food throughout. No seasonal shock in this test.

### Inheritance rules

* Each inhabitant ages one tick per decision alive. Remove it after
  its 512th decision, following harvest and message transmission.
* Every 16 decisions, after deaths, allow at most one birth per island
  if a slot is vacant. Consider living parents with at least 80 energy
  in random order. Take the first with a free cardinal neighbor,
  trying directions in a random order shared within that island's census.
* Transfer 40 energy from parent to child. Put the child in the first
  vacant slot at that neighboring position with zero age, empty inbox
  and zero memory. Inherit the parent's founder family and fixed policy.
  The child acts next tick. No immigration, mutation or resurrection.
* Births use a separate random stream. Inhabitants cannot choose to
  reproduce. These rules model demographic turnover. They do not
  implement teaching, kin recognition or learning.

### Primary prediction

With communication intact, mixed islands will support fewer inhabitants
after founder turnover. For each map, average living population after
each decision from 513 through 2048, including zero after extinction.
For each pair subtract the mean of its two single-policy controls on the
same map. Average the 28 differences **within each map**. Report a
two-sided 95% paired t interval over 64 map differences. A wholly negative
interval supports the prediction, a wholly positive one contradicts it,
and overlap with zero is inconclusive. This measures map uncertainty for
the fixed eight policies. It cannot generalize to all possible founders.

The blocked comparison, difference between channel gaps, coexistence,
extinction, family richness and production are exploratory. A gap with
blocked delivery could reflect incompatible movement or harvesting.
An intact-channel gap alone does not establish why the groups differ.

### Reading the files

Census rows are taken every 512 decisions after births. Occupancy is
the running post-founder mean, set to zero at the first census. Alive
is the current headcount. Births, meals and joint harvests accumulate
from the beginning. Depth is the maximum generation ever reached
(founders are zero). Families counts surviving original lineages.
A and B count living carriers of the two policies. In single-policy
communities all carriers count toward A. Persist and both_policies are
fractions of all maps at decision 2048. Extinct islands remain included.

Run `GARDEN_WORKERS=8 bash collect.sh G005 --stage`. Completed community
blocks resume under runs/G005. The bundle includes this protocol, the
manifest, census, communities, contrasts and Field Note 31.
