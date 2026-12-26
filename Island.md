# From two learners to an island
## Follow-up designs · exploratory until separately frozen

G001 is a test fixture. The island changes the question to whether optional signals pay for themselves when individuals can eat alone.

### G002 · the first island

Start with a headless 32 × 32 bounded grid, 16 agents, 12 food sites sampled without replacement and 512 ticks per episode. Spawn agents separately on empty tiles. Each agent observes a 5 × 5 local crop of walls, food and occupancy, its own energy and the previous tick's nearest non-silent mark within Manhattan distance four. Give no sender ID or global position. Resolve equidistant senders uniformly. A silent channel carries only a null token.

Choose one of wait, four cardinal moves or eat, plus silence or one of eight marks. Resolve moves simultaneously. Block occupied destinations and choose a random winner for contested empty tiles. Eat consumes one food on the current tile. Regrow it after 32 ticks. Begin with 64 energy, subtract one per tick and one extra per emitted mark, add 40 for food up to 100. Remove agents at zero after food resolution. Reward each agent one per tick survived. No team bonus. Track extinction, consumed food and messaging costs. Empty islands remain empty to the time limit.

Pilot food density and energy on separate seeds. Check a scripted local forager against a random walker. If both always die immediately or always survive, revise before training. Start with a small recurrent policy shared within each island, individual hidden states reset at episode start and independent weights across islands. This can produce shared conventions by construction. Treat it as an engineering baseline.

Compare intact training with matched training where transmission still costs energy but nobody receives anything. For frozen intact policies, scramble mark identities among senders each tick while retaining who spoke and when. Count how often delivery actually changes. Silence, timing and motion can carry information. Test complete muting separately. Primary candidate outcome is total live agent-ticks divided by 8,192 per episode. Pair terrain and initial conditions across arms. After trajectories diverge, positions will differ. Use independent training seeds as replicates. Freeze sample size and endpoints after the pilot.

Scale to 128 inhabitants only after measuring time, host RAM, VRAM and archive growth. Archive event deltas and periodic snapshots. Build the Unity viewer around replay data. Stop writing traces if free space reaches the reserve you set in advance. Preserve checkpoints first.

### G003 · what survives the founders?

First demonstrate a reproducible convention across independent populations. Freeze inherited weights at a common pre-convention baseline for newcomers. Give one cohort contact with experienced residents, another matched exposure to recorded but scrambled demonstrations, and a third no teachers. Replace residents gradually. Evaluate after all founders are gone, then again after another turnover. Keep terrain cues, stored artifacts, shared optimizer state and inherited memories from leaking the answer. Measure both task performance and agreement with the original population's specific convention.

A behavior that reappears everywhere may be easy to rediscover. A convention that follows the teachers across identical landscapes is a stronger lead. Only then introduce persistent artifacts, separate their effects from direct teaching and consider the eight environmental variants. Change one factor at a time before combining them.
