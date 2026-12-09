# The seven blocks

Load this when writing the upgraded prompt. Each entry says what the block is for, what a weak
version looks like, and what a strong one looks like.

Order matters — an agent reads top to bottom, and the objective has to land before the constraints
that qualify it.

`Objective → Context → Work style → Tool rules → Output contract → Verification → Stop`

---

## Objective

One or two lines: the task, and what makes it done. Success has to be observable by someone who did
not write the prompt.

- Weak: "Make the API faster."
- Strong: "Cut p95 latency on `GET /orders` below 300ms, measured by the existing load test."

When the user has no number, do not invent one. Write the measurement that is missing and mark it:
"Target: `<p95 target>` — ask before assuming." A placeholder tells the agent to ask; a fabricated
target sends it off optimizing against fiction.

## Context

What the agent would otherwise guess: files, directories, versions, data shapes, prior decisions,
who the output is for.

Two failure modes, opposite to each other:

- Too little — the agent invents an architecture that does not exist.
- Too much — pasting a whole file when a path would do. Point at sources; let the agent read them.

State the boundary explicitly when it matters: "Everything you need is in `src/orders/`. Do not
change anything under `src/billing/`."

## Work style

Only include this when depth is genuinely undecided. It controls effort, not correctness.

- Breadth first when the system is unfamiliar and the risk is picking the wrong place to start.
- Depth first when the location is known and the risk is a shallow fix.
- Explicitly shallow when the task is small: "One-line change; do not refactor around it."

Skip this block entirely for routine work. "Think deeply and use first principles" on a rename adds
tokens and changes nothing.

## Tool rules

Include only when correctness depends on the agent actually going and looking.

- "Read the current implementation before proposing a change."
- "Check the installed version in the lockfile; do not answer from memory."
- "Reproduce the failure before fixing it."

Write the *requirement*, never the tool. "Fetch the current docs" survives on every agent; naming a
specific fetch tool breaks on the ones that call it something else.

## Output contract

The shape of the answer. Include when the shape matters to whoever consumes it.

- Structure: sections, table, diff, JSON schema, file path to write.
- Length: "3-6 bullets", "under 200 words", "one paragraph per finding".
- Register: for a colleague, for a changelog, for a merchant.

Say where the output goes when it is not the chat: "Write to `docs/x.md`" is a contract; "produce
documentation" is a wish.

## Verification

Include whenever a wrong answer would look right — which covers most non-trivial work.

- "State how you confirmed each claim; mark anything you could not confirm."
- "Run the narrowest relevant test and paste the result."
- "List what you did *not* check."

The last one is the most valuable and the most often missing. An agent that reports its blind spots
is far more useful than one that reports uniform confidence.

## Stop condition

When to stop, and when to stop and ask instead of deciding.

- "Stop when the test passes. Do not refactor adjacent code."
- "If two schemas are both defensible, stop and ask rather than picking."
- "Three failed attempts at the same fix: stop and report what you tried."

Without this block an agent either quits early on the first plausible answer, or keeps expanding
scope because nothing told it the job was finished.

---

## Intensity

Use the lightest level the task justifies.

| Level | Task | Blocks |
|---|---|---|
| Light | rename, format, small edit, direct question | Objective, and a stop condition if scope could creep |
| Standard | typical coding, research, drafting | Objective, Context, Output contract, one Verification line |
| Deep | debugging, architecture, migration, anything expensive to undo | All seven, plus explicit blind-spot reporting |

## By task type

Adjust which blocks carry the weight:

- **Coding** — Context and Verification. Name the files; require the change be run or tested.
- **Research** — Verification and Output contract. Demand sources per claim and a fixed shape, or
  you get an essay. Name the decision the research feeds, so depth stops where the decision is
  settled, and require conflicting or single-source claims to be flagged as such.
- **Writing** — Output contract and audience. Depth controls matter less than register and length.
- **Review** — Verification and Stop. Say what counts as a finding, and that silence on an area
  must be stated rather than implied.

## Rubric

An upgraded prompt is good when it:

1. keeps the original intent, and flags any reading it had to choose
2. removes ambiguity that would have changed the result
3. invents no facts — placeholders where the user must supply a value
4. sets depth proportional to cost, not to enthusiasm
5. defines the output shape when the shape matters
6. asks for verification proportional to the cost of a wrong answer
7. says when to stop
8. names no vendor-specific tool or command
