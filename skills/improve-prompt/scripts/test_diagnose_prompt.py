#!/usr/bin/env python3
"""Tests for diagnose_prompt.py. Run: python3 test_diagnose_prompt.py

Standard library only — no pytest — so this runs on any machine that has the
skill installed, under any agent.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from diagnose_prompt import analyze  # noqa: E402

FAILURES: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"  ok    {label}")
    else:
        FAILURES.append(f"{label}: {detail}")
        print(f"  FAIL  {label}  {detail}")


def missing(result: dict) -> set[str]:
    return {m["block"] for m in result["missing"]}


def main() -> int:
    print("bare prompt is missing nearly everything")
    r = analyze("Make the API faster.")
    check("no objective", "objective" in missing(r))
    check("no output contract", "output_contract" in missing(r))
    check("no verification", "verification" in missing(r))
    check("light intensity", r["intensity"] == "light", r["intensity"])
    check("flagged as a floor, not a verdict", r["intensity_is_floor"])

    print("\nintensity does not rise just because blocks are missing")
    bare = analyze("Fix it.")
    check("still light", bare["intensity"] == "light", bare["intensity"])

    print("\na measurable objective is detected")
    r = analyze("Cut p95 latency on GET /orders below 300ms.")
    check("objective present", "objective" not in missing(r))

    print("\nfile paths count as context")
    r = analyze("Update src/orders/handler.py to validate the payload.")
    check("context present", "context" not in missing(r))

    print("\nscope limits count as a stop condition")
    r = analyze("Fix the failing test. Do not refactor adjacent code.")
    check("stop present", "stop_condition" not in missing(r))

    print("\nrisk words force deep intensity even when short")
    r = analyze("Migrate the production schema.")
    check("deep", r["intensity"] == "deep", r["intensity"])
    check("risk signals reported", bool(r["risk_signals"]), str(r["risk_signals"]))

    print("\na fully specified prompt reports nothing missing")
    r = analyze(
        "Goal: cut p95 latency on GET /orders below 300ms. "
        "Read src/orders/handler.py and the existing load test first. "
        "Keep the change minimal; do not refactor adjacent code. "
        "Return a diff plus 3-6 bullets. "
        "Verify with the load test and paste the result. "
        "Stop when p95 is under target, and ask before changing the schema."
    )
    check("nothing missing", not missing(r), str(sorted(missing(r))))

    print("\nlong prompts are at least standard")
    r = analyze("Please review this. " * 20)
    check("not light", r["intensity"] in {"standard", "deep"}, r["intensity"])

    print()
    if FAILURES:
        print(f"{len(FAILURES)} failure(s)")
        return 1
    print("all passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
