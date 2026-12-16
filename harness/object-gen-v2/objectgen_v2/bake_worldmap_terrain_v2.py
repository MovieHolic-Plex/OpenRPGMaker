"""Append-only Baker for `worldmap-terrain-v2` (16 Astra 6.3 Medium v3 Overworld Brushes).

Appends 16 overworld-scale (multi-km miniature RPG worldmap) brushes directly into:
  - `public/assets/worldmap-icons/worldmap-authoring.png` (12 cols, append-only, pinDiffs == 0 on 0..3822)
  - `src/assets/worldmapAuthoringSheet.json`
  - `src/assets/bundledSheetCounts.json` (`tex_worldmap_authoring.count`)
  - `public/assets/worldmap-icons-references/authoring/brushes.png`
  - Pin lockfile `tiledata/worldmap-editor/pins-worldmap-terrain-v2.json`

Usage:
  PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.bake_worldmap_terrain_v2 [--dry]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import CANON_MASKS, MASKS_16, T, canon_mask, verify_terrain_pack_dir

REPO_ROOT = Path(__file__).resolve().parents[3]
COLS = 12
SHEET_PNG = REPO_ROOT / "public/assets/worldmap-icons/worldmap-authoring.png"
SHEET_JSON = REPO_ROOT / "src/assets/worldmapAuthoringSheet.json"
COUNTS_JSON = REPO_ROOT / "src/assets/bundledSheetCounts.json"
BRUSHES_PREVIEW = REPO_ROOT / "public/assets/worldmap-icons-references/authoring/brushes.png"
PINS_JSON = REPO_ROOT / "tiledata/worldmap-editor/pins-worldmap-terrain-v2.json"

WORLDMAP_V2_SPECS: list[dict[str, Any]] = [
    # Fantasy / Coastal Overworld (4)
    {
        "slug": "wm-v2-deep-ocean",
        "kind": "wm_v2_deep_ocean",
        "name": "v2 심해·대양 수역",
        "en": "Overworld Deep Sapphire Ocean",
        "family": "fantasy",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-emerald-plains",
        "kind": "wm_v2_emerald_plains",
        "name": "v2 에메랄드 대륙 평원",
        "en": "Overworld Emerald Continent Plains",
        "family": "fantasy",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-highland-forest",
        "kind": "wm_v2_highland_forest",
        "name": "v2 고원 울창한 숲",
        "en": "Overworld Highland Dense Forest",
        "family": "fantasy",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-alpine-peaks",
        "kind": "wm_v2_alpine_peaks",
        "name": "v2 만년설 알파인 산맥",
        "en": "Overworld Snow-Capped Alpine Peaks",
        "family": "fantasy",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
    },
    # Eastern / Murim & Edo Overworld (3)
    {
        "slug": "wm-v2-sakura-grove",
        "kind": "wm_v2_sakura_grove",
        "name": "v2 동양 벚꽃·대나무 산림",
        "en": "Overworld Sakura & Bamboo Grove",
        "family": "eastern",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
    },
    {
        "slug": "wm-v2-karst-peaks",
        "kind": "wm_v2_karst_peaks",
        "name": "v2 무림 기암·계림 산맥",
        "en": "Overworld Murim Karst Peaks",
        "family": "eastern",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/murim-wuxia.json",
    },
    {
        "slug": "wm-v2-terraced-fields",
        "kind": "wm_v2_terraced_fields",
        "name": "v2 동양 계단식 논밭 평야",
        "en": "Overworld Terraced Rice Plains",
        "family": "eastern",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
    },
    # Desert & Tropical Isles Overworld (3)
    {
        "slug": "wm-v2-golden-dunes",
        "kind": "wm_v2_golden_dunes",
        "name": "v2 사막 황금 모래언덕",
        "en": "Overworld Golden Sand Dunes",
        "family": "desert",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
    {
        "slug": "wm-v2-coral-atoll",
        "kind": "wm_v2_coral_atoll",
        "name": "v2 열대 산호초 해역",
        "en": "Overworld Tropical Coral Atoll Sea",
        "family": "desert",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/pirate-isles.json",
    },
    {
        "slug": "wm-v2-red-canyon-peaks",
        "kind": "wm_v2_red_canyon_peaks",
        "name": "v2 붉은 사암 메사 산맥",
        "en": "Overworld Red Sandstone Mesa Range",
        "family": "desert",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
    # Modern / Cyberpunk / SF Overworld (3)
    {
        "slug": "wm-v2-megacity-sprawl",
        "kind": "wm_v2_megacity_sprawl",
        "name": "v2 현대·사이버 메가시티 구역",
        "en": "Overworld Megacity Urban Sprawl",
        "family": "modern-sf",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/chipsets/cyberpunk_city/palette.json",
    },
    {
        "slug": "wm-v2-highway-network",
        "kind": "wm_v2_highway_network",
        "name": "v2 광역 고속도로·간선망",
        "en": "Overworld Continental Highway Network",
        "family": "modern-sf",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 4,
        "verifyKind": "track",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-wasteland-crater",
        "kind": "wm_v2_wasteland_crater",
        "name": "v2 황무지·분화구 대지",
        "en": "Overworld Wasteland Ash & Crater",
        "family": "modern-sf",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/wasteland-ruins.json",
    },
    # Gothic / Sky-Island / Arcane Overworld (3)
    {
        "slug": "wm-v2-cloud-sea",
        "kind": "wm_v2_cloud_sea",
        "name": "v2 하늘섬 뭉게구름 바다",
        "en": "Overworld Celestial Cloud Sea",
        "family": "arcane",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/sky-island.json",
    },
    {
        "slug": "wm-v2-crystal-peaks",
        "kind": "wm_v2_crystal_peaks",
        "name": "v2 마력·에테르 수정 산맥",
        "en": "Overworld Arcane Crystal Spires",
        "family": "arcane",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/hunter-gate.json",
    },
    {
        "slug": "wm-v2-blighted-mire",
        "kind": "wm_v2_blighted_mire",
        "name": "v2 고딕 저주받은 가시숲",
        "en": "Overworld Gothic Blighted Briarwood",
        "family": "arcane",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/gothic-manor.json",
    },
]

WORLDMAP_V2_LANDMARKS: list[dict[str, Any]] = [
    {
        "slug": "wm-v2-landmark-pagoda",
        "id": "v2-pagoda-citadel",
        "name": "동양 오층탑 · 무림 본산",
        "en": "Eastern Pagoda Citadel",
        "family": "eastern",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
    },
    {
        "slug": "wm-v2-landmark-oasis-citadel",
        "id": "v2-oasis-citadel",
        "name": "사막 오아시스 성채 도시",
        "en": "Desert Oasis Citadel",
        "family": "desert",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
    {
        "slug": "wm-v2-landmark-cyber-spire",
        "id": "v2-cyber-spire",
        "name": "사이버 메가코프 첨탑 본부",
        "en": "Cyber Megacorp Spire",
        "family": "modern-sf",
        "palette": "harness/object-gen-v2/chipsets/cyberpunk_city/palette.json",
    },
    {
        "slug": "wm-v2-landmark-steam-clocktower",
        "id": "v2-steam-clocktower",
        "name": "스팀펑크 시계탑 공업도시",
        "en": "Steampunk Clocktower City",
        "family": "modern-sf",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-landmark-sky-sanctuary",
        "id": "v2-sky-sanctuary",
        "name": "하늘섬 천공 백대리석 신전",
        "en": "Sky Marble Sanctuary",
        "family": "arcane",
        "palette": "harness/object-gen-v2/palettes/sky-island.json",
    },
    {
        "slug": "wm-v2-landmark-gothic-castle",
        "id": "v2-gothic-castle",
        "name": "고딕 첨탑 암흑 성채",
        "en": "Gothic Spire Castle",
        "family": "arcane",
        "palette": "harness/object-gen-v2/palettes/gothic-manor.json",
    },
]


def _verify_upper_blob_dir(rdir: Path, palette_path: Path) -> list[str]:
    from .palette import load_palette, verify_sprite

    allowed = load_palette(palette_path)
    errs: list[str] = []
    for m in CANON_MASKS:
        p = rdir / f"m_{m:03d}.png"
        if not p.is_file():
            errs.append(f"missing {p.name}")
            continue
        im = Image.open(p).convert("RGBA")
        if im.size != (T, T):
            errs.append(f"{p.name}: expected 16x16, got {im.size}")
            continue
        res = verify_sprite(p, allowed)
        if res.palette_violations > 0:
            errs.append(f"{p.name}: pv={res.palette_violations}")
        if res.alpha_violations > 0:
            errs.append(f"{p.name}: av={res.alpha_violations}")
        arr = np.asarray(im)
        blk = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
        if blk > 0:
            errs.append(f"{p.name}: pure_black={blk}")
    return errs


def bake_worldmap_v2(*, dry: bool = False) -> dict[str, Any]:
    loaded: dict[str, dict[int, Image.Image]] = {}
    errors: list[str] = []

    for spec in WORLDMAP_V2_SPECS:
        slug = spec["slug"]
        rdir = REPO_ROOT / "tiledata/worldmap-editor/terrain_v2" / slug
        pal_path = REPO_ROOT / spec["palette"]
        if not rdir.is_dir():
            errors.append(f"Missing folder {rdir}")
            continue
        vkind = spec["verifyKind"]
        if vkind == "upper_blob":
            errs = _verify_upper_blob_dir(rdir, pal_path)
            if errs:
                errors.append(f"{slug}: {errs[:5]}")
        else:
            ok, _m, errs = verify_terrain_pack_dir(rdir, kind=vkind, palette_path=pal_path)
            if not ok:
                errors.append(f"{slug}: {errs[:5]}")

        imgs: dict[int, Image.Image] = {}
        if spec["neighborhood"] == 8:
            for m in CANON_MASKS:
                p = rdir / f"m_{m:03d}.png"
                if p.is_file():
                    imgs[m] = Image.open(p).convert("RGBA")
                else:
                    errors.append(f"Missing {p}")
        else:
            for m in MASKS_16:
                p = rdir / f"m_{m:02d}.png"
                if p.is_file():
                    imgs[m] = Image.open(p).convert("RGBA")
                else:
                    errors.append(f"Missing {p}")
        loaded[slug] = imgs

    landmark_loaded: dict[str, list[list[Image.Image]]] = {}
    from .palette import load_palette as _load_pal, verify_sprite as _verify_sp

    for lm in WORLDMAP_V2_LANDMARKS:
        slug = lm["slug"]
        rdir = REPO_ROOT / "tiledata/worldmap-editor/landmarks_v2" / slug
        pal = _load_pal(REPO_ROOT / lm["palette"])
        rows_im: list[list[Image.Image]] = []
        for dy in range(2):
            row_im: list[Image.Image] = []
            for dx in range(2):
                p = rdir / f"t_{dx}_{dy}.png"
                if not p.is_file():
                    errors.append(f"Missing landmark crop {p}")
                    continue
                im = Image.open(p).convert("RGBA")
                if im.size != (T, T):
                    errors.append(f"{p}: expected 16x16, got {im.size}")
                res = _verify_sp(p, pal)
                if res.palette_violations > 0 or res.alpha_violations > 0:
                    errors.append(f"{slug}/{p.name}: pv={res.palette_violations} av={res.alpha_violations}")
                arr = np.asarray(im)
                blk = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
                if blk > 0:
                    errors.append(f"{slug}/{p.name}: pure_black={blk}")
                row_im.append(im)
            rows_im.append(row_im)
        landmark_loaded[slug] = rows_im

    if errors:
        raise RuntimeError("Worldmap v2 verification failed:\n" + "\n".join(errors[:25]))

    sheet0 = Image.open(SHEET_PNG).convert("RGBA")
    before_arr = np.asarray(sheet0)
    data = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    count0 = int(data["count"])
    assert int(data["tilesPerRow"]) == COLS

    prev_own = json.loads(PINS_JSON.read_text(encoding="utf-8")) if PINS_JSON.is_file() else {}
    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and prev_own.get("cells"):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), "worldmap-v2: pinned tid < base_count"
    own = {"version": 1, "baseCount": base_count, "cells": dict(own_cells)}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, Any]]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, tile_meta: dict[str, Any]) -> int:
        nonlocal count
        if pkey in own["cells"]:
            tid = own["cells"][pkey]
        else:
            tid = count
            own["cells"][pkey] = tid
            count += 1
        mine[tid] = (cell_im, tile_meta)
        return tid

    owned_brush_ids = {f"worldmap-brush-{s['kind']}-any" for s in WORLDMAP_V2_SPECS}
    new_brushes: list[dict[str, Any]] = []

    for spec in WORLDMAP_V2_SPECS:
        slug = spec["slug"]
        kind = spec["kind"]
        nb = int(spec["neighborhood"])
        layer = spec["layer"]
        walkable = bool(spec["walkable"])
        name = spec["name"]
        imgs = loaded[slug]

        used: dict[int, int] = {}
        variants: dict[str, int] = {}
        if nb == 8:
            for m in CANON_MASKS:
                pkey = f"wm2:{slug}:m:{m:03d}"
                tmeta = {
                    "kind": kind,
                    "background": "any",
                    "label": name,
                    "layer": layer,
                    "walkable": walkable,
                }
                used[m] = alloc_slot(pkey, imgs[m], tmeta)
            for mask in range(256):
                variants[str(mask)] = used[canon_mask(mask)]
        else:
            for m in MASKS_16:
                pkey = f"wm2:{slug}:m:{m:02d}"
                tmeta = {
                    "kind": kind,
                    "background": "any",
                    "label": name,
                    "layer": layer,
                    "walkable": walkable,
                }
                used[m] = alloc_slot(pkey, imgs[m], tmeta)
                variants[str(m)] = used[m]

        new_brushes.append({
            "id": f"worldmap-brush-{kind}-any",
            "name": name,
            "kind": kind,
            "background": "any",
            "layer": layer,
            "neighborhood": nb,
            "tiles": list(used.values()),
            "variantMap": variants,
        })

    new_landmarks: list[dict[str, Any]] = []
    for lm in WORLDMAP_V2_LANDMARKS:
        slug = lm["slug"]
        rows_im = landmark_loaded[slug]
        rows_tids: list[list[int]] = []
        for dy in range(2):
            row_tids: list[int] = []
            for dx in range(2):
                bottom = dy == 1
                entrance = bottom and dx == 1
                walk = (not bottom) or entrance
                pkey = f"wm2:lm:{slug}:{dx}:{dy}"
                tmeta = {
                    "kind": "worldmap_v2_landmark",
                    "background": "any",
                    "label": f"{lm['name']} 입구" if entrance else lm["name"],
                    "layer": "upper",
                    "walkable": walk,
                }
                row_tids.append(alloc_slot(pkey, rows_im[dy][dx], tmeta))
            rows_tids.append(row_tids)
        new_landmarks.append({
            "id": lm["id"],
            "slug": slug,
            "name": lm["name"],
            "en": lm["en"],
            "family": lm["family"],
            "width": 2,
            "height": 2,
            "rows": rows_tids,
        })

    rows_n = math.ceil(count / COLS)
    final_h = max(sheet0.height, rows_n * T)
    assert final_h <= 8192, f"worldmap-authoring.png height {final_h} exceeds WebGL 8192px limit"
    added = count - base_count
    print(
        f"[bake_worldmap_v2] baseCount={base_count} -> newCount={count} (+{added} tiles), "
        f"{len(new_brushes)} v2 brushes, {len(new_landmarks)} v2 landmarks, sheet={COLS*T}x{final_h}px"
    )

    if dry:
        return {
            "dry": True,
            "baseCount": base_count,
            "newCount": count,
            "addedTiles": added,
            "brushes": len(new_brushes),
            "landmarks": len(new_landmarks),
            "sheetHeightPx": final_h,
        }

    out_sheet = Image.new("RGBA", (COLS * T, final_h), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))
    for tid, (cell_im, _tm) in mine.items():
        px_x, px_y = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    pin_diffs = 0
    all_own_tids = set(own["cells"].values())
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        x0, y0 = (tid_chk % COLS) * T, (tid_chk // COLS) * T
        if y0 + T <= before_arr.shape[0]:
            if not np.array_equal(before_arr[y0:y0 + T, x0:x0 + T], after_arr[y0:y0 + T, x0:x0 + T]):
                pin_diffs += 1
    assert pin_diffs == 0, f"worldmap-v2: pin_diffs={pin_diffs} != 0"

    out_sheet.save(SHEET_PNG, optimize=True)

    tiles_meta = list(data["tiles"])
    while len(tiles_meta) < count:
        tiles_meta.append({"kind": "sea", "background": "plain", "label": "바다", "layer": "lower", "walkable": False})
    for tid, (_im, tm) in mine.items():
        tiles_meta[tid] = tm

    kept_brushes = [b for b in data["brushes"] if b.get("id") not in owned_brush_ids]
    all_brushes = kept_brushes + new_brushes

    data["count"] = count
    data["tiles"] = tiles_meta
    data["brushes"] = all_brushes
    data["landmarks"] = new_landmarks
    data["sha256"] = hashlib.sha256(SHEET_PNG.read_bytes()).hexdigest()
    SHEET_JSON.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    counts_data = json.loads(COUNTS_JSON.read_text(encoding="utf-8"))
    counts_data["tex_worldmap_authoring"]["count"] = count
    COUNTS_JSON.write_text(json.dumps(counts_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    PINS_JSON.parent.mkdir(parents=True, exist_ok=True)
    PINS_JSON.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Regenerate brushes.png contact preview
    preview = Image.new("RGBA", (8 * 64, ((len(all_brushes) + 7) // 8) * 64), (28, 36, 44, 255))
    for i, b in enumerate(all_brushes):
        sample_tid = int(b.get("variantMap", {}).get("255", b.get("variantMap", {}).get("0", b["tiles"][0])))
        sx, sy = (sample_tid % COLS) * T, (sample_tid // COLS) * T
        cell = out_sheet.crop((sx, sy, sx + T, sy + T))
        preview.paste(cell.resize((64, 64), Image.Resampling.NEAREST), ((i % 8) * 64, (i // 8) * 64))
    BRUSHES_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview.save(BRUSHES_PREVIEW)

    return {
        "dry": False,
        "baseCount": base_count,
        "newCount": count,
        "addedTiles": added,
        "brushes": len(new_brushes),
        "totalBrushes": len(all_brushes),
        "landmarks": len(new_landmarks),
        "sheetHeightPx": final_h,
        "pinDiffs": pin_diffs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bake worldmap-terrain-v2 Astra v3 overworld brushes.")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args(argv)
    res = bake_worldmap_v2(dry=args.dry)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
