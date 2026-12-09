#!/usr/bin/env python3
"""Strict Append-Only Baker for `ogv2-bgen-hero10` (10 bgen-matched Steampunk Hero Outdoor Props).

Appends 10 `fable-city.json`-locked Carbon Medium outdoor props (`sp-ogv2-bgen-*`)
matching `sp-bgen-*` buildings (zero yellow-slop, daytime reflective glass, grounded shadows)
to `steampunk_city` (`public/assets/steampunk-city/steampunk-city-chipset.png`,
`src/assets/steampunkCityTileset.json`, `src/assets/steampunkCitySheet.json`), and
supersedes the mismatched cartoon/high-contrast hero props they replace (strict append-only,
0 existing tile mutations, 0 chained `supersededBy` pointers).

Owner-waive receipt: `harness-data/object-gate/waivers/owner-sp-bgen-hero10-2026-12-09.json`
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

WAIVER_ID = "owner-sp-bgen-hero10-2026-12-09"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
HERO_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-hero10"
MANIFEST_JSON = HERO_DIR / "manifest.json"
PIECES_DIR = HERO_DIR / "pieces"
BAKED_JSON = HERO_DIR / "baked.json"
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

# Hero prop metadata: overhang top rows (passable upper) vs solid footprint rows (solid upper)
# Ensures natural 3/4 walk-behind on tall tree canopies, crane boom, airship crown, gaslamp top!
PROP_META: dict[str, dict[str, Any]] = {
    "sp-ogv2-bgen-locomotive": {
        "name": "건메탈·청록 동판 빅토리아 증기 기관차",
        "overhangRows": 1,
        "tags": ["train", "locomotive", "railway", "vehicle", "기차", "기관차"],
        "place": "철로 위 정차/운행 배치.",
    },
    "sp-ogv2-bgen-pullman-coach": {
        "name": "마호가니·슬레이트 지붕 빅토리아 풀먼 객차",
        "overhangRows": 1,
        "tags": ["train", "coach", "railway", "vehicle", "객차", "열차"],
        "place": "철로 위 기관차 뒤 연결 배치.",
    },
    "sp-ogv2-bgen-airship-dirigible": {
        "name": "스톰그레이 캔버스·리벳 강철 스팀펑크 비행선",
        "overhangRows": 2,
        "tags": ["airship", "dirigible", "zeppelin", "dock", "비행선", "계류장"],
        "place": "비행선 계류 갑판 중앙 계류 배치.",
    },
    "sp-ogv2-bgen-steam-carriage": {
        "name": "건메탈·마호가니 빅토리아 증기 마차",
        "overhangRows": 0,
        "tags": ["carriage", "vehicle", "street", "마차", "증기차"],
        "place": "큰길·부두 도로변 정차 배치.",
    },
    "sp-ogv2-bgen-market-stall": {
        "name": "적갈색 줄무늬 천막 빅토리아 차·기어 노점",
        "overhangRows": 1,
        "tags": ["stall", "market", "plaza", "노점", "시장"],
        "place": "광장·거리 보도 위 배치.",
    },
    "sp-ogv2-bgen-gaslamp-pillar": {
        "name": "주철 플루티드 빅토리아 주간 가스등 가로등",
        "overhangRows": 2,
        "tags": ["lamp", "gaslamp", "street", "가로등", "가스등"],
        "place": "교차로·광장·문 옆 1칸 기둥 배치.",
    },
    "sp-ogv2-bgen-tree-planter": {
        "name": "석조·주철 난간 화단 런던 플라타너스 가로수",
        "overhangRows": 3,
        "tags": ["tree", "planter", "nature", "plaza", "나무", "가로수", "화단"],
        "place": "광장·거리 포켓 화단 배치.",
    },
    "sp-ogv2-bgen-gear-fountain": {
        "name": "현무암·청록 주철 톱니바퀴 광장 분수",
        "overhangRows": 1,
        "tags": ["fountain", "gear", "plaza", "분수", "광장"],
        "place": "광장 중앙 랜드마크 배치.",
    },
    "sp-ogv2-bgen-park-bench-set": {
        "name": "주철 스크롤·다크 오크 빅토리아 역전 벤치 쌍",
        "overhangRows": 0,
        "tags": ["bench", "plaza", "street", "벤치", "휴식"],
        "place": "광장·역전·부두 보도변 배치.",
    },
    "sp-ogv2-bgen-gantry-crane": {
        "name": "리벳 강철·목재 트러스 부두 증기 갠트리 크레인",
        "overhangRows": 3,
        "tags": ["crane", "dock", "industrial", "크레인", "부두"],
        "place": "부두·석탄 하역장·공장 야적장 배치.",
    },
}

# Supersede mismatched high-contrast / yellow-slop / cartoon hero props to our cohesive bgen-matched set
HERO10_SUPERSEDE_MAP: dict[str, str] = {
    "sp-v2-prop-gear-fountain": "sp-ogv2-bgen-gear-fountain",
    "sp-v2-prop-gantry-steam-crane": "sp-ogv2-bgen-gantry-crane",
    "sp-ogv2-v3-royal-coupe-cobalt-r": "sp-ogv2-bgen-steam-carriage",
    "sp-ogv2-v3-hansom-cab-r": "sp-ogv2-bgen-steam-carriage",
    "sp-ogv2-v3-foundry-lorry-copper-r": "sp-ogv2-bgen-steam-carriage",
    "sp-ogv2-v3-stall-pie-samovar": "sp-ogv2-bgen-market-stall",
    "sp-ogv2-v3-stall-flower-pavilion": "sp-ogv2-bgen-market-stall",
    "sp-ogv2-v3-stall-antiquarian-books": "sp-ogv2-bgen-market-stall",
    "sp-ogv2-v3-tree-copper-beech": "sp-ogv2-bgen-tree-planter",
    "sp-ogv2-v3-tree-botanical-linden": "sp-ogv2-bgen-tree-planter",
    "sp-v4-rose-tree-planter": "sp-ogv2-bgen-tree-planter",
    "sp-v4-banner-gaslamp": "sp-ogv2-bgen-gaslamp-pillar",
    "sp-v4-picnic-table-pair": "sp-ogv2-bgen-park-bench-set",
}


def build_sheet_allocator(
    sheet_img: Image.Image,
    ts: dict[str, Any],
    pinned_slots: dict[str, int],
) -> tuple[Any, Any, dict[str, Any]]:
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
        assert out_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes() == orig_head_bytes
        if orig_rem_cols > 0:
            assert (
                out_img.crop((0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)).tobytes()
                == orig_tail_bytes
            )
        ts["count"] = new_count
        ts["passability"] = pass_arr
        ts["priority"] = prio_arr
        ts["terrain"] = terr_arr
        ts["tileMeta"] = meta_arr
        return out_img

    return alloc_slot, finalize, state


def compile_hero_prop(kit_id: str, png_path: Path, meta: dict[str, Any], alloc_slot) -> dict[str, Any]:
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    overhang_rows = int(meta.get("overhangRows", 0))
    name_ko = str(meta["name"])
    tags = list(dict.fromkeys(["sp", "steampunk", "object-gen-v2", "bgen-matched", *meta["tags"]]))

    krows: list[dict[str, list[int]]] = []
    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        is_overhang = ry < overhang_rows
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            is_pass = is_overhang
            meta_obj: dict[str, Any] = {
                "label": f"{name_ko} ({rx + 1},{ry + 1})",
                "description": f"{name_ko} · sp-bgen 동일 팔레트 실외 프롭 · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": "upper",
                "layerBacking": "none",
                "tags": [*tags, name_ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"sp:ogv2bgen:upper:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, "upper", meta_obj)
            ups[rx] = tid
        krows.append({"tiles": los, "upperTiles": ups})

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
            "description": f"{name_ko} — sp-bgen 건물 동일 톤(건메탈·청록동판·마호가니·주간유리) 실외 프롭. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(meta["place"]),
            "tags": tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": "upper",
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

    for kit_id, meta in PROP_META.items():
        png_path = PIECES_DIR / f"{kit_id}.png"
        assert png_path.is_file(), f"Missing PNG: {png_path}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        new_kit = compile_hero_prop(kit_id, png_path, meta, alloc_slot)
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

    # Supersede clashing props & collapse 2-hop chains
    all_ids = {k["id"] for k in kits}
    for old_id, tgt_id in HERO10_SUPERSEDE_MAP.items():
        assert old_id not in PROTECTED_STORY_IDS
        assert tgt_id in all_ids
        assert tgt_id not in HERO10_SUPERSEDE_MAP

    for k in kits:
        kid = k["id"]
        ai = k.setdefault("ai", {})
        if kid in HERO10_SUPERSEDE_MAP:
            ai["supersededBy"] = HERO10_SUPERSEDE_MAP[kid]
        elif ai.get("supersededBy") in HERO10_SUPERSEDE_MAP:
            ai["supersededBy"] = HERO10_SUPERSEDE_MAP[ai["supersededBy"]]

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
                "issuedAt": "2026-12-09T06:02:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit approval of 10 bgen-matched Steampunk hero props 2026-12-09)",
                "note": (
                    "오너 승인(2026-12-09: sp-bgen 건물과 동일 팔레트 fable-city.json 실외 핵심 프롭 10종, "
                    "노란 황동 도배 0% · 주간 반사 유리). 3/4 관문 미통과 — 오너 면제 (bundle·shared 전용, store 출구 불가)."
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
                "bakedProps": len(PROP_META),
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Baked ogv2-bgen-hero10! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"{len(PROP_META)} hero props added, {len(HERO10_SUPERSEDE_MAP)} clashing props retired"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
