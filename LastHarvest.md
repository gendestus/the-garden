# G010 · The Last Harvest

## Island six

At the halfway census, twelve residents lived on island 6 under controller
3408. Their stores held 4,005 units of energy. Five hundred and twelve
decisions later, one resident remained. The stores had grown.

| Decision | Residents | Cumulative births | Energy in storage |
|---|---:|---:|---:|
| 512 | 9 | 17 | 1,924 |
| 1,024 | 12 | 48 | 4,005 |
| 1,536 | 1 | 57 | 4,180 |
| 2,048 | 0 | 57 | 4,180 |

That last resident never drew another ration. We don't know how it died.
The granaries only serve a hungry visitor within reach. Energy on the
island and energy available to that resident are different quantities.

I picked this history after reading the [G009 census](https://github.com/gendestus/the-garden/blob/main/artifacts/G009/census.csv).
It had the largest abandoned balance in the primary arm. The broader
pattern was common. Of 303 empty islands, 243 held reserves. Together
they held 114,667 units, about one eighth of all remaining stock.

## The prediction that missed

I expected the contribution trait to outrun a neutral trait carried down
the same family trees. Across 5,248 survivors at a fee of two, their
averages were 49.26% and 49.25%. Four controllers leaned each way.
Including extinct islands, the mean gap per founder slot was +0.000061
with a 95% interval from −0.01536 to +0.01548. The direction remains open.

At fee eight the gap was −0.01532 [−0.02962, −0.00102], an exploratory
hint that costly contributions lost ground. G008 compared families
locked into opposite roles from the start. G009 asked whether a bias
would emerge from equal odds with continual mutation. The first result
gave us too much confidence about the second.

[Field Note 35](https://github.com/gendestus/the-garden/blob/main/artifacts/G009/field-note-35.md) · Run `python inheritance_audit.py` to check the census and estimates.

## Can an empty settlement help its neighbors?

Pair two histories for each of 48 regions, each a clockwise ring of four
islands. Repeat that panel for all eight frozen G003-B joint controllers,
one controller throughout each region. Use fresh maps (seed 10000, split
10010, index 0) and matched streams across arms. Keep G009's evolving
traits, two-unit fee, local ration rules and 2,048 decisions.

- **Local** leaves all food where it was harvested.
- **Relay** checks after births every 16 decisions. Each empty island
  sends all balances to the next inhabited island clockwise, preserving
  the destination site coordinates. If the ring is empty, food stays put.
  Imports are available from the next decision. They can travel again
  if the recipient empties.

No migration, resurrection, decay, transport cost or new controller inputs.
The rule is automatic. Testing costless transport gives a favorable
setting for redistribution without assuming residents can organize it.

**Prediction.** Relay increases the number of inhabited islands per
starting region at decision 2,048. Subtract local from relay within each
region and controller. Average over controllers within region, then use
a two-sided 95% Student interval across the 48 paired region scores.
A positive lower bound supports the prediction, a negative upper bound
opposes it and an interval touching zero leaves it unresolved. Include
empty rings. Population, transfers and earlier censuses are descriptive.
The interval describes map variation for this fixed policy panel.

Run `GARDEN_WORKERS=8 bash collect.sh G010 --stage` from the repository
root. Review the six files under `artifacts/G010` before committing.
