---
name: debug
description: Prove why something is broken before changing anything — reproduce the failure, trace it to the line that causes it, and show the evidence. Use for a bug report, a failing test, an incident, unexpected output, a performance regression, or any request to investigate, diagnose or find out why something happens. Also use when a fix has already been attempted and did not work.
---

# Root Cause

Find the cause of a failure and prove it. The deliverable is a demonstrated cause, not a patch.

## Hard gate

**Do not change code until the cause is proven.** Reading, running, logging and reproducing are all
part of proving — the gate is on *fixing*.

Exceptions, both explicit: the user waives the investigation, or the situation is an active
emergency where a reversible mitigation buys time. In the second case, say plainly that the
mitigation is not the fix and that the investigation continues.

Why the gate: a change made before the cause is known does not fix anything, it *moves* the
symptom. When the symptom then disappears for an unrelated reason — a restart, a cache expiring,
different input — the wrong explanation gets recorded as fact, and the next occurrence is debugged
from a false map.

## What counts as proven

Three things, together. Fewer than three is a hypothesis.

| | Requirement |
|---|---|
| **Reproduce** | you can make the failure happen, or you can point at a recorded occurrence with inputs and output |
| **Locate** | a specific line, query, config value or message — not a file, not a module, not "the caching layer" |
| **Explain** | why *that* produces *this* symptom, traced step by step, with no gap you are filling by assumption |

The explanation is the part usually skipped. "Line 42 sets the wrong key" is a location. "Line 42
sets the key without the tenant prefix, so the read on line 88 — which does add the prefix — misses,
falls through to the default, and the merchant sees the old value" is an explanation.

## Flow

1. **Read the error completely.** The whole message, the whole stack trace, including the parts that
   scroll past. Skipping to the last line is how the actual cause gets missed.
2. **Restate the symptom in observable terms.** What was expected, what happened, where it was seen.
   Vague symptoms produce vague investigations: "it's slow" has to become "p95 on this endpoint went
   from 120ms to 2s after Tuesday".
3. **Establish when it started and what changed.** Deploys, config, data volume, dependency
   versions, traffic shape. A failure that began at a moment usually has a cause at that moment.
4. **Reproduce it**, at the smallest scale that still fails. Reduce inputs until removing one more
   makes it pass — that boundary is usually the cause, or one step from it.
5. **Trace backward, not forward.** The error surfaces where it surfaces; the cause is upstream. Ask
   what called this, and what called that, until you reach where the bad value or bad state was
   created. Fix at that point — a repair where the error appears treats the symptom.
6. **Find something that works and compare.** Locate similar code in the same codebase that does not
   fail, read it completely, and list **every** difference — including the ones that "cannot
   matter". Most of them do not. One of them does, and dismissing differences by intuition is how a
   cause stays hidden for an afternoon.
7. **Prove or kill each candidate** by prediction: if this is the cause, then *X* must be true. Go
   check *X*. A candidate that survives without a prediction is a belief.
8. **Write the finding**, using `references/finding-template.md`.

## When several components are involved

Do not guess which one is broken. Instrument the boundaries: log what enters and what leaves each
component, and what environment or config each one actually sees.

Then run it **once** and read where the value stops being right. That single pass tells you which
component to investigate, and it replaces a sequence of guesses about which one is at fault.

Verify that configuration actually propagated rather than assuming it did. A value set in one
process and absent in the next is invisible from either side alone.

When the call chain cannot be traced by reading — a bad value arrives and nothing shows who sent it
— make the code say so. At the point where the bad value is used, capture a stack trace along with
the value and print it, then run once and read who the callers actually were.

Two details decide whether this works. Print to the **error stream directly**, because a test
runner or a framework logger frequently swallows or buffers ordinary output, and the run comes back
with nothing. And when the problem is "something in the suite causes this and I do not know what",
bisect: run the suite in halves until the smallest set that still shows it is isolated. Guessing
which test is responsible is slower than the bisection almost every time.

## Sentences that mean you have already left the method

These are not bad attitudes, they are the specific thoughts that show up right before an
investigation turns into guessing. Each one is a signal to go back to reproducing and tracing:

| The thought | What it actually means |
|---|---|
| "quick fix now, investigate later" | the fix is going in against an unknown cause, and later never comes |
| "just change X and see if it helps" | there is no hypothesis, so the result will not be interpretable either way |
| "it is probably X, let me fix that" | *probably* is the whole problem — go make it certain, it is usually one command |
| "I do not fully understand this, but this might work" | if it works you will not know why, and it will come back |
| "let me change several things and re-run" | a pass or a fail after that tells you nothing about any of them |
| "one more attempt" (after two) | see below |

Two more, from the other side of the conversation: when the person you are working with asks "is
that actually happening?" or says "stop guessing", they have seen an assumption being treated as
fact. Go and check it rather than defending it.

The excuses for skipping the method are all versions of "this one is simple" or "there is no time".
Simple failures have causes too, and guess-and-check is slower than tracing — it just feels faster
because each guess is quick.

## Three failed attempts means the model is wrong

Count the attempts. After the third fix that did not work, stop fixing.

The pattern to recognize: each fix works locally and reveals a new problem somewhere else — usually
shared state, an ordering assumption, or a coupling nobody had drawn. When that is happening, the
next fix will do the same thing. The question is no longer "what is broken here", it is "what is the
structure that keeps producing this".

Say that out loud rather than continuing. Three attempts is information, and it is the most reliable
signal available that the understanding is wrong rather than the code.

## Before handing it over: a failing test

Where the failure can be expressed as a test, write it **before** any fix exists, and confirm it
fails for the reason you claim.

A test written after the fix has never failed, so it proves only that it agrees with the code as
written. A test that fails first is the cheapest possible confirmation that the cause is understood
— and if it cannot be made to fail, that is a strong sign the cause is not yet pinned down.

## Carry the reporter's guess, labelled

Bug reports usually arrive with a theory attached — "seems like a caching issue". Keep it, quote it,
and mark it as **theirs**. Then prove or kill it like any other candidate.

Do not adopt it, and do not silently drop it either. Adopted, it becomes an anchor the whole
investigation has to escape. Dropped, the reporter reads the finding and cannot tell whether you
considered what they saw.

## Two or more candidates

Rank them by what would be cheapest to disprove, not by which feels likeliest, and test in that
order. A candidate you can eliminate in one command is worth checking before one that needs an hour,
even when the expensive one feels more probable.

When two survive and separating them needs access, data or a decision you do not have, stop and say
so with both stated fairly. A coin flip presented as a conclusion is worse than an open question,
because it ends the investigation.

## When you cannot prove it

Say that, clearly, and report:

- what was ruled **out**, and by what evidence — this is real progress and it stops the next person
  repeating it
- what remains open, ranked
- the one check that would settle it, and what is needed to run that check

An honest "not proven, here is the shortest path to proving it" is a good outcome. A plausible story
presented as a cause is a bad one, and it is far more expensive, because work gets built on it.

## What this returns

A finding: symptom, reproduction, cause with evidence, and what would falsify it. It does **not**
apply the fix — designing and making the change is separate work, and it should start from a cause
someone has already agreed with. Hand the finding over and stop.
