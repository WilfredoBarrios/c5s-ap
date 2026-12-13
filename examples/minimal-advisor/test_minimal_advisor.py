"""Tests of the minimal advisor: its card examples are verified, and it passes the C5S-AP contract test (Core).

    python examples/minimal-advisor/test_minimal_advisor.py

Standard library only. License: MIT.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent / "contract-test")]

import advisor                                                  # noqa: E402
from c5s_ap_contract import Contract, inprocess_runner, subprocess_runner   # noqa: E402

ITEMS = list(advisor.CARDS)


def check_examples():
    """Every card example gives, with the real conversion, the result the card promises."""
    problems = []
    for item, card in advisor.CARDS.items():
        got = advisor.convert(card["example"]["draft"])
        if got != card["example"]["result_excerpt"]:
            problems.append(f"card {item}: example gives {got}, the card says {card['example']['result_excerpt']}")
    return problems


def main():
    failed = 0
    problems = check_examples()
    print(f"card examples: {'OK' if not problems else problems}")
    failed += bool(problems)
    for name, runner in (("separate process (real bytes)", subprocess_runner([sys.executable, str(HERE / "advisor.py")])),
                         ("same process (no network, no stdin)", inprocess_runner(advisor.main))):
        report = Contract(runner, timing_runs=10).run_all(items=ITEMS)
        print(f"contract test, {name}: {report['cases']} calls, {len(report['problems'])} problems, "
              f"{len(report['warnings'])} warnings, max {report['max_bytes']} bytes, p95 {report['p95_ms']}")
        for line in report["problems"] + report["warnings"]:
            print("   ", line)
        failed += bool(report["problems"])
    print("RESULT:", "PASS" if not failed else "FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
