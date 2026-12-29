# M1 design review · Can one resident express the forager's choices?

[Field Note 41](../artifacts/M1-pilot/field-note-41.md) left M1 open.
This is a static review of the pilot code. No new run or gate change.

## A three-state counterexample

Consider one resident with no food underfoot and exactly one vacant
adjacent cell. Keep terrain, ground food and neighbors identical.
The [script](../garden_agency/pilot.py) gives these decisions.

| Energy | Food carried | Script | Reason |
|---:|---:|---|---|
| 15 | 0 | Move | Nothing to eat |
| 16 | 1 | Eat | Has food at the eating threshold |
| 17 | 2 | Move | Above the eating threshold and below the budding threshold |

The [policy](../garden_agency/batch.py) includes eat and that same move
in its menu in all three states. It scores even an empty-handed eat.
Fix one genome. Let D be the eat score minus the move score. With the
other features held constant, D is a constant plus a weighted sum of
energy and inventory. The middle observation is the exact midpoint of
the other two, even after scaling. Consequently

    D(16,1) = (D(15,0) + D(17,2)) / 2

If moving outranks eating at both ends, eating cannot outrank moving
in the middle. Softmax preserves that ordering. A lucky sequence of
samples can still match the three choices. No amount of training can
give this policy the required strict preferences simultaneously.

This is a limitation of a single resident's decision rule on valid
inputs. We have no frequency estimate for these states in the pilot.
Other strategies could beat the script. This proof cannot explain the
7.46-resident deficit or the concentration of founder families.

## Proposed single follow-up · Does nonlinear scoring help?

Compare the existing linear scorer against a small nonlinear scorer
trained from scratch. Give the latter the same seven observations per
action, eight shared hidden ReLU units and seven verb-specific linear
outputs. Score only the applicable verb for each candidate. That is
8 × (7 + 1) + 7 × (8 + 1) = 127 weights and biases per resident.
Rectification allows a middle peak, for example by subtracting the
absolute distance of inventory from one. No scripted thresholds, teacher
actions or hand-tuned weights enter training.

Pair both training arms on fresh geography and evaluation maps. Hold
physics, mutation schedule, training episodes, roster selection, scripted
comparator and the original gate fixed. Compare at equal episode counts
and report wall time separately. This tests the proposed architecture
as a package. Parameter count and the scale of mutation effects also
change. A positive result cannot isolate nonlinearity alone.

Before spending a full training budget, require fixture tests of the
three rankings, fair initialization checks and a runtime estimate.
A future implementation PR must lock seeds, initialization, paired
analysis and predictions before execution. No reuse of pilot holdouts
for selection. No additional training arms or post-hoc checkpoint picks.

The primary decision remains whether the new residents sustain 58/64
worlds through tick 2,048 and exceed scripted mean occupancy. Compare
against the linear arm descriptively even if both fail. The script
averaged 95.906 of 96 in the first pilot. More expressive scoring can
still fail that demanding gate. Only a successful pilot warrants a
separate fresh-map confirmation.
