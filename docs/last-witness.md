# The Last Witness

Can an agent choose a hidden resource using information acquired before a witness died? This laboratory fixture uses the same bodies, sensory encoding, sound, memory lifecycle and physics as the free valley. It deliberately imposes the meeting, timing and access restrictions.

## Arrangement

```text
       west   east
         . W *       W sees food at one adjacent cell
       # # # # #     partition passes sound
       . | L | *     both gates open together after the delay
       # # # # #
```

The example shows an east target. The other trial mirrors the food to the west. The listener sees only its own cell and the four adjacent cells. The true spring is two cells away. Until it commits to a direction the local views are identical for either answer given the same incoming stream.

1. The witness has 16 ticks of life remaining. It can send a pulse or stay silent. Movement, marking and manipulation are disabled. The listener cannot send feedback. Neither body can die of exhaustion during contact.
2. Record the complete delivered stream, including silence. At the end of contact the witness dies of age. The listener receives the final pulse one tick after emission.
3. For each condition start a fresh listener in the same chamber. Substitute only the incoming pulses. The sender's actions are suppressed in these replays. The listener cannot see the sender and the witness dies on the same schedule. Apply 32 observations with no pulse after the last delivered sample.
4. Open both gates. Score the first crossing within 64 ticks. Wrong choices, death before crossing and no crossing earn zero. Count nonchoices separately. The external score never enters the controller.

## Controls

The paired plan gives each seed one east and one west answer, with the same sampling keys across arms. The intact arm uses the actual stream. The muted arm removes both timing and content. The independent arm uses one unrelated donor stream for both targets in a pair. The opposite arm uses the other target's complete stream under the same key. Independent comparisons should use pairs as units and account separately for independent training runs.

The scripted control sends symbol 1 for east and 2 for west and retains the last nonzero pulse. The forgetful control discards that memory each tick. An observation test holds the stream constant and compares every received view across opposite targets. These checks should fail if a side channel reveals the answer. See [the tests](../tests/test_experiment.py).

## Interpreting a future learned result

A positive result under arranged conditions would show a usable communication channel and delayed retention. A policy might carry the entire code in its shared weights. To claim a local convention, test unexposed entrants, cross-foster newcomers across different histories and remove the residents before evaluating what the newcomers retained.

If a policy fails, check private recall, whether the witness varies its output with the cue, whether substitution changes listener behavior and whether the listener can navigate the fork. The arranged witness has no personal payoff from a recipient's later success. This task is an assessment instrument. Future training should specify a separate reason for signaling and its incentives explicitly.

No study budget, sample size for confirmation or training objective is approved by this engineering fixture.
