# Finding template

Write this where the user can open it, and say where it went. Short — a finding nobody reads has
failed however good the investigation was.

---

```markdown
# Finding — <symptom in one line>

**Status** proven | not proven   ·   **Date** <YYYY-MM-DD>

## Symptom

<Expected vs actual, in observable terms. Where it was seen, by whom, since when.>

## Reproduction

<The smallest sequence that fails. Commands, inputs, the observed output. If it could not be
reproduced, say so here and say what was used instead — a log excerpt, a recorded request, a
database row.>

## Cause

<The line, query, config value or message. Path and line number.>

<Then the trace: this input → this line → this intermediate state → this output. Every step
observed, not assumed. Mark any step you inferred rather than saw.>

## Evidence

- <what you ran or read, and what it showed>
- <the check that would have failed if this cause were wrong, and its result>

## Ruled out

- <candidate> — eliminated by <evidence>
- <the reporter's theory, quoted> — <confirmed / eliminated by …>

## What would falsify this

<The observation that would prove this cause wrong. If nothing could, the cause is not stated
precisely enough.>

## Not investigated

<Adjacent things that look related and were not checked, so nobody assumes they were.>

## Suggested direction

<One or two lines. Where a fix would go and what it must preserve. Not the fix itself — that is the
next piece of work, and it should start from a cause someone has agreed with.>
```

---

## Notes

**"What would falsify this" is the section that makes a finding reviewable.** A cause nobody can
argue with is usually one stated too loosely to test. Naming the falsifier forces precision, and it
lets a reviewer check your work in one step instead of redoing the investigation.

**"Ruled out" is worth as much as the cause.** It is the part that stops the next person spending an
afternoon on a path you already closed. Include the reporter's theory here when it turned out to be
wrong — quoted, so they can see it was taken seriously.

**"Not investigated" prevents a specific failure.** Someone reads the finding, assumes the whole
area was swept, and ships a change that breaks the part you never looked at. Silence reads as
coverage; say what you did not check.

**Status `not proven` is a legitimate outcome.** Fill in Symptom, Reproduction, Ruled out, and
replace Cause with the ranked open candidates and the single check that would settle it. That is a
useful document. A guess written into the Cause section is not.
