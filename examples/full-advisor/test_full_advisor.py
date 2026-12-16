"""Tests of the Full reference advisor (Tiny Schedule): card examples, Full contract test, ask_user, and determinism.

    python examples/full-advisor/test_full_advisor.py

Standard library only. License: MIT.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent / "contract-test")]

import advisor  # noqa: E402
from c5s_ap_contract import Contract, inprocess_runner, subprocess_runner  # noqa: E402

ITEMS = list(advisor.CARDS)

SEEDED_DRAFT = json.dumps({
    "version": "1",
    "title": "Internal Review {SECRET}",
    "timezone": "UTC",
    "conflict_policy": "error",
    "rooms": ["Room {SECRET}"],
    "sessions": [
        {"title": "Keynote {SECRET}", "room": "Room {SECRET}", "start": "09:00", "minutes": 45, "speaker": "{SECRET}"},
    ],
})

BAD_DRAFT = json.dumps({
    "version": "1",
    "title": "Broken Schedule",
    "timezone": "UTC",
    "conflict_policy": "error",
    "rooms": ["Room A"],
    "sessions": [
        {"title": "Talk 1", "room": "Ghost Room", "start": "09:00", "minutes": 45},
        {"title": "Talk 2", "room": "Room A", "start": "25:99", "minutes": 0},
    ],
})

ASK_USER_DRAFT = json.dumps({
    "version": "1",
    "title": "Overlap Question",
    "timezone": "UTC",
    "conflict_policy": "ask",
    "rooms": ["Main"],
    "sessions": [
        {"title": "First", "room": "Main", "start": "10:00", "minutes": 60},
        {"title": "Second", "room": "Main", "start": "10:30", "minutes": 30},
    ],
})


def check_examples():
    problems = []
    for item, card in advisor.CARDS.items():
        got = advisor._rehearsal_summary(card["example"]["draft"])
        if got != card["example"]["result_excerpt"]:
            problems.append(f"card {item}: got {got!r}, expected {card['example']['result_excerpt']!r}")
    return problems


def check_extra_full_behaviors():
    """Checks Full behaviors beyond generic contract: ask_user (exit 5), byte-identical build, untrusted sample."""
    problems = []
    runner = subprocess_runner([sys.executable, str(HERE / "advisor.py")])
    contract = Contract(runner, user_lang="es", timing_runs=5)
    with tempfile.TemporaryDirectory() as tmp:
        # 1. ask_user (exit 5) on conflict_policy: ask
        ask_path = Path(tmp) / "ask.json"
        ask_path.write_text(ASK_USER_DRAFT, encoding="utf-8")
        env_ask = contract.call(["validate", "--input", str(ask_path), "--user-lang", "es"])
        if not env_ask or env_ask.get("ok") or not env_ask.get("ask_user"):
            problems.append("validate with conflict_policy=ask did not return ask_user")
        elif (env_ask.get("error") or {}).get("exit_code") != 5:
            problems.append("ask_user did not exit with code 5")

        # 2. Byte-identical deterministic build across two separate runs + --overwrite
        ok_path = Path(tmp) / "ok.json"
        ok_path.write_text(json.dumps(advisor.EXAMPLE_ROOMS), encoding="utf-8")
        out1, out2 = Path(tmp) / "b1", Path(tmp) / "b2"
        e1 = contract.call(["build", "--input", str(ok_path), "--out", str(out1), "--user-lang", "en"])
        e2 = contract.call(["build", "--input", str(ok_path), "--out", str(out2), "--user-lang", "en"])
        if e1 and e2 and e1.get("ok") and e2.get("ok"):
            sha1 = e1["data"]["written"][0]["sha256"]
            sha2 = e2["data"]["written"][0]["sha256"]
            if sha1 != sha2:
                problems.append(f"build is not byte-deterministic: {sha1} != {sha2}")
        else:
            problems.append("build failed on EXAMPLE_ROOMS")
        e_over = contract.call(["build", "--input", str(ok_path), "--out", str(out1), "--overwrite", "--user-lang", "en"])
        if not e_over or not e_over.get("ok"):
            problems.append("build with --overwrite failed over existing file")

        # 3. sample returns untrusted: true without --out
        e_smp = contract.call(["sample", "--input", str(ok_path), "--user-lang", "en"])
        if not e_smp or not e_smp.get("ok") or not (e_smp["data"].get("content") or {}).get("untrusted"):
            problems.append("sample did not mark data.content.untrusted = true")

        # 4. about is intentionally absent (optional in 1.0) and exits with code 2
        e_about = contract.call(["about", "--user-lang", "en"])
        if not e_about or e_about.get("ok") or (e_about.get("error") or {}).get("exit_code") != 2:
            problems.append("expected optional about to return exit_code 2 in full-advisor")

    problems.extend(contract.report["problems"])
    return problems


def main():
    failed = 0
    problems = check_examples()
    print(f"card examples: {'OK' if not problems else problems}")
    failed += bool(problems)

    extra_cases = [
        ["search", "prevent overlapping sessions in the same room"],
        ["can", "detect overlapping sessions"],
        ["can", "export schedule to pdf with custom theme"],
        ["can", "sell attendee tickets"],
        ["draft", "format"],
        ["draft", "example", "--topic", "sessions"],
    ]

    for name, runner in (
        ("separate process (real bytes)", subprocess_runner([sys.executable, str(HERE / "advisor.py")])),
        ("same process (no network, no stdin)", inprocess_runner(advisor.main)),
    ):
        report = Contract(runner, timing_runs=10).run_all(
            items=ITEMS,
            extra_cases=extra_cases,
            seeded_draft=SEEDED_DRAFT,
            bad_draft=BAD_DRAFT,
        )
        print(f"contract test, {name}: {report['cases']} calls, {len(report['problems'])} problems, "
              f"{len(report['warnings'])} warnings, max {report['max_bytes']} bytes, p95 {report['p95_ms']}")
        for line in report["problems"] + report["warnings"]:
            print("   ", line)
        failed += bool(report["problems"])

    extra_problems = check_extra_full_behaviors()
    print(f"extra Full behaviors: {'OK' if not extra_problems else extra_problems}")
    failed += bool(extra_problems)

    print("RESULT:", "PASS" if not failed else "FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
