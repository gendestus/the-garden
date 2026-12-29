# M1 revision · Can a population sustain itself when food is limited?

**December 29, 2026 · Design for Zach's written approval.** No study code
or run is authorized by this page. The [first pilot](../artifacts/M1-pilot/field-note-41.md)
failed under its original rules. Its [paired follow-up](M1-hold.md) is
on hold. Keep those results and any partial files separate.

**Environment controls.** Retain the 32 × 32 grid, 96 slots, 64 founders,
32 energy and one carried unit each, local observations and Agency
physics. Fix 64 uniformly placed springs, one unit initially and a refill
only when empty every eight ticks. Keep 2,048 ticks. Each unit yields
eight energy. Even perfect harvesting supplies at most 64 maintenance
units per tick in steady state. The earlier 32-map audit suggests about
48 residents with the old script. The replacement script has not been
tested. Do not sweep densities after seeing controller performance.

**Local comparator.** When energy is at least 32 and a neighbor cell
is free, bud into a free cell. Otherwise eat carried food, take available
food underfoot, move to adjacent food, explore a free neighbor or wait,
in that order. For budding and movement, prefer food then springs,
breaking remaining ties uniformly. Children follow the same script.
Eating above 16 lets descendants build reserves to reproduce. No
privileged census, assigned transfers, forced deaths or birth service.

**Feasibility before training.** In a later protocol PR freeze the script
and one hand-set 56-weight linear genome, including score scale, before
opening 64 matched, unseen qualification maps. Use the genome for every
founder in its arm and ordinary birth mutation (SD 0.1). Require each
arm to finish inhabited on at least 58 maps. Proposed checks for the
brief's qualitative requirements are script mean occupancy of 40–56
in ticks 1,025–2,048 (48 ± 8, leaving at least 40 slots free on average),
observed deaths and at least as many births as
deaths across that window, including births to nonfounders. Report
per-map counts, founder persistence and depth for both arms. If either
arm fails survival, or the script fails the environment checks, stop
and report to Zach. No training, retuning or substitute map panel.

**Evolution and gate.** Start fresh random linear rosters. Keep eight
independent replicates, each with 32 communities of 64 founders, four
matched new maps per generation and 512 generations. Select whole
starting rosters proportional to second-half occupancy, uniformly if
all scores are zero. Mutate copied weights independently (SD 0.1).
No hand-set ancestry. Freeze final offspring index zero per replicate.
Pair each with the script on eight unseen maps. Require **58/64 inhabited
at tick 2,048** and **mean second-half occupancy ≥90% of the script**.
Average all 64 maps with zero after extinction. Report the ratio and
a 95% Student interval across eight roster means of evolved minus 0.90
times script. Report births by descendants separately without adding a
third gate. A pass requires a separate preregistered confirmation on
fresh maps with unchanged rosters. Rule 3 still requires superiority
before interpreting a null.

**Cost and implementation.** Debian alone, eight CPU workers. The
128-world benchmark implies about 5.5 seconds for 128 full episodes,
seconds to minutes for qualification and roughly 6.3 hours for 524,288
training episodes before overhead. Measure qualification first. Windows
has no assigned work. Preserve world.py as the reference. The existing
batched path already replaces prefix resolution with priority-based
conflict resolution, carries current state and streams events. Extend
its counters for late occupancy, generations, births and deaths. Check
against scalar fixtures and save bounded restart state. No full-history
dump or fork in training.
