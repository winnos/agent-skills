---
name: edge-cases
description: Enumerate the cases a feature or change will actually meet in production — empty, boundary, repeated, out-of-order, concurrent, hostile, and at scale — before they are discovered by users. Use when designing a feature, reviewing a spec, planning tests, or after a defect that "nobody thought of". Produces a ranked list of cases with what each would break.
---

# Edge Cases

Work out what will actually be thrown at this, systematically, instead of relying on whoever is
looking to remember the right category.

## What this returns

A ranked list: the case, what breaks if it is not handled, and how likely it is. It does not write
the code or the tests — deciding which cases deserve handling is the point, and that is a judgement
someone makes from this list.

## Work the dimensions deliberately

Memory produces the cases you have been burned by. Going through categories produces the ones you
have not. Take each and ask what it means *here*:

| Dimension | Ask |
|---|---|
| **Absent** | null, missing field, empty string, zero rows, never-set — all different from each other |
| **Boundary** | first, last, exactly at the limit, one over, negative, zero |
| **Size** | one, many, ten thousand, more than fits in memory |
| **Repeat** | called twice, retried, delivered twice, double-clicked — idempotent or doubled? |
| **Order** | second step first, stale update after fresh, callback before the record exists |
| **Concurrency** | two writers, read during write, the same user in two tabs |
| **Failure** | dependency times out, returns an error, returns malformed data, half-succeeds |
| **Time** | timezone, DST, clock skew, expiry exactly now, a month with 28 days |
| **Identity** | another tenant's data, a user without rights, a deleted account, a guest |
| **Encoding** | unicode, emoji, RTL text, very long strings, characters with meaning in your format |
| **Money & counting** | rounding, currency mismatch, negative, precision, off-by-one |
| **Hostile** | a user who wants a result they should not have, and gets there through a valid path |
| **Who is using it** | brand-new account with nothing in it, guest, suspended user, someone with ten years of data, an automated client hitting it in a loop |
| **Mid-flow** | first ever use, abandoned halfway, resumed after a crash, half-completed and retried, the same flow started twice |
| **Where it runs** | slow device, no scripting, a screen reader, a corporate proxy, a different locale and calendar, an offline moment |
| **Integrity over time** | orphaned references after a delete, duplicates from an old bug, a schema migration running while traffic continues, two encodings in one column |
| **The other side changed** | their API version moved, a field they always sent is now absent, a webhook replayed from last week, their outage |
| **Obligations** | a deletion request that must actually delete, retention that must expire, an action nobody logged, personal data reaching a log or an export |

Not every dimension applies. Say which do not and why — that is a decision, and it is checkable
later. Skipping silently is how a category gets missed twice.

Test the reason, too. A dimension ruled out by something that could change while the feature lives —
one tenant today, no retries today — is a case, not a skip: list it under Accept or Should handle
with the assumption it rests on. Otherwise the skip outlives its reason and nobody revisits it.

The two most-skipped are **mid-flow** and **obligations**. Mid-flow because designs are drawn as
complete journeys and users do not take them; obligations because they surface as a legal request
months later, against data nobody designed to be removable.

## Know when the list is finished

Before the last pass, cross the two or three highest-ranked dimensions with each other once —
Repeat × Failure is a retry after a half-success, Concurrency × Identity is two users racing on one
record. Walking dimensions one at a time never reaches these, and many real defects sit there.

Keep going until a full pass over the dimensions turns up nothing new, then do **one more pass**. A
round that produces nothing is weak evidence; two consecutive rounds is the point where the
remaining cases are not reachable by this method and the honest move is to stop and say so.

Stopping when the list "feels long enough" is what produces a list that is long in the two
dimensions you happen to think about.

## Rank by consequence, not by cleverness

| Rank | Means |
|---|---|
| **Must handle** | data loss, wrong money, a leak across tenants, or it happens weekly |
| **Should handle** | user-visible failure, plausible input |
| **Accept** | possible but tolerable — say what happens when it does |
| **Out of scope** | cannot happen here, and why it cannot |

`Accept` and `Out of scope` are as valuable as `Must`. A list where everything is critical is
unusable, and it gets ignored wholesale.

Be concrete about what breaks. "Might cause issues" is not a case; "two webhooks arriving 40ms apart
both pass the balance check, so points are granted twice" is.

## Where the real ones come from

Three sources beat imagination:

- **The system's own edges** — what the API accepts, what the schema allows, what the queue
  guarantees. The gap between what the type says and what the code assumes is where defects live.
- **Past defects** — what has already gone wrong here is the best predictor of what will.
- **The seams** — retries, queues, caches and background jobs are where duplicate, stale and
  out-of-order arrive. A synchronous function rarely produces them; a webhook always will.

## Output

```markdown
## Feature
<what is being examined>

## Must handle
- **<case>** — <what breaks, concretely> · <why it will happen>

## Should handle
- **<case>** — <what breaks>

## Accept
- **<case>** — <what happens when it does, and why that is tolerable>

## Out of scope
- **<case>** — <why it cannot happen here>

## Dimensions not applicable
- <dimension> — <why>
```
