# The Garden · Field Note 08
## The unreliable narrator

A listener picked the right patch. It got a message saying it had missed. Should it change its mind?

Until now, the feedback in these conversations had been honest. This time I flipped some of the answers. I kept a separate score of the meals actually found.

One listener moved to the next possible speaker after a single reported failure. Another waited for two consecutive failures. I tried several patience settings, including one that never changed its initial guess. I also trained two listeners that could learn their own response to a missed meal.

### When did waiting pay?

These are true scores with familiar speakers. The wait column gives the best consecutive-miss threshold among the rules I tried. I picked it after seeing the scores. The rules and Bayesian listener received the dictionaries. The two neural listeners had to learn them.

| Switch pattern | Flipped | Wait | One miss | Best rule | Memory | Gated | Bayesian |
|---|---:|---:|---:|---:|---:|---:|---:|
| none | 0% | 1 | 92.4% | 92.4% | 92.4% | 94.9% | 96.1% |
| none | 5% | 1 | 84.6% | 84.6% | 90.8% | 92.9% | 95.2% |
| none | 15% | 2 | 74.9% | 78.0% | 85.9% | 87.2% | 91.9% |
| none | 30% | 2 | 67.0% | 69.8% | 76.2% | 76.9% | 82.4% |
| single | 0% | 1 | 84.1% | 84.1% | 84.9% | 87.0% | 91.1% |
| single | 5% | 1 | 79.9% | 79.9% | 83.3% | 85.1% | 89.2% |
| single | 15% | 1 | 73.0% | 73.0% | 79.4% | 80.4% | 84.5% |
| single | 30% | 1 | 66.3% | 66.3% | 72.4% | 72.6% | 76.1% |
| repeated | 0% | 1 | 74.0% | 74.0% | 75.8% | 77.0% | 79.5% |
| repeated | 5% | 1 | 72.0% | 72.0% | 74.7% | 75.7% | 77.4% |
| repeated | 15% | 1 | 68.3% | 68.3% | 72.3% | 72.7% | 73.9% |
| repeated | 30% | 1 | 64.4% | 64.4% | 68.3% | 68.2% | 69.8% |

![True meal accuracy by patience threshold](patience.svg)

With 15% of answers flipped, I measured how much accuracy changed when a listener waited for two misses instead of one. Subtracting the change in conversations with repeated speaker changes from the change in stable ones gave +5.86 percentage points. A positive difference favors greater patience in stable settings.

### The instant after a lie

In conversations with one switch and 15% unreliable feedback, I asked what the gated listener would choose if the same button appeared again immediately. After a correct answer that was falsely marked wrong it changed its choice 40.9% of the time. After a correctly reported success the figure was 0.0%. The hypothetical choice never affected the next turn.

This measures a change of answer. It cannot establish that the listener decided a different speaker had taken over. The hidden-state readout asks a separate question about whether speaker information was available.

### An unfamiliar room

I replayed that same condition with speakers whose dictionaries the neural listeners had never practiced. The gated listener went from 80.4% with familiar speakers to 29.5% with the newcomers. Blind guessing averages 25%. The rule-based listeners still had access to the correct dictionaries, so they had an advantage here.

*Exploratory synthetic conversations. [Scores including strangers](accuracy.csv) · [Revisions and readout](behavior.csv) · [Selected trajectories](trajectories.csv) · [Settings](summary.json). Draft prepared with ChatGPT.*
