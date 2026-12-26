# The Garden · Field Note 04
## A stranger takes the other seat

Imagine the food is on patch zero. The sender from 1001 presses button 7 about 50.3% of the time. Given that mark, its usual partner picks patch zero with probability 99.98%. The visitor from 1002 picks it with probability 0.51%.

I chose the first two seeds, the first patch and its most likely mark to make this example reproducible. These probabilities come directly from the frozen learners.

I moved each receiver one seat around a circle, wrapping the last seat back to the first. On 8,192 fresh trials per sender, the original partners scored 99.95%. After the switch they scored 28.51%. Blind guessing averages 25%.

Then I tried every possible introduction. With only four patches and eight marks I could calculate the exact chance of a meal by following every path from patch to mark to choice.

![Expected success for each pairing](heatmap.svg)

Across the 552 unfamiliar pairings the expected success rate averaged 24.68%, ranging from 0.01% to 98.92%. Original partners averaged 99.96%. The same 24 senders and receivers appear repeatedly, so these cells share evidence.

The two extremes are worth a closer look. Sender 1015 and receiver 1005 found food 8,100 times in 8,192 attempts. Sender 1002 and receiver 1011 found food 0 times in just as many. I picked these two after ranking the unfamiliar pairs by expected accuracy.

A successful introduction can happen because two learners happened to assign the same button to the same patch. What would it take for partners who disagree to work out a new convention?

*Exploratory G001-B analysis of frozen G001 policies. No retraining. [Pair-level data](compatibility.csv) · [Run details](summary.json). Draft prepared with ChatGPT.*
