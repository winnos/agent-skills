#!/usr/bin/env python3
"""Tests for order_items.py. Run: python3 test_order_items.py

Standard library only — no pytest — so this runs anywhere the skill is installed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from order_items import GraphError, analyze, load  # noqa: E402

FAILURES: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"  ok    {label}")
    else:
        FAILURES.append(label)
        print(f"  FAIL  {label}  {detail}")


def run(items: list[dict]) -> dict:
    return analyze(load(json.dumps(items)))


def main() -> int:
    print("a chain layers in order")
    r = run([
        {"id": "c", "needs": ["b"]},
        {"id": "b", "needs": ["a"]},
        {"id": "a"},
    ])
    check("ok", r["ok"])
    check("three layers", r["layers"] == [["a"], ["b"], ["c"]], str(r["layers"]))

    print("\nindependent items share a layer")
    r = run([{"id": "a"}, {"id": "b"}, {"id": "c"}])
    check("one layer of three", len(r["layers"]) == 1 and len(r["layers"][0]) == 3, str(r["layers"]))

    print("\nwithin a layer, the biggest unknown goes first")
    r = run([
        {"id": "low", "uncertainty": 1, "priority": 9},
        {"id": "unknown", "uncertainty": 8, "priority": 1},
    ])
    check("uncertainty wins over priority", r["layers"][0][0] == "unknown", str(r["layers"]))

    print("\nactive damage is not buried behind a mildly-unknown chore")
    r = run([
        {"id": "stop-bleeding", "risk": 9, "uncertainty": 1},
        {"id": "small-chore", "risk": 4, "uncertainty": 2},
    ])
    check("mitigation first", r["layers"][0][0] == "stop-bleeding", str(r["layers"]))

    print("\nsame-layer ordering is not reported as an inversion")
    r = run([
        {"id": "a", "priority": 1, "risk": 9},
        {"id": "b", "priority": 9},
    ])
    check("a first on risk", r["layers"][0][0] == "a", str(r["layers"]))
    check("no inversion claimed", r["inversions"] == [], str(r["inversions"]))

    print("\na cycle is reported, not resolved")
    r = run([
        {"id": "schema", "needs": ["api"]},
        {"id": "api", "needs": ["schema"]},
    ])
    check("not ok", not r["ok"])
    check("cycle reported", bool(r["cycles"]), str(r["cycles"]))
    check("no layers invented", r["layers"] == [], str(r["layers"]))

    print("\na self-dependency is a cycle too")
    r = run([{"id": "a", "needs": ["a"]}])
    check("not ok", not r["ok"])

    print("\nprerequisite naming an absent item is flagged, not fatal")
    r = run([{"id": "a", "needs": ["ghost"]}])
    check("ok", r["ok"])
    check("dangling reported", r["dangling"] == ["ghost"], str(r["dangling"]))

    print("\ninversion is detected with the blocking prerequisite")
    r = run([
        {"id": "groundwork", "priority": 1},
        {"id": "important", "priority": 9, "needs": ["groundwork"]},
    ])
    check("one inversion", len(r["inversions"]) == 1, str(r["inversions"]))
    check("names the blocker",
          r["inversions"][0]["blocked_on"] == ["groundwork"], str(r["inversions"]))

    print("\nno inversion when priority already matches order")
    r = run([
        {"id": "first", "priority": 9},
        {"id": "second", "priority": 1, "needs": ["first"]},
    ])
    check("none", r["inversions"] == [], str(r["inversions"]))

    print("\nordering is deterministic across runs")
    items = [{"id": x, "priority": 1} for x in ("d", "a", "c", "b")]
    check("stable", run(items)["layers"] == run(items)["layers"])

    print("\nmalformed input is rejected")
    for bad, why in [
        ('{"id": "a"}', "not a list"),
        ('[{"nope": 1}]', "no id"),
        ('[{"id": "a"}, {"id": "a"}]', "duplicate id"),
    ]:
        try:
            analyze(load(bad))
            check(f"rejects {why}", False, "no error raised")
        except GraphError:
            check(f"rejects {why}", True)

    print()
    if FAILURES:
        print(f"{len(FAILURES)} failure(s)")
        return 1
    print("all passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
