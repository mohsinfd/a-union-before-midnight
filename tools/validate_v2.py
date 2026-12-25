#!/usr/bin/env python3
"""Static production gate for India Mod V2.

The Darkest Hour parser is permissive enough to load many malformed commands and
then fail days or months later. This validator checks the command semantics that
matter to V2 before files are copied into the game directory.
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass


SOURCE_ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG_PATH = SOURCE_ROOT / "tools" / "v2_config.json"
REGISTRY_PATH = SOURCE_ROOT / "tools" / "data" / "provinces.csv"
ROLES_PATH = SOURCE_ROOT / "tools" / "data" / "province_roles.csv"
V2_EVENT_PREFIX = pathlib.PureWindowsPath("db/events/india_v2")
MONTHS = {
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
}
CONSTRUCTION_TYPES = {
    "aa",
    "air_base",
    "coastal_fort",
    "ic",
    "infrastructure",
    "land_fort",
    "naval_base",
    "nuclear_reactor",
    "radar_station",
    "rocket_test",
    "synthetic_oil",
    "synthetic_rares",
}
NAVAL_CONSTRUCTION = {"naval_base", "coastal_fort"}
RESOURCE_TYPES = {"energy", "metal", "oil", "rare_materials"}
KNOWN_COMMAND_TYPES = {
    "add_prov_resource",
    "addcore",
    "alliance",
    "belligerence",
    "build_division",
    "construct",
    "dissent",
    "domestic",
    "headofgovernment",
    "industrial_modifier",
    "inherit",
    "manpowerpool",
    "money",
    "relation",
    "research_mod",
    "secedeprovince",
    "setflag",
    "supplies",
    "tc_mod",
    "trigger",
    "waketeam",
}


@dataclass
class Issue:
    severity: str
    path: pathlib.Path
    line: int
    message: str


@dataclass
class Block:
    text: str
    start: int
    end: int
    line: int


def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="cp1252", errors="replace")


def without_comments(text: str) -> str:
    return re.sub(r"#[^\r\n]*", "", text)


def line_number(text: str, position: int) -> int:
    return text.count("\n", 0, position) + 1


def find_blocks(text: str, key: str) -> list[Block]:
    """Return balanced blocks introduced by `key = {`."""
    clean = without_comments(text)
    pattern = re.compile(rf"\b{re.escape(key)}\s*=\s*\{{", re.I)
    blocks: list[Block] = []
    for match in pattern.finditer(clean):
        open_brace = clean.find("{", match.start(), match.end())
        depth = 1
        cursor = open_brace + 1
        in_quote = False
        while cursor < len(clean) and depth:
            char = clean[cursor]
            if char == '"' and (cursor == 0 or clean[cursor - 1] != "\\"):
                in_quote = not in_quote
            elif not in_quote:
                if char == "{":
                    depth += 1
                elif char == "}":
                    depth -= 1
            cursor += 1
        if depth == 0:
            blocks.append(
                Block(
                    text=clean[match.start() : cursor],
                    start=match.start(),
                    end=cursor,
                    line=line_number(clean, match.start()),
                )
            )
    return blocks


def find_top_level_blocks(text: str, key: str) -> list[Block]:
    """Return balanced `key = {` blocks whose key begins at brace depth zero."""
    clean = without_comments(text)
    pattern = re.compile(rf"\b{re.escape(key)}\s*=\s*\{{", re.I)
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
    depths[len(clean)] = depth
    blocks: list[Block] = []
    for match in pattern.finditer(clean):
        if depths[match.start()] != 0:
            continue
        open_brace = clean.find("{", match.start(), match.end())
        block_depth = 1
        cursor = open_brace + 1
        in_quote = False
        while cursor < len(clean) and block_depth:
            char = clean[cursor]
            if char == '"' and clean[cursor - 1] != "\\":
                in_quote = not in_quote
            elif not in_quote:
                if char == "{":
                    block_depth += 1
                elif char == "}":
                    block_depth -= 1
            cursor += 1
        if block_depth == 0:
            blocks.append(
                Block(
                    text=clean[match.start() : cursor],
                    start=match.start(),
                    end=cursor,
                    line=line_number(clean, match.start()),
                )
            )
    return blocks


def balanced(text: str) -> bool:
    clean = without_comments(text)
    depth = 0
    in_quote = False
    for index, char in enumerate(clean):
        if char == '"' and (index == 0 or clean[index - 1] != "\\"):
            in_quote = not in_quote
        elif not in_quote:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth < 0:
                    return False
    return depth == 0 and not in_quote


def atom(block: str, key: str) -> str | None:
    match = re.search(
        rf"\b{re.escape(key)}\s*=\s*(?:\"([^\"]*)\"|([^\s{{}}#]+))",
        block,
        re.I,
    )
    return (match.group(1) or match.group(2)) if match else None


def integer(block: str, key: str) -> int | None:
    value = atom(block, key)
    if value is None or not re.fullmatch(r"-?\d+", value):
        return None
    return int(value)


def scenario_list(block: str, key: str) -> set[int]:
    match = re.search(rf"\b{re.escape(key)}\s*=\s*\{{([^}}]*)\}}", block, re.I | re.S)
    return set(map(int, re.findall(r"\b\d+\b", match.group(1)))) if match else set()


def normalize_game_path(raw: str) -> pathlib.Path:
    return pathlib.Path(*pathlib.PureWindowsPath(raw).parts)


class Validator:
    def __init__(self, root: pathlib.Path):
        self.root = root.resolve()
        self.config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        self.game_root = pathlib.Path(self.config["game_root"])
        self.event_min = int(self.config["event_id_min"])
        self.event_max = int(self.config["event_id_max"])
        self.issues: list[Issue] = []
        self.provinces: dict[int, dict[str, str]] = {}
        self.ind_owned: set[int] = set()
        self.ind_controlled: set[int] = set()
        self.province_roles: dict[int, dict[str, str]] = {}
        self.divisions = self.load_unit_types("divisions")
        self.brigades = self.load_unit_types("brigades")
        self.tech_ids = self.load_tech_ids()
        self.minister_ids = self.load_csv_ids(self.root / "db" / "ministers" / "ministers_ind.csv")
        self.minister_pictures = self.load_minister_pictures()
        self.team_ids: set[int] = set()
        self.asset_index: dict[str, pathlib.Path] | None = None
        self.v2_events: dict[int, tuple[pathlib.Path, Block]] = {}

    def issue(self, severity: str, path: pathlib.Path, line: int, message: str) -> None:
        try:
            display = path.resolve().relative_to(self.root)
        except ValueError:
            display = path
        self.issues.append(Issue(severity, display, line, message))

    def error(self, path: pathlib.Path, line: int, message: str) -> None:
        self.issue("ERROR", path, line, message)

    def warn(self, path: pathlib.Path, line: int, message: str) -> None:
        self.issue("WARN", path, line, message)

    def load_registry(self) -> None:
        if not REGISTRY_PATH.exists():
            self.error(REGISTRY_PATH, 1, "Province registry is missing; run build_province_registry.py.")
            return
        with REGISTRY_PATH.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                province_id = int(row["province_id"])
                self.provinces[province_id] = row
        if not self.provinces:
            self.error(REGISTRY_PATH, 1, "Province registry contains no rows.")
        if not ROLES_PATH.exists():
            self.error(ROLES_PATH, 1, "Curated province-role registry is missing.")
            return
        with ROLES_PATH.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                province_id = int(row["province_id"])
                if province_id in self.province_roles:
                    self.error(ROLES_PATH, 1, f"Duplicate province role {province_id}.")
                self.province_roles[province_id] = row
                authoritative = self.provinces.get(province_id)
                if not authoritative:
                    self.error(ROLES_PATH, 1, f"Province role {province_id} is not on the Map_1 registry.")
                elif row["canonical_name"].casefold() != authoritative["name"].casefold():
                    self.error(
                        ROLES_PATH,
                        1,
                        f"Province role {province_id} name {row['canonical_name']!r} "
                        f"does not match Map_1 name {authoritative['name']!r}.",
                    )

    def load_unit_types(self, category: str) -> set[str]:
        directory = self.root / "db" / "units" / category
        return {path.stem.lower() for path in directory.glob("*.txt")}

    def load_tech_ids(self) -> set[int]:
        ids: set[int] = set()
        for path in (self.root / "db" / "tech").glob("*.txt"):
            text = without_comments(read_text(path))
            ids.update(map(int, re.findall(r"\bid\s*=\s*(\d+)", text, re.I)))
        return ids

    @staticmethod
    def load_csv_ids(path: pathlib.Path) -> set[int]:
        ids: set[int] = set()
        if not path.exists():
            return ids
        with path.open(encoding="cp1252", errors="replace", newline="") as stream:
            for row in csv.reader(stream, delimiter=";"):
                if row and row[0].isdigit():
                    ids.add(int(row[0]))
        return ids

    def load_minister_pictures(self) -> dict[int, str]:
        path = self.root / "db" / "ministers" / "ministers_ind.csv"
        pictures: dict[int, str] = {}
        if not path.exists():
            return pictures
        with path.open(encoding="cp1252", errors="replace", newline="") as stream:
            for row in csv.reader(stream, delimiter=";"):
                if len(row) > 9 and row[0].isdigit():
                    pictures[int(row[0])] = row[9]
        return pictures

    def resolve_asset(self, basename: str) -> pathlib.Path | None:
        name = pathlib.Path(basename).stem.lower() + ".bmp"
        direct_candidates = (
            self.root / "gfx" / "events" / name,
            self.root / "gfx" / "interface" / "pics" / name,
            self.game_root / "gfx" / "events" / name,
            self.game_root / "gfx" / "interface" / "pics" / name,
        )
        for candidate in direct_candidates:
            if candidate.exists():
                return candidate
        if self.asset_index is None:
            self.asset_index = {}
            for base in (self.root / "gfx", self.game_root / "gfx"):
                if base.exists():
                    for path in base.rglob("*.bmp"):
                        self.asset_index.setdefault(path.name.lower(), path)
        return self.asset_index.get(name)

    def validate_required_structure(self) -> list[pathlib.Path]:
        events_txt = self.root / "db" / "events.txt"
        event_dir = self.root / V2_EVENT_PREFIX
        required = [
            "00_bootstrap.txt",
            "10_politics.txt",
            "20_development.txt",
            "30_military.txt",
            "40_diplomacy.txt",
            "50_wartime.txt",
            "60_postwar.txt",
        ]
        paths = [event_dir / name for name in required]
        if not events_txt.exists():
            self.error(events_txt, 1, "Global event loader is missing.")
            return paths
        loader = read_text(events_txt)
        for path in paths:
            relative = str(path.relative_to(self.root)).replace("/", "\\")
            count = len(
                re.findall(
                    rf'^\s*event\s*=\s*"{re.escape(relative)}"\s*$',
                    loader,
                    re.I | re.M,
                )
            )
            if not path.exists():
                self.error(path, 1, "Required V2 event module is missing.")
            if count != 1:
                self.error(events_txt, 1, f"{relative} must be loaded exactly once; found {count}.")
        return paths

    def loaded_event_files(self) -> list[pathlib.Path]:
        loaders = [self.root / "db" / "events.txt", self.root / "scenarios" / "1933.eug"]
        paths: list[pathlib.Path] = []
        for loader in loaders:
            if not loader.exists():
                continue
            for raw in re.findall(
                r'^\s*event\s*=\s*"([^"]+\.txt)"\s*$',
                without_comments(read_text(loader)),
                re.I | re.M,
            ):
                path = self.root / normalize_game_path(raw)
                if path.exists() and path not in paths:
                    paths.append(path)
        return paths

    def validate_event_ids(self, loaded: list[pathlib.Path], v2_files: list[pathlib.Path]) -> None:
        occurrences: dict[int, list[tuple[pathlib.Path, int]]] = defaultdict(list)
        v2_set = {path.resolve() for path in v2_files if path.exists()}
        for path in loaded:
            text = read_text(path)
            for block in find_top_level_blocks(text, "event"):
                event_id = integer(block.text, "id")
                if event_id is not None:
                    occurrences[event_id].append((path, block.line))
        for event_id, entries in sorted(occurrences.items()):
            if len(entries) > 1:
                touches_v2 = any(path.resolve() in v2_set for path, _ in entries)
                detail = ", ".join(f"{path.name}:{line}" for path, line in entries[:5])
                if touches_v2:
                    for path, line in entries:
                        self.error(path, line, f"Duplicate event id {event_id}: {detail}.")
                else:
                    self.warn(entries[0][0], entries[0][1], f"Baseline duplicate event id {event_id}: {detail}.")

    def validate_loaded_event_assets(self, loaded: list[pathlib.Path]) -> None:
        for path in loaded:
            text = read_text(path)
            for event in find_top_level_blocks(text, "event"):
                picture = atom(event.text, "picture")
                if picture and not self.resolve_asset(picture):
                    event_id = integer(event.text, "id")
                    self.error(
                        path,
                        event.line,
                        f'Loaded event {event_id or "?"} picture "{picture}" cannot be resolved.',
                    )

    def validate_loaded_calendar_days(self, loaded: list[pathlib.Path]) -> None:
        paths = set(loaded)
        paths.add(self.root / "scenarios" / "1933.eug")
        paths.update((self.root / "scenarios" / "1933").glob("*.inc"))
        pattern = re.compile(r"\bday\s*=\s*(-?\d+)\b", re.I)
        for path in sorted(paths):
            if not path.exists():
                continue
            text = without_comments(read_text(path))
            for match in pattern.finditer(text):
                day = int(match.group(1))
                if not 0 <= day <= 29:
                    line = text.count("\n", 0, match.start()) + 1
                    self.error(path, line, f"Calendar day {day} is outside Darkest Hour's 0-29 range.")

    def validate_dormant_ministers(self) -> None:
        path = self.root / "scenarios" / "1933.eug"
        if not path.exists():
            return
        blocks = find_top_level_blocks(read_text(path), "dormant_ministers")
        for block in blocks:
            seen: set[int] = set()
            for match in re.finditer(r"\b\d+\b", without_comments(block.text)):
                minister_id = int(match.group())
                if minister_id in seen:
                    self.error(path, block.line, f"Dormant minister ID {minister_id} is listed more than once.")
                seen.add(minister_id)

    def validate_events(self, paths: list[pathlib.Path]) -> None:
        seen: set[int] = set()
        for path in paths:
            if not path.exists():
                continue
            text = read_text(path)
            if not balanced(text):
                self.error(path, 1, "Unbalanced braces or quotes.")
                continue
            events = find_top_level_blocks(text, "event")
            if not events:
                self.error(path, 1, "V2 event module contains no events.")
            for event in events:
                event_id = integer(event.text, "id")
                country = (atom(event.text, "country") or "").upper()
                if event_id is None:
                    self.error(path, event.line, "Event has no numeric id.")
                else:
                    if not self.event_min <= event_id <= self.event_max:
                        self.error(
                            path,
                            event.line,
                            f"V2 event id {event_id} is outside reserved range "
                            f"{self.event_min}-{self.event_max}.",
                        )
                    if event_id in seen:
                        self.error(path, event.line, f"Duplicate V2 event id {event_id}.")
                    seen.add(event_id)
                    self.v2_events[event_id] = (path, event)
                for required in ("name", "desc", "picture"):
                    if atom(event.text, required) is None:
                        self.error(path, event.line, f"Event {event_id or '?'} has no {required}.")
                if not find_blocks(event.text, "action_a"):
                    self.error(path, event.line, f"Event {event_id or '?'} has no action_a.")
                actions = [
                    blocks[0]
                    for letter in "abcd"
                    if (blocks := find_blocks(event.text, f"action_{letter}"))
                ]
                chance_values = [integer(action.text, "ai_chance") for action in actions]
                if any(chance is not None for chance in chance_values):
                    if any(chance is None for chance in chance_values):
                        self.error(
                            path,
                            event.line,
                            f"Event {event_id or '?'} mixes explicit and implicit ai_chance values.",
                        )
                    elif sum(chance_values) != 100:
                        self.error(
                            path,
                            event.line,
                            f"Event {event_id or '?'} ai_chance values sum to {sum(chance_values)}, expected 100.",
                        )
                action_names = [(atom(action.text, "name") or "").casefold() for action in actions]
                if len(action_names) != len(set(action_names)):
                    self.error(path, event.line, f"Event {event_id or '?'} has duplicate action names.")
                picture = atom(event.text, "picture")
                if picture and not self.resolve_asset(picture):
                    self.error(path, event.line, f'Event picture "{picture}" cannot be resolved.')
                self.validate_dates(path, event, event_id)
                self.validate_commands(path, event, event_id, country)

    def validate_dates(self, path: pathlib.Path, event: Block, event_id: int | None) -> None:
        for key in ("date", "deathdate"):
            for date in find_blocks(event.text, key):
                day = integer(date.text, "day")
                month = (atom(date.text, "month") or "").lower()
                if day is None or not 0 <= day <= 29:
                    self.error(path, event.line + date.line - 1, f"Event {event_id or '?'} has invalid {key} day.")
                if month not in MONTHS:
                    self.error(
                        path,
                        event.line + date.line - 1,
                        f"Event {event_id or '?'} has invalid {key} month.",
                    )

    def ownership_is_gated(self, event_text: str, province: int, country: str) -> bool:
        trigger_blocks = find_blocks(event_text, "trigger") + find_blocks(event_text, "decision_trigger")
        pattern = re.compile(
            rf"\b(?:owned|control)\s*=\s*\{{[^}}]*\bprovince\s*=\s*{province}\b"
            rf"[^}}]*\bdata\s*=\s*(?:{re.escape(country)}|-1)\b",
            re.I | re.S,
        )
        return any(pattern.search(block.text) for block in trigger_blocks)

    def validate_province(
        self,
        path: pathlib.Path,
        line: int,
        province: int | None,
        context: str,
    ) -> bool:
        if province is None:
            self.error(path, line, f"{context} requires a numeric province.")
            return False
        if province not in self.provinces:
            self.error(path, line, f"{context} references unknown province {province}.")
            return False
        if context.startswith("Event") and province not in self.province_roles:
            self.error(
                path,
                line,
                f"{context} uses province {province} without a curated geographic role.",
            )
            return False
        return True

    def validate_commands(
        self,
        path: pathlib.Path,
        event: Block,
        event_id: int | None,
        country: str,
    ) -> None:
        previous_add_corps = False
        for command in find_blocks(event.text, "command"):
            command_line = event.line + command.line - 1
            command_type = (atom(command.text, "type") or "").lower()
            which = atom(command.text, "which")
            value = atom(command.text, "value")
            where = atom(command.text, "where")
            prefix = f"Event {event_id or '?'} {command_type or 'command'}"
            if not command_type:
                self.error(path, command_line, f"Event {event_id or '?'} has a command without type.")
                continue
            if command_type not in KNOWN_COMMAND_TYPES:
                self.error(path, command_line, f"{prefix} is not in the V2 documented-command allowlist.")

            if command_type == "construct":
                building = (which or "").lower()
                if building not in CONSTRUCTION_TYPES:
                    self.error(path, command_line, f"{prefix} has unknown building type {which!r}.")
                province = int(where) if where and re.fullmatch(r"-?\d+", where) else None
                if province in {-1, -4}:
                    pass
                elif self.validate_province(path, command_line, province, prefix):
                    assert province is not None
                    row = self.provinces[province]
                    if country == "IND" and province not in self.ind_owned:
                        if not self.ownership_is_gated(event.text, province, country):
                            self.error(
                                path,
                                command_line,
                                f"{prefix} targets non-starting province {province} "
                                f"({row['name']}) without ownership/control gates.",
                            )
                    if building == "naval_base" and row["port_allowed"].strip().lower() not in {"1", "yes"}:
                        self.error(
                            path,
                            command_line,
                            f"{prefix} targets inland province {province} ({row['name']}).",
                        )
                    if building == "coastal_fort" and row["beaches"].strip().lower() not in {"1", "yes"}:
                        self.error(
                            path,
                            command_line,
                            f"{prefix} targets province {province} ({row['name']}) without a beach.",
                        )
                if value is None or not re.fullmatch(r"-?\d+(?:\.\d+)?", value):
                    self.error(path, command_line, f"{prefix} requires numeric value.")

            elif command_type == "build_division":
                division = (which or "").lower()
                brigade = (value or "none").lower()
                if division not in self.divisions:
                    self.error(path, command_line, f"{prefix} has unknown division type {which!r}.")
                if brigade not in self.brigades:
                    self.error(path, command_line, f"{prefix} has unknown brigade type {value!r}.")
                if where is not None:
                    if not re.fullmatch(r"\d+", where):
                        self.error(path, command_line, f"{prefix} completion delay must be a non-negative integer.")
                    elif int(where) >= 1000:
                        self.error(
                            path,
                            command_line,
                            f"{prefix} where={where} looks like a province id; here it means completion days.",
                        )
                    elif int(where) > 365:
                        self.error(path, command_line, f"{prefix} completion delay exceeds 365 days.")

            elif command_type == "add_corps":
                province = int(where) if where and re.fullmatch(r"\d+", where) else None
                if self.validate_province(path, command_line, province, prefix):
                    assert province is not None
                    if country == "IND" and province not in self.ind_owned:
                        if not self.ownership_is_gated(event.text, province, country):
                            self.error(
                                path,
                                command_line,
                                f"{prefix} deploys to non-starting province {province} without ownership/control gates.",
                            )
                if (value or "").lower() not in {"land", "air", "naval"}:
                    self.error(path, command_line, f"{prefix} value must be land, air, or naval.")
                previous_add_corps = True
                continue

            elif command_type == "add_division":
                division = (value or "").lower()
                if division not in self.divisions:
                    self.error(path, command_line, f"{prefix} has unknown division type {value!r}.")
                if where is not None:
                    brigade = where.lower()
                    damaged = re.fullmatch(r"-\d+", where)
                    if brigade not in self.brigades and not damaged:
                        self.error(
                            path,
                            command_line,
                            f"{prefix} where={where!r} must be a brigade type or negative strength loss.",
                        )
                    if re.fullmatch(r"\d+", where):
                        self.error(
                            path,
                            command_line,
                            f"{prefix} where={where} is not a deployment province; use add_corps first.",
                        )
                if not previous_add_corps:
                    self.warn(
                        path,
                        command_line,
                        f"{prefix} has no preceding add_corps and will enter the deployment pool.",
                    )

            elif command_type == "secedeprovince":
                province = int(value) if value and re.fullmatch(r"\d+", value) else None
                self.validate_province(path, command_line, province, prefix)
                if country == "IND" and (which or "").upper() == "IND":
                    self.error(path, command_line, f"{prefix} makes IND secede a province to itself.")

            elif command_type == "add_prov_resource":
                province = int(which) if which and re.fullmatch(r"\d+", which) else None
                if self.validate_province(path, command_line, province, prefix):
                    assert province is not None
                    if country == "IND" and province not in self.ind_owned:
                        if not self.ownership_is_gated(event.text, province, country):
                            self.error(
                                path,
                                command_line,
                                f"{prefix} targets non-starting province {province} without ownership/control gates.",
                            )
                if (where or "").lower() not in RESOURCE_TYPES:
                    self.error(path, command_line, f"{prefix} has unknown resource type {where!r}.")
                if value is None or not re.fullmatch(r"-?\d+(?:\.\d+)?", value):
                    self.error(path, command_line, f"{prefix} requires numeric value.")

            elif command_type == "addcore":
                province = int(which) if which and re.fullmatch(r"\d+", which) else None
                self.validate_province(path, command_line, province, prefix)

            elif command_type == "gain_tech":
                tech = int(which) if which and re.fullmatch(r"\d+", which) else None
                if tech is None or tech not in self.tech_ids:
                    self.error(path, command_line, f"{prefix} references unknown technology {which!r}.")

            elif command_type in {"waketeam", "sleepteam"}:
                team = int(which) if which and re.fullmatch(r"\d+", which) else None
                if team is None or team not in self.team_ids:
                    self.error(path, command_line, f"{prefix} references unknown IND tech team {which!r}.")

            elif command_type == "headofgovernment":
                minister = int(which) if which and re.fullmatch(r"\d+", which) else None
                if minister is None or minister not in self.minister_ids:
                    self.error(path, command_line, f"{prefix} references unknown IND minister {which!r}.")

            previous_add_corps = False

    def validate_trigger_targets(self) -> None:
        all_ids = set(self.v2_events)
        for event_id, (path, event) in self.v2_events.items():
            for command in find_blocks(event.text, "command"):
                if (atom(command.text, "type") or "").lower() != "trigger":
                    continue
                target = integer(command.text, "which")
                line = event.line + command.line - 1
                if target not in all_ids:
                    self.error(path, line, f"Event {event_id} triggers missing V2 event {target}.")
                    continue
                target_path, target_event = self.v2_events[target]
                if find_blocks(target_event.text, "date") or find_blocks(target_event.text, "deathdate"):
                    self.error(
                        path,
                        line,
                        f"Event {event_id} triggers dated event {target} in {target_path.name}; "
                        "trigger-only targets must have no date window.",
                    )

    def validate_scenario(self) -> None:
        eug = self.root / "scenarios" / "1933.eug"
        india = self.root / "scenarios" / "1933" / "british raj.inc"
        if not eug.exists() or not india.exists():
            self.error(india, 1, "1933 scenario files are missing.")
            return
        eug_text = without_comments(read_text(eug))
        india_text = read_text(india)
        if not balanced(eug_text):
            self.error(eug, 1, "Unbalanced braces or quotes.")
        if not balanced(india_text):
            self.error(india, 1, "Unbalanced braces or quotes.")
        if not re.search(r"\bselectable\s*=\s*\{[^}]*\bIND\b", eug_text, re.I | re.S):
            self.error(eug, 1, "IND is not selectable in the 1933 scenario.")
        if re.search(r"\bselectable\s*=\s*\{[^}]*\bU02\b", eug_text, re.I | re.S):
            self.error(eug, 1, "The obsolete British Raj tag U02 remains selectable.")
        start = re.search(r"\bglobaldata\s*=\s*\{.*?\bstartdate\s*=\s*\{([^}]*)\}", eug_text, re.I | re.S)
        if not start or integer(start.group(1), "year") != 1933 or atom(start.group(1), "month") != "january" or integer(start.group(1), "day") != 0:
            self.error(eug, 1, "V2 must begin on 1 January 1933 (day = 0).")

        countries = find_top_level_blocks(india_text, "country")
        if len(countries) != 1:
            self.error(india, 1, f"Expected one India country block; found {len(countries)}.")
            return
        country = countries[0]
        if (atom(country.text, "tag") or "").upper() != "IND":
            self.error(india, country.line, "V2 country tag must be IND.")
        for forbidden in ("puppet", "regular_id"):
            if atom(country.text, forbidden) is not None:
                self.error(india, country.line, f"Independent India must not define {forbidden}.")
        self.ind_owned = scenario_list(country.text, "ownedprovinces")
        self.ind_controlled = scenario_list(country.text, "controlledprovinces")
        nationals = scenario_list(country.text, "nationalprovinces")
        if self.ind_owned != self.ind_controlled:
            self.error(india, country.line, "Starting ownedprovinces and controlledprovinces differ.")
        if not self.ind_owned.issubset(nationals):
            missing = sorted(self.ind_owned - nationals)
            self.error(india, country.line, f"Owned provinces missing from nationalprovinces: {missing}.")
        if {1509, 1510, 1511, 1513} & self.ind_owned:
            self.error(india, country.line, "V2 starting borders must not include Ceylon or Portuguese Goa.")
        if 1459 not in self.ind_owned or integer(country.text, "capital") != 1459:
            self.error(india, country.line, "Delhi (1459) must be the owned starting capital.")

        for role in (
            "headofstate",
            "headofgovernment",
            "foreignminister",
            "armamentminister",
            "ministerofsecurity",
            "ministerofintelligence",
            "chiefofstaff",
            "chiefofarmy",
            "chiefofnavy",
            "chiefofair",
        ):
            role_block = find_blocks(country.text, role)
            minister = integer(role_block[0].text, "id") if role_block else None
            if minister is None or minister not in self.minister_ids:
                self.error(india, country.line, f"{role} references unknown IND minister {minister}.")
            elif minister in self.minister_pictures:
                self.inspect_bmp(
                    india,
                    country.line,
                    self.minister_pictures[minister],
                    (36, 50, 8),
                    "Minister",
                )

        self.validate_scenario_ownership(eug)
        self.validate_india_units(india, country)

    def validate_scenario_ownership(self, eug: pathlib.Path) -> None:
        owners: dict[int, list[tuple[str, pathlib.Path]]] = defaultdict(list)
        eug_text = without_comments(read_text(eug))
        includes = re.findall(r'^\s*include\s*=\s*"(scenarios\\1933\\[^"]+\.inc)"', eug_text, re.I | re.M)
        for raw in includes:
            path = self.root / normalize_game_path(raw)
            if not path.exists():
                self.error(eug, 1, f"Scenario include is missing: {raw}.")
                continue
            text = read_text(path)
            for country in find_top_level_blocks(text, "country"):
                tag = (atom(country.text, "tag") or "").upper()
                for province in scenario_list(country.text, "ownedprovinces"):
                    owners[province].append((tag, path))
        for province, entries in owners.items():
            if len(entries) > 1:
                detail = ", ".join(f"{tag}:{path.name}" for tag, path in entries)
                self.error(eug, 1, f"Province {province} has multiple scenario owners: {detail}.")

    def validate_india_units(self, path: pathlib.Path, country: Block) -> None:
        unit_ids: set[tuple[int, int]] = set()
        for kind in ("landunit", "airunit", "navalunit"):
            for unit in find_blocks(country.text, kind):
                line = country.line + unit.line - 1
                location = integer(unit.text, "location")
                if not self.validate_province(path, line, location, f"Starting {kind}"):
                    continue
                if location not in self.ind_controlled:
                    self.error(path, line, f"Starting {kind} is outside controlled India at province {location}.")
                for id_block in find_blocks(unit.text, "id"):
                    id_type = integer(id_block.text, "type")
                    id_value = integer(id_block.text, "id")
                    if id_type is None or id_value is None:
                        self.error(path, line, f"Starting {kind} has malformed object id.")
                    elif (id_type, id_value) in unit_ids:
                        self.error(path, line, f"Duplicate starting object id {id_type}:{id_value}.")
                    else:
                        unit_ids.add((id_type, id_value))
                expected = {
                    "landunit": "land",
                    "airunit": "air",
                    "navalunit": "naval",
                }[kind]
                for division in find_blocks(unit.text, "division"):
                    without_id = re.sub(r"\bid\s*=\s*\{[^}]*\}", "", division.text, flags=re.I | re.S)
                    division_type = (atom(without_id, "type") or "").lower()
                    if division_type not in self.divisions:
                        self.error(path, line, f"Starting {expected} unit has unknown division type {division_type!r}.")

    def validate_tech_teams(self) -> None:
        path = self.root / "db" / "tech" / "teams" / "teams_ind.csv"
        if not path.exists():
            self.error(path, 1, "IND tech-team file is missing.")
            return
        rows: list[list[str]] = []
        with path.open(encoding="cp1252", errors="replace", newline="") as stream:
            rows = [row for row in csv.reader(stream, delimiter=";") if row and row[0].isdigit()]
        for line, row in enumerate(rows, start=2):
            team_id = int(row[0])
            if team_id in self.team_ids:
                self.error(path, line, f"Duplicate IND tech-team id {team_id}.")
            self.team_ids.add(team_id)
            if len(row) < 6:
                self.error(path, line, f"Malformed tech-team row {team_id}.")
                continue
            picture = row[2]
            asset = self.resolve_asset(picture)
            if not asset:
                self.error(path, line, f'Tech-team portrait "{picture}" cannot be resolved.')
                continue
            try:
                header = asset.read_bytes()[:30]
                if len(header) < 30 or header[:2] != b"BM":
                    raise ValueError("not a BMP")
                width, height = struct.unpack_from("<ii", header, 18)
                bits = struct.unpack_from("<H", header, 28)[0]
                if (width, abs(height), bits) != (96, 96, 8):
                    self.error(
                        path,
                        line,
                        f"Portrait {asset.name} must be 96x96 indexed 8-bit BMP; "
                        f"found {width}x{abs(height)} {bits}-bit.",
                    )
            except (OSError, ValueError, struct.error) as exc:
                self.error(path, line, f"Cannot inspect portrait {asset}: {exc}.")
        if len(rows) < 12:
            self.error(path, 1, "V2 requires at least 12 curated IND tech teams.")

    def inspect_bmp(
        self,
        source_path: pathlib.Path,
        source_line: int,
        picture: str,
        expected: tuple[int, int, int],
        kind: str,
    ) -> None:
        asset = self.resolve_asset(picture)
        if not asset:
            self.error(source_path, source_line, f'{kind} portrait "{picture}" cannot be resolved.')
            return
        try:
            header = asset.read_bytes()[:30]
            if len(header) < 30 or header[:2] != b"BM":
                raise ValueError("not a BMP")
            width, height = struct.unpack_from("<ii", header, 18)
            bits = struct.unpack_from("<H", header, 28)[0]
            actual = (width, abs(height), bits)
            if actual != expected:
                self.error(
                    source_path,
                    source_line,
                    f"{kind} portrait {asset.name} must be {expected[0]}x{expected[1]} "
                    f"indexed {expected[2]}-bit BMP; found {actual[0]}x{actual[1]} {actual[2]}-bit.",
                )
        except (OSError, ValueError, struct.error) as exc:
            self.error(source_path, source_line, f"Cannot inspect {kind.lower()} portrait {asset}: {exc}.")

    def validate_leaders(self) -> None:
        path = self.root / "db" / "leaders" / "india.csv"
        if not path.exists():
            self.error(path, 1, "IND leader file is missing.")
            return
        seen: set[int] = set()
        early_by_type: dict[int, int] = defaultdict(int)
        with path.open(encoding="cp1252", errors="replace", newline="") as stream:
            rows = list(csv.reader(stream, delimiter=";"))
        for line, row in enumerate(rows[1:], start=2):
            if len(row) < 18 or not row[1].isdigit():
                continue
            leader_id = int(row[1])
            if leader_id in seen:
                self.error(path, line, f"Duplicate IND leader id {leader_id}.")
            seen.add(leader_id)
            if row[2].upper() != "IND":
                self.error(path, line, f"Leader {leader_id} has country {row[2]!r}, expected IND.")
            try:
                max_skill = int(row[8])
                leader_type = int(row[13])
                start_year = int(row[15])
                end_year = int(row[16])
            except ValueError:
                self.error(path, line, f"Leader {leader_id} has malformed numeric fields.")
                continue
            if not 1 <= max_skill <= 9:
                self.error(path, line, f"Leader {leader_id} has invalid maximum skill {max_skill}.")
            if leader_type not in {0, 1, 2}:
                self.error(path, line, f"Leader {leader_id} has invalid service type {leader_type}.")
            if start_year > end_year:
                self.error(path, line, f"Leader {leader_id} starts after retirement.")
            if start_year <= 1938:
                early_by_type[leader_type] += 1
            self.inspect_bmp(path, line, row[14], (36, 50, 8), "Leader")
        if early_by_type[0] < 8 or early_by_type[1] < 1 or early_by_type[2] < 1:
            self.error(
                path,
                1,
                "1938 leader roster must include at least 8 land, 1 naval and 1 air leader; "
                f"found {dict(early_by_type)}.",
            )

    def validate_ai(self) -> None:
        scenario = self.root / "scenarios" / "1933" / "british raj.inc"
        scenario_text = read_text(scenario)
        ai_name = atom(scenario_text, "ai")
        if not ai_name:
            self.error(scenario, 1, "IND scenario has no AI file.")
            return
        normalized_ai = normalize_game_path(ai_name)
        path = self.root / normalized_ai
        if not path.exists():
            path = self.root / "ai" / normalized_ai
        if not path.exists():
            self.error(scenario, 1, f"IND AI file is missing: {ai_name}.")
            return
        text = read_text(path)
        if not balanced(text):
            self.error(path, 1, "Unbalanced braces or quotes.")
            return
        military = find_top_level_blocks(text, "military")
        if len(military) != 1:
            self.error(path, 1, f"Expected one military AI block; found {len(military)}.")
            return
        division_names = {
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
            "interceptor",
            "multi_role",
            "cas",
            "strategic_bomber",
            "tactical_bomber",
            "naval_bomber",
            "transport_plane",
            "flying_bomb",
            "flying_rocket",
            "battleship",
            "carrier",
            "escort_carrier",
            "destroyer",
            "light_cruiser",
            "heavy_cruiser",
            "battlecruiser",
            "submarine",
            "nuclear_submarine",
            "transports",
        }
        assignments = {
            match.group(1).lower(): float(match.group(2))
            for match in re.finditer(
                r"^\s*([a-z_]+)\s*=\s*(-?\d+(?:\.\d+)?)\s*$",
                without_comments(military[0].text),
                re.I | re.M,
            )
        }
        division_total = sum(assignments.get(name, 0) for name in division_names)
        if abs(division_total - 100) > 0.01:
            self.error(path, military[0].line, f"AI division build ratios sum to {division_total}, expected 100.")
        if assignments.get("infantry", 0) < 15:
            self.error(path, military[0].line, "AI infantry build ratio is too low for continental defence.")

        construction = find_top_level_blocks(text, "construction")
        if len(construction) != 1:
            self.error(path, 1, f"Expected one construction AI block; found {len(construction)}.")
        else:
            for field in (
                "AA_provs",
                "coastal_fort_provs",
                "radar_provs",
                "air_base_provs",
                "naval_base_provs",
                "IC_provs",
            ):
                for province in scenario_list(construction[0].text, field):
                    if province not in self.ind_owned:
                        self.error(path, construction[0].line, f"{field} uses non-owned province {province}.")
                    if province not in self.province_roles:
                        self.error(path, construction[0].line, f"{field} province {province} has no curated role.")
                    if field == "coastal_fort_provs":
                        row = self.provinces.get(province)
                        if row and row["beaches"].strip().lower() not in {"1", "yes"}:
                            self.error(
                                path,
                                construction[0].line,
                                f"{field} province {province} ({row['name']}) has no beach.",
                            )

    def validate_contamination(self) -> None:
        uk = self.root / "db" / "events" / "UK.txt"
        if uk.exists() and "STABLE UNITED INDIA START" in read_text(uk):
            self.error(uk, 1, "Legacy Stable United India start block remains in the baseline.")
        old = self.root / "db" / "events" / "india_overhaul.txt"
        if old.exists():
            loader = read_text(self.root / "db" / "events.txt")
            if re.search(r'india_overhaul\.txt', loader, re.I):
                self.error(old, 1, "Legacy India overhaul is still loaded.")

    def validate_v2_visuals(self) -> None:
        scenario_picture = self.root / "scenarios" / "data" / "propaganda_IND_V2.bmp"
        event_pictures = [
            self.root / "gfx" / "events_pics" / f"{name}.bmp"
            for name in ("india_v2_lahore", "india_v2_industry", "india_v2_armed_forces")
        ]
        requirements = [(scenario_picture, (256, 256, 24))]
        requirements.extend((path, (400, 116, 24)) for path in event_pictures)
        for path, expected in requirements:
            if not path.exists():
                self.error(path, 1, "Required V2 visual asset is missing.")
                continue
            try:
                header = path.read_bytes()[:30]
                if len(header) < 30 or header[:2] != b"BM":
                    raise ValueError("not a BMP")
                width, height = struct.unpack_from("<ii", header, 18)
                bits = struct.unpack_from("<H", header, 28)[0]
                actual = (width, abs(height), bits)
                if actual != expected:
                    self.error(path, 1, f"V2 asset must be {expected}; found {actual}.")
            except (OSError, ValueError, struct.error) as exc:
                self.error(path, 1, f"Cannot inspect V2 visual asset: {exc}.")

        eug = self.root / "scenarios" / "1933.eug"
        eug_text = read_text(eug)
        if not re.search(
            r'\bIND\s*=\s*\{[^}]*picture\s*=\s*"scenarios\\data\\propaganda_IND_V2\.bmp"',
            eug_text,
            re.I | re.S,
        ):
            self.error(eug, 1, "IND scenario header does not use the V2 propaganda artwork.")

    def validate_model_bmps(self) -> None:
        model_dir = self.root / "gfx" / "interface" / "models"
        for path in model_dir.glob("*.bmp"):
            try:
                header = path.read_bytes()[:30]
                if len(header) < 30 or header[:2] != b"BM":
                    raise ValueError("not a BMP")
                bits = struct.unpack_from("<H", header, 28)[0]
                if bits not in {8, 24}:
                    self.error(path, 1, f"Model BMP uses unsupported {bits}-bit pixels; expected 8 or 24.")
            except (OSError, ValueError, struct.error) as exc:
                self.error(path, 1, f"Cannot inspect model BMP: {exc}.")

    def validate_revolt_definitions(self) -> None:
        path = self.root / "db" / "revolt.txt"
        if not path.exists():
            self.error(path, 1, "Revolt definitions are missing.")
            return
        text = read_text(path)
        if not balanced(text):
            self.error(path, 1, "Unbalanced revolt-definition braces or quotes.")
            return
        tags = set(
            re.findall(
                r"^\s*([A-Z0-9]{3})\s*=\s*\{",
                without_comments(text),
                re.M,
            )
        )
        for tag in sorted(tags):
            for block in find_top_level_blocks(text, tag):
                minimum = scenario_list(block.text, "minimum")
                extra = scenario_list(block.text, "extra")
                claims = scenario_list(block.text, "claims")
                overlaps = {
                    "minimum/extra": minimum & extra,
                    "minimum/claims": minimum & claims,
                    "extra/claims": extra & claims,
                }
                for lists, provinces in overlaps.items():
                    if provinces:
                        self.error(
                            path,
                            block.line,
                            f"Revolter {tag} repeats provinces {sorted(provinces)} across {lists}.",
                        )

    def run(self) -> int:
        self.load_registry()
        self.validate_tech_teams()
        self.validate_scenario()
        self.validate_leaders()
        self.validate_ai()
        self.validate_v2_visuals()
        self.validate_model_bmps()
        self.validate_revolt_definitions()
        v2_files = self.validate_required_structure()
        loaded = self.loaded_event_files()
        self.validate_event_ids(loaded, v2_files)
        self.validate_loaded_event_assets(loaded)
        self.validate_loaded_calendar_days(loaded)
        self.validate_dormant_ministers()
        self.validate_events(v2_files)
        self.validate_trigger_targets()
        self.validate_contamination()

        self.issues.sort(key=lambda item: (item.severity != "ERROR", str(item.path), item.line, item.message))
        for issue in self.issues:
            print(f"{issue.severity}: {issue.path}:{issue.line}: {issue.message}")
        errors = sum(issue.severity == "ERROR" for issue in self.issues)
        warnings = sum(issue.severity == "WARN" for issue in self.issues)
        print()
        print(f"India Mod V2 validation: {errors} error(s), {warnings} warning(s)")
        if errors:
            print("BUILD BLOCKED")
            return 1
        print("BUILD PASSED")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=SOURCE_ROOT)
    args = parser.parse_args()
    return Validator(args.root).run()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"VALIDATOR FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2)
