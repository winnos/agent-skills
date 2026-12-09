---
name: order-work
description: Turn a flat list of work into an order that can actually be executed, when priority conflicts with prerequisites — separate what must happen first from what matters most, detect circular dependencies, and explain why a lower-priority item is scheduled ahead of a higher-priority one. Use for a backlog, incident follow-ups, a migration, or any set of tasks where "do the important one first" would block on something unbuilt.
---

# Execution Order

Take a set of work items and produce an order someone can start on Monday. The problem this solves
is a specific one: **priority and prerequisite disagree**, and sorting by priority alone produces a
plan whose first item cannot begin.

This does not write a plan document, create tracker entries, or estimate dates. It answers *in what
order, and why*.

## Keep four fields apart

Collapsing any two of these is what produces unexecutable orders. Never use one as a proxy for
another.

| Field | Question | Not the same as |
|---|---|---|
| **Priority** | how much does this matter? | when it can start |
| **Prerequisite** | what must be true before this can begin? | what is convenient to do first |
| **Risk** | what does it cost if this is wrong or late? | how hard it is |
| **Uncertainty** | how much do we not know yet? | risk — a cheap unknown is not a risk |

The most common collapse is priority into order. The second most common is uncertainty into risk,
which hides the cheapest move available: a small investigation that removes a large unknown.

## Flow

1. **List the items.** Name each one in the user's words. Do not invent work not asked for.
2. **Mark prerequisites, not preferences.** "A before B" only when B genuinely cannot start —
   not because it reads better. Preference belongs in priority.
3. **Check the graph mechanically:**
   ```bash
   python3 scripts/order_items.py --file items.json
   python3 scripts/order_items.py --file items.json --json
   ```
   It reports cycles, unreachable prerequisites, and the dependency layers. Format in
   `references/worked-example.md`.
4. **Order within each layer by risk reduction**, then by priority. Items in the same layer have no
   dependency between them, so this is a free choice — spend it on removing the largest unknown.
5. **Explain every inversion.** Wherever a lower-priority item precedes a higher-priority one, say
   which prerequisite forced it. An unexplained inversion reads as a mistake and gets "corrected"
   by the next person.
6. **Record absorbed work.** When ordering reveals that item X is already covered by item Y, do not
   delete X — mark it absorbed into Y. The person who asked for X will look for it.

## Cycles are a modelling error, not a scheduling one

The script fails on a cycle rather than picking an arbitrary entry point. A cycle means one of the
edges is a preference wearing a prerequisite's clothes, or an item is really two items.

Break it by splitting, not by deleting an edge:

> "Schema needs the API contract, API contract needs the schema" is almost always
> *schema-skeleton → API contract → schema-constraints*.

Say which edge you broke and how. Silently dropping one is how a plan acquires a step that cannot
actually run.

## Horizons

Group the final order into three, and keep them honest:

| Horizon | Contains |
|---|---|
| **Now** | nothing blocks it, and it either stops bleeding or removes a blocking unknown |
| **Next** | unblocked by finishing Now, and worth doing once the ground is stable |
| **Later** | genuinely deferrable — say what would promote it |

A `Later` item with no promotion condition is a deletion pretending to be a schedule. Either give
it a trigger or drop it and say so.

## Mitigation before repair

When something is actively broken, a cheap reversible mitigation outranks the durable fix even at
lower priority — it buys the time the real repair needs. Say plainly that it is temporary and what
retires it, or the mitigation becomes the architecture.

## Output

```markdown
## Order
1. <item> — <why here: prerequisite satisfied / unknown removed / bleeding stopped>
2. ...

## Inversions
- <low-priority item> before <high-priority item> — blocked on <prerequisite>

## Absorbed
- <item> → covered by <item>, because <reason>

## Cycles broken
- <A ↔ B> split into <A1 → B → A2>

## Assumptions
- <prerequisite taken on trust, and how to check it>
```

If the input has no conflict between priority and prerequisites, say so and return the priority
order unchanged. Manufacturing a dependency graph for a list that did not need one is the failure
mode of this skill.
