#!/usr/bin/env python3
"""Render Darkest Hour sprite sheets with their external palettes for review."""

from __future__ import annotations

import argparse
import pathlib
import re

from PIL import Image, ImageDraw


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPRITES = ROOT / "gfx" / "map" / "units"
PALETTES = ROOT / "gfx" / "palette"


def value(text: str, key: str) -> str:
    match = re.search(rf'\b{key}\s*=\s*"([^"]+)"', text, re.I)
    if not match:
        raise ValueError(f"Missing {key} in sprite descriptor")
    return match.group(1)


def render(descriptor: pathlib.Path, frame: int = 0) -> Image.Image:
    text = descriptor.read_text(encoding="latin-1")
    frames_match = re.search(r"\bFrames\s*=\s*(\d+)", text, re.I)
    frames = int(frames_match.group(1)) if frames_match else 1
    sheet = Image.open(SPRITES / "bmp" / value(text, "Bitmap"))
    palette_ref = value(text, "Palette")
    palette_path = PALETTES / palette_ref
    if not palette_path.exists() and not palette_path.suffix:
        palette_path = palette_path.with_suffix(".bmp")
    palette = Image.open(palette_path)
    sheet.putpalette(palette.getpalette())
    frame_width = sheet.width // frames
    frame = sheet.crop((frame_width * frame, 0, frame_width * (frame + 1), sheet.height))
    rgba = frame.convert("RGBA")
    pixels = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            red, green, blue, _ = pixels[x, y]
            if red > 235 and blue > 235 and green < 40:
                pixels[x, y] = (red, green, blue, 0)
    return rgba


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=ROOT / "tools" / "reports" / "sprite_preview.png",
    )
    args = parser.parse_args()
    descriptors = [
        ("B&I ENG", SPRITES / "T-INFANTRY A-STAND C-ENG L-1.spr"),
        ("B&I AST", SPRITES / "T-INFANTRY A-STAND C-AST L-1.spr"),
        ("B&I TUR", SPRITES / "T-INFANTRY A-STAND C-TUR L-1.spr"),
        ("B&I MIN", SPRITES / "T-INFANTRY A-STAND C-MIN L-1.spr"),
        ("B&I U02", SPRITES / "T-INFANTRY A-STAND C-U02 L-1.spr"),
        ("India regular", SPRITES / "T-INFANTRY A-STAND C-IND L-1.spr"),
        ("India Gurkha", SPRITES / "T-d_05 A-STAND C-IND L-1.spr"),
    ]
    canvas = Image.new("RGB", (720, len(descriptors) * 120), (224, 226, 220))
    draw = ImageDraw.Draw(canvas)
    for row, (label, descriptor) in enumerate(descriptors):
        sprite = render(descriptor).resize((400, 200), Image.Resampling.NEAREST)
        top = row * 120
        canvas.paste(sprite, (260, top - 40), sprite)
        draw.text((18, top + 48), label, fill=(20, 24, 24))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
