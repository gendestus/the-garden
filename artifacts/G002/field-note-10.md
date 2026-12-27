# The Garden · Field Note 10
## The first island

In the first phase, someone always pressed a button. On this island I gave the inhabitants a ninth choice. They could say nothing.

Sixteen inhabitants start with 64 units of energy each. There are twelve places to eat. An inhabitant can see only two squares in each direction. Pressing a button usually costs as much as living another turn. The nearest listener might be a competitor for the very meal that keeps the speaker alive.

I first sent out a random walker and a simple forager that heads toward visible food. Then I trained five populations on the same sequence of landscapes. Each learner earned credit for its own time alive.

[Open the first island replay](replay.html) by saving the HTML file and opening it in a browser.

![Survival across the seven populations](survival.svg)

| Population | Time survived | Meals per island | Turns speaking | Islands empty at the end |
|---|---:|---:|---:|---:|
| random | 13.00% | 1.4 | 0.00% | 100.0% |
| forager | 32.07% | 55.1 | 0.00% | 22.9% |
| silent | 22.47% | 24.1 | 0.00% | 77.1% |
| vocal | 20.55% | 20.6 | 2.08% | 71.9% |
| scrambled | 21.67% | 23.2 | 2.24% | 69.8% |
| free | 23.14% | 25.9 | 64.50% | 76.0% |
| cut | 19.80% | 19.1 | 3.10% | 79.2% |

The silent population had no voice. Vocal paid to speak. Scrambled paid too, but the buttons were shuffled among speakers on each turn. Free could speak without spending energy. Cut paid for messages nobody heard.

### Did anyone listen?

I froze the trained policies and replayed the islands. In one version, I shuffled the marks. In another, I silenced delivery while preserving the cost of sending. Positive numbers mean the intact channel bought more survival time, in percentage points.

| Listener population | Intact minus shuffled | Intact minus muted | Deliveries changed by shuffling |
|---|---:|---:|---:|
| vocal | -0.01 | -0.01 | 107 / 915 |
| free | -0.21 | -0.24 | 26,871 / 41,562 |

A lone speaker has nobody to swap marks with. When few deliveries changed, the shuffle tells us little. Muting also removes information carried by timing.

### What could they learn by watching?

I hid other bodies from the silent population while leaving collisions in place. Visible neighbors changed survival by +0.07 percentage points. This tests the use of occupancy information. It cannot distinguish avoidance from attraction or establish intent.

This is a pilot. Shared weights can make inhabitants act alike, and even a random policy speaks sometimes. Before calling any behavior communication, I want to see whether changing what arrives reliably changes what listeners do.

[Paired outcomes](islands.csv) · [Study design](../../Island-Pilot.md) · [Summary](summary.json). Draft prepared with ChatGPT.
