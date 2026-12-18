#!/usr/bin/env python3
"""Strict Append-Only Baker for `ogv2-bgen-wave-c` (17 Boiler Complex, Station, Gatehouse, Perimeter & Pipe Modules).

Appends 17 `fable-city.json`-locked Carbon Medium architectural & manifold modules (`sp-ogv2-bgen-*`)
matching `sp-bgen-*` buildings (0.00% yellow-slop, daytime glass, seamless perimeter & pipe datums)
to `steampunk_city`, preserving 1:1 per-cell layer, passability, `role`, and `access` parity with
the replaced `sp-v4-*` kits, and superseding those 18 legacy `sp-v4-*` kits cleanly.

Owner-waive receipt: `harness-data/object-gate/waivers/owner-sp-bgen-wave-c-2026-12-09.json`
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

WAIVER_ID = "owner-sp-bgen-wave-c-2026-12-09"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
WAVE_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-c"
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
WAVE_C_SPECS: list[tuple[str, str, str, list[str]]] = [
    ("sp-ogv2-bgen-viaduct-station", "sp-v4-viaduct-station", "고가 승강장 빅토리아 적벽돌 기차역사", ["station", "railway", "viaduct", "기차역"]),
    ("sp-ogv2-bgen-ind-gatehouse", "sp-v4-ind-gatehouse-10w", "공장 단지 북서측 적벽돌·건메탈 박공 정문동", ["gatehouse", "factory", "industrial", "정문동"]),
    ("sp-ogv2-bgen-grand-boiler", "sp-v4-grand-copper-boiler", "중앙 대형 리벳 강철·산화동 증기 보일러 & 쌍굴뚝", ["boiler", "furnace", "landmark", "보일러"]),
    ("sp-ogv2-bgen-sub-boiler-shed", "sp-v4-sub-boiler-shed", "배관 연결형 리벳 강철 부속 보일러 공방동", ["workshop", "boiler", "shed", "공방동"]),
    ("sp-ogv2-bgen-perim-factory-seg", "sp-v4-perim-factory-seg", "공장 북측 외벽 6칸 모듈", ["perimeter", "factory", "wall", "외벽"]),
    ("sp-ogv2-bgen-perim-factory-arch", "sp-v4-perim-factory-arch", "공장 북측 외벽 4칸 아치 통로", ["perimeter", "arch", "tunnel", "통로"]),
    ("sp-ogv2-bgen-perim-pilaster-4w", "sp-v4-perim-pilaster-4w", "공장 북측 외벽 4칸 필라스터 인필", ["perimeter", "pilaster", "wall", "외벽"]),
    ("sp-ogv2-bgen-perim-east-wing-top", "sp-v4-perim-east-wing-top", "공장 동측 L자 윙 상부 5×9", ["perimeter", "wing", "east-wing", "외벽"]),
    ("sp-ogv2-bgen-perim-east-wing-base", "sp-v4-perim-east-wing-base", "공장 동측 L자 윙 하부 5×14", ["perimeter", "wing", "east-wing", "외벽"]),
    ("sp-ogv2-bgen-pit-stairs-l", "sp-v4-pit-stairs-l", "보일러 피트 좌측 석계단 2×4", ["stairs", "stair", "pit", "계단"]),
    ("sp-ogv2-bgen-pit-stairs-r", "sp-v4-pit-stairs-r", "보일러 피트 우측 석계단 2×4", ["stairs", "stair", "pit", "계단"]),
    ("sp-ogv2-bgen-pipe-h-2w", "sp-v4-pipe-h-2w", "수평 리벳 증기 배관 2×2", ["pipe", "manifold", "horizontal", "배관"]),
    ("sp-ogv2-bgen-pipe-v-2h", "sp-v4-pipe-v-2h", "수직 리벳 증기 배관 2×2", ["pipe", "manifold", "vertical", "배관"]),
    ("sp-ogv2-bgen-pipe-cross-valve", "sp-v4-pipe-cross-valve", "십자 밸브 분기 배관 3×2", ["pipe", "valve", "manifold", "배관"]),
    ("sp-ogv2-bgen-pipe-tee-valve", "sp-v4-pipe-tee-valve", "티(T)형 밸브 분기 배관 3×2", ["pipe", "valve", "manifold", "배관"]),
    ("sp-ogv2-bgen-pipe-elbow-ne", "sp-v4-pipe-elbow-ne", "북→동(L) 엘보 배관 3×2", ["pipe", "valve", "elbow", "배관"]),
    ("sp-ogv2-bgen-pipe-elbow-se", "sp-v4-pipe-elbow-se", "서→남(ㄱ) 엘보 배관 2×2", ["pipe", "elbow", "manifold", "배관"]),
]

EXTRA_SUPERSEDES: dict[str, str] = {
    "sp-v4-perim-east-wing": "sp-ogv2-bgen-perim-east-wing-top",
}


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
    legacy_ai = legacy_kit.get("ai") or {}
    role = str(legacy_ai.get("role") or "prop")
    tags = list(dict.fromkeys(["sp", "steampunk", "object-gen-v2", "bgen-matched", "wave-c", *extra_tags]))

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
                # Newly non-empty silhouette edge -> passable upper so walkability is never blocked!
                layer_str = "upper"
                is_pass = True

            meta_obj: dict[str, Any] = {
                "label": f"{name_ko} ({rx + 1},{ry + 1})",
                "description": f"{name_ko} · sp-bgen 동일 화풍 Wave C 구조 모듈 · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": role,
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
            slot_key = f"sp:ogv2wc:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            if layer_str == "lower":
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    ai_obj: dict[str, Any] = {
        "description": f"{name_ko} — sp-bgen 동일 화풍(fable-city.json) Wave C 산업·역사·배관 모듈. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
        "placementRules": str(legacy_ai.get("placementRules") or "공장 단지 외벽·보일러·배관 모듈과 정렬해 배치한다."),
        "tags": tags,
        "role": role,
        "repeatability": "fixed",
        "layerHome": layer_home,
        "themes": ["스팀펑크", "빅토리아 증기"],
        "origin": "ai",
        "confidence": "high",
        "snap": "floor",
    }
    if legacy_ai.get("access"):
        ai_obj["access"] = legacy_ai["access"]

    return {
        "id": kit_id,
        "kind": "section",
        "name": name_ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": ai_obj,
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
    supersede_map: dict[str, str] = dict(EXTRA_SUPERSEDES)

    for new_id, legacy_id, name_ko, extra_tags in WAVE_C_SPECS:
        png_path = PIECES_DIR / f"{new_id}.png"
        assert png_path.is_file(), f"Missing PNG: {png_path}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        assert legacy_id in kit_by_id, f"Missing legacy kit: {legacy_id}"
        legacy_kit = kit_by_id[legacy_id]
        new_kit = compile_mirror_kit(new_id, png_path, legacy_kit, orig_passability, name_ko, extra_tags, alloc_slot)
        upsert_kit(kits, new_kit)
        supersede_map[legacy_id] = new_id
        im = Image.open(png_path).convert("RGBA")
        psha = pixel_sha256(im)
        if psha not in seen_sha:
            seen_sha.add(psha)
            waiver_items.append({
                "pixelSha256": psha,
                "kind": "structure" if (legacy_kit.get("ai") or {}).get("role") == "building" else "prop",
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
                "issuedAt": "2026-12-09T07:25:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit full Steampunk unification approval 2026-12-09)",
                "note": (
                    "오너 승인(2026-12-09: 스팀펑크 Wave C 보일러 단지·기차역사·정문동·공장 외벽·배관 17종, "
                    "fable-city.json 고정 · 노랑 0% · 주간 유리). "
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
                "bakedModules": len(WAVE_C_SPECS),
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Baked ogv2-bgen-wave-c! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"{len(WAVE_C_SPECS)} boiler/perimeter/pipe modules added, {len(supersede_map)} sp-v4 modules retired"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
