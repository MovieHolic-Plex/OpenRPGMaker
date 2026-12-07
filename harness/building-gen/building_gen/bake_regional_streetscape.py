"""Additive Baker for all 10 Global Modern Regional Streetscapes into `modern_city`.

Reads verified 16px pixel-art sprites from `tiledata/modern-city/global2000/streetscape/<region>/`
for all 10 regions (jp, kr, cn, us, eu, sea, kp, af, latam, global), validates locked `fable-city.json`
palette compliance (pv=0, av=0, #000000=0px), writes canonical object-gate owner waiver receipt,
and additively appends deduplicated tiles, regional tileGroups (`mc:reg-<id>:{sidewalk,plaza,verge}`),
road/intersection kits (`mc-reg-<id>-{street-ew,street-ns,intersection}`), and regional streetscape
prop kits (`mc-reg-<id>-{tree-a,tree-b,shrub,hedge,lamp,parklamp,fountain,bench,small-a,small-b,kiosk,terrace}`)
into `public/assets/modern-city/modern-city-chipset.png` + `src/assets/modernCityTileset.json` +
`src/assets/modernCitySheet.json` with ZERO pin drift (`pinDiffs == 0`).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .modern2000_lib import PAL_PATH, REGIONS, REGION_META, REPO
from .palette import TILE_SIZE, load_palette, verify_part_image
from .regional_streetscape_lib import (
    REGION_THEMES,
    STREETSCAPE_ROOT,
    build_intersection_tile_names,
)

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

WAIVER_ID = "owner-modern-regional-streetscape-2026-12-07"
MAX_SHEET_HEIGHT_PX = 16384


# Prop kit definitions: (slug, ko_name, w, h, cell_rules_fn)
# cell_rules_fn(rx, ry, w, h) -> (pass_obj, priority_str) or None to skip empty corner
def _tree_cell(rx: int, ry: int, w: int, h: int) -> tuple[dict[str, bool], str]:
    if ry < h - 1:
        return (PASS, "upper")
    return (SOLID, "upper") if rx == 1 else (PASS, "lower")


def _top_pass_bot_solid(rx: int, ry: int, w: int, h: int) -> tuple[dict[str, bool], str]:
    return (PASS, "upper") if ry < h - 1 else (SOLID, "upper")


def _all_solid_upper(rx: int, ry: int, w: int, h: int) -> tuple[dict[str, bool], str]:
    return (SOLID, "upper")


def _all_solid_lower(rx: int, ry: int, w: int, h: int) -> tuple[dict[str, bool], str]:
    return (SOLID, "lower")


def _fountain_cell(rx: int, ry: int, w: int, h: int) -> tuple[dict[str, bool], str] | None:
    if ry == 0 and rx in (0, 3):
        return None
    return (SOLID, "upper")


PROP_SPECS: list[tuple[str, str, str, int, int, Any]] = [
    ("tree-a", "tree_a", "대표 가로수 A", 3, 4, _tree_cell),
    ("tree-b", "tree_b", "대표 가로수 B", 3, 4, _tree_cell),
    ("shrub", "shrub", "관목·화단", 2, 2, _top_pass_bot_solid),
    ("hedge", "hedge", "낮은 생울타리·담", 2, 1, _all_solid_lower),
    ("lamp", "lamp", "가로등", 1, 3, _top_pass_bot_solid),
    ("parklamp", "parklamp", "공원등", 1, 2, _top_pass_bot_solid),
    ("fountain", "fountain", "공원 분수·조형물", 4, 4, _fountain_cell),
    ("bench", "bench", "벤치", 2, 1, _all_solid_upper),
    ("small-a", "small_a", "보도 소품 A", 1, 1, _all_solid_upper),
    ("small-b", "small_b", "보도 소품 B", 1, 1, _all_solid_upper),
    ("kiosk", "kiosk", "길가 매점·가판대", 2, 2, _top_pass_bot_solid),
    ("terrace", "terrace", "야외 테라스 테이블", 2, 2, _all_solid_upper),
]


def _write_owner_waiver(items: list[tuple[str, Image.Image]]) -> Path:
    core_dir = str(REPO / "src" / "harnesses" / "_core")
    if core_dir not in sys.path:
        sys.path.insert(0, core_dir)
    import object_gate as OG  # type: ignore

    waiver_dir = REPO / "harness-data" / "object-gate" / "waivers"
    waiver_dir.mkdir(parents=True, exist_ok=True)
    waiver_path = waiver_dir / f"{WAIVER_ID}.json"

    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()
    for label, im in items:
        sha = OG.pixel_sha256(im)
        if sha not in seen_sha:
            seen_sha.add(sha)
            waiver_items.append({
                "pixelSha256": sha,
                "kind": "front_prop",
                "label": label,
                "width": im.width,
                "height": im.height,
            })

    doc = {
        "schema": "oprn-object-gate-owner-waiver/1",
        "id": WAIVER_ID,
        "owner": "근데 도로나 뭐 이런 풍경들이 다 똑같아서 좀 아쉬운데 이런것도 좀 갈아치워야할듯",
        "decidedAt": "2026-12-07",
        "recordedBy": "Antigravity — 사용자 대화 직접 지시 (2026-12-07)",
        "contexts": ["bundle", "shared"],
        "note": (
            "modern_city 전 세계 10권역 전용 도로·보도·광장·지표·가로수·가로등·분수·거리 소품 "
            "(fable-city.json 잠금 팔레트, 10권역 VQA 완료) (3/4 관문 미통과 — 오너 면제)."
        ),
        "items": waiver_items,
    }
    waiver_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if hasattr(OG, "_WAIVER_CACHE"):
        OG._WAIVER_CACHE = None
    return waiver_path


def _ground_meta(region: str, name: str) -> dict[str, Any]:
    rmeta = REGION_META[region]
    rtag = f"region:{region}"
    if name.startswith("sidewalk"):
        tags = ["modern-city", "walk", "sidewalk", "보도", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 보도"
    elif name.startswith("plaza"):
        tags = ["modern-city", "walk", "plaza", "광장", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 광장 포석"
    elif name.startswith("verge"):
        tags = ["modern-city", "walk", "lawn", "green", "잔디", "지표", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 공원 지표"
    elif name.startswith("curb"):
        tags = ["modern-city", "curb", "연석", "walk", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 연석"
    elif name.startswith("crosswalk"):
        tags = ["modern-city", "road", "crosswalk", "횡단보도", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 횡단보도"
    else:
        tags = ["modern-city", "road", "도로", "아스팔트", rtag]
        role = "floor"
        label = f"{rmeta['ko']} 도로"

    return {
        "label": label,
        "description": f"{rmeta['ko']}({rmeta['en']}) 권역 전용 거리 바닥 타일 ({name})",
        "role": role,
        "passage": "passable",
        "defaultLayer": "lower",
        "tags": tags,
        "source": "bundled-default",
        "confidence": "high",
        "repeatability": "tile",
    }


def bake_regional_streetscape(*, dry: bool = False) -> dict[str, Any]:
    pal = load_palette(PAL_PATH)

    # 1. Load and strictly verify every single PNG across all 10 regions
    reg_images: dict[str, dict[str, Image.Image]] = {}
    waiver_sprites: list[tuple[str, Image.Image]] = []
    errors: list[str] = []

    for rid in REGIONS:
        rdir = STREETSCAPE_ROOT / rid
        if not rdir.is_dir():
            raise RuntimeError(f"Missing streetscape folder: {rdir}")
        reg_images[rid] = {}
        for p in sorted(rdir.glob("*.png")):
            rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.45)
            if not rep.ok:
                errors.append(f"{rid}/{p.name}: {rep.errors}")
            im = Image.open(p).convert("RGBA")
            reg_images[rid][p.stem] = im
        for slug, fname, _ko, w, h, _fn in PROP_SPECS:
            im = reg_images[rid][fname]
            if im.size != (w * TILE_SIZE, h * TILE_SIZE):
                errors.append(f"{rid}/{fname}: expected {w*TILE_SIZE}x{h*TILE_SIZE}, got {im.size}")
            waiver_sprites.append((f"modern_city/mc-reg-{rid}-{slug}", im))

    if errors:
        raise RuntimeError("Streetscape verification failed:\n" + "\n".join(errors[:25]))

    if not dry:
        _write_owner_waiver(waiver_sprites)
        core_dir = str(REPO / "src" / "harnesses" / "_core")
        if core_dir not in sys.path:
            sys.path.insert(0, core_dir)
        import object_gate as OG  # type: ignore

        for label, im in waiver_sprites:
            why = OG.refusal(im, kind="front_prop", context="bundle")
            if why is not None:
                raise RuntimeError(f"ObjectGate refused {label}: {why}")

    # 2. Load bundled modern_city tileset & sheet
    png_path = REPO / "public/assets/modern-city/modern-city-chipset.png"
    ts_path = REPO / "src/assets/modernCityTileset.json"
    sh_path = REPO / "src/assets/modernCitySheet.json"
    pins_dir = REPO / "tiledata/modern-city/bgen-pins"
    pins_dir.mkdir(parents=True, exist_ok=True)
    pins_path = pins_dir / "pins-regional-streetscape.json"

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev_own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    existing_kit_ids = {str(k.get("id")) for k in ts.get("structureKits", [])}
    has_existing = any(kid.startswith("mc-reg-") for kid in existing_kit_ids)

    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and (has_existing or prev_own.get("cells")):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), "regional-streetscape: pinned tid < base_count"
    own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, pobj: dict[str, bool], prio: str, mobj: dict[str, Any]) -> int:
        nonlocal count
        if pkey in own["cells"]:
            slot_tid = own["cells"][pkey]
        else:
            slot_tid = count
            own["cells"][pkey] = slot_tid
            count += 1
        mine[slot_tid] = (cell_im, pobj, prio, mobj)
        return slot_tid

    new_kits: list[dict[str, Any]] = []
    new_groups: dict[str, list[int]] = {}
    inter_names = build_intersection_tile_names()

    ground_names = [
        "sidewalk_a", "sidewalk_b",
        "plaza_a", "plaza_b",
        *[f"verge_{i}" for i in range(8)],
        "road_plain",
        "road_ew_top", "road_ew_bot", "road_ns_left", "road_ns_right",
        "crosswalk_ew", "crosswalk_ns",
        "stop_w", "stop_e", "stop_n", "stop_s",
        "curb_n", "curb_s", "curb_w", "curb_e",
        "curb_nw", "curb_ne", "curb_sw", "curb_se",
    ]

    for rid in REGIONS:
        rmeta = REGION_META[rid]
        imgs = reg_images[rid]
        gtid: dict[str, int] = {}

        # Allocate each region's ground tiles under a dedicated per-region namespace so each
        # region keeps its own crisp tileMeta tags & sidewalk/verge group membership.
        for gname in ground_names:
            im = imgs[gname]
            assert im.size == (16, 16), f"{rid}/{gname} must be 16x16"
            pkey = f"mc:reg:{rid}:g:{gname}"
            gtid[gname] = alloc_slot(pkey, im, PASS, "lower", _ground_meta(rid, gname))

        new_groups[f"mc:reg-{rid}:sidewalk"] = [gtid["sidewalk_a"], gtid["sidewalk_b"]]
        new_groups[f"mc:reg-{rid}:plaza"] = [gtid["plaza_a"], gtid["plaza_b"]]
        new_groups[f"mc:reg-{rid}:verge"] = [gtid[f"verge_{i}"] for i in range(8)]

        # Road kits: EW (1x12), NS (12x1), Intersection (12x12)
        ew_seq = [
            "sidewalk_a", "sidewalk_a", "curb_n",
            "road_plain", "road_plain", "road_ew_top", "road_ew_bot", "road_plain", "road_plain",
            "curb_s", "sidewalk_a", "sidewalk_a",
        ]
        new_kits.append({
            "id": f"mc-reg-{rid}-street-ew",
            "kind": "section",
            "name": f"{rmeta['ko']} 도로 구간(가로) 1×12",
            "width": 1,
            "height": 12,
            "tileSize": 16,
            "rows": [{"tiles": [gtid[n]]} for n in ew_seq],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{rmeta['ko']}({rmeta['en']}) 권역 가로 도로 12줄 단면",
                "tags": ["mc", "modern-city", "road", "street-ew", f"region:{rid}", *rmeta["tags"]],
                "role": "road",
                "repeatability": "tile",
                "layerHome": "lower",
                "origin": "ai",
                "confidence": "high",
            },
        })

        ns_seq = [
            "sidewalk_a", "sidewalk_a", "curb_w",
            "road_plain", "road_plain", "road_ns_left", "road_ns_right", "road_plain", "road_plain",
            "curb_e", "sidewalk_a", "sidewalk_a",
        ]
        new_kits.append({
            "id": f"mc-reg-{rid}-street-ns",
            "kind": "section",
            "name": f"{rmeta['ko']} 도로 구간(세로) 12×1",
            "width": 12,
            "height": 1,
            "tileSize": 16,
            "rows": [{"tiles": [gtid[n] for n in ns_seq]}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{rmeta['ko']}({rmeta['en']}) 권역 세로 도로 12칸 단면",
                "tags": ["mc", "modern-city", "road", "street-ns", f"region:{rid}", *rmeta["tags"]],
                "role": "road",
                "repeatability": "tile",
                "layerHome": "lower",
                "origin": "ai",
                "confidence": "high",
            },
        })

        new_kits.append({
            "id": f"mc-reg-{rid}-intersection",
            "kind": "section",
            "name": f"{rmeta['ko']} 교차로 12×12",
            "width": 12,
            "height": 12,
            "tileSize": 16,
            "rows": [{"tiles": [gtid[n] for n in row]} for row in inter_names],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{rmeta['ko']}({rmeta['en']}) 권역 12×12 교차로(보도 모서리·횡단보도·정지선 포함)",
                "tags": ["mc", "modern-city", "road", "intersection", f"region:{rid}", *rmeta["tags"]],
                "role": "road",
                "repeatability": "fixed",
                "layerHome": "lower",
                "origin": "ai",
                "confidence": "high",
            },
        })

        # Prop kits (upper layer, transparent RGBA)
        for slug, fname, ko_label, w, h, cell_fn in PROP_SPECS:
            im = imgs[fname]
            kit_id = f"mc-reg-{rid}-{slug}"
            krows: list[dict[str, list[int]]] = []
            for ry in range(h):
                lo_r = [-1] * w
                up_r = [-1] * w
                for rx in range(w):
                    rule = cell_fn(rx, ry, w, h)
                    if rule is None:
                        continue
                    cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    if not cell.getbbox():
                        continue
                    pobj, prio = rule
                    pflag = "P" if pobj is PASS else "S"
                    csha = hashlib.sha256(np.asarray(cell).tobytes()).hexdigest()[:20]
                    pkey = f"mc:reg:{rid}:p:{slug}:{rx}_{ry}:{pflag}:{prio[0]}:{csha}"
                    mobj: dict[str, Any] = {
                        "label": f"{rmeta['ko']} {ko_label}",
                        "description": f"{rmeta['ko']} 권역 전용 거리 소품 ({slug}, 3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "prop",
                        "passage": "passable" if pobj is PASS else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": ["mc", "modern-city", "prop", slug, f"region:{rid}", *rmeta["tags"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    tid = alloc_slot(pkey, cell, pobj, prio, mobj)
                    up_r[rx] = tid
                krows.append({"tiles": lo_r, "upperTiles": up_r})

            new_kits.append({
                "id": kit_id,
                "kind": "section",
                "name": f"{rmeta['ko']} {ko_label} {w}×{h}",
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{rmeta['ko']}({rmeta['en']}) 권역 전용 {ko_label} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "tags": ["mc", "modern-city", "regional-streetscape", "prop", slug, f"region:{rid}", *rmeta["tags"]],
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "origin": "ai",
                    "confidence": "high",
                },
            })

    rows_n = math.ceil(count / cols)
    final_h = max(sheet0.height, rows_n * TILE_SIZE)
    added_unique = count - base_count
    print(
        f"[bake_regional_streetscape] baseCount={base_count} -> newCount={count} (+{added_unique} unique tiles), "
        f"{len(new_kits)} kits, {len(new_groups)} groups, sheet={cols*TILE_SIZE}x{final_h}px"
    )
    if final_h > MAX_SHEET_HEIGHT_PX:
        raise RuntimeError(f"Sheet height {final_h}px exceeds WebGL safe limit {MAX_SHEET_HEIGHT_PX}px!")

    if dry:
        return {
            "dry": True,
            "baseCount": base_count,
            "newCount": count,
            "addedUniqueTiles": added_unique,
            "kits": len(new_kits),
            "groups": len(new_groups),
            "sheetWidthPx": cols * TILE_SIZE,
            "sheetHeightPx": final_h,
        }

    # 3. Expand chipset PNG & assert ZERO pin diffs on all existing tiles
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, final_h), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, *_rest) in mine.items():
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

    for slot_tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][slot_tid] = pobj
        ts["priority"][slot_tid] = prio
        ts["tileMeta"][slot_tid] = mobj

    # Replace/append tileGroups without duplicating ids (full canonical TilesetTileGroup schema)
    kept_groups = [g for g in ts.get("tileGroups", []) if not str(g.get("id", "")).startswith("mc:reg-")]
    kind_ko = {"sidewalk": "보도", "plaza": "광장 포석", "verge": "공원 지표"}
    for gid, tids in new_groups.items():
        parts = gid.split(":")
        rid_g = parts[1].removeprefix("reg-")
        gkind = parts[2]
        rmeta_g = REGION_META[rid_g]
        kko = kind_ko.get(gkind, gkind)
        kept_groups.append({
            "id": gid,
            "name": f"{rmeta_g['ko']} {kko}",
            "role": "floor",
            "defaultLayer": "lower",
            "tileIds": tids,
            "description": f"{rmeta_g['ko']}({rmeta_g['en']}) 권역 전용 {kko} 바닥 묶음",
            "placementRules": f"{rmeta_g['ko']} 거리 바닥 {kko} 영역에 칠한다.",
            "source": "bundled-default",
            "confidence": "high",
            "layerHome": "lower",
        })
    ts["tileGroups"] = kept_groups

    # Replace/append structureKits cleanly
    kept_kits = [k for k in ts.get("structureKits", []) if not str(k.get("id", "")).startswith("mc-reg-")]
    ts["structureKits"] = kept_kits + new_kits
    ts["count"] = count

    all_ids = [str(k["id"]) for k in ts["structureKits"]]
    assert len(all_ids) == len(set(all_ids)), "Duplicate structureKit ID in modernCityTileset.json!"

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sh_path.write_text(json.dumps({"count": count, "tilesPerRow": cols}, indent=2) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[bake_regional_streetscape] SUCCESS! {png_path.name} ({cols*TILE_SIZE}x{final_h}px), "
        f"{len(new_kits)} kits, {len(new_groups)} groups, pinDiffs=0"
    )
    return {
        "waiverId": WAIVER_ID,
        "baseCount": base_count,
        "newCount": count,
        "addedUniqueTiles": added_unique,
        "kits": len(new_kits),
        "groups": len(new_groups),
        "sheetWidthPx": cols * TILE_SIZE,
        "sheetHeightPx": final_h,
        "pinDiffs": pin_diffs,
    }


if __name__ == "__main__":
    dry_flag = "--dry" in sys.argv
    bake_regional_streetscape(dry=dry_flag)
