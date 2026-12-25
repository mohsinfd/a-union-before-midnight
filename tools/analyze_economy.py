#!/usr/bin/env python3
"""Report and gate the V3.1 fiscal, affordability, and research economy."""

from __future__ import annotations

import argparse
import csv
import pathlib
import re
import sys
from collections import Counter, defaultdict

from apply_v31_balance import (
    atom,
    find_blocks,
    is_resource_only_trigger,
    resource_costs,
    top_level_events,
)


SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY = SOURCE_ROOT / "tools" / "data" / "provinces.csv"
RESOURCE_KEYS = ("money", "supplies", "manpower")
HISTORICAL_PATH = {
    9270000: "a",
    9270002: "a",
    9270001: "a",
    9270100: "b",
    9270101: "b",
    9271000: "a",
    9271200: "a",
    9271201: "a",
    9271300: "a",
    9271301: "a",
    9271302: "a",
    9271303: "b",
    9271400: "a",
}
REQUIRED_FALLBACKS = {
    9270700,
    9270701,
    9270702,
    9270703,
    9270704,
    9270705,
    9270710,
    9270711,
    9270712,
    9270713,
    9270714,
    9270790,
    9270791,
    9270792,
    9270793,
    9270794,
    9270795,
    9270796,
}


def integer(text: str, key: str) -> int | None:
    raw = atom(text, key)
    if raw is None:
        return None
    try:
        return int(float(raw))
    except ValueError:
        return None


def resource_delta(action: str) -> dict[str, int]:
    deltas = {key: 0 for key in RESOURCE_KEYS}
    command_keys = {
        "money": "money",
        "supplies": "supplies",
        "manpowerpool": "manpower",
    }
    for command in find_blocks(action, "command"):
        key = command_keys.get((atom(command.text, "type") or "").lower())
        value = integer(command.text, "value")
        if key is not None and value is not None:
            deltas[key] += value
    return deltas


def effective_resource_costs(action: str) -> dict[str, int]:
    costs = resource_costs(action)
    queue = re.search(r"#\s*V3_QUEUE_MANPOWER\s*=\s*(\d+)", action, re.I)
    if queue:
        costs["manpower"] = max(costs["manpower"], int(queue.group(1)))
    return costs


def scenario_value(text: str, key: str) -> int:
    match = re.search(rf"(?m)^\s*{re.escape(key)}\s*=\s*(-?\d+)", text, re.I)
    if not match:
        raise ValueError(f"Scenario does not define {key}.")
    return int(match.group(1))


def starting_ic(root: pathlib.Path, scenario: str) -> int:
    match = re.search(
        r"\bownedprovinces\s*=\s*\{([^}]*)\}",
        scenario,
        re.I | re.S,
    )
    if not match:
        raise ValueError("Scenario does not define ownedprovinces.")
    owned = set(map(int, re.findall(r"\b\d+\b", match.group(1))))
    total = 0
    with REGISTRY.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["province_id"]) in owned:
                total += int(float(row["ic"]))
    return total


def misc_setting(text: str, label: str) -> int:
    match = re.search(
        rf"(?m)^\s*#\s*{re.escape(label)}[^\r\n]*\r?\n\s*(\d+)",
        text,
        re.I,
    )
    if not match:
        raise ValueError(f"misc.txt setting not found: {label}")
    return int(match.group(1))


def action_requirement(action: str) -> dict[str, int]:
    name = re.search(r"\bname\s*=", action, re.I)
    for trigger in find_blocks(action, "trigger"):
        if (
            name is not None
            and trigger.start < name.start()
            and is_resource_only_trigger(trigger.text)
        ):
            return {
                key: integer(trigger.text, key) or 0
                for key in RESOURCE_KEYS
            }
    return {key: 0 for key in RESOURCE_KEYS}


def decision_requirements(trigger: str) -> list[dict[str, int]]:
    requirements = []
    for conjunction in find_blocks(trigger, "AND"):
        if is_resource_only_trigger(conjunction.text):
            requirements.append(
                {
                    key: integer(conjunction.text, key) or 0
                    for key in RESOURCE_KEYS
                }
            )
    return requirements


def load_events(root: pathlib.Path) -> dict[int, dict]:
    events: dict[int, dict] = {}
    for path in sorted((root / "db" / "events" / "india_v3").glob("*.txt")):
        text = path.read_text(encoding="cp1252", errors="replace")
        for event in top_level_events(text):
            event_id = integer(event.text, "id")
            if event_id is None:
                continue
            actions = {}
            for letter in "abcd":
                blocks = find_blocks(event.text, f"action_{letter}")
                if blocks:
                    actions[letter] = blocks[0].text
            dates = find_blocks(event.text, "date")
            year = integer(dates[0].text, "year") if dates else None
            decision = find_blocks(event.text, "decision")
            decision_trigger = find_blocks(event.text, "decision_trigger")
            events[event_id] = {
                "path": path,
                "text": event.text,
                "actions": actions,
                "year": year,
                "decision": bool(decision),
                "decision_trigger": (
                    decision_trigger[0].text if decision_trigger else None
                ),
            }
    return events


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=SOURCE_ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    errors: list[str] = []

    scenario_path = root / "scenarios" / "1933" / "british raj.inc"
    scenario = scenario_path.read_text(encoding="cp1252", errors="replace")
    money = scenario_value(scenario, "money")
    supplies = scenario_value(scenario, "supplies")
    ic = starting_ic(root, scenario)

    misc = (root / "db" / "misc.txt").read_text(
        encoding="cp1252",
        errors="replace",
    )
    max_teams = misc_setting(misc, "Max active tech teams at a time")
    min_teams = misc_setting(misc, "Min active tech teams at a time")
    ic_per_team = misc_setting(misc, "Required IC for each tech team above the min")
    active_teams = min(max_teams, min_teams + ic // ic_per_team)

    events = load_events(root)
    missing_fallbacks = sorted(REQUIRED_FALLBACKS - events.keys())
    if missing_fallbacks:
        errors.append(f"Missing V3.1 fallback events: {missing_fallbacks}")
    stabilization = events.get(9270790)
    if stabilization is not None:
        stabilization_trigger = find_blocks(stabilization["text"], "trigger")
        trigger_text = stabilization_trigger[0].text if stabilization_trigger else ""
        has_critical_cash_gate = re.search(
            r"NOT\s*=\s*\{\s*money\s*=\s*100\s*\}",
            trigger_text,
            re.I,
        )
        has_critical_supply_gate = re.search(
            r"NOT\s*=\s*\{\s*supplies\s*=\s*500\s*\}",
            trigger_text,
            re.I,
        )
        has_one_time_flag = re.search(
            r"NOT\s*=\s*\{\s*flag\s*=\s*ind_v31_fiscal_stabilization\s*\}",
            trigger_text,
            re.I,
        )
        if not (
            has_critical_cash_gate
            and has_critical_supply_gate
            and has_one_time_flag
        ):
            errors.append(
                "Fiscal stabilization must require critically low cash and supplies "
                "and remain a one-time rescue."
            )
        if re.search(r"\bevent\s*=", trigger_text, re.I):
            errors.append(
                "Fiscal stabilization cannot depend on a persistent event history."
            )

    path_delta = {key: 0 for key in RESOURCE_KEYS}
    missing_path = []
    for event_id, letter in HISTORICAL_PATH.items():
        event = events.get(event_id)
        if event is None or letter not in event["actions"]:
            missing_path.append(f"{event_id}:{letter}")
            continue
        delta = resource_delta(event["actions"][letter])
        for key in RESOURCE_KEYS:
            path_delta[key] += delta[key]
    if missing_path:
        errors.append(f"Missing historical-path actions: {missing_path}")

    annual: dict[int, list[list[dict[str, int]]]] = defaultdict(list)
    affordability_mismatches = []
    high_research = []
    for event_id, event in events.items():
        action_cost_list = []
        for letter, action in event["actions"].items():
            costs = effective_resource_costs(action)
            action_cost_list.append(costs)
            if event["decision"]:
                requirement = action_requirement(action)
                if costs != requirement:
                    affordability_mismatches.append(
                        f"{event_id}:{letter} costs {costs}, trigger {requirement}"
                    )
            if event["year"] is not None and event["year"] < 1941:
                for command in find_blocks(action, "command"):
                    if (atom(command.text, "type") or "").lower() != "research_mod":
                        continue
                    value = integer(command.text, "value") or 0
                    if value > 8:
                        high_research.append(f"{event_id}:{letter}={value}")
        if event["year"] is not None and action_cost_list:
            annual[event["year"]].append(action_cost_list)

        if event["decision"] and event["decision_trigger"] is not None:
            expected = [
                tuple(cost[key] for key in RESOURCE_KEYS)
                for cost in action_cost_list
                if any(cost.values())
            ]
            actual = [
                tuple(requirement[key] for key in RESOURCE_KEYS)
                for requirement in decision_requirements(
                    event["decision_trigger"]
                )
            ]
            if len(expected) == len(action_cost_list):
                if Counter(expected) != Counter(actual):
                    affordability_mismatches.append(
                        f"{event_id}:decision expected {expected}, found {actual}"
                    )
            elif actual:
                affordability_mismatches.append(
                    f"{event_id}:decision has a free action but retains {actual}"
                )

    if affordability_mismatches:
        errors.extend(
            f"Affordability mismatch: {item}"
            for item in affordability_mismatches
        )
    if high_research:
        errors.append(
            "Pre-1941 single-action research modifiers exceed 8: "
            + ", ".join(high_research)
        )

    if money < 2000:
        errors.append(f"Starting money {money} is below the 2000 sovereign-reserve floor.")
    if supplies < 3500:
        errors.append(f"Starting supplies {supplies} are below the 3500 readiness floor.")
    if ic != 39:
        errors.append(f"Starting provincial IC should be 39, found {ic}.")
    if active_teams != 3:
        errors.append(f"Starting tech-team slots should be 3, found {active_teams}.")
    if money + path_delta["money"] < 600:
        errors.append(
            "Historical 1933-early-1934 path leaves less than 600 money "
            "for research and trade."
        )
    if supplies + path_delta["supplies"] < 1000:
        errors.append(
            "Historical 1933-early-1934 path leaves less than 1000 supplies "
            "for force readiness."
        )

    print("India Mod V3.1 economy analysis")
    print(
        f"  Start: {ic} IC, {active_teams} tech slots, "
        f"{money} money, {supplies} supplies"
    )
    print(
        "  Historical 1933-early-1934 path delta: "
        f"{path_delta['money']:+d} money, "
        f"{path_delta['supplies']:+d} supplies, "
        f"{path_delta['manpower']:+d} manpower"
    )
    print("  Events with no cash-free action:")
    for year in range(1933, 1941):
        rows = annual.get(year, [])
        if not rows:
            continue
        all_paid = sum(
            all(action["money"] > 0 for action in actions)
            for actions in rows
        )
        ratio = all_paid / len(rows)
        print(f"    {year}: {all_paid}/{len(rows)} ({ratio:.0%})")
        if year <= 1938 and ratio > 0.65:
            errors.append(
                f"{year} forces cash expenditure in {ratio:.0%} of events."
            )
    print(
        f"  Decision affordability mismatches: "
        f"{len(affordability_mismatches)}"
    )
    print(f"  Required fallback events present: {len(REQUIRED_FALLBACKS)}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("ECONOMY GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
