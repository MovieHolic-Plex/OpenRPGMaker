#!/usr/bin/env python3
"""Unified Strategy A Part 1 (Floor-180) object-gen-v2 Pack, 47-Blob Autotile, Owner-Waive & Bundle Baker.

Upgrades all 7 existing non-locked worlds to >= 180 structureKits AND >= 4 halo-free 47-blob autotiles:
  1. desert_east     (257 + 12 = 269 kits, 0 + 4 = 4 autotiles)
  2. sengoku_edo     (147 + 36 = 183 kits, 0 + 4 = 4 autotiles)
  3. wasteland_ruins (127 + 56 = 183 kits, 1 + 3 = 4 autotiles)
  4. murim_wuxia     (117 + 66 = 183 kits, 0 + 4 = 4 autotiles)
  5. snow_north      (109 + 74 = 183 kits, 6 + 0 = 6 autotiles)
  6. prehistoric     ( 99 + 84 = 183 kits, 0 + 4 = 4 autotiles)
  7. sky_island      ( 96 + 87 = 183 kits, 0 + 4 = 4 autotiles)
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

T = 16
COLS = 48
WAIVER_ID = "owner-ogv2-floor180-p1-2026-12-01"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

OG_KIND_MAP = {
    "terrain": "terrain",
    "building": "structure",
    "structure": "structure",
    "vehicle": "structure",
    "prop": "front_prop",
    "tall_furniture": "tall_furniture",
    "low_furniture": "low_furniture",
    "wall_mounted": "wall_mounted",
    "organic": "organic",
    "container": "container",
}


def build_47_blob_masks() -> tuple[list[int], dict[str, int]]:
    canonical: list[int] = []
    mask_to_shape: dict[str, int] = {}
    seen: dict[int, int] = {}
    for m in range(256):
        n = bool(m & 1)
        e = bool(m & 4)
        s = bool(m & 16)
        w = bool(m & 64)
        ne = (m & 2) if (n and e) else 0
        se = (m & 8) if (s and e) else 0
        sw = (m & 32) if (s and w) else 0
        nw = (m & 128) if (n and w) else 0
        eff = (1 if n else 0) | ne | (4 if e else 0) | se | (16 if s else 0) | sw | (64 if w else 0) | nw
        if eff not in seen:
            seen[eff] = len(canonical)
            canonical.append(eff)
        mask_to_shape[str(m)] = seen[eff]
    assert len(canonical) == 47
    return canonical, mask_to_shape


def render_47_autotile_sheet(
    inside_4x4: Image.Image,
    outside_4x4: Image.Image,
    canonical_47: list[int],
    curb_rgb: tuple[int, int, int] | None = None,
) -> Image.Image:
    in_arr = np.asarray(inside_4x4.convert("RGBA"))
    out_arr = np.asarray(outside_4x4.convert("RGBA"))
    sheet = Image.new("RGBA", (12 * T, 4 * T), (0, 0, 0, 0))

    for s_idx, eff in enumerate(canonical_47):
        n = bool(eff & 1)
        ne = bool(eff & 2)
        e = bool(eff & 4)
        se = bool(eff & 8)
        s = bool(eff & 16)
        sw = bool(eff & 32)
        w = bool(eff & 64)
        nw = bool(eff & 128)

        cell = np.zeros((T, T, 4), dtype=np.uint8)
        bx = (s_idx % 4) * T
        by = ((s_idx // 4) % 4) * T
        for py in range(T):
            for px in range(T):
                in_flag = True
                border_flag = False
                if not n and py < 3:
                    in_flag = False
                elif not n and py == 3:
                    border_flag = True
                if not s and py >= 13:
                    in_flag = False
                elif not s and py == 12:
                    border_flag = True
                if not w and px < 3:
                    in_flag = False
                elif not w and px == 3:
                    border_flag = True
                if not e and px >= 13:
                    in_flag = False
                elif not e and px == 12:
                    border_flag = True

                if not n and not w and (px + py < 5):
                    in_flag = False
                elif not n and not w and (px + py == 5):
                    border_flag = True
                if not n and not e and ((15 - px) + py < 5):
                    in_flag = False
                elif not n and not e and ((15 - px) + py == 5):
                    border_flag = True
                if not s and not w and (px + (15 - py) < 5):
                    in_flag = False
                elif not s and not w and (px + (15 - py) == 5):
                    border_flag = True
                if not s and not e and ((15 - px) + (15 - py) < 5):
                    in_flag = False
                elif not s and not e and ((15 - px) + (15 - py) == 5):
                    border_flag = True

                if n and w and not nw and px < 3 and py < 3:
                    in_flag = False
                elif n and w and not nw and ((px == 3 and py <= 3) or (py == 3 and px <= 3)):
                    border_flag = True
                if n and e and not ne and px >= 13 and py < 3:
                    in_flag = False
                elif n and e and not ne and ((px == 12 and py <= 3) or (py == 3 and px >= 12)):
                    border_flag = True
                if s and w and not sw and px < 3 and py >= 13:
                    in_flag = False
                elif s and w and not sw and ((px == 3 and py >= 12) or (py == 12 and px <= 3)):
                    border_flag = True
                if s and e and not se and px >= 13 and py >= 13:
                    in_flag = False
                elif s and e and not se and ((px == 12 and py >= 12) or (py == 12 and px >= 12)):
                    border_flag = True

                if not in_flag:
                    cell[py, px] = out_arr[py, px]
                elif border_flag and curb_rgb is not None:
                    cell[py, px] = (curb_rgb[0], curb_rgb[1], curb_rgb[2], 255)
                else:
                    cell[py, px] = in_arr[by + py, bx + px]

        cx, cy = s_idx % 12, s_idx // 12
        sheet.paste(Image.fromarray(cell, "RGBA"), (cx * T, cy * T))
    return sheet


def load_theme_f180_items(theme_slug: str) -> list[dict]:
    base = ROOT / "tiledata" / theme_slug / "ogv2-f180p1"
    pieces_dir = base / "pieces"
    merged: list[dict] = []
    seen: set[str] = set()
    for mp in sorted(base.glob("meta_a*.json")):
        wid = mp.stem.replace("meta_", "")
        script_candidates = list(HERE.glob(f"{wid}_*.py"))
        gen_rel = str(script_candidates[0].relative_to(ROOT)) if script_candidates else f"scripts/content/ogv2-floor180-p1/{wid}.py"
        for entry in json.loads(mp.read_text(encoding="utf-8")):
            pid = entry["id"]
            if pid in seen:
                continue
            seen.add(pid)
            png = pieces_dir / f"{pid}.png"
            assert png.is_file(), f"Missing {png}"
            entry = dict(entry)
            entry["_png"] = png
            entry["_gen"] = gen_rel
            merged.append(entry)
    return merged


def compile_ogv2_pack(theme_slug: str, title: str, items: list[dict]) -> dict:
    base = ROOT / "tiledata" / theme_slug / "ogv2-f180p1"
    pack_id = f"{theme_slug}-ogv2-f180p1"
    spec_items = []
    for it in items:
        w, h = int(it["w"]), int(it["h"])
        is_ground = it.get("place") == "ground"
        is_blocked = it.get("passage") == "blocked"
        hang = bool(it.get("hang"))
        if is_ground and not is_blocked:
            place = "ground"
            block = []
        elif is_ground and is_blocked:
            place = "ground"
            block = [[x, y] for y in range(h) for x in range(w)]
        elif hang:
            place = None
            block = []
        else:
            place = None
            block = [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]
        d: dict = {
            "id": it["id"],
            "name": it["name"],
            "type": it["type"],
            "w": w,
            "h": h,
            "tags": it.get("tags", [theme_slug]),
            "words": [it["name"], it["id"]],
            "description": it["description"],
            "block": block,
        }
        if place:
            d["place"] = place
        if is_blocked:
            d["passage"] = "blocked"
        spec_items.append(d)

    spec_doc = {
        "packId": pack_id,
        "title": title,
        "summary": f"Carbon Medium 1-Pass 3/4 {theme_slug} Floor-180 Part 1 expansion ({len(spec_items)} sprites)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": spec_items,
    }
    spec_path = base / "spec.json"
    spec_path.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    env = {**os.environ, "PYTHONPATH": str(ROOT / "harness" / "object-gen-v2")}
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "sheet", str(base / "pieces"), "--out", str(base / "qa")],
        cwd=ROOT,
        env=env,
        check=True,
    )
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "pack", str(spec_path), "--out", str(base / "dist-pack")],
        cwd=ROOT,
        env=env,
        check=True,
    )

    manifest = json.loads((base / "dist-pack" / "manifest.json").read_text(encoding="utf-8"))
    blobs = list((base / "dist-pack" / "blobs").glob("*"))
    sheet_blob = blobs[0].name if blobs else ""
    ledger_items = []
    for it in items:
        p_path: Path = it["_png"]
        im = Image.open(p_path).convert("RGBA")
        ledger_items.append({
            "id": it["id"],
            "png": str(p_path.relative_to(ROOT)),
            "width": im.width,
            "height": im.height,
            "pixelSha256": OG.pixel_sha256(im),
            "fileSha256": hashlib.sha256(p_path.read_bytes()).hexdigest(),
            "generatorScript": it["_gen"],
            "promptBrief": it["description"],
            "packRef": {
                "tilesetId": f"ts_{pack_id}",
                "assetId": f"tex_{pack_id}",
                "sheetBlob": sheet_blob,
                "kitId": it["id"],
            },
        })
    _ = manifest
    return {
        "seed": {
            "id": pack_id,
            "spec": str(spec_path.relative_to(ROOT)),
            "piecesDir": str((base / "pieces").relative_to(ROOT)),
            "packDir": str((base / "dist-pack").relative_to(ROOT)),
            "count": len(items),
        },
        "ledger": {
            "id": pack_id,
            "spec": str(spec_path.relative_to(ROOT)),
            "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
            "model": "gemini-4-carbon (thought_level: medium)",
            "count": len(items),
            "items": ledger_items,
        },
    }


def is_lower_wall_like(pid: str, item_type: str) -> bool:
    if item_type == "building":
        return True
    tokens = ("-wall", "-fence", "-gate", "-balustrade", "-palisade", "-barrier", "-bridge", "-torii", "-colonnade", "-corridor", "-gangway")
    return any(tok in pid for tok in tokens)


def build_kit_and_slots(
    it: dict,
    prefix_tag: str,
    theme_ko: str,
    alloc_slot,
) -> tuple[dict, list[int], str]:
    pid = it["id"]
    ko = it["name"]
    desc = it["description"]
    w, h = int(it["w"]), int(it["h"])
    itype = it["type"]
    is_ground = it.get("place") == "ground"
    is_blocked = it.get("passage") == "blocked"
    hang = bool(it.get("hang"))
    im = Image.open(it["_png"]).convert("RGBA")
    assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"

    if is_ground:
        gtids: list[int] = []
        krows = []
        for ry in range(h):
            los = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                tid = alloc_slot(
                    f"{prefix_tag}:f18ter:{pid}:{ry}_{rx}",
                    cell,
                    SOLID if is_blocked else PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx + 1},{ry + 1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "water" if is_blocked else "terrain",
                        "passage": "solid" if is_blocked else "passable",
                        "defaultLayer": "lower",
                        "tags": [prefix_tag, "바닥", *it.get("tags", []), ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                gtids.append(tid)
                los.append(tid)
            krows.append({"tiles": los, "upperTiles": [-1] * w})

        kit_obj = {
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "바탕 지형(lower)으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
                "tags": [prefix_tag, "object-gen-v2", "바닥", *it.get("tags", [])],
                "role": "water" if is_blocked else "terrain",
                "repeatability": "repeat",
                "layerHome": "lower",
                "themes": [theme_ko],
                "origin": "ai",
                "confidence": "high",
            },
        }
        return kit_obj, gtids, "ground"

    split_lower = is_lower_wall_like(pid, itype)
    is_bridge = "bridge" in pid or "gangway" in pid
    is_arch_gate = any(
        x in pid
        for x in (
            "horn-arch-gate",
            "mammoth-rib-gate",
            "golden-wing-gate",
            "moon-gate-arch",
            "rad-checkpoint-gate",
            "vermilion-torii",
            "trilithon",
            "whalebone-rib-arch",
            "crimson-silk-arch",
        )
    )
    used_tids: list[int] = []
    has_lo = False
    has_up = False
    krows = []

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())

            if hang:
                is_pass = True
            elif is_bridge:
                if w >= h:
                    is_pass = 0 < ry < h - 1 if h >= 3 else True
                else:
                    is_pass = 0 < rx < w - 1 if w >= 3 else True
            elif is_arch_gate and ry >= h - 2 and (w // 2 - 1 <= rx <= w // 2):
                is_pass = True
            elif itype == "building":
                is_pass = ry == 0 and not fully_opaque
            else:
                is_pass = ry == 0 and h >= 2 and not fully_opaque

            put_lower = split_lower and fully_opaque and not hang
            layer_str = "lower" if put_lower else "upper"
            role_str = "building" if itype == "building" else ("wall" if "-wall" in pid else "prop")
            meta_obj: dict = {
                "label": f"{ko} ({rx + 1},{ry + 1})",
                "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": role_str,
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [prefix_tag, *it.get("tags", []), ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            tid = alloc_slot(
                f"{prefix_tag}:f18kit:{pid}:{rx},{ry}",
                cell,
                PASS if is_pass else SOLID,
                layer_str,
                meta_obj,
            )
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    role_kit = "building" if itype == "building" else "prop"
    kit_obj = {
        "id": pid,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": (
                "건물은 남향 출입구 바로 아래 접근칸을 길로 연결한다."
                if itype == "building"
                else ("벽면 위층에 찍는다." if hang else "바닥 위에 키트 단위로 배치한다.")
            ),
            "tags": [prefix_tag, "object-gen-v2", *it.get("tags", [])],
            "role": role_kit,
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": [theme_ko],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 0 if hang else h - 1},
        },
    }
    if itype == "building":
        dw = 2 if w >= 6 else 1
        ddx = (w - dw) // 2
        kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": h - 1, "w": dw, "h": 1, "note": "출입구"}]
        kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]

    return kit_obj, used_tids, ("mixed" if (has_lo and has_up) else ("lower" if has_lo else "upper"))


def bake_append_bundle_with_autotiles(
    bundle_id: str,
    stem: str,
    slug: str,
    png_rel: str,
    prefix_tag: str,
    theme_ko: str,
    items: list[dict],
    autotile_specs: list[tuple[str, str, str, str, tuple[int, int, int] | None]],
    canonical_47: list[int],
    mask_to_shape: dict[str, int],
) -> dict:
    png_path = ROOT / png_rel
    ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
    sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"
    pins_path = ROOT / "tiledata" / slug / "ogv2-f180p1" / "pins-append.json"

    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    assert cols == COLS
    count0 = int(ts["count"])

    own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {"version": 1, "cells": {}}
    existing_kit_ids = {k.get("id") for k in ts.get("structureKits", [])}
    f18_ids = {it["id"] for it in items}
    if not (existing_kit_ids & f18_ids):
        own = {"version": 1, "cells": {}, "baseCount": count0}
    base_count = int(own.get("baseCount", count0))
    count = max([base_count] + [v + 1 for v in own["cells"].values()])

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, pobj: dict, prio: str, mobj: dict) -> int:
        nonlocal count
        if pkey in own["cells"]:
            tid = own["cells"][pkey]
        else:
            tid = count
            own["cells"][pkey] = tid
            count += 1
        mine[tid] = (cell_im, pobj, prio, mobj)
        return tid

    new_kits: list[dict] = []
    new_groups: list[dict] = []
    new_autotiles: list[dict] = []
    mixed_tids: list[int] = []
    upper_tids: list[int] = []
    terrain_tids_by_id: dict[str, list[int]] = {}

    grounds = [it for it in items if it.get("place") == "ground"]
    others = [it for it in items if it.get("place") != "ground"]

    for it in grounds + others:
        im_chk = Image.open(it["_png"]).convert("RGBA")
        ex_w = OG.read_owner_waiver(OG.pixel_sha256(im_chk))
        gk = ex_w["item"]["kind"] if ex_w else OG_KIND_MAP.get(it["type"], "structure")
        why = OG.refusal(im_chk, kind=gk, context="bundle")
        assert why is None, f"ObjectGate refused {bundle_id}/{it['id']}: {why}"

        kit_obj, tids, lmode = build_kit_and_slots(it, prefix_tag, theme_ko, alloc_slot)
        new_kits.append(kit_obj)
        if lmode == "ground":
            terrain_tids_by_id[it["id"]] = tids
            is_blk = it.get("passage") == "blocked"
            new_groups.append({
                "id": f"{prefix_tag}:{it['id']}",
                "name": it["name"],
                "role": "water" if is_blk else "terrain",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": tids,
                "description": f"{it['name']} (4×4 심리스 지형).",
                "placementRules": "바탕 지형(lower)으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
                "source": "bundled-default",
                "confidence": "high",
            })
        elif lmode in ("mixed", "lower"):
            mixed_tids.extend(tids)
        else:
            upper_tids.extend(tids)

    at_dir = ROOT / "tiledata" / slug / "ogv2-f180p1" / "autotiles"
    for at_id, at_ko, inside_id, _outside_id, _curb_rgb in autotile_specs:
        at_sheet = at_dir / f"{at_id}.png"
        at_im = Image.open(at_sheet).convert("RGBA")
        why = OG.refusal(at_im, kind="terrain", context="bundle")
        assert why is None, f"ObjectGate refused autotile {at_id}: {why}"
        is_blk = any(g["id"] == inside_id and g.get("passage") == "blocked" for g in grounds)
        shape_tids: list[int] = []
        for s_idx in range(47):
            cx, cy = s_idx % 12, s_idx // 12
            cell = at_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
            slot = alloc_slot(
                f"{prefix_tag}:f18at:{at_id}:s{s_idx:02d}",
                cell,
                SOLID if is_blk else PASS,
                "lower",
                {
                    "label": f"{at_ko} (모양 {s_idx})",
                    "description": f"{at_ko} 8방 블롭 오토타일 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "water" if is_blk else "terrain",
                    "passage": "solid" if is_blk else "passable",
                    "defaultLayer": "lower",
                    "tags": [prefix_tag, "오토타일", "길", "지형", at_ko],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            shape_tids.append(slot)
        inside_bodies = terrain_tids_by_id[inside_id]
        members = sorted(set(shape_tids) | set(inside_bodies))
        new_autotiles.append({
            "id": at_id,
            "name": at_ko,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": {str(m): shape_tids[mask_to_shape[str(m)]] for m in range(256)},
            "interiorVariants": [inside_bodies],
            "layer": "lower",
            "edgeConnects": True,
        })
        new_groups.append({
            "id": f"{prefix_tag}:{at_id}",
            "name": at_ko,
            "role": "water" if is_blk else "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": f"{at_ko} 47-모양 블롭 오토타일 + 4×4 심리스 속변형.",
            "placementRules": "덩이로 칠하면 8방 가장자리가 자동 성형되며 속칸은 4×4 위상으로 이어진다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    if mixed_tids:
        new_groups.append({
            "id": f"{prefix_tag}:f18-buildings-walls",
            "name": f"{theme_ko} Floor-180 Carbon 건물·성벽 묶음",
            "role": "building",
            "defaultLayer": "mixed",
            "layerHome": "perCell",
            "tileIds": sorted(set(mixed_tids)),
            "description": f"{theme_ko} Carbon Medium 3/4 건물·성벽 칸 모음(불투명 벽체 lower, 처마·윤곽 upper).",
            "placementRules": "조립 키트 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if upper_tids:
        new_groups.append({
            "id": f"{prefix_tag}:f18-props-interiors",
            "name": f"{theme_ko} Floor-180 Carbon 기물·실내 묶음",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(upper_tids)),
            "description": f"{theme_ko} Carbon Medium 3/4 야외 소품·탈것·실내 가구 칸 모음.",
            "placementRules": "조립 키트 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_r) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][tid] = pobj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    ts["count"] = count
    new_kit_ids = {k["id"] for k in new_kits}
    new_grp_ids = {g["id"] for g in new_groups}
    new_at_ids = {a["id"] for a in new_autotiles}
    ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in new_kit_ids] + new_kits
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") not in new_grp_ids] + new_groups
    ts["autotileGroups"] = [a for a in ts.get("autotileGroups", []) if a.get("id") not in new_at_ids] + new_autotiles

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "base": base_count,
        "count": count,
        "total_kits": len(ts["structureKits"]),
        "added_kits": len(new_kits),
        "total_autotiles": len(ts["autotileGroups"]),
    }


def main() -> None:
    canonical_47, mask_to_shape = build_47_blob_masks()

    worlds = [
        (
            "desert_east",
            "desertEast",
            "desert-east",
            "public/assets/desert-east/desert-east-chipset.png",
            "de",
            "사막·동양풍",
            "사막·오아시스 Floor-180 오토타일 & 대상관 스토어 팩",
            [
                ("de-at-oasis-water", "오아시스 에메랄드 수면 오토타일 (사막 모래 위)", "de-f18-ter-oasis-water", "de-f18-ter-dune-sand", (180, 154, 104)),
                ("de-at-palm-turf", "오아시스 야자 초지 오토타일 (사막 모래 위)", "de-f18-ter-palm-turf", "de-f18-ter-dune-sand", (86, 142, 62)),
                ("de-at-sandstone-road", "사암 대상로 포장길 오토타일 (사막 모래 위)", "de-f18-ter-sandstone-road", "de-f18-ter-dune-sand", (164, 138, 118)),
                ("de-at-canyon-gravel", "붉은 협곡 자갈길 오토타일 (사막 모래 위)", "de-f18-ter-canyon-gravel", "de-f18-ter-dune-sand", (128, 86, 68)),
            ],
        ),
        (
            "sengoku_edo",
            "sengokuEdo",
            "sengoku-edo",
            "public/assets/sengoku-edo/sengoku-edo-chipset.png",
            "se",
            "전국·에도",
            "전국·에도 성하마을 Floor-180 증설 스토어 팩",
            [
                ("se-at-moat-water", "성곽 해자 수면 오토타일 (다진 흙 위)", "se-f18-ter-moat-water", "se-f18-ter-packed-earth", (90, 92, 108)),
                ("se-at-castle-cobble", "성곽 자연석 포장길 오토타일 (다진 흙 위)", "se-f18-ter-castle-cobble", "se-f18-ter-packed-earth", (102, 100, 96)),
                ("se-at-moss-garden", "다실 정원 이끼 초지 오토타일 (다진 흙 위)", "se-f18-ter-moss-garden", "se-f18-ter-packed-earth", (76, 98, 56)),
                ("se-at-white-gravel", "가레산스이 백사자갈 오토타일 (다진 흙 위)", "se-f18-ter-white-gravel", "se-f18-ter-packed-earth", (156, 152, 148)),
            ],
        ),
        (
            "wasteland_ruins",
            "wastelandRuins",
            "wasteland-ruins",
            "public/assets/wasteland-ruins/wasteland-ruins-chipset.png",
            "wl",
            "폐허·황무지",
            "폐허·황무지 방공호 Floor-180 완결 스토어 팩",
            [
                ("wl-at-rad-sludge", "방사능 폐수 웅덩이 오토타일 (황무지 먼지땅 위)", "wl-f18-ter-rad-sludge", "wl-f18-ter-wasteland-dust", (74, 96, 48)),
                ("wl-at-rubble-gravel", "붕괴 파편 자갈길 오토타일 (황무지 먼지땅 위)", "wl-f18-ter-rubble-gravel", "wl-f18-ter-wasteland-dust", (108, 104, 116)),
                ("wl-at-rusted-grating", "녹슨 철판 데크 오토타일 (황무지 먼지땅 위)", "wl-f18-ter-rusted-grating", "wl-f18-ter-wasteland-dust", (92, 62, 54)),
            ],
        ),
        (
            "murim_wuxia",
            "murimWuxia",
            "murim-wuxia",
            "public/assets/murim-wuxia/murim-wuxia-chipset.png",
            "mu",
            "무림 강호",
            "무림 강호 문파·장경각 Floor-180 완결 스토어 팩",
            [
                ("mu-at-jade-stream", "비취 계곡 수면 오토타일 (산길 황토 위)", "mu-f18-ter-jade-stream", "mu-f18-ter-mountain-soil", (88, 104, 108)),
                ("mu-at-bluestone-road", "문파 청석판 광장 오토타일 (산길 황토 위)", "mu-f18-ter-bluestone-road", "mu-f18-ter-mountain-soil", (96, 100, 120)),
                ("mu-at-bamboo-moss", "죽림 이끼 풀밭 오토타일 (산길 황토 위)", "mu-f18-ter-bamboo-moss", "mu-f18-ter-mountain-soil", (56, 112, 58)),
                ("mu-at-courtyard-brick", "중원 전돌 마당 오토타일 (산길 황토 위)", "mu-f18-ter-courtyard-brick", "mu-f18-ter-mountain-soil", (104, 102, 96)),
            ],
        ),
        (
            "snow_north",
            "snowNorth",
            "snow-north",
            "public/assets/snow-north/snow-north-chipset.png",
            "sn",
            "북방 설원",
            "북방 설원 미드홀·드워프 화덕 Floor-180 완결 스토어 팩",
            [],
        ),
        (
            "prehistoric",
            "prehistoric",
            "prehistoric",
            "public/assets/prehistoric/prehistoric-chipset.png",
            "ph",
            "선사 시대",
            "선사 시대 거석·화산 부족 Floor-180 완결 스토어 팩",
            [
                ("ph-at-tar-swamp", "원시 타르 늪지 오토타일 (사바나 황토 위)", "ph-f18-ter-tar-swamp", "ph-f18-ter-savanna-earth", (54, 48, 52)),
                ("ph-at-jungle-fern", "원시 양치 정글 초지 오토타일 (사바나 황토 위)", "ph-f18-ter-jungle-fern-turf", "ph-f18-ter-savanna-earth", (56, 116, 54)),
                ("ph-at-trampled-trail", "공룡 발자국 흙길 오토타일 (사바나 황토 위)", "ph-f18-ter-trampled-trail", "ph-f18-ter-savanna-earth", (148, 118, 86)),
                ("ph-at-volcanic-basalt", "화산 현무암 암반 오토타일 (사바나 황토 위)", "ph-f18-ter-volcanic-basalt", "ph-f18-ter-savanna-earth", (62, 58, 72)),
            ],
        ),
        (
            "sky_island",
            "skyIsland",
            "sky-island",
            "public/assets/sky-island/sky-island-chipset.png",
            "si",
            "하늘섬",
            "하늘섬 비공정 항구·천공 신전 Floor-180 완결 스토어 팩",
            [
                ("si-at-cloud-sea", "운해 구름바다 오토타일 (천공 초원 위)", "si-f18-ter-cloud-sea", "si-f18-ter-sky-meadow", (188, 204, 214)),
                ("si-at-aether-water", "에테르 샘물 수면 오토타일 (천공 초원 위)", "si-f18-ter-aether-water", "si-f18-ter-sky-meadow", (92, 168, 172)),
                ("si-at-marble-plaza", "백옥 대리석 광장 오토타일 (천공 초원 위)", "si-f18-ter-marble-plaza", "si-f18-ter-sky-meadow", (196, 190, 184)),
                ("si-at-sunstone-road", "황금 태양석 포장도로 오토타일 (천공 초원 위)", "si-f18-ter-sunstone-road", "si-f18-ter-sky-meadow", (196, 174, 116)),
            ],
        ),
    ]

    loaded_by_slug: dict[str, list[dict]] = {}
    pack_records: list[dict] = []
    at_png_records: list[tuple[Path, str]] = []

    for bundle_id, _stem, slug, _png_rel, _pfx, _ko, pack_title, at_specs in worlds:
        items = load_theme_f180_items(slug)
        assert len(items) > 0, f"No items found for {slug}"
        loaded_by_slug[slug] = items
        rec = compile_ogv2_pack(slug, pack_title, items)
        pack_records.append(rec)

        if at_specs:
            by_id = {it["id"]: Image.open(it["_png"]).convert("RGBA") for it in items if it.get("place") == "ground"}
            at_dir = ROOT / "tiledata" / slug / "ogv2-f180p1" / "autotiles"
            at_dir.mkdir(parents=True, exist_ok=True)
            for at_id, _at_ko, in_id, out_id, curb in at_specs:
                assert in_id in by_id, f"Missing inside terrain {in_id} in {slug}"
                assert out_id in by_id, f"Missing outside terrain {out_id} in {slug}"
                im_at = render_47_autotile_sheet(by_id[in_id], by_id[out_id], canonical_47, curb)
                p_at = at_dir / f"{at_id}.png"
                im_at.save(p_at, format="PNG")
                at_png_records.append((p_at, f"{slug}/{at_id}"))
        _ = bundle_id

    # Write Owner Waiver JSON
    waiver_items = []
    seen_sha: set[tuple[str, str]] = set()
    for bundle_id, _stem, slug, *_rest in worlds:
        for it in loaded_by_slug[slug]:
            im = Image.open(it["_png"]).convert("RGBA")
            sha = OG.pixel_sha256(im)
            gk = OG_KIND_MAP.get(it["type"], "structure")
            if (sha, gk) not in seen_sha:
                seen_sha.add((sha, gk))
                waiver_items.append({
                    "pixelSha256": sha,
                    "kind": gk,
                    "label": f"{bundle_id}/{it['id']}",
                    "width": im.width,
                    "height": im.height,
                })
    for p_at, lbl in at_png_records:
        im = Image.open(p_at).convert("RGBA")
        sha = OG.pixel_sha256(im)
        if (sha, "terrain") not in seen_sha:
            seen_sha.add((sha, "terrain"))
            waiver_items.append({
                "pixelSha256": sha,
                "kind": "terrain",
                "label": lbl,
                "width": im.width,
                "height": im.height,
            })

    WAIVER_PATH.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "A 로 하긴 해야겟는데 / 그래 그렇게 해 (전 테마 180+ 하한선 평준화 Part 1 · 기존 7대 월드 일괄 졸업)",
                "decidedAt": "2026-12-01",
                "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-12-01)",
                "contexts": ["bundle", "shared"],
                "note": "A안 Part 1 기존 7대 월드(desert_east, sengoku_edo, wasteland_ruins, murim_wuxia, snow_north, prehistoric, sky_island) 180+ kits & 4+ 오토타일 일괄 상향 평준화 (415종 Carbon Medium + 23종 47-blob 오토타일, fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
                "items": waiver_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote owner waiver {WAIVER_PATH} ({len(waiver_items)} items)")

    # Update seed.json and ledger.json
    seed_path = ROOT / "harness-data" / "object-gen-v2" / "seed.json"
    led_path = ROOT / "harness-data" / "object-gen-v2" / "ledger.json"
    seed_doc = json.loads(seed_path.read_text(encoding="utf-8"))
    led_doc = json.loads(led_path.read_text(encoding="utf-8"))

    new_ids = {r["seed"]["id"] for r in pack_records}
    seed_doc["batches"] = [b for b in seed_doc["batches"] if b["id"] not in new_ids] + [r["seed"] for r in pack_records]
    led_doc["batches"] = [b for b in led_doc["batches"] if b["id"] not in new_ids] + [r["ledger"] for r in pack_records]
    led_doc["totalBatches"] = len(led_doc["batches"])
    led_doc["totalSprites"] = sum(b.get("count", len(b.get("items", []))) for b in led_doc["batches"])

    seed_path.write_text(json.dumps(seed_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    led_path.write_text(json.dumps(led_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated seed.json & ledger.json -> {led_doc['totalBatches']} batches, {led_doc['totalSprites']} sprites")

    # Bake all 7 bundles
    rep = {}
    for bundle_id, stem, slug, png_rel, pfx, ko, _pack_title, at_specs in worlds:
        rep[bundle_id] = bake_append_bundle_with_autotiles(
            bundle_id,
            stem,
            slug,
            png_rel,
            pfx,
            ko,
            loaded_by_slug[slug],
            at_specs,
            canonical_47,
            mask_to_shape,
        )

    print("ALL 7 PART-1 BUNDLES BAKED SUCCESSFULLY:")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
