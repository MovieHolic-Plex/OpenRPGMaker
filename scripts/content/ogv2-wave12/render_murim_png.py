#!/usr/bin/env python3
"""Helper PNG compositor for murim_wuxia flagship maps (invoked by render_refs_murim.mts)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image


def render_scene(sheet: Image.Image, tpr: int, count: int, width: int, height: int, lower: list[int], upper: list[int]) -> Image.Image:
    canvas = Image.new("RGBA", (width * 16, height * 16), (20, 18, 28, 255))
    cache: dict[int, Image.Image] = {}
    for layer in (lower, upper):
        for idx, tid in enumerate(layer):
            if tid < 0 or tid >= count:
                continue
            tile = cache.get(tid)
            if tile is None:
                tx, ty = (tid % tpr) * 16, (tid // tpr) * 16
                tile = sheet.crop((tx, ty, tx + 16, ty + 16))
                cache[tid] = tile
            canvas.alpha_composite(tile, ((idx % width) * 16, (idx // width) * 16))
    return canvas


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: render_murim_png.py <manifest.json>")
    manifest_path = Path(sys.argv[1])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sheet = Image.open(manifest["sheetPath"]).convert("RGBA")
    tpr = int(manifest["tilesPerRow"])
    count = int(manifest["count"])

    for item in manifest["scenes"]:
        out_path = Path(item["outPath"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img = render_scene(sheet, tpr, count, int(item["width"]), int(item["height"]), item["lower"], item["upper"])
        img.save(out_path, optimize=True)
        print(f"Rendered {out_path} ({img.width}x{img.height}px, buildings={item['buildingCount']}, props={item['propCount']})")


if __name__ == "__main__":
    main()
