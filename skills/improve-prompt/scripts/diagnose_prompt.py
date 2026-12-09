#!/usr/bin/env python3
"""Report which of the seven prompt blocks a raw prompt is missing.

    diagnose_prompt.py --text "make the api faster"
    diagnose_prompt.py --file prompt.txt
    diagnose_prompt.py --file prompt.txt --json

Why a script rather than judgement: "which blocks are absent" is a mechanical
question, and doing it by eye drifts — the same prompt gets a different verdict
depending on what the reader is primed for. Deciding *whether an absent block
matters* is not mechanical, and stays with the agent.

Standard library only, so it runs wherever python3 does, on any agent.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

# Each block: (name, why it matters, patterns that signal it is already present).
#
# The patterns are deliberately generous. A false "present" costs little — the
# agent reads the prompt anyway and can overrule. A false "missing" is the
# expensive one: it invites adding a block the prompt already had, which is how
# an upgrade turns into ceremony.
BLOCKS: list[tuple[str, str, list[str]]] = [
    (
        "objective",
        "no observable definition of success",
        [
            r"\bso that\b", r"\bin order to\b", r"\bgoal\b", r"\bsuccess\b",
            r"\bacceptance\b", r"\bmust (?:be|have|return|support)\b",
            r"\bunder \d", r"\bbelow \d", r"\bat least \d", r"\bwithin \d",
            r"\d+\s*(?:ms|s|sec|second|minute|%|percent|mb|gb|req/s|rps)\b",
            r"\bp\d{2}\b",
        ],
    ),
    (
        "context",
        "the agent would have to guess at files, versions or data",
        [
            r"[\w./-]+\.(?:py|js|ts|tsx|jsx|go|rs|java|rb|php|sh|md|json|ya?ml|toml|sql|css|html)\b",
            r"\b(?:src|lib|app|pkg|internal|packages|components|tests?)/",
            r"https?://", r"\brepo\b", r"\bcodebase\b", r"\bversion\b",
            r"\bschema\b", r"\bexisting\b", r"`[^`]+`",
        ],
    ),
    (
        "work_style",
        "depth is undecided — broad survey or deep dive",
        [
            r"\bbriefly\b", r"\bin depth\b", r"\bdeep(?:ly)?\b", r"\bthorough\b",
            r"\bquick(?:ly)?\b", r"\bhigh[- ]level\b", r"\bdetailed\b",
            r"\bdo not refactor\b", r"\bminimal\b", r"\bsmallest\b",
        ],
    ),
    (
        "tool_rules",
        "correctness depends on actually reading or running something",
        [
            r"\bread\b", r"\binspect\b", r"\brun\b", r"\bexecute\b", r"\bfetch\b",
            r"\bsearch\b", r"\bbrowse\b", r"\breproduce\b", r"\bmeasure\b",
            r"\bprofile\b", r"\bcheck the\b", r"\blook at\b",
        ],
    ),
    (
        "output_contract",
        "the shape of the answer is unspecified",
        [
            r"\breturn\b", r"\boutput\b", r"\bformat\b", r"\bjson\b", r"\byaml\b",
            r"\bmarkdown\b", r"\btable\b", r"\bbullet", r"\bsection",
            r"\bwrite (?:it |them |the )?to\b", r"\bunder \d+ words\b",
            r"\b\d+\s*[-–]\s*\d+\s+(?:bullets?|lines?|paragraphs?|items?)\b",
            r"\bone (?:paragraph|line|sentence)\b", r"\bdiff\b", r"\bpatch\b",
        ],
    ),
    (
        "verification",
        "a wrong answer would look right",
        [
            r"\btest\b", r"\bverify\b", r"\bvalidate\b", r"\bconfirm\b",
            r"\bprove\b", r"\bevidence\b", r"\bcite\b", r"\bsource\b",
            r"\bmake sure\b", r"\bdouble[- ]check\b", r"\bbenchmark\b",
        ],
    ),
    (
        "stop_condition",
        "the task could expand indefinitely",
        [
            r"\bstop\b", r"\bdone when\b", r"\buntil\b", r"\bthen stop\b",
            r"\bdo not\b", r"\bdon't\b", r"\bonly\b", r"\bavoid\b",
            r"\bout of scope\b", r"\bask (?:me |first|before)\b", r"\bnothing else\b",
        ],
    ),
]

# A prompt that is long, or that touches irreversible things, earns more scaffolding.
RISK_PATTERNS = [
    r"\bmigrat", r"\bdelete\b", r"\bdrop\b", r"\bproduction\b", r"\bprod\b",
    r"\bdeploy\b", r"\brefactor\b", r"\barchitect", r"\bschema\b", r"\bsecurity\b",
    r"\bauth", r"\bpayment", r"\bbilling\b", r"\brewrite\b", r"\bupgrade\b",
]


def present(text: str, patterns: list[str]) -> bool:
    return any(re.search(p, text, re.I) for p in patterns)


def analyze(raw: str) -> dict:
    text = raw.strip()
    words = len(text.split())
    found, missing = [], []
    for name, why, patterns in BLOCKS:
        (found if present(text, patterns) else missing).append({"block": name, "why": why})

    risk_hits = sorted({m.group(0).lower() for p in RISK_PATTERNS
                        for m in re.finditer(p, text, re.I)})

    # Intensity tracks the cost of being wrong, which is a property of the TASK.
    #
    # Deliberately not a function of how many blocks are missing: a short prompt is
    # missing most blocks by construction, so scoring it that way would push every
    # brief request to `standard` and leave `light` unreachable — the tier that
    # exists to stop this skill piling ceremony onto a rename.
    if risk_hits or words > 120:
        intensity = "deep"
    elif words > 25:
        intensity = "standard"
    else:
        intensity = "light"

    # Four words cannot say whether the work behind them is a rename or a migration.
    # Say that out loud instead of dressing a guess up as a verdict.
    undecidable = words < 12 and not risk_hits and len(missing) >= 4

    return {
        "words": words,
        "intensity": intensity,
        "intensity_is_floor": undecidable,
        "risk_signals": risk_hits,
        "present": [b["block"] for b in found],
        "missing": missing,
    }


def render(r: dict) -> str:
    out = [
        f"words: {r['words']}    suggested intensity: {r['intensity']}"
        + ("  (floor only)" if r["intensity_is_floor"] else ""),
    ]
    if r["intensity_is_floor"]:
        out.append("too little text to judge the task's cost — treat the level as a floor and")
        out.append("decide from what the work actually touches, not from prompt length.")
    if r["risk_signals"]:
        out.append("risk signals: " + ", ".join(r["risk_signals"]))
    out.append("")
    out.append("present: " + (", ".join(r["present"]) if r["present"] else "(none)"))
    out.append("")
    if r["missing"]:
        out.append("missing:")
        for m in r["missing"]:
            out.append(f"  - {m['block']:<16} {m['why']}")
    else:
        out.append("missing: (none) — the prompt already carries all seven blocks")
    out.append("")
    out.append("Heuristic only. A block the checker calls missing may be present in wording it")
    out.append("cannot match, and a missing block whose absence changes nothing stays out.")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="the raw prompt")
    src.add_argument("--file", help="file holding the raw prompt ('-' for stdin)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    if args.text is not None:
        raw = args.text
    elif args.file == "-":
        raw = sys.stdin.read()
    else:
        try:
            with open(args.file, encoding="utf-8") as fh:
                raw = fh.read()
        except OSError as exc:
            print(f"cannot read {args.file}: {exc}", file=sys.stderr)
            return 1

    if not raw.strip():
        print("empty prompt — nothing to diagnose", file=sys.stderr)
        return 1

    result = analyze(raw)
    print(json.dumps(result, indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
