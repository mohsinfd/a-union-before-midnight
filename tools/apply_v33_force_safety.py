#!/usr/bin/env python3
"""Make event-created serials affordable and visible in Darkest Hour.

`build_division` consumes manpower for the complete serial immediately. V3
previously charged a separate manpower command before creating the serial,
which let Darkest Hour silently omit later units. This pass removes that
double charge, gates each action on the serial's full manpower requirement,
and explicitly enables advanced unit types commissioned by an event.
"""

from __future__ import annotations

import math
import pathlib
import re
import sys

import validate_v3 as validator


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
QUEUE_MARKER = "V3_QUEUE_MANPOWER"
ADVANCED_DIVISIONS = {
    "armor",
    "cas",
    "light_armor",
    "mechanized",
    "naval_bomber",
    "paratrooper",
    "transport_plane",
}
ADVANCED_BRIGADES = {"escort", "sp_artillery", "tank_destroyer"}
BUILD_RE = re.compile(
    r"command\s*=\s*\{[^{}\r\n]*\btype\s*=\s*build_division\b"
    r"[^{}\r\n]*\bwhich\s*=\s*([A-Za-z0-9_]+)"
    r"(?P<tail>[^{}\r\n]*)\}",
    re.I,
)
NEGATIVE_MANPOWER_RE = re.compile(
    r"^[ \t]*command[ \t]*=[ \t]*\{[ \t]*type[ \t]*=[ \t]*manpowerpool[ \t]+"
    r"value[ \t]*=[ \t]*-\d+(?:\.\d+)?[ \t]*\}[ \t]*(?:#[^\r\n]*)?\r?\n?",
    re.I | re.M,
)


def model_max_manpower(kind: str, unit_type: str) -> float:
    path = ROOT / "db" / "units" / kind / f"{unit_type}.txt"
    if not path.exists() or unit_type == "none":
        return 0.0
    values: list[float] = []
    for model in validator.find_top_level_blocks(validator.read_text(path), "model"):
        value = validator.atom(model.text, "manpower")
        if value and re.fullmatch(r"\d+(?:\.\d+)?", value):
            values.append(float(value))
    return max(values, default=0.0)


def queue_requirement(action: str) -> tuple[int, set[str], set[str]]:
    total = 0.0
    divisions: set[str] = set()
    brigades: set[str] = set()
    for match in BUILD_RE.finditer(action):
        division = match.group(1).lower()
        tail = match.group("tail")
        brigade_match = re.search(r"\bvalue\s*=\s*([A-Za-z0-9_]+)", tail, re.I)
        brigade = brigade_match.group(1).lower() if brigade_match else "none"
        serial_match = re.search(r"\bwhen\s*=\s*(\d+)", tail, re.I)
        serial = int(serial_match.group(1)) if serial_match else 1
        total += serial * (
            model_max_manpower("divisions", division)
            + model_max_manpower("brigades", brigade)
        )
        divisions.add(division)
        if brigade != "none":
            brigades.add(brigade)
    return math.ceil(total), divisions, brigades


def mask_comments(text: str) -> str:
    chars = list(text)
    in_quote = False
    index = 0
    while index < len(chars):
        char = chars[index]
        if char == '"' and (index == 0 or chars[index - 1] != "\\"):
            in_quote = not in_quote
        elif char == "#" and not in_quote:
            while index < len(chars) and chars[index] not in "\r\n":
                chars[index] = " "
                index += 1
            continue
        index += 1
    return "".join(chars)


def block_spans(text: str, key_pattern: str, required_depth: int) -> list[tuple[int, int]]:
    clean = mask_comments(text)
    depths = [0] * (len(clean) + 1)
    depth = 0
    in_quote = False
    for index, char in enumerate(clean):
        depths[index] = depth
        if char == '"' and (index == 0 or clean[index - 1] != "\\"):
            in_quote = not in_quote
        elif not in_quote:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
    pattern = re.compile(rf"\b(?:{key_pattern})\s*=\s*\{{", re.I)
    spans: list[tuple[int, int]] = []
    for match in pattern.finditer(clean):
        if depths[match.start()] != required_depth:
            continue
        opening = clean.find("{", match.start(), match.end())
        cursor = opening + 1
        block_depth = 1
        in_quote = False
        while cursor < len(clean) and block_depth:
            char = clean[cursor]
            if char == '"' and clean[cursor - 1] != "\\":
                in_quote = not in_quote
            elif not in_quote:
                block_depth += (char == "{") - (char == "}")
            cursor += 1
        if block_depth == 0:
            spans.append((match.start(), cursor))
    return spans


def add_queue_trigger(action: str, requirement: int) -> str:
    marker_pattern = re.compile(
        rf"(?m)^([ \t]*)#\s*{QUEUE_MARKER}\s*=\s*\d+\s*\r?\n"
        r"([ \t]*)manpower\s*=\s*\d+"
    )
    marker_match = marker_pattern.search(action)
    if marker_match:
        replacement = (
            f"{marker_match.group(1)}# {QUEUE_MARKER} = {requirement}\n"
            f"{marker_match.group(2)}manpower = {requirement}"
        )
        return action[: marker_match.start()] + replacement + action[marker_match.end() :]

    triggers = block_spans(action, "trigger", required_depth=1)
    if triggers:
        start, _end = triggers[0]
        opening = action.find("{", start)
        line_start = action.rfind("\n", 0, start) + 1
        trigger_indent = re.match(r"[ \t]*", action[line_start:start]).group(0)
        entry_indent = trigger_indent + "\t"
        insertion = (
            f"\n{entry_indent}# {QUEUE_MARKER} = {requirement}"
            f"\n{entry_indent}manpower = {requirement}"
        )
        return action[: opening + 1] + insertion + action[opening + 1 :]

    opening = action.find("{")
    insertion = (
        f"\n\t\ttrigger = {{"
        f"\n\t\t\t# {QUEUE_MARKER} = {requirement}"
        f"\n\t\t\tmanpower = {requirement}"
        f"\n\t\t}}"
    )
    return action[: opening + 1] + insertion + action[opening + 1 :]


def add_advanced_unlocks(
    action: str, divisions: set[str], brigades: set[str]
) -> str:
    required = sorted(divisions & ADVANCED_DIVISIONS) + sorted(
        brigades & ADVANCED_BRIGADES
    )
    missing = [
        unit_type
        for unit_type in required
        if (
            not re.search(
                rf"\btype\s*=\s*activate_unit_type\s+which\s*=\s*{re.escape(unit_type)}\b",
                action,
                re.I,
            )
            or not re.search(
                rf"\btype\s*=\s*new_model\s+which\s*=\s*{re.escape(unit_type)}"
                r"\s+value\s*=\s*0\b",
                action,
                re.I,
            )
        )
    ]
    if not missing:
        return action
    first_build = BUILD_RE.search(action)
    if not first_build:
        return action
    line_start = action.rfind("\n", 0, first_build.start()) + 1
    indent = re.match(r"[ \t]*", action[line_start:first_build.start()]).group(0)
    commands = []
    for unit_type in missing:
        commands.append(
            f"{indent}command = {{ type = activate_unit_type which = {unit_type} }}"
        )
        commands.append(
            f"{indent}command = {{ type = new_model which = {unit_type} value = 0 }}"
        )
    insertion = "\n".join(commands) + "\n"
    return action[:line_start] + insertion + action[line_start:]


def update_action(action: str) -> str:
    requirement, divisions, brigades = queue_requirement(action)
    if requirement <= 0:
        return action
    updated = NEGATIVE_MANPOWER_RE.sub("", action)
    updated = re.sub(
        r"(?m)^[ \t]*command[ \t]*=",
        "\t\tcommand =",
        updated,
    )
    updated = add_queue_trigger(updated, requirement)
    updated = re.sub(
        rf"(?m)^[ \t]*#\s*{QUEUE_MARKER}\s*=",
        f"\t\t\t# {QUEUE_MARKER} =",
        updated,
    )
    updated = re.sub(
        rf"(?m)^(\t\t\t#\s*{QUEUE_MARKER}\s*=\s*\d+\r?\n)[ \t]*manpower\s*=",
        r"\1\t\t\tmanpower =",
        updated,
    )
    updated = add_advanced_unlocks(updated, divisions, brigades)
    return updated


def sync_decision_manpower(event: str) -> str:
    requirements: list[int] = []
    for _start, _end in block_spans(event, r"action_[a-d]", required_depth=1):
        action = event[_start:_end]
        triggers = block_spans(action, "trigger", required_depth=1)
        if not triggers:
            requirements.append(0)
            continue
        trigger = action[triggers[0][0] : triggers[0][1]]
        values = [int(value) for value in re.findall(r"\bmanpower\s*=\s*(\d+)", trigger, re.I)]
        requirements.append(max(values, default=0))

    decision_triggers = block_spans(event, "decision_trigger", required_depth=1)
    if not requirements or not decision_triggers:
        return event
    start, end = decision_triggers[0]
    decision_trigger = event[start:end]
    choices = block_spans(decision_trigger, "AND", required_depth=2)
    if len(choices) != len(requirements):
        return event

    updated = decision_trigger
    for (choice_start, choice_end), requirement in reversed(
        list(zip(choices, requirements))
    ):
        choice = updated[choice_start:choice_end]
        if re.search(r"\bmanpower\s*=", choice, re.I):
            replacement = re.sub(
                r"\bmanpower\s*=\s*\d+",
                f"manpower = {requirement}",
                choice,
                count=1,
                flags=re.I,
            )
        elif requirement > 0:
            closing = choice.rfind("}")
            replacement = choice[:closing].rstrip() + f" manpower = {requirement} " + choice[closing:]
        else:
            replacement = choice
        updated = updated[:choice_start] + replacement + updated[choice_end:]
    return event[:start] + updated + event[end:]


def update_file(path: pathlib.Path) -> bool:
    text = validator.read_text(path)
    spans = block_spans(text, r"action_[a-d]", required_depth=1)
    updated = text
    changed = False
    for start, end in reversed(spans):
        action = updated[start:end]
        replacement = update_action(action)
        if replacement != action:
            updated = updated[:start] + replacement + updated[end:]
            changed = True
    events = block_spans(updated, "event", required_depth=0)
    for start, end in reversed(events):
        event = updated[start:end]
        replacement = sync_decision_manpower(event)
        if replacement != event:
            updated = updated[:start] + replacement + updated[end:]
            changed = True
    if changed:
        path.write_text(updated, encoding="cp1252", errors="replace", newline="")
    return changed


def main() -> int:
    changed = [path.name for path in sorted(EVENT_DIR.glob("*.txt")) if update_file(path)]
    print(f"Applied V3.3 force-queue safety to {len(changed)} event module(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
