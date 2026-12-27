# G011 · Before the Shortage

## What did 258,063 units buy?

In [G010](https://github.com/gendestus/the-garden/blob/main/artifacts/G010/field-note-36.md),
the last death on an island released its stores to a neighbor. Across
384 paired regional histories, cargo totaling 258,063 energy units
crossed the water. Some units could make the trip more than once.

The final census counted 931 inhabited islands under local storage and
935 under the relay. The difference of four hides two sets of islands.
Sixteen were occupied only with the relay. Twelve were occupied only
without it. The other 1,508 agreed on occupancy.

The predicted gain remains unresolved. The paired mean change was
+0.0104 occupied islands per four, with a 95% interval from −0.0194 to
+0.0402. Store consumption rose by 47,889 units across the panel. We
cannot separate imported meals from changes in local production and use.
Run `python last_harvest_audit.py` to reconstruct the estimates.

The relay knew when a settlement had died. It knew nothing about where
the next meal would be needed. Can a dispatcher learn to send a ration
to a store before a hungry resident gets there?

## Training the dispatcher

Keep G010's frozen residents, births, evolving contribution probabilities,
two-unit fee and local granaries. Remove the relay. For each of eight
G003-B joint controllers, train one frequency model using 192 isolated
islands for 2,048 decisions (seed 11000, split 11011, index 0).

Every 16 decisions after births, record each empty site on an inhabited
island. A positive label means that during the following 16 decisions
at least one living, nonretiring visitor with 1–24 energy reached that
site's harvest zone while its store was empty. Check after harvest and
before distribution and new deposits. Count each site once per window.

Group observations by site kind (0–2), Manhattan distance to the nearest
resident and distance to the nearest resident with at most 40 energy.
Both distances cap at five, including absence. The probability estimate
is (positive windows + 1) / (observed windows + 2). Freeze all 108 cells
per controller before evaluating it. The model sees positions and energy
across islands. The residents cannot see the model.

## A fresh archipelago

Use split 11010 for 48 matched four-island regions per controller. Every
16 decisions after births, except at the final census, the richest store
on any inhabited island in the region can send 24 units if it has at
least 48. Eligible destinations are empty stores on other inhabited
islands within that region. Skip if none qualify. Routes take no time or
energy. Imported rations become available on the next decision.

- **Forecast** chooses the highest estimated shortage probability.
- **Random** chooses uniformly among eligible sites.
- **Local** keeps all food in place.

Match maps, simulation streams and random tie priorities. One shipment
at most per region per round. Donors can lose food they would later need.
The two shipping rules can induce different shipment counts over time.

**Prediction.** Forecast sustains more residents per region than random
delivery, averaged over decisions 513–2,048 after births. Sum island
means within each region, including zeros, then average paired differences
over the eight controllers per map. Use a two-sided 95% Student interval
over 48 region differences. A positive lower bound supports the prediction,
a negative upper bound opposes it, and otherwise the direction remains
unresolved. Local storage and final occupancy are descriptive. Inference
is conditional on this controller panel and the fitted models.

Run `GARDEN_WORKERS=8 bash collect.sh G011 --stage`. Review the seven
files under `artifacts/G011` before committing. The models and counts
in `models.csv` make every estimated probability inspectable.
