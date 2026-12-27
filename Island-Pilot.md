# G002 · The first island

**Pilot, not confirmation.** Can inhabitants learn to forage, and is there enough interaction to test whether communication helps survival? Read the [original plan](Island.md) and [predictions](PREDICTIONS.md). No previous policies are imported. These are new inhabitants facing an individual survival problem.

## World

Each island starts with 16 inhabitants and 12 food sites placed uniformly without replacement on a 32 × 32 grid. Sites are initially full. Empty squares carry no site indicator. There is no wrapping, birth, attack, exchange or group reward.

1. Observe a centered 5 × 5 crop of walls, food and other bodies. A learner gets its own energy and the nearest audible mark from the preceding tick. No absolute position, speaker ID, direction of transmission or global clock is supplied.
2. Sample wait, one of four cardinal moves or eat. Separately sample whether to broadcast and which of eight marks to use. Resolve destinations simultaneously. Walls and previously occupied squares block movement. A uniform random priority breaks ties for empty destinations.
3. Each living inhabitant starts with 64 energy. Charge one per tick plus the arm's price per broadcast, regardless of audience. Eating on a full site adds 40, capped at 100. A meal can save an inhabitant on its final turn. Food consumed at tick t returns at t+32. Remove inhabitants at zero after resolution.
4. Use pre-move Manhattan distances up to four, excluding self. Each surviving recipient hears the nearest broadcaster, with independent uniform tie breaks. An inhabitant can send on its last turn. Delivery reaches the next observation. No messages persist in the environment.
5. Award one to each individual still alive after resolution. At most 512 ticks. After extinction, all remaining rewards are zero. An inhabitant that never eats or speaks takes 64 actions and receives 63 survival points.

## Conditions

| Arm | Price | Delivery |
|---|---:|---|
| Silent | 0 | No emissions or reception |
| Vocal | 1 | Intact |
| Scrambled | 1 | Shuffle emitted marks among that island's actual broadcasters each tick |
| Free | 0 | Intact |
| Cut | 1 | No reception, even if an inhabitant pays to speak |

Silence and the spatial pattern of emissions survive scrambling. Repeated marks and solitary broadcasts may leave the delivered message unchanged. Track actual changed deliveries. Even with no useful signaling, the stochastic controller can speak. Positive cost may select for silence before useful conventions arise.

## Learning

One shared controller per arm and seed. Eight parallel training islands share its weights within an update. Each inhabitant has separate recurrent state. Different seeds and arms never share learned parameters. A geometric encoder summarizes directional food, bodies and walls, weighting nearby tiles more strongly. It also supplies flags for food underfoot, food in view, visible neighbors and walls. No movement or eating rule is hard-coded into the learned policy.

The pilot uses a fixed exponential trace (75% previous state, 25% new observation) over energy, the four flags and the eight incoming mark indicators. This simple recurrence limits interpretation of null effects. The 409 learned coefficients control action, broadcast and symbol probabilities, including directional movement terms and a coefficient for eating on food. The speech gate starts near even odds. A separate mark distribution prevents eight mark choices from drowning out silence.

Use episodic REINFORCE. Accumulate each inhabitant's log-probability gradients across its own living actions, including the mark choice only on spoken turns. Multiply by its own lifetime minus the mean lifetime on the other seven islands in that update, divided by 512. Average across individuals. No sender receives a listener's reward. Shared weights still permit indirect transfer. Adam uses G001 moments and an effective learning rate of 0.03. No entropy or communication bonus. No explicit payoffs for proximity, food discovery or meals.

## Evaluation

Four exploratory seeds 2101–2104. Each policy trains for 96 updates and is evaluated on 24 fresh islands. Seeds 31, 33, 37, 41 and 42 were used during development. Benchmark a uniform random actor and a scripted forager with the same crop, eating when on food and moving toward the strongest directional food signal otherwise. Both remain silent. The runner stops before training if the forager fails to beat random on average. Inspect ceiling and floor effects separately.

Use PCG64 keys [2702, seed, split, index, purpose]. Split 0 initializes weights, 1 trains by zero-based update and 2 evaluates with index zero. Purpose 0 generates maps, 1–3 movement priorities, acoustic ties and shuffles, 4–6 action, broadcast and symbol uniforms, 8 weights. Each channel consumes all relevant streams at fixed shapes. Match terrain, starting positions and random draws within seed. Once decisions differ, paths can diverge.

Primary descriptive outcome is total live ticks divided by 8,192. Compare within seed, averaging islands first. Read all four paired differences. Island rows share policies. Do not count them as independent training replicates.

- With vocal and free weights frozen, compare intact versus scrambled delivery and intact versus muting. Muting keeps the original transmission price. Intact minus muted includes timing information. Intact minus shuffled is only informative with enough altered deliveries. Shuffling free broadcasts preserves zero price, even though the separately trained scrambled arm pays one.
- Compare separately trained vocal and cut arms for the effect of access to delivery during learning and evaluation together.
- Freeze silent weights and remove all visible neighbors, preserving physical collisions. Intact minus hidden estimates reliance on visible occupancy. It cannot by itself demonstrate a social strategy. The policy may simply encounter unfamiliar observations.
- Measure adjacent-agent decisions, contested moves lost, meals, costs, symbols, actual delivery, extinction and final survivors. The replay includes evaluation island zero of the lowest seed by design. It is illustrative.

## Release and decision

islands.csv has 1,152 rows covering 12 views × four seeds × 24 islands. training.csv has 1,920 rows. policies.json stores final weights. summary.json records hashes, parameters, outcomes and paired contrasts. survival.svg, replay.html and field-note-10.md support review. Open the HTML locally for turn-by-turn inspection. The deterministic cache under runs/G002-cache is local and keyed by configuration, code and runtime versions. Do not run two writers against the same cache. After interruption repeat the same command to reuse completed training jobs. A partial job restarts at update one.

Before confirmation inspect whether learners outperform random, whether messages are delivered and actually perturbed, and whether effects are consistent across seeds. If starvation or ceiling effects dominate, revise ecology or learning on new pilot seeds. If useful signaling is plausible, test it on held-out seeds with distance and timing controls. Neither speech volume nor an isolated positive survival difference establishes cooperation or deception. Freeze a separate confirmation plan after this pilot.
