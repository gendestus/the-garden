# Development and research decisions

Keep one simulation. Add experiments as clients of the world and mind interfaces. Keep the archived results and original decisions at their original commits.

## Engineering changes

- Describe the invariant or capability being added. Include a failing case and a regression check.
- Run `python -m unittest discover -v`. Report any optional checks that were skipped.
- If shared physics changes, run the V1 comparison and explain any intentional differences. Version incompatible replay changes.
- Keep model checkpoints, generated replays and raw runs outside the source tree or under ignored `runs/`.
- Keep automatic merging disabled. Human review owns the decision to merge.

## Research changes

Before substantial training, agree on the question, the rival explanation, training and evaluation populations, controls, seed plan, outcome, uncertainty estimate, compute ceiling and stopping rule. Identify what decision each plausible outcome will change. A human approves the research direction and budget.

Record failures with the original criteria. Treat selected examples as exploratory. A proposed follow-up is a separate decision. Do not change the environment or reclassify a result to make an old benchmark pass.

Separate engineering evidence from scientific evidence. A scripted positive control establishes that a signal can get through. It cannot establish invention, cooperation, culture or intent.
