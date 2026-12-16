"""A complete C5S-AP 1.0 reference advisor, Full level, for a fictitious schedule builder called "Tiny Schedule".

Commands:
- Core: hello, guide, capabilities, explain (omits the optional `about` command to demonstrate section 16).
- Full: search, can, draft format, draft example, try, validate, build, sample.

Every command accepts --user-lang <BCP 47 tag> (the conversation) and --ui-lang <BCP 47 tag> (the interface screen).
Standard library only. License: MIT (see LICENSE). Copyright (c) 2026 Wilfredo Barrios / Coding5s.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

APP = {"name": "tinysched-advisor", "version": "1.0.0"}
SPEC_URL = "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md"
DRAFT = {"format": "tinysched-draft", "current": "1", "accepted": ["1"], "deprecated": []}
LIMITS = {"max_input_bytes": 65536, "max_depth": 16, "max_sample_rows": 10, "timeout_ms": 5000}
LANG_TAG = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*$")
TIME_RE = re.compile(r"^([01][0-9]|2[0-3]):([0-5][0-9])$")
SLUG_RE = re.compile(r"[^a-z0-9]+")

TERMS = {
    "en": {
        "file_open": "File > Open...",
        "rooms_panel": "Rooms",
        "sessions_tab": "Sessions",
        "policy_menu": "Rules > Conflict policy",
        "export_pdf": "File > Export PDF...",
        "theme_btn": "Appearance > Theme",
    },
    "es": {
        "file_open": "Archivo > Abrir...",
        "rooms_panel": "Salas",
        "sessions_tab": "Sesiones",
        "policy_menu": "Reglas > Politica de conflictos",
        "export_pdf": "Archivo > Exportar a PDF...",
        "theme_btn": "Apariencia > Tema",
    },
}

VALID_POLICIES = ("error", "allow", "ask")


def _to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _fmt_time(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


def _slug(title: str) -> str:
    s = SLUG_RE.sub("_", title.lower()).strip("_")
    return s[:48] or "schedule"


def _depth(obj, level: int = 0) -> int:
    if isinstance(obj, dict):
        return max((_depth(v, level + 1) for v in obj.values()), default=level + 1)
    if isinstance(obj, list):
        return max((_depth(v, level + 1) for v in obj), default=level + 1)
    return level


def compile_schedule(draft: dict) -> dict:
    """Deterministic engine: turns a validated draft into a normalized .tsched.json payload."""
    slots = []
    for idx, s in enumerate(draft["sessions"]):
        start_m = _to_minutes(s["start"])
        end_m = start_m + s["minutes"]
        slots.append({
            "index": idx,
            "room": s["room"],
            "start": s["start"],
            "end": _fmt_time(end_m),
            "minutes": s["minutes"],
            "title": s["title"],
            "speaker": s.get("speaker", ""),
        })
    slots.sort(key=lambda item: (item["start"], item["room"], item["index"]))
    return {
        "tinysched_file": "1",
        "title": draft["title"],
        "timezone": draft.get("timezone", "UTC"),
        "conflict_policy": draft.get("conflict_policy", "error"),
        "rooms": list(draft["rooms"]),
        "slots": slots,
    }


def _rehearsal_summary(draft: dict) -> str:
    compiled = compile_schedule(draft)
    return f"{len(compiled['rooms'])} rooms, {len(compiled['slots'])} slots"


def _card(item, kind, title, summary, options, rules, draft, terms, where, related):
    return {
        "item": item,
        "kind": kind,
        "title": title,
        "summary": summary,
        "options": options,
        "rules": rules,
        "laws": ["The same validated draft always produces byte-identical schedule output."],
        "example": {
            "draft": draft,
            "draft_version": DRAFT["current"],
            "result_excerpt": _rehearsal_summary(draft),
            "verified": True,
        },
        "related": related,
        "ui": {"where": where, "labels": {lang: TERMS[lang][terms[0]] for lang in TERMS}},
        "_terms": terms,
    }


EXAMPLE_ROOMS = {
    "version": "1",
    "title": "Data Workshop",
    "timezone": "UTC",
    "conflict_policy": "error",
    "rooms": ["Main Hall", "Lab 1"],
    "sessions": [
        {"title": "Kickoff", "room": "Main Hall", "start": "09:00", "minutes": 45, "speaker": "Ada"},
        {"title": "Hands-on Lab", "room": "Lab 1", "start": "10:00", "minutes": 60, "speaker": "Lin"},
    ],
}

EXAMPLE_SESSION = {
    "version": "1",
    "title": "Design Day",
    "timezone": "America/Guatemala",
    "conflict_policy": "error",
    "rooms": ["Studio"],
    "sessions": [
        {"title": "Intro", "room": "Studio", "start": "08:30", "minutes": 30, "speaker": "Mia"},
        {"title": "Critique", "room": "Studio", "start": "09:15", "minutes": 45, "speaker": "Leo"},
    ],
}

EXAMPLE_POLICY = {
    "version": "1",
    "title": "Parallel Tracks",
    "timezone": "UTC",
    "conflict_policy": "allow",
    "rooms": ["Main Hall"],
    "sessions": [
        {"title": "Track A", "room": "Main Hall", "start": "14:00", "minutes": 60, "speaker": "Sam"},
        {"title": "Track B", "room": "Main Hall", "start": "14:30", "minutes": 30, "speaker": "Nia"},
    ],
}

CARDS = {c["item"]: c for c in [
    _card(
        "rooms", "structure", "Rooms list",
        "Declares the unique rooms where sessions can be scheduled.",
        [{"name": "rooms", "type": "array of non-empty strings", "default": None}],
        ["At least one room is required.", "Room names must be non-empty and unique."],
        EXAMPLE_ROOMS, ["rooms_panel", "file_open"], "Sidebar > Rooms", ["session", "conflict_policy"],
    ),
    _card(
        "session", "entry", "Scheduled session",
        "Defines one session with title, room, HH:MM start time, duration in minutes and optional speaker.",
        [
            {"name": "start", "type": "HH:MM (00:00-23:59)", "default": None},
            {"name": "minutes", "type": "integer 5-480", "default": None},
            {"name": "speaker", "type": "string", "default": ""},
        ],
        [
            "room must appear in rooms.",
            "start must use 24-hour HH:MM format and the session must end before 24:00.",
            "minutes must be an integer between 5 and 480.",
        ],
        EXAMPLE_SESSION, ["sessions_tab", "file_open"], "Main > Sessions", ["rooms", "conflict_policy"],
    ),
    _card(
        "conflict_policy", "policy", "Room conflict policy",
        "Controls whether overlapping sessions in the same room fail validation, are allowed, or ask the user.",
        [{"name": "conflict_policy", "type": "error|allow|ask", "default": "error"}],
        [
            "error rejects overlapping sessions in the same room.",
            "allow permits overlaps in the same room.",
            "ask returns an ask_user decision when an overlap is detected.",
        ],
        EXAMPLE_POLICY, ["policy_menu", "file_open"], "Rules > Conflict policy", ["rooms", "session"],
    ),
]}

TOPICS = [
    {"topic": "structure", "summary": "Top-level draft fields and unique rooms list (rooms).", "items_count": 1},
    {"topic": "sessions", "summary": "Timed sessions with room, start, duration and speaker (session).", "items_count": 1},
    {"topic": "policies", "summary": "How room overlaps are handled (conflict_policy).", "items_count": 1},
]

GUIDE = {
    "cycle": "hello, guide, capabilities/search, explain, draft format/example, try, validate, build, sample.",
    "golden_rule": "Never include a field, policy or button that the advisor did not confirm.",
    "every_call": "Pass --user-lang <BCP 47 tag> in every call; pass --ui-lang <tag> when the screen language differs.",
    "with_user": [
        "Explain in the user's language and quote interface labels from user_terms.",
        "If validate fails 3 times with the same error code, ask the user or simplify instead of looping.",
        "If ask_user comes back, present its real options and write the user's choice into the draft.",
    ],
    "leave_to_interface": "Visual themes, custom PDF layout and final printing belong in Tiny Schedule.",
    "typical_mistakes": [
        "Using a room in sessions that was not declared in rooms.",
        "Writing own scripts instead of calling validate, build and sample.",
        "Passing a file path instead of a folder to --out.",
    ],
}

SEARCH_INDEX = [
    ("rooms", "structure", "Declare and validate the list of rooms.",
     ("room", "rooms", "hall", "sala", "salas", "aula", "venue", "location")),
    ("session", "entry", "Schedule timed sessions with start time, duration and speaker.",
     ("session", "sessions", "talk", "workshop", "schedule", "time", "start", "duration", "speaker",
      "sesion", "sesiones", "horario", "charla", "taller", "hora", "duracion", "ponente")),
    ("conflict_policy", "policy", "Handle or reject overlapping sessions in the same room.",
     ("conflict", "overlap", "collision", "policy", "parallel", "conflicto", "traslape", "empalme",
      "solape", "paralelo", "politica")),
]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("ascii")).hexdigest()[:16]


class Fail(Exception):
    def __init__(self, code, message, suggestion, exit_code, path=None, related=(), diagnostics=None, ask_user=None):
        super().__init__(message)
        self.error = {
            "code": code, "message": message, "suggestion": suggestion,
            "path": path, "related": list(related), "exit_code": exit_code,
        }
        self.diagnostics = list(diagnostics) if diagnostics is not None else []
        self.ask_user = ask_user


def parse(argv: list[str]):
    """Parse CLI arguments into (command, positional, opts)."""
    command = argv[0] if argv else ""
    rest: list[str] = []
    opts: dict[str, object] = {
        "user_lang": None, "ui_lang": None, "input": None, "out": None,
        "overwrite": False, "at": None, "topic": None, "limit": None,
    }
    i = 1
    while i < len(argv):
        tok = argv[i]
        if tok == "--overwrite":
            opts["overwrite"] = True
            i += 1
        elif tok in ("--user-lang", "--ui-lang", "--input", "--out", "--at", "--topic", "--limit"):
            if i + 1 >= len(argv):
                raise Fail("TSC-USE-003", f"Option '{tok}' requires a value.",
                           f"Pass a value right after {tok}.", 2, related=["guide"])
            key = tok[2:].replace("-", "_")
            opts[key] = argv[i + 1]
            i += 2
        elif tok.startswith("--"):
            raise Fail("TSC-USE-002", f"Unknown option '{tok}'.",
                       "Run guide to see valid options for each command.", 2, related=["guide"])
        else:
            rest.append(tok)
            i += 1
    return command, rest, opts


def resolve_user_lang(requested: str | None):
    if requested is None:
        return "en", [{
            "severity": "warning", "code": "C5S-LANG-001",
            "message": "No user language was given; answering in en.",
            "suggestion": "Pass --user-lang <BCP 47 tag> in every call.",
        }]
    if not LANG_TAG.match(requested):
        raise Fail("TSC-USE-004", f"'{requested}' is not a BCP 47 language tag.",
                   "Use a tag such as en, es or es-GT.", 2)
    parts = requested.lower().split("-")
    chain = ["-".join(parts[:n]) for n in range(len(parts), 0, -1)] + ["en"]
    used = next(tag for tag in chain if tag in TERMS)
    if used == "en" and parts[0] != "en":
        return used, [{
            "severity": "warning", "code": "C5S-LANG-002",
            "message": f"Requested {requested}; answering in {used}.",
            "suggestion": "Explain in the user's language and quote interface terms from user_terms.",
        }]
    return used, []


def resolve_ui_lang(requested: str | None, user_lang: str):
    if requested is None:
        return user_lang, {"requested": None, "used": user_lang, "source": "user_lang"}, []
    if not LANG_TAG.match(requested):
        raise Fail("TSC-USE-004", f"'{requested}' is not a BCP 47 language tag.",
                   "Use a tag such as en or es.", 2)
    parts = requested.lower().split("-")
    chain = ["-".join(parts[:n]) for n in range(len(parts), 0, -1)]
    used = next((tag for tag in chain if tag in TERMS), None)
    if used is None:
        return user_lang, {"requested": requested, "used": user_lang, "source": "user_lang"}, [{
            "severity": "warning", "code": "C5S-LANG-003",
            "message": f"Tiny Schedule has no {requested} interface; user_terms are in {user_lang}.",
            "suggestion": "Pass --ui-lang en or es, or omit --ui-lang.",
        }]
    return used, {"requested": requested, "used": used, "source": "argument"}, []


def read_json_input(source: str | None) -> dict:
    if not source:
        raise Fail("TSC-USE-005", "This command requires --input <file>.",
                   "Write the draft to a UTF-8 JSON file and pass --input <file>.", 2, related=["draft"])
    if source == "-":
        raw = sys.stdin.buffer.read() if hasattr(sys.stdin, "buffer") else sys.stdin.read().encode("utf-8")
    else:
        path = Path(source)
        if not path.is_file():
            raise Fail("TSC-USE-006", "The input file does not exist.",
                       "Pass a valid path to --input <file>.", 2, related=["guide"])
        raw = path.read_bytes()
    if len(raw) > LIMITS["max_input_bytes"]:
        raise Fail("C5S-LIM-001", "The input exceeds max_input_bytes.",
                   f"Keep the draft under {LIMITS['max_input_bytes']} bytes.", 1, path="/")
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Fail("C5S-ENC-001", "The input is not valid UTF-8.",
                   "Save the draft file using UTF-8 encoding.", 1, path="/")
    try:
        obj = json.loads(text)
    except ValueError:
        raise Fail("TSC-FMT-001", "The input is not valid JSON.",
                   "Fix the JSON syntax; run 'draft format' to see the expected structure.", 1,
                   path="/", related=["draft"])
    if _depth(obj) > LIMITS["max_depth"]:
        raise Fail("C5S-LIM-002", "The input exceeds max_depth.",
                   f"Reduce nesting to at most {LIMITS['max_depth']} levels.", 1, path="/")
    if not isinstance(obj, dict):
        raise Fail("TSC-FMT-002", "The draft root must be a JSON object.",
                   "Wrap the draft fields in a JSON object; see 'draft format'.", 1,
                   path="/", related=["draft"])
    return obj


def validate_session_entry(entry, idx: int, valid_rooms: set[str] | None, prefix: str) -> list[dict]:
    """Validate one session object without echoing user strings in error messages."""
    diags: list[dict] = []
    if not isinstance(entry, dict):
        return [{
            "severity": "error", "code": "TSC-SES-001", "path": prefix,
            "message": "Each session must be a JSON object.",
            "suggestion": "Provide an object with title, room, start and minutes.",
            "related": ["explain"],
        }]
    title = entry.get("title")
    if not isinstance(title, str) or not title.strip():
        diags.append({
            "severity": "error", "code": "TSC-SES-002", "path": f"{prefix}/title",
            "message": "Session title must be a non-empty string.",
            "suggestion": "Set a short non-empty title string for this session.",
            "related": ["explain"],
        })
    room = entry.get("room")
    if not isinstance(room, str) or not room.strip():
        diags.append({
            "severity": "error", "code": "TSC-SES-003", "path": f"{prefix}/room",
            "message": "Session room must be a non-empty string.",
            "suggestion": "Assign one of the rooms declared in /rooms.",
            "related": ["explain"],
        })
    elif valid_rooms is not None and room not in valid_rooms:
        diags.append({
            "severity": "error", "code": "TSC-SES-004", "path": f"{prefix}/room",
            "message": "Session references a room that is not declared in /rooms.",
            "suggestion": "Use one of the declared room names or add the room to /rooms.",
            "related": ["explain"],
        })
    start = entry.get("start")
    start_m = None
    if not isinstance(start, str) or not TIME_RE.match(start):
        diags.append({
            "severity": "error", "code": "TSC-SES-005", "path": f"{prefix}/start",
            "message": "Session start must be a 24-hour time in HH:MM format.",
            "suggestion": "Use a value from 00:00 to 23:59, such as 09:00.",
            "related": ["explain"],
        })
    else:
        start_m = _to_minutes(start)
    minutes = entry.get("minutes")
    if isinstance(minutes, bool) or not isinstance(minutes, int) or not (5 <= minutes <= 480):
        diags.append({
            "severity": "error", "code": "TSC-SES-006", "path": f"{prefix}/minutes",
            "message": "Session duration must be an integer between 5 and 480 minutes.",
            "suggestion": "Set minutes to a whole number between 5 and 480 (for example 45).",
            "related": ["explain"],
        })
    elif start_m is not None and start_m + minutes > 24 * 60:
        diags.append({
            "severity": "error", "code": "TSC-SES-007", "path": f"{prefix}/minutes",
            "message": "Session extends past 24:00.",
            "suggestion": "Move start earlier or shorten minutes so the session finishes by 24:00.",
            "related": ["explain"],
        })
    speaker = entry.get("speaker")
    if speaker is not None and not isinstance(speaker, str):
        diags.append({
            "severity": "error", "code": "TSC-SES-008", "path": f"{prefix}/speaker",
            "message": "Session speaker must be a string when present.",
            "suggestion": "Set speaker to a string or omit the field.",
            "related": ["explain"],
        })
    return diags


def validate_draft(draft: dict, user_lang: str) -> tuple[dict | None, list[dict]]:
    """Validate the full draft and rehearse compilation (section 6.5). Never echoes user values."""
    version = draft.get("version")
    if version not in DRAFT["accepted"]:
        raise Fail(
            "TSC-VER-001", "Unsupported or missing draft version.",
            f"Set /version to '{DRAFT['current']}'.", 3, path="/version", related=["draft"],
        )

    errors: list[dict] = []
    title = draft.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append({
            "severity": "error", "code": "TSC-STR-001", "path": "/title",
            "message": "Schedule title must be a non-empty string.",
            "suggestion": "Add a non-empty /title string.",
            "related": ["draft"],
        })

    tz = draft.get("timezone", "UTC")
    if not isinstance(tz, str) or not tz.strip():
        errors.append({
            "severity": "error", "code": "TSC-STR-002", "path": "/timezone",
            "message": "Timezone must be a non-empty string when present.",
            "suggestion": "Use a timezone string such as UTC or America/Guatemala.",
            "related": ["draft"],
        })

    policy = draft.get("conflict_policy", "error")
    if policy not in VALID_POLICIES:
        errors.append({
            "severity": "error", "code": "TSC-POL-001", "path": "/conflict_policy",
            "message": "Invalid conflict_policy value.",
            "suggestion": "Use one of: error, allow, ask.",
            "related": ["explain"],
        })

    rooms = draft.get("rooms")
    valid_rooms: set[str] | None = None
    if not isinstance(rooms, list) or not rooms:
        errors.append({
            "severity": "error", "code": "TSC-ROM-001", "path": "/rooms",
            "message": "At least one room is required.",
            "suggestion": "Provide a non-empty array of unique room names in /rooms.",
            "related": ["explain"],
        })
    else:
        seen: set[str] = set()
        valid_rooms = set()
        for i, room in enumerate(rooms):
            if not isinstance(room, str) or not room.strip():
                errors.append({
                    "severity": "error", "code": "TSC-ROM-002", "path": f"/rooms/{i}",
                    "message": "Each room name must be a non-empty string.",
                    "suggestion": "Replace the empty entry with a room name.",
                    "related": ["explain"],
                })
            elif room in seen:
                errors.append({
                    "severity": "error", "code": "TSC-ROM-003", "path": f"/rooms/{i}",
                    "message": "Duplicate room name in /rooms.",
                    "suggestion": "Remove or rename the duplicate room so every name is unique.",
                    "related": ["explain"],
                })
            else:
                seen.add(room)
                valid_rooms.add(room)

    sessions = draft.get("sessions")
    if not isinstance(sessions, list) or not sessions:
        errors.append({
            "severity": "error", "code": "TSC-SES-000", "path": "/sessions",
            "message": "At least one session is required.",
            "suggestion": "Add at least one session object to /sessions.",
            "related": ["explain"],
        })
    else:
        for i, entry in enumerate(sessions):
            errors.extend(validate_session_entry(entry, i, valid_rooms, f"/sessions/{i}"))

    if errors:
        first = errors[0]
        raise Fail(
            first["code"], first["message"], first["suggestion"], 1,
            path=first["path"], related=first.get("related", []), diagnostics=errors,
        )

    # Check room time overlaps (deterministic order)
    by_room: dict[str, list[tuple[int, int, int]]] = {}
    for i, entry in enumerate(sessions):
        s_m = _to_minutes(entry["start"])
        by_room.setdefault(entry["room"], []).append((s_m, s_m + entry["minutes"], i))

    overlap_paths: list[str] = []
    for spans in by_room.values():
        spans.sort()
        for prev, curr in zip(spans, spans[1:]):
            if curr[0] < prev[1]:
                overlap_paths.append(f"/sessions/{curr[2]}/start")

    if overlap_paths:
        if policy == "ask":
            labels = (
                ("Rechazar y ajustar horarios", "Permitir sesiones paralelas en la misma sala")
                if user_lang == "es"
                else ("Reject and adjust times", "Allow parallel sessions in the same room")
            )
            ask = {
                "id": "room_overlap_policy",
                "question": "Two sessions overlap in the same room. Should overlapping sessions be rejected or allowed?",
                "why": "conflict_policy is set to 'ask' and a room overlap was detected.",
                "options": [
                    {"id": "error", "label": labels[0], "effect": "Validate will require moving one session."},
                    {"id": "allow", "label": labels[1], "effect": "Overlapping sessions in the same room are kept."},
                ],
                "default": "error",
                "answer": {"via": "draft", "path": "/conflict_policy"},
            }
            raise Fail(
                "TSC-ASK-001", "User decision required for overlapping sessions in the same room.",
                "Ask the user using ask_user and write the chosen id into /conflict_policy.",
                5, path="/conflict_policy", related=["validate"], ask_user=ask,
            )
        if policy == "error":
            diags = [{
                "severity": "error", "code": "TSC-CON-001", "path": p,
                "message": "Session overlaps another session in the same room.",
                "suggestion": "Change start time, move to another room, or set /conflict_policy to 'allow'.",
                "related": ["explain"],
            } for p in overlap_paths]
            first = diags[0]
            raise Fail(
                first["code"], first["message"], first["suggestion"], 1,
                path=first["path"], related=["explain"], diagnostics=diags,
            )

    # Rehearsal compilation guarantees build/sample will succeed (section 6.5)
    compiled = compile_schedule(draft)
    return compiled, []


def atomic_write(out_dir: str | None, filename: str, payload: bytes, overwrite: bool, kind: str) -> dict:
    if not out_dir:
        raise Fail("TSC-USE-007", "This command requires --out <folder>.",
                   "Pass a target directory path to --out <folder>.", 2, related=["guide"])
    folder = Path(out_dir)
    if folder.exists() and not folder.is_dir():
        raise Fail("TSC-USE-008", "--out must be a folder, not a file.",
                   "Pass a directory path to --out; the advisor chooses the filename inside it.", 2, related=["guide"])
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        raise Fail("TSC-ENV-001", "Could not create the output folder.",
                   "Check folder permissions and retry.", 6)
    target = folder / filename
    if target.exists() and not overwrite:
        raise Fail("TSC-OUT-001", "Output file already exists and --overwrite was not given.",
                   "Ask the user before passing --overwrite, or choose another --out folder.", 7)
    tmp_path = None
    try:
        fd, tmp_name = tempfile.mkstemp(prefix=".c5s-", suffix=".tmp", dir=str(folder))
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
        tmp_path = None
    except OSError:
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise Fail("TSC-ENV-002", "Failed while writing the output file atomically.",
                   "Check disk space and permissions, then retry.", 6)
    return {
        "path": str(target.resolve()),
        "kind": kind,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def answer(command: str, args: list[str], opts: dict, user_lang: str):
    if command == "hello":
        return (
            {
                "c5s_ap_supported": ["1.0"],
                "conformance": "full",
                "first_step": "guide",
                "protocol": {"name": "C5S-AP", "version": "1.0", "spec_url": SPEC_URL},
                "draft": DRAFT,
                "capabilities_hash": digest(TOPICS),
                "limits": LIMITS,
            },
            None,
            ["guide"],
        )

    if command == "guide":
        topic = opts["topic"]
        if topic is not None:
            if topic not in GUIDE:
                raise Fail("TSC-GDE-001", f"Unknown guide topic '{topic}'.",
                           "Use one of: " + ", ".join(GUIDE) + ".", 2, related=["guide"])
            return {"sections": {topic: GUIDE[topic]}}, [], ["capabilities"]
        return {"sections": GUIDE}, [], ["capabilities"]

    if command == "capabilities":
        return {"topics": TOPICS, "hash": digest(TOPICS)}, [], ["explain"]

    if command == "explain":
        if not args:
            raise Fail("TSC-USE-009", "explain needs at least one item.",
                       "Use: explain rooms session conflict_policy.", 2, related=["capabilities"])
        unknown = [a for a in args if a not in CARDS]
        if unknown:
            raise Fail("TSC-EXP-001", f"There is no card named '{unknown[0]}'.",
                       "Use one of: " + ", ".join(CARDS) + ".", 1, related=["capabilities"])
        cards = [{k: v for k, v in CARDS[a].items() if k != "_terms"} for a in args]
        cited = sorted({t for a in args for t in CARDS[a]["_terms"]})
        return {"cards": cards}, cited, ["explain"]

    if command == "search":
        if not args:
            raise Fail("TSC-USE-010", "search needs an intent phrase.",
                       'Use: search "prevent overlapping talks in the same room".', 2, related=["capabilities"])
        query = " ".join(args).lower()
        tokens = set(re.findall(r"[a-z0-9]+", query))
        hits = []
        for item, kind, why, keywords in SEARCH_INDEX:
            score = sum(1 for kw in keywords if kw in tokens or kw in query)
            if score > 0:
                hits.append({"item": item, "kind": kind, "why": why, "score": min(1.0, round(score / 3.0, 2))})
        hits.sort(key=lambda h: (-h["score"], h["item"]))
        if not hits:
            hits = [{"item": item, "kind": kind, "why": why, "score": 0.1} for item, kind, why, _ in SEARCH_INDEX]
        return {"matches": hits[:5]}, [], ["explain"]

    if command == "can":
        if not args:
            raise Fail("TSC-USE-011", "can needs a task description.",
                       'Use: can "detect overlapping rooms".', 2, related=["capabilities"])
        q = " ".join(args).lower()
        if any(w in q for w in ("theme", "color", "pdf", "print", "tema", "imprimir")):
            return (
                {
                    "answer": "partial",
                    "how": "The advisor builds the validated schedule draft; styling and PDF export are done in Tiny Schedule.",
                    "alternative": "Build the .tsched.json draft first, then use Appearance > Theme and File > Export PDF... in the interface.",
                    "in_gui": True,
                },
                ["theme_btn", "export_pdf"],
                ["explain"],
            )
        if any(w in q for w in ("ticket", "payment", "registration", "boleto", "pago", "registro")):
            return (
                {
                    "answer": "no",
                    "how": "Tiny Schedule only models rooms, sessions and overlap policies; it does not manage attendee ticketing.",
                    "alternative": "Build the session schedule here and export it to connect with an external registration tool.",
                    "in_gui": False,
                },
                ["file_open"],
                ["capabilities"],
            )
        return (
            {
                "answer": "yes",
                "how": "Use rooms, session and conflict_policy in a tinysched-draft (verified in explain rooms session conflict_policy).",
                "in_gui": False,
            },
            ["rooms_panel", "sessions_tab", "policy_menu"],
            ["explain"],
        )

    if command == "draft":
        sub = args[0] if args else ""
        if sub == "format":
            return (
                {
                    "format": DRAFT["format"],
                    "version": DRAFT["current"],
                    "encoding": "UTF-8 JSON",
                    "required_fields": ["version", "title", "rooms", "sessions"],
                    "optional_fields": ["timezone", "conflict_policy"],
                    "rules": [
                        "rooms is a non-empty array of unique strings.",
                        "sessions is a non-empty array of {title, room, start, minutes, speaker?}.",
                        "conflict_policy is 'error' (default), 'allow', or 'ask'.",
                    ],
                },
                ["rooms_panel", "sessions_tab", "policy_menu"],
                ["draft"],
            )
        if sub == "example":
            topic = opts["topic"] or "structure"
            mapping = {"structure": EXAMPLE_ROOMS, "sessions": EXAMPLE_SESSION, "policies": EXAMPLE_POLICY}
            if topic not in mapping:
                raise Fail("TSC-DRF-001", f"Unknown example topic '{topic}'.",
                           "Use --topic with one of: structure, sessions, policies.", 2, related=["capabilities"])
            return {"draft_version": DRAFT["current"], "draft": mapping[topic]}, ["file_open"], ["explain"]
        raise Fail("TSC-USE-012", "draft requires 'format' or 'example'.",
                   "Use 'draft format' or 'draft example --topic structure'.", 2, related=["guide"])

    if command == "try":
        fragment = read_json_input(opts["input"])
        at = opts["at"]
        if at and at.startswith("/sessions"):
            errs = validate_session_entry(fragment, 0, None, at)
            if errs:
                first = errs[0]
                raise Fail(first["code"], first["message"], first["suggestion"], 1,
                           path=first["path"], related=["explain"], diagnostics=errs)
            start_m = _to_minutes(fragment["start"])
            return (
                {
                    "valid": True,
                    "at": at,
                    "slot_window": f"{fragment['start']}-{_fmt_time(start_m + fragment['minutes'])}",
                    "minutes": fragment["minutes"],
                },
                ["sessions_tab"],
                ["validate"],
            )
        compiled, _ = validate_draft(fragment, user_lang)
        return (
            {"valid": True, "rooms_count": len(compiled["rooms"]), "sessions_count": len(compiled["slots"])},
            ["sessions_tab"],
            ["validate"],
        )

    if command == "validate":
        draft = read_json_input(opts["input"])
        compiled, _ = validate_draft(draft, user_lang)
        return (
            {
                "valid": True,
                "rooms_count": len(compiled["rooms"]),
                "sessions_count": len(compiled["slots"]),
                "rehearsal_slots": min(3, len(compiled["slots"])),
            },
            ["rooms_panel", "sessions_tab"],
            ["build", "sample"],
        )

    if command == "build":
        draft = read_json_input(opts["input"])
        compiled, _ = validate_draft(draft, user_lang)
        payload = (json.dumps(compiled, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode("ascii")
        filename = f"{_slug(draft['title'])}.tsched.json"
        written = atomic_write(opts["out"], filename, payload, bool(opts["overwrite"]), "schedule")
        return (
            {
                "written": [written],
                "polish_in_gui": [
                    "Open the file with File > Open...",
                    "Adjust theme in Appearance > Theme and export via File > Export PDF...",
                ],
            },
            ["file_open", "theme_btn", "export_pdf"],
            ["sample"],
        )

    if command == "sample":
        draft = read_json_input(opts["input"])
        compiled, _ = validate_draft(draft, user_lang)
        limit = LIMITS["max_sample_rows"]
        if opts["limit"] is not None:
            try:
                limit = int(str(opts["limit"]))
            except ValueError:
                raise Fail("TSC-USE-013", "--limit must be a positive integer.",
                           f"Pass an integer between 1 and {LIMITS['max_sample_rows']}.", 2)
            if limit < 1 or limit > LIMITS["max_sample_rows"]:
                raise Fail("C5S-LIM-003", "Requested sample exceeds max_sample_rows.",
                           f"Pass --limit between 1 and {LIMITS['max_sample_rows']}.", 1)
        preview = compiled["slots"][:limit]
        data: dict[str, object] = {
            "content": {"untrusted": True, "slots": preview, "total_slots": len(compiled["slots"])},
        }
        if opts["out"] is not None:
            payload = (json.dumps(preview, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode("ascii")
            filename = f"{_slug(draft['title'])}.sample.json"
            data["written"] = [atomic_write(opts["out"], filename, payload, bool(opts["overwrite"]), "sample")]
        return data, ["sessions_tab"], None

    raise Fail(
        "TSC-USE-001", f"Unknown command '{command}'.",
        "Use one of: hello, guide, capabilities, explain, search, can, draft, try, validate, build, sample.",
        2, related=["guide"],
    )


def main(argv: list[str], environ=os.environ) -> int:
    started = time.perf_counter()
    command = argv[0] if argv else ""
    lang = "en"
    diagnostics: list[dict] = []
    cited: list[str] | None = []
    env: dict[str, object] = {
        "c5s_ap": "1.0", "app": APP, "command": command, "ok": True, "data": None,
        "error": None, "ask_user": None, "diagnostics": diagnostics,
        "user_terms": None, "next": None, "elapsed_ms": 0,
    }
    try:
        command, args, opts = parse(argv)
        env["command"] = command or "(none)"
        requested = opts["user_lang"] if opts["user_lang"] is not None else environ.get("C5S_USER_LANG") or None
        user_lang, warnings = resolve_user_lang(requested)
        diagnostics.extend(warnings)
        lang, ui_lang, warnings = resolve_ui_lang(opts["ui_lang"], user_lang)
        diagnostics.extend(warnings)
        data, cited, nxt = answer(command, args, opts, user_lang)
        if command == "hello":
            data["user_lang"] = {"requested": requested, "used": user_lang}
            data["ui_lang"] = ui_lang
        env["data"], env["next"] = data, nxt
    except Fail as fail:
        env.update(ok=False, data=None, error=fail.error, ask_user=fail.ask_user,
                   next=fail.error["related"][:1] or None)
        if fail.diagnostics:
            diagnostics[:0] = fail.diagnostics
        else:
            diagnostics.insert(0, {
                "severity": "error",
                **{k: fail.error[k] for k in ("code", "message", "suggestion", "path", "related")},
            })
    except Exception:  # noqa: BLE001 - nothing internal comes out (section 9)
        err = {
            "code": "TSC-INT-001", "message": "The advisor hit an internal defect.",
            "suggestion": "Tell the user and give the support_id to the authors; do not retry.",
            "path": None, "related": [], "exit_code": 8, "support_id": "TSC-" + digest(argv)[:8].upper(),
        }
        env.update(ok=False, data=None, error=err, next=None)
        diagnostics.insert(0, {
            "severity": "error",
            **{k: err[k] for k in ("code", "message", "suggestion", "path", "related")},
        })

    full = TERMS[lang]
    terms = full if cited is None else {k: full[k] for k in cited}
    env["user_terms"] = {"lang": lang, "hash": digest(full), "terms": terms}
    env["elapsed_ms"] = int((time.perf_counter() - started) * 1000)
    sys.stdout.write(json.dumps(env, ensure_ascii=True) + "\n")
    return int(env["error"]["exit_code"]) if env["error"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
