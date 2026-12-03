#!/usr/bin/env python3
"""Option A neutral limestone palette remap for Beodeul (`beodeul_city`) ground stone & primary plaster walls.

Preserves wall-color diversity across Beodeul:
  - Remaps ONLY:
    1) Primary ground paving/flagstone autotiles (`beodeul_road_autotile`, `beodeul_plaza_autotile`,
       `beodeul_yard_flag`, `beodeul_yard_flag_dirt` stone pixels only; soil/grass untouched).
    2) Primary modular half-timber plaster wall (`beodeulModularHouseParts.walls["halftimber-plaster"]`),
       strictly locked to `fable-city.json` `white` ramp (`pv=0`, `av=0`, `pure_black=0`).
    3) Classic Beodeul half-timber houses/manors (`bd-house-*`, `bd-manor-*`, `bd-block-*`, `bd-mpart-*`,
       excluding any autotile cells) `kinari` plaster ramp -> crisp ivory-white limestone plaster.
  - Explicitly preserves (0 px changed):
    - All 9 alternate modular wall materials (`cream-limestone`, `log-cabin`, `red-shop-brick`,
      `gothic-blackstone`, `fortress-rubble`, `golden-relief`, `sanctuary-marble`,
      `imperial-bicolor`, `glass-atelier`).
    - Sand/dirt/farm/golden roads, terracotta roofs, timber frames, window lights, foliage, banners.

Usage:
  python3 scripts/content/beodeul-tone/neutral_limestone_beodeul.py prepare
  python3 scripts/content/beodeul-tone/neutral_limestone_beodeul.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
import object_gate as OG  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"
MODULAR_JSON = ROOT / "src" / "assets" / "beodeulModularHouseParts.json"

BATCH_ID = "owner-beodeul-limestone-2026-12-03"
BATCH_DIR = ROOT / "tiledata" / "beodeul-city" / "neutral-limestone-2026-12"
PIECES_DIR = BATCH_DIR / "pieces"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
INDEX_PATH = BATCH_DIR / "tile-index.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

T = 16


def hx(s: str) -> tuple[int, int, int]:
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


# 1) Ground stone (plaza / road / yard flagstone) beige-khaki -> neutral crisp limestone
GROUND_STONE_MAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#ab9a78"): hx("#b8b6b0"),
    hx("#c4b8ac"): hx("#c8c8c4"),
    hx("#bab8a0"): hx("#bebfb9"),
    hx("#b8a49e"): hx("#b5b5b4"),
    hx("#b5ac9a"): hx("#c0c0bc"),
    hx("#aa9a94"): hx("#b0b0b2"),
    hx("#9b9282"): hx("#a0a19e"),
    hx("#9c9a82"): hx("#a6a8a3"),
    hx("#969083"): hx("#9a9b98"),
    hx("#928484"): hx("#949598"),
    hx("#8a8478"): hx("#8d8e8c"),
    hx("#7e7c68"): hx("#858784"),
    hx("#7d776c"): hx("#808280"),
    hx("#686048"): hx("#6e706c"),
    hx("#4a4332"): hx("#4e504e"),
}

# 2) Modular halftimber-plaster wall -> strictly fable-city.json white/concrete ramp
HALFTIMBER_PLASTER_MAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#faf3dc"): hx("#fcfaf4"),  # white[6]
    hx("#f6ead8"): hx("#fcfaf4"),  # white[6]
    hx("#f2e8c4"): hx("#f2eeea"),  # white[5]
    hx("#ecd6c6"): hx("#f2eeea"),  # white[5]
    hx("#e4d6a8"): hx("#e4e0e2"),  # white[4]
    hx("#d6c4b4"): hx("#e4e0e2"),  # white[4]
    hx("#cdbd92"): hx("#d0ccd4"),  # white[3]
    hx("#ab9a78"): hx("#b4b0be"),  # white[2]
    hx("#857466"): hx("#706a80"),  # concrete[2]
}

# 3) Classic Beodeul half-timber house/manor kinari plaster -> crisp ivory-white limestone plaster
CLASSIC_HOUSE_PLASTER_MAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#f6ead8"): hx("#fcfaf4"),
    hx("#ecd6c6"): hx("#f0ece8"),
    hx("#d6c4b4"): hx("#dcd8dc"),
    hx("#c1afaf"): hx("#c8c6cc"),
    hx("#bcaaa0"): hx("#c4c2c6"),
    hx("#b8a6a6"): hx("#bebcc4"),
    hx("#b8a49e"): hx("#b8b6be"),
}

TARGET_AUTOTILES = (
    "beodeul_road_autotile",
    "beodeul_plaza_autotile",
    "beodeul_yard_flag",
    "beodeul_yard_flag_dirt",
)

PRESERVED_AUTOTILES = (
    "beodeul_sand_autotile",
    "beodeul_farm_lane",
    "beodeul_yard_dirt",
    "beodeul_ter_golden_cobble_road",
)

CLASSIC_HOUSE_PREFIXES = ("bd-house-", "bd-manor-", "bd-block-", "bd-mpart-")


def remap_image(im: Image.Image, mapping: dict[tuple[int, int, int], tuple[int, int, int]]) -> tuple[Image.Image, int]:
    arr = np.array(im.convert("RGBA"))
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]
    out = rgb.copy()
    changed = 0
    for src, dst in mapping.items():
        mask = (alpha > 0) & (rgb[:, :, 0] == src[0]) & (rgb[:, :, 1] == src[1]) & (rgb[:, :, 2] == src[2])
        cnt = int(mask.sum())
        if cnt:
            out[mask] = dst
            changed += cnt
    arr[:, :, :3] = out
    return Image.fromarray(arr, "RGBA"), changed


def collect_target_tiles(ts: dict, mh: dict) -> dict[str, list[int]]:
    at_by_id = {
        g["id"]: sorted({t for t in g.get("memberTileIds", []) if isinstance(t, int) and t >= 0})
        for g in ts.get("autotileGroups", [])
    }
    all_at_tids = set().union(*at_by_id.values())

    # 1) Ground autotiles (deduplicated across the 4 groups so each tile is remapped once)
    ground_tids: list[int] = sorted(set().union(*(at_by_id[gid] for gid in TARGET_AUTOTILES)))
    preserved_at_tids = set().union(*(at_by_id.get(gid, []) for gid in PRESERVED_AUTOTILES))
    assert not (set(ground_tids) & preserved_at_tids), "Target ground autotiles overlap preserved dirt/sand/gold tiles"

    # 2) Modular halftimber-plaster wall
    ht_tids = sorted({t for row in mh["walls"]["halftimber-plaster"] for t in row if isinstance(t, int) and t >= 0})
    other_wall_tids = set()
    for wname, grid in mh["walls"].items():
        if wname == "halftimber-plaster":
            continue
        for row in grid:
            for t in row:
                if isinstance(t, int) and t >= 0:
                    other_wall_tids.add(t)
    assert not (set(ht_tids) & other_wall_tids), "halftimber-plaster overlaps alternate modular wall material"

    # 3) Classic Beodeul house/manor/block/mpart non-autotile tiles
    classic_set: set[int] = set()
    for k in ts.get("structureKits", []):
        if not k.get("id", "").startswith(CLASSIC_HOUSE_PREFIXES):
            continue
        for row in k.get("rows", []):
            for lk in ("lowerTiles", "upperTiles", "tiles"):
                for t in row.get(lk, []):
                    if isinstance(t, int) and t >= 0:
                        classic_set.add(t)
    classic_tids = sorted(classic_set - all_at_tids - set(ht_tids) - other_wall_tids)
    assert not (set(classic_tids) & other_wall_tids), "classic house tiles overlap alternate modular wall material"

    return {
        "ground-limestone": ground_tids,
        "modular-halftimber-plaster": ht_tids,
        "classic-house-plaster": classic_tids,
    }


def pack_tiles(sheet: Image.Image, tpr: int, tids: list[int], cols: int) -> Image.Image:
    rows = max(1, math.ceil(len(tids) / cols))
    out = Image.new("RGBA", (cols * T, rows * T), (0, 0, 0, 0))
    for i, tid in enumerate(tids):
        tx, ty = (tid % tpr) * T, (tid // tpr) * T
        tile = sheet.crop((tx, ty, tx + T, ty + T))
        out.paste(tile, ((i % cols) * T, (i // cols) * T))
    return out


def unpack_tiles(sheet: Image.Image, tpr: int, packed: Image.Image, tids: list[int], cols: int) -> int:
    count = 0
    for i, tid in enumerate(tids):
        px, py = (i % cols) * T, (i // cols) * T
        tile = packed.crop((px, py, px + T, py + T))
        tx, ty = (tid % tpr) * T, (tid // tpr) * T
        sheet.paste(tile, (tx, ty))
        count += 1
    return count


def prepare() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    pal_colors = load_palette(PALETTE_PATH)
    sheet = Image.open(SHEET_PNG).convert("RGBA")
    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    mh = json.loads(MODULAR_JSON.read_text(encoding="utf-8"))
    tpr = ts["tilesPerRow"]

    groups = collect_target_tiles(ts, mh)
    specs = [
        ("ground-limestone", "terrain", GROUND_STONE_MAP, 16, False),
        ("modular-halftimber-plaster", "structure", HALFTIMBER_PLASTER_MAP, 4, True),
        ("classic-house-plaster", "structure", CLASSIC_HOUSE_PLASTER_MAP, 16, False),
    ]

    manifest_items: list[dict] = []
    tile_index: dict[str, dict] = {}
    total_px = 0

    for slug, kind, cmap, cols, strict_pal in specs:
        tids = groups[slug]
        raw_pack = pack_tiles(sheet, tpr, tids, cols)
        fixed_pack, changed_px = remap_image(raw_pack, cmap)
        # Keep only tiles that actually changed pixels so the sheet diff stays strictly minimal
        changed_tids: list[int] = []
        raw_arr = np.array(raw_pack)
        fix_arr = np.array(fixed_pack)
        for i, tid in enumerate(tids):
            px, py = (i % cols) * T, (i // cols) * T
            if not np.array_equal(raw_arr[py:py + T, px:px + T], fix_arr[py:py + T, px:px + T]):
                changed_tids.append(tid)

        min_pack_raw = pack_tiles(sheet, tpr, changed_tids, cols)
        min_pack_fixed, min_changed = remap_image(min_pack_raw, cmap)
        out_p = PIECES_DIR / f"{slug}.png"
        min_pack_fixed.save(out_p, optimize=True)

        assert np.array_equal(np.array(min_pack_raw)[:, :, 3], np.array(min_pack_fixed)[:, :, 3]), f"{slug}: alpha changed"
        res = verify_sprite(out_p, pal_colors)
        assert res.pure_black_pixels == 0, f"{slug}: blk={res.pure_black_pixels}"
        if strict_pal:
            assert res.alpha_violations == 0, f"{slug}: av={res.alpha_violations}"
            assert res.palette_violations == 0, f"{slug}: pv={res.palette_violations}"

        total_px += min_changed
        tile_index[slug] = {
            "kind": kind,
            "cols": cols,
            "candidateTiles": len(tids),
            "changedTiles": len(changed_tids),
            "changedPixels": min_changed,
            "tids": changed_tids,
        }
        manifest_items.append({
            "png": str(out_p.relative_to(ROOT)),
            "kind": kind,
            "label": f"beodeul_city/neutral_limestone_2026_12/{slug}",
        })
        print(f"  {slug:28s}: {len(changed_tids):4d}/{len(tids):4d} tiles changed ({min_changed:6d} px) -> {out_p.name}")

    INDEX_PATH.write_text(json.dumps(tile_index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {BATCH_ID} (Beodeul Option A neutral limestone ground + primary half-timber plaster walls, preserving alternate wall materials).",
                "items": manifest_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Prepared {len(manifest_items)} packs -> {MANIFEST_PATH} (remapped {total_px} px)")


def bake(dry: bool = False) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    tile_index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    blocked: list[tuple[str, str]] = []
    for item in manifest["items"]:
        p = ROOT / item["png"]
        im = Image.open(p).convert("RGBA")
        im.load()
        why = OG.refusal(im, kind=item["kind"], context="bundle")
        if why is not None:
            blocked.append((item["label"], why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n" + "\n".join(f"  {lbl}: {why}" for lbl, why in blocked[:15])
        )

    sheet = Image.open(SHEET_PNG).convert("RGBA")
    before_arr = np.array(sheet)
    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    mh = json.loads(MODULAR_JSON.read_text(encoding="utf-8"))
    tpr = ts["tilesPerRow"]

    baked_tiles = 0
    for slug, meta in tile_index.items():
        packed = Image.open(PIECES_DIR / f"{slug}.png").convert("RGBA")
        baked_tiles += unpack_tiles(sheet, tpr, packed, meta["tids"], meta["cols"])

    after_arr = np.array(sheet)
    # Verify all 9 alternate modular wall materials stayed 100% untouched
    for wname, grid in mh["walls"].items():
        if wname == "halftimber-plaster":
            continue
        for row in grid:
            for tid in row:
                if not isinstance(tid, int) or tid < 0:
                    continue
                tx, ty = (tid % tpr) * T, (tid // tpr) * T
                assert np.array_equal(
                    before_arr[ty:ty + T, tx:tx + T],
                    after_arr[ty:ty + T, tx:tx + T],
                ), f"Alternate wall {wname} tile {tid} was unexpectedly modified!"

    # Verify alpha channel is 100% unchanged across the entire sheet
    assert np.array_equal(before_arr[:, :, 3], after_arr[:, :, 3]), "Alpha channel changed!"

    report = {
        "batchId": BATCH_ID,
        "bakedTiles": baked_tiles,
        "groups": {k: {"changedTiles": v["changedTiles"], "changedPixels": v["changedPixels"]} for k, v in tile_index.items()},
        "alternateWallsPreserved": [w for w in mh["walls"] if w != "halftimber-plaster"],
        "gateStatus": "3/4 관문 미통과 — 오너 면제 (bundle·shared)",
    }
    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    sheet.save(SHEET_PNG, optimize=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    if cmd == "prepare":
        prepare()
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
