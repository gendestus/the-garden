# The Garden

Would artificial inhabitants build a town? [The opening question](dispatches/00-The-Garden.md) still stands. We have evidence for learned signals under compulsory communication and for strong family-level selection. We have not demonstrated a resident-built town.

**M1 remains open.** The [512-generation pilot](artifacts/M1-pilot/field-note-41.md) sustained 62 of 64 worlds, all full at the final tick. Mean occupancy trailed the scripted forager-breeder by 7.46 residents. The joint gate failed. No confirmation is scheduled. [Protocol](docs/M1-pilot.md) · [Results](artifacts/M1-pilot/summary.json)

**Next step · [Food-limited qualification](docs/M1-qualification.md).** After merge run `bash qualify_m1.sh` on Debian. Publish `artifacts/M1-qualification/` even if development fails. This command stops before training. The [paired run](docs/M1-hold.md) remains on hold.

[Revised design](docs/M1-revision.md) · [Original design](docs/M1.md) · [Decision record](Journal.md) · [Research rules and gates](docs/Research.md)

## Evidence through A008

“Confirmed” applies only to the stated comparison under its recorded conditions. “Exploratory” includes pilots, descriptive results, selected-case follow-ups and engineering checks. “Unresolved” means the result did not establish the proposed effect. A failed baseline check prevents interpreting a null as evidence of absence.

| Study | Status | What the record supports |
|---|---|---|
| G000 | Exploratory | Observation and reward checks only. |
| [G001](artifacts/G001/field-note-03.md) | Confirmed | Required signals, 99.96% intact and 25.04% shuffled over 24 trained pairs. |
| G001-B | Exploratory | Compatibility between strangers. |
| G001-C | Exploratory | The best match was common under relabeling. |
| G001-D | Exploratory | Relearning and retention. |
| G001-E | Exploratory | Recovery after changing speakers. |
| G001-F | Exploratory | Noisy feedback and switching. |
| G001-G | Exploratory | Generalization and researcher-supplied memory. See the [retrospective](dispatches/G001-Retrospective.md). |
| [G002](artifacts/G002/field-note-10.md) | Unresolved | Optional marks occurred. Even free speech reached only 23.14% survival against 32.07% for the script. |
| G002-B | Exploratory | Communication prices and food distributions. |
| G002-C | Exploratory | Visible neighbors and ghost controls. |
| G002-D | Exploratory | Movement and exploration controls. |
| [G003 pilot](artifacts/G003-pilot/field-note-14.md) | Unresolved | Message effect +0.98 survival ticks [−8.11, +10.07]. The planned 24-pair confirmation is retired. |
| G003-B | Exploratory | Training duration and harvesting. |
| G003-C | Exploratory | Timing, vocabulary and mixed populations. |
| G003-D | Exploratory | Selected population, mark substitutions. |
| G003-E | Exploratory | Single-mark translation. |
| G003-F | Exploratory | Immediate response to a message. |
| G003-G | Exploratory | Early joint meals. |
| G003-H | Exploratory | Movement direction. |
| G003-I | Exploratory | Repeated signals. |
| G003-J | Exploratory | Sender and listener changes. |
| G003-K | Exploratory | Reply substitutions. |
| G003-L | Exploratory | Fourth-tick delivery. |
| G003-M | Exploratory | Recipient identity. |
| G003-N | Exploratory | Naturally observed mark contexts. |
| G003-O | Exploratory | Partner outcomes. [Retrospective](dispatches/G003-Retrospective.md) covers the selected-case series. |
| G004 · Environment control | Unresolved | Communication benefit under a food shock. |
| G005 · Environment control | Confirmed | Mixed groups had lower occupancy after imposed turnover. |
| G006 · Environment control | Unresolved | Forced migration and persistence. |
| G007 · Environment control | Confirmed | Automatic storage increased population under the imposed rule. |
| G008 · Environment control | Confirmed | Assigned contribution policies differed at fee two. |
| G009 · Environment control | Unresolved | No clear directional change in the imposed contribution trait at fee two. |
| G010 · Environment control | Unresolved | Automatic redistribution and regional persistence. |
| [G011](https://github.com/gendestus/the-garden/pull/35) | Shelved | Closed unmerged. No study result. |
| A001, A002, A003, A004 | Exploratory | Engineering checks for transfers, replay, ecology and local policy. |
| [A005](artifacts/A005-pilot/field-note-37.md) | Exploratory | Two of 64 inherited worlds survived 256 ticks. |
| [A006](artifacts/A006/field-note-38.md) | Unresolved | Inheritance versus redraw, −1.29 ticks [−5.08, +2.50]. |
| [A007](artifacts/A007/field-note-39.md) | Confirmed | +37.49 lineage-ticks across the three selected family pairs only. |
| [A008](artifacts/A008/field-note-40.md) | Confirmed | Across 16 replicates selection beat drift by 2,811.31 lineage-ticks. [Behavior profile](artifacts/A008/behavior.md) is descriptive. |

Field Notes 01, 02 and 15 were never written. The [G003 plan](artifacts/G003-pilot/plan.json) called for 24 fresh seed pairs. The pilot left the message effect unresolved. That confirmation was never run and is retired unless Zach explicitly reopens it. G003-B through O cannot replace it.

G002 used a fixed 75% memory trace and 409 learned coefficients, as described in [Island-Pilot.md](Island-Pilot.md) and [island_policy.py](island_policy.py). The recurrence itself was fixed. No conclusion about the absence of useful communication follows.

## Historical reproduction guide

The following commands document archived work. They are inactive during the M1 pause. The G-series is frozen.

## Agency · Does sustained training transfer?

[Field Note 39](artifacts/A007/field-note-39.md) compares three families
on 256 fresh maps. The selected founders already had a large advantage.
[A008](Evolution.md) starts from scratch and measures held-out performance
at five checkpoints through 128 generations. This step runs directly on CPU.

```bash
GARDEN_WORKERS=8 bash collect.sh A008 --stage
```

## Agency · The last founder

Two versions of world 6206 reached tick 256. One had a single founder
left. The other had three generations of descendants. [Field Note 38](artifacts/A006/field-note-38.md)
explores why their scores were identical and what happened across 256 paired starts.

[A007 protocol](hopper/A007.md) · [Local runner](hopper/README.md)

## Agency · The first populations

In one world a newborn lived eight ticks longer after receiving food.
Across all 64 first transfers, the effects went both ways.
[Field Note 37](artifacts/A005-pilot/field-note-37.md) includes the two
surviving worlds, a paired comparison and instructions for branching their histories.

[A006 prediction and protocol](hopper/A006.md)

## G010 · Environment control · The Last Harvest

In [G009](artifacts/G009/field-note-35.md), contribution odds tracked a neutral trait closely at the primary fee. Empty islands still held 114,667 units of energy. Could those reserves sustain a neighboring settlement? [Read the story of island six and the protocol](LastHarvest.md).

```bash
python inheritance_audit.py
GARDEN_WORKERS=8 bash collect.sh G010 --stage
```

## G009 · Environment control · A Changing Inheritance

In [Who Pays?](artifacts/G008/field-note-34.md), contributor families left more descendants at a fee of two and fewer at eight. What if every founder begins with a coin flip and descendants can inherit different odds? [Read the findings and protocol](Inheritance.md).

```bash
python contributors_audit.py
GARDEN_WORKERS=8 bash collect.sh G009 --stage
```

## G008 · Environment control · Who Pays?

[The Granary](artifacts/G007/field-note-33.md) more than doubled average population after founder turnover. Can contributors persist when filling the store costs energy and everyone can withdraw? [Read the findings and protocol](Contributors.md).

```bash
python granary_audit.py
GARDEN_WORKERS=8 bash collect.sh G008 --stage
```

## G007 · Environment control · The Granary

[The Crossing](artifacts/G006/field-note-32.md) left the regional benefit of migration uncertain. Can food stored at a harvest site sustain future generations? [Read the findings and protocol](Granary.md).

```bash
python crossing_audit.py
GARDEN_WORKERS=8 bash collect.sh G007 --stage
```

## G006 · Environment control · The Crossing

[After the Founders](artifacts/G005/field-note-31.md) found few mixed islands still carrying both policies. Can a temporary crossing keep more islands inhabited? [Read the findings and protocol](Crossing.md).

```bash
python generations_audit.py
GARDEN_WORKERS=8 bash collect.sh G006 --stage
```

## G005 · Environment control · After the Founders

[The Lean Season](artifacts/G004/field-note-30.md) exposed a survival gap between mixed and single-policy communities. What survives the founders? [Read the findings and protocol](Generations.md).

```bash
python season_audit.py
GARDEN_WORKERS=8 bash collect.sh G005 --stage
```

## G004 · Environment control · The Lean Season

[Read the G003 retrospective](dispatches/G003-Retrospective.md) and [Field Note 29](artifacts/G003-O/field-note-29.md).

When every food source requires cooperation, does communication help whole communities survive? [Read the protocol](Season.md) and [prediction](PREDICTIONS.md). This study uses the published G003-B policies.

```bash
python partners_audit.py
GARDEN_WORKERS=8 bash collect.sh G004 --stage
```

## G003-O · Other Partners

[In the Wild](artifacts/G003-N/field-note-28.md) revealed an early advantage that reversed in some encounters. Did the original partners eat less or eat with someone else? [Read the findings and protocol](Partners.md).

```bash
python wild_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-O --stage
```

## G003-N · In the Wild

[Who Heard It?](artifacts/G003-M/field-note-27.md) traced most of the early gain to the listener. Does 3 help when it arrives naturally? [Read the findings and protocol](Wild.md).

```bash
python audience_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-N --stage
```

## G003-M · Who Heard It?

[The Quiet Fourth Tick](artifacts/G003-L/field-note-26.md) traced the early advantage to the sender’s next broadcast. Did it matter who heard it? [Read the findings and protocol](Audience.md).

```bash
python quiet_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-M --stage
```

## G003-L · The Quiet Fourth Tick

In [The Reply](artifacts/G003-K/field-note-25.md), the pair often ate sooner when a reply was erased. Which part of the sender’s response explains that difference? [Read the findings and protocol](Quiet.md).

```bash
python reply_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-L --stage
```

## G003-K · The Reply

In [Return Signal](artifacts/G003-J/field-note-24.md), erasing mark 6 often changed the listener's reply from 3 to 7. Does that switch help the pair eat together? [Read the findings and protocol](Reply.md).

```bash
python feedback_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-K --stage
```

## G003-J · Return Signal

After [The Second Knock](artifacts/G003-I/field-note-23.md), we found that missing a message changed the odds of hearing another. Did the sender speak again more often, or did the listener become easier to reach? [Read the findings and protocol](ReturnSignal.md).

```bash
python repeat_audit.py
GARDEN_WORKERS=8 bash collect.sh G003-J --stage
```

## G003-I · The Second Knock

After [Which Way?](artifacts/G003-H/field-note-22.md), we found that many pairs caught up at the same site after a missed signal. Does hearing the sender again help? [Read the findings and protocol](SecondKnock.md).

```bash
python catchup.py
GARDEN_WORKERS=8 bash collect.sh G003-I --stage
```

## G003-H · Which Way?

[Field Note 21](artifacts/G003-G/field-note-21.md) found that partners often ate together after a signal. Does the listener need help choosing a direction, or just a reason to move? [Read the follow-up and protocol](WhichWay.md).

```bash
GARDEN_WORKERS=8 bash collect.sh G003-H --stage
```

## G003-G · The Four-Tick Mystery

Did sender and listener earn their meals together? Read the [protocol](FourTicks.md) and [predictions](PREDICTIONS.md). Use the G003 environment and published `artifacts/G003-B/policies.json`. No retraining required.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-G --stage
git diff --cached --stat
```

Open `artifacts/G003-G/casebook.html` locally for synchronized counterfactual replays. Repeat collection to resume from completed blocks of 16 islands. Review seven outputs including Field Note 21. Omit `--stage` to leave the index untouched.

## G003-F · The Restless Orchard

Who benefits from one message? Read the [protocol](Restless.md) and [predictions](PREDICTIONS.md). Use the G003 environment and the published `artifacts/G003-B/policies.json`. No retraining required.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-F --stage
git diff --cached --stat
```

Repeat to resume from completed blocks of 16 islands. Review the seven outputs under `artifacts/G003-F`, including Field Note 20 and the trajectory chart. Omit `--stage` to leave the index untouched.

## G003-E · The First Word

Can one translated mark recover the survival benefit of a full dictionary? Read the [protocol](FirstWord.md) and [predictions](PREDICTIONS.md). Use the G003 environment and the published `artifacts/G003-B/policies.json`. No retraining required.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-E --stage
git diff --cached --stat
```

Repeat to reuse completed jobs. Review the eight outputs under `artifacts/G003-E`, including Field Note 19. Omit `--stage` to leave the index untouched.

## G003-D · The Rosetta Stone

What changes when a listener hears a different mark? See the [protocol](Rosetta.md) and [predictions](PREDICTIONS.md). Use the G003 environment and published `artifacts/G003-B/policies.json`. No training required.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-D --stage
git diff --cached --stat
```

Open `artifacts/G003-D/replay.html` locally to watch both populations and inspect individual decisions. Review the ten files including Field Note 18 before publishing. Repeat to reuse completed jobs. Omit `--stage` to leave the index untouched.

## G003-C · The Meaning of Silence

Does the survival benefit of speech depend on the symbol, speaker or timing? Read the [protocol](Silence.md) and [predictions](PREDICTIONS.md). Use the G003 environment and published `artifacts/G003-B/policies.json`. No retraining is needed.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-C --stage
git diff --cached --stat
```

Repeat to reuse completed jobs. Review ten files under `artifacts/G003-C`, including Field Note 17 and the vocabulary chart. Omit `--stage` to leave the index untouched.

## G003-B · The Long Apprenticeship

Does coordination change with sixteen times as much training? Read the [protocol](Apprenticeship.md) and [predictions](PREDICTIONS.md). Use the existing G003 environment. This separate exploratory run requires no earlier artifacts.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-B --stage
git diff --cached --stat
```

Eight fresh seed pairs train for 2,048 updates per policy. Repeat the same command to resume from local checkpoints saved every 16 updates. This CPU study defaults to four workers. Review the eight outputs in `artifacts/G003-B`, including Field Note 16 and its chart. Omit `--stage` to leave the index untouched.

## G003 · The First Commons

Can inhabitants learn to harvest together? Read the [protocol](Commons.md) and [predictions](PREDICTIONS.md). Use Python 3.12 or 3.13. The analysis adds SciPy.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G003-pilot --stage
git diff --cached --stat
```

The pilot archive is complete. The unrun G003 confirmation is retired. See [the recorded decision](PREDICTIONS.md).

## Phase Two · G002-D · The Accidental Compass

Do wandering ghosts help inhabitants explore? See the [protocol](Compass.md) and [predictions](PREDICTIONS.md). Use the existing NumPy environment and the published `artifacts/G002-B/policies.json`.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G002-D --stage
git diff --cached --stat
```

This CPU study defaults to four workers. Repeat to reuse completed jobs. Review six outputs under `artifacts/G002-D`, including Field Note 13 and the seed chart. Omit `--stage` to keep the Git index untouched.

## Phase Two · G002-C · The Company We Keep

Can a neighbor help just by being visible? Read the [protocol](Company.md) and [predictions](PREDICTIONS.md). Use the existing NumPy environment and the published `artifacts/G002-B/policies.json`.

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G002-C --stage
git diff --cached --stat
```

This CPU study defaults to four workers. Repeat the command to reuse completed policy jobs. Review the seven files under `artifacts/G002-C`, including Field Note 12 and its chart, before publishing. Omit `--stage` to leave the index untouched.

## Phase Two · G002-B · The Long Winter

Read [the design](Winter.md) and [the predictions](PREDICTIONS.md). In the existing NumPy environment run

```sh
python -m unittest -v
GARDEN_WORKERS=8 bash collect.sh G002-B --stage
git diff --cached --stat
```

This CPU study trains 72 policies for 192 updates each. The example uses eight workers. Omit the environment variable for four. No pilot files are required. Progress lines show the starting update of each job. Repeat the command to resume from local checkpoints after interruption. The collector stages ten outputs under artifacts/G002-B, including the chart and Field Note 11. Review the files before publishing. Omit --stage to leave the Git index untouched.

## Phase Two · G002 island pilot

See [the pilot design](Island-Pilot.md) and [predictions](PREDICTIONS.md). Use the existing NumPy environment. From the repository root run

```sh
python -m unittest -v
bash collect.sh G002 --stage
git diff --cached --stat
```

This is the exploratory pilot. Four CPU workers train 20 policies across four seeds and five conditions. Override with e.g. `GARDEN_WORKERS=8 bash collect.sh G002 --stage`. No GPU, earlier artifacts or external services are required. If interrupted, repeat the command. Completed training jobs are cached under runs/G002-cache.

Review all seven files under artifacts/G002 before publishing. Open replay.html locally, choose a population and scrub across ticks to inspect the same starting landscape. The replay is one example. Read the paired results across seeds in summary.json and islands.csv before editing Field Note 10. Omit --stage to keep the index untouched.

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

## G001-B · A stranger takes the other seat

With the same virtual environment active, run the following from the repo root.

```sh
bash collect.sh G001-B --stage
git diff --cached --stat
```

This single command validates the published G001 inputs, runs transfer and stages only the four generated files under artifacts/G001-B. Omit --stage to leave Git untouched. Review the field note, heatmap, summary and CSV before committing and pushing. The script leaves other staged work alone. Identical reruns are safe. A conflicting release stops collection. For a separate local copy use `python transfer.py --output runs/my-comparison` with a fresh path.

### How to read the results

Rows are senders and columns are receivers. We keep all 24 original partnerships, test the protocol's 24 next-seed swaps including 1024 → 1001, and add the other 528 unfamiliar combinations for exploration. No policy updates occur. Each CSV row reports both the expected fraction correct and sampled hits.

- With uniform targets, expected accuracy equals trace(sender × receiver) / 4. The tables are normalized in float64 after checking row sums. Every original pair must agree with its recorded mechanism score within 0.000001 and its sampled accuracy within 0.04. Manifests and aggregate controls are checked first.
- For a given sender, all receivers share 8,192 fresh targets, emissions and receiver uniforms. Use the G001 PCG64 stream IDs with split 4 and step 0. The neighboring swaps are included in the unfamiliar average. Cells reuse learners and trials. Avoid treating them as independent replicates.
- The summary fingerprints confirm.csv followed in seed order by connected and cut manifests, connected tables and mechanism files, normalizing CRLF to LF. The checks verify internal consistency. They cannot independently establish training history.

### Collecting G001 after a local run

`bash collect.sh G001 --stage` copies pilot.csv, confirm.csv and the confirmation manifests, metrics, policy and mechanism tables from runs/G001 and rebuilds Field Note 03. The compact export deliberately omits raw trial logs and checkpoints. Back them up locally. Previously published extras remain in place. Review manifests for private details and keep editorial revisions separate from generated drafts. No G001 recollection is needed to run G001-B on this repository.

## G001-C and G001-D · The next two field notes

Use the repository's published G001 archive with the existing virtual environment active. No need to repeat G001 or B. Read [the experiment design](Followups.md) before running. From the repository root run

```sh
python -m unittest -v
bash collect.sh G001-C --stage
bash collect.sh G001-D --stage
git diff --cached --stat
```

Review the two drafts under artifacts/G001-C and artifacts/G001-D before publishing. Omit --stage for local files only. Each command generates a complete study and collects its outputs. Existing conflicting files stop publication. Neither command commits or pushes. For an isolated repeat use e.g. `python followup.py G001-D --output runs/replicate-D` with an unused path.

D needs the 24 connected step-1024.npz files included on main. The compact G001 collector excludes checkpoints. If using that layout, pass `--source` to followup.py with a complete G001 archive including the original checkpoints. Both studies run on CPU and restart from scratch if interrupted.

## G001-E · Who is speaking?

Start from main with the published G001 policy tables and the existing NumPy environment. See [the design and predictions](Speakers.md). No previous follow-up runs or checkpoints are required.

```sh
python -m unittest -v
bash collect.sh G001-E --stage
git diff --cached --stat
```

This trains 144 small CPU models. Progress prints once per task and seed. Review the draft and chart under artifacts/G001-E. Omit --stage for local files only. For a separate replicate use `OPENBLAS_NUM_THREADS=1 python context_study.py --output runs/context-repeat` with a fresh path. An interrupted study restarts from the beginning.

## G001-F · The unreliable narrator

Read [the protocol](Noise.md) and the existing [prediction](PREDICTIONS.md). From the repository root with the NumPy environment active run

```sh
python -m unittest -v
bash collect.sh G001-F --stage
git diff --cached --stat
```

The CPU run trains 54 small models. It prints one line per roster. Synthetic dictionaries are generated locally, so no previous checkpoints are needed. Review the six files in artifacts/G001-F before publishing. Omit --stage to leave the index alone. Use `OPENBLAS_NUM_THREADS=1 python noise_study.py --output runs/noise-repeat` with an unused path for a separate replicate. Interrupted studies restart from scratch.

## G001-G · The stranger

Read [the study design](Contact.md) and [the prediction](PREDICTIONS.md). In the existing NumPy environment, from the repository root run

```sh
python -m unittest -v
bash collect.sh G001-G --stage
git diff --cached --stat
```

This CPU study trains 16 listeners. Each progress line marks the start of a seed pair. No earlier run archives are needed. Review Field Note 09, contact.svg and the five data files under artifacts/G001-G before publishing. Omit --stage to keep the index untouched. No automatic commit or push. For a separate copy use `OPENBLAS_NUM_THREADS=1 python contact_study.py --output runs/contact-repeat` with a fresh path. Interrupted studies restart from the beginning.
