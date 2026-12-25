#!/usr/bin/env python3
"""Apply the idempotent India Mod V3.1 economy and affordability pass."""

from __future__ import annotations

import pathlib
import re
from dataclasses import dataclass


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
GENERIC_DECISIONS = ROOT / "db" / "events" / "generic_decisions.txt"
MARKER = "# India Mod V3.1 economy pass"
REACHABILITY_BEGIN = "# V3_ACTION_REACHABILITY_BEGIN"
REACHABILITY_END = "# V3_ACTION_REACHABILITY_END"
QUEUE_MARKER = "V3_QUEUE_MANPOWER"

MONEY_SCALE = {
    1933: 0.30,
    1934: 0.35,
    1935: 0.45,
    1936: 0.50,
    1937: 0.55,
    1938: 0.60,
    1939: 0.65,
    1940: 0.70,
    1941: 0.72,
    1942: 0.74,
    1943: 0.76,
    1944: 0.78,
}
SUPPLY_SCALE = {
    1933: 0.35,
    1934: 0.35,
    1935: 0.45,
    1936: 0.50,
    1937: 0.55,
    1938: 0.60,
    1939: 0.65,
    1940: 0.70,
    1941: 0.72,
    1942: 0.74,
    1943: 0.76,
    1944: 0.78,
}

# These branches exchange fiscal cost for political, doctrinal, or strategic
# consequences. They prevent every early event from being a price ladder.
MONEY_OVERRIDES = {
    (9270001, "c"): 150,
    (9271000, "b"): 0,
    (9271302, "b"): 200,
    (9270102, "c"): 0,
    (9271303, "b"): 0,
    (9271400, "b"): 0,
    (9270300, "a"): 0,
    (9271001, "b"): 0,
    (9271100, "b"): 0,
    # 1935: private capital, exports, and limited programmes.
    (9271305, "b"): 0,
    (9271306, "b"): 0,
    (9270202, "c"): 0,
    (9271402, "b"): 0,
    (9271403, "b"): 150,
    (9270301, "c"): 0,
    (9270302, "b"): 0,
    (9271002, "b"): 0,
    (9271101, "b"): 0,
    (9270410, "a"): 0,
    # 1936: provincial finance, concentrated programmes, and restraint.
    (9271307, "b"): 0,
    (9271308, "b"): 0,
    (9270203, "c"): 0,
    (9271404, "b"): 0,
    (9271003, "a"): 0,
    (9271102, "b"): 0,
    (9271205, "b"): 0,
    (9271206, "c"): 0,
    (9270400, "a"): 0,
    # 1937: foreign credit, endowments, and deliberately limited forces.
    (9271309, "b"): 150,
    (9270204, "b"): 250,
    (9270303, "c"): 0,
    (9271004, "b"): 0,
    (9271005, "b"): 0,
    (9271103, "c"): 0,
    (9271207, "b"): 0,
    (9272000, "b"): 0,
    (9272200, "a"): 0,
    (9272202, "a"): 0,
    (9272400, "a"): 0,
    (9272600, "b"): 0,
    # 1938: limited social programmes and commercially backed diplomacy.
    (9271310, "b"): 0,
    (9271311, "b"): 0,
    (9272001, "b"): 0,
    (9272201, "b"): 0,
    (9272402, "a"): 150,
    (9272602, "b"): 0,
}


@dataclass
class Block:
    text: str
    start: int
    end: int


def find_blocks(text: str, key: str) -> list[Block]:
    pattern = re.compile(rf"\b{re.escape(key)}\s*=\s*\{{", re.I)
    blocks: list[Block] = []
    for match in pattern.finditer(text):
        opening = text.find("{", match.start(), match.end())
        depth = 1
        cursor = opening + 1
        in_quote = False
        while cursor < len(text) and depth:
            char = text[cursor]
            if char == '"' and text[cursor - 1] != "\\":
                in_quote = not in_quote
            elif not in_quote:
                if char == "#":
                    newline = text.find("\n", cursor)
                    cursor = len(text) if newline == -1 else newline
                    continue
                if char == "{":
                    depth += 1
                elif char == "}":
                    depth -= 1
            cursor += 1
        if depth == 0:
            blocks.append(Block(text[match.start() : cursor], match.start(), cursor))
    return blocks


def top_level_events(text: str) -> list[Block]:
    all_events = find_blocks(text, "event")
    result: list[Block] = []
    for event in all_events:
        prefix = text[: event.start]
        depth = prefix.count("{") - prefix.count("}")
        if depth == 0:
            result.append(event)
    return result


def atom(text: str, key: str) -> str | None:
    match = re.search(rf"\b{re.escape(key)}\s*=\s*([A-Za-z0-9_.-]+)", text, re.I)
    return match.group(1) if match else None


def rounded_cost(value: int, factor: float, step: int) -> int:
    magnitude = abs(value) * factor
    rounded = int(magnitude / step + 0.5) * step
    return -max(step, rounded)


def replace_value(command: str, value: int) -> str:
    return re.sub(
        r"(\bvalue\s*=\s*)-?\d+(?:\.\d+)?",
        rf"\g<1>{value}",
        command,
        count=1,
        flags=re.I,
    )


def scale_action(action: str, event_id: int, letter: str, year: int) -> str:
    replacements: list[tuple[int, int, str]] = []
    override = MONEY_OVERRIDES.get((event_id, letter))
    for command in find_blocks(action, "command"):
        command_type = (atom(command.text, "type") or "").lower()
        raw_value = atom(command.text, "value")
        if command_type not in {"money", "supplies"} or raw_value is None:
            continue
        try:
            value = int(float(raw_value))
        except ValueError:
            continue
        new_text = command.text
        if command_type == "money" and override is not None:
            if override == 0:
                new_text = ""
            else:
                new_text = replace_value(command.text, override)
            override = None
        elif value < 0 and command_type == "money" and year in MONEY_SCALE:
            new_text = replace_value(
                command.text,
                rounded_cost(value, MONEY_SCALE[year], 25),
            )
        elif value < 0 and command_type == "supplies" and year in SUPPLY_SCALE:
            new_text = replace_value(
                command.text,
                rounded_cost(value, SUPPLY_SCALE[year], 50),
            )
        if new_text != command.text:
            replacements.append((command.start, command.end, new_text))
    for start, end, replacement in reversed(replacements):
        action = action[:start] + replacement + action[end:]
    return action


def apply_money_override(action: str, event_id: int, letter: str) -> str:
    override = MONEY_OVERRIDES.get((event_id, letter))
    if override is None:
        return action
    replacements: list[tuple[int, int, str]] = []
    for command in find_blocks(action, "command"):
        if (atom(command.text, "type") or "").lower() != "money":
            continue
        replacement = "" if override == 0 else replace_value(command.text, override)
        if replacement != command.text:
            replacements.append((command.start, command.end, replacement))
        break
    for start, end, replacement in reversed(replacements):
        action = action[:start] + replacement + action[end:]
    return action


def resource_costs(action: str) -> dict[str, int]:
    costs = {"money": 0, "supplies": 0, "manpower": 0}
    type_to_key = {
        "money": "money",
        "supplies": "supplies",
        "manpowerpool": "manpower",
    }
    for command in find_blocks(action, "command"):
        command_type = (atom(command.text, "type") or "").lower()
        key = type_to_key.get(command_type)
        raw_value = atom(command.text, "value")
        if key is None or raw_value is None:
            continue
        try:
            value = int(float(raw_value))
        except ValueError:
            continue
        if value < 0:
            costs[key] += -value
    return costs


def queue_manpower_requirement(action: str) -> int:
    match = re.search(
        rf"#\s*{QUEUE_MARKER}\s*=\s*(\d+)",
        action,
        re.I,
    )
    return int(match.group(1)) if match else 0


def action_affordability_costs(action: str) -> dict[str, int]:
    costs = resource_costs(action)
    costs["manpower"] = max(costs["manpower"], queue_manpower_requirement(action))
    return costs


def affordability_trigger(
    costs: dict[str, int],
    indent: str = "\t\t",
    queue_manpower: int = 0,
) -> str:
    lines = [f"{indent}trigger = {{"]
    for key in ("money", "supplies", "manpower"):
        if costs[key]:
            if key == "manpower" and queue_manpower:
                lines.append(f"{indent}\t# {QUEUE_MARKER} = {queue_manpower}")
            lines.append(f"{indent}\t{key} = {costs[key]}")
    lines.append(f"{indent}}}")
    return "\n".join(lines)


def is_resource_only_trigger(trigger: str) -> bool:
    body = trigger[trigger.find("{") + 1 : trigger.rfind("}")]
    body = without_comments(body)
    body = re.sub(r"\b(money|supplies|manpower)\s*=\s*\d+", "", body, flags=re.I)
    return not body.strip()


def without_comments(text: str) -> str:
    return re.sub(r"#[^\r\n]*", "", text)


def rewrite_action_affordability(action: str) -> str:
    queue_manpower = queue_manpower_requirement(action)
    costs = action_affordability_costs(action)
    triggers = find_blocks(action, "trigger")
    if triggers:
        trigger = triggers[0]
        first_name = re.search(r"\bname\s*=", action, re.I)
        if (
            first_name is not None
            and trigger.start < first_name.start()
            and is_resource_only_trigger(trigger.text)
        ):
            line_start = action.rfind("\n", 0, trigger.start) + 1
            suffix = re.sub(
                r"^(?:[ \t]*\r?\n)+",
                "",
                action[trigger.end :],
            )
            action = action[:line_start] + suffix
    if not any(costs.values()):
        return action
    opening = action.find("{")
    newline = action.find("\n", opening)
    insertion = "\n" + affordability_trigger(
        costs,
        queue_manpower=queue_manpower,
    )
    return action[:newline] + insertion + action[newline:]


def rewrite_decision_trigger(trigger: str, action_costs: list[dict[str, int]]) -> str:
    trigger = re.sub(
        r"\n[ \t]*OR\s*=\s*\{\s*"
        r"(?:AND\s*=\s*\{\s*(?:(?:money|supplies|manpower)\s*=\s*\d+\s*)+\}\s*)+"
        r"\}\s*(?=\n|$)",
        "\n",
        trigger,
        flags=re.I,
    )
    trigger = "\n".join(
        line
        for line in trigger.splitlines()
        if not re.fullmatch(
            r"[ \t]*(money|supplies|manpower)\s*=\s*\d+[ \t]*",
            line,
            flags=re.I,
        )
    )
    if any(not any(cost.values()) for cost in action_costs):
        return trigger
    requirements = []
    for costs in action_costs:
        atoms = " ".join(
            f"{key} = {costs[key]}"
            for key in ("money", "supplies", "manpower")
            if costs[key]
        )
        requirements.append(f"\t\tAND = {{ {atoms} }}")
    affordability = "\n\tOR = {\n" + "\n".join(requirements) + "\n\t}\n"
    closing = trigger.rfind("}")
    return trigger[:closing].rstrip() + affordability + trigger[closing:]


def action_resource_gate(action: str) -> dict[str, int] | None:
    first_name = re.search(r"\bname\s*=", action, re.I)
    if first_name is None:
        return None
    for trigger in find_blocks(action, "trigger"):
        if trigger.start > first_name.start():
            continue
        if not is_resource_only_trigger(trigger.text):
            return None
        gate: dict[str, int] = {}
        for key in ("money", "supplies", "manpower"):
            match = re.search(rf"\b{key}\s*=\s*(\d+)", trigger.text, re.I)
            if match:
                gate[key] = int(match.group(1))
        return gate or None
    return None


def rewrite_regular_event_reachability(event: str) -> str:
    actions = []
    for letter in "abcd":
        blocks = find_blocks(event, f"action_{letter}")
        if blocks:
            actions.append(blocks[0].text)
    if not actions:
        return event

    event_triggers = find_blocks(event, "trigger")
    first_action = min(
        block.start
        for letter in "abcd"
        for block in find_blocks(event, f"action_{letter}")
    )
    top_trigger = next(
        (trigger for trigger in event_triggers if trigger.start < first_action),
        None,
    )
    if top_trigger is None:
        return event

    trigger_text = re.sub(
        rf"\n[ \t]*{re.escape(REACHABILITY_BEGIN)}.*?"
        rf"[ \t]*{re.escape(REACHABILITY_END)}[ \t]*",
        "",
        top_trigger.text,
        flags=re.I | re.S,
    )
    gates = [action_resource_gate(action) for action in actions]
    if all(gate is not None for gate in gates):
        requirements = []
        for gate in gates:
            atoms = " ".join(
                f"{key} = {gate[key]}"
                for key in ("money", "supplies", "manpower")
                if key in gate
            )
            requirements.append(f"\t\tAND = {{ {atoms} }}")
        block = (
            f"\n\t{REACHABILITY_BEGIN}\n"
            "\tOR = {\n"
            + "\n".join(requirements)
            + f"\n\t\t}}\n\t{REACHABILITY_END}\n"
        )
        closing = trigger_text.rfind("}")
        trigger_text = trigger_text[:closing].rstrip() + block + trigger_text[closing:]
    return event[: top_trigger.start] + trigger_text + event[top_trigger.end :]


def transform_event(event: str) -> str:
    event_id_text = atom(event, "id")
    date = find_blocks(event, "date")
    if event_id_text is None or not date:
        return event
    event_id = int(event_id_text)
    year_text = atom(date[0].text, "year")
    if year_text is None:
        return event
    year = int(year_text)

    action_replacements: list[tuple[int, int, str]] = []
    for letter in "abcd":
        actions = find_blocks(event, f"action_{letter}")
        if not actions:
            continue
        action = actions[0]
        scaled = scale_action(action.text, event_id, letter, year)
        action_replacements.append((action.start, action.end, scaled))
    for start, end, replacement in reversed(action_replacements):
        event = event[:start] + replacement + event[end:]

    if not find_blocks(event, "decision"):
        return rewrite_regular_event_reachability(event)

    action_replacements = []
    action_costs: list[dict[str, int]] = []
    for letter in "abcd":
        actions = find_blocks(event, f"action_{letter}")
        if not actions:
            continue
        action = actions[0]
        action_costs.append(action_affordability_costs(action.text))
        action_replacements.append(
            (action.start, action.end, rewrite_action_affordability(action.text))
        )
    for start, end, replacement in reversed(action_replacements):
        event = event[:start] + replacement + event[end:]

    triggers = find_blocks(event, "decision_trigger")
    if triggers:
        trigger = triggers[0]
        rewritten = rewrite_decision_trigger(trigger.text, action_costs)
        event = event[: trigger.start] + rewritten + event[trigger.end :]
    return event


def transform_file(path: pathlib.Path) -> bool:
    text = path.read_text(encoding="cp1252", errors="replace")
    if MARKER in text:
        replacements: list[tuple[int, int, str]] = []
        for event in top_level_events(text):
            event_id_text = atom(event.text, "id")
            if event_id_text is None:
                continue
            event_id = int(event_id_text)
            repaired = event.text
            action_replacements: list[tuple[int, int, str]] = []
            for letter in "abcd":
                actions = find_blocks(repaired, f"action_{letter}")
                if actions:
                    action = actions[0]
                    rewritten = apply_money_override(
                        action.text,
                        event_id,
                        letter,
                    )
                    action_replacements.append(
                        (action.start, action.end, rewritten)
                    )
            for start, end, replacement in reversed(action_replacements):
                repaired = repaired[:start] + replacement + repaired[end:]

            if find_blocks(repaired, "decision"):
                action_replacements = []
                costs = []
                for letter in "abcd":
                    actions = find_blocks(repaired, f"action_{letter}")
                    if not actions:
                        continue
                    action = actions[0]
                    rewritten = rewrite_action_affordability(action.text)
                    action_replacements.append(
                        (action.start, action.end, rewritten)
                    )
                for start, end, replacement in reversed(action_replacements):
                    repaired = repaired[:start] + replacement + repaired[end:]
                for letter in "abcd":
                    actions = find_blocks(repaired, f"action_{letter}")
                    if actions:
                        costs.append(action_affordability_costs(actions[0].text))
                triggers = find_blocks(repaired, "decision_trigger")
                if triggers:
                    trigger = triggers[0]
                    rewritten = rewrite_decision_trigger(trigger.text, costs)
                    repaired = (
                        repaired[: trigger.start]
                        + rewritten
                        + repaired[trigger.end :]
                    )
            else:
                repaired = rewrite_regular_event_reachability(repaired)
            if repaired != event.text:
                replacements.append((event.start, event.end, repaired))
        for start, end, replacement in reversed(replacements):
            text = text[:start] + replacement + text[end:]
        if replacements:
            path.write_text(text, encoding="cp1252")
        return bool(replacements)
    replacements: list[tuple[int, int, str]] = []
    for event in top_level_events(text):
        transformed = transform_event(event.text)
        if transformed != event.text:
            replacements.append((event.start, event.end, transformed))
    for start, end, replacement in reversed(replacements):
        text = text[:start] + replacement + text[end:]
    if not replacements:
        return False
    lines = text.splitlines()
    insert_at = 3 if len(lines) >= 3 else len(lines)
    lines.insert(insert_at, MARKER)
    path.write_text("\n".join(lines) + "\n", encoding="cp1252")
    return True


def block_generic_india_purge() -> bool:
    text = GENERIC_DECISIONS.read_text(encoding="cp1252", errors="strict")
    purge_start = text.find("#### Purge the Army")
    purge_end = text.find("#### Wargames", purge_start)
    if purge_start == -1 or purge_end == -1:
        raise RuntimeError("Could not locate the generic Purge the Army section.")
    section = text[purge_start:purge_end]
    if section.count("NOT = { country = IND }") >= 2:
        return False
    section = section.replace(
        "NOT = { country = SOV }\n",
        "NOT = { country = SOV }\n\t\tNOT = { country = IND }\n",
        2,
    )
    if section.count("NOT = { country = IND }") != 2:
        raise RuntimeError("Could not add both India exclusions to the generic purge.")
    text = text[:purge_start] + section + text[purge_end:]
    GENERIC_DECISIONS.write_text(text, encoding="cp1252")
    return True


def main() -> int:
    changed = []
    for path in sorted(EVENT_DIR.glob("*.txt")):
        if transform_file(path):
            changed.append(path.name)
    print(
        f"Applied V3.1 economy scaling and action affordability to "
        f"{len(changed)} event modules."
    )
    if changed:
        print("  " + ", ".join(changed))
    purge_changed = block_generic_india_purge()
    print(
        "Blocked IND from the generic purge."
        if purge_changed
        else "Generic IND purge exclusion already applied."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
