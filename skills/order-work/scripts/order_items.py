#!/usr/bin/env python3
"""Layer work items by dependency, and refuse to guess when the graph is broken.

    order_items.py --file items.json
    order_items.py --file - --json          # read from stdin

Input is a JSON list. `id` is the only required field:

    [
      {"id": "api-contract", "priority": 2, "risk": 3, "uncertainty": 4,
       "needs": ["schema-skeleton"], "note": "blocks both clients"},
      {"id": "schema-skeleton", "priority": 3}
    ]

`priority`, `risk`, `uncertainty`: higher means more. Missing means 0.

What this decides and what it does not: layering is mechanical and easy to get
wrong by hand, so it lives here. Whether an edge is a real prerequisite or just a
preference is a judgement call and stays with the agent — this script only reports
the consequences of the edges it was given.

Standard library only, so it runs wherever python3 does, on any agent.
"""

from __future__ import annotations

import argparse
import json
import sys


class GraphError(Exception):
    """The graph cannot be ordered as given."""


def load(raw: str) -> list[dict]:
    data = json.loads(raw)
    if not isinstance(data, list):
        raise GraphError("input must be a JSON list of items")
    items = []
    seen = set()
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise GraphError(f"item {i} is not an object")
        ident = entry.get("id")
        if not ident or not isinstance(ident, str):
            raise GraphError(f"item {i} has no string 'id'")
        if ident in seen:
            raise GraphError(f"duplicate id: {ident}")
        seen.add(ident)
        items.append({
            "id": ident,
            "priority": entry.get("priority", 0),
            "risk": entry.get("risk", 0),
            "uncertainty": entry.get("uncertainty", 0),
            "needs": list(entry.get("needs", [])),
            "note": entry.get("note", ""),
        })
    return items


def find_cycles(items: list[dict]) -> list[list[str]]:
    """Return dependency cycles as id paths. Empty when the graph is acyclic."""
    needs = {i["id"]: [n for n in i["needs"] if n in {x["id"] for x in items}] for i in items}
    cycles: list[list[str]] = []
    WHITE, GREY, BLACK = 0, 1, 2
    color = {i["id"]: WHITE for i in items}
    stack: list[str] = []

    def walk(node: str) -> None:
        color[node] = GREY
        stack.append(node)
        for nxt in needs[node]:
            if color[nxt] == GREY:
                # Report the loop itself, not the path that led into it.
                cycles.append(stack[stack.index(nxt):] + [nxt])
            elif color[nxt] == WHITE:
                walk(nxt)
        stack.pop()
        color[node] = BLACK

    for i in items:
        if color[i["id"]] == WHITE:
            walk(i["id"])
    return cycles


def layer(items: list[dict]) -> list[list[dict]]:
    """Kahn layering: layer 0 has no prerequisites, layer N needs only layers < N."""
    by_id = {i["id"]: i for i in items}
    remaining = dict(by_id)
    resolved: set[str] = set()
    layers: list[list[dict]] = []

    while remaining:
        ready = [
            i for i in remaining.values()
            if all(n in resolved or n not in by_id for n in i["needs"])
        ]
        if not ready:
            raise GraphError("cannot layer: a cycle remains after cycle detection")
        # Within a layer nothing constrains the choice, so spend it on reducing risk.
        #
        # Risk and uncertainty are summed rather than ranked one above the other,
        # because both are risk reduction by different routes: a cheap reversible
        # mitigation stops damage now, a small investigation stops every later
        # decision being a guess. Ranking uncertainty first would push a
        # stop-the-bleeding item behind a low-stakes chore that merely happens to
        # be slightly less understood — which contradicts mitigation-before-repair.
        # Priority breaks the remaining ties, then id, so a given input always
        # produces the same output.
        ready.sort(key=lambda i: (-(i["risk"] + i["uncertainty"]), -i["priority"], i["id"]))
        layers.append(ready)
        for i in ready:
            resolved.add(i["id"])
            del remaining[i["id"]]
    return layers


def inversions(layers: list[list[dict]]) -> list[dict]:
    """Lower-priority work forced ahead of higher-priority work by a prerequisite.

    Only pairs in *different layers* count. Two items in the same layer have no
    dependency between them, so their relative order is a free choice this script
    made on risk grounds — calling that an inversion buries the handful of real
    ones, which are the whole point of the report.
    """
    depth = {i["id"]: n for n, lyr in enumerate(layers) for i in lyr}
    ids = set(depth)
    flat = [i for lyr in layers for i in lyr]
    out = []
    for early in flat:
        for late in flat:
            if depth[early["id"]] >= depth[late["id"]]:
                continue
            if early["priority"] >= late["priority"]:
                continue
            out.append({
                "earlier": early["id"], "earlier_priority": early["priority"],
                "later": late["id"], "later_priority": late["priority"],
                "blocked_on": [n for n in late["needs"] if n in ids],
            })
    return out


def analyze(items: list[dict]) -> dict:
    dangling = sorted({
        n for i in items for n in i["needs"] if n not in {x["id"] for x in items}
    })
    cycles = find_cycles(items)
    if cycles:
        return {"ok": False, "cycles": cycles, "dangling": dangling, "layers": [], "inversions": []}
    layers = layer(items)
    return {
        "ok": True,
        "cycles": [],
        "dangling": dangling,
        "layers": [[i["id"] for i in lyr] for lyr in layers],
        "inversions": inversions(layers),
        "detail": {i["id"]: i for lyr in layers for i in lyr},
    }


def render(r: dict) -> str:
    out: list[str] = []
    if r["dangling"]:
        out.append("UNKNOWN PREREQUISITES — named as 'needs' but not present as items:")
        for d in r["dangling"]:
            out.append(f"  - {d}")
        out.append("  Either add them as items, or they are assumptions: say so and check them.")
        out.append("")

    if not r["ok"]:
        out.append("CYCLE — cannot order this graph.")
        for c in r["cycles"]:
            out.append("  " + " -> ".join(c))
        out.append("")
        out.append("A cycle is a modelling error, not a scheduling one. One edge is a preference")
        out.append("wearing a prerequisite's clothes, or one item is really two. Split it, and say")
        out.append("which edge you broke.")
        return "\n".join(out)

    out.append("LAYERS — nothing in a layer depends on anything else in it")
    for n, lyr in enumerate(r["layers"]):
        out.append(f"  {n}: " + ", ".join(lyr))
    out.append("")
    if r["inversions"]:
        out.append("INVERSIONS — lower priority scheduled first; each needs an explanation")
        seen = set()
        for inv in r["inversions"]:
            key = (inv["earlier"], inv["later"])
            if key in seen:
                continue
            seen.add(key)
            blocked = ", ".join(inv["blocked_on"]) or "(no prerequisite — check the priorities)"
            out.append(f"  {inv['earlier']} (p{inv['earlier_priority']}) before "
                       f"{inv['later']} (p{inv['later_priority']}) — blocked on: {blocked}")
    else:
        out.append("INVERSIONS — none; priority order is already executable")
        out.append("  This list did not need a dependency graph. Say so rather than building one.")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", required=True, help="JSON file of items ('-' for stdin)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    try:
        raw = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    except OSError as exc:
        print(f"cannot read {args.file}: {exc}", file=sys.stderr)
        return 1

    try:
        result = analyze(load(raw))
    except (GraphError, json.JSONDecodeError) as exc:
        print(f"bad input: {exc}", file=sys.stderr)
        return 2

    if args.json:
        result.pop("detail", None)
        print(json.dumps(result, indent=2))
    else:
        print(render(result))
    # A cycle is a real failure: exit non-zero so a caller cannot mistake it for an order.
    return 0 if result["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
