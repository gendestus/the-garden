# V2 architecture

The first engineering requirement is that knowledge can disappear. A newborn gets no copy of another body's private memory. Any benefit from a predecessor must reach it through an observable channel or a capability already encoded in its controller.

## A tick

1. [Observation](../garden/minds.py) reads the same pre-action state for every live body. Each sees reserves, age, a pulse, its own tile and four cardinal neighbors. The ordering supplies a compass. It is a design prior. The controller does not receive a seed, identity, family, absolute position, global clock or archive access.
2. The runner gathers rows in identity order. A policy receives the local views, private states and independent sampling streams. It returns one intent and next private state per row. The built-in neural policy samples outside the network. New minds must obey the same isolation contract and may not store cross-body experience.
3. [Physics](../garden/world.py) resolves competing actions using stable priorities keyed by world seed, tick and lifetime identity. Capacity for incoming food is measured before any outgoing action. A move or birth needs an initially empty cell. Birth requires 16 energy, spends eight and transfers eight to the child. Rejected attempts consume the usual tick but no birth cost.
4. A pulse travels up to two Manhattan steps from the sender's starting cell, through walls, and arrives on the next tick. Overlapping pulses erase each other. Silence is free. A nonzero pulse costs one extra energy. Meals add eight. All previously living bodies pay one energy per tick.
5. Exhaustion or reaching the lifespan limit kills the body. Its pack falls at its final location. The physical appearance of a voluntary drop and a death deposit is identical. The research ledger distinguishes them. A birth gets a fresh identity, no inventory and an empty memory. Births cannot reuse capacity freed by a death that tick.
6. Every eight ticks empty springs refill by one unit. Other food and single-bit surface marks persist until changed. Empty worlds continue to advance. The runner retains private state only for identities that survived.

The standard valley is 32 by 32 with 12 founders, 24 live slots, 64 springs and a lifespan of 256 ticks. These are configurable smoke-test defaults. They have not been calibrated as a research environment. The reference implementation favors plain Python and bounded populations. The optional neural path batches live residents. The old batched engine remains available for comparison before optimizing larger training workloads.

## Ownership and persistence

| State | Owner | Survives death? |
| --- | --- | --- |
| Terrain, resources and marks | World | Yes |
| Pack, energy, age and inbox | Body | Only dropped objects remain |
| Recurrent hidden state | Runner, indexed by lifetime identity | No |
| Shared weights | Frozen controller copy | Yes, fixed across the entire run |
| Event causes, actions and state digests | Archive | Yes, invisible to the policy |

The [neural implementation](../garden/neural.py) encodes 38 local features, uses a 128-unit GRU cell by default and returns verb, direction, speech, symbol and value heads. Sampling whether to speak is separate from selecting a symbol. The value output is unused during inference. The network has no pretrained data or online weight updates. No trait mutation or genome inheritance is enabled for this initial study.

A GRU supplies the *capacity* to remember. To demonstrate useful recall, compare behavior after opposite experiences with identical current views and matched body state. Then reset only the hidden state. Before training, specify how the learner experiences mutual benefit, how the held-out histories differ and which outcome would stop the experiment.

## Replay contract

[The recorder](../garden/archive.py) streams JSON Lines to a temporary sibling file, flushes, closes and publishes the complete file without overwriting an existing one. It stores the initial state and rules, controller label, ordered intents, event ledger and a digest of every resulting world. A terminal record distinguishes a complete run from an interrupted one. Replaying re-executes physics and checks the ledger and digest at every tick. The format is versioned. A physics change that breaks replay needs a new format and a documented reader for old records.

This is a physical replay. It cannot resume private thought or a training job. Reproducing a decision after an intervention will also require the exact model, runtime and private states. Counterfactual checkpointing, multiworld training, inherited traits and a blind archaeology client are future work. The JSONL file is privileged researcher data. Never give it to an investigator acting as a resident.

## Why this order

V1 could sustain a population without demonstrating replacement. Here, survival through an exposure window is a prerequisite for that trial. Reproduction, delayed recall, signaling and intergenerational retention have distinct tests. A gain in one is insufficient evidence for another.
