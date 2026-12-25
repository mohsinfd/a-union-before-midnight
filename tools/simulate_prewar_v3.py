#!/usr/bin/env python3
"""Deterministic static simulation of the five V3 prewar strategic routes.

This does not emulate Darkest Hour combat or daily production. It exercises the
dated event windows, flag graph, selected action costs and route outcomes through
the opening wartime programme, while the main validator checks engine-sensitive
province, unit, command and asset semantics.
"""

from __future__ import annotations

import argparse
import pathlib
import re
from collections import Counter
from dataclasses import dataclass

from analyze_economy import HISTORICAL_PATH, load_events, resource_delta, scenario_value
from apply_v31_balance import atom, find_blocks, top_level_events


SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]
MONTHS = {
    name: index
    for index, name in enumerate(
        (
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
            "november",
            "december",
        )
    )
}
YEARLY_EVENT_BUDGET = {
    1935: {"money": 500, "supplies": 1600, "manpower": 0},
    1936: {"money": 650, "supplies": 2000, "manpower": 4},
    1937: {"money": 800, "supplies": 2400, "manpower": 6},
    1938: {"money": 1000, "supplies": 3000, "manpower": 8},
    1939: {"money": 1200, "supplies": 3600, "manpower": 10},
    1940: {"money": 1400, "supplies": 4200, "manpower": 12},
}
ROUTES = {
    "allied": {
        "choices": [
            (9270400, "b"),
            (9270401, "a"),
            (9272000, "b"),
            (9272001, "b"),
            (9272002, "a"),
            (9270404, "a"),
            (9272003, "b"),
        ],
        "outcome": {"ind_v3_joined_allies", "ind_v3_allied_war_command"},
    },
    "german": {
        "choices": [
            (9270400, "b"),
            (9270401, "b"),
            (9272200, "a"),
            (9272201, "b"),
            (9270405, "a"),
            (9272204, "c"),
        ],
        "outcome": {"ind_v3_joined_axis", "ind_v3_axis_war_aims"},
    },
    "soviet": {
        "choices": [
            (9270400, "d"),
            (9270403, "a"),
            (9272400, "a"),
            (9272401, "b"),
            (9272402, "a"),
            (9270406, "a"),
            (9272403, "b"),
        ],
        "outcome": {"ind_v3_joined_comintern", "ind_v3_soviet_war_command"},
    },
    "non_aligned": {
        "choices": [
            (9270400, "a"),
            (9272600, "b"),
            (9272601, "b"),
            (9272602, "b"),
            (9272603, "b"),
            (9272604, "b"),
        ],
        "outcome": {"ind_v3_non_aligned", "ind_v3_nam_war_posture"},
    },
    "japanese": {
        "choices": [
            (9270400, "c"),
            (9270402, "a"),
            (9272202, "b"),
            (9272203, "b"),
            (9272210, "a"),
            (9272211, "b"),
            (9272212, "a"),
            (9270407, "a"),
            (9272205, "a"),
            (9272213, "a"),
        ],
        "outcome": {
            "ind_v3_joined_japan",
            "ind_v3_japanese_war_aims",
            "ind_v3_imphal_campaign",
        },
    },
}


@dataclass
class EventRecord:
    event_id: int
    path: pathlib.Path
    text: str
    date: tuple[int, int, int] | None
    deathdate: tuple[int, int, int] | None
    actions: dict[str, str]


def clean_preserving_length(text: str) -> str:
    return re.sub(
        r"#[^\r\n]*",
        lambda match: " " * len(match.group()),
        text,
    )


def brace_depth(text: str, position: int) -> int:
    depth = 0
    in_quote = False
    for index, char in enumerate(text[:position]):
        if char == '"' and (index == 0 or text[index - 1] != "\\"):
            in_quote = not in_quote
        elif not in_quote:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
    return depth


def direct_blocks(text: str, key: str, depth: int = 1):
    clean = clean_preserving_length(text)
    return [
        block
        for block in find_blocks(clean, key)
        if brace_depth(clean, block.start) == depth
    ]


def parse_date(block: str) -> tuple[int, int, int] | None:
    year = atom(block, "year")
    month = (atom(block, "month") or "").lower()
    day = atom(block, "day")
    if year is None or month not in MONTHS or day is None:
        return None
    return int(year), MONTHS[month], int(day)


def load_records(root: pathlib.Path) -> dict[int, EventRecord]:
    records: dict[int, EventRecord] = {}
    event_dir = root / "db" / "events" / "india_v3"
    for path in sorted(event_dir.glob("*.txt")):
        text = path.read_text(encoding="cp1252", errors="replace")
        for event in top_level_events(text):
            event_id = atom(event.text, "id")
            if event_id is None:
                continue
            dates = direct_blocks(event.text, "date")
            deaths = direct_blocks(event.text, "deathdate")
            actions = {}
            for letter in "abcd":
                blocks = direct_blocks(event.text, f"action_{letter}")
                if blocks:
                    actions[letter] = blocks[0].text
            records[int(event_id)] = EventRecord(
                event_id=int(event_id),
                path=path,
                text=event.text,
                date=parse_date(dates[0].text) if dates else None,
                deathdate=parse_date(deaths[0].text) if deaths else None,
                actions=actions,
            )
    return records


def flag_conditions(event: EventRecord) -> tuple[set[str], set[str], list[set[str]]]:
    required: set[str] = set()
    forbidden: set[str] = set()
    alternatives: list[set[str]] = []
    for key in ("trigger", "decision"):
        for condition in direct_blocks(event.text, key):
            body = clean_preserving_length(condition.text)
            not_blocks = find_blocks(body, "NOT")
            for block in not_blocks:
                forbidden.update(
                    match.group(1).lower()
                    for match in re.finditer(r"\bflag\s*=\s*(ind_v3_[a-z0-9_]+)", block.text, re.I)
                )
            mutable = list(body)
            for block in not_blocks:
                mutable[block.start : block.end] = " " * (block.end - block.start)
            without_not = "".join(mutable)
            or_blocks = find_blocks(without_not, "OR")
            for block in or_blocks:
                flag_options = {
                    match.group(1).lower()
                    for match in re.finditer(
                        r"\bflag\s*=\s*(ind_v3_[a-z0-9_]+)",
                        block.text,
                        re.I,
                    )
                }
                has_external_option = bool(
                    re.search(r"\b(?:event|war|exists|control|owned)\s*=", block.text, re.I)
                )
                if flag_options and not has_external_option:
                    alternatives.append(flag_options)
                mutable[block.start : block.end] = " " * (block.end - block.start)
            positive = "".join(mutable)
            required.update(
                match.group(1).lower()
                for match in re.finditer(r"\bflag\s*=\s*(ind_v3_[a-z0-9_]+)", positive, re.I)
            )
    return required, forbidden, alternatives


def apply_action_flags(flags: set[str], action: str) -> None:
    for command in find_blocks(action, "command"):
        command_type = (atom(command.text, "type") or "").lower()
        flag = (atom(command.text, "which") or "").lower()
        if command_type == "setflag" and flag.startswith("ind_v3_"):
            flags.add(flag)
        elif command_type == "clrflag" and flag.startswith("ind_v3_"):
            flags.discard(flag)


def historical_opening_delta(root: pathlib.Path) -> dict[str, int]:
    events = load_events(root)
    total = {"money": 0, "supplies": 0, "manpower": 0}
    for event_id, letter in HISTORICAL_PATH.items():
        delta = resource_delta(events[event_id]["actions"][letter])
        for key in total:
            total[key] += delta[key]
    return total


def simulate_route(
    route_name: str,
    specification: dict,
    records: dict[int, EventRecord],
    opening: dict[str, int],
) -> tuple[list[str], dict[str, int], tuple[int, int, int]]:
    errors: list[str] = []
    resources = dict(opening)
    flags = {"ind_v3_constitution", "ind_v3_integrated"}
    current_date = (1934, MONTHS["december"], 29)
    budgeted_through = 1934

    for event_id, letter in specification["choices"]:
        event = records.get(event_id)
        if not event:
            errors.append(f"{route_name}: missing event {event_id}.")
            continue
        if letter not in event.actions:
            errors.append(f"{route_name}: event {event_id} has no action_{letter}.")
            continue
        target_date = max(current_date, event.date or current_date)
        for year in range(budgeted_through + 1, target_date[0] + 1):
            budget = YEARLY_EVENT_BUDGET.get(year, {})
            for key in resources:
                resources[key] += budget.get(key, 0)
        budgeted_through = max(budgeted_through, target_date[0])
        if event.deathdate is not None and target_date > event.deathdate:
            errors.append(
                f"{route_name}: event {event_id} becomes reachable at {target_date} "
                f"after its deathdate {event.deathdate}."
            )
        required, forbidden, alternatives = flag_conditions(event)
        missing = required - flags
        conflicts = forbidden & flags
        if missing:
            errors.append(f"{route_name}: event {event_id} lacks flags {sorted(missing)}.")
        if conflicts:
            errors.append(f"{route_name}: event {event_id} is blocked by flags {sorted(conflicts)}.")
        for options in alternatives:
            if not options & flags:
                errors.append(
                    f"{route_name}: event {event_id} lacks one of the alternative flags "
                    f"{sorted(options)}."
                )

        action = event.actions[letter]
        delta = resource_delta(action)
        for key in resources:
            resources[key] += delta[key]
        if resources["money"] < 250:
            errors.append(f"{route_name}: event {event_id} leaves only {resources['money']} money.")
        if resources["supplies"] < 500:
            errors.append(f"{route_name}: event {event_id} leaves only {resources['supplies']} supplies.")
        if resources["manpower"] < 50:
            errors.append(f"{route_name}: event {event_id} leaves only {resources['manpower']} manpower.")
        apply_action_flags(flags, action)
        current_date = target_date

    missing_outcomes = specification["outcome"] - flags
    if missing_outcomes:
        errors.append(f"{route_name}: missing final flags {sorted(missing_outcomes)}.")
    return errors, resources, current_date


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=SOURCE_ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    records = load_records(root)
    errors: list[str] = []

    for event in records.values():
        if event.date and event.deathdate and event.date > event.deathdate:
            errors.append(f"Event {event.event_id} starts after its deathdate.")

    cadence = Counter(
        event.date[0]
        for event in records.values()
        if event.date and 1933 <= event.date[0] <= 1939
    )
    cadence_floors = {
        1933: 12,
        1934: 10,
        1935: 10,
        1936: 10,
        1937: 18,
        1938: 18,
        1939: 18,
    }
    for year, floor in cadence_floors.items():
        if cadence[year] < floor:
            errors.append(f"{year} has only {cadence[year]} dated events; expected at least {floor}.")

    world_ids = set(range(9270450, 9270457))
    for event_id in world_ids:
        event = records.get(event_id)
        if not event:
            errors.append(f"Missing global-reaction event {event_id}.")
            continue
        for letter, action in event.actions.items():
            if not any(
                (atom(command.text, "type") or "").lower()
                in {"relation", "belligerence", "guarantee", "alliance", "access"}
                for command in find_blocks(action, "command")
            ):
                errors.append(f"Global-reaction event {event_id} action_{letter} has no diplomatic impact.")

    japan_text = (root / "db" / "events" / "india_v3" / "45_japan.txt").read_text(
        encoding="cp1252",
        errors="replace",
    )
    axis_text = (root / "db" / "events" / "india_v3" / "42_axis.txt").read_text(
        encoding="cp1252",
        errors="replace",
    )
    if re.search(r"\balliance\s+which\s*=\s*GER\b|ind_v3_axis_orientation", japan_text, re.I):
        errors.append("The Japanese strategic universe leaks into Germany's Axis path.")
    if re.search(r"\balliance\s+which\s*=\s*JAP\b|ind_v3_japanese_orientation", axis_text, re.I):
        errors.append("The German strategic universe leaks into Japan's path.")

    scenario = (root / "scenarios" / "1933" / "british raj.inc").read_text(
        encoding="cp1252",
        errors="replace",
    )
    opening = {
        "money": scenario_value(scenario, "money"),
        "supplies": scenario_value(scenario, "supplies"),
        "manpower": scenario_value(scenario, "manpower"),
    }
    for key, delta in historical_opening_delta(root).items():
        opening[key] += delta

    print("India Mod V3 deterministic prewar simulation")
    print(
        f"  Post-opening ledger: {opening['money']} money, "
        f"{opening['supplies']} supplies, {opening['manpower']} manpower"
    )
    print("  Dated-event cadence: " + ", ".join(f"{year}={cadence[year]}" for year in range(1933, 1940)))
    for route_name, specification in ROUTES.items():
        route_errors, resources, reached = simulate_route(
            route_name,
            specification,
            records,
            opening,
        )
        errors.extend(route_errors)
        print(
            f"  {route_name:11s}: reached {reached[0]}-{reached[1] + 1:02d}; "
            f"{resources['money']} money, {resources['supplies']} supplies, "
            f"{resources['manpower']} manpower"
        )
    print(f"  Global crisis reactions: {len(world_ids)}")
    print("  Japan/Germany path separation: enforced")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print("PREWAR SIMULATION FAILED")
        return 1
    print("PREWAR SIMULATION PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
