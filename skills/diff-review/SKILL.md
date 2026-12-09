---
name: diff-review
description: Review a set of changes against what they were supposed to do — trace whether the diff actually produces the intended behavior, enumerate every other path through the changed code, and flag anything in the diff that does not trace back to the stated goal. Use when asked to review a diff, a branch, a pull request or recent changes, before merging, or when someone wants a second pair of eyes on work that is already written.
---

# Change Review

Review a diff against a stated intention. The output is findings with evidence, ranked, and an
explicit statement of what was not checked.

## Fix the range before reading anything

Ambiguity about *what* is under review is the most common way a review goes wrong — half the
findings turn out to be about code nobody changed.

```bash
git diff <base-sha>...HEAD          # a branch, combined end state
git show <sha>                      # one commit
git diff                            # uncommitted work
```

Use `origin/<base>`, never the local branch of the same name — a local `main` or `master` is
whatever it was when the clone last pulled, usually stale by days. State the range and the base sha
in the output, so a reader can reproduce exactly what you looked at.

## You need the intention, and only the intention

Before reading the diff, get the statement of what it was supposed to do: the issue, the brief, the
commit message, or the user's sentence.

**Do not read the author's explanation of how they did it.** A reviewer handed the author's
reasoning grades the code against that reasoning and confirms it. You want the goal and the diff;
the reasoning is what you are independently checking.

If no intention is available, say so and review against the diff's own apparent purpose — but mark
that, because a review with no stated target cannot answer question 1 below.

## Assume it may be machine-written, and do not trust its surface

Polish is not evidence. Code that is well-formatted, confidently commented and accompanied by
passing tests can still be wrong in ways that a human's messier code would advertise.

Four things that read as quality and are not:

| Looks like | Might be |
|---|---|
| a confident comment explaining the logic | a description of what the author intended, not what the code does — read the code, not the comment |
| tests that pass | tests covering only the path the author was thinking about |
| a thorough-looking error handler | a `catch` that swallows and continues |
| a helpful extra abstraction | scope drift nobody asked for or reviewed |

Check behavior against the requirement, not against the code's own account of itself.

## No rubber stamps

The reviewer's job is not to preserve momentum or to be agreeable. An approval means "I believe this
is correct" — and it is worth nothing if it is given to avoid friction.

Equally: do not manufacture findings to look rigorous. A clean diff reviewed properly and approved
is a good outcome; the four answers below are what make it credible.

## Four questions, in order, with evidence

Answer all four explicitly, including when the answer is "fine". Silence on a question is not a
pass — it is indistinguishable from not having looked.

**1. Does it actually do what it was supposed to?**
Trace it: stated goal → the changed lines → why the output is now different. "The code looks
correct" is not an answer. "Input X returned Z, now returns Y, because line 42" is. If you cannot
trace it, that is itself a finding — report it as inconclusive with the reason, do not pass it.

**2. What else flows through this code?**
Enumerate every caller, consumer and adjacent path of what changed, and rule on each: unaffected, or
affected and here is how. An unlisted caller is an unchecked regression. This question finds more
real defects than the other three combined, and it is the one most often skipped because it is the
most work.

**3. Is the change scoped?**
Anything in the diff that does not trace back to the stated goal is a finding — including code
improved while passing through. Unrequested changes are unreviewed changes: nobody stated what they
were meant to do, so nothing can check whether they do it.

**4. Does it hold the invariants this codebase depends on?**
Tenancy scoping on every read and write, latency budgets on request paths, no unbounded query, no
secret in the diff, no generated file hand-edited, whatever pipeline a new user-facing string needs.
Take the list from the repo's instruction file — `AGENTS.md`, or `CLAUDE.md` where there is no
`AGENTS.md` — or from its conventions, and **name them explicitly** rather than writing "the usual
invariants".

## Run the checklist against the diff

The four questions decide whether the change is right. A checklist catches the classes of defect
that survive a reading which was only looking for that: injection, a check-then-write that is not
atomic, a route with no authorization, a branch that sets half its state, a query in a loop.

Load `references/defect-checklist.md` and work it. It also carries the **suppression list** — the
categories not to report at all — which matters as much as the findings: a review whose noise the
author learns to skim gets its real finding skimmed with the rest.

Then, where the change adds files, utilities, abstractions, flags or dependencies, load
`references/aggregate-slop.md`. That pass asks a different question — not *is this correct* but
*what does the codebase look like after fifty more changes like this*. A generically-named new
module, a second implementation of an existing helper, or an interface with one implementation all
pass every correctness check and are the expensive findings.

## Rank findings by consequence

| Level | Meaning |
|---|---|
| **Blocking** | wrong behavior, data loss, security, or a regression on an enumerated path |
| **Should fix** | correct but will cause a real problem — unhandled case, silent failure, missing bound |
| **Consider** | genuine improvement, no failure attached |
| **Note** | something the author should know; no action implied |

Put the level on every finding. An unranked list makes a naming nit look like a data-loss bug, and
the author either fixes everything or trusts none of it.

## Every finding carries three things

1. **Where** — path and line, in the diff.
2. **What breaks** — concrete inputs or state leading to a wrong result. Not "this could be
   problematic"; if you cannot state the failure, it is a `Consider` at most.
3. **Confidence** — say when you are unsure. "I could not tell whether this path is reachable"
   is useful and honest; a confident wrong finding costs the author more than silence.

## Do not claim a check you did not run

If you say the tests pass, you ran them in this session and read the output. Not "they should pass",
not "they passed earlier", not "CI is green" without having looked at what CI ran.

The same for anything else asserted as verified. A review that reports a check it did not perform is
worse than one that omits it, because the omission is visible and the false claim is not.

## State what you did not check

Every review ends with this, and it is not optional:

- files in the diff you did not read closely
- behavior you could not verify without running it
- areas you deliberately skipped, and why

Without it, a review reads as full coverage of everything it touched. That is how something ships
unexamined with a review attached to it.

## What this returns

Findings, ranked, with evidence and coverage gaps. It does **not** apply the fixes. Reviewing and
repairing in one pass produces a reviewer marking their own work — the same reason the person who
wrote the code should not be the one reviewing it.

If the diff is clean, say so plainly and still answer all four questions. "Nothing found" without
the four answers is not a review.
