# G001-G · The stranger

[Prediction recorded before implementation](https://github.com/gendestus/the-garden/blob/a6b42a5f339993f80c20b78b3ce8ab1454737250/PREDICTIONS.md)

**Question.** Can varied experience teach a listener to learn unfamiliar meanings from a few meals? When does replaying an old encounter hurt?

## Comparisons to read first

Treat each independently initialized pair of learners as one replicate. Publish all eight seed differences, including reversals. Use accuracy fractions for data and percentage points for prose. Early means turns 1–8 and late means 17–24, averaged over all 128 conversations per condition. The windows are fixed before the main run.

1. **Familiar cost.** Predict a negative early difference for varied training minus fixed training among four familiar speakers.
2. **Adaptation.** Predict a positive late difference with strangers and a positive change in that difference from early to late. A positive late gap without a widening gap could reflect a starting advantage. Report magnitudes directly. The prediction supplied no numerical threshold for “substantial.”
3. **Memory.** Predict a positive early replay-minus-reset difference at zero drift and a negative one at eight changed meanings. Plot all five levels. Use late differences to check persistence. Any apparent tipping point is exploratory, especially if the curve is nonmonotonic.

These are paired descriptive tests. Turns, branches and conversations sharing weights are not independent replications. A full-length development check used seed 37 outside the study. Other automated checks also use separate seeds. No development outcomes enter the estimates.

## Building a world

Reuse G001-F's 2,520 balanced dictionaries in lexicographic order. A mark is sampled uniformly from eight buttons. Each button has one meaning among four food patches. Each patch has two buttons. Feedback is honest. The speaker stays fixed within each 24-turn conversation. Removing noise and switching isolates learning from feedback. Comparisons with F scores would confound these changes with training.

For each seed draw 128 distinct strangers. Construct a nested drift path per stranger. Split the two buttons per meaning across two sides, draw a cycle of the four meanings and pair opposite sides one position apart along that cycle. Randomly order the four disjoint pairs. Each swap changes two meanings, preserving balance. Test the original and each successive version. The swaps model changes while apart. Each reunion branches independently from the same past.

Exclude the entire union of these versions from training. Sample three other distinct speakers per episode from the remaining dictionaries without replacement across episodes. Exclude those too. The first four of the remaining randomly ordered dictionaries are familiar. Drift paths may intersect other test paths, but never the training pool. Each encounter uses a separate memory record.

## Equal-budget twins

Both listeners use the 24-unit G001-F GRU, initialized identically for a seed. Both train for 1,024 updates of 64 conversations each, with fresh zero state for every conversation. In each batch the fixed twin sees only the four familiar speakers. The varied twin shares the first 32 conversations and draws the other 32 dictionaries with replacement from the remaining training pool. Marks, exploration uniforms and random guesses match across twins. Each acts on its own feedback history. Reduced practice with the familiar four is part of this intervention.

Follow the G001-F binary reward prediction loss, 30% exploration, full conversation backpropagation and Adam settings. Meta-training here means learning a recurrent update rule across tasks. At test time actions are greedy and weights frozen. Each listener receives only marks, its own choices and binary outcomes. No speaker ID, target label, drift level or other listener's feedback enters the network.

## First contact and reunion

Use each familiar dictionary 32 times and each stranger once, with matched marks. Record all 24 hits per episode. For the varied learner save the first stranger conversation as 24 events encoding mark, choice and feedback. Run three intervening conversations in sequence carrying that state. Then evaluate:

- **Replay.** Start at zero and replay the saved observable events. Verify reconstruction of the original end state to absolute tolerance 1e-12.
- **Reset.** Start at zero without replay. This is the matched baseline.
- **Wrong record.** Replay the preceding episode's stranger record with wraparound. This controls for having context unrelated to the returning speaker.
- **Carry.** Continue directly from the last intervening conversation.

All branches see identical reunion marks across histories and drift levels. The experiment supplies the record key. It tests the value of perfect external retrieval, leaving recognition and learned retrieval open. Each endpoint sees only one reunion per episode. No outcome updates a later branch.

**Bayesian reference.** Start each conversation, including each reunion, with equal mass on all balanced dictionaries. On observing a mark, guess its most common meaning among survivors, breaking ties by lowest patch index. Eliminate dictionaries inconsistent with the observed success or failure. This uses the structural prior and no true dictionary, partner label, saved record or drift hint. It is a greedy learning reference, not an optimal planner.

## Reproduction and evidence

Seeds 7101–7108. PCG64 keys [2607, seed, split, step] use split 0 for design, 1 for training, 2 for first encounters, 3 for intervening conversations and 4 for returns. Step defaults to zero and indexes training updates or interludes from zero. Original GRU initialization retains [2606, seed, 1].

- summary.json records code fingerprints, dictionary IDs, settings and mean paired differences.
- effects.csv has one row per seed and the signed contrasts above.
- accuracy.csv has 5,952 rows of turn counts. The changed field is −1 outside reunions.
- episodes.csv has 31,744 rows. Read hits_by_turn as a 24-character string, preserving leading zeros. These strings permit independent reconstruction of every reported evaluation count.
- training.csv has 16,384 rows of training scores including exploration.
- contact.svg and field-note-09.md are the chart and narrative draft. Review the per-seed results before publication.

The island will need a baseline for meeting a stranger without a guaranteed memory key. Use these measurements to decide how much scaffolding to remove first. Keep the island's survival outcomes separate from this communication experiment.
