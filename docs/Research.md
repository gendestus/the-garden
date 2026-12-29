# Research decisions after A008

The founding question is whether artificial inhabitants would build a town.
Only M1 is open. Training is on hold. The [revised design](M1-revision.md)
was approved in PR #50. The [qualification experiment](M1-qualification.md) must pass before training. Preserve the
[first pilot](M1-pilot.md) and its original failed gate. G-series work
and Hopper assignments remain paused.

## Rules for every PR

1. Name one open milestone and explain which decision the work enables.
2. Permit one follow-up per result. A second requires Zach's written approval in the PR.
3. Require superiority to the same-world scripted forager-breeder before interpreting a null. Otherwise report a failed competence check.
4. Attribute behavior to residents only when their recorded actions produced it. Label imposed mechanisms as environment controls in titles and notes. Measure opportunities and consequences separately from attempts.
5. Merge protocol, prediction and code together before a study runs. Separate development, training, pilot and confirmation seeds. Complete or explicitly retire every planned confirmation.
6. Update [Journal.md](../Journal.md) in every PR with state, decision and next action. Include denominators, uncertainty and missing evidence.
7. Zach merges. Agent commits end with an `Agent:` trailer naming the model. Record the contributor separately from the GitHub account.
8. Write first person only for attributable actions or observations. Flag missing facts for Zach. Never supply his reactions, quotes or intentions.

## Gates in order

Each gate requires a pilot and a preregistered fresh-seed confirmation.
A failure stays on the record and leaves that milestone open. Thresholds
belong to Zach. Do not change the environment to turn a failed gate into a pass.

- **M1 · Viability under food limitation.** Retain 32 × 32 cells and 96 slots. The replacement breeder should sustain about half capacity. Under the [approved qualification checks](M1-revision.md), both the script and the hand-set genome must sustain 58/64 maps to tick 2,048 before training. The hand-set arm also needs ≥90% of scripted late mean occupancy. Check the script for cap interference, descendant births and stable late occupancy. Require the evolved population to sustain 58/64 unseen maps and reach at least 90% of scripted second-half mean occupancy. Rule 3 remains stricter for interpreting nulls.
- **M2 · Faculties.** Retain M1. Add memory, a 5 × 5 view and eight optional, unrewarded marks. Removing memory and separately restricting perception must each reduce held-out occupancy with the paired 95% interval excluding zero.
- **M3 · Voluntary behavior.** Freeze the simulator. A lone resident must be able to survive. Choose an endpoint before confirmation and control multiplicity if testing several. Require a confirmed survival cost from blocking transfers or silencing marks, or a persistent resident-created store feeding at least two lineages. Exclude automatic deposits and death piles as evidence of deliberate storage.

Defer 128 residents, replay export and Unity until M3 passes. Preserve
the historical G-series and existing checkpoints in place.

## Engineering and data

Put new Python modules under `garden_agency/` and new tests under
`tests/` in a future implementation PR. Keep old import paths and
historical code intact. Preserve summaries, protocols, manifests, field
notes and small audit tables in Git. For future raw world CSVs, propose
compressed, versioned GitHub Release assets under the corresponding study
tag. Record the immutable source commit, file size, row count, schema,
SHA-256 and retrieval URL in the Git manifest. Verify a fresh download
before relying on it. No migration, external upload or history rewrite
is included here.

### Hopper cost decision · paused

For each of the next two authorized orders, lock one brief and acceptance
suite. Use independent clean contexts at the same base commit. Time the
director's direct implementation and review without revealing Hopper's
output. Separately measure director time and tokens for the order,
review, repairs and retesting. Include the local wait in end-to-end time.
Count common specification effort equally. Compare only equally accepted
implementations. Record local inference separately. No fabricated cost
estimate if usage is unavailable.

| Future comparison | Base and acceptance | Direct director tokens / elapsed | Delegated director tokens / elapsed | Local tokens / seconds | Disposition |
|---|---|---|---|---|---|
| 1 | Pending | — | — | — | Paused |
| 2 | Pending | — | — | — | Paused |

Keep delegation only if the two accepted jobs together reduce director
tokens and elapsed time versus direct work. Missing measurements or a
tradeoff leave delegation paused for Zach's decision.
