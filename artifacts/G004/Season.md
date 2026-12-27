# G004 · The Lean Season

Does communication help whole communities survive a temporary loss of
food that individuals can harvest alone?

## Design

Use all eight published G003-B joint controllers (3401–3408, update
2048), frozen. Evaluate each alone and every unordered pairing with
eight inhabitants of each type in random initial positions. No translation,
retraining or explicit cooperation reward. The 36 community types each
receive 64 islands on split 401, keyed by the two controller seeds.
Each island has six matched histories, for 13,824 trajectories.

Use the existing 512-tick Commons rules. Everyone starts with full
communication. After 64 decisions, in the lean condition, make all
12 single-agent sites unavailable for 96 decisions. They all return
at decision 161. Leave the two- and three-agent sites unchanged.
In normal conditions the food schedule continues without interruption.

Cross each food schedule with three delivery conditions on decisions
65–160. Preserve messages, block them, or shuffle marks among living
speakers within the island before routing. Speech remains free. A mark
is read one decision after emission, so apply the routing change one
step earlier. Restore ordinary delivery for decisions 161–512.
Use matched random streams across conditions. Keep all islands, including
early extinctions. Controllers can respond through behavior and memory
but cannot update their weights.

## Primary test

Life is the number of decisions 65–512 each original inhabitant ends
alive, averaged over all 16 starting slots. Dead inhabitants contribute
zero thereafter. Within each single-population controller, average
matched differences over islands. The primary contrast is

    (lean delivered − lean blocked) − (normal delivered − normal blocked)

Predict a positive change. Weight each of the eight controllers equally.
Report a two-sided 95% Student t interval across the eight controller
contrasts (7 degrees of freedom). A wholly positive interval supports
the prediction, a wholly negative interval contradicts it, and overlap
with zero leaves the direction unresolved. Inspect both absolute benefits
before claiming communication helped survival. With eight training seeds
the interval is approximate and sensitivity to individual seeds matters.

## Secondary measures

Report living counts at eight checkpoints, extinction by the end, meals
and joint harvests since the intervention. Shuffling tests sensitivity
to which active speaker supplied a symbol. Mixed communities reuse
founders, so report their 28 contrasts descriptively without treating
them as independent populations. All secondary results are exploratory.

This tests resilience under one specific change in resource availability.
It cannot establish stable institutions, personal relationships or new
learning. Use the population results to decide whether subsequent work
should focus on adaptation or on maintaining coordination under change.

Run `GARDEN_WORKERS=8 bash collect.sh G004 --stage`. Completed community
blocks resume under runs/G004. The collector stages the protocol, manifest,
island records, community contrasts, summary and Field Note 30.
