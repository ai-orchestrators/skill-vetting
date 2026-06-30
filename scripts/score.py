#!/usr/bin/env python3
"""Deterministic scorer for skill-vetting.

The agent provides 0-5 judgement scores; this script does the arithmetic and
gate enforcement so a skill can't pass on vibes. Usage:

    python3 score.py '<json>'

See reference.md for the schema. `overlap` is optional.
"""
import json
import sys

WEIGHTS = {
    # existence (25)
    "problem_clarity": 1, "frequency": 1, "distinctiveness": 2, "reusability": 1,
    # fitness (50)
    "outcome_improvement": 3, "process_correctness": 2, "style_fit": 1,
    "reliability": 2, "efficiency": 2,
    # stack-value (25)
    "complexity_cost": 2, "operational_fit": 1, "needle_movement": 2,
    "replacement_value": 1,
}

GROUPS = {
    "Existence (25)": ["problem_clarity", "frequency", "distinctiveness", "reusability"],
    "Fitness (50)": ["outcome_improvement", "process_correctness", "style_fit",
                     "reliability", "efficiency"],
    "Stack-value (25)": ["complexity_cost", "operational_fit", "needle_movement",
                         "replacement_value"],
}

HARD_GATES = {
    "distinctiveness": 3,
    "outcome_improvement": 3,
    "reliability": 3,
    "complexity_cost": 2,
}


def band(final):
    if final >= 80:
        return "ADOPT"
    if final >= 65:
        return "PILOT (project/team scoped)"
    if final >= 50:
        return "MERGE / EDIT EXISTING"
    return "BIN"


def overlap_band(risk):
    if risk < 2.0:
        return "low — keep separate"
    if risk < 3.5:
        return "medium — tighten or merge weaker"
    return "HIGH — merge or retire, do not add"


def main():
    if len(sys.argv) != 2:
        print("usage: python3 score.py '<json>'")
        sys.exit(1)
    try:
        s = json.loads(sys.argv[1])
    except json.JSONDecodeError as e:
        print(f"bad json: {e}")
        sys.exit(1)

    missing = [k for k in WEIGHTS if k not in s]
    if missing:
        print(f"missing scores: {', '.join(missing)}")
        sys.exit(1)

    print("=== skill-vetting score ===\n")

    # overlap first (optional)
    ov = s.get("overlap")
    if ov:
        risk = (0.35 * ov.get("trigger", 0) + 0.25 * ov.get("instruction", 0)
                + 0.25 * ov.get("output", 0) + 0.15 * ov.get("tool", 0))
        print(f"Overlap risk: {risk:.2f}  ->  {overlap_band(risk)}")
        if risk >= 3.5:
            print("\nVERDICT: MERGE_OR_RETIRE (overlap too high to add a duplicate)")
            return
        print()

    weighted = 0
    for group, keys in GROUPS.items():
        sub = 0
        for k in keys:
            pts = s[k] * WEIGHTS[k]
            sub += pts
        weighted += sub
        print(f"{group}: {sub} pts")
        for k in keys:
            print(f"    {k:22} {s[k]}/5 x{WEIGHTS[k]} = {s[k]*WEIGHTS[k]}")
    print(f"\nWeighted score: {weighted}/100")

    # hard gates
    failed = [f"{k} {s[k]}/5 (need >= {th})" for k, th in HARD_GATES.items() if s[k] < th]
    if failed:
        print("\nHARD GATE FAIL: " + "; ".join(failed))
        print("VERDICT: REJECT_OR_REWORK (a hard gate failed, total score is moot)")
        return
    print("\nHard gates: all pass")

    penalty = (0.4 * s.get("activation_ambiguity", 0)
               + 0.3 * s.get("maintenance_burden", 0)
               + 0.3 * s.get("context_load", 0))
    final = weighted - 2 * penalty
    print(f"Complexity penalty: {penalty:.2f}  ->  -{2*penalty:.2f}")
    print(f"\nFINAL SCORE: {final:.1f}/100  ->  {band(final)}")


if __name__ == "__main__":
    main()
