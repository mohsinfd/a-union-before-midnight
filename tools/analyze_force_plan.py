#!/usr/bin/env python3
"""Report and gate V3's 1933-1940 armed-forces expansion curve."""

from __future__ import annotations

import argparse
from collections import Counter
import pathlib
import re
import sys

import apply_v33_force_safety as force_safety
import validate_v3 as validator


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
SCENARIO = ROOT / "scenarios" / "1933" / "british raj.inc"

LAND = {
    "infantry",
    "cavalry",
    "motorized",
    "mechanized",
    "light_armor",
    "armor",
    "paratrooper",
    "marine",
    "bergsjaeger",
    "garrison",
    "hq",
    "militia",
    "d_05",
}
AIR = {
    "interceptor",
    "multi_role",
    "cas",
    "strategic_bomber",
    "tactical_bomber",
    "naval_bomber",
    "transport_plane",
    "flying_bomb",
    "flying_rocket",
}
NAVY = {
    "battleship",
    "carrier",
    "light_carrier",
    "escort_carrier",
    "destroyer",
    "light_cruiser",
    "heavy_cruiser",
    "battlecruiser",
    "submarine",
    "nuclear_submarine",
    "transport",
}
SERVICES = {"land": LAND, "air": AIR, "navy": NAVY}
INSTITUTION_MODULES = {
    "12_society.txt",
    "30_military.txt",
    "31_air_force.txt",
    "32_navy.txt",
    "33_command_research.txt",
}
WARTIME_MODULES = {"50_wartime.txt"}
PATH_MODULES = {
    "Allied": {"41_allied.txt"},
    "Axis": {"42_axis.txt"},
    "Soviet": {"43_soviet.txt"},
    "Non-aligned": {"44_non_aligned.txt"},
}


def command_units(command: str) -> Counter[str]:
    result: Counter[str] = Counter()
    command_type = (validator.atom(command, "type") or "").lower()
    if command_type == "build_division":
        unit_type = (validator.atom(command, "which") or "").lower()
        if unit_type:
            # Darkest Hour's `when` field is the serial count. The command
            # requires enough manpower for every queued formation.
            result[unit_type] += validator.integer(command, "when") or 1
    elif command_type == "add_division":
        unit_type = (validator.atom(command, "value") or "").lower()
        if unit_type:
            result[unit_type] += 1
    return result


def action_units(action: str) -> Counter[str]:
    result: Counter[str] = Counter()
    for command in validator.find_blocks(action, "command"):
        result.update(command_units(command.text))
    return result


def event_actions(path: pathlib.Path, end_year: int = 1940) -> list[list[Counter[str]]]:
    result: list[list[Counter[str]]] = []
    for event in validator.find_top_level_blocks(validator.read_text(path), "event"):
        dates = validator.find_blocks(event.text, "date")
        year = validator.integer(dates[0].text, "year") if dates else None
        if year is None or year > end_year:
            continue
        actions = []
        for letter in "abcd":
            blocks = validator.find_blocks(event.text, f"action_{letter}")
            if blocks:
                actions.append(action_units(blocks[0].text))
        if actions:
            result.append(actions)
    return result


def module_range(names: set[str]) -> dict[str, tuple[int, int]]:
    totals = {service: [0, 0] for service in SERVICES}
    for name in names:
        for actions in event_actions(EVENT_DIR / name):
            for service, unit_types in SERVICES.items():
                choices = [sum(action[unit_type] for unit_type in unit_types) for action in actions]
                totals[service][0] += min(choices)
                totals[service][1] += max(choices)
    return {service: (values[0], values[1]) for service, values in totals.items()}


def starting_force() -> Counter[str]:
    text = validator.read_text(SCENARIO)
    countries = validator.find_top_level_blocks(text, "country")
    result: Counter[str] = Counter()
    if not countries:
        return result
    for division in validator.find_blocks(countries[0].text, "division"):
        clean = re.sub(r"\bid\s*=\s*\{[^}]*\}", "", division.text, flags=re.I | re.S)
        unit_type = (validator.atom(clean, "type") or "").lower()
        if unit_type:
            result[unit_type] += 1
    return result


def format_range(values: dict[str, tuple[int, int]]) -> str:
    return ", ".join(f"{service} {low}-{high}" for service, (low, high) in values.items())


def queue_safety_errors() -> list[str]:
    errors: list[str] = []
    for path in sorted(EVENT_DIR.glob("*.txt")):
        text = validator.read_text(path)
        for event in validator.find_top_level_blocks(text, "event"):
            event_id = validator.integer(event.text, "id")
            for letter in "abcd":
                actions = validator.find_blocks(event.text, f"action_{letter}")
                if not actions:
                    continue
                action = actions[0]
                required, divisions, brigades = force_safety.queue_requirement(action.text)
                if required <= 0:
                    continue
                triggers = validator.find_blocks(action.text, "trigger")
                requirements = (
                    [
                        int(value)
                        for value in re.findall(
                            r"\bmanpower\s*=\s*(\d+)", triggers[0].text, re.I
                        )
                    ]
                    if triggers
                    else []
                )
                if not requirements or max(requirements) < required:
                    errors.append(
                        f"{path.name} event {event_id} action {letter} requires "
                        f"{required} manpower for its serials but is gated at "
                        f"{max(requirements, default=0)}."
                    )
                for command in validator.find_blocks(action.text, "command"):
                    if (
                        (validator.atom(command.text, "type") or "").lower()
                        == "manpowerpool"
                    ):
                        value = validator.atom(command.text, "value") or "0"
                        if re.fullmatch(r"-\d+(?:\.\d+)?", value):
                            errors.append(
                                f"{path.name} event {event_id} action {letter} "
                                "double-charges manpower before creating a serial."
                            )
                advanced = (divisions & force_safety.ADVANCED_DIVISIONS) | (
                    brigades & force_safety.ADVANCED_BRIGADES
                )
                for unit_type in sorted(advanced):
                    activated = re.search(
                        rf"\btype\s*=\s*activate_unit_type\s+which\s*=\s*"
                        rf"{re.escape(unit_type)}\b",
                        action.text,
                        re.I,
                    )
                    model = re.search(
                        rf"\btype\s*=\s*new_model\s+which\s*=\s*"
                        rf"{re.escape(unit_type)}\s+value\s*=\s*0\b",
                        action.text,
                        re.I,
                    )
                    if not activated or not model:
                        errors.append(
                            f"{path.name} event {event_id} action {letter} queues "
                            f"{unit_type} without explicitly enabling model 0."
                        )
    return errors


def main() -> int:
    global ROOT, EVENT_DIR, SCENARIO

    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    args = parser.parse_args()

    ROOT = args.root.resolve()
    EVENT_DIR = ROOT / "db" / "events" / "india_v3"
    SCENARIO = ROOT / "scenarios" / "1933" / "british raj.inc"
    force_safety.ROOT = ROOT
    force_safety.EVENT_DIR = EVENT_DIR

    start = starting_force()
    institutions = module_range(INSTITUTION_MODULES)
    wartime = module_range(WARTIME_MODULES)
    path_ranges = {name: module_range(files) for name, files in PATH_MODULES.items()}

    modern_start = sum(start[unit] for unit in LAND - {"militia"})
    militia_equivalent = start["militia"] // 2
    effective_start = modern_start + militia_equivalent
    land_low = effective_start + institutions["land"][0] + wartime["land"][0]
    land_high = effective_start + institutions["land"][1] + wartime["land"][1]
    air_low = institutions["air"][0] + wartime["air"][0]
    air_high = institutions["air"][1] + wartime["air"][1]
    navy_low = institutions["navy"][0] + wartime["navy"][0]
    navy_high = institutions["navy"][1] + wartime["navy"][1]

    navy_text = validator.read_text(EVENT_DIR / "32_navy.txt")
    required_fleets = {"Arabian Sea Fleet", "Bay of Bengal Fleet", "Indian Ocean Fleet"}
    missing_fleets = sorted(name for name in required_fleets if name not in navy_text)
    core_range = [0, 0]
    for event in validator.find_top_level_blocks(navy_text, "event"):
        if validator.integer(event.text, "id") not in {9271104, 9271105, 9271107}:
            continue
        actions = [
            blocks[0]
            for letter in "abcd"
            if (blocks := validator.find_blocks(event.text, f"action_{letter}"))
        ]
        choices = [sum(action_units(action.text).values()) for action in actions]
        core_range[0] += min(choices)
        core_range[1] += max(choices)
    carrier_types = {"carrier", "light_carrier", "escort_carrier"}
    carrier_ranges = {}
    for end_year in (1940, 1942):
        carrier_range = [0, 0]
        for actions in event_actions(EVENT_DIR / "32_navy.txt", end_year=end_year):
            choices = [sum(action[unit_type] for unit_type in carrier_types) for action in actions]
            carrier_range[0] += min(choices)
            carrier_range[1] += max(choices)
        carrier_ranges[end_year] = carrier_range

    print(f"Starting force: {sum(start.values())} formations {dict(sorted(start.items()))}")
    print(
        f"Starting effective land estimate: {effective_start} "
        f"({modern_start} regular plus {start['militia']} militia at half weight)"
    )
    print(f"1933-1940 institutions: {format_range(institutions)}")
    print(f"1939-1940 wartime mobilization: {format_range(wartime)}")
    for name, values in path_ranges.items():
        print(f"{name} path bonus through 1940: {format_range(values)}")
    print(f"Event-supported effective land range before normal queues/path bonus: {land_low}-{land_high}")
    print(f"Event-supported air-wing range before normal queues/path bonus: {air_low}-{air_high}")
    print(f"Event-supported naval formation range before normal queues/path bonus: {navy_low}-{navy_high}")
    print(f"Three named task-force cores commission {core_range[0]}-{core_range[1]} combat hull formations.")
    print(
        "Naval aviation ships commissioned by the three-fleet plan: "
        f"{carrier_ranges[1940][0]}-{carrier_ranges[1940][1]} by 1940, "
        f"{carrier_ranges[1942][0]}-{carrier_ranges[1942][1]} by 1942"
    )

    errors = queue_safety_errors()
    if land_high < 70 or land_low < 60:
        errors.append("The 1940 land-force curve cannot support the intended 70-90 division campaign.")
    if not 10 <= air_low <= 16 or not 12 <= air_high <= 22:
        errors.append("The air-force curve does not bracket the intended 12-16 wing campaign.")
    if navy_low < 14 or core_range[0] < 11:
        errors.append("The naval expansion is too small to sustain three operational commands.")
    if (
        carrier_ranges[1940][0] != 0
        or carrier_ranges[1940][1] > 2
        or carrier_ranges[1942][0] < 1
        or carrier_ranges[1942][1] > 3
    ):
        errors.append(
            "The naval plan must permit a carrier-free submarine branch in 1940, "
            "cap aviation ships at two in 1940 and guarantee one by 1942."
        )
    if missing_fleets:
        errors.append(f"The naval plan is missing named fleets: {missing_fleets}.")

    if errors:
        for message in errors:
            print(f"ERROR: {message}")
        return 1
    print("FORCE PLAN GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
