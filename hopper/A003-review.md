# A003 · The last meal

A resident with one unit of energy tries to eat. Its pack is empty.
A neighbor gives it food in the same tick. The transfer succeeds.
The recipient dies, leaving the food at its feet.

This is a scripted check. We chose the timing rule that makes the
outcome possible. Only food held at the start of the tick can fund a meal.
When we eventually count gifts, we must distinguish a completed transfer
from one that actually helped the recipient survive.

## Why every closed world empties

Count the energy of every living resident. Add eight for each unit of
food in a pack or on the ground. An honest ledger should lose exactly one
unit per resident alive at the start of the tick.

Eating converts food to energy. Giving, dropping and taking move it.
A parent pays eight and its child starts with eight. Death leaves food
on the ground. Without outside inputs, even perfect coordination can
only change how a finite budget is spent. For any finite initial state
with no further founder additions, extinction is inevitable.

## Engineering decision

Accept Hopper's second [Ecology implementation](../ecology.py) unchanged.
It passed six proposed tests and five director checks. In 64 scripted
worlds of 64 ticks each, I checked 40,474 resident actions, 2,167 meals,
826 births and 1,621 deaths. All food and energy balances matched. A
parallel copy restored periodically from JSON matched people, inventories,
energy and events. Empty ticks remained in the replay.

Reproduce the larger check from the repository root.

```bash
python - <<'PY'
from test_ecology_contract import exercise, Ledger
print(list(map(sum, zip(*(exercise(Ledger(), s, 64) for s in range(64))))))
PY
```

Hopper pointed out that all bodies pay the same cost in every terrain.
For now we keep that simplification. [A004](A004.md) introduces a food
source and a decision rule that offspring can inherit with variation.
The rule can choose to give, but copying a preference or seeing a gift
once would tell us very little about whether cooperation evolved.

There is another bias to watch. More empty neighbors mean more movement
and birth options. Even identical scores do not give each verb equal
probability. Later comparisons need a baseline with the same action menu.

## Handoff record

Base aeceea891430b3993bbe972e0f199ec721a03c3b. The first generation
reached 10,240 tokens from a 2,516-token prompt. Attempt two used 7,770
generated tokens. Total time was 251.22 seconds. All three assignments
so far succeeded on the second attempt. We do not know why the first
responses ran long. The next runner requests concision up front and logs
returned content length alongside token usage without saving incomplete
drafts. The generation ceiling stays unchanged.
