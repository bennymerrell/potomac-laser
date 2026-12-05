#!/usr/bin/env python3
"""Compile WindPress's front-end cache (uploads/windpress/cache/tailwind.css) locally.

  python3 framework/gf2027/build_cache.py ENTRIES.json CONTENT.txt OUT_DIR

ENTRIES.json  output of `novamira --site <profile> --json run windpress/get-volume-entries`
CONTENT.txt   every published post's post_content + _elementor_data (+ menu item classes), one
              per line; see README "Rebuilding the WindPress cache" for the dump snippet
OUT_DIR       written: the volume entries at their paths, _scan.txt, build.css, tailwind.css

WindPress runs in `cached` mode on staging, so visitors get this file instead of the in-browser
compiler; a Tailwind class added in Elementor only reaches the front end after a rebuild.
Requires Node and `npm i tailwindcss@4.1.11 @tailwindcss/cli@4.1.11` in OUT_DIR's parent or
OUT_DIR itself (the CLI resolves `tailwindcss` from there).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    entries_file, content_file, out = Path(argv[0]), Path(argv[1]), Path(argv[2])
    data = json.loads(entries_file.read_text())["data"]
    entries = data if isinstance(data, list) else data["entries"]
    out.mkdir(parents=True, exist_ok=True)
    # Tailwind v4 also auto-scans the working directory (OUT_DIR), so a previous output would
    # feed its own class names back in: start clean.
    for stale in ("tailwind.css", "_scan.txt", "build.css"):
        (out / stale).unlink(missing_ok=True)
    for e in entries:
        if e.get("directory"):
            continue
        p = out / e["relative_path"].replace("\\", "/")  # the volume lives on a Windows host
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(e["content"])
    # Elementor stores JSON: unescape `\/` and `\"` so classes like text-white/78 are found.
    scan = content_file.read_text(encoding="utf-8", errors="replace").replace("\\/", "/").replace('\\"', '"')
    (out / "_scan.txt").write_text(scan)
    (out / "build.css").write_text((out / "main.css").read_text() + '\n@source "./_scan.txt";\n')
    cli = next((d / "node_modules/.bin/tailwindcss" for d in (out, out.parent) if (d / "node_modules/.bin/tailwindcss").exists()), None)
    if cli is None:
        print("tailwind CLI not found: npm i tailwindcss@4.1.11 @tailwindcss/cli@4.1.11", file=sys.stderr)
        return 1
    r = subprocess.run([str(cli), "-i", str(out / "build.css"), "-o", str(out / "tailwind.css"), "--minify"], cwd=out, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr, file=sys.stderr)
        return r.returncode
    print(f"wrote {out / 'tailwind.css'} ({(out / 'tailwind.css').stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
