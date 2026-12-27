# The Garden · Field Note 11
## The long winter

Imagine an island with twelve places to eat. Now take those same twelve meals and put them in three small groves. The walk to breakfast changes. So does the chance of meeting somebody there.

I ran that comparison with six, twelve and thirty-six food sites. In each landscape, I made speaking free, charged a quarter of a turn's energy, or charged a whole turn. The inhabitants started in the same locations in every version.

![Survival across food conditions and communication prices](winter.svg)

### Did the listeners benefit?

I replayed each population's evaluation with its weights frozen. Each entry below is a difference in percentage points of possible survival time, averaged equally over all three prices and the training seeds.

| Sites | Placement | Hearing | Mark identity | Seeing neighbors | Home advantage |
|---|---|---:|---:|---:|---:|
| 6 | dispersed | -0.03 | +0.00 | +0.09 | +0.81 |
| 6 | clustered | +0.07 | +0.08 | +0.13 | +0.51 |
| 12 | dispersed | -0.01 | -0.15 | +0.30 | +2.23 |
| 12 | clustered | -0.56 | +0.31 | +0.02 | +3.73 |
| 36 | dispersed | +0.88 | +0.75 | +1.24 | +18.13 |
| 36 | clustered | -0.04 | +0.03 | +0.40 | +13.28 |

Hearing compares normal delivery with muting. Mark identity compares normal delivery with shuffled marks. Seeing neighbors compares visible bodies with hidden ones, leaving collisions in place. Home advantage compares the locally trained policy with five others trained elsewhere at the same price and tested here.

The hearing benefit at twelve sites differed from the average of the two extremes by -0.51 points. Placement produced more variation in that benefit than abundance in 1 of 4 training seeds. These are small exploratory comparisons. Check the paired results before drawing conclusions from the averages.

### Passing the same neighbor twice

I counted a return when an inhabitant saw the same neighbor again after at least one turn out of sight. For each decision with a visible neighbor I also asked which way the inhabitant would have tried to move if I had hidden the other bodies for just that moment.

| Placement | Decisions with company | Returns per 1,000 decisions | Change in approaches | Change in withdrawals |
|---|---:|---:|---:|---:|
| dispersed | 22.2% | 42.8 | -3.20 | +4.26 |
| clustered | 40.3% | 36.7 | +3.61 | -3.32 |

The last two columns are percentage points relative to hiding bodies. These are pooled choices before collision resolution. A longer life contributes more observations.

### Erasing one message

Of 507,624 decisions with a message, 119,353 would have selected a different physical action if the inbox had been empty that turn. A different choice could still lead to the same outcome.

I picked one delivered message at random on each eligible home island and replayed its history without that one delivery. The sender still paid. I could run that test on 1,718 islands. The listener lived longer with the message on 136, a shorter time on 127, and exactly as long on 1,455.

A missed meal can change where an inhabitant walks next and who reaches another patch first. This comparison includes those downstream consequences. It cannot tell us what the sender intended.

[Design](../../Winter.md) · [Paired effects](effects.csv) · [Behavior](behavior.csv) · [Message replays](messages.csv). Draft prepared with ChatGPT.
