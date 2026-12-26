# G001  /  The eight buttons
### Design freeze candidate · version 1.0 · no observations collected

**Question.** When rewards are shared and information is split, can two independently initialized learners acquire a useful signaling convention? The prediction is that keeping a trained sender's marks aligned to the correct trials improves the receiver's success by at least 10 percentage points relative to scrambling delivery. Ten points means one extra meal per ten attempts, a design choice made before observing outcomes.

**Scope.** This is a calibration task before the island. It isolates signaling from navigation, scarcity, survival, reproduction and memory. We supply the channel, roles and common interest. A successful run demonstrates task-specific use of information. It cannot establish language, altruism, cultural inheritance or independent invention of a channel.

## One trial

1. Draw a fresh, independent, uniformly distributed target t in {0,1,2,3}. The patch labels stay fixed. The sender sees only a four-element one-hot encoding of t.
2. Sample a mark m in {0,…,7} from the sender's categorical policy. Pass only a one-hot mark through the channel. The receiver sees no target, coordinates, sender logits, trial index, batch statistics, reward history or shared mutable state.
3. Sample one patch a from the receiver's four-way categorical policy. Both receive 1 if a equals t, otherwise 0. End the trial. No other reward or persistent state. All buttons are available on every trial. No marks begin with a prescribed meaning.

An uninformed receiver has expected accuracy 25% because the target is uniform and independent of its choice. Swapping the names of the delivery symbols consistently at both ends should leave the outcome unchanged.

## Reference learner and budget

Use separate feedforward networks for each role. Each has a single 32-unit tanh hidden layer and linear logits, Xavier uniform weights, zero biases, float32. Independent initialization and sampling streams. No shared parameters, normalization, recurrence or gradients through the sampled mark. Batch parallel trials for a single pair share parameters. Each seed trains its own pair from scratch.

Use REINFORCE with Adam (learning rate 0.003, betas 0.9 and 0.999, epsilon 1e-8, no decay). For each role minimize the batch mean of −(reward − b) log p(sampled action) − 0.01 H(policy), with entropy in nats. Detach the advantage. Both optimizers step once after both actions, using the same pre-update forward pass. Initialize b at 0.25 and set b ← 0.95 b + 0.05 mean(reward) after each update. For the receiver compute probabilities from the delivered mark. The sender always scores its own emitted mark.

Run 512 trials per update for 1,024 updates. Save initialization and updates 64, 256, 512 and 1,024 with optimizer, baseline and RNG state. Use only the last checkpoint for confirmation. No early stopping or best-seed selection. Compare a CPU implementation against batched accelerator execution for time and memory before choosing a backend. Batch over pairs if helpful, keeping baselines and optimizer state independent.

## Trials and controls

Use a root seed plus stable numeric stream IDs for initialization, targets, sender draws, receiver draws, noise marks and evaluation shuffle. Record the RNG implementation. Derive draws by split, seed, step and stream so an extra draw in one branch cannot move another. Never expose RNG keys to agents.

For each seed train two arms with matching initial weights and exogenous draws. Keep optimizers separate.

- **Connected.** Deliver m unmodified during training.
- **Cut.** Substitute a fresh uniform random mark independent of t and m on every training and evaluation trial. Keep both networks and their updates. This arm detects accidental information paths and estimates performance without a usable wire.

For each seed generate 8,192 fresh evaluation targets, independent of training. Freeze all learning. Sample from the policies, no argmax. Use identical targets and receiver sampling uniforms across conditions. Cache the connected sender's emitted vector once. Evaluate connected intact and again with that vector indexed by one independent uniform random permutation of all 8,192 trial indices. Keep fixed points and repeated marks. This preserves the exact histogram. Evaluate the cut pair with independent noise on those same targets. Save raw hits for each condition.

**Mechanism check.** At the final connected checkpoint enumerate the four inputs and eight possible deliveries. Save P(mark | target) and P(choice | delivered mark). Compute the exact expected intact accuracy as the sum over t,m of P(m | t) P(a=t | m) / 4. Compare with sampled accuracy. Inspect any absolute gap over 0.04 before interpreting results. Do not select checkpoints from this check.

## Milestones and integrity gates

**G000 · before learning.** Test all 32 target/mark combinations. Hold delivery and receiver uniform fixed while changing the target. The receiver's observation, probabilities and choice must match exactly. Verify that the reward table is the identity matrix across target and choice. Force an oracle to send t and decode marks 0–3 as their indices. Expect 100% intact. Over 65,536 fresh trials use a fixed receiver always guessing zero, then the oracle with shuffled delivery, then a receiver mapping independent uniform marks modulo four. Each control must score 24–26%. Verify equal histograms before and after shuffling. Resume a checkpoint and compare a short continuation to uninterrupted execution on the same deterministic backend. Log any nondeterminism. Fix failed checks before training.

**Pilot · seeds 101–104.** Run both arms and the full evaluation. Check for nonfinite gradients, broken isolation and collapsed policies. Collapse is a learning outcome. Keep it in the record. Estimate total runtime from measured runtime per pair of arms × 24 plus compilation and reporting. The confirmation budget is 25,165,824 training trials, two decisions each, plus evaluation. Record compilation and steady-state timing separately. Pilot data never enter confirmation. If changing the learner, version the plan and repeat a fresh pilot.

**Confirmation · seeds 1001–1024 inclusive.** Fixed resource budget of 24 independent seed pairs, not a formal power calculation. One row per seed. No interim decisions based on effect size. Keep failed attempts. Resume infrastructure interruptions with the same seed and state or restart exactly from that seed and record why. If an implementation defect changes outcomes, archive the batch as invalid, revise the protocol and use a new untouched seed range with a matching version of the reporter. Never silently discard a seed.

## Decision rule

The independent unit is a trained seed pair. For each seed compute 100 × (intact hits − shuffled hits) / 8192 in percentage points. Average equally over seeds. Compute a descriptive 95% percentile interval by resampling the 24 seed differences with replacement 20,000 times using Python random.Random(2601), sorted endpoints at zero-based indices 500 and 19499. Publish all points, mean accuracies, interval, positive count and controls. The interval describes training-seed variability under this design. It cannot quantify transfer to other tasks.

- Halt interpretation if pooled shuffled or cut accuracy is outside 24–26%, any seed control is outside 21–29%, or integrity tests fail. These are diagnostic tolerances. Inspect the code and report the anomaly.
- Lower bound above 10 points supports the prespecified practical effect. Upper bound below 10 puts the effect below that target. Otherwise the practical question stays open. Report whether zero is inside the interval separately. A small positive effect can still be interesting.
- Pilot curves, cross-pair transfer and individual symbol meanings are exploratory. For transfer, pair each sender with the next seed's receiver in ascending order, wrapping at the end, and evaluate fresh trials. A poor transfer score could reflect arbitrary symbol assignments. Inspect both probability tables before writing about dialects.

## Data contract

Store runs/G001/<seed>/<arm>/ with manifest.json, checkpoints, metrics.csv and evaluation data. Manifest fields include protocol version, commit, dirty diff, seed, stream mapping, device, dependency lock, config, start/end UTC, peak host/GPU memory, status and restart history. Metrics columns are update, trials, reward_mean, sender_entropy, receiver_entropy, baseline, seconds. Keep evaluation rows keyed by seed and trial with target, emitted, delivered, source_trial, receiver_uniform, choice, reward and condition. Use zero-based indices. Save the final policy tables alongside them. Export counts into results.csv in the supplied order. Keep full paths and machine identifiers out of public releases.

For a reproducible scene, find the first intact hit that becomes a shuffled miss in seed 1001, ordered by trial index. If absent say so. Include both deliveries, choices and target. This deliberately selected example illustrates mechanics. The full table carries the inference.
