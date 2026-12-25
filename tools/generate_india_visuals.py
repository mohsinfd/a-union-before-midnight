#!/usr/bin/env python3
"""Generate the complete India V3 sprite and model-art namespace.

Map animations reuse proven Blood and Iron frame sheets while selecting
Indian-appropriate Commonwealth donors. Every service receives a strongly
distinct Indian palette, while unit panels and production icons receive a
compact Indian roundel and tricolour service bar. The generator also supplies
the complete in-game IND flag namespace. Only Python's standard library is
required so the normal V3 BAT can reproduce the assets.
"""

from __future__ import annotations

import colorsys
import csv
import hashlib
import math
import pathlib
import re
import struct
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
SPRITE_DIR = ROOT / "gfx" / "map" / "units"
SPRITE_BMP_DIR = SPRITE_DIR / "bmp"
PALETTE_DIR = ROOT / "gfx" / "palette"
MODEL_DIR = ROOT / "gfx" / "interface" / "models"
COUNTRY_PATH = ROOT / "db" / "country.csv"
MANIFEST_PATH = ROOT / "tools" / "data" / "india_visual_manifest.csv"

PERSONNEL_TYPES = {
    "INFANTRY",
    "BERGSJAEGER",
    "CAVALRY",
    "PARATROOPER",
    "MARINE",
    "GARRISON",
    "HQ",
    "MILITIA",
}
LAND_EQUIPMENT_TYPES = {
    "MOTORIZED",
    "MECHANIZED",
    "L_PANZER",
    "PANZER",
}
AIR_EQUIPMENT_TYPES = {
    "FIGHTER",
    "INTERCEPTOR",
    "BOMBER",
    "TACTICAL",
    "NAVAL",
    "CAS",
    "TRANSPORTPLANE",
    "FLYING_BOMB",
    "ROCKET",
    "ROCKET_INTERCEPTOR",
}
NAVAL_EQUIPMENT_TYPES = {
    "BATTLESHIP",
    "LIGHT_CRUISER",
    "HEAVY_CRUISER",
    "BATTLECRUISER",
    "DESTROYER",
    "CARRIER",
    "ESCORT_CARRIER",
    "SUBMARINE",
    "TRANSPORT",
}
EQUIPMENT_TYPES = LAND_EQUIPMENT_TYPES | AIR_EQUIPMENT_TYPES | NAVAL_EQUIPMENT_TYPES
SAFFRON = (255, 153, 51)
WHITE = (245, 245, 238)
GREEN = (19, 136, 8)
NAVY = (0, 0, 128)


def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="latin-1")


def update_country_visual_mapping() -> None:
    with COUNTRY_PATH.open(encoding="latin-1", newline="") as stream:
        rows = list(csv.reader(stream, delimiter=";"))
    found = False
    for row in rows:
        if row and row[0].upper() == "IND":
            while len(row) < 8:
                row.append("")
            row[3] = "IND"
            row[4] = "IND"
            row[5] = "IND"
            found = True
    if not found:
        raise ValueError("IND is missing from db/country.csv.")
    with COUNTRY_PATH.open("w", encoding="latin-1", newline="") as stream:
        csv.writer(stream, delimiter=";", lineterminator="\n").writerows(rows)


def sprite_type(path: pathlib.Path) -> str:
    match = re.match(r"T-([^ ]+)", path.name, re.I)
    return match.group(1).upper() if match else ""


def referenced_value(text: str, key: str) -> str:
    match = re.search(rf'\b{re.escape(key)}\s*=\s*"([^"]+)"', text, re.I)
    if not match:
        raise ValueError(f"Sprite descriptor has no {key}: {text[:80]!r}")
    return match.group(1)


def palette_path(reference: str) -> pathlib.Path:
    path = PALETTE_DIR / reference
    if path.exists():
        return path
    if not path.suffix:
        path = path.with_suffix(".bmp")
    if not path.exists():
        raise FileNotFoundError(path)
    return path


def indianize_palette(source: pathlib.Path, scheme: str) -> tuple[pathlib.Path, str]:
    safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", source.stem)
    target_name = f"V3-IND-{scheme.upper()}-{safe_stem}.bmp"
    target = PALETTE_DIR / target_name
    data = bytearray(source.read_bytes())
    if data[:2] != b"BM" or len(data) < 54:
        raise ValueError(f"Invalid palette BMP: {source}")
    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    dib_size = struct.unpack_from("<I", data, 14)[0]
    bits = struct.unpack_from("<H", data, 28)[0]
    if bits != 8:
        raise ValueError(f"Palette BMP must be indexed 8-bit: {source}")
    table_start = 14 + dib_size
    target_hues = {
        "khaki": (42 / 360, 0.58, 0.78),
        "gurkha": (105 / 360, 0.50, 0.78),
        "olive": (92 / 360, 0.48, 0.70),
        "air": (195 / 360, 0.42, 0.92),
        "navy": (210 / 360, 0.30, 0.72),
    }
    if scheme not in target_hues:
        raise ValueError(f"Unknown India palette scheme: {scheme}")
    target_hue, target_saturation, lightness_scale = target_hues[scheme]

    for offset in range(table_start, pixel_offset - 3, 4):
        blue, green, red, reserved = data[offset : offset + 4]
        maximum = max(red, green, blue)
        minimum = min(red, green, blue)
        saturated = maximum - minimum
        neon_key = (
            (red > 220 and blue > 180 and green < 90)
            or (green > 220 and red < 90)
            or (blue > 220 and green > 170 and red < 90)
        )
        if neon_key:
            continue
        luminance = (red * 30 + green * 59 + blue * 11) // 100
        if luminance < 24 or luminance > 232:
            continue

        hue, lightness, saturation = colorsys.rgb_to_hls(
            red / 255,
            green / 255,
            blue / 255,
        )
        if scheme == "air" and saturation > 0.45:
            if hue < 0.08 or hue > 0.96:
                # Turn RAF-style red markings into a saffron centre.
                red, green, blue = (
                    round(255 * min(1.0, lightness * 1.6)),
                    round(153 * min(1.0, lightness * 1.6)),
                    round(51 * min(1.0, lightness * 1.6)),
                )
                data[offset : offset + 4] = bytes((blue, green, red, reserved))
                continue
            if 0.52 <= hue <= 0.72:
                # Blue outer markings become Indian green; white is retained.
                red, green, blue = (
                    round(19 * min(1.0, lightness * 1.6)),
                    round(136 * min(1.0, lightness * 1.6)),
                    round(8 * min(1.0, lightness * 1.6)),
                )
                data[offset : offset + 4] = bytes((blue, green, red, reserved))
                continue
        warm_detail = (
            red > 90
            and red > green * 1.12
            and green > blue * 1.18
            and saturation > 0.28
            and (hue < 0.12 or hue > 0.96)
        )
        if warm_detail:
            continue

        # Uniform cloth, paint and metal occupy the muted mid-tone ranges of
        # B&I palettes. Hue those ranges while retaining the donor shading.
        if saturation <= 0.62:
            new_lightness = min(0.84, max(0.10, lightness * lightness_scale))
            new_saturation = min(
                0.62,
                max(target_saturation, saturation * 0.65),
            )
            new_red, new_green, new_blue = colorsys.hls_to_rgb(
                target_hue,
                new_lightness,
                new_saturation,
            )
            red = round(new_red * 255)
            green = round(new_green * 255)
            blue = round(new_blue * 255)
            data[offset : offset + 4] = bytes((blue, green, red, reserved))
    target.write_bytes(data)
    return target, target_name


def create_sprite_descriptor(
    donor: pathlib.Path,
    target: pathlib.Path,
    scheme: str | None,
) -> tuple[str, str]:
    text = read_text(donor)
    bitmap_reference = referenced_value(text, "Bitmap")
    bitmap = SPRITE_BMP_DIR / bitmap_reference
    if not bitmap.exists():
        raise FileNotFoundError(bitmap)
    palette_reference = referenced_value(text, "Palette")
    palette = palette_path(palette_reference)
    final_palette = palette_reference
    if scheme:
        _, final_palette = indianize_palette(palette, scheme)
        text = re.sub(
            r'(\bPalette\s*=\s*")[^"]+(")',
            rf"\g<1>{final_palette}\g<2>",
            text,
            flags=re.I,
        )
    target.write_text(text, encoding="latin-1", newline="\n")
    return bitmap_reference, final_palette


def generate_sprite_namespace() -> list[dict[str, str]]:
    manifest: list[dict[str, str]] = []
    u02_donors = sorted(SPRITE_DIR.glob("*C-U02*.spr"))
    if not u02_donors:
        raise ValueError("No U02 sprite descriptors were found.")
    for u02 in u02_donors:
        unit_type = sprite_type(u02)
        australian = SPRITE_DIR / u02.name.replace("C-U02", "C-AST")
        english = SPRITE_DIR / u02.name.replace("C-U02", "C-ENG")
        donor = australian if australian.exists() else english if english.exists() else u02
        target = SPRITE_DIR / u02.name.replace("C-U02", "C-IND")
        if unit_type in PERSONNEL_TYPES:
            scheme = "khaki"
        elif unit_type in LAND_EQUIPMENT_TYPES:
            scheme = "olive"
        elif unit_type in AIR_EQUIPMENT_TYPES:
            scheme = "air"
        elif unit_type in NAVAL_EQUIPMENT_TYPES:
            scheme = "navy"
        else:
            raise ValueError(f"No India palette scheme for sprite type {unit_type!r}.")
        bitmap, palette = create_sprite_descriptor(donor, target, scheme)
        manifest.append(
            {
                "kind": "sprite",
                "target": target.relative_to(ROOT).as_posix(),
                "donor": donor.relative_to(ROOT).as_posix(),
                "bitmap": bitmap,
                "palette": palette,
            }
        )

    gurkha_donors = sorted(SPRITE_DIR.glob("T-d_05 *C-ENG*.spr"))
    if not gurkha_donors:
        raise ValueError("No native Gurkha d_05 sprite descriptors were found.")
    for donor in gurkha_donors:
        target = SPRITE_DIR / donor.name.replace("C-ENG", "C-IND")
        bitmap, palette = create_sprite_descriptor(donor, target, "gurkha")
        manifest.append(
            {
                "kind": "gurkha_sprite",
                "target": target.relative_to(ROOT).as_posix(),
                "donor": donor.relative_to(ROOT).as_posix(),
                "bitmap": bitmap,
                "palette": palette,
            }
        )
    return manifest


def write_24bit_bmp(
    target: pathlib.Path,
    width: int,
    height: int,
    colour_at,
) -> None:
    stride = ((width * 3 + 3) // 4) * 4
    pixels = bytearray(stride * height)
    for y in range(height):
        storage_y = height - 1 - y
        for x in range(width):
            red, green, blue = colour_at(x, y)
            offset = storage_y * stride + x * 3
            pixels[offset : offset + 3] = bytes((blue, green, red))
    file_size = 54 + len(pixels)
    header = bytearray()
    header.extend(b"BM")
    header.extend(struct.pack("<IHHI", file_size, 0, 0, 54))
    header.extend(struct.pack("<IIIHHIIIIII", 40, width, height, 1, 24, 0, len(pixels), 0, 0, 0, 0))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(header + pixels)


def flag_pixel(local_x: int, y: int, width: int, height: int, phase: float = 0.0):
    shifted_y = y + round(math.sin((local_x / max(1, width - 1)) * math.tau + phase))
    third = height / 3
    if shifted_y < third:
        colour = SAFFRON
    elif shifted_y < third * 2:
        colour = WHITE
    else:
        colour = GREEN
    center_x = (width - 1) / 2
    center_y = (height - 1) / 2
    distance = math.hypot(local_x - center_x, shifted_y - center_y)
    radius = max(1.5, height * 0.17)
    if abs(distance - radius) < 0.75 or distance < 0.65:
        return NAVY
    return colour


def generate_national_flags() -> list[dict[str, str]]:
    flag_dir = ROOT / "gfx" / "map" / "flags"
    flag = flag_dir / "flag_IND.bmp"
    icon = flag_dir / "icon_IND.bmp"
    frame_width = 28
    frame_count = 25
    write_24bit_bmp(
        flag,
        frame_width * frame_count,
        18,
        lambda x, y: flag_pixel(
            x % frame_width,
            y,
            frame_width,
            18,
            math.tau * (x // frame_width) / frame_count,
        ),
    )
    write_24bit_bmp(
        icon,
        16,
        14,
        lambda x, y: (24, 24, 24)
        if x in {0, 15} or y in {0, 13}
        else flag_pixel(x - 1, y - 1, 14, 12),
    )
    return [
        {
            "kind": "national_flag",
            "target": path.relative_to(ROOT).as_posix(),
            "donor": "",
            "bitmap": "",
            "palette": "",
        }
        for path in (flag, icon)
    ]


def bmp_info(data: bytes) -> tuple[int, int, int, int, int]:
    if len(data) < 54 or data[:2] != b"BM":
        raise ValueError("not a BMP")
    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    width = struct.unpack_from("<i", data, 18)[0]
    height = struct.unpack_from("<i", data, 22)[0]
    bits = struct.unpack_from("<H", data, 28)[0]
    compression = struct.unpack_from("<I", data, 30)[0]
    if width <= 0 or height == 0 or bits != 24 or compression != 0:
        raise ValueError(f"expected uncompressed 24-bit BMP, found {width}x{height} {bits}-bit")
    stride = ((width * 3 + 3) // 4) * 4
    return pixel_offset, width, height, bits, stride


def set_pixel(
    data: bytearray,
    info: tuple[int, int, int, int, int],
    x: int,
    y: int,
    colour: tuple[int, int, int],
) -> None:
    pixel_offset, width, height, _, stride = info
    absolute_height = abs(height)
    if not 0 <= x < width or not 0 <= y < absolute_height:
        return
    storage_y = absolute_height - 1 - y if height > 0 else y
    offset = pixel_offset + storage_y * stride + x * 3
    red, green, blue = colour
    data[offset : offset + 3] = bytes((blue, green, red))


def rectangle(
    data: bytearray,
    info: tuple[int, int, int, int, int],
    left: int,
    top: int,
    right: int,
    bottom: int,
    colour: tuple[int, int, int],
) -> None:
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            set_pixel(data, info, x, y, colour)


def circle(
    data: bytearray,
    info: tuple[int, int, int, int, int],
    center_x: int,
    center_y: int,
    radius: int,
    colour: tuple[int, int, int],
) -> None:
    radius_squared = radius * radius
    for y in range(center_y - radius, center_y + radius + 1):
        for x in range(center_x - radius, center_x + radius + 1):
            if (x - center_x) ** 2 + (y - center_y) ** 2 <= radius_squared:
                set_pixel(data, info, x, y, colour)


def indianize_model_bmp(source: pathlib.Path, target: pathlib.Path, large: bool) -> None:
    data = bytearray(source.read_bytes())
    info = bmp_info(data)
    _, width, height, _, _ = info
    absolute_height = abs(height)
    if large:
        stripe_height = 2
        bottom = absolute_height - 3
        center_x, center_y = width - 13, 14
        radii = (9, 7, 5, 2)
    else:
        stripe_height = 1
        bottom = absolute_height - 2
        center_x, center_y = width - 8, 8
        radii = (6, 5, 3, 1)
    top = bottom - stripe_height * 3 + 1
    rectangle(data, info, 2, top, width - 3, top + stripe_height - 1, SAFFRON)
    rectangle(
        data,
        info,
        2,
        top + stripe_height,
        width - 3,
        top + stripe_height * 2 - 1,
        WHITE,
    )
    rectangle(
        data,
        info,
        2,
        top + stripe_height * 2,
        width - 3,
        bottom,
        GREEN,
    )
    for radius, colour in zip(radii, (SAFFRON, WHITE, GREEN, NAVY)):
        circle(data, info, center_x, center_y, radius, colour)
    target.write_bytes(data)


def generate_model_namespace() -> list[dict[str, str]]:
    manifest: list[dict[str, str]] = []
    families = (
        ("ill_div_ENG_", "ill_div_AST_", "ill_div_IND_{}.bmp", True),
        ("ENG_model_", "AST_model_", "IND_model_{}.bmp", False),
    )
    for english_prefix, australian_prefix, target_template, large in families:
        english: dict[str, pathlib.Path] = {}
        australian: dict[str, pathlib.Path] = {}
        for source in MODEL_DIR.glob("*.bmp"):
            if source.name.casefold().startswith(english_prefix.casefold()):
                suffix = source.name[len(english_prefix) : -4]
                english.setdefault(suffix.casefold(), source)
            elif source.name.casefold().startswith(australian_prefix.casefold()):
                suffix = source.name[len(australian_prefix) : -4]
                australian.setdefault(suffix.casefold(), source)
        if not english:
            raise ValueError(f"No model donors match {english_prefix}*.bmp.")
        for key, english_source in sorted(english.items()):
            source = australian.get(key, english_source)
            suffix = english_source.name[len(english_prefix) : -4]
            target = MODEL_DIR / target_template.format(suffix)
            indianize_model_bmp(source, target, large)
            manifest.append(
                {
                    "kind": "unit_panel" if large else "production_icon",
                    "target": target.relative_to(ROOT).as_posix(),
                    "donor": source.relative_to(ROOT).as_posix(),
                    "bitmap": "",
                    "palette": "",
                }
            )
    return manifest


def write_manifest(rows: list[dict[str, str]]) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST_PATH.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("kind", "target", "donor", "bitmap", "palette"),
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    update_country_visual_mapping()
    rows = generate_sprite_namespace()
    rows.extend(generate_national_flags())
    rows.extend(generate_model_namespace())
    write_manifest(rows)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["kind"]] = counts.get(row["kind"], 0) + 1
    digest = hashlib.sha256(MANIFEST_PATH.read_bytes()).hexdigest()[:12]
    print(f"Generated India visual namespace {counts}; manifest {digest}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
