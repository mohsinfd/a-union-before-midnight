#!/usr/bin/env python3
"""Generate the complete India V3 formation and unit naming catalogue."""

from __future__ import annotations

import csv
import pathlib
import sys
from collections.abc import Iterable


ROOT = pathlib.Path(__file__).resolve().parents[1]


def roman(number: int) -> str:
    values = (
        (1000, "M"),
        (900, "CM"),
        (500, "D"),
        (400, "CD"),
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    )
    result: list[str] = []
    for value, numeral in values:
        count, number = divmod(number, value)
        result.extend([numeral] * count)
    return "".join(result)


def ordinal(number: int) -> str:
    if 10 <= number % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{number}{suffix}"


def numbered(count: int, template: str) -> list[str]:
    return [template.format(n=index, ordinal=ordinal(index), roman=roman(index)) for index in range(1, count + 1)]


def replace_country_rows(path: pathlib.Path, replacement: Iterable[list[str]]) -> None:
    # Latin-1 is deliberately used as a byte-preserving transport. Several
    # inherited B&I names contain bytes undefined by Windows-1252.
    with path.open(encoding="latin-1", newline="") as stream:
        rows = list(csv.reader(stream, delimiter=";"))

    output: list[list[str]] = []
    inserted = False
    new_rows = list(replacement)
    for row in rows:
        if row and row[0].upper() == "IND":
            if not inserted:
                output.extend(new_rows)
                inserted = True
            continue
        output.append(row)
    if not inserted:
        output.extend(new_rows)

    with path.open("w", encoding="latin-1", newline="") as stream:
        writer = csv.writer(stream, delimiter=";", lineterminator="\n")
        writer.writerows(output)


def formation_rows(names: Iterable[str]) -> list[list[str]]:
    return [["IND", name] for name in names]


def unit_rows(catalogue: dict[str, list[str]]) -> list[list[str]]:
    return [["IND", unit_type, name] for unit_type, names in catalogue.items() for name in names]


def build_unit_catalogue() -> dict[str, list[str]]:
    headquarters = [
        "Northern Army Command",
        "Western Army Command",
        "Eastern Army Command",
        "Southern Army Command",
        "Central Army Command",
        "North-West Frontier Command",
        "Burma Army Command",
        "Deccan Army Command",
        "Bengal Army Command",
        "Indian Ocean Expeditionary Command",
        "Strategic Reserve Command",
        "Airborne Forces Command",
        "Armoured Forces Command",
        "Coastal Defence Command",
        "Home Forces Command",
        "Supreme Headquarters India",
    ]
    garrisons = [
        "Delhi Garrison Division",
        "Bombay Garrison Division",
        "Calcutta Garrison Division",
        "Madras Garrison Division",
        "Karachi Garrison Division",
        "Rangoon Garrison Division",
        "Andaman Garrison Division",
        "Ceylon Garrison Division",
    ] + numbered(32, "{ordinal} Indian Fortress Division")
    mountains = [
        "1st Gurkha Mountain Division",
        "2nd Gurkha Mountain Division",
        "3rd Gurkha Mountain Division",
        "4th Gurkha Mountain Division",
        "5th Gurkha Mountain Division",
        "6th Gurkha Mountain Division",
        "7th Himalayan Division",
        "8th Himalayan Division",
    ] + numbered(16, "{ordinal} Indian Mountain Division")

    ship_names = {
        "CV": [
            "INS Vikrant",
            "INS Viraat",
            "INS Vishal",
            "INS Samudragupta",
            "INS Chandragupta",
            "INS Ashoka",
            "INS Harsha",
            "INS Rajendra",
            "INS Shalivahana",
            "INS Akbar",
            "INS Shivaji",
            "INS Ranjit Singh",
        ],
        "27": [
            "INS Vikram",
            "INS Viraaj",
            "INS Kaveri",
            "INS Godavari",
            "INS Narmada",
            "INS Krishna",
            "INS Mahanadi",
            "INS Tapti",
            "INS Sabarmati",
            "INS Sutlej",
            "INS Teesta",
            "INS Periyar",
        ],
        "31": [
            "INS Aryavarta",
            "INS Magadha",
            "INS Maurya",
            "INS Satavahana",
            "INS Pallava",
            "INS Chalukya",
            "INS Chola",
            "INS Chera",
            "INS Pandya",
            "INS Kalinga",
            "INS Ahom",
            "INS Maratha",
        ],
        "BB": [
            "INS Himalaya",
            "INS Vindhyagiri",
            "INS Brahmaputra",
            "INS Ganga",
            "INS Yamuna",
            "INS Indus",
            "INS Sahyadri",
            "INS Nilgiri",
            "INS Aravalli",
            "INS Satpura",
            "INS Karakoram",
            "INS Kanchenjunga",
        ],
        "BC": [
            "INS Taragiri",
            "INS Udayagiri",
            "INS Shivalik",
            "INS Trishul",
            "INS Talwar",
            "INS Teer",
            "INS Ranvijay",
            "INS Rana",
            "INS Rajput",
            "INS Ranjit",
            "INS Mysore",
            "INS Delhi",
        ],
        "CA": [
            "INS Hindustan",
            "INS Rajputana",
            "INS Bengal",
            "INS Bombay",
            "INS Madras",
            "INS Orissa",
            "INS Deccan",
            "INS Bihar",
            "INS Punjab",
            "INS Sindh",
            "INS Assam",
            "INS Mysore",
            "INS Travancore",
            "INS Kashmir",
            "INS Malabar",
            "INS Konkan",
            "INS Carnatic",
            "INS Rohilkhand",
            "INS Kumaon",
            "INS Bundelkhand",
            "INS Gondwana",
            "INS Marwar",
            "INS Mewar",
            "INS Kutch",
        ],
        "CL": [
            "INS Delhi",
            "INS Bombay",
            "INS Calcutta",
            "INS Madras",
            "INS Karachi",
            "INS Rangoon",
            "INS Cochin",
            "INS Visakhapatnam",
            "INS Colombo",
            "INS Chittagong",
            "INS Goa",
            "INS Porbandar",
            "INS Surat",
            "INS Mangalore",
            "INS Tuticorin",
            "INS Kandla",
            "INS Paradip",
            "INS Haldia",
            "INS Quilon",
            "INS Jaffna",
            "INS Baroda",
            "INS Gwalior",
            "INS Jaipur",
            "INS Jodhpur",
            "INS Hyderabad",
            "INS Bangalore",
            "INS Poona",
            "INS Nagpur",
            "INS Lucknow",
            "INS Patna",
        ],
    }

    catalogue = {
        "HQ": headquarters,
        "Inf": numbered(96, "{ordinal} Indian Infantry Division"),
        "Gar": garrisons,
        "Cav": numbered(24, "{ordinal} Indian Cavalry Division"),
        "Mot": numbered(36, "{ordinal} Indian Motorised Division"),
        "Mec": numbered(36, "{ordinal} Indian Mechanised Division"),
        "L ARM": numbered(24, "{ordinal} Indian Light Armoured Division"),
        "Arm": numbered(30, "{ordinal} Indian Armoured Division"),
        "Par": numbered(16, "{ordinal} Indian Airborne Division"),
        "Mar": numbered(16, "{ordinal} Indian Marine Division"),
        "Mtn": mountains,
        "45": [
            "1st King George V's Own Gurkha Rifles Division",
            "2nd King Edward VII's Own Gurkha Rifles Division",
            "3rd Queen Alexandra's Own Gurkha Rifles Division",
            "4th Prince of Wales's Own Gurkha Rifles Division",
            "5th Royal Gurkha Rifles Division",
            "6th Gurkha Rifles Division",
            "7th Gurkha Rifles Division",
            "8th Gurkha Rifles Division",
            "9th Gurkha Rifles Division",
            "10th Gurkha Rifles Division",
            "11th Gurkha Rifles Division",
            "12th Gurkha Rifles Division",
        ] + numbered(12, "{ordinal} Indian Gurkha Rifles Division"),
        "Mil": numbered(60, "{ordinal} Indian Territorial Division"),
        "Fig": numbered(64, "No. {n} Fighter Wing"),
        "Int F": numbered(64, "No. {n} Air Defence Wing"),
        "Esc F": numbered(32, "No. {n} Long-Range Escort Wing"),
        "Str": numbered(32, "No. {n} Strategic Bomber Wing"),
        "Tac": numbered(64, "No. {n} Tactical Bomber Wing"),
        "CAS": numbered(64, "No. {n} Army Cooperation Wing"),
        "Nav": numbered(64, "No. {n} Maritime Strike Wing"),
        "Trp": numbered(32, "No. {n} Air Transport Wing"),
        "V1": numbered(16, "{ordinal} Guided Bomb Group"),
        "V2": numbered(16, "{ordinal} Ballistic Rocket Group"),
        **ship_names,
        "DD": numbered(40, "{ordinal} Indian Destroyer Flotilla"),
        "SS": numbered(32, "{ordinal} Indian Submarine Flotilla"),
        "NS": [
            "INS Chakra",
            "INS Arihant",
            "INS Arighat",
            "INS Aridhaman",
            "INS Ashwin",
            "INS Anant",
            "INS Abhay",
            "INS Advait",
            "INS Akshay",
            "INS Aparajit",
            "INS Amogh",
            "INS Atulya",
        ],
        "TP": numbered(40, "{ordinal} Indian Transport Flotilla"),
    }
    return catalogue


def main() -> int:
    army_names = [f"{roman(index)} Indian Army Corps" for index in range(1, 201)]
    air_names = [f"No. {index} Indian Air Group" for index in range(1, 101)]
    navy_names = [
        "Arabian Sea Fleet",
        "Bay of Bengal Fleet",
        "Indian Ocean Fleet",
    ] + [f"{ordinal(index)} Indian Naval Task Force" for index in range(1, 98)]

    replace_country_rows(ROOT / "db" / "armynames.csv", formation_rows(army_names))
    replace_country_rows(ROOT / "db" / "airnames.csv", formation_rows(air_names))
    replace_country_rows(ROOT / "db" / "navynames.csv", formation_rows(navy_names))
    replace_country_rows(ROOT / "db" / "unitnames.csv", unit_rows(build_unit_catalogue()))

    print("Applied complete India V3 army, air, navy, and unit naming catalogues.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
