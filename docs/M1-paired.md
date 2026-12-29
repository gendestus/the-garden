# M1 paired pilot · Can a nonlinear policy sustain a larger population?

> **On hold · December 29, 2026.** Do not start or resume this run.
> The [decision record](M1-hold.md) supersedes the launch instructions.
> The original protocol follows for provenance.

This is the single follow-up to the [failed pilot](../artifacts/M1-pilot/field-note-41.md).
The [controller review](M1-policy-review.md) gives a three-state example
where linear scores cannot express the script's strict preferences.
We do not know how frequently that situation occurred.

**Prediction before running.** I expect the nonlinear arm to have higher
mean occupancy than the retrained linear arm, yet still trail the script.
A gain over the linear arm alone leaves M1 open. The original pilot remains
a failure regardless of this outcome.

## After Zach merges

Use the existing Garden Python environment on Debian, from the repository
root. Run in a persistent terminal. No CUDA or Windows dependencies.

```bash
git pull --ff-only
bash train_m1.sh
```

This single command runs preflight, trains both arms and evaluates the
frozen rosters. The log is runs/M1/paired.log. The short benchmark for
the earlier linear arm suggested about 6.3 hours for that arm alone.
Budget an overnight run or longer. Preflight prints separate estimates
based on one 128-tick batch of 128 worlds per arm, including initialization
and forcing the full tick count even after extinction. Multiply each
time by 8 batches × 16 horizon segments × 512 generations. Actual runtime
depends on extinction, disk writes and selection. The training ETA uses
the mean time per completed pair of generations in the current session.

## Fixed comparison

Keep the [world, actions, script and M1 gate](M1.md). Each map starts
64 residents, with 96 slots, for up to 2,048 ticks. No change to the
7 observed features, valid action mask, softmax sampler or reproductive
rules. No extra memory, rewards, access to the script or imported genomes.

- **genes** uses the original 56 parameters, one linear score per verb.
- **relu** maps the same seven features to eight shared rectified hidden
  units, then reads out one score for the candidate's verb. Including
  biases this uses 64 + 63 = 127 parameters. No hidden state persists.
- Every parameter starts independently uniform on [−1,1] for each arm.
  The experiment compares two architecture packages. The weight count,
  effective mutation size and scale of initial scores can differ.
- Before training, verify Agency reference parity and restart, check
  the constructed nonlinear genome ranks move/eat/move, and require
  finite initialization in range, with mean within 0.01 of zero and SD
  within 0.01 of 1/√3. The fixture genome never enters a population.
  Preflight uses 96000–96031 for the script and uniform comparator,
  96100–96227 for timing, and 560000 as the initialization key.
  Require script occupancy strictly above uniform and below 96. Like
  the first pilot, this permits a nearly saturated script. A failure
  blocks training. Keep both the result and the original gate.

## Matched training and holdout

Run eight paired replicates with **32 communities × four matched maps ×
512 generations per replicate per arm**, or 1,048,576 training episodes
in total. Zero-based map seed = 500000 + 4 × (512 × replicate +
generation) + map index (500000–516383). Match geography, founder
positions, priority and action uniforms across arms and candidates.
Mutations use independent Gaussian increments within each genome, SD
0.1, both at birth and after selection. Random inputs are keyed by
world and tick. Genomes of different lengths consume different amounts
of mutation noise.

Founder keys are (540000, replicate, arm index), linear first. Sample
32 complete starting rosters with replacement proportional to mean
occupancy across four maps, with uniform fallback at zero total.
Use selection key (550000, replicate, generation, 500000) in both arms.
Run eight CPU workers, with 16 worlds per worker and both arms completed
before advancing to the next generation.

At generations 0, 16, 32, 64, 128, 256, 384 and 512 save roster zero
per replicate in both arms. Revisit 520000–520063, eight consecutive
development maps per replicate. No tuning, early stopping or best
checkpoint selection. Evaluate only generation 512 on paired unseen
maps 530000–530063, eight per replicate, with the unchanged local script
as the third arm. No old pilot holdout is reused.

## Decision and reporting

Occupancy is the mean post-step living count across 2,048 ticks,
including zeros after extinction. The primary gate requires **at least
58 of 64 nonlinear worlds inhabited at tick 2,048 and strictly higher
mean occupancy than the script**. Only a pass triggers separate
preregistration of a fresh-map confirmation. No other arm can pass
on behalf of the nonlinear arm. No inference about social behavior.

Report all three pairwise differences, averaging eight paired map gaps
per roster and then averaging the eight roster means. Give two-sided
95% Student intervals with seven degrees of freedom as descriptive
uncertainty. The ReLU minus linear comparison measures the architecture
difference. Report terminal population, surviving founder families,
births and deaths for context. A failed competence check stays failed.

## Recovery and publication

Rerun the same command on the same commit and Python environment to
resume. An atomic checkpoint stores both populations and scores after
each generation. An incomplete generation is repeated deterministically.
Preflight repeats on restart. A completed or blocked summary prevents
reruns. Preserve the original pilot separately.

Publish **artifacts/M1-paired/** (manifest, preflight, training curve,
development checks and summary). Keep **runs/M1/paired/** locally,
including paired.npz, the two sets of frozen rosters, worlds.json
and birth logs per arm (seed, tick, child, parent, founder family).
The summary hashes these files. No automatic upload or confirmation.
