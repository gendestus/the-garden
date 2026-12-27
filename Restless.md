# G003-F · The Restless Orchard

[The First Word](artifacts/G003-E/field-note-19.md) found a movement response to marks 6 and 8 without a clear increase in immediate shared harvesting. Does a single delivery interrupt repeated failures? Who benefits over the next 128 decisions?

## Sampling

Use the final joint-trained G003-B controllers on 512 fresh islands per group, split 131. The homogeneous groups are 3405 and 3403. Group 3503 mixes eight of each, alternating slot order by island index. Use the original joint orchard and free local channel. No retraining.

For each island independently draw a start decision uniformly from 32 through 256. Search from there through decision 384 inclusive for the first routed target mark with a living sender and listener. Randomly select one qualifying recipient if several are available. On mixed islands require a cross-population delivery. Selection uses its own random stream. Verify the routed inbox against the original simulation. Record all 1,536 candidate islands, including misses. A blank decision means no qualifying delivery. This samples the next eligible encounter after a random start, not a uniform draw from all messages.

Copy the entire state immediately before the listener acts, including memory, random streams, previous failed attempts and exploration history. Change only that inbox once. Leave every subsequent choice and delivery live. All differences are target minus control.

| Island | Target | Primary control | Additional control |
|---|---|---|---|
| 3405 | Natural 6 | Silence | Common mark 7 |
| 3403 | Natural 8 | Silence | Common mark 4 |
| Mixed | 3405's 6 delivered as 8 or 3403's 8 delivered as 6 | Original foreign mark | Silence |

Other foreign deliveries remain untranslated, including those at the same tick. A single translated message in a raw conversation tests a different intervention from episode-long translation. Survival and selection are evaluated before branching. No island is dropped because the branches happen to agree.

## Measurements

All outcomes are cumulative at 1, 4, 16, 32, 64 and 128 decisions. Each branch starts its counters at zero but keeps the pre-intervention histories. Others means the fourteen slots outside the sender-listener pair, including any already dead. The population sum includes all sixteen.

- **Interruption.** A failure requires an eat action at a ripe site without enough simultaneous participants. A repeat is another such failure at the same site on the very next tick. Prior failure means the listener just failed on the emission tick. This subgroup is defined before branching.
- **Congestion.** Excess sums occupants beyond each ripe site's required headcount per tick. Crowding credits every occupant of an overfull ripe zone. Collisions count lost contests for unoccupied destinations under the original rules.
- **Exploration.** Moves count successful steps. New cells count first visits since episode start by each occupant. New ground counts cells nobody had visited. Discoveries count first sightings of distinct ripe sites in each living inhabitant's five-by-five crop. New food counts first sightings by anyone. Seeing a site regrow does not reset discovery history.
- **Utilization.** Harvests count site events, joint counts multi-person events, sites used counts distinct sites harvested since branching, and meals count recipients. Ripe ticks sum ready sites over the window even after extinction. More ready time can indicate unused supply.
- **Distribution.** Live ticks count decisions ending alive. For bystanders, report counts with positive and negative individual differences in survival and meals, as well as net totals. An unchanging total may hide redistribution. Starting energy can make short-term survival insensitive.

## Reading the results

The two focal comparisons are listener repeat failures by decision 4 among prior failures, and total meals by decision 128 across all selected encounters. Assess each group separately. Compare against congestion, exploration, early movement and individual gains. A decline in failures could arise from lower activity or death. A meal gain alone does not identify its mechanism.

Report paired island means and unadjusted 95% Student t intervals. Leave intervals blank for zero variance or fewer than two observations. An empty subgroup has no estimate. The six horizons overlap and the same two selected controllers recur throughout. Inference is conditional on those policies and eligible events. Treat all results as exploratory.

## Collection

Follow the [README](README.md). The collector checks the published policy digest and caches completed blocks of 16 candidate islands. Repeat the command after interruption. Development checks used separate splits. Publish the manifest, candidate events, branch totals, paired differences, estimates, trajectories.svg and Field Note 20 together.
