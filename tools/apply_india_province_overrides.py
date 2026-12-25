#!/usr/bin/env python3
"""Build conservative India V3 map CSV overrides from the installed Map_1 data."""

from __future__ import annotations

import csv
import json
import pathlib
import re
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "tools" / "v3_config.json").read_text(encoding="utf-8"))
BASE_MAP = pathlib.Path(CONFIG["game_root"]) / "map" / "Map_1"
OUTPUT_MAP = ROOT / "map" / "Map_1"
OVERRIDES_PATH = ROOT / "tools" / "data" / "province_overrides.csv"

PROVINCE_COLUMNS = {
    "terrain": 6,
    "infrastructure": 9,
    "oil": 16,
    "metal": 17,
    "energy": 18,
    "rares": 19,
}
RESOURCE_KEYS = ("oil", "metal", "energy", "rares")


def load_rows(path: pathlib.Path, delimiter: str = ";") -> list[list[str]]:
    with path.open(encoding="latin-1", newline="") as stream:
        return list(csv.reader(stream, delimiter=delimiter))


def write_rows(path: pathlib.Path, rows: list[list[str]], delimiter: str = ";") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="latin-1", newline="") as stream:
        csv.writer(stream, delimiter=delimiter, lineterminator="\n").writerows(rows)


def load_overrides() -> list[dict[str, str]]:
    with OVERRIDES_PATH.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    seen: set[int] = set()
    for row in rows:
        province_id = int(row["province_id"])
        if province_id in seen:
            raise ValueError(f"Duplicate province override for {province_id}.")
        seen.add(province_id)
        for key, value in tuple(row.items()):
            row[key] = value.strip()
    return rows


def province_index(rows: list[list[str]]) -> dict[int, list[str]]:
    return {int(row[0]): row for row in rows if row and row[0].isdigit()}


def name_index(rows: list[list[str]]) -> dict[int, list[str]]:
    result: dict[int, list[str]] = {}
    for row in rows:
        match = re.fullmatch(r"PROV(\d+)", row[0] if row else "")
        if match:
            result[int(match.group(1))] = row
    return result


def resource_totals(provinces: dict[int, list[str]]) -> dict[str, int]:
    return {
        key: sum(int(row[column] or 0) for row in provinces.values())
        for key, column in PROVINCE_COLUMNS.items()
        if key in RESOURCE_KEYS
    }


def apply_expected_change(
    row: list[str],
    province_id: int,
    key: str,
    expected: str,
    replacement: str,
) -> bool:
    if not expected and not replacement:
        return False
    if not expected or not replacement:
        raise ValueError(f"Province {province_id} has an incomplete {key} override.")
    column = PROVINCE_COLUMNS[key]
    if row[column].casefold() != expected.casefold():
        raise ValueError(
            f"Province {province_id} expected {key} {expected!r}, found {row[column]!r}."
        )
    row[column] = replacement
    return True


def main() -> int:
    province_source = BASE_MAP / "Province.csv"
    names_source = BASE_MAP / "province_names.csv"
    for required in (province_source, names_source, OVERRIDES_PATH):
        if not required.exists():
            raise FileNotFoundError(required)

    province_rows = load_rows(province_source)
    name_rows = load_rows(names_source)
    provinces = province_index(province_rows)
    names = name_index(name_rows)
    baseline_totals = resource_totals(provinces)
    changed_fields = 0

    for override in load_overrides():
        province_id = int(override["province_id"])
        province = provinces.get(province_id)
        name_row = names.get(province_id)
        if province is None or name_row is None:
            raise ValueError(f"Province {province_id} is missing from the installed Map_1 data.")

        old_name = override["old_name"]
        new_name = override["new_name"]
        if old_name or new_name:
            if not old_name or not new_name:
                raise ValueError(f"Province {province_id} has an incomplete name override.")
            if len(name_row) < 2 or name_row[1].casefold() != old_name.casefold():
                found = name_row[1] if len(name_row) > 1 else ""
                raise ValueError(
                    f"Province {province_id} expected name {old_name!r}, found {found!r}."
                )
            for index in range(1, len(name_row)):
                if name_row[index].casefold() == old_name.casefold():
                    name_row[index] = new_name
            changed_fields += 1

        for key in PROVINCE_COLUMNS:
            changed_fields += apply_expected_change(
                province,
                province_id,
                key,
                override[f"old_{key}"],
                override[f"new_{key}"],
            )

    final_totals = resource_totals(provinces)
    if final_totals != baseline_totals:
        raise ValueError(
            f"Resource conservation failed: baseline={baseline_totals}, final={final_totals}"
        )

    write_rows(OUTPUT_MAP / "Province.csv", province_rows)
    write_rows(OUTPUT_MAP / "province_names.csv", name_rows)
    print(
        f"Applied {changed_fields} guarded province-field changes; "
        f"resources conserved at {final_totals}."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
