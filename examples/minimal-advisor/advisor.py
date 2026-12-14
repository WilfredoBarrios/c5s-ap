"""A minimal C5S-AP 1.0 advisor, Core level, for a fictitious unit converter called "Tiny Units".

Commands: hello, about, guide, capabilities, explain. Every command accepts --user-lang <BCP 47 tag> (the
conversation) and the optional --ui-lang <BCP 47 tag> (the language of the user's screen, for user_terms). This
example has no installed application to read a setting from, so without --ui-lang its user_terms follow --user-lang.
Standard library only. License: MIT (see LICENSE). Copyright (c) 2026 Wilfredo Barrios / Coding5s.
"""
import hashlib
import json
import os
import re
import sys
import time

APP = {"name": "tinyunits-advisor", "version": "1.0.0"}
SPEC_URL = "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md"
DRAFT = {"format": "tinyunits-request", "current": "1", "accepted": ["1"], "deprecated": []}
LANG_TAG = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*$")
TERMS = {
    "en": {"from": "From", "to": "To", "decimals": "Decimals", "convert": "Convert", "length": "Length", "mass": "Mass",
           "help": "ⓘ Help…"},
    "es": {"from": "De", "to": "A", "decimals": "Decimales", "convert": "Convertir", "length": "Longitud", "mass": "Masa",
           "help": "ⓘ Ayuda y guía…"},
}
FACTORS = {"length": {"m": 1.0, "km": 1000.0, "mi": 1609.344, "ft": 0.3048},
           "mass": {"g": 1.0, "kg": 1000.0, "lb": 453.59237}}


def convert(draft):
    """What the interface does with a request: the converted value, rounded, as text."""
    group = next(g for g, units in FACTORS.items() if draft["from"] in units)
    value = draft["value"] * FACTORS[group][draft["from"]] / FACTORS[group][draft["to"]]
    return f"{value:.{draft.get('decimals', 2)}f}"


def card(item, title, summary, draft, result, terms, rules, where):
    """A card. ``result`` is what the interface shows for ``draft``; test_minimal_advisor.py verifies it."""
    return {"item": item, "kind": "unit_group" if item in FACTORS else "option", "title": title, "summary": summary,
            "options": [{"name": "decimals", "type": "integer 0-6", "default": 2}],
            "rules": rules, "laws": ["The same request always gives the same result."],
            "example": {"draft": draft, "draft_version": DRAFT["current"], "result_excerpt": result,
                        "verified": True},
            "related": [i for i in ("length", "mass", "decimals") if i != item],
            "ui": {"where": where, "labels": {lang: TERMS[lang][terms[0]] for lang in TERMS}}, "_terms": terms}


CARDS = {c["item"]: c for c in [
    card("length", "Length units", "Converts between m, km, mi and ft.",
         {"version": "1", "value": 5, "from": "km", "to": "mi", "decimals": 2}, "3.11", ["length", "from", "to"],
         ["From and To must both be length units."], "Length > From / To > Convert"),
    card("mass", "Mass units", "Converts between g, kg and lb.",
         {"version": "1", "value": 2, "from": "lb", "to": "kg", "decimals": 2}, "0.91", ["mass", "from", "to"],
         ["From and To must both be mass units."], "Mass > From / To > Convert"),
    card("decimals", "Decimals", "How many decimals the result shows, from 0 to 6.",
         {"version": "1", "value": 1, "from": "ft", "to": "m", "decimals": 3}, "0.305", ["decimals", "help"],
         ["Decimals is a whole number from 0 to 6; the default is 2."], "Any unit group > Decimals"),
]}
TOPICS = [{"topic": "units", "summary": "Unit groups and their units: length and mass.", "items_count": 2},
          {"topic": "options", "summary": "How the result is shown: decimals.", "items_count": 1}]
GUIDE = {
    "cycle": "hello, guide, capabilities, explain. This advisor is Core: it teaches; the user converts in the interface.",
    "golden_rule": "Never tell the user about a unit, option or button that explain did not confirm.",
    "every_call": "Pass --user-lang <BCP 47 tag> in every call; the advisor does not remember it. If the user's "
                  "screen is in another language, also pass --ui-lang <tag>: user_terms follow the screen.",
    "with_user": ["Answer in the user's language and quote buttons exactly as user_terms gives them.",
                  "Ask at most one question, with the real options; never ask what you can infer."],
    "leave_to_interface": "The conversion itself: the user types the value and presses Convert.",
    "typical_mistakes": ["Inventing units that are not in the cards.", "Translating button names instead of using user_terms."],
    "about_rule": "Only if the user asks how this works, call about and explain it in 3 to 6 lines in the user's "
                  "language, with its link. Never bring it up otherwise, and never repeat it in the same session.",
}
ABOUT = {
    "protocol": "C5S-AP", "version": "1.0",
    "summary": "C5S-AP is an open protocol for advisory sessions between a user, an AI agent (the interpreter) and a "
               "program's console advisor. The advisor answers with verified knowledge of the installed version and "
               "the interface terms in the user's language. The user finishes the work in the program's interface.",
    "benefits": ["The agent never invents options", "Always matches the installed version"],
    "adopt": "Any software can implement it: see the conformance levels in the specification.",
    "spec_url": SPEC_URL, "origin": "C5S-AP by Wilfredo Barrios (Coding5s, Guatemala), 2026. CC BY 4.0.",
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("ascii")).hexdigest()[:16]


class Fail(Exception):
    def __init__(self, code, message, suggestion, exit_code, related=()):
        super().__init__(message)
        self.error = {"code": code, "message": message, "suggestion": suggestion, "path": None,
                      "related": list(related), "exit_code": exit_code}


def parse(argv):
    """(command, positional arguments, requested language or None, requested interface language or None)."""
    command, rest, lang, ui = (argv[0] if argv else ""), [], None, None
    i = 1
    while i < len(argv):
        if argv[i] == "--user-lang" and i + 1 < len(argv):
            lang, i = argv[i + 1], i + 2
        elif argv[i] == "--ui-lang" and i + 1 < len(argv):
            ui, i = argv[i + 1], i + 2
        elif argv[i].startswith("--"):
            raise Fail("TNU-USE-002", f"Unknown option '{argv[i]}'.", "Run guide to see how each command is called.", 2,
                       ["guide"])
        else:
            rest.append(argv[i])
            i += 1
    return command, rest, lang, ui


def resolve(requested):
    """BCP 47 fallback (es-GT, es, en); the language used and the warnings."""
    if requested is None:
        return "en", [{"severity": "warning", "code": "C5S-LANG-001", "message": "No user language was given; answering in en.",
                       "suggestion": "Pass --user-lang <BCP 47 tag> in every call."}]
    if not LANG_TAG.match(requested):
        raise Fail("TNU-USE-003", f"'{requested}' is not a BCP 47 language tag.", "Use a tag such as es, es-GT or en.", 2)
    parts = requested.lower().split("-")
    chain = ["-".join(parts[:n]) for n in range(len(parts), 0, -1)] + ["en"]
    used = next(tag for tag in chain if tag in TERMS)
    if used == "en" and parts[0] != "en":
        return used, [{"severity": "warning", "code": "C5S-LANG-002",
                       "message": f"Requested {requested}; answering in {used}.",
                       "suggestion": "Explain in the user's language and quote buttons as user_terms gives them."}]
    return used, []


def resolve_ui(requested, user_lang):
    """The language of user_terms (section 8): --ui-lang, else the conversation. (lang, ui_lang, warnings)."""
    if requested is None:
        return user_lang, {"requested": None, "used": user_lang, "source": "user_lang"}, []
    if not LANG_TAG.match(requested):
        raise Fail("TNU-USE-003", f"'{requested}' is not a BCP 47 language tag.", "Use a tag such as es, es-GT or en.", 2)
    parts = requested.lower().split("-")
    chain = ["-".join(parts[:n]) for n in range(len(parts), 0, -1)]
    used = next((tag for tag in chain if tag in TERMS), None)
    if used is None:
        return user_lang, {"requested": requested, "used": user_lang, "source": "user_lang"}, [
            {"severity": "warning", "code": "C5S-LANG-003",
             "message": f"Tiny Units has no {requested} interface; user_terms are in {user_lang}.",
             "suggestion": "Pass --ui-lang en or es (the language of the Tiny Units screen), or leave it out."}]
    return used, {"requested": requested, "used": used, "source": "argument"}, []


def answer(command, args):
    """(data, cited term keys or None for all, next)."""
    if command == "hello":
        return ({"c5s_ap_supported": ["1.0"], "conformance": "core", "first_step": "guide",
                 "protocol": {"name": "C5S-AP", "version": "1.0", "spec_url": SPEC_URL}, "draft": DRAFT,
                 "capabilities_hash": digest(TOPICS), "limits": {"max_input_bytes": 4096, "timeout_ms": 1000}},
                None, ["guide"])
    if command == "about":
        return ABOUT, [], None
    if command == "guide":
        return {"sections": GUIDE}, [], ["capabilities"]
    if command == "capabilities":
        return {"topics": TOPICS, "hash": digest(TOPICS)}, [], ["explain"]
    if command == "explain":
        if not args:
            raise Fail("TNU-USE-004", "explain needs at least one item.", "Use: explain length mass decimals.", 2)
        unknown = [a for a in args if a not in CARDS]
        if unknown:
            raise Fail("TNU-EXP-001", f"There is no card named '{unknown[0]}'.",
                       "Use one of: " + ", ".join(CARDS) + ".", 1, ["capabilities"])
        cards = [{k: v for k, v in CARDS[a].items() if k != "_terms"} for a in args]
        return {"cards": cards}, sorted({t for a in args for t in CARDS[a]["_terms"]}), ["explain"]
    raise Fail("TNU-USE-001", f"Unknown command '{command}'.",
               "Use one of: hello, about, guide, capabilities, explain.", 2, ["guide"])


def main(argv, environ=os.environ):
    started = time.perf_counter()
    command, lang, diagnostics, terms, cited = (argv[0] if argv else ""), "en", [], {}, []
    env = {"c5s_ap": "1.0", "app": APP, "command": command, "ok": True, "data": None, "error": None,
           "ask_user": None, "diagnostics": diagnostics, "user_terms": None, "next": None, "elapsed_ms": 0}
    try:
        command, args, requested, ui_requested = parse(argv)
        requested = requested if requested is not None else environ.get("C5S_USER_LANG") or None
        user_lang, warnings = resolve(requested)
        diagnostics += warnings
        lang, ui_lang, warnings = resolve_ui(ui_requested, user_lang)
        diagnostics += warnings
        env["data"], cited, env["next"] = answer(command, args)
        if command == "hello":
            env["data"]["user_lang"] = {"requested": requested, "used": user_lang}
            env["data"]["ui_lang"] = ui_lang
    except Fail as fail:
        env.update(ok=False, data=None, error=fail.error, next=fail.error["related"][:1] or None)
    except Exception:                                   # noqa: BLE001 - nothing internal comes out
        env.update(ok=False, data=None, next=None, error={
            "code": "TNU-INT-001", "message": "The advisor hit an internal defect.",
            "suggestion": "Tell the user and give the support_id to the authors; do not retry.",
            "path": None, "related": [], "exit_code": 8, "support_id": "TNU-" + digest(argv)[:8].upper()})
    if env["error"]:
        diagnostics.insert(0, {"severity": "error", **{k: env["error"][k] for k in
                                                        ("code", "message", "suggestion", "path", "related")}})
    full = TERMS[lang]
    terms = full if cited is None else {k: full[k] for k in cited}
    env["user_terms"] = {"lang": lang, "hash": digest(full), "terms": terms}
    env["elapsed_ms"] = int((time.perf_counter() - started) * 1000)
    sys.stdout.write(json.dumps(env, ensure_ascii=True) + "\n")
    return env["error"]["exit_code"] if env["error"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
