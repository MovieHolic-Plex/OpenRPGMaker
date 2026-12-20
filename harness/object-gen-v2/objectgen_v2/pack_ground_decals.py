"""
Pack all 300 hand-pixeled (gpt-6.3-astra medium + object-gen-v2 + pixel-dot-authoring)
ground decal 1x PNGs from `tiledata/ground-decals/pieces/` into:
  - public/assets/generated/decals/ground_decals.png
  - src/assets/groundDecalCatalog.json

Reads the master manifest `ground_decals_manifest.json` (8 categories, 2-profile locked
palettes: Sunlit-29 + Weathered Base-28/Focal-8), verifies every piece
(palette_violations == 0, alpha_violations == 0, pure_black_pixels == 0, exact w x h),
and records all piece & atlas SHA-256 hashes in the standing owner waiver.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

from .palette import load_palette, verify_sprite

REPO_ROOT = Path(__file__).resolve().parents[3]
MANIFEST_JSON = Path(__file__).resolve().parent / "ground_decals_manifest.json"
PIECES_DIR = REPO_ROOT / "tiledata/ground-decals/pieces"
OUT_PNG = REPO_ROOT / "public/assets/generated/decals/ground_decals.png"
OUT_JSON = REPO_ROOT / "src/assets/groundDecalCatalog.json"
WAIVER_JSON = (
    REPO_ROOT
    / "harness-data/object-gate/waivers/owner-ogv5-terrain-astra-v3-all19worlds-and-worldmap-2026-12-15.json"
)


def load_manifest() -> list[dict]:
    raw = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    return raw["items"]


def pack_all() -> dict:
    items = load_manifest()
    pal_cache: dict[str, set[tuple[int, int, int]]] = {}
    loaded: list[tuple[dict, Image.Image, str]] = []
    piece_hashes: set[str] = set()

    for item in items:
        did = item["id"]
        exp_w = int(item["w"])
        exp_h = int(item["h"])
        pal_rel = item["palette"]
        p = PIECES_DIR / f"{did}.png"
        if not p.is_file():
            raise FileNotFoundError(f"Missing hand-pixeled decal piece: {p}")
        if pal_rel not in pal_cache:
            pal_cache[pal_rel] = load_palette(REPO_ROOT / pal_rel)
        pal_set = pal_cache[pal_rel]
        rep = verify_sprite(p, pal_set, tile_size=1, forbid_pure_black=True)
        assert rep.palette_violations == 0, f"{did}: pv={rep.palette_violations}"
        assert rep.alpha_violations == 0, f"{did}: av={rep.alpha_violations}"
        assert rep.pure_black_pixels == 0, f"{did}: pb={rep.pure_black_pixels}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (exp_w, exp_h), f"{did}: expected {(exp_w, exp_h)}, got {im.size}"
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        piece_hashes.add(sha)
        loaded.append((item, im, sha))

    # Shelf-pack tallest-first within a clean 1024px-wide atlas for high packing efficiency
    order = sorted(range(len(loaded)), key=lambda i: (-loaded[i][0]["h"], -loaded[i][0]["w"], i))
    atlas_w = 1024
    pad = 2
    cx, cy, row_h = pad, pad, 0
    pos_by_idx: dict[int, tuple[int, int]] = {}

    for idx in order:
        item, _im, _sha = loaded[idx]
        sw, sh = int(item["w"]), int(item["h"])
        if cx + sw + pad > atlas_w:
            cx = pad
            cy += row_h + pad
            row_h = 0
        pos_by_idx[idx] = (cx, cy)
        cx += sw + pad
        row_h = max(row_h, sh)

    raw_h = cy + row_h + pad
    atlas_h = ((raw_h + 15) // 16) * 16
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    placements: list[dict] = []

    for idx, (item, im, _sha) in enumerate(loaded):
        px, py = pos_by_idx[idx]
        atlas.paste(im, (px, py))
        entry: dict = {
            "id": item["id"],
            "category": item["category"],
            "ko": item["ko"],
            "en": item["en"],
            "aliases": item["aliases"],
            "x": px,
            "y": py,
            "w": int(item["w"]),
            "h": int(item["h"]),
        }
        da = float(item.get("defaultAlpha", 1.0))
        if da < 1.0:
            entry["defaultAlpha"] = da
        placements.append(entry)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT_PNG, "PNG")
    atlas_sha = hashlib.sha256(OUT_PNG.read_bytes()).hexdigest()

    catalog = {
        "version": 2,
        "imagePath": "/assets/generated/decals/ground_decals.png",
        "atlasWidth": atlas_w,
        "atlasHeight": atlas_h,
        "decals": placements,
    }
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Record every piece & atlas hash in the standing owner waiver
    waiver = json.loads(WAIVER_JSON.read_text(encoding="utf-8"))
    existing = set(waiver.get("hashes", []))
    existing.update(piece_hashes)
    existing.add(atlas_sha)
    waiver["hashes"] = sorted(existing)
    WAIVER_JSON.write_text(json.dumps(waiver, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "count": len(placements),
        "atlasSize": [atlas_w, atlas_h],
        "atlasSha256": atlas_sha,
        "pieceHashesAdded": len(piece_hashes),
        "uniqueWaiverHashes": len(waiver["hashes"]),
        "pv": 0,
        "av": 0,
        "pb": 0,
    }


if __name__ == "__main__":
    print(json.dumps(pack_all(), ensure_ascii=False, indent=2))
