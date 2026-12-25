#!/usr/bin/env python3
"""Build V3.2 event and tech-team art from distinct period source images.

All inputs are packaged in the source mod. The generated outputs are therefore
offline-reproducible and deployment never needs network access.
"""

from __future__ import annotations

import csv
import hashlib
import pathlib

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_DIR = ROOT / "gfx" / "events_pics"
PIC_DIR = ROOT / "gfx" / "interface" / "pics"
TECH_SOURCE_DIR = ROOT / "tools" / "art_sources" / "tech_teams"
EVENT_SOURCE_DIR = ROOT / "tools" / "art_sources" / "events"
MANIFEST = ROOT / "tools" / "data" / "v32_art_manifest.csv"

EVENT_DONORS = {
    "india_v3_independence": ROOT / "docs" / "assets" / "india_v2_independence_source.png",
    "india_v3_industry": ROOT / "docs" / "assets" / "india_v2_industry_source.png",
    "india_v3_armed_forces": ROOT / "docs" / "assets" / "india_v2_armed_forces_source.png",
    "india_v3_german_mission": "german_military_mission.bmp",
    "india_v3_german_panzer": EVENT_SOURCE_DIR / "india_v3_german_panzer_forum_safe.png",
    "india_v3_german_war_aims": EVENT_SOURCE_DIR / "india_v3_german_war_aims_forum_safe.png",
    "india_v3_japan_yokosuka": "yamato_class.bmp",
    "india_v3_japan_china": "Marco_Polo_bridge.bmp",
    "india_v3_japan_bose": "india_bose_independence.bmp",
    "india_v3_japan_ina": "asienkorps.bmp",
    "india_v3_japan_imphal": "Gurkha.bmp",
    "india_v3_japan_war_aims": "japanese_flag.bmp",
    "india_v3_japan_imphal_campaign": "japanese_hq.bmp",
    "india_v3_japan_imphal_victory": "japan_victory.bmp",
    "india_v3_japan_settlement": "asianpartition.bmp",
    "india_v3_world_abyssinia": "italia_ethiopia.bmp",
    "india_v3_world_spain": "spanish_civil_war_communist.bmp",
    "india_v3_world_china": "usavolunteers_china.bmp",
    "india_v3_world_anschluss": "anschluss.bmp",
    "india_v3_world_munich": "Munich.bmp",
    "india_v3_world_prague": "prague.bmp",
    "india_v3_world_poland": "Poland_Invasion.bmp",
    "india_v3_revisionist_reckoning": "dec_Hitler_Japan.bmp",
    "india_v3_revisionist_settlement": "Hitler_Japan.bmp",
    "india_v3_elite_frontier": "British_Raj.bmp",
    "india_v3_elite_airborne": "Russian_Airborne.bmp",
    "india_v3_elite_penetration": "guard_airborne.bmp",
    "india_v3_elite_marines": "royal_navy.bmp",
    "fall_of_brauchitsch": EVENT_SOURCE_DIR / "fall_of_brauchitsch_forum_safe.png",
    "generali": "Field_Marshall_Ceremony.bmp",
    "hjmar_schacht": "Schacht_Reichsbank.bmp",
    "walther_funk": EVENT_SOURCE_DIR / "walther_funk_forum_safe.png",
}
INHERITED_EVENT_ASSETS = {
    "fall_of_brauchitsch",
    "generali",
    "hjmar_schacht",
    "walther_funk",
}

TECH_DONORS = {
    "TT250001": TECH_SOURCE_DIR / "TT250001_railways.png",
    "TT250002": TECH_SOURCE_DIR / "TT250002_tata_steel.png",
    "TT250003": TECH_SOURCE_DIR / "TT250003_iacs.png",
    "TT250004": TECH_SOURCE_DIR / "TT250004_mes.png",
    "TT250005": TECH_SOURCE_DIR / "TT250005_custom.png",
    "TT250006": TECH_SOURCE_DIR / "TT250006_custom.png",
    "TT250007": TECH_SOURCE_DIR / "TT250007_custom.png",
    "TT250008": TECH_SOURCE_DIR / "TT250008_custom.png",
    "TT250009": TECH_SOURCE_DIR / "TT250009_custom.png",
    "TT250010": TECH_SOURCE_DIR / "TT250010_custom.png",
    "TT250011": TECH_SOURCE_DIR / "TT250011_custom.png",
    "TT250012": TECH_SOURCE_DIR / "TT250012_custom.png",
    "TT250013": TECH_SOURCE_DIR / "TT250013_custom.png",
    "TT250014": TECH_SOURCE_DIR / "TT250014_custom.png",
    "TT250015": TECH_SOURCE_DIR / "TT250015_custom.png",
    "TT250016": TECH_SOURCE_DIR / "TT250016_custom.png",
    "TT250017": TECH_SOURCE_DIR / "TT250017_custom.png",
    "TT250018": TECH_SOURCE_DIR / "TT250018_custom.png",
    "TT250019": TECH_SOURCE_DIR / "TT250019_custom.png",
    "TT250020": TECH_SOURCE_DIR / "TT250020_custom.png",
    "TT250021": TECH_SOURCE_DIR / "TT250021_custom.png",
    "TT250022": TECH_SOURCE_DIR / "TT250022_custom.png",
    "TT250023": TECH_SOURCE_DIR / "TT250023_custom.png",
    "TT250024": TECH_SOURCE_DIR / "TT250024_custom.png",
    "TT250025": TECH_SOURCE_DIR / "TT250025_custom.png",
    "TT250026": TECH_SOURCE_DIR / "TT250026_custom.png",
    "TT250027": TECH_SOURCE_DIR / "TT250027_custom.png",
    "TT250028": TECH_SOURCE_DIR / "TT250028_custom.png",
    "TT250029": TECH_SOURCE_DIR / "TT250029_custom.png",
    "TT250030": TECH_SOURCE_DIR / "TT250030_custom.png",
    "TT250031": TECH_SOURCE_DIR / "TT250031_custom.png",
}


def open_rgb(path: pathlib.Path) -> Image.Image:
    if not path.exists():
        raise FileNotFoundError(path)
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def event_image(path: pathlib.Path) -> Image.Image:
    image = ImageOps.fit(
        open_rgb(path),
        (400, 116),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.42),
    )
    source_pixels = list(image.get_flattened_data())
    cleaned_pixels = []
    for red, green, blue in source_pixels:
        chroma_key = green > 135 and green > red * 1.28 and green > blue * 1.18
        cleaned_pixels.append((34, 34, 31) if chroma_key else (red, green, blue))
    image.putdata(cleaned_pixels)
    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.06)
    image = image.filter(ImageFilter.UnsharpMask(radius=0.8, percent=90, threshold=4))
    image = ImageOps.colorize(image, black=(25, 28, 27), white=(226, 217, 196))
    # A restrained Indian service edge makes these V3 assets identifiable
    # without covering the historical photograph.
    pixels = image.load()
    bands = ((0, (214, 124, 36)), (2, (236, 236, 226)), (4, (26, 112, 38)))
    for start, color in bands:
        for x in range(start, start + 2):
            for y in range(116):
                pixels[x, y] = color
    return image


def tech_image(path: pathlib.Path) -> Image.Image:
    source = open_rgb(path)
    width, height = source.size
    if width <= 48 and height <= 64:
        background = Image.new("RGB", (96, 96), (32, 32, 30))
        portrait = ImageOps.fit(
            source,
            (66, 92),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.35),
        )
        background.paste(portrait, (15, 2))
        source = background
    image = ImageOps.fit(
        source,
        (92, 92),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.42),
    )
    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.08)
    image = image.filter(ImageFilter.UnsharpMask(radius=0.7, percent=100, threshold=3))
    canvas = Image.new("L", (96, 96), 18)
    canvas.paste(image, (2, 2))
    return canvas


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build() -> None:
    rows: list[dict[str, str]] = []
    for asset, donor_reference in EVENT_DONORS.items():
        donor = (
            donor_reference
            if isinstance(donor_reference, pathlib.Path)
            else EVENT_DIR / donor_reference
        )
        output = EVENT_DIR / f"{asset}.bmp"
        event_image(donor).save(output, format="BMP")
        rows.append(
            {
                "asset": asset,
                "kind": (
                    "inherited_event"
                    if asset in INHERITED_EVENT_ASSETS
                    else "event"
                ),
                "source": donor.relative_to(ROOT).as_posix(),
                "output": output.relative_to(ROOT).as_posix(),
                "sha256": digest(output),
                "provenance": (
                    "generated original"
                    if donor.is_relative_to(ROOT / "docs" / "assets")
                    or donor.is_relative_to(EVENT_SOURCE_DIR)
                    else "distinct packaged period photograph"
                ),
            }
        )
        print(f"BUILT {asset} <- {donor.name}")

    for asset, donor in TECH_DONORS.items():
        output = PIC_DIR / f"{asset}.bmp"
        tech_image(donor).save(output, format="BMP")
        rows.append(
            {
                "asset": asset,
                "kind": "tech_team",
                "source": donor.relative_to(ROOT).as_posix(),
                "output": output.relative_to(ROOT).as_posix(),
                "sha256": digest(output),
                "provenance": (
                    "generated original"
                    if donor.is_relative_to(TECH_SOURCE_DIR)
                    else "distinct packaged historical source"
                ),
            }
        )
        print(f"BUILT {asset} <- {donor.name}")

    hashes: dict[str, str] = {}
    for row in rows:
        prior = hashes.get(row["sha256"])
        if prior:
            raise ValueError(f"{row['asset']} duplicates the rendered bytes of {prior}.")
        hashes[row["sha256"]] = row["asset"]

    with MANIFEST.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["asset", "kind", "source", "output", "sha256", "provenance"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nBuilt {len(rows)} unique V3.2 art assets.")


if __name__ == "__main__":
    build()
