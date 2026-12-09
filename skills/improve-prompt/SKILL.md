---
name: improve-prompt
description: Turn a rough prompt into one an agent can execute reliably — supply the missing objective, context, output contract, verification and stop condition without changing what was asked. Use when asked to improve, fix, strengthen or review a prompt, to make instructions clearer for an AI, to turn a request into a reusable template, or when a prompt keeps producing output of the wrong shape, depth or length.
---

# Prompt Sharpen

Rewrite a prompt so an agent can execute it reliably. Keep the user's objective, constraints and
voice. Add structure only where its absence would change the result.

## What this returns

An upgraded prompt, and nothing else. **Do not carry out the task the prompt describes.** "Improve
this prompt: make the API faster" returns a better prompt about API performance — it does not
profile the API. If the user wants both, say so and ask which they want first.

That boundary is the whole value: a prompt that gets silently executed instead of improved leaves
the user with one result and no reusable instruction.

## Step 1 — Diagnose before rewriting

Run the deterministic check first, so the rewrite fixes what is actually missing instead of
applying every block by reflex:

```bash
python3 scripts/diagnose_prompt.py --text "<the raw prompt>"
python3 scripts/diagnose_prompt.py --file path/to/prompt.txt   # long prompts
```

It reports which of the seven blocks are present, and a suggested intensity. It is a heuristic —
overrule it when you can see the prompt already carries a block in words the checker cannot match.

## Step 2 — Fill only the gaps

Seven blocks, in this order. Detail and wording in `references/blocks.md`.

| Block | Add it when |
|---|---|
| Objective | success is not observable — no one could tell whether it was achieved |
| Context | the agent would have to guess at files, versions, data or constraints |
| Work style | depth is genuinely in question: go broad, go deep, or stay shallow |
| Tool rules | correctness depends on actually reading, running or fetching something |
| Output contract | the shape of the answer matters — structure, length, format, sections |
| Verification | a wrong answer would look right |
| Stop condition | the task could otherwise expand indefinitely |

A block that is already covered gets left alone. A block whose absence changes nothing gets left
out. Most real prompts need two or three, not seven.

## Step 3 — Keep it proportional

The failure mode of this skill is ceremony: turning a one-line request into a specification nobody
will read. Ceremony is not caution — it buries the actual instruction and makes the prompt too
expensive to reuse.

- Simple, low-risk, reversible → tighten the objective and stop.
- Typical work → objective, context, output contract, one verification line.
- Expensive, risky or hard to check → all seven, and say why the task warrants it.

If the prompt is already strong, say so and change little. "This is already clear; I only added a
stop condition" is a good answer.

## Step 4 — Keep it portable

The upgraded prompt may be run on any agent, so it must not depend on one vendor's surface:

- **Never name a tool.** Not `WebFetch`, not `AskUserQuestion`, not `Task`. Write what must happen —
  "read the file before editing", "ask before choosing between the two schemas" — and let whichever
  agent runs it pick its own mechanism.
- **Never make a slash command the mechanism.** They exist in some agents and not others. Name a
  file to read instead.
- **Do not assume a sandbox, a hook or an approval dialog will stop anything.** If an action must
  not happen, forbid it in the text.

## Output modes

Pick one from the request; default to the second.

| Mode | Return |
|---|---|
| Prompt only | the upgraded prompt, ready to paste |
| Prompt + rationale | the prompt, then 3-6 bullets naming each block added and why |
| Template | the prompt with `<placeholders>` for the parts that change between runs |
| Diagnosis only | the gap report and what to add, when the user wants to rewrite it themselves |

## Quality bar

Before returning, check the upgraded prompt against the original:

1. Same objective. If you sharpened a vague goal into a specific one, **say which reading you
   chose** — that is an assumption, not a correction.
2. Nothing invented. No file paths, metrics, deadlines or acceptance thresholds the user never
   mentioned. A placeholder is honest; a fabricated number is not.
3. The user's language preserved. A prompt written in Vietnamese comes back in Vietnamese.
4. Verification proportional to the cost of being wrong.
5. A reader can tell when to stop.
6. It stands alone. An agent that never saw this conversation can act on it, so every "as
   discussed", "the bug above" or "the approach we picked" is replaced by the fact itself or a
   file path. A fresh session cannot resolve a back-reference; it guesses.

Failing 1 or 2 makes the result worse than the original, because it now looks authoritative.
