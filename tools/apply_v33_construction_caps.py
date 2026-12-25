#!/usr/bin/env python3
"""Add dynamic 100/10/10 guards to every V3 infrastructure/base command."""

from __future__ import annotations

import pathlib
import re
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "db" / "events" / "india_v3"
COMMAND_RE = re.compile(
    r"^(?P<indent>[ \t]*)command\s*=\s*\{\s*type\s*=\s*construct\s+"
    r"which\s*=\s*(?P<kind>infrastructure|air_base|naval_base)\s+"
    r"where\s*=\s*(?P<province>\d+)\s+value\s*=\s*(?P<value>\d+)\s*\}"
    r"(?P<comment>[ \t]*(?:#[^\r\n]*)?)$",
    re.I | re.M,
)


def threshold(kind: str, amount: int) -> str:
    if kind == "infrastructure":
        value = 1.0 - amount / 100.0 + 0.01
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return str(10 - amount + 1)


def replace(match: re.Match[str]) -> str:
    kind = match.group("kind").lower()
    province = int(match.group("province"))
    amount = int(match.group("value"))
    guard = threshold(kind, amount)
    return (
        f"{match.group('indent')}command = {{ type = construct which = {kind} "
        f"where = {province} value = {amount} trigger = {{ NOT = {{ building = {{ "
        f"province = {province} type = {kind} value = {guard} }} }} }} }}"
        f"{match.group('comment')}"
    )


def main() -> int:
    changed = 0
    commands = 0
    for path in sorted(EVENT_DIR.glob("*.txt")):
        text = path.read_text(encoding="cp1252", errors="replace")
        updated, count = COMMAND_RE.subn(replace, text)
        if count:
            path.write_text(updated, encoding="cp1252", errors="replace", newline="")
            changed += 1
            commands += count
    print(
        f"Applied V3.3 construction caps to {commands} command(s) "
        f"across {changed} event module(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
