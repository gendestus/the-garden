# G003-C · The Meaning of Silence

Does the survival benefit of delivery depend on which symbol arrives, who speaks, or when? The [previous study](artifacts/G003-B/field-note-16.md) found little disruption from shuffling in some populations. The same result could occur when there is only one speaker to shuffle.

## Frozen populations

Verify the published G003-B policy digest before collection. Evaluate both training histories of seeds 3401–3408 at all seven checkpoints, 112 policies in total. All evaluations use the original joint orchard and free local speech. No gradient updates. Calibrate each snapshot on 16 fresh islands (split 91). Pick its most frequent emitted symbol, breaking ties by lowest ID. Define dominant95 by at least 95% of emitted marks going to one symbol in calibration. Estimate the joint distribution of silence and the eight marks across living decisions there.

Use 32 further islands per snapshot (split 92), matched starts, maps, controller draws and routing randomness across conditions. Record 32,256 island outcomes. Replaying the recorded natural schedule must reproduce each island's reported outcomes before interventions proceed.

| Condition | Intervention |
|---|---|
| natural | The frozen controller chooses when and what to send. |
| silent | Suppress every mark. |
| collapse | Replace each nonzero emission with the calibrated dominant symbol. Preserve the live policy's speak decision. |
| timing | Reassign each individual's natural marks in order to uniformly sampled distinct ticks within its original living window. |
| speakers | Permute all marks including silence among living slots each tick, preserving the current island's counts. |
| continuous | Every living inhabitant sends the calibrated dominant mark each tick. |
| random | Draw independently per living decision from the calibrated distribution, matching frequencies in expectation. |
| delay | Deliver to the original recipient four ticks later than usual if still alive. |
| shuffle | Permute marks only among current speakers as in G003-B. |

Retiming fixes an open-loop schedule. A speaker who dies earlier loses later sends. Extra life beyond the original schedule adds silence. Compare realized emissions and deliveries across conditions. Other interventions retain adaptive decisions, so trajectories can diverge. Heard counts occupied inboxes after each step including the last. Altered counts replacements during the built-in shuffle only.

## Profiles and estimates

Profiles count silence and each emitted mark among living decisions. Entropy in bits and dominant share condition on speaking. Blank ratios indicate no opportunities. Resource contexts use the ripe site within harvest reach. Before_joint samples a winning participant's previous decision. After_failure samples the next decision after an eligible attempt lacking quorum, if alive. Contexts can overlap. Responses tabulate chosen actions by current inbox, with zero for no message. These associations do not isolate causation.

For survival per inhabitant and successful joint harvests in the first 63 actions, average matched island differences within seed. Summarize equally weighted seeds with exploratory, unadjusted 95% t intervals. Omit intervals for fewer than two seeds or zero variance. Report the full set and any qualifying dominant95 subset separately. The seven checkpoints reuse the same populations and evaluation islands. The prediction concerns final joint-trained populations. Compare collapse minus silence with natural minus silence, and natural minus timing with natural minus collapse. A small loss alone cannot demonstrate equivalence. Training histories and earlier checkpoints provide context.

## Contact

On 32 common fresh maps (seed 3500, split 93), test all 64 ordered combinations of the eight final joint-trained populations in natural speech and silence. Slots 0–7 use the first policy and 8–15 the second. Include identical partners as home controls. For each of 28 unordered foreign pairs, average both slot orders and subtract the average of both home outcomes. Compare that survival gap with speech against the gap in silence. These pairs reuse populations. Movement and harvesting differences can interact with the channel, so a penalty alone does not establish incompatible vocabularies.

## Collection

Follow the [README](README.md). Local caches preserve completed snapshots and contact jobs. The ten published files include the manifest, profiles, receiver actions, island outcomes, seed differences, estimates, mixed-island records, contact comparisons, vocabulary chart and Field Note 17. Reduced software checks used separate maps, fewer seeds and shorter episodes.
