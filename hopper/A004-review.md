# A004 · Review of the first unscripted choices

Accept Hopper's [Colony](../colony.py) and eight tests unchanged. Five
director checks passed. Additional tests verified the exact candidate
order, relative sampling weights, all 56 newborn mutation draws and
replay after a birth. Founder policies are random, local and memoryless.
The code supplies a repertoire of actions. It does not specify a
preference for helping another resident.

Hopper pointed out that the action menu itself changes with crowding.
An empty neighbor offers movement and reproduction. An occupied neighbor
offers giving. An empty-handed actor can attempt a transfer. The
[first population pilot](../artifacts/A005-pilot/field-note-37.md) therefore
records adjacency, feasibility, attempts and completions separately.

The report matched base 26c070a5c767a0dbf404aeaee78c973cc40cc18e.
Hopper finished on attempt one in 140.72 seconds, using 3,719 prompt
tokens and 10,047 generated tokens out of 10,240. One successful run
after a prompt change cannot establish why the earlier jobs needed retries.
