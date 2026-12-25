#!/usr/bin/env python3
"""Gate permanent global research-speed accumulation through 1945."""

from __future__ import annotations

import argparse
import pathlib

from validate_v3 import atom, find_blocks, find_top_level_blocks, integer, read_text


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
ROUTE_FILES = (
    "41_allied.txt",
    "42_axis.txt",
    "43_soviet.txt",
    "44_non_aligned.txt",
    "45_japan.txt",
)
EXCLUDED_FILES = {"21_fallbacks.txt"}


def event_year(event: str) -> int | None:
    dates = find_blocks(event, "date")
    return integer(dates[0].text, "year") if dates else None


def event_research(event: str) -> int:
    choices = []
    for letter in "abcd":
        actions = find_blocks(event, f"action_{letter}")
        if not actions:
            continue
        total = sum(
            integer(command.text, "value") or 0
            for command in find_blocks(actions[0].text, "command")
            if (atom(command.text, "type") or "").lower() == "research_mod"
        )
        choices.append(total)
    return max(choices, default=0)


def upper_bound(root: pathlib.Path, cutoff: int) -> tuple[int, dict[str, int]]:
    common = 0
    routes = {path: 0 for path in ROUTE_FILES}
    event_dir = root / "db" / "events" / "india_v3"
    for path in sorted(event_dir.glob("*.txt")):
        if path.name in EXCLUDED_FILES:
            continue
        for event in find_top_level_blocks(read_text(path), "event"):
            year = event_year(event.text)
            if year is None or year > cutoff:
                continue
            amount = event_research(event.text)
            if path.name in ROUTE_FILES:
                routes[path.name] += amount
            else:
                common += amount
    return common, routes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    failed = False
    for year, ceiling in ((1940, 25), (1945, 35)):
        common, routes = upper_bound(root, year)
        route_name, route_amount = max(routes.items(), key=lambda item: item[1])
        total = common + route_amount
        print(
            f"{year} permanent research upper bound: {total}% "
            f"({common}% common + {route_amount}% via {route_name})"
        )
        if total > ceiling:
            print(f"ERROR: {year} research budget exceeds the {ceiling}% ceiling.")
            failed = True
    if failed:
        return 1
    print("RESEARCH BUDGET GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
