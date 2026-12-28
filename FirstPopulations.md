# A005 pilot · The first populations

## Before observing the pilot

Can an untrained population persist long enough for inherited differences
to matter? I expect most worlds to empty by tick 256. This is a feasibility
pilot. We will report all worlds, including immediate failures. There is
no selection of winning seeds and no confirmatory significance test.

Use 64 seeds 5000–5063. In a six by six square, place 18 springs and
12 founders using separate samples from the same layout generator.
Start each spring with one unit, each founder with 32 energy and one
unit in a pack of capacity two. Empty springs grow one unit every eight
ticks. Stop at extinction or after 256 ticks. The world, policy and
layout generators use seed offsets 10000, 20000 and zero respectively.

Pair each world with a second run in which every candidate action
receives equal weight at every decision, including for offspring. Keep
the candidate menu, action sampling, reproduction and mutation draws.
The experimental arm inherits the A004 local policy with mutation.
This comparison changes behavior from the first tick. A difference
cannot isolate natural selection from starting policy differences.
Random streams may diverge when births or population sizes change.

Record occupancy at the horizon, time to extinction (censor survivors),
resident decisions, births, deepest generation, meals, successful
transfers, attempts and opportunities. An opportunity is one resident
decision with any adjacent neighbor. A feasible opportunity additionally
requires a carried unit and some adjacent spare capacity at tick start.
A successful transfer alone does not establish cooperation.

## One intervention per eligible policy world

At the first successful give in each inherited world (priority order
breaks ties), replay from a checkpoint just before that step. Consume
the same action draws and replace just that giver's choice with wait.
Resume autonomous decisions. Compare the original recipient's death
tick through tick 256, scoring survival as 257. Include ties. A later
death in the original history means a longer observed life with the
transfer. Subsequent behavior may diverge, so this measures a change
in the whole trajectory. It cannot identify intent or isolate nutrition.
Only worlds with a successful give enter this descriptive analysis.

Run `python first_populations.py --output runs/A005-replay` in a fresh
output directory from the repository root. Replay with the recorded
Python version. This pilot does not designate a permanent world.
