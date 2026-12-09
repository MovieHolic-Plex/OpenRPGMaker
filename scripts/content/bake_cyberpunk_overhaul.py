#!/usr/bin/env python3
"""Strict Append-Only Cyberpunk Overhaul Baker & Aggressive Legacy Retirer.

Bakes into `cyberpunk_city` (`public/assets/cyberpunk-city/cyberpunk-city-chipset.png`,
`src/assets/cyberpunkCityTileset.json`, `src/assets/cyberpunkCitySheet.json`,
`src/assets/cyberpunkRoomSpec.json`):
  1. `cyberpunk-city-bgen-v2`: 30 modular 16px architectural parts (`cp-bgen-part-*`)
     + 8 Small/Medium assembled Cyberpunk street buildings (`cp-bgen-*`),
     tile-deduplicated across parts & compounds.
  2. `ogv2-remake/indoor`: 13 remaining Carbon Medium 1:1 indoor furniture remakes
     (`cp-ogv2-in-*`), completing 38/38 Cyberpunk indoor furniture in 100% Carbon Medium.
  3. `ogv2-remake/outdoor`: 24 Carbon Medium 1:1 outdoor prop remakes (`cp-ogv2-prop-*`)
     covering front-facing vehicles, night-market stalls, kiosks, holo-fountain, totems,
     streetlamps, mech turret, drone pad, dumpster, benches, tables, and crypto ATM.
  4. Aggressive `ai.supersededBy` retirement of ~148 messy/duplicate/boxy `cp-v1-*` kits
     (strict append-only — ZERO mutations to existing tiles `0..orig_count-1`).
  5. Owner-waive manifest `harness-data/object-gate/waivers/owner-cp-overhaul-2026-12-08.json`
     (`contexts: ["bundle", "shared"]`, honest `3/4 관문 미통과 — 오너 면제` reporting).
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

REPO_ROOT = Path(__file__).resolve().parents[2]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p in (BGEN_ROOT, OGV2_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from building_gen.assemble import load_and_assemble_kit  # noqa: E402
from building_gen.bake import PASS, SOLID, _compile_compound_kit  # noqa: E402
from building_gen.palette import TILE_SIZE, pixel_sha256  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

WAIVER_ID = "owner-cp-overhaul-2026-12-08"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "cyberpunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "cyberpunkCitySheet.json"
ROOM_SPEC_JSON = REPO_ROOT / "src" / "assets" / "cyberpunkRoomSpec.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "cyberpunk-city" / "cyberpunk-city-chipset.png"
BGEN_V2_KIT = REPO_ROOT / "tiledata" / "cyberpunk-city" / "bgen-v2" / "kit.json"
REMAKE_IN_DIR = REPO_ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "indoor"
REMAKE_OUT_DIR = REPO_ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "outdoor"
REMAKE_BAKED_JSON = REPO_ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "baked.json"
CP_PALETTE = REPO_ROOT / "tiledata" / "cyberpunk-city" / "cyberpunk-fable-night.json"
WAIVER_JSON = REPO_ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

# 1) All 42 boxy cp-v1-bld-01..42 -> 13 crisp modular cp-bgen-* buildings (8 S/M + 5 L/XL)
BLD_SUPERSEDE_MAP: dict[str, str] = {
    "cp-v1-bld-01": "cp-bgen-kowloon-ramen-block",
    "cp-v1-bld-02": "cp-bgen-ripperdoc-parlor",
    "cp-v1-bld-03": "cp-bgen-neon-konbini-24h",
    "cp-v1-bld-04": "cp-bgen-cyber-pawnshop",
    "cp-v1-bld-05": "cp-bgen-netrunner-cafe",
    "cp-v1-bld-06": "cp-bgen-drone-repair-garage",
    "cp-v1-bld-07": "cp-bgen-cyber-pawnshop",
    "cp-v1-bld-08": "cp-bgen-kowloon-ramen-block",
    "cp-v1-bld-09": "cp-bgen-synth-bd-bar",
    "cp-v1-bld-10": "cp-bgen-corp-medimart",
    "cp-v1-bld-11": "cp-bgen-kowloon-skybridge-hab",
    "cp-v1-bld-12": "cp-bgen-neon-konbini-24h",
    "cp-v1-bld-13": "cp-bgen-synth-bd-bar",
    "cp-v1-bld-14": "cp-bgen-kowloon-ramen-block",
    "cp-v1-bld-15": "cp-bgen-nightmarket-tech-arcade",
    "cp-v1-bld-16": "cp-bgen-syndicate-club-courtyard",
    "cp-v1-bld-17": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-18": "cp-bgen-trauma-ripperdoc-clinic",
    "cp-v1-bld-19": "cp-bgen-nightmarket-tech-arcade",
    "cp-v1-bld-20": "cp-bgen-trauma-ripperdoc-clinic",
    "cp-v1-bld-21": "cp-bgen-syndicate-club-courtyard",
    "cp-v1-bld-22": "cp-bgen-netrunner-cafe",
    "cp-v1-bld-23": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-24": "cp-bgen-trauma-ripperdoc-clinic",
    "cp-v1-bld-25": "cp-bgen-syndicate-club-courtyard",
    "cp-v1-bld-26": "cp-bgen-nightmarket-tech-arcade",
    "cp-v1-bld-27": "cp-bgen-trauma-ripperdoc-clinic",
    "cp-v1-bld-28": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-29": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-30": "cp-bgen-drone-repair-garage",
    "cp-v1-bld-31": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-32": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-33": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-34": "cp-bgen-nightmarket-tech-arcade",
    "cp-v1-bld-35": "cp-bgen-kowloon-skybridge-hab",
    "cp-v1-bld-36": "cp-bgen-syndicate-club-courtyard",
    "cp-v1-bld-37": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-38": "cp-bgen-corp-medimart",
    "cp-v1-bld-39": "cp-bgen-netrunner-cafe",
    "cp-v1-bld-40": "cp-bgen-corp-medimart",
    "cp-v1-bld-41": "cp-bgen-megacorp-arcology-spire",
    "cp-v1-bld-42": "cp-bgen-kowloon-skybridge-hab",
}

# 2) Exposed raw architectural fragments -> new modular cp-bgen-part-*
FRAG_SUPERSEDE_MAP: dict[str, str] = {
    "cp-v1-win-corp-ribbon": "cp-bgen-part-cp2_win_cyber_display",
    "cp-v1-win-kowloon-cage": "cp-bgen-part-cp2_win_cyber_display",
    "cp-v1-win-holo-roundel": "cp-bgen-part-cp2_win_ramen_store",
    "cp-v1-win-vent-casement": "cp-bgen-part-cp2_win_cyber_display",
    "cp-v1-bay-ripperdoc": "cp-bgen-part-cp2_win_ramen_store",
    "cp-v1-bay-ramen-bar": "cp-bgen-part-cp2_win_ramen_store",
    "cp-v1-bay-cyber-tech": "cp-bgen-part-cp2_win_ramen_store",
    "cp-v1-bay-konbini": "cp-bgen-part-cp2_win_ramen_store",
    "cp-ogv2-bay-ripperdoc": "cp-bgen-part-cp2_win_ramen_store",
    "cp-ogv2-bay-ramen-bar": "cp-bgen-part-cp2_win_ramen_store",
    "cp-ogv2-bay-cyber-tech": "cp-bgen-part-cp2_win_ramen_store",
    "cp-ogv2-bay-konbini": "cp-bgen-part-cp2_win_ramen_store",
    "cp-v1-door-corp-sliding": "cp-bgen-part-cp2_portal_megacorp_3w",
    "cp-v1-door-club-neon": "cp-bgen-part-cp2_canopy_neon_4w",
    "cp-v1-door-alley-shutter": "cp-bgen-part-cp2_arcade_garage_3w",
    "cp-v1-door-atrium-glass": "cp-bgen-part-cp2_portal_megacorp_3w",
    "cp-v1-sign-fascia-cyan": "cp-bgen-part-cp2_band_neon_m",
    "cp-v1-sign-fascia-pink": "cp-bgen-part-cp2_band_neon_m",
    "cp-v1-sign-blade-vertical": "cp-bgen-part-cp2_prop_blade_sign",
    "cp-v1-wall-ac-cluster": "cp-bgen-part-cp2_prop_ac_cables",
    "cp-v1-roof-hvac-chiller": "cp-bgen-part-cp2_roof_hvac_2w",
    "cp-v1-roof-water-tank": "cp-bgen-part-cp2_roof_penthouse_2w",
    "cp-v1-roof-holo-antenna": "cp-bgen-part-cp2_roof_penthouse_2w",
    "cp-v1-roof-billboard-frame": "cp-bgen-part-cp2_roof_billboard_3w",
}


def build_sheet_allocator(
    sheet_img: Image.Image,
    ts: dict[str, Any],
    pinned_slots: dict[str, int],
) -> tuple[Any, Any, dict[str, Any]]:
    """Strict append-only 16px tile allocator with pixel-hash dedup."""
    cols = int(ts["tilesPerRow"])
    orig_count = int(ts["count"])
    pass_arr: list[dict[str, bool]] = list(ts["passability"])
    prio_arr: list[str] = list(ts["priority"])
    terr_arr: list[int] = list(ts.get("terrain") or [])
    while len(terr_arr) < orig_count:
        terr_arr.append(0)
    meta_arr: list[Any] = list(ts.get("tileMeta") or [])
    while len(meta_arr) < orig_count:
        meta_arr.append(None)

    orig_rows = math.ceil(orig_count / cols)
    assert sheet_img.width == cols * TILE_SIZE
    assert sheet_img.height >= orig_rows * TILE_SIZE
    orig_full_rows = orig_count // cols
    orig_rem_cols = orig_count % cols
    orig_head_bytes = sheet_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes()
    orig_tail_bytes = (
        sheet_img.crop((0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)).tobytes()
        if orig_rem_cols > 0
        else b""
    )

    state: dict[str, Any] = {
        "count": orig_count,
        "new_tiles": [],
        "slot_map": dict(pinned_slots),
        "reused": 0,
        "appended": 0,
    }

    def _tile_bytes_at(tid: int) -> bytes:
        if tid < orig_count:
            cx = (tid % cols) * TILE_SIZE
            cy = (tid // cols) * TILE_SIZE
            return sheet_img.crop((cx, cy, cx + TILE_SIZE, cy + TILE_SIZE)).tobytes()
        for ntid, nim in state["new_tiles"]:
            if ntid == tid:
                return nim.tobytes()
        raise KeyError(f"Tile {tid} not found")

    def alloc_slot(
        slot_key: str,
        cell_img: Image.Image,
        pass_def: dict[str, bool],
        layer_str: str,
        meta_obj: dict[str, Any],
    ) -> int:
        cell_rgba = cell_img.convert("RGBA")
        cell_bytes = cell_rgba.tobytes()
        existing = state["slot_map"].get(slot_key)
        if existing is not None and 0 <= existing < state["count"]:
            if _tile_bytes_at(existing) == cell_bytes:
                state["reused"] += 1
                return existing
        tid = state["count"]
        state["count"] += 1
        state["new_tiles"].append((tid, cell_rgba))
        state["slot_map"][slot_key] = tid
        pass_arr.append(dict(pass_def))
        prio_arr.append(layer_str)
        terr_arr.append(0)
        meta_arr.append(meta_obj)
        state["appended"] += 1
        return tid

    def finalize() -> Image.Image:
        new_count = state["count"]
        new_rows = math.ceil(new_count / cols)
        out_img = Image.new("RGBA", (cols * TILE_SIZE, new_rows * TILE_SIZE), (0, 0, 0, 0))
        out_img.paste(sheet_img, (0, 0))
        for tid, nim in state["new_tiles"]:
            assert tid >= orig_count
            cx = (tid % cols) * TILE_SIZE
            cy = (tid // cols) * TILE_SIZE
            out_img.paste(nim, (cx, cy))
        after_head = out_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes()
        assert after_head == orig_head_bytes, "Existing tileset pixels (full rows) were mutated!"
        if orig_rem_cols > 0:
            after_tail = out_img.crop(
                (0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)
            ).tobytes()
            assert after_tail == orig_tail_bytes, "Existing tileset pixels (partial row) were mutated!"
        ts["count"] = new_count
        ts["passability"] = pass_arr
        ts["priority"] = prio_arr
        ts["terrain"] = terr_arr
        ts["tileMeta"] = meta_arr
        assert len(ts["passability"]) == new_count
        assert len(ts["priority"]) == new_count
        assert len(ts["terrain"]) == new_count
        assert len(ts["tileMeta"]) == new_count
        return out_img

    return alloc_slot, finalize, state


def compile_modular_part_kit(
    part_def: dict[str, Any],
    part_img: Image.Image,
    alloc_slot,
) -> tuple[dict[str, Any], list[int]]:
    pid = str(part_def["id"])
    kit_id = f"cp-bgen-part-{pid}"
    role = str(part_def.get("role", "prop_addon"))
    label = str(part_def.get("name") or part_def.get("label") or pid)
    im = part_img.convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    is_stair = role == "terrace_stair"
    is_addon = role in ("prop_addon", "dormer_34", "chimney_topdown")

    base_tags = list(dict.fromkeys([
        "cp",
        "cyberpunk",
        "building-gen",
        "modular-part",
        f"part-role:{role}",
        role,
    ]))

    krows: list[dict[str, list[int]]] = []
    used_tids: list[int] = []
    has_lo = False
    has_up = False
    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())
            is_pass = is_stair
            put_lower = fully_opaque and not is_addon
            layer_str = "lower" if put_lower else "upper"
            meta_obj: dict[str, Any] = {
                "label": f"{label} ({rx + 1},{ry + 1})",
                "description": f"사이버펑크 조립형 건축 부품({role}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*base_tags, label],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"
            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"cp:bgen:cell:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    kit_obj: dict[str, Any] = {
        "id": kit_id,
        "kind": "section",
        "name": f"사이버펑크 모듈 부품 · {label}",
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"사이버펑크 조립형 건축 부품({role}, {w}x{h}) — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "조립형 네온 건물 외벽·지붕·개구부·부속 조합용 16px 격자 부품.",
            "tags": base_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["사이버펑크", "네온 메가코프"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }
    return kit_obj, used_tids


def compile_indoor_remake(
    slug: str,
    png_path: Path,
    legacy_spec: dict[str, Any],
    legacy_kit: dict[str, Any],
    alloc_slot,
) -> tuple[dict[str, Any], dict[str, Any], list[int]]:
    legacy_id = f"cp-v1-in-{slug}"
    new_id = f"cp-ogv2-in-{slug}"
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    assert w == int(legacy_kit["width"]), (
        f"{new_id}: width {w} != legacy {legacy_kit['width']}"
    )

    kind = str(legacy_spec.get("kind", "floor"))
    up_px = int(legacy_spec.get("up", 16))
    up_rows = round(up_px / 16)
    ko = str(legacy_spec.get("ko") or legacy_kit.get("name") or slug)
    is_flat = kind == "flat"
    orig_tags = [str(t) for t in (legacy_spec.get("tags") or [])]
    kit_tags = list(dict.fromkeys([
        "cp",
        "cyberpunk",
        "indoor",
        "object-gen-v2",
        "remake",
        *orig_tags,
        str(legacy_spec.get("category") or "cp-indoor"),
    ]))

    legacy_layer_by_grid: dict[tuple[int, int], int] = {}
    for cell_entry in legacy_spec.get("cells") or []:
        dx, dy, _tid, lcode = int(cell_entry[0]), int(cell_entry[1]), int(cell_entry[2]), int(cell_entry[3])
        gx = dx
        gy = dy + up_rows
        if 0 <= gx < w and 0 <= gy < h:
            legacy_layer_by_grid[(gx, gy)] = lcode

    krows: list[dict[str, list[int]]] = []
    spec_cells: list[list[int]] = []
    used_tids: list[int] = []
    has_lo = False
    has_up = False

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        dy = ry - up_rows
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            default_lcode = 1 if is_flat else (3 if dy < 0 else 2)
            lcode = legacy_layer_by_grid.get((rx, ry), default_lcode)
            is_pass = is_flat or lcode in (0, 1, 3)
            put_lower = is_flat and bool((arr[:, :, 3] == 255).all())
            layer_str = "lower" if put_lower else "upper"

            meta_obj: dict[str, Any] = {
                "label": f"{ko} ({rx + 1},{ry + 1})",
                "description": f"{ko} (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*kit_tags, ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"cp:ogv2in:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
            spec_cells.append([rx, dy, tid, lcode])
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    kit_obj: dict[str, Any] = {
        "id": new_id,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{ko} — 사이버펑크 실내 기물 리메이크 (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(legacy_spec.get("place") or "실내 바닥/벽면 배치."),
            "tags": kit_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["사이버펑크", "네온 메가코프"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }

    spec_obj: dict[str, Any] = {
        "ko": ko,
        "w": int(legacy_spec.get("w", w)),
        "h": int(legacy_spec.get("h", max(1, h - up_rows))),
        "up": up_px,
        "kind": kind,
        "surface": bool(legacy_spec.get("surface", False)),
        "use": list(legacy_spec.get("use") or ["view"]),
        "desc": f"{ko} — object-gen-v2 사이버펑크 실내 기물 (대체: {legacy_id}).",
        "tags": list(dict.fromkeys([*orig_tags, "cyberpunk", "ogv2"])),
        "place": str(legacy_spec.get("place") or "실내 배치."),
        "category": str(legacy_spec.get("category") or "cp-indoor"),
        "category_ko": str(legacy_spec.get("category_ko") or "사이버펑크 실내 기물"),
        "cells": spec_cells,
    }
    return kit_obj, spec_obj, used_tids


def compile_outdoor_prop_remake(
    slug: str,
    png_path: Path,
    legacy_kit: dict[str, Any],
    ts: dict[str, Any],
    alloc_slot,
) -> tuple[dict[str, Any], list[int]]:
    legacy_id = f"cp-v1-prop-{slug}"
    new_id = f"cp-ogv2-prop-{slug}"
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    assert w == int(legacy_kit["width"]), (
        f"{new_id}: width {w} != legacy {legacy_kit['width']}"
    )

    old_ai = legacy_kit.get("ai") or {}
    name = str(legacy_kit.get("name") or slug)
    orig_tags = [str(t) for t in (old_ai.get("tags") or [])]
    kit_tags = list(dict.fromkeys(["cp", "cyberpunk", "object-gen-v2", "remake", *orig_tags]))

    # Mirror legacy cell passability (overhang rows passable, footprint rows solid)
    krows: list[dict[str, list[int]]] = []
    used_tids: list[int] = []
    has_lo = False
    has_up = False
    old_pass = ts["passability"]

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        old_row = legacy_kit["rows"][ry] if ry < len(legacy_kit["rows"]) else {}
        old_lo = old_row.get("tiles") or []
        old_up = old_row.get("upperTiles") or []
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            old_tid = old_lo[rx] if (rx < len(old_lo) and old_lo[rx] >= 0) else (old_up[rx] if (rx < len(old_up) and old_up[rx] >= 0) else -1)
            if old_tid >= 0 and old_tid < len(old_pass):
                is_pass = bool(old_pass[old_tid].get("up", False))
            else:
                is_pass = (ry == 0 and h >= 2)
            # Transparent cells ALWAYS upper
            layer_str = "upper"
            meta_obj: dict[str, Any] = {
                "label": f"{name} ({rx + 1},{ry + 1})",
                "description": f"{name} (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": str(old_ai.get("role") or "prop"),
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "layerBacking": "none",
                "tags": [*kit_tags, name],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"cp:ogv2out:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            used_tids.append(tid)
            ups[rx] = tid
            has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    kit_obj: dict[str, Any] = {
        "id": new_id,
        "kind": "section",
        "name": name,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{name} — 사이버펑크 야외 기물 리메이크 (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(old_ai.get("placementRules") or "보도·광장·차도 위에 배치한다."),
            "tags": kit_tags,
            "role": str(old_ai.get("role") or "prop"),
            "repeatability": str(old_ai.get("repeatability") or "fixed"),
            "layerHome": "upper" if not has_lo else "perCell",
            "themes": ["사이버펑크", "네온 메가코프"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }
    return kit_obj, used_tids


def upsert_kit(kits: list[dict[str, Any]], new_kit: dict[str, Any]) -> None:
    for idx, k in enumerate(kits):
        if k["id"] == new_kit["id"]:
            kits[idx] = new_kit
            return
    kits.append(new_kit)


def main() -> int:
    ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    sheet_doc = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    room_spec = json.loads(ROOM_SPEC_JSON.read_text(encoding="utf-8"))
    sheet_img = Image.open(CHIPSET_PNG).convert("RGBA")

    pinned: dict[str, int] = {}
    if REMAKE_BAKED_JSON.is_file():
        prev = json.loads(REMAKE_BAKED_JSON.read_text(encoding="utf-8"))
        pinned.update({str(k): int(v) for k, v in (prev.get("slotMap") or {}).items()})

    alloc_slot, finalize, state = build_sheet_allocator(sheet_img, ts, pinned)
    orig_count = int(ts["count"])
    kits: list[dict[str, Any]] = list(ts["structureKits"])
    kit_by_id = {k["id"]: k for k in kits}

    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()

    def record_waiver(im: Image.Image, kind: str, label: str) -> None:
        psha = pixel_sha256(im)
        if psha not in seen_sha:
            seen_sha.add(psha)
            waiver_items.append({
                "pixelSha256": psha,
                "kind": kind,
                "label": label,
                "width": im.width,
                "height": im.height,
            })

    # 1. Verify & bake cyberpunk-city-bgen-v2 (30 modular parts + 8 S/M compounds)
    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(BGEN_V2_KIT, write_assembled=False)
    if errors:
        raise RuntimeError("cp bgen-v2 verification failed:\n" + "\n".join(errors))
    for w in warnings:
        print(f"[WARN cp-bgen-v2] {w}")

    baked_parts = 0
    for pdef in spec["parts"]:
        pid = str(pdef["id"])
        pim = part_images[pid]
        pkit, _ = compile_modular_part_kit(pdef, pim, alloc_slot)
        upsert_kit(kits, pkit)
        record_waiver(pim, "prop", f"cyberpunk_city/{pkit['id']}")
        baked_parts += 1

    baked_compounds = 0
    for comp in compounds:
        ckit, _ = _compile_compound_kit(
            comp,
            "cp",
            ["사이버펑크", "네온 메가코프"],
            WAIVER_ID,
            alloc_slot,
        )
        upsert_kit(kits, ckit)
        record_waiver(comp.image, "structure", f"cyberpunk_city/{comp.id}")
        baked_compounds += 1

    # 2. Verify & bake 13 remaining cp-ogv2-in-* indoor remakes
    allowed_rgb = load_palette(CP_PALETTE)
    baked_indoor = 0
    for png_path in sorted(REMAKE_IN_DIR.glob("cp-ogv2-in-*.png")):
        slug = png_path.stem.removeprefix("cp-ogv2-in-")
        legacy_id = f"cp-v1-in-{slug}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        assert legacy_id in kit_by_id, f"Missing legacy kit {legacy_id}"
        assert legacy_id in room_spec["objects"], f"Missing {legacy_id} in cyberpunkRoomSpec.json"
        new_kit, new_spec, _ = compile_indoor_remake(
            slug,
            png_path,
            room_spec["objects"][legacy_id],
            kit_by_id[legacy_id],
            alloc_slot,
        )
        upsert_kit(kits, new_kit)
        room_spec["objects"][new_kit["id"]] = new_spec
        record_waiver(Image.open(png_path).convert("RGBA"), "prop", f"cyberpunk_city/{new_kit['id']}")
        baked_indoor += 1

    # 3. Verify & bake 24 cp-ogv2-prop-* outdoor remakes
    baked_outdoor = 0
    for png_path in sorted(REMAKE_OUT_DIR.glob("cp-ogv2-prop-*.png")):
        slug = png_path.stem.removeprefix("cp-ogv2-prop-")
        legacy_id = f"cp-v1-prop-{slug}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        assert legacy_id in kit_by_id, f"Missing legacy prop kit {legacy_id}"
        new_kit, _ = compile_outdoor_prop_remake(slug, png_path, kit_by_id[legacy_id], ts, alloc_slot)
        upsert_kit(kits, new_kit)
        record_waiver(Image.open(png_path).convert("RGBA"), "prop", f"cyberpunk_city/{new_kit['id']}")
        baked_outdoor += 1

    # 4. Aggressive Retirement (`ai.supersededBy`) across all 4 legacy categories
    all_ids_now = {k["id"] for k in kits}
    full_retire_map: dict[str, str] = {}
    full_retire_map.update(BLD_SUPERSEDE_MAP)
    full_retire_map.update(FRAG_SUPERSEDE_MAP)

    # All 38 cp-v1-in-* -> exact cp-ogv2-in-*
    for k in kits:
        kid = k["id"]
        if kid.startswith("cp-v1-in-"):
            target = "cp-ogv2-in-" + kid.removeprefix("cp-v1-in-")
            assert target in all_ids_now, f"Missing indoor replacement {target} for {kid}"
            full_retire_map[kid] = target
        elif kid.startswith("cp-v1-prop-"):
            target = "cp-ogv2-prop-" + kid.removeprefix("cp-v1-prop-")
            if target in all_ids_now:
                full_retire_map[kid] = target

    for old_id, new_id in full_retire_map.items():
        assert new_id in all_ids_now, f"Retirement target {new_id} (for {old_id}) not found!"
        assert new_id not in full_retire_map, f"Chained retirement target {new_id} (for {old_id})!"

    retired_newly = 0
    retired_total = 0
    for k in kits:
        kid = k["id"]
        if kid in full_retire_map:
            ai = k.setdefault("ai", {})
            if not ai.get("supersededBy"):
                retired_newly += 1
            ai["supersededBy"] = full_retire_map[kid]
        if (k.get("ai") or {}).get("supersededBy"):
            retired_total += 1

    # 5. Finalize & write sheet, JSONs, waiver
    out_img = finalize()
    ts["structureKits"] = kits
    out_img.save(CHIPSET_PNG, format="PNG", optimize=True)

    sheet_doc["count"] = ts["count"]
    sheet_doc["tilesPerRow"] = int(ts["tilesPerRow"])

    TILESET_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SHEET_JSON.write_text(json.dumps(sheet_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ROOM_SPEC_JSON.write_text(json.dumps(room_spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    WAIVER_JSON.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_JSON.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "waiverId": WAIVER_ID,
                "issuedAt": "2026-12-08T14:35:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit Cyberpunk overhaul approval 2026-12-08)",
                "note": (
                    "오너 명시 지시(2026-12-08: '그래 사이버펑크 감사 개편으로 넘어가자'). "
                    "cyberpunk_city building-gen S/M 8종 + 모듈러 부품 30종 + object-gen-v2 실내 13종·야외 24종 번들 굽기. "
                    "3/4 관문 미통과 — 오너 면제 (bundle·shared 전용, store 출구 불가)."
                ),
                "contexts": ["bundle", "shared"],
                "items": waiver_items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    REMAKE_BAKED_JSON.parent.mkdir(parents=True, exist_ok=True)
    REMAKE_BAKED_JSON.write_text(
        json.dumps(
            {
                "waiverId": WAIVER_ID,
                "origCount": orig_count,
                "newCount": ts["count"],
                "appendedTiles": state["appended"],
                "reusedTiles": state["reused"],
                "bakedParts": baked_parts,
                "bakedCompounds": baked_compounds,
                "bakedIndoorRemakes": baked_indoor,
                "bakedOutdoorRemakes": baked_outdoor,
                "retiredNewly": retired_newly,
                "retiredTotal": retired_total,
                "activeTotal": len(kits) - retired_total,
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Cyberpunk overhaul baked! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"new kits: {baked_parts} modular parts + {baked_compounds} S/M bgen buildings + "
        f"{baked_indoor} indoor remakes + {baked_outdoor} outdoor remakes | "
        f"kits: {len(kits)} total, {retired_total} superseded (+{retired_newly} newly retired), "
        f"{len(kits) - retired_total} active clean kits"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
