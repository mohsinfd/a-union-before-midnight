#!/usr/bin/env python3
"""Generate the exact set of V3 game files that differ from Blood and Iron."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "tools" / "v3_config.json").read_text(encoding="utf-8"))
BASELINE = pathlib.Path(CONFIG["baseline_mod"])
OUTPUT = ROOT / "tools" / "data" / "overlay_manifest.txt"

EXCLUDED_TOP = {"docs", "tools"}
EXCLUDED_NAMES = {
    "build_and_deploy_v3.bat",
    "config.eu",
    "savedebug.txt",
    "history.txt",
    "sync_log.txt",
}


def digest(path: pathlib.Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def deployable(path: pathlib.Path) -> bool:
    relative = path.relative_to(ROOT)
    normalized = relative.as_posix().lower()
    if relative.parts[0].lower() in EXCLUDED_TOP:
        return False
    if "india_v2" in normalized or "ind_v2" in normalized:
        return False
    if path.name.lower() in EXCLUDED_NAMES:
        return False
    if "save games" in {part.lower() for part in relative.parts}:
        return False
    return True


def main() -> int:
    if not BASELINE.exists():
        print(f"FAILED: baseline not found: {BASELINE}", file=sys.stderr)
        return 1
    changed: list[str] = []
    for source in sorted(path for path in ROOT.rglob("*") if path.is_file() and deployable(path)):
        relative = source.relative_to(ROOT)
        baseline = BASELINE / relative
        if not baseline.exists():
            changed.append(relative.as_posix())
            continue
        source_stat = source.stat()
        baseline_stat = baseline.stat()
        if source_stat.st_size != baseline_stat.st_size:
            changed.append(relative.as_posix())
        elif source_stat.st_mtime_ns == baseline_stat.st_mtime_ns:
            continue
        elif digest(source) != digest(baseline):
            changed.append(relative.as_posix())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text("\n".join(changed) + ("\n" if changed else ""), encoding="utf-8")
    print(f"Wrote {len(changed)} managed overlay files to {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
