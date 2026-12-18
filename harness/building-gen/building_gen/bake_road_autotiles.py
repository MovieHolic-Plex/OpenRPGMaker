"""Additive Baker for all 16 Keyword 47-Blob Road & Path Autotiles into `modern_city`.

Reads verified 16x16 tiles from `tiledata/modern-city/global2000/road_autotiles/<slug>/`
for all 16 keyword road styles (urban-asphalt, damaged, apocalypse, zombieland, badlands, snow,
wet-neon, medieval-cobble, medieval-dirt, ancient-ruin, east-asian, desert-sand, cyber-metal,
boardwalk, gravel, lava-ash), validates locked `fable-city.json` palette compliance
(`pv=0, av=0, #000000=0px`), and additively appends:
  - 47 canonical 8-direction blob tiles + 5 interior variation tiles per road (52 tiles x 16 = 832 tiles)
  - 16 `autotileGroups` (`mc-at-road-<slug>`, `neighborhood: 8`, 256-entry `variantMap`, 16-entry 4x4 `interiorVariants`)
  - 16 `tileGroups` (`mc:at-road-<slug>`, `role: "terrain"`, rich Korean + English keywords for `lay_path` & `fill_region`)
  - Full `tileMeta` tags, `passability: PASS`, `priority: "lower"`, and `pinDiffs == 0` via
    `tiledata/modern-city/bgen-pins/pins-road-autotiles.json`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .modern2000_lib import PAL_PATH, REPO
from .palette import TILE_SIZE, load_palette, verify_part_image
from .road_autotiles_lib import (
    CANON_MASKS,
    INTERIOR_4X4_PATTERN,
    ROAD_AUTOTILE_SPECS,
    ROAD_AUTOTILES_ROOT,
    canon_mask,
)

PASS = {"up": True, "down": True, "left": True, "right": True}
MAX_SHEET_HEIGHT_PX = 16384


def bake_road_autotiles(*, dry: bool = False) -> dict[str, Any]:
    pal = load_palette(PAL_PATH)

    # 1. Load & verify all 16 road autotile folders
    loaded: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for spec in ROAD_AUTOTILE_SPECS:
        slug = spec["slug"]
        rdir = ROAD_AUTOTILES_ROOT / slug
        if not rdir.is_dir():
            raise RuntimeError(f"Missing road autotile folder: {rdir}")
        blobs: dict[int, Image.Image] = {}
        variants: list[Image.Image] = []
        for m in CANON_MASKS:
            p = rdir / f"m_{m:03d}.png"
            rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.75)
            if not rep.ok:
                errors.append(f"{slug}/{p.name}: {rep.errors}")
            im = Image.open(p).convert("RGBA")
            if im.size != (TILE_SIZE, TILE_SIZE):
                errors.append(f"{slug}/{p.name}: expected 16x16, got {im.size}")
            blobs[m] = im
        for idx in range(5):
            p = rdir / f"v_{idx}.png"
            rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.75)
            if not rep.ok:
                errors.append(f"{slug}/{p.name}: {rep.errors}")
            im = Image.open(p).convert("RGBA")
            if im.size != (TILE_SIZE, TILE_SIZE):
                errors.append(f"{slug}/{p.name}: expected 16x16, got {im.size}")
            variants.append(im)
        outer_p = rdir / "outer.png"
        outer_im = Image.open(outer_p).convert("RGBA")
        rep = verify_part_image(outer_p, pal, max_interior_dark0_ratio=0.75)
        if not rep.ok:
            errors.append(f"{slug}/outer.png: {rep.errors}")
        loaded[slug] = {"blobs": blobs, "variants": variants, "outer": outer_im}

    if errors:
        raise RuntimeError("Road autotile verification failed:\n" + "\n".join(errors[:25]))

    # 2. Load bundled modern_city tileset & sheet
    png_path = REPO / "public/assets/modern-city/modern-city-chipset.png"
    ts_path = REPO / "src/assets/modernCityTileset.json"
    sh_path = REPO / "src/assets/modernCitySheet.json"
    pins_dir = REPO / "tiledata/modern-city/bgen-pins"
    pins_dir.mkdir(parents=True, exist_ok=True)
    pins_path = pins_dir / "pins-road-autotiles.json"

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev_own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    existing_at_ids = {str(a.get("id")) for a in ts.get("autotileGroups", [])}
    has_existing = any(aid.startswith("mc-at-road-") for aid in existing_at_ids)

    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and (has_existing or prev_own.get("cells")):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), "road-autotiles: pinned tid < base_count"
    own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, Any]]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, mobj: dict[str, Any]) -> int:
        nonlocal count
        if pkey in own["cells"]:
            slot_tid = own["cells"][pkey]
        else:
            slot_tid = count
            own["cells"][pkey] = slot_tid
            count += 1
        mine[slot_tid] = (cell_im, mobj)
        return slot_tid

    new_autotiles: list[dict[str, Any]] = []
    new_groups: list[dict[str, Any]] = []

    for spec in ROAD_AUTOTILE_SPECS:
        slug = spec["slug"]
        at_id = spec["id"]
        tg_id = spec["groupId"]
        at_name = spec["name"]
        at_tags = list(spec["tags"])
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{at_name} ({spec['en']}) — 키워드: {kw_str}. "
            "8방 47-블롭 + 4×4 내부 노면 변형(interiorVariants) 오토타일. "
            "길(lay_path)·영역(fill_region)·오토타일 브러시로 자유곡선·교차로·광장을 자동 연결해 칠한다."
        )

        blobs = loaded[slug]["blobs"]
        variants = loaded[slug]["variants"]
        outer_im = loaded[slug]["outer"]

        canon_to_tid: dict[int, int] = {}
        for m in CANON_MASKS:
            pkey = f"mc:at-road:{slug}:m:{m}"
            mobj = {
                "label": f"{at_name} (mask {m})",
                "description": desc,
                "role": "terrain",
                "passage": "passable",
                "defaultLayer": "lower",
                "tags": at_tags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "auto",
            }
            canon_to_tid[m] = alloc_slot(pkey, blobs[m], mobj)

        # Allocate 5 interior variant tiles + 1 matching outer ground tile (usable as biome verge!)
        var_tids: list[int] = []
        for idx, vim in enumerate(variants):
            if idx == 0:
                # Reuse canonical mask 255 for v0 so memberTileIds stays compact & consistent
                var_tids.append(canon_to_tid[255])
            else:
                pkey = f"mc:at-road:{slug}:v:{idx}"
                mobj = {
                    "label": f"{at_name} 노면 변형 {idx}",
                    "description": desc,
                    "role": "terrain",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": at_tags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                }
                var_tids.append(alloc_slot(pkey, vim, mobj))

        # Also allocate matching outer ground tile into its own tileGroup `mc:at-road-outer-<slug>`
        outer_tid = alloc_slot(
            f"mc:at-road:{slug}:outer",
            outer_im,
            {
                "label": f"{at_name} 주변 바탕 지표",
                "description": f"{at_name} 주변에 어울리는 바탕 지표 타일 ({spec['outerKind']})",
                "role": "floor",
                "passage": "passable",
                "defaultLayer": "lower",
                "tags": ["modern-city", "walk", "ground", "지표", f"road-outer:{slug}"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "tile",
            },
        )

        interior_16 = [var_tids[i] for i in INTERIOR_4X4_PATTERN]
        members = sorted(set(canon_to_tid.values()) | set(var_tids))
        vm = {str(m): canon_to_tid[canon_mask(m)] for m in range(256)}

        new_autotiles.append({
            "id": at_id,
            "name": at_name,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": vm,
            "interiorVariants": [interior_16],
            "layer": "lower",
            "edgeConnects": True,
        })

        new_groups.append({
            "id": tg_id,
            "name": at_name,
            "role": "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": desc,
            "placementRules": "길(lay_path)·영역(fill_region)·오토타일 브러시로 칠하면 8방 47-블롭 가장자리와 내부 노면 변화가 자동 연결된다.",
            "source": "bundled-default",
            "confidence": "high",
        })
        new_groups.append({
            "id": f"mc:at-road-outer-{slug}",
            "name": f"{at_name} 바탕 지표",
            "role": "floor",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": [outer_tid],
            "description": f"{at_name}({spec['en']}) 도로 주변에 깔기 좋은 바탕 지표 타일.",
            "placementRules": "길 오토타일 바깥쪽 바탕 지면에 칠한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    rows_n = math.ceil(count / cols)
    final_h = max(sheet0.height, rows_n * TILE_SIZE)
    added_unique = count - base_count
    print(
        f"[bake_road_autotiles] baseCount={base_count} -> newCount={count} (+{added_unique} unique tiles), "
        f"{len(new_autotiles)} autotileGroups, {len(new_groups)} tileGroups, sheet={cols*TILE_SIZE}x{final_h}px"
    )
    if final_h > MAX_SHEET_HEIGHT_PX:
        raise RuntimeError(f"Sheet height {final_h}px exceeds WebGL safe limit {MAX_SHEET_HEIGHT_PX}px!")

    if dry:
        return {
            "dry": True,
            "baseCount": base_count,
            "newCount": count,
            "addedUniqueTiles": added_unique,
            "autotiles": len(new_autotiles),
            "sheetWidthPx": cols * TILE_SIZE,
            "sheetHeightPx": final_h,
        }

    # 3. Expand chipset PNG & assert ZERO pin diffs on all existing tiles
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, final_h), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, _mobj) in mine.items():
        px_x, px_y = (slot_tid % cols) * TILE_SIZE, (slot_tid // cols) * TILE_SIZE
        out_sheet.paste(Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    pin_diffs = 0
    all_own_tids = set(own["cells"].values())
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        cx, cy = (tid_chk % cols) * TILE_SIZE, (tid_chk // cols) * TILE_SIZE
        if cy + TILE_SIZE <= before_arr.shape[0]:
            if not np.array_equal(
                before_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
                after_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
            ):
                pin_diffs += 1
    assert pin_diffs == 0, f"modern_city: pin_diffs={pin_diffs} != 0"

    # 4. Update tileset JSON cleanly
    ts["passability"] = list(ts["passability"])
    ts["priority"] = list(ts["priority"])
    ts["terrain"] = list(ts["terrain"])
    ts["tileMeta"] = list(ts["tileMeta"])
    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for slot_tid, (_im, mobj) in mine.items():
        ts["passability"][slot_tid] = PASS
        ts["priority"][slot_tid] = "lower"
        ts["tileMeta"][slot_tid] = mobj

    kept_at = [a for a in ts.get("autotileGroups", []) if not str(a.get("id", "")).startswith("mc-at-road-")]
    ts["autotileGroups"] = kept_at + new_autotiles

    kept_tg = [
        g for g in ts.get("tileGroups", [])
        if not str(g.get("id", "")).startswith("mc:at-road-")
    ]
    ts["tileGroups"] = kept_tg + new_groups
    ts["count"] = count

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sh_path.write_text(json.dumps({"count": count, "tilesPerRow": cols}, indent=2) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[bake_road_autotiles] SUCCESS! {png_path.name} ({cols*TILE_SIZE}x{final_h}px), "
        f"{len(new_autotiles)} autotiles, {len(new_groups)} groups, pinDiffs=0"
    )
    return {
        "baseCount": base_count,
        "newCount": count,
        "addedUniqueTiles": added_unique,
        "autotiles": len(new_autotiles),
        "groups": len(new_groups),
        "sheetWidthPx": cols * TILE_SIZE,
        "sheetHeightPx": final_h,
        "pinDiffs": pin_diffs,
    }


if __name__ == "__main__":
    bake_road_autotiles(dry="--dry" in sys.argv)
