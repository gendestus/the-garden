# M1 · Debian engine benchmark and environment controls

**Decision.** Choose the simulation backend for the [M1 pilot](M1.md).
Use only the Debian server. This engineering workload has random founder
weights and no selection. It cannot pass M1 or establish social behavior.

**Prediction before the Debian run.** At 256 concurrent worlds, CUDA will
have a lower median elapsed time than the faster of single-process NumPy
and eight-worker NumPy. This width represents one full training generation
across eight replicates. Report all widths regardless of outcome. A verified
speedup above 1 at 256 supports CUDA for the next long-episode check.
Otherwise prefer the faster CPU configuration. Treat close timings as
uncertain. A failed check blocks adoption until diagnosed.

## Run after merge

Use the existing Garden Python environment with the repository requirements
installed. Check the driver with `nvidia-smi`. If needed, use the
[PyTorch installer](https://pytorch.org/get-started/locally/) for Linux,
Pip, Python and a compatible CUDA build in that environment. Leave the
GPU free of unrelated work. Run from the repository root.

```bash
git pull --ff-only
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
bash benchmark_m1.sh
```

The launcher prints a unique path under `runs/M1/bench.*/results/report.json`.
Attach that JSON for review, including on failure. The directory is ignored
by Git. If Python exits before writing it, preserve the terminal error.
A successful default run ends with `verified`. Missing CUDA or a mismatch
fails the command. Use `bash benchmark_m1.sh --cpu-only` only for diagnostics.
It records `cpu-only` and cannot settle the prediction.

## Locked comparison

- Reserve 90000–92999 for engineering. Exclude these seeds from later
  training and evaluation. Use 32 × 32 cells, 64 founders and 96 slots.
  Each world uses a common initial state and a NumPy stream keyed by
  seed and tick for priorities, policy sampling and birth mutations.
- Check actions, success, deaths, births, parents and all state arrays
  each tick against the scalar Colony and Ecology implementation for
  seeds 90401–90403 over 48 steps. Also force inventory contention and
  a rejected birth competing with a move. Save two worlds after 13 ticks
  and compare ten resumed steps with uninterrupted execution.
- Time widths 8, 32, 128 and 256 with consecutive seeds starting at 92000.
  Include the scalar reference at 8 only. Warm each configuration for
  three ticks, then restart from scratch for each of three 32-tick samples.
  Time initialization, random draws, transfers to CUDA, policy and physics.
  Synchronize CUDA before stopping the clock. The CPU pool includes dispatch
  through the last worker's completion. Exclude pool startup, result
  hashing and final device export. Require repeatable and matching final
  state and counter hashes across all configurations at each width.
- Report raw times, median seconds, resident decisions and world ticks
  per second, process peak RSS, GPU identity and peak tensor allocation
  and reservation. RSS is a process lifetime high-water mark. The pool
  reports the largest worker peak, not aggregate host RAM. Record package
  versions and source hashes. Speedup divides the best CPU median by CUDA
  median at each width.

The fixture exercises early ticks. Longer, sparsely populated worlds may
cost more per decision because each tick still processes all slots. Use
world ticks per second as a second planning measure. Validate long runs,
selection overhead, genealogy logging and checkpoint costs before setting
the full training budget. This command never starts training.
