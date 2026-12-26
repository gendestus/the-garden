# The Garden / field notes desk

Publish at milestones. Readers should be able to follow one question across the series even if a month passes between entries. The launch note is complete. Everything below is a draft scaffold to fill from the record. Square brackets require evidence. Skip any scene that did not happen.

## Launch excerpt

I asked an AI what it would do with spare compute. We ended up talking about excavating the ruins of civilizations that never existed. To get there, I'm starting with two tiny neural networks, four patches of ground and eight unlabeled buttons. The first thing I'm going to do is cut the wire.

## 01 · Can you find the food with the wire cut?

*Release after the isolation tests, even if they fail.*

I put the food on patch [index]. Then I moved it to [index]. On the other side of the wire, the receiver saw [exact observation in both cases]. I held its random draw fixed. Its choice [what happened].

With four places to look, a blind guess should work about once in four tries. Across [count] attempts the disconnected receiver found [hits] meals. [Explain the distance from chance. If suspicious, show the first divergent observation and how you isolated it.]

I also tried the opposite extreme. I gave the sender and receiver an answer key. [Oracle outcome.] Between those two checks I learned [what the tests establish and which shortcuts remain possible].

*Figure.* Show two trials side by side with the same received mark and different targets. Caption the fixed inputs. Label an oracle explicitly. End with whether training can begin.

## 02 · How long does it take to agree on a button?

*Release after the pilot. Label the four pairs as development runs.*

At update 64, [describe one measurable change in pilot seed 101]. By update 1,024, [same metric, same seed]. The other three pairs [give their range and a counterexample if there is one].

[Explain one implementation decision the pilot changed or left intact.] On the Debian server, [trials] trials took [elapsed time], including [compile time]. The most expensive part was [profile evidence, or omit].

Before the next batch I wrote down what would count as useful. One extra meal every ten attempts. [Link the frozen plan and explain why the pilot is excluded.]

*Figure.* Four separate learning curves, identical axes, fixed 25% baseline. Show every seed. Label training reward separately from frozen evaluation.

## 03 · What changed when the marks arrived out of order?

Use the generated draft only after confirming the tests and protocol version. Add the specified trial from seed 1001 and the reason you chose it. If the tool flags a control, publish a debugging note with the original anomaly and preserve the invalid batch. If the effect is weak, show the distribution of pair differences before proposing a reason. For a mixed outcome, explain what the interval still permits.

*Figure.* One dot per seed for intact minus shuffled accuracy. Draw lines at zero and ten points. Give the underlying table as text. Keep negative results visible.

## 04 · A stranger takes the other seat

*Exploratory follow-up. Publish after cross-pair testing.*

I kept the sender from [seed] and brought in a receiver trained in [next seed]. When the food was at [patch], the sender used [mark] with probability [value]. Its usual partner chose [patch] on seeing that mark [rate] of the time. The visitor [corresponding probability].

[Show the full matched and swapped averages on the same fresh targets. State whether the chosen example was typical.] The mark itself was arbitrary. [Explain whether a different mapping could account for the change and how to test that.]

*Figure.* Two receiver tables with marks in the same order. Use the term convention only if the policy tables and interventions support it.

## 05 · The first meal nobody has to share

Open on the first food pickup in the lowest-numbered island evaluation seed. Describe positions, energy and actions. Explain what changed when the shared reward disappeared. Compare survival against the muted condition. Account for signaling cost, incidental motion and whether the shuffle changed any actual deliveries. Close on a specific unresolved observation.

## Before each release

Check all numbers against the export. Include run IDs, code revision, pilot or confirmation status, changes to the plan, evidence links and a brief authorship disclosure. Distinguish a reconstruction from a captured replay. Remove private paths, hostnames and credentials. Put corrections under the original article with a date and the changed conclusion. No publication is automatic.
