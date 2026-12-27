# G003-D · The Rosetta Stone

[The Meaning of Silence](artifacts/G003-C/field-note-17.md) suggested that populations 3405 and 3403 rely on minority marks. Both were selected after seeing the results. This study examines those two frozen joint-trained controllers at update 2,048. Fresh islands can test repeatability within each controller. They cannot establish prevalence across training runs.

## 1. Substitute one mark at a time

On 64 new joint islands per population (split 111), record natural emissions and outcomes for up to 512 ticks. Replay the schedule separately for each of 64 ordered substitutions from 1–8 to 1–8. The diagonal must reproduce the original island metrics. In matrix.csv positive means the original survived longer. Replacements count emissions changed at the source, including those nobody heard.

Keep speaker slots and timing fixed. Dead speakers cannot emit, and extended lives add silence. Actions, movement and routing still respond to the evolving world. This removes live adaptation of speech. It also differs from collapsing all minority marks simultaneously. Inspect 3405's 6 → 7 and 3 → 7 costs alongside less frequent substitutions and their exposure counts.

## 2. Change a single decision

On 64 other islands per population (split 112), run 32 ordinary decisions. Pick the first slot within harvesting reach of a ripe joint site, falling back to slot zero. Branch the complete world, random streams and memory at that instant. Force just the focal inbox once to silence or each of eight symbols. Subsequent decisions use natural delivery.

Listeners.csv gives exact immediate action probabilities and outgoing probabilities including silence. Action IDs 0–5 mean stay, north, south, west, east and harvest. The next 32 decisions supply the sampled first action, stationary ticks, waiting ticks, speech count and meals won. Waiting counts stationary decisions in reach of a ripe joint site that remains unharvested, including blocked movement. It cannot establish intention. Compare branches within island and inspect the fallback flag joint_in_reach.

## 3. Elicit sender responses

Senders.csv crosses previous and current center food presence, an optional neighbor to the east, energy 20 or 80 and all nine inbox inputs. The previous observation has one more energy, the same neighbor condition, silence and zero initial memory. No other resources, bodies or walls appear. Each row gives the action distribution and the distribution of outgoing symbols including silence.

Persistent ripe food and one tick of energy loss model observations consistent with a failed harvest. Present then absent food models depletion. The controller has no input for its previous action or a failed attempt. A failed attempt and a passive wait with identical observations must give identical outputs. These are observation interventions, not claims about the frequency of such histories.

## 4. Translate across populations

For each mark subtract the no-message action probabilities in each of the 16 synthetic situations. Match the resulting 96-component vectors by minimum total squared-error assignment, with no test-island fitting. Dictionary entries map 3405 to 3403, with the inverse used in reverse. Zero stays zero. The dictionary matches motor effects, without assigning human meanings.

On 64 common fresh islands (seed 3501, split 113), compare each home population with 8+8 mixtures in both slot orders. Compare raw contact, silence, eight seeded arbitrary bijections and the fitted dictionary. Only foreign deliveries change under translation. Reconstruct the original speaker using the paired tie-breaking stream and verify the raw inbox before applying any change. Foreign counts routed cross-population deliveries, including identity matches. Changed counts only actual replacements.

Average slot orders, home populations and arbitrary maps within island before computing paired contrasts. Look for a raw deficit against home, then a translated gain over both raw and arbitrary contact. Report the residual gap and silent comparison. Differences in nonverbal strategies may persist. All 95% t intervals describe paired island variation conditional on the controllers and maps of symbols. They are exploratory and unadjusted for the many comparisons.

## Replay and publication

Use the [collector](README.md) with the original G003-B policy bytes. Repeat to reuse completed substitution and contact jobs. Ten outputs include the manifest, dictionary, six CSVs, Field Note 18 and replay.html. Download and open that self-contained file locally. It uses the first natural island per population, with no outcome selection. Each frame shows a pre-action observation, received and outgoing marks, chosen action and the controller's probabilities. The orchard reveals site requirements to the viewer only. The crop's center food bit also indicates adjacent harvest reach.

Reduced software checks used separate splits and shorter episodes. The full run requires no training.
