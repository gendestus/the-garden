# G003-E · The First Word

[The Rosetta Stone](artifacts/G003-D/field-note-18.md) gave us a clue. All three top-performing arbitrary dictionaries translated 3405's 6 into 3403's 8. We selected this pair after seeing those results. We now test the link on fresh maps. The title poses a question about function. It does not assign a human meaning.

## One link

At each of the seven frozen G003-B checkpoints, mix eight inhabitants of each population on 64 new islands (seed 3502, split 121). Match maps and random streams. Average the two slot orders within island. Translate only foreign deliveries and verify each original inbox against the island router.

- Raw leaves all deliveries alone.
- Single changes 6 from 3405 to 8 for 3403 listeners and 8 from 3403 to 6 for 3405 listeners. Other incoming marks pass through, so this rule can merge two marks.
- At 2,048 updates also test the published full dictionary and all seven ways of exchanging the output for 6 with one other nonzero output. This breaks the correspondence while preserving a bijection.
- Generate 16 random bijections containing the correspondence. Pair each with a control that swaps its 6 output with another random nonzero input's output. Neither control breaks silence. Average within each map family before computing paired intervals.

Primary contrast is single minus raw survival at 2,048. Compare it with full minus raw. Define a substantial recovery as a positive single gain at least half the positive full gain. This is descriptive. Check full minus broken and matched random dictionaries for sensitivity to the other changed mapping. A successful translation need not imply shared intent.

## Spatial observations and one-message interventions

Use separate homogeneous islands per population, with the population seed and split 122. Count every target delivery with 32 subsequent decisions available, including repeated deliveries. Multiple recipients count separately. Record movement on the next action against the sender's position at emission. When the sender was in reach of a ripe joint site, also measure movement relative to that site. Distances are Manhattan and stay anchored to the original coordinates.

For the paired intervention select the first target delivery from such a sender who remains alive, with the site still ripe and the listener outside its harvest zone. Break ties by lowest receiver slot. Repeat the identical history through that delivery, then leave it alone, suppress it, or replace it with the population's common mark (7 for 3405 and 4 for 3403). Only that inbox changes once. All subsequent behavior is live. Check that all arms selected the same event. Omit islands without a qualifying delivery and report the sample size.

Entry means crossing from outside to within one step of the site while alive. Harvested means the listener earned food there. Shared requires both sender and listener to earn food there on the same tick. Measure these over the next 32 decisions. Count sender and receiver live ticks both within that horizon and through episode end, capped at tick 512. Short windows can conceal survival changes while starting energy lasts.

## The artificial speaker

At decision 32 on split 123, place a virtual speaker on a ripe joint site two to four steps from a listener. Select the first eligible listener and site by slot and site index. Inject one target mark, silence or the common mark directly into that listener's inbox. The speaker has no visible body, policy, appetite or participation in the quorum. This controlled delivery bypasses competition for the inbox. The listener gets no source coordinates. Movement toward a site may depend on its own local observations.

## Development and inference

Reuse the same held-out maps across checkpoints. Keep the final mark IDs fixed even if earlier populations used different conventions. History.csv averages the [G003-D synthetic situations](Rosetta.md) to track emission with and without food and harvest probability after silence or the target mark. Early scarcity of a mark may leave few eligible probes. The checkpoints cannot date an exact onset.

Intervals are unadjusted paired 95% t intervals over islands conditional on two selected controllers and fixed dictionary draws. No interval is reported for fewer than two observations or zero variance. Repeated deliveries, map permutations and checkpoints are not independent training replicates.

## Publication

Follow the [README](README.md). No retraining required. The collector verifies the G003-B policy digest and caches complete jobs locally. The eight files are the manifest, maps, contact outcomes, events, probes, history, estimates and Field Note 19.

Maps lists forward then reverse arrays indexed by received ID including silence. Contact records first population by slot order. Events contains island sums. Use target as the denominator for sender movement and live ticks, and joint_site for resource outcomes. Eligible counts all qualifying opportunities. Probes records one selected event per eligible island and arm. Missing sender fields for virtual speakers are intentional. The software checks used separate splits.
