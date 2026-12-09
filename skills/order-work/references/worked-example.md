# Worked example and input format

## Input format

A JSON list. `id` is the only required field.

```json
[
  {"id": "hotfix-retry",      "priority": 4, "risk": 9, "uncertainty": 1,
   "note": "stops duplicate charges today"},
  {"id": "find-debug",   "priority": 6, "risk": 7, "uncertainty": 9},
  {"id": "idempotency-keys",  "priority": 9, "risk": 8, "uncertainty": 3,
   "needs": ["find-debug", "schema-column"]},
  {"id": "schema-column",     "priority": 2, "risk": 4, "uncertainty": 2},
  {"id": "remove-hotfix",     "priority": 3, "risk": 2, "uncertainty": 1,
   "needs": ["idempotency-keys"]}
]
```

| Field | Meaning | Missing means |
|---|---|---|
| `id` | short stable name | required |
| `priority` | how much it matters, higher = more | 0 |
| `risk` | cost of being wrong or late | 0 |
| `uncertainty` | how much is still unknown | 0 |
| `needs` | ids that must finish first — **prerequisites, not preferences** | none |
| `note` | free text carried for the human | "" |

`needs` is the field people get wrong. "I would rather do A first" is priority. `needs` means B
**cannot start** until A is done.

## Running it

```bash
python3 scripts/order_items.py --file items.json
```

```text
LAYERS — nothing in a layer depends on anything else in it
  0: find-debug, hotfix-retry, schema-column
  1: idempotency-keys
  2: remove-hotfix

INVERSIONS — lower priority scheduled first; each needs an explanation
  find-debug (p6) before idempotency-keys (p9) — blocked on: find-debug, schema-column
  hotfix-retry (p4) before idempotency-keys (p9) — blocked on: find-debug, schema-column
  schema-column (p2) before idempotency-keys (p9) — blocked on: find-debug, schema-column
  schema-column (p2) before remove-hotfix (p3) — blocked on: idempotency-keys
```

The highest-priority item in the whole set, `idempotency-keys` at p9, cannot go first — it needs two
things that do not exist yet.

**How layer 0 is ordered.** Risk and uncertainty are summed, and the total decides:
`find-debug` 7+9=16, `hotfix-retry` 9+1=10, `schema-column` 4+2=6. Both fields are risk
reduction by different routes — a cheap mitigation stops damage now, a small investigation stops
every later decision being a guess — so neither outranks the other by rule. Ranking uncertainty
first would push a stop-the-bleeding item behind a low-stakes chore that merely happens to be
slightly less understood.

If the two fields are not on the same scale for your list, say so and reorder within the layer by
hand; the layering is what the script guarantees, the intra-layer order is a default.

**Only cross-layer pairs count as inversions.** `find-debug` running before `hotfix-retry` is
not reported, because nothing forced it — they share a layer, so their order was a free choice made
on risk grounds, not a dependency overriding priority.

## Turning that into the answer

```markdown
## Order
1. find-debug — largest unknown; every later choice depends on what it finds
2. hotfix-retry — stops the bleeding now, cheap and reversible; temporary, retired by step 5
3. schema-column — prerequisite for the durable fix, small and independent
4. idempotency-keys — the actual repair; needs 1 and 3
5. remove-hotfix — retires the mitigation once 4 ships

## Inversions
- hotfix-retry (p4) and schema-column (p2) precede idempotency-keys (p9): the p9 item is blocked
  on find-debug and schema-column, so it cannot start first regardless of priority.

## Assumptions
- schema-column can ship without a backfill. If existing rows need one, it grows and moves later.
```

Note what the write-up adds that the script cannot: *why* `hotfix-retry` is worth doing at p4
(reversible, stops active damage), that it is temporary, and what retires it. The script orders;
the explanation is the deliverable.

## Cycles

```json
[{"id": "schema", "needs": ["api"]}, {"id": "api", "needs": ["schema"]}]
```

```text
CYCLE — cannot order this graph.
  schema -> api -> schema
```

Exit code 3, no order produced. Fix by splitting the item, not by deleting an edge:

```json
[
  {"id": "schema-skeleton"},
  {"id": "api-contract",      "needs": ["schema-skeleton"]},
  {"id": "schema-constraints","needs": ["api-contract"]}
]
```

Then say so: *"schema ↔ api was circular; split schema into skeleton and constraints, with the API
contract between them."* A reader who sees only the fixed graph cannot tell whether the cycle was
resolved or ignored.

## Unknown prerequisites

A `needs` entry with no matching item is reported and does not stop the run:

```text
UNKNOWN PREREQUISITES — named as 'needs' but not present as items:
  - vendor-approval
```

That is usually right — some prerequisites are outside the list, like waiting on another team. Move
it into the Assumptions section with a way to check it. Do not silently drop it: an external
dependency nobody wrote down is the classic reason an executable-looking order stalls in week two.

## When the graph is unnecessary

```text
INVERSIONS — none; priority order is already executable
  This list did not need a dependency graph. Say so rather than building one.
```

Return the priority order and say it needed no reordering. Presenting a graph for a list that had no
conflict is ceremony, and it teaches the reader to distrust the next graph that mattered.
