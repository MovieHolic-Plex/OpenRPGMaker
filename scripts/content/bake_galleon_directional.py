#!/usr/bin/env python3
"""Pin-safe deduplicating baker for 4-Direction Curved Galleon Kits (West / North / South).

Reads `tiledata/pirate-isles/galleon-directional-v1/parts/*.png` and appends
deduplicated tiles (`pin_diffs == 0`) into:
  - `public/assets/pirate-isles/pirate-isles-chipset.png`
  - `src/assets/pirateIslesTileset.json`
  - `src/assets/pirateIslesSheet.json`
  - `tiledata/pirate-isles/galleon-directional-v1-pins.json`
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

REPO = Path(__file__).resolve().parents[2]
TILE_SIZE = 16
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}
WAIVER_ID = "owner-galleon-4dir-v1-2026-12-16"

sys.path.insert(0, str(REPO / "src" / "harnesses" / "_core"))
import object_gate as OG  # type: ignore

DIR_V1 = REPO / "tiledata" / "pirate-isles" / "galleon-directional-v1" / "parts"
DECK_TERRAIN_IMG = REPO / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces" / "pi-ship-deck-terrain.png"
DECK_RGB: set[tuple[int, int, int]] = set(
    map(tuple, np.asarray(Image.open(DECK_TERRAIN_IMG).convert("RGBA"))[:, :, :3].reshape(-1, 3).tolist())
)

# West bow prow walkable stairs (horizontal mirror of East's {(0,1),(1,0),(1,1),(2,0),(2,1)} in 10x4)
WEST_BOW_PROW_WALKABLE: set[tuple[int, int]] = {(0, 8), (1, 9), (1, 8), (2, 9), (2, 8)}

PARTS: list[dict[str, Any]] = [
    # --- WEST (<-) curved galleon hull ---
    {"id": "pi-gal-w-stern-ne", "name": "서향 갤리온 고물 북동 선루·랜턴(4×4)", "mode": "hull", "tags": ["ship", "galleon", "west", "stern"]},
    {"id": "pi-gal-w-stern-mid", "name": "서향 갤리온 고물 중앙 난간·대랜턴(4×5)", "mode": "hull", "tags": ["ship", "galleon", "west", "stern"]},
    {"id": "pi-gal-w-stern-se", "name": "서향 갤리온 고물 남동 갤러리·키·항적(4×6)", "mode": "hull", "tags": ["ship", "galleon", "west", "stern"]},
    {"id": "pi-gal-w-bow-north", "name": "서향 갤리온 선수루 북측 곡선 난간·활대끝(10×4)", "mode": "hull", "tags": ["ship", "galleon", "west", "bow"]},
    {"id": "pi-gal-w-bow-prow", "name": "서향 갤리온 선수루 계단·황금 선수상·활대(10×4)", "mode": "hull", "extra_walk": WEST_BOW_PROW_WALKABLE, "tags": ["ship", "galleon", "west", "bow", "prow"]},
    {"id": "pi-gal-w-bow-south", "name": "서향 갤리온 예리한 함수 선체·닻·물보라(8×5)", "mode": "hull", "tags": ["ship", "galleon", "west", "bow"]},
    # --- WEST (<-) bulkhead, helm, masts ---
    {"id": "pi-qd-w-bulk-n", "name": "서향 쿼터덱 북측 스크롤 치크(2×3)", "mode": "solid_upper", "tags": ["ship", "galleon", "west", "bulkhead"]},
    {"id": "pi-qd-w-bulk-stairs", "name": "서향 쿼터덱 북측 3/4 대각선 계단(2×2)", "mode": "w_stair_n", "tags": ["ship", "galleon", "west", "stairs"]},
    {"id": "pi-qd-w-bulk-door", "name": "서향 선장실 격벽 아치 쌍여닫이문(2×3)", "mode": "solid_upper", "door": {"dx": 0, "dy": 1, "w": 1, "h": 1}, "tags": ["ship", "galleon", "west", "door"]},
    {"id": "pi-qd-w-bulk-stairs-s", "name": "서향 쿼터덱 남측 3/4 대각선 계단(2×2)", "mode": "w_stair_s", "tags": ["ship", "galleon", "west", "stairs"]},
    {"id": "pi-qd-w-bulk-s", "name": "서향 쿼터덱 남측 갤러리 단차 선체(2×5)", "mode": "solid_upper", "tags": ["ship", "galleon", "west", "bulkhead"]},
    {"id": "pi-qd-w-helm", "name": "서향 황동 조타륜·나침반대(2×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "west", "helm"]},
    {"id": "pi-gal-w-mast", "name": "서향 일체형 슈라우드·해골 주마스트(6×9)", "mode": "integrated_mast", "gunwale_rows": [3, 4], "base_cols": [2, 3], "tags": ["ship", "galleon", "west", "mast"]},
    {"id": "pi-gal-w-foremast", "name": "서향 일체형 슈라우드·축범 앞마스트(4×8)", "mode": "integrated_mast", "gunwale_rows": [2, 3], "base_cols": [1, 2], "tags": ["ship", "galleon", "west", "mast"]},
    # --- VERTICAL (North/South shared, VW=16 tiles) deck, rails, broadside cannons ---
    {"id": "pi-gal-v-deck-planks", "name": "세로향 해적선 티크 갑판 널빤지(4×4)", "mode": "all_lower", "tags": ["ship", "galleon", "vertical", "deck"]},
    {"id": "pi-gal-v-rail-w", "name": "세로향 좌현 뱃전 곡면 난간(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "bulwark"]},
    {"id": "pi-gal-v-rail-e", "name": "세로향 우현 뱃전 곡면 난간(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "bulwark"]},
    {"id": "pi-gal-v-qd-w", "name": "세로향 고물 쿼터덱 좌현 난간(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "quarterdeck"]},
    {"id": "pi-gal-v-qd-e", "name": "세로향 고물 쿼터덱 우현 난간(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "quarterdeck"]},
    {"id": "pi-gal-v-cannon-w", "name": "세로향 좌현 포문 함포·포가(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "cannon"]},
    {"id": "pi-gal-v-cannon-e", "name": "세로향 우현 포문 함포·포가(4×2)", "mode": "solid_upper", "tags": ["ship", "galleon", "vertical", "cannon"]},
    # --- NORTH (^) curved galleon hull & integrated overhanging masts (16 tiles wide) ---
    {
        "id": "pi-gal-n-bow",
        "name": "북향 갤리온 곡선 선수루·황금 선수상·활대(16×8)",
        "mode": "hull",
        "extra_walk": {(6, 7), (6, 8), (7, 7), (7, 8), (4, 5), (4, 6), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8), (5, 9), (5, 10)},
        "tags": ["ship", "galleon", "north", "bow"],
    },
    {"id": "pi-gal-n-bulk", "name": "북향 쿼터덱 격벽·쌍계단·선장실문(16×3)", "mode": "v_bulk", "door": {"dx": 7, "dy": 1, "w": 2, "h": 1}, "tags": ["ship", "galleon", "north", "bulkhead"]},
    {
        "id": "pi-gal-n-stern",
        "name": "북향 갤리온 고물 성채·5창 갤러리·랜턴·키(16×7)",
        "mode": "hull",
        "extra_walk": {(0, 4), (0, 5), (0, 6), (0, 9), (0, 10), (0, 11), (1, 4), (1, 5), (1, 6), (1, 9), (1, 10), (1, 11)},
        "tags": ["ship", "galleon", "north", "stern"],
    },
    {"id": "pi-gal-n-mast", "name": "북향 통합형 대형 해골 주마스트·돛(16×8)", "mode": "v_mast", "rail_rows": [2, 3, 4, 5], "base_cols": [7, 8], "tags": ["ship", "galleon", "north", "mast"]},
    {"id": "pi-gal-n-foremast", "name": "북향 통합형 축범 앞마스트(16×6)", "mode": "v_mast", "rail_rows": [2, 3], "base_cols": [7, 8], "tags": ["ship", "galleon", "north", "mast"]},
    # --- SOUTH (v) curved galleon hull & integrated overhanging masts (16 tiles wide) ---
    {
        "id": "pi-gal-s-stern",
        "name": "남향 갤리온 북측 곡선 고물·랜턴·조타륜(16×5)",
        "mode": "hull",
        "extra_walk": {(2, 4), (2, 5), (2, 6), (2, 9), (2, 10), (2, 11), (3, 4), (3, 5), (3, 6), (3, 9), (3, 10), (3, 11), (4, 4), (4, 5), (4, 6), (4, 9), (4, 10), (4, 11)},
        "tags": ["ship", "galleon", "south", "stern"],
    },
    {"id": "pi-gal-s-bulk", "name": "남향 쿼터덱 정면 격벽·쌍계단·선장실문(16×3)", "mode": "v_bulk", "door": {"dx": 7, "dy": 2, "w": 2, "h": 1}, "tags": ["ship", "galleon", "south", "bulkhead"]},
    {
        "id": "pi-gal-s-bow",
        "name": "남향 갤리온 곡선 선수루·함수·활대(16×9)",
        "mode": "hull",
        "extra_walk": {(0, 7), (0, 8), (1, 7), (1, 8), (2, 5), (2, 6), (2, 9), (2, 10), (3, 5), (3, 6), (3, 7), (3, 8), (3, 9), (3, 10)},
        "tags": ["ship", "galleon", "south", "bow"],
    },
    {"id": "pi-gal-s-mast", "name": "남향 통합형 대형 해골 주마스트·돛(16×8)", "mode": "v_mast", "rail_rows": [2, 3, 4, 5], "base_cols": [7, 8], "tags": ["ship", "galleon", "south", "mast"]},
    {"id": "pi-gal-s-foremast", "name": "남향 통합형 축범 앞마스트(16×6)", "mode": "v_mast", "rail_rows": [2, 3], "base_cols": [7, 8], "tags": ["ship", "galleon", "south", "mast"]},
]


def write_waiver() -> None:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for p in PARTS:
        im = Image.open(DIR_V1 / f"{p['id']}.png").convert("RGBA")
        sha = OG.pixel_sha256(im)
        if sha in seen:
            continue
        seen.add(sha)
        items.append({
            "pixelSha256": sha,
            "kind": "structure",
            "label": f"pirate_isles/{p['id']}",
            "width": im.width,
            "height": im.height,
        })
    wpath = REPO / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
    wpath.parent.mkdir(parents=True, exist_ok=True)
    wpath.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "4방향(동·서·북·남) 곡선 3/4 갤리온 선체·돛대 파츠 확장 (2026-12-16)",
                "decidedAt": "2026-12-16",
                "recordedBy": "Antigravity — 사용자 직접 지시 (배 방향 다양화, 2026-12-16)",
                "contexts": ["bundle", "shared"],
                "note": "pirate-isles 잠금 팔레트(pv=0/av=0/blk=0) 기반 서향/북향/남향 곡선 3/4 갤리온 31파츠 (3/4 관문 미통과 — 오너 면제)",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    if hasattr(OG, "_WAIVER_CACHE"):
        OG._WAIVER_CACHE = None
    print(f"[waiver] wrote {len(items)} hashes -> {wpath.relative_to(REPO)}")


def main() -> int:
    write_waiver()
    png_path = REPO / "public" / "assets" / "pirate-isles" / "pirate-isles-chipset.png"
    ts_path = REPO / "src" / "assets" / "pirateIslesTileset.json"
    sh_path = REPO / "src" / "assets" / "pirateIslesSheet.json"
    pins_path = REPO / "tiledata" / "pirate-isles" / "galleon-directional-v1-pins.json"

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
    count = max([count0] + [t + 1 for t in own_cells.values()])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}
    raw_cells = 0

    def alloc_dedup(
        cell_im: Image.Image,
        is_pass: bool,
        layer_str: str,
        meta: dict[str, Any],
        unique_door_key: str | None = None,
    ) -> int:
        nonlocal count, raw_cells
        raw_cells += 1
        csha = hashlib.sha256(np.asarray(cell_im).tobytes()).hexdigest()[:24]
        key = (
            f"pi:dir4v1:door:{unique_door_key}:{csha}"
            if unique_door_key
            else f"pi:dir4v1:cell:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
        )
        if key in own_cells:
            tid = own_cells[key]
            if tid not in mine:
                mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
            return tid
        tid = count
        own_cells[key] = tid
        count += 1
        mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
        return tid

    new_kits: list[dict[str, Any]] = []
    new_kit_ids: set[str] = set()
    themes_ko = ["해적", "열대 섬", "항구", "선상", "갤리온"]

    for p in PARTS:
        im = Image.open(DIR_V1 / f"{p['id']}.png").convert("RGBA")
        why = OG.refusal(im, kind="structure", context="bundle")
        if why is not None:
            raise RuntimeError(f"ObjectGate refused {p['id']}: {why}")
        arr = np.asarray(im)
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        mode = p["mode"]
        extra_walk: set[tuple[int, int]] = set(p.get("extra_walk") or set())
        tags = list(dict.fromkeys(["pi", "building-gen-v2", "galleon-4dir", "modular-part", *p["tags"]]))
        krows: list[dict[str, list[int]]] = []
        has_lo = False
        has_up = False
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell_arr = arr[ry * TILE_SIZE : (ry + 1) * TILE_SIZE, rx * TILE_SIZE : (rx + 1) * TILE_SIZE]
                a = cell_arr[:, :, 3]
                if (a == 0).all():
                    continue
                cell_im = Image.fromarray(cell_arr, "RGBA")
                full_opaque = bool((a == 255).all())
                is_pure_deck = full_opaque and set(map(tuple, cell_arr[:, :, :3].reshape(-1, 3).tolist())).issubset(DECK_RGB)

                if mode == "all_lower":
                    cell_layer, is_pass = "lower", True
                elif mode == "solid_upper":
                    cell_layer, is_pass = "upper", False
                elif mode == "hull":
                    if is_pure_deck or (ry, rx) in extra_walk:
                        cell_layer, is_pass = "lower", True
                    else:
                        cell_layer, is_pass = "upper", False
                elif mode == "w_stair_n":
                    if rx == 0 and ry == 0:
                        cell_layer, is_pass = "upper", False
                    else:
                        cell_layer, is_pass = "lower", True
                elif mode == "w_stair_s":
                    if rx == 1 and ry == 1:
                        cell_layer, is_pass = "upper", False
                    else:
                        cell_layer, is_pass = "lower", True
                elif mode == "v_bulk":
                    if rx in (4, 5, 10, 11):
                        cell_layer, is_pass = "lower", True
                    else:
                        cell_layer, is_pass = "upper", False
                elif mode == "integrated_mast":
                    g_rows = set(p.get("gunwale_rows", [3, 4]))
                    b_cols = set(p.get("base_cols", [2, 3]))
                    cell_layer = "upper"
                    if ry < min(g_rows) or ry in g_rows:
                        is_pass = False
                    elif ry < h - 1:
                        is_pass = True
                    else:
                        is_pass = rx not in b_cols
                elif mode == "v_mast":
                    b_cols = set(p.get("base_cols", [7, 8]))
                    r_rows = set(p.get("rail_rows", [2, 3, 4, 5]))
                    cell_layer = "upper"
                    is_rail_cell = ry in r_rows and (rx <= 3 or rx >= 12)
                    is_trunk_step = ry == h - 1 and rx in b_cols
                    is_pass = not (is_rail_cell or is_trunk_step)
                else:
                    cell_layer, is_pass = "upper", False

                door = p.get("door")
                is_door = bool(door and door["dx"] <= rx < door["dx"] + door["w"] and door["dy"] <= ry < door["dy"] + door["h"])
                meta: dict[str, Any] = {
                    "label": f"{p['name']} ({rx+1},{ry+1})",
                    "description": f"{p['name']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "ground" if (cell_layer == "lower" and is_pass) else "building",
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": cell_layer,
                    "tags": [*tags, p["name"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                }
                if cell_layer == "upper":
                    meta["layerBacking"] = "none"
                tid = alloc_dedup(
                    cell_im,
                    is_pass,
                    cell_layer,
                    meta,
                    unique_door_key=f"{p['id']}:{rx},{ry}" if is_door else None,
                )
                if cell_layer == "lower":
                    los[rx] = tid
                    has_lo = True
                else:
                    ups[rx] = tid
                    has_up = True
            krows.append({"tiles": los, "upperTiles": ups})

        kit_obj: dict[str, Any] = {
            "id": p["id"],
            "kind": "section",
            "name": p["name"],
            "width": w,
            "height": h,
            "tileSize": TILE_SIZE,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{p['name']} — 4방향 곡선 3/4 갤리온 모듈 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID}).",
                "placementRules": "깊은 바다 위에 동·서·북·남 4방향 곡선 갤리온을 조립한다.",
                "tags": tags,
                "role": "ground" if mode == "all_lower" else "building",
                "repeatability": "fixed",
                "layerHome": "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper"),
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        }
        if p.get("door"):
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", **p["door"], "note": "출입구"}]
        new_kits.append(kit_obj)
        new_kit_ids.add(p["id"])

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, max(sheet0.height, rows_n * TILE_SIZE)), (0, 0, 0, 0))
    out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (slot_tid % cols) * TILE_SIZE, (slot_tid // cols) * TILE_SIZE
        out_sheet.paste(Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    all_own_tids = set(own_cells.values())
    pin_diffs = 0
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
    assert pin_diffs == 0, f"pin_diffs={pin_diffs} != 0"

    for key_name, default_val in (("passability", PASS), ("priority", "lower"), ("terrain", 0), ("tileMeta", None)):
        arr_list = list(ts[key_name])
        while len(arr_list) < count:
            arr_list.append(dict(default_val) if isinstance(default_val, dict) else default_val)
        ts[key_name] = arr_list

    for slot_tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][slot_tid] = pobj
        ts["priority"][slot_tid] = prio
        ts["terrain"][slot_tid] = 0
        ts["tileMeta"][slot_tid] = mobj

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count

    kept_kits = [k for k in ts.get("structureKits", []) if str(k.get("id", "")) not in new_kit_ids]
    ts["structureKits"] = kept_kits + new_kits

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sh_path.is_file():
        sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps({"version": 1, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    unique_n = len(mine)
    saving_pct = (1.0 - unique_n / max(1, raw_cells)) * 100.0
    print(
        f"[bake-4dir] pirate-isles: count {count0} -> {count} (+{count - count0} tiles), "
        f"kits +{len(new_kits)}, raw_cells={raw_cells}, unique={unique_n} (dedup -{saving_pct:.1f}%), "
        f"pin_diffs={pin_diffs}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
