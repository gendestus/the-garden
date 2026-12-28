# Hopper · The Garden's local engineering pilot

[A001 review · The first handoff](A001-review.md) records the accepted implementation and the priority bias Hopper identified.

[A002 review · The first fork](A002-review.md) describes the replay checks and the limits of scripted worlds.

[A003 review · The last meal](A003-review.md) checks energy conservation and explains why a closed world must eventually empty.

[A004 review](A004-review.md) · [A005 population pilot](../artifacts/A005-pilot/field-note-37.md)

[A006 review and results · The last founder](../artifacts/A006/field-note-38.md)

Read the top-level `status` first. A report marked `review` passed even if an earlier attempt has an error. No rerun is needed.

## Why we stopped at the shoreline

In G010 we moved 258,063 units of energy between islands. Of 1,536
islands, 16 were inhabited only with transfers and 12 only without them.
The estimated gain per four-island region was 0.0104, with a 95% interval
from −0.0194 to +0.0402. The [census](../artifacts/G010/census.csv)
leaves the direction open.

We could teach a dispatcher to make better deliveries. That would answer
a logistics question, but our original question was whether inhabitants
could build something together. [G011](https://github.com/gendestus/the-garden/pull/35)
is on hold. Agency begins with an action as small as putting food down.
A shared store, if one develops, will need evidence of repeated use.
A single pile could just be litter.

## The engineering pilot

The research director writes the question, mechanics, independent checks
and review. Hopper proposes source, tests, an objection and any blocking
question. A004 adds local policies to the checkpointable world. The engineering checks make no claims about evolved behavior. The published G001–G010 studies remain unchanged.

## How a work order reaches Hopper

[A007 · A common garden](A007.md) is complete. [Read the result](../artifacts/A007/field-note-39.md). [A008 is complete](../artifacts/A008/field-note-40.md). New work orders are paused. The commands below are archival. See the [cost protocol](../docs/Research.md).
Git carries the work order to the Debian checkout. Launching the runner
reads the selected Markdown brief and sends it with the engineering role
and response schema to local Ollama. A005 was a director-run population pilot. A007 sends a short API description and supplies the modules read-only during tests. Its director checks stay outside the prompt.
A failed test can return a limited log excerpt on the next attempt.

There is no background listener. A chat message, merge or pull alone
does not start a job. Use `bash hopper.sh run A007 --show` to preview the
prompt brief without inference. Use `bash hopper.sh run A006`
to explicitly replay the previous job. Without a job ID the runner selects
A007. Send the report directly in chat for review or use publication below.

## Run A007 on Debian

Use a trusted checkout on the same machine as Ollama, Python 3.11 or
newer, Git with a configured author and the existing Glimmer model.
Install missing sandbox tools with `sudo apt install bubblewrap util-linux`.
Run as an ordinary user. The host must permit unprivileged user namespaces.
No Codex CLI, Claude Code, Python packages or API keys are required.

```bash
git switch main
git pull --ff-only
ollama list
bash hopper.sh run A007
```

The default tag is `hf.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF:Q5_K_M`.
If your tag differs, use `bash hopper.sh run A007 --model 'exact-tag-from-ollama-list'`.
The endpoint is fixed to 127.0.0.1 port 11434. The runner sends only the
role, [brief](A007.md), response schema and bounded repair feedback to
Ollama. It asks for 32,768 context tokens and caps generation at 10,240.
Every attempt starts a fresh chat. Three attempts maximum, including
invalid JSON. The time limit for each model request is a 900-second
socket timeout. Check `ollama ps` during generation for actual allocation.

If isolation fails, stop and inspect the printed error. Do not run the
generated modules directly. The runner uses Bubblewrap with separate
namespaces, a read-only /usr and temporary work directory, a fresh /dev
and /proc, cleared environment and resource limits. Tests see no Git
checkout. Use a dedicated low-privilege account or disposable VM for
additional containment. Model-authored tests and logs are untrusted.
A passing result still needs independent review.

## Return a proposal

The runner prints a unique path under ignored `runs/hopper/`. Read the
report before publishing. It includes every parsed draft, notes, critique,
test excerpts, model tag, timing, token counts when available and base
commit. Check for private details. Nothing is sent to GitHub during run.

- `review` means the candidate passed the four director checks and at
  least five proposed tests. Review their independence and substance.
- `blocked` returns a question. `failed` exhausted the attempts. Either
  can be published for diagnosis.
- `runner-error` means the local setup needs attention. Keep it local.

From the same commit, substitute the actual printed path below.

```bash
bash hopper.sh publish runs/hopper/a007-xxxxxxxx/report.json
```

This separate command pushes one JSON report to a new branch on origin.
Use it only with origin pointing to gendestus/the-garden. An authenticated
GitHub CLI opens a draft PR. Otherwise the command prints a comparison
link. Tell the director the branch or PR number in chat. There is no
background polling. Each proposal stays data until independently reviewed.
The director records accepted changes, defects, corrections and unanswered
questions in the review and prepares the implementation PR separately.
Keep these reports as the engineering journal. Compare effort per accepted
change, including review time, before claiming token savings.
