#!/usr/bin/env python3
"""Apply the V3.4.1 permanent-research budget through 1945."""

from __future__ import annotations

import pathlib
import re

from apply_v31_balance import atom, find_blocks, top_level_events


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
EXCLUDED_FILES = {"21_fallbacks.txt"}

# Permanent global research speed is reserved for major institutions. Other
# events still grant teams, technologies, production, doctrine or diplomacy.
RESEARCH_BUDGET = {
    (9271307, "a"): 3,
    (9271307, "b"): 4,
    (9270204, "a"): 4,
    (9270204, "b"): 4,
    (9270204, "c"): 4,
    (9270205, "c"): 3,
    (9270303, "b"): 2,
    (9271002, "a"): 2,
    (9271202, "a"): 1,
    (9271206, "c"): 1,
    (9270403, "a"): 1,
    (9270403, "b"): 1,
    (9270500, "b"): 1,
    (9275000, "a"): 1,
    (9272000, "b"): 1,
    (9272001, "b"): 1,
    (9272201, "b"): 1,
    (9272400, "b"): 1,
    (9272401, "b"): 1,
    (9272601, "b"): 2,
    (9272210, "b"): 1,
    (9271211, "a"): 1,
    (9271211, "b"): 2,
    (9273204, "a"): 2,
    (9273204, "b"): 1,
    (9273204, "c"): 3,
    (9270600, "a"): 2,
    (9270600, "b"): 3,
    (9270600, "c"): 2,
    (9270602, "c"): 1,
    (9275001, "a"): 1,
    (9272005, "b"): 1,
    (9272606, "c"): 1,
    (9272206, "a"): 1,
}


def event_year(event: str) -> int | None:
    dates = find_blocks(event, "date")
    if not dates:
        return None
    raw = atom(dates[0].text, "year")
    return int(raw) if raw is not None else None


def rewrite_action(action: str, event_id: int, letter: str) -> str:
    target = RESEARCH_BUDGET.get((event_id, letter))
    commands = [
        command
        for command in find_blocks(action, "command")
        if (atom(command.text, "type") or "").lower() == "research_mod"
    ]
    replacements: list[tuple[int, int, str]] = []
    for index, command in enumerate(commands):
        if target is not None and index == 0:
            replacement = re.sub(
                r"(\bvalue\s*=\s*)-?\d+",
                rf"\g<1>{target}",
                command.text,
                count=1,
                flags=re.I,
            )
        else:
            line_start = action.rfind("\n", 0, command.start) + 1
            replacements.append((line_start, command.end, ""))
            continue
        replacements.append((command.start, command.end, replacement))
    for start, end, replacement in reversed(replacements):
        action = action[:start] + replacement + action[end:]
    return action


def rewrite_event(event: str) -> str:
    raw_id = atom(event, "id")
    year = event_year(event)
    if raw_id is None or year is None or year > 1945:
        return event
    event_id = int(raw_id)
    replacements: list[tuple[int, int, str]] = []
    for letter in "abcd":
        actions = find_blocks(event, f"action_{letter}")
        if not actions:
            continue
        action = actions[0]
        rewritten = rewrite_action(action.text, event_id, letter)
        if rewritten != action.text:
            replacements.append((action.start, action.end, rewritten))
    for start, end, replacement in reversed(replacements):
        event = event[:start] + replacement + event[end:]
    return event


def main() -> int:
    changed = []
    for path in sorted(EVENT_DIR.glob("*.txt")):
        if path.name in EXCLUDED_FILES:
            continue
        text = path.read_text(encoding="cp1252", errors="strict")
        original = text
        replacements: list[tuple[int, int, str]] = []
        for event in top_level_events(text):
            rewritten = rewrite_event(event.text)
            if rewritten != event.text:
                replacements.append((event.start, event.end, rewritten))
        for start, end, replacement in reversed(replacements):
            text = text[:start] + replacement + text[end:]
        text = re.sub(r"(?m)^[ \t]+(?=\r?$)", "", text)
        if text != original:
            path.write_text(text, encoding="cp1252")
            changed.append(path.name)
    print(
        "Applied V3.4.1 research budget to "
        f"{len(changed)} event module(s)."
    )
    if changed:
        print("  " + ", ".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
