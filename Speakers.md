# G001-E · Who is speaking?

## Question and prediction

Can a listener use its recent actions and binary feedback to recover from an unannounced change in speaker? We predict that under forced conflict the memory receiver will trail the identity receiver on the first changed turn, then outperform the mark-only receiver over offsets +5 through +8. These are exploratory predictions made after testing the machinery on synthetic speakers. The study uses no real people or human language data.

## Two tasks

Take all 24 validated G001 sender tables. Freeze them. Start three new receivers for each pairing. This is joint training on two familiar partners, unlike the sequential move in G001-D.

- **Neighbor.** Seed i and its successor, wrapping 1024 to 1001. This includes the compatible 1009/1010 case. A mark itself may suggest which speaker is active.
- **Conflict.** Pair sender i with a copy whose target rows are rotated by one. A target t now elicits the old distribution for (t−1) modulo four. With independent uniform targets both speakers have identical marginal mark frequencies. Only identity or a history that includes feedback can reliably resolve that ambiguity.

Each 24-turn conversation starts with a uniformly sampled speaker. Draw a boundary uniformly from zero-based turns 8–15. Independently switch with probability 1/2 at that boundary, or keep the same speaker. A fresh uniform target generates one sampled mark per turn. A correct patch earns one, a miss zero. Neither the target nor the boundary is an observation. The receiver sees no calendar or seed.

## Three listeners

Each learner predicts the probability of reward for each possible choice. The pre-action input always includes the current mark.

| Arm | Additional information | Reward logits |
|---|---|---|
| blind | None | Four values per mark |
| identity | Current speaker slot 0 or 1 | Base plus a learned offset per mark and slot |
| memory | Recurrent state reset at conversation start | Base plus a mark-specific linear projection of the previous state |

After acting, the memory receiver forms an event from the mark, its own choice and the reward bit. The next state is tanh(previous state × recurrent weights + learned event embedding). The 12-dimensional state persists through the possible switch. No speaker slot reaches this model. Different parameter counts make this a comparison of systems. Performance alone cannot establish an internal concept of identity.

For all arms use binary cross entropy on the chosen action, with 30% uniform exploration and otherwise greedy choices during training. This contextual bandit objective replaces G001-D's policy gradient for all three arms. It uses the same observed reward and no label for unchosen actions. Differentiate through all 24 turns holding sampled actions and feedback fixed. Average over all choices and update with G001 Adam settings. Initialize weights from a zero-mean Gaussian with standard deviation 0.15 and add 0.65 to the recurrent diagonal.

Train 512 updates × 64 conversations × 24 turns per model. No early stopping. NumPy PCG64 uses [first seed, 7, 0] for initialization and [first seed, 7, split, update] for draws. Use split 1 for training and 2 at update zero for evaluation. Arms and tasks share random schedules, target sequences, emission uniforms and exploration draws for a given first seed. Their choices and feedback may differ.

## Evaluation

Freeze weights, disable exploration and replay 2,048 new conversations per pairing and arm twice. Force a switch in one version and no switch in the other. Hold all draws fixed. The pre-boundary rewards must agree. Reset memory between conversations and replay versions. Record offsets −4 through +8. Offset 0 is the first potentially changed mark, before the listener gets any feedback from the new speaker.

The primary contrast is memory minus blind after switching in the conflict task, averaged over offsets +5 through +8, then equally over the 24 pairings. Count strictly positive pair differences. Report both tasks, the identity reference, and signed switch costs (stay minus switch) at offset 0 and over the late window. A positive cost means switching hurt. The optimal blind ceiling with uniform speakers and targets is the sum over marks of the maximum combined sender probability across targets, divided by eight.

A single initialization per pair and shared speakers limit inference. Do not pool turns as independent replications. An advantage might reflect a simple response to errors. Testing transfer to previously unseen speakers would require another design.

## Release

- accuracy.csv contains 3,744 turn-level aggregate rows with hits and denominators. First and second identify the available pair in canonical order, not chronological order.
- training.csv contains 73,728 training batch rewards including exploration.
- summary.json records estimates as fractions, configuration, source fingerprints and code hashes.
- switching.svg and field-note-07.md tell the story. Review the draft against the counts before release.
