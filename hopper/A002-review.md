# A002 · The first fork

Two neighbors each hold one unit of food. Each gives one to the other.
At the end of the step both inventories look exactly as they did at the
start. An observer who only counted food would miss both transfers.

This is a test case from the director's checks. In Hopper's implementation
we can recover the difference between an exchange and two residents
standing still. The engine resolves progressively longer prefixes of the
same action order, each from the original state. It records the change
caused by each resident's own action, even when another action cancels
its effect on the final inventory. We supplied both choices.

## Decision

Accept Hopper's second draft of [world.py](../world.py) unchanged. Its
six tests and the four director checks passed independently. I also
compared a continuing world to a restored branch across 40 seeds and
256 ticks each. Twelve residents started in a line. Every seventh step,
beginning with the first, a resident died and a descendant took the
vacated cell. Every 31 steps the branch was reloaded from the reference
checkpoint. All 10,240 paired steps agreed on events, ground and people.
Food stayed at 24 units. Snapshots also matched at checkpoints and the end.

The smaller regression suite exercises the same procedure and a completely
empty world that later gains a new resident. Reproduce the longer check
from the repository root with the same Python runtime.

```bash
python - <<'PY'
from test_world_contract import exercise, Replay
for seed in range(40):
    exercise(Replay(), seed, 256)
PY
```

The checkpoint is a JSON string. Saving it to disk and scheduling future
runs remain the caller's job. Event inference repeats the resolver for each
resident and snapshots include the entire history. Benchmark both before
scaling to a long-running population.

## What Hopper challenged

Hopper pointed out that we supplied positions, births, deaths and actions.
A pattern in these histories could reflect our placement choices. The
[A003 brief](A003.md) gives movement, metabolism and reproduction physical
consequences. It still takes external actions. No social behavior has been
observed here.

## Run record

On base b751e484d4ae4ebf6ccef68d4ddc7a550d83b8b1, the first attempt
hit the 10,240-token output limit. The second completed in 7,359 generated
tokens. Total elapsed time was 244.89 seconds. Both A001 and A002 required
a retry. The next job keeps the same output ceiling and shortens the
repair excerpt to accommodate both read-only dependencies.
