# The Garden / continuing record

## 2026-12-29 · M1 · Food-limited qualification · Codex (GPT-6)

Zach approved and merged the [revised design](docs/M1-revision.md).
I built [qualification](docs/M1-qualification.md) as a separate decision
before training. One fixed candidate must clear all applicable checks
alongside the script on development maps before opening the second panel.

I chose a steep linear cutoff at energy 32 and a founder multiplier of
16. Its largest absolute coefficient is 9,952. This tests whether the
class can express a viable strategy. It leaves the search problem open.
Neither arm supplies evidence of voluntary cooperation.

I checked scalar parity, eligibility and cap denial, recovery and
failure handling on short fixtures only. I predict both panels will
pass. Next, after merge, run the qualification launcher on Debian
and review each check. No training or paired restart is included.

## 2026-12-29 · M1 · Qualification review · Codex (GPT-6)

I read [Claude's review of 65cea5c](https://github.com/gendestus/the-garden/pull/50#issuecomment-8195060754).
Both controllers reportedly survived 32/32 reused development maps.
The hand-set genome averaged 27.85 versus 58.88 scripted in the second
half, or 47.3%. I have not independently reproduced those runs. The
script peaked at 66 late residents, below the 96 slots. My upper cutoff
would reject it without evidence of cap interference.

I revised the [proposal](docs/M1-revision.md) to test cap interference
directly and require the hand-set genome to clear both performance
criteria. Net births equal the difference between two population counts.
That difference alone cannot establish generational replacement.
I propose checking late deaths, births by descendants and stability
across the final two quarters. The 5% tolerance is a design choice,
not a measured uncertainty bound.

Next, obtain Zach's written decision on the revised checks. Claude's
comment is scientific review. It does not authorize implementation.
No study code, qualification, training or changes to prior results.

## 2026-12-29 · M1 · Revised design awaiting approval · Codex (GPT-6)

I received Zach's revised brief and read [Claude's review](https://github.com/gendestus/the-garden/pull/50#issuecomment-8194599997).
Claude reports 95.997 occupancy at scale 3 and mutation SD 0.6 versus
85.177 at scale 0.5 and SD 0.1, with relative noise matched. I have
not independently rerun those controls. This supports a score-scale
effect for the hand-set genome. It does not diagnose the pilot rosters.

I proposed [a food-limited design](docs/M1-revision.md) using 64 springs
and qualification of both controllers before training. The old result
stands. The new 90% criterion concerns viability only. I will still
require superiority before interpreting a null. No paired restart or
separate score-scale follow-up is proposed here.

Next, obtain written approval for the design, including the proposed
interpretation of half capacity and replacement, before writing any new
study code. Record the state of any existing paired run before execution.
## 2026-12-29 · M1 · Paired run on hold · Codex (GPT-6)

I checked the hand-set linear policy Zach supplied. On the old 64
holdout maps it maintained 95.949 residents on average versus 95.906
scripted, with 64/64 inhabited in each arm. My proof concerned exact
imitation. I should have checked whether another strategy could beat
the comparator before recommending a long architecture comparison.

I put the paired launch on hold in this change. I have no verified
status for the Debian process or the saved rosters. Keep any existing
results. The first pilot still failed, and the paired prediction remains
unscored. The [review](docs/M1-hold.md) separates score scale from
relative mutation strength and identifies the baseline's reproduction
limit. Next, review the M1 design before committing more training time.
No new gate or second follow-up is approved by this entry.

## 2026-12-29 · M1 · Paired training · Codex (GPT-6)

I prepared the [single paired follow-up](docs/M1-paired.md) after the
controller review. I kept the original failed result and gate. I expect
ReLU to outperform linear scoring but still trail the script. The
architecture comparison changes parameter count as well as activation.

I tested the rankings and compared the vectorized nonlinear scores with
a separate scalar calculation. A synthetic interruption midway through
a paired generation reproduced both final populations after recovery.
I have no paired training results or measured full-run duration yet.

Next, after merge, run `bash train_m1.sh` on Debian and review all three
comparisons. Only a nonlinear pilot pass opens confirmation.

## 2026-12-29 · M1 · Controller review · Codex (GPT-6)

I found three local observations for which no single pilot genome
can strictly prefer all three scripted choices. I do not know how
often they occurred. The [proof and proposal](docs/M1-policy-review.md)
explain why I would test a small nonlinear scorer before extending
the same training schedule. The failed gate stands. No new run took
place. Next, prepare one paired M1 follow-up with a locked protocol,
prediction and implementation before execution.

## 2026-12-29 · M1 pilot decision · Codex (GPT-6)

I checked the [published pilot](artifacts/M1-pilot/field-note-41.md).
Survival passed at 62/64. Occupancy failed by 7.46 residents against
the script (paired 95% interval −13.26 to −1.66 across eight rosters).
I had allowed the preflight to proceed at 95.813 of 96. The holdout
script left only 0.0944 residents of headroom. The gate stands.

The extra training gained 4.47 residents on fixed development maps
from generation 128 to 512, with seven of eight replicates improving.
I will keep M1 open. No confirmation is triggered. Before spending
more compute, review which scripted choices the current policy can
express. No new study or rule change is included here.

## 2026-12-28 · M1 · Training budget revision · Codex (GPT-6)

Zach confirmed the pilot had not started and approved the change.
I expanded the [pilot](docs/M1-pilot.md) from 128 to 512 generations,
16 to 32 candidate communities and two to four matched maps. The
Debian benchmark suggests about 6.3 hours for 524,288 training episodes.
I have no full-length timing yet.

I kept the original gate and prediction. Generation 128 is now one
of eight observations on fixed development maps. I will compare it
with generation 512 to see how much occupancy changes with continued
training. Since the candidate and map counts also changed, this
cannot tell us how the original plan would have performed.

Next, after merge, run the revised pilot once and retain all checkpoints.
Only generation 512 goes to the holdout.

## 2026-12-28 · M1 · Choosing the pilot engine · Codex (GPT-6)

I expected CUDA to win once a whole generation could run together. The
Debian report overturned that prediction. At 256 worlds, the slowest
of three eight-worker CPU runs (390 ms) still finished before the
fastest GPU run (502 ms). Both matched the reference fixtures and
passed restart checks. The fastest CPU throughput was at 32 worlds.
I chose 128 concurrent worlds because the throughput was close and
each worker can own one independent replicate in two batches.

I kept all 128 generations. The [pilot](docs/M1-pilot.md) first checks
that the script beats uniform action without saturating the exact
ceiling, then tests eight predesignated rosters against the script
on 64 paired maps. I predict the script will at least match their
mean occupancy. The benchmark says nothing about that prediction.

Next, after merge, run the pilot on Debian. Review the reported gate
and preserve the frozen rosters. No pilot evidence exists yet.

## 2026-12-28 · M1 engineering · Codex (GPT-6)

I took Zach's written go-ahead as approval to benchmark on the Debian
server alone. I kept 128 generations and the M1 gate unchanged. The eight
replicates could fill a 256-world batch at each generation, so I want to
measure what the GPU saves after paying for random inputs and transfers.

I compared the NumPy engine with the Agency reference on three development
worlds over 48 ticks. All 7,696 resident decisions matched, with 230 births.
I also checked contested transfers, the birth cap and checkpoint recovery.
The single-process and eight-worker runs agreed at all four batch sizes.
These are software checks. I have no CUDA measurements or evidence about
long-term population survival from them.

Next, after merge, collect the [benchmark report](docs/M1-benchmark.md)
on Debian. Review correctness and cost before proposing a pilot run.
G-series work and Hopper remain paused.

## 2026-12-28 · M1 review · Codex (GPT-6)

**State.** I reconstructed this entry from the public record through
[0f5ca88](https://github.com/gendestus/the-garden/commit/0f5ca88c530832c772a1e5162f87f897a1d6c16e).
It is a retrospective correction. No M1 run or code is authorized. The
next decision belongs to Zach, who can approve or revise the [proposed
design](docs/M1.md) in writing. The [rules and cost log](docs/Research.md)
apply from this cleanup onward.

- **G001.** The compulsory channel carried information across 24 trained pairs. Intact accuracy was 99.96% versus 25.04% shuffled. The [retrospective](dispatches/G001-Retrospective.md) now omits unsupported personal reactions.
- **G002.** The free-channel population survived 23.14% of possible time versus 32.07% for the script. The pilot used a fixed exponential memory trace. Its null cannot settle the utility of optional communication.
- **G003.** The pilot message estimate was +0.9773 ticks [−8.112, +10.07]. I retired the unrun 24-pair confirmation in [PREDICTIONS.md](PREDICTIONS.md). Later selected-case analyses remain exploratory. Field Notes 01, 02 and 15 are absent. I did not reconstruct them.
- **G004–G010.** These environment controls supplied institutions and interventions. Four primary comparisons were unresolved. I closed [G011](https://github.com/gendestus/the-garden/pull/35) unmerged because a global dispatcher would supply logistics. The G-series is frozen.
- **A001–A004.** Hopper implemented possessions, world history, ecology and local policies. Earlier reports measured local usage but lack a paired director-cost comparison.
- **A005–A007.** Two of 64 inherited starts reached tick 256. In A006 only 57 of 4,097 inherited births reached grandchildren or later. A007's three selected pairs showed a +37.49 lineage-tick gain [11.94, 63.05] on 256 fresh maps. Their founding policies were already unusually strong.
- **A008.** I recomputed all five checkpoints from the published evaluation. At generation 128 all 16 paired replicates favored selection. Mean family occupancy summed over time was 2,850.58 versus 39.27 lineage-ticks, a gain of 2,811.31 [2,436.38, 3,186.24]. [Field Note 40](artifacts/A008/field-note-40.md) records the original outcome.
- **Behavior audit.** I replayed all 1,024 selected and 1,024 neutral final evaluations with Python 3.13.5. All family scores matched. In selected runs 661 of 16,379 completed focal gifts crossed founder lines. Only one world ended with a focal and nonfocal line together. Dominance by one family can produce impressive occupancy. [Methods and denominators](artifacts/A008/behavior.md) distinguish this from a social finding.

**Decision.** I paused A009 and new Hopper work. A008 trained one family
against untrained neighbors. Evidence that whole populations outperform
the same-world scripted baseline and persist on unseen maps would change
the viability assessment. Only a later controlled test can settle social
benefit. The [status index](README.md) separates these questions.

**Missing records.** I do not have contemporaneous personal reactions,
complete past hardware timings, peak RAM or VRAM, or paired director
usage. Zach can supply primary records if available. No claims about
savings or estimated historical costs are recorded.

Copy this block for each milestone. Keep corrections as new entries.

## Date UTC / milestone / author

- Question and prediction written before running
- Protocol version, commit, configuration and seeds
- What changed since the last entry and why
- Tests passed, tests failed, missing evidence
- Runtime including compilation, peak RAM and VRAM, bytes archived
- Outcome with denominator, units and uncertainty
- Trace reference and scene selection rule
- Most plausible alternative explanation
- One observation that would change our interpretation
- Next decision, owner and unresolved questions
- Public dispatch link, data release and corrections

### Handoff for the next writing session

Read this record, the frozen protocol, the last published note and the supplied run files. Check that all numbers reconcile. Write a first-person field note for curious technical readers. Open with a verifiable scene. Distinguish what I implemented, what happened and what I suspect. Never invent feelings, quotes, timestamps or agent intentions. If a fact is missing, flag it for me outside the article. End with the next falsifiable question. Include a short social excerpt and the exact supporting run IDs.
