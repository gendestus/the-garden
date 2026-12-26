# The Garden · Follow-up designs, revision 1

Both studies are exploratory. C formalizes an analysis already performed after seeing the G001-B extremes. D specifies a new adaptation experiment. Keep their outputs separate from the G001 confirmation. Both use the validated G001 archive, with input fingerprints and analysis code digests recorded in summary.json.

## G001-C · How lucky were the strangers?

**Question.** Are the strongest and weakest unfamiliar partnerships unusual if button labels are arbitrary within each population?

For each of 20,000 draws, independently permute the eight labels for each of the 24 populations. Apply the same index order to its sender columns and receiver rows. This preserves its learned policy shapes and its home score. Verify all 24 diagonal entries to absolute tolerance 1e-12 on every draw. Use NumPy PCG64 seed 2603, batches of 100, and the G001-B expected accuracy formula.

Compute the minimum, maximum, mean and population standard deviation across the 552 off-diagonal cells of each matrix. Compare observed extremes to simulated extremes, since we picked the strongest and weakest after seeing all pairs. Report inclusive frequencies in both directions and the 2.5%, 50% and 97.5% quantiles. These are descriptive simulation frequencies. Cells share learners. A high frequency leaves button assignment compatible with chance under this model. The test cannot rule out architectural preferences for vocabulary size, redundancy or other features held fixed.

Outputs include permutations.csv (one row per draw), summary.json and field-note-05.md.

## G001-D · The immigrant

**Question.** Does prior training help or hinder a receiver adapting to a new sender, and how well does it still perform at home? The prediction is that experienced receivers will have a lower mean learning score under forced conflict. The direction for a natural swap is open.

### Design

Use all 24 receivers. For each visitor run four independent copies, crossing two histories and two tasks. The trained copy starts with the final connected receiver weights from the visitor's seed, validated against its published policy. The fresh copy reconstructs the original initialization from that same seed. Both begin with zero Adam moments, step zero and baseline 0.25. No parameter updates carry over between conditions.

1. **Neighbor.** Repeat the G001-B ring. Sender 1001 receives visitor 1002, continuing through sender 1024 with visitor 1001. Sender tables stay fixed. Evaluate the visitor separately with its original sender.
2. **Conflict.** Rotate the visitor's home sender rows by one. Target t now gives the distribution previously used for (t−1) modulo four. Every target changes meaning, preserving average button frequencies. This constructed stress test differs from a natural swap in more than starting compatibility. Compare histories within each task.

Within each visitor and task, reuse identical targets, marks and choice uniforms for the two histories. Use the original PCG64 streams keyed by visitor, split 5 (neighbor) or 6 (conflict), zero-based update and stream ID. Only the receiver learns. Use the original reward, Adam settings, entropy bonus and baseline update from [G001](Protocol.md). Run 1,024 batches of 512 attempts per copy with no early stopping. Total budget is 50,331,648 attempts. No replay with home during training.

### Readout

Compute exact expected local and home scores at initialization and after every update. These evaluations never train the visitor. Primary comparison per task is the average paired difference in local accuracy, trained minus fresh, averaged first over steps 0–1023 and then equally across visitors. This includes starting advantages and costs. Use the curves and starting scores to distinguish these from subsequent learning speed.

Report the first step starting 16 consecutive evaluations at or above 90%, including step zero if applicable. A blank means the threshold was never sustained in the observed window. Include those visitors in the main comparison. Also report final local accuracy and home loss (initial minus final). A fresh learner's home score measures incidental transfer.

The receiver cannot observe its partner's identity. With equally likely home and local senders and uniform targets, the best possible joint accuracy is the sum over marks of the largest combined sender likelihood across targets, divided by eight. A receiver maximizes this score by picking that target for each mark. This bounds the **average** of its two scores. A loss at home could reflect incompatible mappings even with perfect optimization. The design cannot prove memory erasure or bilingualism.

Use the 24 paired histories as descriptive observations. They share populations across roles, and only one training trajectory is used per cell. Do not treat the update rows as independent replicates. If checks fail, retain the error and investigate before interpreting. Record runtime and any deviations in the journal.

Outputs include curves.csv (98,400 rows), receivers.csv (96 rows), learning.svg, summary.json and field-note-06.md. Accuracy and loss columns use fractions. Field notes use percentages and percentage points.
