| Outcome | Prediction |
|---|---|
| Connected pairs | 75–100% accuracy for most successful pairs |
| Disconnected pairs | Approximately 25% |
| Shuffled signals | Approximately 25% |
| Active vocabulary | 4–6 of the 8 available symbols |
| Cross-population communication | Near chance on average |
| Independent conventions | Substantial variation between populations |


initial run started


G001-C & G001-D
My prediction: Experienced receivers will initially struggle more than fresh receivers when confronted with incompatible conventions. I'm particularly interested in whether that disadvantage persists throughout training.

G001-E
The identity-aware receiver should approach perfect accuracy. The memory-based receiver should initially stumble when speakers change, then recover as it accumulates contradictory evidence.

G001-F
Under noisy feedback, the most successful receivers will exhibit behavioral inertia. They will tolerate occasional failures before abandoning their current interpretation.

Too little inertia and they'll become erratic. Too much and they'll become stubborn.

There is an interesting possibility that the optimal degree of that inertia will depend on how frequently their social environment changes.

And that brings us considerably closer to the original ambition of The Garden. We're starting to investigate how environmental pressures might produce recognizable cognitive behaviors without explicitly programming those behaviors into the inhabitants.

G001-G
Meta-trained inhabitants will sacrifice some initial proficiency with familiar populations in exchange for substantially improved adaptability to unfamiliar ones.

I also predict that episodic memory will become a liability when an individual encounters a previously familiar speaker whose convention has changed sufficiently.

In other words, memory will have both an adaptive value and an adaptive cost.

And once we've established that capability, I think it's time to give these inhabitants bodies, hunger, geography, and the freedom to ignore one another

## G002 · The first island

When communication carries an individual metabolic cost and resources are independently obtainable, stable cooperative communication will be uncommon without an additional mechanism that rewards information sharing.

Cost-free communication may persist without conveying useful information. Under scarcity, communication may instead become associated with competition, resource occupancy, or avoidance.

I predict that the first reliably useful emergent social behavior will be spatial rather than linguistic.

These expectations were stated before implementation. The exploratory pilot tests sensitivity to occupancy, delivery and symbol shuffling. It cannot establish intent or priority of emergence by itself.

## G002-B · The Long Winter

The emergence of useful social behavior will depend more heavily on the distribution of resources than on their absolute abundance.

Clustered resources will increase repeated encounters between inhabitants, creating opportunities for both competition and information exchange.

I predict that the strongest measurable influence of social behavior will occur at intermediate resource scarcity, where inhabitants survive long enough to interact but resources remain sufficiently valuable to influence their decisions.

Under extreme abundance, information will have little value. Under extreme scarcity, inhabitants will have insufficient time to exploit it.

See [the design](Winter.md) for the planned comparisons and limits of the tested ranges.

## G002-C · The Company We Keep

I expect inhabitants trained in clustered habitats to survive longer with visible, harmless foragers than alone. If the food association matters, they should also outperform those with random walkers and guides visiting empty patches.

I expect dispersed policies to show weaker attraction to visible competitors than clustered policies, possibly withdrawing more when competitors are visible.

I expect empty destinations to hurt relative to solitude in clustered terrain. After equal practice, I expect dry-trained copies to recover more of that gap than copies trained alongside foragers. The fixed training budget may be too short for recovery.

See [the protocol](Company.md). These predictions follow the G002-B observations and precede the full G002-C run. A reduced software check used separate maps.

## G002-D · The Accidental Compass

I predict that random walkers will improve survival over solitude on fresh dispersed maps. During the first 63 actions I expect more distinct cells visited and fewer ticks in short movement cycles.

I expect removing the directional response to diminish the benefit and reversing it to reduce exploration efficiency relative to intact walkers. If accurate direction matters, matched random rotations should also weaken the advantage.

These predictions follow G002-C. Software checks used separate maps. See the [protocol](Compass.md).

## G003 · The First Commons

I predict that joint-trained inhabitants will complete at least one extra joint harvest per island during the first 63 actions relative to independently trained inhabitants under the same joint rules.

If the primary prediction is supported, I predict that delivering messages will add at least five survival ticks per inhabitant compared with cutting delivery in the joint-trained population.

See [the protocol](Commons.md) for the effect thresholds, fixed test sequence and pilot-based sample plan. These predictions precede the official pilot.

## G003-B · The Long Apprenticeship

I expect higher mean survival and more early joint harvests at update 2,048 than at 128 for the joint-trained policies. I expect an increase in waiting after a failed attempt and a greater approach rate toward waiters with social cues available than with those cues removed.

My more speculative prediction is that the survival advantage of message delivery will be greater at 2,048 than at 128. Compare symbol shuffling with cutting delivery before attributing any benefit to message content.

These exploratory predictions follow the G003 pilot. See the [protocol](Apprenticeship.md). The G003 confirmation plan was unchanged at that time. See the subsequent retirement decision below.

## G003-C · The Meaning of Silence

Following the G003-B shuffle results, I expect some final joint-trained populations to use one mark for at least 95% of emissions on calibration islands. Among those populations I predict that collapsing speech to that mark retains more than half the average natural survival benefit over silence, provided that benefit is positive. I expect retiming to cost more survival than collapsing the vocabulary and to reduce early joint harvesting relative to natural speech.

Cross-population comparisons are exploratory. See the [protocol](Silence.md). Reduced development checks used separate maps before full collection.

## G003-D · The Rosetta Stone

Following G003-C, I predict that 3405 listeners will attempt harvest more often with mark 7 than with 6 or 3 in matched states. I expect 6 and 3 to favor movement and expect survival costs from replacing these minority marks with 7. I suspect scarcity of a mark alone will be a poor guide to its utility.

Translation and the 3403 comparison are exploratory. Both populations were selected after G003-C. A reduced software check used separate maps before full collection. See the [protocol](Rosetta.md).

## G003-E · The First Word

I predict that translating only 3405's 6 and 3403's 8 in their respective directions will recover at least half the positive full-dictionary survival gain over raw contact at update 2,048. I also expect dictionaries retaining this link to outperform their matched broken controls on average.

For each final population I expect more shared harvests at the sender's site within 32 decisions when the first qualifying target delivery is retained than when it is suppressed. The artificial speaker and developmental trajectories are exploratory.

This link was selected after G003-D. See the [protocol](FirstWord.md). Development checks used separate maps.

## G003-F · The Restless Orchard

I expect natural target marks in 3405 and 3403 to reduce repeat failed attempts by decision 4 among listeners who just failed, relative to silence. Across all selected encounters I expect more island meals by decision 128, with some gains going to bystanders. I expect the same directions for a single translated foreign delivery relative to leaving it untranslated, though the effect may be small.

The congestion and exploration measures test competing explanations. See the [protocol](Restless.md). Development checks used separate islands.

## G003-G · The Four-Tick Mystery

I expect more shared harvests through tick four after a natural target delivery than after suppression in each native population. On mixed islands I predict the same direction for one translated delivery versus raw contact. Where pair meals increase, I expect simultaneous shared meals to account for more than half the net increase.

I expect restoring the first target movement request under silence to recover some of the shared harvest gain, and blocking the request or averaging over random directions to reduce it. The 32-tick comparisons and third-party roster changes are exploratory.

See the [protocol](FourTicks.md). These predictions follow G003-F. Reduced software checks used separate islands.

## G003-H · Which Way?

I predict more shared harvests on tick two in 3405 when listeners use mark 6's direction preferences than when they borrow the silent listener's direction preferences at the same movement rate. The primary contrast is target minus allocation. The horizontal bias and timing in G003-G motivated this choice. All other comparisons are exploratory. Software checks used separate islands.

See the [protocol](WhichWay.md).

## G003-I · The Second Knock

After erasing the first delivery in 3405, I predict that allowing later copies of mark 6 from the original sender will increase shared harvests through tick 32 compared with erasing those copies too. The primary comparison includes all eligible islands. G003-H same-site catch-up motivated the prediction. Reduced checks used separate islands.

See the [protocol](SecondKnock.md).

## G003-J · Return Signal

I predict that erasing the first delivery in 3405 increases the original sender's probability of broadcasting mark 6 at decision two. The primary comparison includes every eligible island. The decision-three delivery counts in G003-I motivated this prediction. Routing, inbox swaps and 3403 are exploratory. Reduced software checks used separate islands.

See the [protocol](ReturnSignal.md).

## G003-K · The Reply

After the first 6 is erased in 3405, I predict more shared harvests through decision eight when the original listener's delivered reply is replaced with 7 than with 3. Include all eligible encounters. I also expect intercepting the next 6 to reduce the gap, an exploratory prediction. The G003-J reply switches motivated this study. Reduced checks used separate islands.

See the [protocol](Reply.md).

## G003-L · The Quiet Fourth Tick

After the first 6 is lost in 3405, I predict more shared harvests through decision eight when the delivered reply is erased than when it is replaced with 7. Include all eligible islands. The tick-four count and the contributions of action, broadcast and memory are exploratory. G003-K motivated this comparison. Software checks use a separate split.

See the [protocol](Quiet.md).

## G003-M · Who Heard It?

I predict that changing the sender's next delivered 7 to 3 for the original listener alone will increase shared harvests on tick four versus unchanged delivery. Include all eligible 3405 islands. The G003-L broadcast decomposition motivated this prediction. Other recipients and muting are exploratory. Software checks used separate splits.

See the [protocol](Audience.md).

## G003-N · In the Wild

When 3 arrives naturally in population 3405, I predict more shared harvests on the second decision after delivery if we keep 3 than if we replace it with 7. Other contrasts and cohorts are exploratory. G003-M motivated this prediction. Software checks used separate splits.

See the [protocol](Wild.md).

## G003-O · Other Partners

Where 7 arrives naturally in 3405, I predict more shared harvests through decision 32 when we preserve 7 than when we substitute 3. G003-N suggested this reversal in an exploratory comparison. The silence control and accounting for other partners are exploratory. Software checks used separate splits.

See the [protocol](Partners.md).

## G004 · The Lean Season

I predict the survival benefit of delivered versus blocked communication will be larger during a temporary loss of solo food than under the normal food schedule. The primary comparison weights all eight single-population controllers equally and counts remaining life through recovery. Mixed communities and shuffled messages are exploratory. Software checks used separate splits.

See the [protocol](Season.md).

## G005 · After the Founders

With communication intact, I predict lower mean living population in mixed communities than in the matched average of their two single-policy controls over decisions 513–2048. The G004 descriptive survival gap motivated this test. Blocked delivery, coexistence and lineage outcomes are exploratory. Software checks used separate splits.

See the [protocol](Generations.md).

## G006 · The Crossing

I predict more occupied islands per region at decision 2048 with a single opportunity to relocate two residents after founder turnover. The primary comparison covers all 28 different-policy pairings, including regions where the transfer rule never fires. Donor costs, destination ancestry and same-policy controls are exploratory. Software checks used separate splits.

See the [protocol](Crossing.md).

## G007 · The Granary

I predict higher mean living population over decisions 513–2048 in mixed communities with local surplus storage than with the original discard rule. Removing or relocating reserves at turnover and single-policy outcomes are exploratory. Software checks used separate splits.

See the [protocol](Granary.md).

## G008 · Who Pays?

At a cost of two personal energy units per deposit, I predict more living contributor descendants than noncontributor descendants per starting island at decision 2048. Include extinctions and reverse founder assignments on matched maps. Other fees and population outcomes are exploratory. Software checks used separate splits.

See the [protocol](Contributors.md).

## G009 · A Changing Inheritance

At a fee of two with mutation, I predict a positive mean contribution probability minus neutral probability summed across living agents per starting island and divided by 16 at decision 2048. Extinctions count as zero. Average within map over eight controllers before computing the 95% interval. Other outcomes are exploratory. Software checks use separate maps.

See the [protocol](Inheritance.md).

## G010 · The Last Harvest

I predict that transferring abandoned reserves increases inhabited islands per four-island region at decision 2,048. Include empty regions and average the paired relay minus local difference over controllers within region before computing the 95% interval. Other measures are exploratory. Software checks use separate maps.

See the [protocol](LastHarvest.md).

## 2026-12-28 · M1 record correction

I retire the [G003 pilot plan](artifacts/G003-pilot/plan.json) for 24 fresh confirmation pairs. The [eight-pair pilot](artifacts/G003-pilot/field-note-14.md) estimated +0.9773 survival ticks from delivery with a 95% interval of −8.112 to +10.07. This leaves the message effect unresolved. Neither the harvesting nor the messaging prediction received the planned confirmation. G003-B through O were exploratory. No confirmation will run unless Zach explicitly reopens it.

## M1 · Viability pilot

My [CUDA prediction](docs/M1-benchmark.md) failed. At 256 worlds the CPU
pool took 381.50 ms versus 502.69 ms for CUDA.

Before the [pilot](docs/M1-pilot.md), I predict that evolved mean occupancy
will be at or below the scripted baseline and the joint gate will fail.
Report both the paired difference and the count inhabited at tick 2,048.
Only ≥58/64 inhabited and a strictly positive paired difference advance
to a separately preregistered confirmation.

Before execution, Zach approved increasing training to 512 generations,
32 communities and four maps per generation. The gate prediction stands.
Report the generation 512 minus 128 development occupancy change by
replicate descriptively. Only generation 512 enters the pilot holdout.

**Resolved December 29, 2026.** The [M1 pilot](artifacts/M1-pilot/field-note-41.md)
matched the prediction of gate failure. Survival was 62/64 and mean
occupancy was 88.445 versus 95.906 scripted. The conditional confirmation
was never triggered. M1 remains open.

## M1 paired pilot · December 29, 2026

I predict a positive generation-512 mean occupancy difference for ReLU
minus retrained linear, and a negative difference for ReLU minus script.
The latter would fail the joint M1 gate regardless of survival. Report
all eight roster differences per comparison and both gate components.
The [protocol](docs/M1-paired.md) fixes fresh seeds and the comparison.

**On hold · December 29, 2026.** The [linear counterexample](docs/M1-hold.md)
changes the priority of the paired run. The prediction above is unscored.
Preserve any already generated data and disclose its status before
another design decision. The original M1 failure stands.

## M1 · Food-limited qualification · December 29, 2026

I predict the script and the single hand-set linear candidate will
survive on ≥58/64 maps each, with linear late mean occupancy ≥90% of
scripted, and that the remaining environment checks will pass on both
panels. A development failure leaves qualification unobserved. Any
failure stops the process. [Protocol and weights](docs/M1-qualification.md).
