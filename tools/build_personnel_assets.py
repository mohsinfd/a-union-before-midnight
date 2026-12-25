#!/usr/bin/env python3
"""Build attributed historical portraits for India Mod V3.

This is an authoring tool, not part of deployment. It downloads the lead image
from an explicitly named Wikipedia article, records the corresponding Commons
license metadata, and converts the local source into Darkest Hour's 36x50
grayscale portrait format. Existing local downloads are reused offline.
"""

from __future__ import annotations

import csv
import html
import io
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "tools" / "art_sources" / "personnel"
OUTPUT_DIR = ROOT / "gfx" / "interface" / "pics"
MANIFEST_PATH = ROOT / "tools" / "data" / "personnel_art_manifest.csv"
USER_AGENT = "IndiaModV3/3.2 (Darkest Hour mod asset authoring)"
ATTRIBUTION_OVERRIDES = {
    "INDM_RAJENDRA": (
        "Archives New Zealand",
        "Archives New Zealand, Rajendra Prasad (Indian President), signed image "
        "for Walter Nash (NZ Prime Minister), 1958, CC BY-SA 2.0; cropped, "
        "grayscaled and resized for the mod.",
    ),
    "INDM_NEHRU": (
        "Harry Pot",
        "Harry Pot / Nationaal Archief, Nehru in the Netherlands, 1957, CC0; "
        "cropped, grayscaled and resized for the mod.",
    ),
    "INDL251013": (
        "Chiamr",
        "Chiamr, Prof. K. M. Chandy, CC BY-SA 3.0; cropped, grayscaled and "
        "resized for the mod.",
    ),
    "INDL251014": (
        "Egon Steiner",
        "Bundesarchiv, B 145 Bild-F009528-0017 / Steiner, Egon / CC BY-SA "
        "3.0 Germany; cropped, grayscaled and resized for the mod.",
    ),
}

MINISTERS = {
    "INDM_RAJENDRA": ("Rajendra Prasad", "Rajendra Prasad"),
    "INDM_NEHRU": ("Jawaharlal Nehru", "Jawaharlal Nehru"),
    "INDM_PATEL": ("Vallabhbhai Patel", "Vallabhbhai Patel"),
    "INDM_AMBEDKAR": ("B. R. Ambedkar", "B. R. Ambedkar"),
    "INDM_KIDWAI": ("Rafi Ahmed Kidwai", "Rafi Ahmed Kidwai"),
    "INDM_CARIAPPA": ("K. M. Cariappa", "Kodandera Madappa Cariappa"),
    "INDM_KATARI": ("Ram Dass Katari", "Ram Dass Katari"),
    "INDM_MUKERJEE": ("Subroto Mukerjee", "Subroto Mukerjee"),
    "INDM_RAJAGOPALACHARI": ("C. Rajagopalachari", "C. Rajagopalachari"),
    "INDM_VISVESVARAYA": ("M. Visvesvaraya", "M. Visvesvaraya"),
    "INDM_BNRAU": ("B. N. Rau", "B. N. Rau"),
    "INDM_BOSE": ("Subhas Chandra Bose", "Subhas Chandra Bose"),
    "INDM_MENON": ("V. K. Krishna Menon", "V. K. Krishna Menon"),
    "INDM_SAHA": ("Meghnad Saha", "Meghnad Saha"),
    "INDM_GANDHI": ("Mahatma Gandhi", "Mahatma Gandhi"),
}

LEADERS = {
    "INDL251001": ("Rajendrasinhji Jadeja", "Rajendrasinhji Jadeja"),
    "INDL251002": ("Nathu Singh Rathore", "Nathu Singh"),
    "INDL251003": ("S. P. P. Thorat", "S. P. P. Thorat"),
    "INDL251004": ("Mohan Singh", "Mohan Singh (general)"),
    "INDL251005": ("Shah Nawaz Khan", "Shah Nawaz Khan (general)"),
    "INDL251006": ("Akbar Khan", "Akbar Khan (Pakistani general)"),
    "INDL251007": ("A. A. Rudra", "A. A. Rudra"),
    "INDL251008": ("M. S. Wadalia", "M. S. Wadalia"),
    "INDL251009": ("Kalwant Singh", "Kalwant Singh"),
    "INDL251010": ("P. P. Kumaramangalam", "P. P. Kumaramangalam"),
    "INDL251011": ("Sam Manekshaw", "Sam Manekshaw"),
    "INDL251012": ("J. N. Chaudhuri", "Jayanto Nath Chaudhuri"),
    "INDL251013": ("K. M. Chandy", "K. M. Chandy"),
    "INDL251014": ("Mohammad Ayub Khan", "Ayub Khan"),
    "INDL251015": ("J. N. Bhalla", "J. N. Bhalla"),
    "INDL251101": ("Bhaskar Soman", "Bhaskar Soman"),
    "INDL251102": ("J. T. G. Pereira", "J. T. G. Pereira"),
    "INDL251103": ("R. D. Palsokar", "R. D. Palsokar"),
    "INDL251104": ("K. R. Nair", "K. R. Nair"),
    "INDL251105": ("N. Krishnan", "N. Krishnan (Indian Navy officer)"),
    "INDL251106": ("A. Chakraverti", "A. Chakraverti"),
    "INDL251201": ("Karun Krishna Majumdar", "Karun Krishna Majumdar"),
    "INDL251202": ("Aspy Merwan Engineer", "Aspy Engineer"),
    "INDL251203": ("Mehar Singh", "Mehar Singh"),
    "INDL251204": ("Minoo Merwan Engineer", "Minoo Merwan Engineer"),
    "INDL251205": ("Pratap Chandra Lal", "Pratap Chandra Lal"),
    "INDL251206": ("Om Prakash Mehra", "Om Prakash Mehra"),
    "INDL251207": ("Idris Latif", "Idris Hasan Latif"),
    "INDL251208": ("Ranjan Dutt", "Ranjan Dutt (air marshal)"),
}


def fetch_json(url: str) -> dict:
    for attempt in range(6):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            time.sleep(0.8)
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 5:
                raise
            retry_after = int(error.headers.get("Retry-After", "3"))
            time.sleep(max(retry_after, 3) * (attempt + 1))
    raise RuntimeError(f"Unable to fetch JSON from {url}")


def api(params: dict[str, str]) -> dict:
    query = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    return fetch_json(f"https://en.wikipedia.org/w/api.php?{query}")


def commons_api(params: dict[str, str]) -> dict:
    query = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    return fetch_json(f"https://commons.wikimedia.org/w/api.php?{query}")


def article_image(article: str) -> dict[str, str] | None:
    result = api(
        {
            "action": "query",
            "redirects": "1",
            "prop": "pageimages",
            "piprop": "name|original",
            "titles": article,
        }
    )
    pages = result.get("query", {}).get("pages", [])
    page = next((entry for entry in pages if entry.get("pageimage")), None)
    if not page:
        return None
    file_title = f"File:{page['pageimage']}"
    details = commons_api(
        {
            "action": "query",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "titles": file_title,
        }
    )
    commons_pages = details.get("query", {}).get("pages", [])
    image_info = commons_pages[0].get("imageinfo", [{}])[0] if commons_pages else {}
    metadata = image_info.get("extmetadata", {})

    def field(name: str) -> str:
        return str(metadata.get(name, {}).get("value", "")).replace("\n", " ").strip()

    return {
        "article": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(article.replace(' ', '_'))}",
        "file_title": file_title,
        "source_url": image_info.get("url") or page.get("original", {}).get("source", ""),
        "description_url": image_info.get("descriptionurl", ""),
        "license": field("LicenseShortName"),
        "license_url": field("LicenseUrl"),
        "artist": field("Artist"),
        "credit": field("Credit"),
    }


def download(url: str, path: pathlib.Path) -> None:
    for attempt in range(6):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            time.sleep(0.8)
            with urllib.request.urlopen(request, timeout=45) as response:
                path.write_bytes(response.read())
                return
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 5:
                raise
            retry_after = int(error.headers.get("Retry-After", "3"))
            time.sleep(max(retry_after, 3) * (attempt + 1))


def plain_metadata(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    return " ".join(html.unescape(value).split())


def face_crop(source: pathlib.Path) -> Image.Image:
    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        width, height = image.size
        if width > height:
            left = (width - height * 0.78) / 2
            image = image.crop((left, 0, width - left, height))
        image = ImageOps.fit(
            image,
            (34, 48),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.34),
        )
        image = ImageOps.grayscale(image)
        image = ImageOps.autocontrast(image, cutoff=1)
        image = ImageEnhance.Contrast(image).enhance(1.08)
        image = image.filter(ImageFilter.UnsharpMask(radius=0.7, percent=110, threshold=3))
        canvas = Image.new("L", (36, 50), 18)
        canvas.paste(image, (1, 1))
        return canvas


def build() -> int:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str]] = []
    missing: list[str] = []
    for kind, assets in (("minister", MINISTERS), ("leader", LEADERS)):
        for asset, (person, article) in assets.items():
            metadata_path = SOURCE_DIR / f"{asset}.json"
            source_path = SOURCE_DIR / f"{asset}.source"
            reconstruction_path = SOURCE_DIR / f"{asset}.reconstruction.png"
            metadata: dict[str, str]
            if reconstruction_path.exists():
                metadata = {
                    "article": "",
                    "file_title": "",
                    "source_url": reconstruction_path.relative_to(ROOT).as_posix(),
                    "description_url": "",
                    "license": "original generated asset",
                    "license_url": "",
                    "artist": "OpenAI image generation",
                    "credit": "Plausible painted reconstruction; not an archival likeness",
                }
                render_source = reconstruction_path
            elif metadata_path.exists() and source_path.exists():
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                render_source = source_path
            else:
                metadata = article_image(article) or {}
                if not metadata.get("source_url"):
                    missing.append(f"{asset}: {article}")
                    continue
                download(metadata["source_url"], source_path)
                metadata_path.write_text(
                    json.dumps(metadata, indent=2, ensure_ascii=True),
                    encoding="utf-8",
                    newline="\n",
                )
                render_source = source_path
            portrait = face_crop(render_source)
            output = OUTPUT_DIR / f"{asset}.bmp"
            portrait.save(output, format="BMP")
            artist = plain_metadata(metadata.get("artist", ""))
            credit = plain_metadata(metadata.get("credit", ""))
            if asset in ATTRIBUTION_OVERRIDES:
                artist, credit = ATTRIBUTION_OVERRIDES[asset]
            rows.append(
                {
                    "asset": asset,
                    "kind": kind,
                    "person": person,
                    "article": metadata.get("article", ""),
                    "commons_file": metadata.get("file_title", ""),
                    "description_url": metadata.get("description_url", ""),
                    "license": metadata.get("license", ""),
                    "license_url": metadata.get("license_url", ""),
                    "artist": artist,
                    "credit": credit,
                    "provenance": (
                        "plausible painted reconstruction"
                        if reconstruction_path.exists() and render_source == reconstruction_path
                        else "historical photograph"
                    ),
                }
            )
            print(f"BUILT {asset}: {person}")

    with MANIFEST_PATH.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "asset",
                "kind",
                "person",
                "article",
                "commons_file",
                "description_url",
                "license",
                "license_url",
                "artist",
                "credit",
                "provenance",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    if missing:
        print("\nMISSING HISTORICAL PORTRAITS")
        for item in missing:
            print(f"- {item}")
    print(f"\nBuilt {len(rows)} portraits; {len(missing)} require plausible reconstruction.")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(build())
