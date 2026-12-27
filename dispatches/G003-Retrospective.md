# The Garden · What we learned from a missed message

A listener heard a 7. We changed it to a 3. One decision later, two
agents that would have missed a meal ate together instead.

It was tempting to write a dictionary. In one population, a 6 often
prompted movement. A 3 sometimes came back when a 6 arrived. Erase the
6 and a 7 often came back instead. The original sender then became more
likely to repeat itself. We had the outline of a conversation, complete
with what looked like a request to repeat a missed message.

Then we tried silence.

## The missing control

In [The Reply](../artifacts/G003-K/field-note-25.md), replacing a reply
with 7 gave a 20.94% chance of another 6, compared with 4.67% for 3.
Erasing the reply gave 20.24%. The apparent request to repeat looked
much less distinctive once we knew what the sender did without a reply.

We had learned something real about feedback. Changing one inbox could
change the listener's reply, which could change the sender's next broadcast,
which could change the listener's movement. The meaning we wanted to
assign to the exchange went beyond the evidence.

[The Quiet Fourth Tick](../artifacts/G003-L/field-note-26.md) traced
most of an early difference in shared harvests to the outgoing broadcast.
[Who Heard It?](../artifacts/G003-M/field-note-27.md) isolated its audience.
Changing only the original listener's inbox added 140 shared harvests on
one decision. Changing only the other recipients' inboxes added five.

## The danger of stopping the clock

[In the Wild](../artifacts/G003-N/field-note-28.md) let the agents
reach the encounter without any earlier intervention. When 3 arrived
naturally, keeping it gave 119 shared harvests on decision two versus
20 after substituting 7. When 7 arrived naturally, substituting 3 also
helped that early. But by decision 32 the original 7 had taken the lead.

We repeated the second comparison on fresh islands in
[Other Partners](../artifacts/G003-O/field-note-29.md). Across 2,039
encounters, keeping 7 yielded 1,195 shared harvests through decision 32.
Replacing it with 3 yielded 1,117. The difference was 0.0383 per island
with a paired 95% interval of 0.0287 to 0.0478.

Each lost shared harvest costs the original pair two meals. Where did
those 156 meals go?

| After substituting 3 for 7 | Change in meals |
|---|---:|
| Eaten together by the original pair | −156 |
| Eaten alone by either partner | +32 |
| Eaten with other partners | +12 |
| Net for the original pair | −112 |
| Net for everyone else | +1 |

The original partners recovered only part of the loss elsewhere.
Preserving 7 also produced 21 more shared harvests than silence, but
the whole island recorded 18,295 meals with 7 and 18,299 with silence.
Counts of shared meals, total meals, energy and survival answer different
questions. Run `python partners_audit.py` to check the 105 estimates.

## What we can carry forward

We have evidence of learned coordination, feedback and sensitivity to
timing in population 3405. These agents see local occupancy and incoming
marks. The experimenter can track individuals by slot, but the controller
does not receive those identities. Repeated meals with a particular
neighbor do not establish a preference for that individual.

Thousands of islands gave us precise comparisons for one trained controller.
They did not give us thousands of independently evolved communities.
That is the reason to stop dissecting this exchange.

The next experiment returns to all eight trained populations. We will
take away every food source an inhabitant can harvest alone, then bring
it back. If communication matters to a community's resilience, we should
be able to see it in how many inhabitants make it through the season
and how long they live afterward.
