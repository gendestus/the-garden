# The Garden · Field Note 16

## The Long Apprenticeship

When the first orchard experiment ended, survival was still rising.
We gave fresh populations the same education and let it run longer.
From update 128 to 2048, the joint-trained inhabitants changed by
**153.552 [140.69, 166.42] survival ticks** and
**2.191 [1.45, 2.93] early joint harvests**.

![Harvest and delivery effects over training](growth.svg)

### Did the extra practice help?

Survival is per inhabitant. Early harvests count joint events per island
in the first 63 actions. The harvest advantage compares two training histories
under identical joint rules. The last two columns measure survival with
delivery intact minus delivery cut or symbols shuffled.

| Update | Survival | Early harvests | Harvest advantage | Delivery effect | Symbol effect |
|---:|---:|---:|---:|---:|---:|
| 32 | 116.851 | 2.895 | 0.500 [-0.21, 1.21] | 0.451 [-4.75, 5.65] | 1.439 [-1.84, 4.72] |
| 64 | 124.674 | 3.066 | 0.578 [-0.06, 1.22] | -1.157 [-6.96, 4.65] | -0.929 [-2.73, 0.88] |
| 128 | 153.803 | 4.164 | 1.402 [0.78, 2.03] | -2.167 [-7.11, 2.77] | -1.659 [-7.85, 4.54] |
| 256 | 188.643 | 4.984 | 2.316 [1.51, 3.12] | 2.443 [-21.97, 26.86] | 0.572 [-8.46, 9.61] |
| 512 | 237.225 | 5.148 | 2.777 [1.86, 3.69] | 5.542 [-10.61, 21.69] | -1.638 [-8.63, 5.36] |
| 1024 | 272.234 | 5.688 | 3.320 [2.48, 4.16] | 12.991 [-6.86, 32.84] | -6.590 [-18.61, 5.43] |
| 2048 | 307.355 | 6.355 | 3.926 [2.92, 4.93] | 22.310 [3.71, 40.91] | 6.998 [-2.34, 16.34] |

### What happened after a failed attempt?

Wait length counts additional decisions within reach of the same ripe site.
Retry and speech are fractions of decisions. Approach measures actual movement
toward a nearby waiting inhabitant. Other speech uses ripe joint sites before
a wait begins or where no wait occurs.

| Update | Wait length | Retry | Approach | Speech waiting | Other speech |
|---:|---:|---:|---:|---:|---:|
| 32 | 9.300 | 0.769 | 0.144 | 0.376 | 0.393 |
| 64 | 6.427 | 0.632 | 0.195 | 0.393 | 0.408 |
| 128 | 10.244 | 0.775 | 0.152 | 0.500 | 0.506 |
| 256 | 10.129 | 0.775 | 0.141 | 0.470 | 0.475 |
| 512 | 12.059 | 0.777 | 0.106 | 0.607 | 0.597 |
| 1024 | 10.454 | 0.797 | 0.108 | 0.724 | 0.697 |
| 2048 | 8.817 | 0.756 | 0.119 | 0.660 | 0.668 |

Longer waits could reflect repeated unsuccessful actions. Two neighbors may
approach the same fruit independently. Losing performance when messages are
cut can reflect unfamiliar inputs. Check the shuffled-symbol comparison and
the [seed data](seeds.csv) before interpreting a change as useful signaling.

Brackets show exploratory 95% paired-seed intervals. These checkpoints share
policies and islands. They are not independent replications. See the
[protocol](../../Apprenticeship.md) for denominators and limitations.
