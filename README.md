# The Garden

Can a useful fact outlive its last firsthand witness?

V2 starts with a small continuous world and a separate controlled experiment. The world supports harvesting, giving, dropping, marking a surface, signaling, birth and death. The experiment asks whether a newcomer can use a signal after the witness has died.

## Status

The scripted controls pass. The recurrent policy starts at random weights. No training or scientific confirmation has been run in V2. A working control demonstrates that the test can detect a known signal. It makes no claim about spontaneous communication.

## Run it

Use Python 3.11 or newer from the repository root. The simulation, witness controls and replay need only the standard library.

```shell
python -m garden witness --pairs 4
python -m garden witness --pairs 4 --mind forget
python -m garden run --seed 7 --ticks 256 --record runs/valley-7.jsonl
python -m garden replay runs/valley-7.jsonl
python -m unittest discover -v
```

The run and replay should print identical final summaries. Choose a new recording name for another run. The writer refuses to replace an existing file. A run without `--record` writes nothing. The test suite skips neural checks if PyTorch is unavailable.

## Read the control results

Each pair has two trials with opposite correct directions. The newcomer has to wait through 32 silent observations after contact. The controls share one sampling seed within a pair. Add `--rows` to see every choice.

| Incoming pulses | Script with memory, correct out of 8 | Same script with memory cleared each tick |
| --- | ---: | ---: |
| Intact | 8 | 4 |
| Muted | 4 | 4 |
| Independent donor | 4 | 4 |
| Opposite target | 0 | 4 |

The positive control is deliberately programmed to follow the speaker. Without a retained signal it always goes west. Balance makes that fallback correct exactly half the time. These counts are engineering expectations. See [the protocol](docs/last-witness.md) for the limits of the inference.

## Optional neural policy

Use an environment with PyTorch already installed or install the optional dependency with `python -m pip install -e ".[neural]"`. The CUDA command requires a CUDA-capable PyTorch installation.

```shell
python -m garden run --mind random-gru --seed 7 --ticks 64
python -m garden run --mind random-gru --seed 7 --ticks 64 --device cuda
python -m garden witness --mind random-gru --pairs 1
```

This exercises inference only. A randomly initialized population may die out quickly. The saved replay uses the actual actions and does not require PyTorch.

## Where to start reading

- [Architecture and scope](docs/architecture.md) defines the boundaries between the world, the mind and the archive.
- [Last Witness protocol](docs/last-witness.md) specifies the arranged contact, controls and failure cases.
- [Development decisions](CONTRIBUTING.md) separates engineering, experiments and interpretation.

## V1

The historical tree remains at [e05f208](https://github.com/gendestus/the-garden/tree/e05f208313e13949bc3b295ee756253b76d379bd). Its recorded results, protocols and training hold remain intact in Git. The historical M1 result still failed its original benchmark. The V2 code has no dependency on the old study drivers or their data.

To compare the shared physics, use a separate checkout of that commit and NumPy. The comparison supplies matched actions and priorities for eight initial worlds over 64 ticks. It checks energy, inventory, locations, food, successful actions, deaths and parent identities. It excludes aging, signals and marks, which V1 lacked in this engine.

```shell
git worktree add --detach ../garden-v1 e05f208313e13949bc3b295ee756253b76d379bd
python tools/compare_v1.py ../garden-v1
```
