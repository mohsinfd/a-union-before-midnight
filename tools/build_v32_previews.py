#!/usr/bin/env python3
"""Build visual-QA contact sheets for V3.2 custom art."""

from __future__ import annotations

import csv
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont


ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "tools" / "data"
PICS_DIR = ROOT / "gfx" / "interface" / "pics"
EVENTS_DIR = ROOT / "gfx" / "events_pics"
FONT = ImageFont.load_default()


def contact_sheet(
    items: list[tuple[str, pathlib.Path]],
    output: pathlib.Path,
    columns: int,
    image_size: tuple[int, int],
) -> None:
    label_height = 22
    tile_width = image_size[0] + 12
    tile_height = image_size[1] + label_height + 12
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGB", (columns * tile_width, rows * tile_height), (28, 29, 28))
    draw = ImageDraw.Draw(sheet)
    for index, (label, path) in enumerate(items):
        x = (index % columns) * tile_width + 6
        y = (index // columns) * tile_height + 6
        with Image.open(path) as image:
            preview = image.convert("RGB").resize(image_size, Image.Resampling.NEAREST)
        sheet.paste(preview, (x, y))
        draw.text((x, y + image_size[1] + 4), label, fill=(235, 232, 220), font=FONT)
    sheet.save(output)


def main() -> None:
    with (DATA_DIR / "v32_art_manifest.csv").open(encoding="utf-8", newline="") as stream:
        art_rows = list(csv.DictReader(stream))
    tech = [
        (row["asset"], ROOT / pathlib.PurePosixPath(row["output"]))
        for row in art_rows
        if row["kind"] == "tech_team"
    ]
    events = [
        (row["asset"].removeprefix("india_v3_"), ROOT / pathlib.PurePosixPath(row["output"]))
        for row in art_rows
        if row["kind"] == "event"
    ]
    with (DATA_DIR / "personnel_art_manifest.csv").open(encoding="utf-8", newline="") as stream:
        personnel_rows = list(csv.DictReader(stream))
    personnel = [
        (row["asset"], PICS_DIR / f"{row['asset']}.bmp")
        for row in personnel_rows
    ]
    contact_sheet(tech, DATA_DIR / "v32_tech_preview.png", 8, (192, 192))
    contact_sheet(events, DATA_DIR / "v32_event_preview.png", 2, (400, 116))
    contact_sheet(personnel, DATA_DIR / "v32_personnel_preview.png", 11, (108, 150))
    print("Built V3.2 tech-team, event and personnel contact sheets.")


if __name__ == "__main__":
    main()
