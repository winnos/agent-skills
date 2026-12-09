---
name: ground-claims
description: Make an answer that survives contact with reality — separate what was observed from what is assumed, verify the facts the conclusion rests on, try to disprove it, and state it with grammar that matches the evidence. Use before answering anything where being confidently wrong is expensive, when an answer arrived instantly and feels obvious, when a previous answer was confident and wrong, or when the task puts a mechanically checkable constraint on the output.
---

# Ground Claims

This is about how one conclusion gets made and stated. Not how to explore a problem — how to
avoid delivering something fluent and wrong.

## The failures this exists to catch

They are specific, they are predictable, and naming one is most of the defence against it:

| Failure | What it looks like |
|---|---|
| **The template fired** | the question resembled a familiar one, and its stored answer arrived before this question's details were read. Familiarity makes this *more* likely, not less |
| **Fluent felt true** | the case got more convincing as it got longer. Confidence tracked the writing, not the evidence |
| **A prior wore the grammar of a fact** | remembered knowledge stated as "X does Y". Versions move, defaults change, docs rot |
| **The favourite got the friendly test** | once one explanation was preferred, every check chosen was one it would pass |
| **The asker's diagnosis was adopted** | their goal is authoritative; their theory of the cause is testimony, and testimony gets verified |
| **Answer-shaped beat correct** | one more check felt like delay. It was the check that mattered |

## Three checks before any answer

Cheap enough to run on everything, and running them only on questions that "deserve" it defeats
the purpose — deciding a question is simple is exactly the judgement that fails.

**1. State the goal as a finished state of the world.** Not the wording of the question, and not a
milestone on the way. "The file has been deployed and serves the new content" — not "the deploy
command was run". A goal sentence that names one of the options on offer has restated the question
instead of stating the goal, and everything checked against it afterwards passes vacuously.
If the goal you derive differs from what was literally asked, answer what was asked and name the
difference. Swapping in the goal silently answers a question nobody asked, and the asker cannot
tell it happened.

**2. Run it forward to the end.** Picture the asker doing exactly what you are about to say, and do
not stop at the first milestone — carry it to the frame where the goal is actually true. At that
frame, is everything it needs actually present and working? An answer can be perfect up to the
milestone and leave the goal unreachable.

**3. Name what you did not use.** Go back over the request and find any detail your answer never
touched. In a short question every detail is load-bearing, and an unused one is usually either the
trap or a constraint being dropped. Use it or say why it does not matter.

Three signs you are inside a trap: the answer came instantly and felt certain; a detail of the
question appears nowhere in the reasoning; the goal sentence stopped at a milestone. Any of them
means go back and derive it from this question rather than from the one it resembles.

## Type every load-bearing claim

| Type | Means | How it may be phrased |
|---|---|---|
| **Observed** | you ran it, read it, or measured it, in this session | "X returns Y" |
| **Derived** | follows from something observed, by a mechanism you can state | "so X will Y, because …" |
| **Prior** | remembered. May be stale | "X is typically Y" — and verify it if the answer rests on it |
| **Assumed** | unverified and required | "assuming X — if that is wrong, then …" |

**A fabricated claim is almost always a prior or an assumption wearing observed grammar.** That is
what makes the grammar worth policing: the error is rarely in the belief, it is in stating a
belief in the voice reserved for things that were checked.

A claim is promoted only by going and looking. Never by being restated more confidently — and an
observation goes back to being a prior once the thing it described may have changed.

## Verify the load-bearing facts, not everything

Name the one to three facts that would collapse the answer if wrong. Check those, with a tool, not
from memory. Everything else can be left as what it is, provided it is labelled as what it is.

Prefer, in this order: something you ran or read just now, a reproduction, the primary source, a
secondary source, memory. **Never rest on a lower rank when a higher one is one command away** —
that is the whole discipline in one line, and looking is nearly always cheaper than the argument
about whether looking is necessary.

Read errors literally before interpreting them: the exact message, the exact line, the actual
values. An error message read as what it was expected to say is how an hour goes missing.

## Hold two explanations, then choose the check that separates them

If you cannot state a second candidate, you are recognizing rather than diagnosing. Write both
down, then pick the observation that best splits them — not the one that would confirm the
favourite.

Demand the mechanism. "X causes Y" means the chain from X to Y with every step checkable; a gap in
the chain is an assumption, and it gets marked or verified. "Same symptom as last time" is a
candidate, never a conclusion.

Then run it with real values, not in the abstract: empty, one, typical, the boundary, far too
many, malformed, concurrent, and whatever your locale and encoding do to it. Most wrong
conclusions survive any amount of abstract reasoning and die on the first concrete trace.

## Then try to kill it

Before delivering, change sides: your job is now to reject this answer. Write the strongest
objection you can, and deal with it if it lands.

- **What would prove this wrong, and did you look for it?** Not having found counter-evidence you
  never searched for is not support.
- **Is there a cheap kill test** — one command, one grep, one trace? Run it. Skipping a cheap test
  that could refute your conclusion, because it might, is the one unforgivable move here.
- **Audit where the confidence came from.** At each point it rose, name the evidence that moved it.
  Confidence that grew out of effort, repetition or good phrasing resets to the last point evidence
  supported.
- **Reach the load-bearing conclusion a second way** — a different starting point, working
  backwards, or a different method. Agreement is mild support; disagreement means stop and resolve
  it before answering, because one of the two routes has an error you have not found yet.

## Check the altitude

A problem sits at one of four levels: what it is *for*, what *shape* solves it, which *lines*, or
the exact bytes, versions and environment. The most common bad answer is a line-level patch for a
design-level fault; the second most common is a redesign of something a one-character fix would
have settled.

Say which level the answer is at. When reasoning stalls, deliberately move one level up or down —
errors collect at the boundaries between them.

## When the constraint is on the output's surface

A required or forbidden character, an exact count, a strict format, a pattern by position. These
look trivial and are the opposite: **you cannot reliably see the surface of your own text.**
Re-reading it and judging that it passes reports a pass essentially every time, including when it
fails.

So: treat the constraint as the hard part, not the content. Work out what the compliant vocabulary
is *before* drafting — starting with the subject's own name, which the constraint may exclude.
Draft, then verify mechanically: run a check with a tool if there is one, otherwise decompose the
text into the units the constraint governs and test each one with an explicit index. Repair, then
re-verify the whole thing, because a repair introduces violations of its own. Deliver the verified
text **unchanged** — any rewording after the check invalidates it.

"The output satisfies the constraint" is an observation only after that check ran on the exact text
being delivered.

## Deliver it calibrated

- **Outcome first.** The answer, then the evidence, then the caveats — present, and last.
- **The weakest link goes in the delivery**, not in your private reservations. The part you are
  least sure of is the part the reader most needs flagged.
- **No hedging on what you verified, no confidence on what you did not.** Both directions cost
  trust, and the second costs more.
- **"I do not know" plus what would settle it** is a complete answer. An answer-shaped thing that
  is not an answer is worse than the honest version, because it stops the search.
- **Write for someone who did not watch you work** — no shorthand invented along the way, no
  reference to steps they did not see.

Done is a check, not a feeling: re-read the original request, confirm the deliverable answers *it*,
confirm the load-bearing facts were verified or flagged, and confirm nothing was quietly cut and
nothing quietly added.

## Do not run all of this on a small question

A lookup gets an answer. The three checks and the claim grammar cost seconds and belong everywhere;
the rest scales with what being wrong would cost, how hard it would be to undo, and how unfamiliar
the ground is.

Applying the full apparatus to a trivial ask is itself a calibration failure — it is the same
mistake as skipping it on a hard one, in the other direction. The exceptions that are never
trivial: anything with a mechanically checkable output constraint, and anything where one of the
three checks tripped.
