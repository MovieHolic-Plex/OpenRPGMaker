#!/usr/bin/env python3
"""Strict Append-Only Baker for `ogv2-bgen-wave-a` (14 Street, Dock & Canal Props).

Appends 14 `fable-city.json`-locked Carbon Medium outdoor props (`sp-ogv2-bgen-*`)
matching `sp-bgen-*` buildings & `ogv2-bgen-hero10` (0.00% yellow-slop, daytime glass)
to `steampunk_city` (`public/assets/steampunk-city/steampunk-city-chipset.png`,
`src/assets/steampunkCityTileset.json`, `src/assets/steampunkCitySheet.json`),
preserving exact bridge walkability (`UUUUUUUU / oooooooo / oooooooo / UUUUUUUU`)
and superseding the 14 clashing `sp-v4`/`sp-v2`/`sp-ogv2-v3` equivalents cleanly.

Owner-waive receipt: `harness-data/object-gate/waivers/owner-sp-bgen-wave-a-2026-12-09.json`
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

WAIVER_ID = "owner-sp-bgen-wave-a-2026-12-09"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
WAVE_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-a"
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

WAVE_A_META: dict[str, dict[str, Any]] = {
    "sp-ogv2-bgen-canal-barge-a": {
        "name": "운하 석탄 바지선 A (남북 정박)",
        "overhangRows": 0,
        "tags": ["barge", "canal", "dock", "coal", "바지선", "운하"],
        "place": "운하 수면 안벽 옆 남북 정박 배치.",
    },
    "sp-ogv2-bgen-canal-barge-b": {
        "name": "운하 화물·보일러 바지선 B (남북 정박)",
        "overhangRows": 0,
        "tags": ["barge", "canal", "dock", "cargo", "바지선", "운하"],
        "place": "운하 수면 안벽 옆 남북 정박 배치.",
    },
    "sp-ogv2-bgen-canal-bridge": {
        "name": "현무암·리벳 주철 아치 운하 철교 8x4",
        "mode": "bridge",  # row 0 = solid upper, rows 1..2 = passable lower, row 3 = solid upper
        "tags": ["bridge", "canal", "dock", "다리", "운하철교"],
        "place": "6칸 운하를 가로지르는 보행 가능 아치 철교.",
    },
    "sp-ogv2-bgen-mooring-pylon": {
        "name": "리벳 강철·청록동판 비행선 계류탑",
        "overhangRows": 3,
        "tags": ["airship", "pylon", "dock", "계류탑", "비행선"],
        "place": "비행선 계류 갑판 우측 고정 배치.",
    },
    "sp-ogv2-bgen-water-tower": {
        "name": "리벳 철제 증기역 급수탑",
        "overhangRows": 3,
        "tags": ["water-tower", "station", "industrial", "급수탑", "기차역"],
        "place": "철로 옆·고가철교 끝단 배치.",
    },
    "sp-ogv2-bgen-rail-semaphore": {
        "name": "주철 빅토리아 철도 완목 신호기",
        "overhangRows": 2,
        "tags": ["semaphore", "railway", "signal", "신호기", "철도"],
        "place": "철로 옆 신호 표지 배치.",
    },
    "sp-ogv2-bgen-rail-buffer": {
        "name": "리벳 주철·목재 철도 종점 차막이",
        "overhangRows": 0,
        "tags": ["buffer", "railway", "차막이", "철도"],
        "place": "철로 종점 끝단 배치.",
    },
    "sp-ogv2-bgen-coal-hopper": {
        "name": "리벳 강철 석탄 호퍼·컨베이어",
        "overhangRows": 2,
        "tags": ["coal", "hopper", "industrial", "dock", "석탄호퍼", "컨베이어"],
        "place": "석탄 야적장·부두 하역장 배치.",
    },
    "sp-ogv2-bgen-coal-mound": {
        "name": "목재 울타리 석탄 야적 더미 쌍",
        "overhangRows": 0,
        "tags": ["coal", "mound", "industrial", "dock", "석탄더미"],
        "place": "석탄 호퍼 아래 야적장 배치.",
    },
    "sp-ogv2-bgen-crate-yard": {
        "name": "철제 밴드 목재 화물상자·오크통 더미",
        "overhangRows": 0,
        "tags": ["crate", "barrel", "cargo", "화물", "상자"],
        "place": "부두·공장 마당·상점 옆 배치.",
    },
    "sp-ogv2-bgen-handcart": {
        "name": "다크 오크·주철 공구 손수레",
        "overhangRows": 0,
        "tags": ["handcart", "tools", "street", "손수레", "수레"],
        "place": "부두·공장·거리 보도변 배치.",
    },
    "sp-ogv2-bgen-shrub-bed": {
        "name": "현무암 연석·주철 난간 세이지 화단",
        "overhangRows": 0,
        "tags": ["shrub", "planter", "nature", "화단", "관목"],
        "place": "거리·광장·건물 앞 화단 배치.",
    },
    "sp-ogv2-bgen-notice-board": {
        "name": "주철·청록동판 지붕 길드 게시판·열차 시간표",
        "overhangRows": 1,
        "tags": ["notice", "board", "station", "게시판", "시간표"],
        "place": "광장·공장 마당·역전 앞 배치.",
    },
    "sp-ogv2-bgen-flywheel-skid": {
        "name": "리벳 건메탈 증기 플라이휠 발전 스키드",
        "overhangRows": 0,
        "tags": ["flywheel", "machine", "industrial", "플라이휠", "기계"],
        "place": "공장 마당·보일러실 옆 배치.",
    },
}

WAVE_A_SUPERSEDE_MAP: dict[str, str] = {
    "sp-v4-canal-barge-ns-a": "sp-ogv2-bgen-canal-barge-a",
    "sp-v4-canal-barge-ns-b": "sp-ogv2-bgen-canal-barge-b",
    "sp-v4-canal-iron-bridge-8w": "sp-ogv2-bgen-canal-bridge",
    "sp-v4-airship-mooring-pylon": "sp-ogv2-bgen-mooring-pylon",
    "sp-v2-prop-water-tower-rivet": "sp-ogv2-bgen-water-tower",
    "sp-v4-rail-semaphore": "sp-ogv2-bgen-rail-semaphore",
    "sp-v2-prop-railway-buffer": "sp-ogv2-bgen-rail-buffer",
    "sp-v4-coal-hopper-conveyor": "sp-ogv2-bgen-coal-hopper",
    "sp-v4-coal-mound-pair": "sp-ogv2-bgen-coal-mound",
    "sp-v4-crate-barrel-yard": "sp-ogv2-bgen-crate-yard",
    "sp-v4-handcart-tools": "sp-ogv2-bgen-handcart",
    "sp-ogv2-handcart-tools": "sp-ogv2-bgen-handcart",
    "sp-v4-shrub-flowerbed-3w": "sp-ogv2-bgen-shrub-bed",
    "sp-v4-green-notice-board": "sp-ogv2-bgen-notice-board",
    "sp-ogv2-v3-foundry-flywheel-skid": "sp-ogv2-bgen-flywheel-skid",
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


def compile_wave_a_prop(kit_id: str, png_path: Path, meta: dict[str, Any], alloc_slot) -> dict[str, Any]:
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    mode = meta.get("mode", "prop")
    overhang_rows = int(meta.get("overhangRows", 0))
    name_ko = str(meta["name"])
    tags = list(dict.fromkeys(["sp", "steampunk", "object-gen-v2", "bgen-matched", "wave-a", *meta["tags"]]))

    krows: list[dict[str, list[int]]] = []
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
            if mode == "bridge":
                # Exact parity with sp-v4-canal-iron-bridge-8w: row 0 & 3 solid upper, rows 1..2 passable lower!
                if ry in (1, 2):
                    layer_str = "lower"
                    is_pass = True
                else:
                    layer_str = "upper"
                    is_pass = False
            else:
                layer_str = "upper"
                is_pass = ry < overhang_rows

            meta_obj: dict[str, Any] = {
                "label": f"{name_ko} ({rx + 1},{ry + 1})",
                "description": f"{name_ko} · sp-bgen 동일 팔레트 실외 프롭 · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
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
            slot_key = f"sp:ogv2wa:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            if layer_str == "lower":
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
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
            "description": f"{name_ko} — sp-bgen 동일 화풍(fable-city.json) Wave A 실외 소품. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(meta["place"]),
            "tags": tags,
            "role": "prop",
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

    pinned: dict[str, int] = {}
    if BAKED_JSON.is_file():
        prev = json.loads(BAKED_JSON.read_text(encoding="utf-8"))
        pinned.update({str(k): int(v) for k, v in (prev.get("slotMap") or {}).items()})

    alloc_slot, finalize, state = build_sheet_allocator(sheet_img, ts, pinned)
    orig_count = int(ts["count"])
    kits: list[dict[str, Any]] = list(ts["structureKits"])

    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()

    for kit_id, meta in WAVE_A_META.items():
        png_path = PIECES_DIR / f"{kit_id}.png"
        assert png_path.is_file(), f"Missing PNG: {png_path}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        new_kit = compile_wave_a_prop(kit_id, png_path, meta, alloc_slot)
        upsert_kit(kits, new_kit)
        im = Image.open(png_path).convert("RGBA")
        psha = pixel_sha256(im)
        if psha not in seen_sha:
            seen_sha.add(psha)
            waiver_items.append({
                "pixelSha256": psha,
                "kind": "prop",
                "label": f"steampunk_city/{kit_id}",
                "width": im.width,
                "height": im.height,
            })

    all_ids = {k["id"] for k in kits}
    for old_id, tgt_id in WAVE_A_SUPERSEDE_MAP.items():
        assert old_id not in PROTECTED_STORY_IDS
        assert tgt_id in all_ids
        assert tgt_id not in WAVE_A_SUPERSEDE_MAP

    for k in kits:
        kid = k["id"]
        ai = k.setdefault("ai", {})
        if kid in WAVE_A_SUPERSEDE_MAP:
            ai["supersededBy"] = WAVE_A_SUPERSEDE_MAP[kid]
        elif ai.get("supersededBy") in WAVE_A_SUPERSEDE_MAP:
            ai["supersededBy"] = WAVE_A_SUPERSEDE_MAP[ai["supersededBy"]]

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
                "issuedAt": "2026-12-09T06:58:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit Wave A approval 2026-12-09)",
                "note": (
                    "오너 승인(2026-12-09: 스팀펑크 Wave A 운하·부두·거리 소품 14종, fable-city.json 고정 · 노랑 0%). "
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
                "bakedProps": len(WAVE_A_META),
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Baked ogv2-bgen-wave-a! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"{len(WAVE_A_META)} props added, {len(WAVE_A_SUPERSEDE_MAP)} clashing props retired"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
