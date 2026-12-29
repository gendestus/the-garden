# M1 · Whole-population viability pilot

This is the protocol and prediction for the first M1 pilot. Merge before
running. The [design](M1.md) fixes physics, comparator and gate. No new
G-series study, delegated work or confirmation is included.

## Engineering decision from the Debian run

My [prediction](M1-benchmark.md) failed. On commit 9473295, the Ryzen 9
9950X3D with eight NumPy workers beat the RTX 5090 at every width. All
13 measured configurations matched their peers' checksums at each width.
Both engines passed the same 7,696-decision reference fixture with 230
births, the conflict fixtures and restart. Median milliseconds over three
repetitions of 32 ticks, including setup and host random inputs, follow.

| Worlds | NumPy | Eight workers | CUDA |
|---:|---:|---:|---:|
| 8 | 31.89 | 8.29 | 48.18 |
| 32 | 119.65 | 19.95 | 91.76 |
| 128 | 521.59 | 86.41 | 265.57 |
| 256 | 1239.61 | 381.50 | 502.69 |

At 256, all three CPU pool times were below all three CUDA times.
CUDA delivered 0.759 times the pool throughput. The report showed only
8.64 of 33.77 GB free on the GPU at initialization. It does not establish
why CUDA lost or predict performance of a different implementation.
No GPU or Windows host is needed for this pilot.

At width 128 the pool processed about 47,399 world ticks per second.
At that rate, 524,288 training episodes × 2,048 ticks take about 6.3
hours. This estimate excludes diagnostics, selection and disk writes,
includes short-run setup and assumes all episodes run to the horizon.
The runner updates remaining training time from the current session's
mean generation duration. It can change as populations persist longer.

Zach confirmed the original schedule had not started. This revision
supersedes the 128-generation plan before execution. It expands the
training budget sixteenfold. The eight independent replicates, 56
weights per resident, physics, episode length and gate stay fixed.

## Before training

Use the Debian Garden environment with NumPy and SciPy, after merge.

```bash
git pull --ff-only
bash pilot_m1.sh
```

The launcher limits BLAS threads and locks the run. First check the scalar
reference and restart. Run the script, uniformly sampled menu actions and
fresh random policies on 32 development maps (93000–93031) for up to
2,048 ticks. The script must strictly beat uniform mean occupancy and
fall below the exact ceiling of 96. If either condition fails, stop,
record the block and review. Report the fresh-policy mean for context.
No data-dependent changes to the script or environment.

## Training and holdout

- Use eight independent workers, one replicate each. In each generation
  each worker processes eight batches of 16 worlds. Each contains four
  candidate communities on the same four maps. Generate a fresh random
  ordering of founder cells on each map. Keep the same placement, slot
  priority permutation, action uniforms and mutation draws across
  candidates on a given map. The map seed is 100000 + 4 × (512 × replicate
  + generation) + map index, all indices zero-based.
- Initialize 32 rosters of 64 genomes per replicate from independent
  uniform weights in [−1,1], keyed by (300000, replicate). Draw 32
  whole parent rosters with replacement proportional to their mean
  occupancy across all four maps. Use uniform selection if all scores are
  zero. Mutate every copied weight with independent Gaussian noise of
  SD 0.1, keyed by (400000, replicate, generation). The next generation
  starts from mutated founder rosters. No within-episode survivor is
  exported to replace them. Use exactly 512 rounds of selection.
- Freeze offspring index zero per replicate after round 512. Evaluate
  each on eight consecutive maps starting at 200000 + 8 × replicate.
  Pair each with the identical local forager-breeder script from M1,
  including its offspring. Script action precedence is eat, take, bud,
  move toward food, explore, wait. Break equal choices by spring then
  uniform draw. It cannot see the population cap.
- Count post-step residents for 2,048 ticks with zero after extinction.
  Stop a batch early only if all worlds are empty. Report the eight
  roster-level paired mean differences and a two-sided 95% Student
  interval with seven degrees of freedom. Report terminal founder
  families, births and deaths descriptively. No filtering or best
  checkpoint selection.

## Reading the learning curve

Before selection and after rounds 16, 32, 64, 128, 256, 384 and 512,
save roster zero from each replicate. Evaluate each on the same eight
development maps starting at 94000 + 8 × replicate (94000–94063 in total).
Training uses 100000–116383. Pilot maps 200000–200063 remain untouched
until training ends. Development scores never affect selection, duration,
hyperparameters or the final roster choice.

Report all eight checkpoints. Compare mean post-step occupancy at 512
minus 128 within each replicate and report the eight differences and
their mean descriptively. Inspect the last two intervals for diminishing
gains alongside inhabited counts and surviving founder families.
The checkpoints share ancestry and maps. They are repeated observations,
not independent trials. This comparison describes continued training
under the expanded settings. It cannot isolate the effects of more
candidates or more maps, establish an optimal stopping time or compare
against the unrun original design.

**Prediction.** I predict failure of the joint gate because I expect
the script to equal or exceed evolved mean occupancy. Whole-roster
selection gives limited information about each resident's contribution.
A pass requires both at least 58 of 64 evolved worlds inhabited at tick
2,048 and strictly positive mean paired occupancy difference. The interval
is descriptive. A failed competence check cannot support a social null.
After a pass, preregister a fresh-map confirmation with the same eight
frozen rosters. M1 stays open until confirmation.

## Records and recovery

Publish the small files under `artifacts/M1-pilot/` including the manifest,
preflight, generation means by replicate, development.json and summary. A blocked run has
no training curve. Retain `runs/M1/pilot/` locally for replication and
confirmation. It holds the latest generation checkpoint, frozen.npy,
eight roster snapshots, development records, worlds.json and evaluation birth logs (map, tick, child, parent, founder
family, no header). Summary hashes identify those files. No automatic
upload. Repeating the command after interruption rechecks development
maps and resumes at the last complete generation on the same commit
and environment. Completed or blocked reports prevent a second run.
