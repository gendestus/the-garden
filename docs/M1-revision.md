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
units per tick in steady state. On 32 reused development maps, [Claude's
implementation](https://github.com/gendestus/the-garden/pull/50#issuecomment-8195060754) averaged
58.88 late residents and peaked at 66. The example linear roster
averaged 27.85 despite 32/32 survival. These are reviewer estimates.
Reserve fresh maps for qualification. Do not sweep spring densities.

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
founder in its arm and ordinary birth mutation (SD 0.1). Use separate
development maps to check feasibility before freezing the candidate.
If no candidate is credible, report the blocker without opening the panel.

**Proposed qualification checks.** Late means ticks 1,025–2,048. Count
zeros after extinction in all means. Require all of the following.

- Both arms finish inhabited on ≥58/64 maps. The hand-set arm must
  also reach ≥90% of the script's late mean (ratio of panel means).
- Aim for 48 scripted residents. Keep a floor of 40 for scale. Replace
  the 56 upper cutoff with a direct headroom check. Across all 64 maps,
  no otherwise successful late scripted birth may be rejected solely
  by the 96-slot limit. Record peak occupancy and ticks at capacity.
- On ≥58 maps the script must finish inhabited and show both a late
  death and a late birth by a parent born in the episode. Across all
  64 maps require mean occupancy in ticks 1,537–2,048 to be ≥95% of
  that in ticks 1,025–1,536. The 5% tolerance permits small fluctuations
  while flagging sustained losses. Report paired changes by map, deaths,
  births by parent generation and founder persistence for both arms.

If any check fails, stop and report to Zach. No training, retuning or
replacement panel. Passing qualification establishes feasibility only.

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
