# The Garden · When a familiar word means the wrong thing

*Phase One retrospective · Seven experiments with eight buttons, four patches of food and a listener called 1010.*

I ran 48 contests between an experienced listener and a copy of its younger self. Each had to learn a new convention. The younger one won 47 times. I wanted to meet the exception.

It had a number, 1010. That's the random seed that gave the listener its starting weights. Its usual partner had a habit of pressing button 2 when food was on the first patch. The new partner preferred button 0. Within a few dozen training updates, 1010 could reliably find food with the newcomer. When I brought back its old partner, it still found food **99.57% of the time**.

I had expected a story about forgetting. Instead, I found myself looking at two tiny dictionaries.

| Food location | Old partner 1010 | New partner 1009 |
|---|---:|---:|
| First patch | 2 | 0 |
| Second patch | 3 | 7 |
| Third patch | 1 | 5 |
| Fourth patch | 4 | 4 |

Each entry is the button that speaker pressed most often for that patch. They occasionally chose other buttons. You can inspect the full probabilities for [1010](../artifacts/G001/populations/1010/connected/tables.json) and [1009](../artifacts/G001/populations/1009/connected/tables.json).

The only favorite button they shared meant the same thing. A listener could treat 2 and 0 as synonyms. Now imagine the newcomer had used 2 for the **second** patch. A listener hearing 2 would need another piece of information.

It would need to know who was speaking.

That distinction shaped the first phase of The Garden. We began by asking whether two artificial inhabitants could agree on a signal. We ended up asking when a listener should trust its own past.

## How the buttons got their meanings

The [original ambition](00-The-Garden.md) was to see whether artificial inhabitants would build a town. Before giving them land or tools, I wanted a world small enough to follow every decision.

One neural network could see which of four patches held food. A second could choose a patch. The first could press one of eight unlabeled buttons. The second saw only that button. Both received a reward if the guess was right. They started with random weights. Nobody supplied a dictionary.

Across 24 independently trained pairs and 196,608 evaluation attempts, the listeners missed **79 meals**.

That figure looked almost too good. So I took the marks each speaker had actually produced and delivered them in a different order. Every button still appeared exactly as often. The food stayed put. I even reused the random draws the listeners used to make their choices.

| What reached the listener | Meals found |
|---|---:|
| Its partner's mark for this attempt | 99.96% |
| The same marks shuffled across attempts | 25.04% |
| Independent random marks throughout training and evaluation | 24.91% |

Every pair did better with the right delivery. The average advantage over shuffling was 74.92 percentage points. The [original protocol](../Protocol.md) had set a target of ten.

The connection between a mark and the current location carried useful information. We had supplied the channel, the common interest and a world in which neither party could succeed reliably alone. Whether anyone would volunteer information under less generous circumstances was still open.

[Confirmation counts](../artifacts/G001/confirm.csv) · [Field Note 03](../artifacts/G001/field-note-03.md)

## The strangers who seemed to agree

I froze all 24 partnerships and tried every speaker with every listener. Each square below represents one introduction. Along the diagonal, the original partners are back together.

![Expected accuracy for 24 speakers crossed with 24 listeners. The dark diagonal shows the original pairs. Other pairings range from nearly zero to nearly perfect.](../artifacts/G001-B/heatmap.svg)

The 552 unfamiliar pairings averaged **24.68%** expected accuracy. Blind guessing would give 25%. But sender 1015 and receiver 1005 managed an expected 98.92%. At the other end, sender 1002 and receiver 1011 went through 8,192 sampled attempts without finding a single meal.

I nearly made the best pair the centerpiece of this story. Then I asked how often I'd find a pair like that if I got to look 552 times.

Imagine peeling the labels off all eight buttons in each room and putting them back in a random order. Give both residents of a room the same new key. Every original partnership still works exactly as well. Only the alignment between rooms has changed.

In **9,158 of 20,000** such rearrangements, the best strangers matched or beat the pair I'd been so excited about. That extraordinary introduction was ordinary for a search of this size. The test leaves open whether the learners share other preferences, such as how many buttons to use.

[All introductions](../artifacts/G001-B/compatibility.csv) · [Relabeling results](../artifacts/G001-C/summary.json)

## What the younger listener knew

For the next experiment, I let the listener learn again. Its new partner stayed fixed. Alongside each experienced listener I trained a copy restored to its original random weights. Both got the same sequence of food locations and marks, the same learning budget and fresh optimizer state.

In one test, the new partner came from the next room. In another, I deliberately moved every meaning in the listener's home dictionary over by one patch.

| New partner | Experienced listener's average advantage during learning | Experienced listeners that won |
|---|---:|---:|
| Neighboring speaker | −17.39 percentage points | 1 of 24 |
| Familiar speaker with every meaning shifted | −21.79 percentage points | 0 of 24 |

A win here means higher average accuracy across the learning period. Many experienced listeners eventually caught up. The cost was in the meals they missed along the way.

That brings us back to 1010. Its first sustained stretch above 90% began at update 37. Its younger copy took until update 67. The older listener already had a useful answer for some marks and room to learn the others. That's a plausible explanation for an exception we picked out after seeing the scores.

There was a limit to what we could infer from the other 47 comparisons. If two speakers use the same mark for different patches, a listener with no identifying information cannot always satisfy both. A poor score back home could reflect that unavoidable choice. We couldn't tell whether an old memory had been erased.

[Individual learning records](../artifacts/G001-D/receivers.csv) · [Learning and retention curves](../artifacts/G001-D/learning.svg)

## One missed meal

I trained three new kinds of listener. One saw the current button. One also got the speaker's identity. The third had a small recurrent network that could carry information forward from previous marks, guesses and rewards.

I played each conversation twice. In one version the same speaker continued. In the other, a second familiar speaker took over without warning. I froze the listeners' weights for the test.

When every meaning contradicted the previous speaker, the listener with memory had a spectacularly bad first turn.

| Message | Correct choices out of 49,152 | Accuracy |
|---|---:|---:|
| Last message before the switch | 49,134 | 99.96% |
| First message from the new speaker | 11 | 0.02% |
| Second message | 48,702 | 99.08% |
| Third message | 49,131 | 99.96% |

A complete contradiction was unusually informative. With only two familiar speakers and perfectly honest feedback, one failure could be a powerful clue. With the original neighboring speakers, accuracy fell less sharply, to 53.38%, but recovered more slowly, reaching 85.51% on the second message.

These are averages across conversations. A simple strategy could explain much of the recovery. Keep using the current dictionary until a meal goes missing, then try the other one.

So I made the feedback unreliable.

[Turn counts](../artifacts/G001-E/accuracy.csv) · [Matched conversations](../artifacts/G001-E/switching.svg)

## The first lie

In the next world a listener could choose the right patch and still be told it had failed. The experiment kept a separate, honest tally of meals. I used synthetic dictionaries in which every button appeared equally often, closing off button frequency as a clue to identity.

I tried rules that waited for different numbers of consecutive reported failures before switching dictionaries. With 15% of feedback flipped, the value of waiting for a second failure depended on how often the speaker actually changed.

| Conversation | Switch after one miss | Wait for two | Effect of waiting |
|---|---:|---:|---:|
| Same speaker throughout | 74.95% | 78.04% | +3.09 points |
| One change | 73.02% | 69.97% | −3.05 points |
| Repeated changes possible | 68.30% | 65.52% | −2.77 points |

Waiting was worth **5.86 percentage points more** in stable conversations than in those with repeated changes. That contrast pointed the same way in all 27 speaker groups.

The learned listeners gave us a different way to look at patience. Immediately after each answer, I asked what a gated recurrent network would choose if the very same button appeared again. That hypothetical choice never entered the conversation.

With one speaker change and 15% unreliable feedback, the network revised its choice after **85.5% of genuine mistakes** reported as failures. When a correct choice was falsely reported as a failure, it revised **40.9%** of the time.

The feedback bit was identical. The history leading up to it differed. This is consistent with a listener relying more heavily on an answer it has good reason to trust. We did not measure a belief or establish that the network knew when it was being misled.

Then I replaced every speaker with somebody unfamiliar. In that same condition, the gated listener fell from 80.4% to 29.5%. It had become very good at dealing with people it already knew.

[Patience chart](../artifacts/G001-F/patience.svg) · [Recorded responses](../artifacts/G001-F/behavior.csv) · [Study design](../Noise.md)

## An education in meeting strangers

I gave two copies of the same network different educations. One practiced with four speakers. The other spent half its practice with those same four and the rest with a rotating cast. Both had the same number of lessons.

For this experiment feedback was honest again. A single speaker stayed for 24 turns. The networks could change their internal state during a conversation, but their weights were frozen. We repeated the comparison with eight independently initialized pairs.

| Meeting a stranger | First eight turns | Last eight turns |
|---|---:|---:|
| Fixed education | 31.0% | 34.6% |
| Varied education | 34.4% | 48.8% |
| Bayesian reference | 44.5% | 93.3% |

The varied learner's advantage grew by **10.79 percentage points** over the encounter. It widened in all eight comparisons. I had also predicted a price for that flexibility. With familiar partners, the varied learners started just 0.74 points behind on average and actually led in three of the eight comparisons. The evidence for a consistent sacrifice was weak.

The Bayesian reference knew that every patch had exactly two buttons. It could eliminate whole dictionaries after each answer. Its score gives some idea of how much information the neural learners still left on the table.

## When the stranger came back

After three intervening conversations, I brought the stranger back. One copy of the varied listener got a replay of its first encounter. Another started fresh. While the speaker was away, I swapped the meanings of some buttons.

![The varied learner improves with unfamiliar speakers. On reunion, the benefit of replay falls as more meanings change.](../artifacts/G001-G/contact.svg)

| Meanings changed | Value of replay in the first eight turns | Value in the last eight turns |
|---|---:|---:|
| None | +17.03 points | +3.80 points |
| Two of eight | +9.57 points | +1.21 points |
| Four of eight | +1.46 points | −3.03 points |
| Six of eight | −7.92 points | −7.42 points |
| All eight | −16.65 points | −10.08 points |

When every meaning changed, replay sent early accuracy down to 19.5%, below blind guessing. All eight learners benefited early from an accurate record. All eight suffered when six or more meanings changed.

The row I keep returning to is the middle one. At first glance, changing half the dictionary almost canceled the value of remembering. But which buttons was the listener getting right?

I reconstructed the marks for those encounters and separated the ones that still meant what they used to from the ones that had changed. This was a follow-up question I asked **after** seeing the results.

| Half the dictionary changed | Early effect of replay | Late effect of replay |
|---|---:|---:|
| Buttons that kept their meanings | +17.30 points | +6.93 points |
| Buttons whose meanings changed | −14.89 points | −13.28 points |

The useful part of the memory lost much of its advantage as the fresh listener caught up. The cost of the obsolete part lingered. By the last eight turns, every seed did worse overall with replay at this midpoint.

I chose the record and handed it to the listener. It never had to recognize the stranger or decide to retrieve anything. The question this leaves me with is smaller and harder than whether to remember a person. **Can a listener keep what it knows about one button while letting go of what it knows about another?**

[Per-seed effects](../artifacts/G001-G/effects.csv) · [Episode records](../artifacts/G001-G/episodes.csv) · [Design](../Contact.md)

## What changes on the island

From the first meal to the last, I made an enormous decision on behalf of the inhabitants. Whenever there was something worth knowing, somebody pressed a button.

We learned that a pair could develop a useful code. We learned how those codes could collide, how a listener could recover from a change of speaker, and how yesterday's experience could help and hurt in the same conversation. The experiments used different learners and different rules. They tell us about those conditions. We have yet to see a community choose to communicate.

On the island, I want to give an inhabitant a piece of food, a hungry neighbor and the option to walk away.

For the first time in The Garden, silence will be an answer.

---

### Notes on the evidence

The first signaling comparison used a [specified decision rule](../Protocol.md). The later studies are exploratory. The 552 introductions reuse 24 pairs. The 48 learning comparisons reuse 24 visitors across two conditions. Thousands of turns improve the estimates within each setup without creating thousands of independent learners. Scores are rounded for display. Differences use unrounded values.

For the additional half-drift analysis, use the [published seed plan](../artifacts/G001-G/summary.json) and [generator](../stranger.py). For each seed regenerate the 24 × 128 reunion marks with stream 4. Compare each mark's meaning in path columns 0 and 2. Group the paired replay and reset hit strings by that indicator and pool turns 1–8 and 17–24 separately. Subtract reset accuracy from replay accuracy within each group. These conditional rates are weighted by observed mark counts.

[Research snapshot](https://github.com/gendestus/the-garden/tree/232ebe9a7610f7bda5bc40683a6763e1f9e49189) · Experiments run by the repository maintainer. ChatGPT helped design the studies, implement the experiments, check the results and draft this retrospective.
