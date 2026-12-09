#!/usr/bin/env python3
"""Strict Append-Only Baker for `ogv2-bgen-wave-b` (15 Viaduct, Platform, Wall & Gear Gate Modules).

Appends 15 `fable-city.json`-locked Carbon Medium architectural modules (`sp-ogv2-bgen-*`)
matching `sp-bgen-*` buildings (0.00% yellow-slop, daytime glass, seamless horizontal datums)
to `steampunk_city`, preserving 1:1 per-cell layer & passability parity with the replaced
`sp-v4-*` viaduct/platform/wall/gate kits, and superseding those 15 `sp-v4-*` kits cleanly.

Owner-waive receipt: `harness-data/object-gate/waivers/owner-sp-bgen-wave-b-2026-12-09.json`
(`contexts: ["bundle", "shared"]`, honest `3/4 관문 미통과 — 오너 면제`).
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

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p in (BGEN_ROOT, OGV2_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from building_gen.bake import PASS, SOLID  # noqa: E402
from building_gen.palette import TILE_SIZE, pixel_sha256  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

WAIVER_ID = "owner-sp-bgen-wave-b-2026-12-09"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
WAVE_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-b"
PIECES_DIR = WAVE_DIR / "pieces"
BAKED_JSON = WAVE_DIR / "baked.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
WAIVER_JSON = REPO_ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PROTECTED_STORY_IDS = frozenset({
    "sp-ledger-desk",
    "sp-stop-lever",
    "sp-lever-wall",
    "sp-hatch-down",
    "sp-room-door",
    "sp-great-heart",
    "sp-stairs-up",
    "sp-stairs-down",
})

# (new_kit_id, legacy_v4_id, ko_name, extra_tags)
WAVE_B_SPECS: list[tuple[str, str, str, list[str]]] = [
    ("sp-ogv2-bgen-viaduct-grand-stairs", "sp-v4-viaduct-grand-stairs", "고가철교 5칸 현무암·주철 대형 계단", ["viaduct", "stairs", "stair", "계단"]),
    ("sp-ogv2-bgen-viaduct-arch-passage", "sp-v4-viaduct-arch-passage", "고가철교 8칸 대형 관통 아치 통로", ["viaduct", "arch", "passage", "통로"]),
    ("sp-ogv2-bgen-viaduct-arch-workshop", "sp-v4-viaduct-arch-workshop", "고가철교 9칸 아치 하부 증기 공방", ["viaduct", "arch", "workshop", "공방"]),
    ("sp-ogv2-bgen-viaduct-arch-depot", "sp-v4-viaduct-arch-depot", "고가철교 9칸 아치 하부 석탄·화물 창고", ["viaduct", "arch", "depot", "창고"]),
    ("sp-ogv2-bgen-viaduct-wall-ivy", "sp-v4-viaduct-wall-ivy", "고가철교 3칸 가마벽돌·세이지 담쟁이 벽면", ["viaduct", "wall", "ivy", "고가철교"]),
    ("sp-ogv2-bgen-platform-curb-4w", "sp-v4-platform-curb-4w", "증기역 승강장 현무암 연석·주철 난간 4칸", ["platform", "curb", "승강장"]),
    ("sp-ogv2-bgen-platform-stairs", "sp-v4-platform-stairs", "증기역 승강장 3칸 석계단", ["platform", "stairs", "stair", "계단"]),
    ("sp-ogv2-bgen-compound-wall-4w", "sp-v4-compound-wall-4w", "빅토리아 가마벽돌·주철 창살 남측 담장 (담쟁이) 4칸", ["wall", "fence", "ivy", "담장"]),
    ("sp-ogv2-bgen-compound-wall-plain-4w", "sp-v4-compound-wall-plain-4w", "빅토리아 가마벽돌·주철 창살 남측 담장 (기본) 4칸", ["wall", "fence", "담장"]),
    ("sp-ogv2-bgen-wall-end-pier-1w", "sp-v4-wall-end-pier-1w", "남측 담장 마감 석조·벽돌 기둥 1칸", ["wall", "pier", "담장"]),
    ("sp-ogv2-bgen-ind-wall-4w", "sp-v4-ind-wall-4w", "공장 단지 현무암·철책 외벽 (좌기둥 기본) 4칸", ["industrial", "wall", "담장"]),
    ("sp-ogv2-bgen-ind-wall-ivy-4w", "sp-v4-ind-wall-ivy-4w", "공장 단지 현무암·철책 외벽 (좌기둥 담쟁이) 4칸", ["industrial", "wall", "ivy", "담장"]),
    ("sp-ogv2-bgen-ind-wall-r-4w", "sp-v4-ind-wall-r-4w", "공장 단지 현무암·철책 외벽 (우기둥 기본) 4칸", ["industrial", "wall", "담장"]),
    ("sp-ogv2-bgen-ind-wall-r-ivy-4w", "sp-v4-ind-wall-r-ivy-4w", "공장 단지 현무암·철책 외벽 (우기둥 담쟁이) 4칸", ["industrial", "wall", "ivy", "담장"]),
    ("sp-ogv2-bgen-iron-gear-gate", "sp-v4-iron-gear-gate", "공장 단지 주철 톱니바퀴 아치 정문 4×4", ["industrial", "gate", "arch", "정문"]),
]


def build_sheet_allocator(sheet_img: Image.Image, ts: dict[str, Any], pinned_slots: dict[str, int]):
    cols = int(ts["tilesPerRow"])
    orig_count = int(ts["count"])
    pass_arr = list(ts["passability"])
    prio_arr = list(ts["priority"])
    terr_arr = list(ts.get("terrain") or [])
    while len(terr_arr) < orig_count:
        terr_arr.append(0)
    meta_arr = list(ts.get("tileMeta") or [])
    while len(meta_arr) < orig_count:
        meta_arr.append(None)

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
            cx, cy = (tid % cols) * TILE_SIZE, (tid // cols) * TILE_SIZE
            return sheet_img.crop((cx, cy, cx + TILE_SIZE, cy + TILE_SIZE)).tobytes()
        for ntid, nim in state["new_tiles"]:
            if ntid == tid:
                return nim.tobytes()
        raise KeyError(f"Tile {tid} not found")

    def alloc_slot(slot_key: str, cell_img: Image.Image, pass_def: dict[str, bool], layer_str: str, meta_obj: dict[str, Any]) -> int:
        cell_rgba = cell_img.convert("RGBA")
        cell_bytes = cell_rgba.tobytes()
        existing = state["slot_map"].get(slot_key)
        if existing is not None and 0 <= existing < state["count"] and _tile_bytes_at(existing) == cell_bytes:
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
            out_img.paste(nim, ((tid % cols) * TILE_SIZE, (tid // cols) * TILE_SIZE))
        assert out_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes() == orig_head_bytes
        if orig_rem_cols > 0:
            assert out_img.crop((0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)).tobytes() == orig_tail_bytes
        ts["count"] = new_count
        ts["passability"] = pass_arr
        ts["priority"] = prio_arr
        ts["terrain"] = terr_arr
        ts["tileMeta"] = meta_arr
        return out_img

    return alloc_slot, finalize, state


def compile_mirror_kit(
    kit_id: str,
    png_path: Path,
    legacy_kit: dict[str, Any],
    orig_passability: list[dict[str, bool]],
    name_ko: str,
    extra_tags: list[str],
    alloc_slot,
) -> dict[str, Any]:
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    assert w == int(legacy_kit["width"]) and h == int(legacy_kit["height"]), (
        f"{kit_id}: dim {w}x{h} != legacy {legacy_kit['width']}x{legacy_kit['height']}"
    )
    tags = list(dict.fromkeys(["sp", "steampunk", "object-gen-v2", "bgen-matched", "wave-b", *extra_tags]))

    krows: list[dict[str, list[int]]] = []
    has_lo = False
    has_up = False
    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        lrow = legacy_kit["rows"][ry]
        lt_arr = lrow.get("tiles") or [-1] * w
        ut_arr = lrow.get("upperTiles") or [-1] * w
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())
            old_lt = lt_arr[rx] if rx < len(lt_arr) else -1
            old_ut = ut_arr[rx] if rx < len(ut_arr) else -1

            if old_lt >= 0 and old_ut < 0:
                layer_str = "lower" if fully_opaque else "upper"
                is_pass = all(orig_passability[old_lt].values())
            elif old_ut >= 0:
                layer_str = "upper"
                is_pass = all(orig_passability[old_ut].values())
            else:
                # Newly non-empty arch overhang edge -> passable upper so walkability is never blocked!
                layer_str = "upper"
                is_pass = True

            meta_obj: dict[str, Any] = {
                "label": f"{name_ko} ({rx + 1},{ry + 1})",
                "description": f"{name_ko} · sp-bgen 동일 화풍 Wave B 구조 모듈 · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*tags, name_ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"
            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"sp:ogv2wb:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            if layer_str == "lower":
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    legacy_ai = legacy_kit.get("ai") or {}
    return {
        "id": kit_id,
        "kind": "section",
        "name": name_ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{name_ko} — sp-bgen 동일 화풍(fable-city.json) Wave B 구조 모듈. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(legacy_ai.get("placementRules") or "고가철교·승강장·담장 모듈 연접 배치."),
            "tags": tags,
            "role": str(legacy_ai.get("role") or "prop"),
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["스팀펑크", "빅토리아 증기"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }


def upsert_kit(kits: list[dict[str, Any]], new_kit: dict[str, Any]) -> None:
    for idx, k in enumerate(kits):
        if k["id"] == new_kit["id"]:
            kits[idx] = new_kit
            return
    kits.append(new_kit)


def main() -> int:
    ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    sheet_doc = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    sheet_img = Image.open(CHIPSET_PNG).convert("RGBA")
    allowed_rgb = load_palette(PALETTE_PATH)
    orig_passability = list(ts["passability"])

    pinned: dict[str, int] = {}
    if BAKED_JSON.is_file():
        prev = json.loads(BAKED_JSON.read_text(encoding="utf-8"))
        pinned.update({str(k): int(v) for k, v in (prev.get("slotMap") or {}).items()})

    alloc_slot, finalize, state = build_sheet_allocator(sheet_img, ts, pinned)
    orig_count = int(ts["count"])
    kits: list[dict[str, Any]] = list(ts["structureKits"])
    kit_by_id = {k["id"]: k for k in kits}

    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()
    supersede_map: dict[str, str] = {}

    for new_id, legacy_id, name_ko, extra_tags in WAVE_B_SPECS:
        png_path = PIECES_DIR / f"{new_id}.png"
        assert png_path.is_file(), f"Missing PNG: {png_path}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        assert legacy_id in kit_by_id, f"Missing legacy kit: {legacy_id}"
        new_kit = compile_mirror_kit(new_id, png_path, kit_by_id[legacy_id], orig_passability, name_ko, extra_tags, alloc_slot)
        upsert_kit(kits, new_kit)
        supersede_map[legacy_id] = new_id
        im = Image.open(png_path).convert("RGBA")
        psha = pixel_sha256(im)
        if psha not in seen_sha:
            seen_sha.add(psha)
            waiver_items.append({
                "pixelSha256": psha,
                "kind": "prop",
                "label": f"steampunk_city/{new_id}",
                "width": im.width,
                "height": im.height,
            })

    all_ids = {k["id"] for k in kits}
    for k in kits:
        kid = k["id"]
        ai = k.setdefault("ai", {})
        if kid in supersede_map:
            ai["supersededBy"] = supersede_map[kid]
        elif ai.get("supersededBy") in supersede_map:
            ai["supersededBy"] = supersede_map[ai["supersededBy"]]

    sup_by = {k["id"]: (k.get("ai") or {}).get("supersededBy") for k in kits}
    for kid, tgt in sup_by.items():
        if tgt and tgt in all_ids:
            assert not sup_by.get(tgt), f"Chained supersededBy: {kid} -> {tgt} -> {sup_by.get(tgt)}"

    order = [k["id"] for k in kits]
    assert order.index("sp-stairs-down") < order.index("sp-hatch-down")
    for pid in PROTECTED_STORY_IDS:
        pk = next(k for k in kits if k["id"] == pid)
        assert not (pk.get("ai") or {}).get("supersededBy")

    out_img = finalize()
    ts["structureKits"] = kits
    out_img.save(CHIPSET_PNG, format="PNG", optimize=True)
    sheet_doc["count"] = ts["count"]
    sheet_doc["tilesPerRow"] = int(ts["tilesPerRow"])

    TILESET_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SHEET_JSON.write_text(json.dumps(sheet_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    WAIVER_JSON.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_JSON.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "waiverId": WAIVER_ID,
                "issuedAt": "2026-12-09T07:18:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit full Steampunk unification approval 2026-12-09)",
                "note": (
                    "오너 승인(2026-12-09: 스팀펑크 Wave B 고가철교·승강장·담장·철문 15종, fable-city.json 고정 · 노랑 0%). "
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

    BAKED_JSON.write_text(
        json.dumps(
            {
                "waiverId": WAIVER_ID,
                "origCount": orig_count,
                "newCount": ts["count"],
                "appendedTiles": state["appended"],
                "reusedTiles": state["reused"],
                "bakedModules": len(WAVE_B_SPECS),
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Baked ogv2-bgen-wave-b! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"{len(WAVE_B_SPECS)} viaduct/wall modules added, {len(supersede_map)} sp-v4 modules retired"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
