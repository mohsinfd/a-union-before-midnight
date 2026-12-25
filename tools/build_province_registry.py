#!/usr/bin/env python3
"""Build the V3 province registry from the map files actually used by Darkest Hour."""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "tools" / "v3_config.json"
OUTPUT_PATH = ROOT / "tools" / "data" / "provinces.csv"
SCENARIO_PATH = ROOT / "scenarios" / "1933" / "british raj.inc"


def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="cp1252", errors="replace")


def parse_scenario_list(text: str, field: str) -> set[int]:
    match = re.search(rf"\b{re.escape(field)}\s*=\s*\{{([^}}]*)\}}", text, re.I | re.S)
    return set(map(int, re.findall(r"\b\d+\b", match.group(1)))) if match else set()


def load_names(path: pathlib.Path) -> dict[int, str]:
    names: dict[int, str] = {}
    with path.open(encoding="cp1252", errors="replace", newline="") as stream:
        for row in csv.reader(stream, delimiter=";"):
            match = re.fullmatch(r"PROV(\d+)", row[0] if row else "")
            if match and len(row) > 1:
                names[int(match.group(1))] = row[1]
    return names


def load_provinces(path: pathlib.Path) -> dict[int, list[str]]:
    provinces: dict[int, list[str]] = {}
    with path.open(encoding="cp1252", errors="replace", newline="") as stream:
        for row in csv.reader(stream, delimiter=";"):
            if row and row[0].isdigit():
                provinces[int(row[0])] = row
    return provinces


def scenario_owners(scenario_dir: pathlib.Path) -> dict[int, set[str]]:
    owners: dict[int, set[str]] = {}
    for path in scenario_dir.glob("*.inc"):
        text = read_text(path)
        for country_match in re.finditer(r"\bcountry\s*=\s*\{", text, re.I):
            start = country_match.end()
            depth = 1
            cursor = start
            while cursor < len(text) and depth:
                depth += (text[cursor] == "{") - (text[cursor] == "}")
                cursor += 1
            block = text[start : cursor - 1]
            tag_match = re.search(r"\btag\s*=\s*([A-Z0-9]{3})\b", block, re.I)
            if not tag_match:
                continue
            tag = tag_match.group(1).upper()
            for province in parse_scenario_list(block, "ownedprovinces"):
                owners.setdefault(province, set()).add(tag)
    return owners


def build_registry(game_root: pathlib.Path, output: pathlib.Path) -> int:
    local_map_root = ROOT / "map" / "Map_1"
    map_root = (
        local_map_root
        if (local_map_root / "Province.csv").exists()
        and (local_map_root / "province_names.csv").exists()
        else game_root / "map" / "Map_1"
    )
    province_path = map_root / "Province.csv"
    names_path = map_root / "province_names.csv"
    for required in (province_path, names_path, SCENARIO_PATH):
        if not required.exists():
            raise FileNotFoundError(required)

    names = load_names(names_path)
    provinces = load_provinces(province_path)
    scenario_text = read_text(SCENARIO_PATH)
    india_owned = parse_scenario_list(scenario_text, "ownedprovinces")
    india_controlled = parse_scenario_list(scenario_text, "controlledprovinces")
    india_national = parse_scenario_list(scenario_text, "nationalprovinces")
    owners = scenario_owners(SCENARIO_PATH.parent)

    nearby = set(range(1406, 1541)) | {1278, 1612}
    selected = sorted(nearby | india_owned | india_national)
    output.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "province_id",
        "name",
        "area",
        "region",
        "terrain",
        "infrastructure",
        "beaches",
        "port_allowed",
        "port_seazone",
        "ic",
        "manpower",
        "oil",
        "metal",
        "energy",
        "rare_materials",
        "scenario_owners",
        "ind_owned_1933",
        "ind_controlled_1933",
        "ind_national_1933",
        "source",
    ]
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for province_id in selected:
            row = provinces.get(province_id)
            if not row:
                continue
            writer.writerow(
                {
                    "province_id": province_id,
                    "name": names.get(province_id, f"PROV{province_id}"),
                    "area": row[2],
                    "region": row[3],
                    "terrain": row[6],
                    "infrastructure": row[9],
                    "beaches": row[11],
                    "port_allowed": row[12],
                    "port_seazone": row[13],
                    "ic": row[14],
                    "manpower": row[15],
                    "oil": row[16],
                    "metal": row[17],
                    "energy": row[18],
                    "rare_materials": row[19],
                    "scenario_owners": "|".join(sorted(owners.get(province_id, set()))),
                    "ind_owned_1933": "yes" if province_id in india_owned else "no",
                    "ind_controlled_1933": "yes" if province_id in india_controlled else "no",
                    "ind_national_1933": "yes" if province_id in india_national else "no",
                    "source": str(names_path),
                }
            )
    print(f"Wrote {len(selected)} authoritative province rows to {output}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", type=pathlib.Path)
    parser.add_argument("--output", type=pathlib.Path, default=OUTPUT_PATH)
    args = parser.parse_args()
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    game_root = args.game_root or pathlib.Path(config["game_root"])
    return build_registry(game_root, args.output)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
