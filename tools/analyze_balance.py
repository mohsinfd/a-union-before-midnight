#!/usr/bin/env python3
"""Report and gate the 1933-1940 V3 industrial power curve."""

from __future__ import annotations

import argparse
import csv
import pathlib
import re
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
SCENARIO = ROOT / "scenarios" / "1933" / "british raj.inc"
REGISTRY = ROOT / "tools" / "data" / "provinces.csv"
CORE_EVENTS = {9270200, 9270201, 9270202, 9270203, 9270204, 9270205, 9270206, 9270303}


def strip_comments(text: str) -> str:
    return re.sub(r"#[^\r\n]*", "", text)


def blocks(text: str, key: str) -> list[str]:
    clean = strip_comments(text)
    pattern = re.compile(rf"\b{re.escape(key)}\s*=\s*\{{", re.I)
    found: list[str] = []
    for match in pattern.finditer(clean):
        opening = clean.find("{", match.start(), match.end())
        depth = 1
        cursor = opening + 1
        while cursor < len(clean) and depth:
            depth += (clean[cursor] == "{") - (clean[cursor] == "}")
            cursor += 1
        if depth == 0:
            found.append(clean[match.start() : cursor])
    return found


def value(text: str, key: str) -> int | None:
    match = re.search(rf"\b{re.escape(key)}\s*=\s*(-?\d+)", text, re.I)
    return int(match.group(1)) if match else None


def action_ic(action: str) -> int:
    total = 0
    for command in blocks(action, "command"):
        if not re.search(r"\btype\s*=\s*construct\b", command, re.I):
            continue
        if not re.search(r"\bwhich\s*=\s*ic\b", command, re.I):
            continue
        total += value(command, "value") or 0
    return total


def starting_ic() -> int:
    scenario = strip_comments(SCENARIO.read_text(encoding="cp1252", errors="replace"))
    owned_match = re.search(r"\bownedprovinces\s*=\s*\{([^}]*)\}", scenario, re.I | re.S)
    owned = set(map(int, re.findall(r"\b\d+\b", owned_match.group(1)))) if owned_match else set()
    total = 0
    with REGISTRY.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["province_id"]) in owned:
                total += int(float(row["ic"]))
    return total


def main() -> int:
    global ROOT, EVENT_DIR, SCENARIO, REGISTRY

    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    args = parser.parse_args()

    ROOT = args.root.resolve()
    EVENT_DIR = ROOT / "db" / "events" / "india_v3"
    SCENARIO = ROOT / "scenarios" / "1933" / "british raj.inc"
    deployed_registry = ROOT / "tools" / "data" / "provinces.csv"
    REGISTRY = (
        deployed_registry
        if deployed_registry.exists()
        else SOURCE_ROOT / "tools" / "data" / "provinces.csv"
    )

    choices: dict[int, list[int]] = {}
    for path in EVENT_DIR.glob("*.txt"):
        text = path.read_text(encoding="cp1252", errors="replace")
        for event in blocks(text, "event"):
            event_id = value(event, "id")
            if event_id not in CORE_EVENTS:
                continue
            actions = []
            for letter in "abcd":
                action = blocks(event, f"action_{letter}")
                if action:
                    actions.append(action_ic(action[0]))
            choices[event_id] = actions

    missing = sorted(CORE_EVENTS - choices.keys())
    if missing:
        print(f"ERROR: Missing core balance events: {missing}")
        return 1
    base = starting_ic()
    minimum = base + sum(min(amounts) for amounts in choices.values())
    maximum = base + sum(max(amounts) for amounts in choices.values())
    median_path = base + sum(sorted(amounts)[len(amounts) // 2] for amounts in choices.values())

    print(f"Starting provincial IC: {base}")
    for event_id in sorted(choices):
        print(f"  {event_id}: action IC gains {choices[event_id]}")
    print(f"1933-1940 core provincial IC range: {minimum}-{maximum}")
    print(f"Representative middle path: {median_path}")
    print("Wartime emergency factories add a further 22-24 provincial IC.")

    if not 150 <= minimum <= 210:
        print("ERROR: Minimum core path is outside the 150-210 design band.")
        return 1
    if not 180 <= maximum <= 230:
        print("ERROR: Maximum core path is outside the 180-230 design band.")
        return 1
    if not 170 <= median_path <= 220:
        print("ERROR: Middle core path is outside the 170-220 design band.")
        return 1
    print("BALANCE GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
