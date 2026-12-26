# The Garden

Would artificial inhabitants build a town? Our first experiment asks whether two learners can agree on what an unlabeled button means. Read [Field Note 00](dispatches/00-The-Garden.md) and the [G001 protocol](Protocol.md). No official observations ship with this implementation.

## Start on Debian

Use Python 3.11–3.13 with venv and Git. From the repository root run

```sh
python3 -m venv garden-venv
source garden-venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python garden.py check
```

The last command runs G000 on development seed 77. Expect a perfect oracle, three controls within 24–26%, 32 isolation cases and a passing checkpoint check. Archive the JSON and commit ID for Field Note 01. Fix any failure before training.

## Pilot first

From a clean Git checkout, run `time python garden.py pilot`. This repeats G000 and runs seeds 101–104. Review both arms under `runs/G001/<seed>/`. Check for collapse using the entropy columns and final tables. Compare the intact accuracy to mechanism.json. Keep the pilot separate from confirmation.

The reference backend runs on CPU. It computes a policy table for each role and accumulates gradients by observation. Compare timing and memory with a batched accelerator implementation before freezing a backend as proposed in the protocol. That comparison remains open. Record any deviations in [Journal.md](Journal.md). No GPU or model server is required here.

## Confirmation

Once you have reviewed the pilot, freeze the implementation, dependency versions, environment, tests and seed list in a dated commit. Then run these commands separately from the pilot.

```sh
time python garden.py confirm
python report.py runs/G001/confirm.csv > runs/G001/field-note-03.md
```

The confirmation uses all 24 pairs, seeds 1001–1024. Check exit status, controls and trace evidence before publishing. The reporter checks counts and IDs. It cannot establish training integrity. Use [the editorial guide](dispatches/Editorial.md) to add a verified scene. Share the aggregate export, journal and selected trace after review. Keep the raw archive backed up separately. The repository ignores runs/.

## Recovery and records

- Use one writer per checkout. After interruption repeat the same stage with e.g. `python garden.py pilot --resume "power interruption"`. Leave code, dependencies and machine unchanged. Completed arms are reused. Incomplete arms rewind metrics to the latest saved step. Archive the interrupted directory first if preserving partial logs. A different configuration is rejected. Investigate mechanism or numerical failures before resuming.
- Checkpoints include both networks, Adam moments, baseline, seed and completed step. Independent PCG64 streams use [seed, split, step, stream ID]. Splits 0–3 mean initialization, training, evaluation and checks. Evaluation regenerates identical emissions before permuting them. A source index of −1 denotes independent noise. Replay determinism is tested within one environment.
- Metrics show cumulative trials, pre-update baseline and seconds per update. Linux peak RSS is the process high-water mark through that arm. Measure total wall time externally. Save CPU, BLAS and thread settings with the journal for comparisons.
- For the next phase see [Island.md](Island.md). No island simulation is included yet.
