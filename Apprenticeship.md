# G003-B · The Long Apprenticeship

The [G003 pilot](artifacts/G003-pilot/field-note-14.md) ended while average survival was still improving. Would more practice change harvesting, waiting and the value of communication?

## Fixed design

This exploratory study leaves the [G003 confirmation](Commons.md) intact. No pilot or confirmation files are inputs. Seeds 3401–3408 are separate from both. Each pair starts with identical 409-parameter weights and follows the original joint and independent harvest economies for 2,048 updates of eight islands. That is 16,384 training islands per policy, sixteen times the pilot budget. Only individual survival supplies the training signal.

Save weights at 32, 64, 128, 256, 512, 1,024 and 2,048 updates. After training, evaluate every snapshot on the same 32 held-out joint-rule islands per seed, with matched random streams. Training uses split 80 and evaluation uses split 81. No checkpoint selection or early stopping. Each checkpoint has five conditions.

- Joint and independent training histories both face the joint rules with free speech.
- Cut prevents delivery for the joint-trained policy.
- Shuffle permutes symbols among active speakers. Inspect altered deliveries since a solitary speaker cannot be shuffled.
- Blind hides bodies and cuts messages while retaining physical interactions.

The principal longitudinal comparison is update 2,048 minus 128 for intact joint-trained survival and early joint harvests. Compare joint against independent at each checkpoint to check whether both histories improve. Early harvests count successful two- and three-person events over the first 63 actions. Survival counts live ticks per starting inhabitant over the whole episode. The other contrasts subtract the intervention from intact joint evaluation.

## Behavioral observations

The observer has access to site requirements. The controller still sees only the original food, body, wall, energy and message features.

- A wait starts with the first failed harvest on a ripe joint site outside an existing wait. Count subsequent decisions while alive in the same harvest zone until harvest, exit, death or episode end. Moving within reach counts. Repeated failures during a wait do not restart it. Mean length is waiting decisions divided by starts, including zero-length and truncated spells.
- Retry is the share of waiting decisions spent attempting harvest. Resolution is the fraction of starts where the site is harvested during the wait, even if the waiter receives nothing.
- For each living non-waiter with a waiter in the five-by-five crop, compare minimum Manhattan distance to those waiters' starting positions before and after actual movement. Record approach, departure or neither. In blind trials these are physical opportunities only. The approach rate divides approaches by opportunities.
- Speech rates count nonzero marks per decision while waiting versus other decisions within reach of ripe joint sites. The gap subtracts the latter from the former. Population composition, food attraction and time alive can affect all these rates.

## Inference and publication

Pool counts across islands within each seed before computing rates. Omit undefined ratios from means and show the contributing seed count. Pair observations before averaging differences. Report equal-weight means and unadjusted two-sided 95% Student t intervals across seeds. Intervals are blank with fewer than two values or zero estimated variance. The seven checkpoints are repeated observations on eight pairs. Treat patterns as exploratory, including any apparent onset of communication. The study cannot distinguish intentional waiting from persistence or prove a vocabulary.

Follow the [README](README.md). The CPU run saves weights, optimizer moments, completed snapshots and training history every 16 updates. Rerun the same command after interruption. Evaluation results are cached separately by seed, checkpoint and condition. Code, settings and runtime versions determine the cache directory under runs/G003-B.

The collector writes eight files under artifacts/G003-B. The manifest records provenance. Policies contain all 112 snapshots. Training records 32,768 updates. Islands contains 8,960 evaluations with raw event counts. Seeds and estimates contain paired results. Field Note 16 and growth.svg present the trajectory.
