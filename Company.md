# G002-C · The Company We Keep

A crowd around a meal could show you where to eat, stand in your way, or finish lunch before you arrive. Which of those consequences matters to an inhabitant of [The Long Winter](Winter.md)?

## One focal inhabitant

Freeze all 72 published controllers. Test each in its training layout and site count on 48 new islands. The original speech price labels training history. Silence everyone and charge nothing. Follow slot zero for up to 512 ticks with the original survival, energy, crop, action and 32-tick regrowth rules. Keep starts, food, and the focal action draws paired across conditions. Training and evaluation use separate random streams.

Fifteen scripted bodies persist for the episode. Read each code from left to right as **visible, blocks, consumes**.

| Code | What the focal encounters |
|---|---|
| 000 | Solitude. Inert tracks remain for diagnostics only |
| 001 | Invisible consumers |
| 010 | Invisible obstacles |
| 011 | Invisible obstacles that eat |
| 100 | Visible foraging ghosts |
| 101 | Visible consumers that allow passage |
| 110 | Visible moving obstacles |
| 111 | Visible scripted competitors |
| random | Visible, harmless walkers |
| dry | Visible, harmless guides to empty patches |
| peers | Fifteen other copies of the policy under ordinary silent island rules |

Every 24 ticks each scripted forager picks a renewable site uniformly, travels one cardinal step per tick on a random shortest path and waits on arrival. It can visit a site during regrowth. The destination schedule stays independent of harvest. Dry guides use the same schedule on a second, disjoint set of permanently depleted sites generated with the same layout family. Randomize which set bears food per island. Empty patches are synthetic decoys, never marked in the crop. Walkers choose a uniform cardinal move every tick and stay at boundaries when a step would exit.

Scripts can overlap each other. The crop records binary presence and masks the focal square. Blocking prevents entry into a body's starting square. A blocking body yields if its proposed step would end on the focal's new position. Consumers harvest at their starting position each tick, once per ripe site, with priority for a simultaneous focal eat action. Thus routes can diverge after collisions. Learned peers use ordinary collisions, eat actions and mortality. They provide context outside the factorial comparisons.

## What counts as evidence

1. **Primary** — mean paired change in focal lifetime for 100 minus 000 in clustered habitats. Compare 100 against random and dry before attributing any gain to the food association. Check the fraction of nearby ticks with food visible. Empty destinations can still pass near food. If encounter food rates do not separate, the manipulation is weak.
2. **Competition** — compare 111 against 011 for visibility with competition intact. Compare attempted approach minus withdrawal between those conditions, then between layouts. Each tick uses minimum Manhattan distance to the same bodies in the crop before movement, excluding the center. Hidden bodies count for this diagnostic. Encounter composition can change between runs. This is a behavioral comparison, not a direct measure of intent.
3. **Mechanisms** — average each bit's on-minus-off lifetime contrast over the four settings of the other bits. Inspect individual cells for interactions. Persistent scripted bodies may impose stronger competition than ordinary peers.
4. **Retraining** — select 12 sites and original price 0.25 in both layouts for all four seeds. Clone each policy twice with fresh Adam state. Give one copy dry guides and the other foragers for 64 updates of 32 matched islands each. Credit only focal survival. Evaluate each copy in solitude and with both guides. Compare dry minus solitary lifetime before and after practice. The specific effect subtracts the forager-trained gap from the dry-trained gap. Check absolute dry survival too. A relative improvement alone could reflect poorer solitary performance. This tests one budget and cannot locate a recovery threshold.

Average islands within a policy, then equally weight histories within each seed and seeds within layout. Rates pool eligible ticks within policy and omit undefined denominators. Treat four seeds as four replicates. Report directions and magnitudes descriptively. The study cannot separate responses to motion from responses to body location or establish cooperation.

## Publication

Run the [collector](README.md) on a checkout with the original G002-B policy bytes. It verifies the file digest. Local caches under runs/G002-C are keyed by code, environment versions and source digest. Completed jobs survive interruptions.

- islands.csv contains 40,320 focal records. Stage is frozen or the training arm. Seen counts nearby ticks even when hidden. Near_food counts those ticks with any food in view. Taken counts meals by others over the simulated interval, which can continue on some islands after focal death until the batch stops.
- contrasts.csv contains per-policy differences in ticks and encounter rates as fractions. Blank rates have no eligible ticks.
- training.csv and adapted.json preserve learning histories and final weights of the 16 copies.
- manifest.json records inputs and settings. Field Note 12 and company.svg summarize the run.

Predictions are in [PREDICTIONS.md](PREDICTIONS.md). The reduced collector test uses separate map streams and is excluded from publication.
