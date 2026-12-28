# A008 · Does sustained training transfer?

A007 compared three survivor families after one, four and three parent-to-child
steps. More test maps improve precision for those families. They cannot
supply missing generations of learning.

We will run one learning curve through 128 generations, then evaluate
whether selection changes performance on maps withheld from reproduction.
This is an explicit evolutionary training intervention outside the world.
Residents keep the same local observations, choices and ecology. There
is no reward for giving, communicating, building or forming a group.

## Training

Run 16 independent replicates numbered 0–15. Each starts with 24 fresh
A004 genomes, each with 56 independent uniform weights in [−1,1]. Neither
the survivor panel nor the A007 scores seed the new populations.

At each generation put each genome in the same p1 slot on two new maps
shared across the 24 candidates. The other 11 founders are untrained.
Count one lineage-tick per living focal family member before each step,
up to 256 steps. Stop scoring when the focal family is extinct. This
shortcut cannot change its future score because dead agents cannot reproduce.

Sample 24 parent genomes with replacement in proportion to summed family
scores. Mutate each weight independently with Gaussian noise of standard
deviation 0.1. Transmit the tested founder policy, not a particular
in-world child's policy. World histories reset between trials. The
training population persists even if no residents reach tick 256.

The neutral population begins identical. At each generation randomly
permute which neutral parents receive the selected parents' offspring
counts. Thus both arms undergo the same reproductive bottleneck and
identical mutation increments by offspring slot. Neutral policy quality
never determines reproduction. This is a drift control, not a second
independent replicate.

## Evaluation locked before training

At generations 0, 8, 32, 64 and 128, evaluate slots 0, 3, …, 21 on
eight held-out maps per replicate, matched across arms and checkpoints.
Do not choose winners or stop early using these scores. Training layout
seeds are 1000000 + 300 × replicate + 2 × generation + map index.
Evaluation uses 2000000 + 10 × replicate + map index. Initialization and
resampling use separate seed ranges. Total budget is 98,304 training
and 10,240 evaluation trials.

**Primary prediction.** At generation 128 selected populations will
outperform neutral populations on held-out lineage-ticks. Average the
64 paired differences within each replicate and use a two-sided 95%
Student interval over the 16 replicate means. A positive lower bound
supports the prediction, a negative upper bound opposes it, otherwise
leave it unresolved. Earlier checkpoints describe the trajectory.
Compare selected scores with generation zero before claiming absolute
improvement. A win through neutral decline alone is insufficient.

Keep this world and objective fixed throughout. If the curve stays flat
or deteriorates, examine the policy's observations, action probabilities
and reproductive dynamics before committing more compute. If it rises,
freeze the trained populations for later behavioral observation. Neither
outcome by itself establishes cooperation. The objective can favor one
long-lived founder or a large family.

## Run on the Debian host

```bash
GARDEN_WORKERS=8 bash collect.sh A008 --stage
```

This is a CPU run with the repository's Python dependencies. No Ollama
server is needed. Each worker trains one replicate at a time. Run the
same command after an interruption to resume from the last completed
four-generation block per replicate. Changes to the code, protocol or
recorded runtime produce a separate cache. Inspect the six files under
`artifacts/A008` before committing. Raw restart state stays in `runs/A008`.
