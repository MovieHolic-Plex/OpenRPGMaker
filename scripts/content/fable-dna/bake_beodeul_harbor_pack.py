#!/usr/bin/env python3
"""Bake the 10-piece Beodeul P1/P3 Fable-DNA Willow, Harbor & Calm Ground Art Pack
into `public/assets/beodeul-city/beodeul-city-chipset.png`, `src/assets/beodeulCitySheet.json`,
and `src/assets/beodeulCityTileset.json`.

Enforces:
  - Binary alpha (`av = 0`), zero pure black (`#000000 = 0px`), palette lock (`pv = 0`)
  - Official `object_gate.require_all(..., context="bundle")` check
  - Idempotent re-bake via `tiledata/fable-dna-beodeul-harbor/baked_pins.json`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PACK_DIR = ROOT / "tiledata" / "fable-dna-beodeul-harbor"
PIECES_DIR = PACK_DIR / "pieces"
SPEC_PATH = PACK_DIR / "spec.json"
PINS_PATH = PACK_DIR / "baked_pins.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
SHEET_JSON = ROOT / "src" / "assets" / "beodeulCitySheet.json"
TILESET_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"

T = 16
COLS = 128

KIT_SPECS: list[dict[str, Any]] = [
    {
        "id": "bd-fable-harbor-water-4x4",
        "name": "버들항 EasyRPG 청람 물결 바다 수면 4×4",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 4,
        "role": "water",
        "tags": ["버들항", "fable-dna", "water", "sea", "harbor", "바다", "물", "항구"],
        "desc": "64×64 EasyRPG 정통 물결 문법의 코발트·사파이어 항구 수면 바닥. 3/4 관문 미통과 — 오너 면제.",
        "rules": "항구 석축 호안벽 남쪽 바다 수면에 4×4 단위로 이어 찍는다. 막힘.",
    },
    {
        "id": "bd-fable-quay-plaza-4x4",
        "name": "버들항 Fable 항구 마름돌 광장 판석 4×4",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "plaza", "harbor", "항구", "판석"],
        "desc": "64×64 Fable-DNA 버들항 부두·광장 마름돌 판석 바닥. 3/4 관문 미통과 — 오너 면제.",
        "rules": "항구 부두·광장·시장 바닥에 4×4 단위로 이어 찍는다. 걸음.",
    },
    {
        "id": "bd-fable-quay-wall-4x2",
        "name": "버들항 Fable 항구 석축 호안벽 4×2",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 2,
        "role": "wall",
        "tags": ["버들항", "fable-dna", "wall", "harbor", "quay", "항구", "석축"],
        "desc": "64×32 Fable-DNA 3/4 항구 석축 호안벽(갓돌·계류 고리·보라먹선 언더컷·물보라 발치). 3/4 관문 미통과 — 오너 면제.",
        "rules": "부두 판석 남쪽 끝과 바다 물가 경계에 가로로 이어 찍는다. 막힘.",
    },
    {
        "id": "bd-fable-willow-grand",
        "name": "버들항 Fable 대수양버들 4×4",
        "gate_kind": "organic",
        "layer": "upper",
        "solid_rows": 2,
        "solid_cols": [1, 2],
        "role": "tree",
        "tags": ["버들항", "fable-dna", "tree", "willow", "나무", "수양버들", "버드나무"],
        "desc": "버들항 상징 64×64 대수양버들(늘어지는 비취·올리브 버들가지 수관과 보라먹선 줄기). 3/4 관문 미통과 — 오너 면제.",
        "rules": "강가·항구 수변·광장 곁 풀밭 위. 윗줄 수관은 뒤로 걸어 지나고 아랫줄 줄기 중심 2×2만 막힘.",
    },
    {
        "id": "bd-fable-willow-waterside",
        "name": "버들항 Fable 물가 수양버들 3×3",
        "gate_kind": "organic",
        "layer": "upper",
        "solid_rows": 1,
        "solid_cols": [1],
        "role": "tree",
        "tags": ["버들항", "fable-dna", "tree", "willow", "나무", "수양버들"],
        "desc": "48×48 물가 중형 수양버들. 3/4 관문 미통과 — 오너 면제.",
        "rules": "수변·마당·골목 모퉁이 풀밭 위.",
    },
    {
        "id": "bd-fable-oak-harbor",
        "name": "버들항 Fable 항구 참나무 3×4",
        "gate_kind": "organic",
        "layer": "upper",
        "solid_rows": 1,
        "solid_cols": [1],
        "role": "tree",
        "tags": ["버들항", "fable-dna", "tree", "oak", "나무", "참나무"],
        "desc": "48×64 풍성한 3단 햇살 수관의 버들항 활엽 참나무. 3/4 관문 미통과 — 오너 면제.",
        "rules": "광장·길가·언덕 마루 풀밭 위.",
    },
    {
        "id": "bd-fable-harbor-beacon",
        "name": "버들항 Fable 석조 등대 화로탑 2×4",
        "gate_kind": "structure",
        "layer": "upper",
        "solid_rows": 2,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "landmark", "harbor", "lighthouse", "beacon", "항구", "등대", "화로"],
        "desc": "32×64 버들항 부두 석조 등대 화로탑(따뜻한 호박빛 불꽃과 팔각 마름돌 기단). 3/4 관문 미통과 — 오너 면제.",
        "rules": "방파제 끝·부두 모서리·항구 입구 판석 위.",
    },
    {
        "id": "bd-fable-harbor-crane",
        "name": "버들항 Fable 부두 목조 하역 크레인 3×4",
        "gate_kind": "structure",
        "layer": "upper",
        "solid_rows": 2,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "harbor", "crane", "dock", "항구", "크레인", "부두"],
        "desc": "48×64 중세 항구 목조 하역 크레인과 도르래·매달린 화물 상자. 3/4 관문 미통과 — 오너 면제.",
        "rules": "부두 판석 앞줄·보세창고 옆. 문 앞 2칸은 비운다.",
    },
    {
        "id": "bd-fable-fish-stall",
        "name": "버들항 Fable 줄무늬 천막 어시장 좌판 3×3",
        "gate_kind": "structure",
        "layer": "upper",
        "solid_rows": 2,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "market", "harbor", "stall", "수산시장", "항구", "노점", "어시장"],
        "desc": "48×48 청백 줄무늬 천막 어시장 좌판과 얼음 위 은빛 생선·나무통. 3/4 관문 미통과 — 오너 면제.",
        "rules": "항구 부두·장터 광장 판석 위.",
    },
    {
        "id": "bd-fable-quay-cargo",
        "name": "버들항 Fable 부두 계류주·밧줄 화물 2×2",
        "gate_kind": "other",
        "layer": "upper",
        "solid_rows": 2,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "harbor", "cargo", "bollard", "항구", "화물", "말뚝"],
        "desc": "32×32 부두 계류 기둥·감긴 굵은 밧줄과 목재 화물 상자·타르 통. 3/4 관문 미통과 — 오너 면제.",
        "rules": "부두 판석 가장자리·잔교 입구 옆.",
    },
    {
        "id": "bd-fable-harbor-fountain",
        "name": "버들항 Fable 광장 2단 석조 분수대 4×4",
        "gate_kind": "structure",
        "layer": "upper",
        "solid_rows": 3,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "landmark", "fountain", "plaza", "harbor", "분수", "분수대", "광장"],
        "desc": "64×64 EasyRPG 명암 원리 기반 3/4 다듬돌 원형 수반·청람빛 수면·2단 석조 물항아리 분수대. 3/4 관문 미통과 — 오너 면제.",
        "rules": "항구·마을 중앙 광장 판석 한가운데. 맨 윗줄 꼭지는 뒤로 지나가고 아래 3줄 수반은 막힘.",
    },
    {
        "id": "bd-fable-plaza-curb-4x1",
        "name": "버들항 EasyRPG 광장 북쪽 연석 테두리 4×1",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "curb", "plaza", "광장", "연석"],
        "desc": "64×16 잔디와 석조 광장 사이를 깔끔하게 마감하는 EasyRPG 다듬돌 북쪽 연석 테두리. 3/4 관문 미통과 — 오너 면제.",
        "rules": "석조 광장 맨 북쪽 줄(잔디와 맞닿는 경계)에 가로로 이어 찍는다. 걸음.",
    },
    {
        "id": "bd-fable-boulevard-4x2",
        "name": "버들항 EasyRPG 양쪽 연석 석조 가로길 4×2",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "road", "boulevard", "길", "돌길", "가로길"],
        "desc": "64×32 남북 양쪽 다듬돌 연석이 달린 2칸 폭 EasyRPG 석조 산책로·가로길. 3/4 관문 미통과 — 오너 면제.",
        "rules": "단구 위·마을 건물 앞 2칸 폭 동서 석조 가로길에 4×2 단위로 이어 찍는다. 걸음.",
    },
    {
        "id": "bd-fable-terrace-stairs",
        "name": "버들항 EasyRPG 다듬돌 단구 중앙 계단 2×2",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "stairs", "terrace", "계단", "돌계단"],
        "desc": "32×32 양옆 층단 석조 난간벽이 달린 EasyRPG 다듬돌 야외 계단. 3/4 관문 미통과 — 오너 면제.",
        "rules": "단구 절벽의 2칸 폭 남북 통로 계단 자리에 찍는다. 걸음.",
    },
    {
        "id": "bd-fable-harbor-pier",
        "name": "버들항 EasyRPG 목조 잔교 부두 3×4",
        "gate_kind": "structure",
        "layer": "upper",
        "solid_rows": 1,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "harbor", "pier", "dock", "잔교", "부두", "선착장"],
        "desc": "48×64 EasyRPG 사선 버팀목·계류 말뚝·물보라 기둥이 달린 목조 잔교 선착장. 3/4 관문 미통과 — 오너 면제.",
        "rules": "석축 호안벽에서 바다 수면 위로 남쪽으로 뻗어 나오게 찍는다.",
    },
    {
        "id": "bd-fable-harbor-boat",
        "name": "버들항 EasyRPG 클링커 목조 항구 배 4×2",
        "gate_kind": "other",
        "layer": "upper",
        "solid_rows": 2,
        "role": "prop",
        "tags": ["버들항", "fable-dna", "prop", "harbor", "boat", "ship", "배", "어선", "목선"],
        "desc": "64×32 EasyRPG Ship 문법의 3/4 개방형 목조 선체·노걸이·화물상자·물보라 정박 목선. 3/4 관문 미통과 — 오너 면제.",
        "rules": "목조 잔교 옆 바다 수면 위에 정박시켜 찍는다. 막힘.",
    },
    {
        "id": "bd-fable-avenue-ns-2x2",
        "name": "버들항 EasyRPG 양쪽 연석 남북 석조 길 2×2",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "road", "avenue", "남북길", "연석"],
        "desc": "32×32 좌우 양쪽 다듬돌 연석이 달린 EasyRPG 남북 방향 석조 가로길. 3/4 관문 미통과 — 오너 면제.",
        "rules": "단구 계단 발치에서 항구 광장으로 내려오는 2칸 폭 남북 돌길에 세로로 이어 찍는다. 걸음.",
    },
    {
        "id": "bd-fable-avenue-junction-2x2",
        "name": "버들항 EasyRPG 석조 연석 교차로 이음매 2×2",
        "gate_kind": "terrain",
        "layer": "lower",
        "solid_rows": 0,
        "role": "floor",
        "tags": ["버들항", "fable-dna", "floor", "curb", "junction", "교차로", "연석"],
        "desc": "32×32 윗줄은 가로길→계단 연석 꺾임, 아랫줄은 남북길→광장 북쪽 연석 ㄱ자 이음매. 3/4 관문 미통과 — 오너 면제.",
        "rules": "단구 계단 위·광장 진입부에 맞물려 찍는다. 걸음.",
    },
]


def hx(c: str) -> tuple[int, int, int]:
    s = c.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def main() -> None:
    spec_data = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    pal_set = {hx(c) for c in spec_data["palette"]}

    loaded: list[tuple[dict[str, Any], Image.Image]] = []
    gate_items: list[tuple[Image.Image, str, str]] = []
    for ks in KIT_SPECS:
        p = PIECES_DIR / f"{ks['id']}.png"
        if not p.is_file():
            raise SystemExit(f"Missing piece PNG: {p}")
        im = Image.open(p).convert("RGBA")
        arr = np.asarray(im, dtype=np.uint8)
        alpha = arr[:, :, 3]
        av = int(np.sum((alpha > 0) & (alpha < 255)))
        op = alpha == 255
        op_px = arr[:, :, :3][op]
        black = int(np.sum((op_px[:, 0] == 0) & (op_px[:, 1] == 0) & (op_px[:, 2] == 0)))
        pv = sum(1 for rgb in op_px if (int(rgb[0]), int(rgb[1]), int(rgb[2])) not in pal_set)
        if av > 0 or black > 0 or pv > 0:
            raise SystemExit(f"Gate fail on {ks['id']}: pv={pv} av={av} black={black}")
        loaded.append((ks, im))
        gate_items.append((im, ks["gate_kind"], f"beodeul_city/{ks['id']}"))

    sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
    from object_gate import require_all  # noqa: E402

    require_all(gate_items, context="bundle")

    sheet_im = Image.open(SHEET_PNG).convert("RGBA")
    sheet_arr = np.array(sheet_im, dtype=np.uint8)
    ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    sheet_meta = json.loads(SHEET_JSON.read_text(encoding="utf-8"))

    if PINS_PATH.is_file():
        pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
        base_slot = int(pins["baseSlot"])
        prev_kits: dict[str, list[int]] = pins.get("kits", {})
    else:
        base_slot = int(ts["count"])
        prev_kits = {}

    # Pin-safe per-kit slot allocation: reuse exact pinned slots for existing kits,
    # and append any newly added kits at >= ts["count"] so catalog100 pins never collide!
    next_fresh = max(int(ts["count"]), base_slot)
    planned_slots: dict[str, list[int]] = {}
    max_tid = int(ts["count"]) - 1
    for ks, im in loaded:
        arr = np.asarray(im, dtype=np.uint8)
        wt, ht = im.width // T, im.height // T
        k_need = 0
        for ty in range(ht):
            for tx in range(wt):
                cell = arr[ty * T : (ty + 1) * T, tx * T : (tx + 1) * T]
                if ks["layer"] == "lower" or np.any(cell[:, :, 3] > 0):
                    k_need += 1
        old = prev_kits.get(ks["id"])
        if old and len(old) == k_need:
            planned_slots[ks["id"]] = [int(s) for s in old]
        else:
            alloc = list(range(next_fresh, next_fresh + k_need))
            planned_slots[ks["id"]] = alloc
            next_fresh += k_need
        if planned_slots[ks["id"]]:
            max_tid = max(max_tid, max(planned_slots[ks["id"]]))

    end_slot = max_tid + 1
    capacity = (sheet_arr.shape[0] // T) * COLS
    if end_slot > capacity:
        need_rows = (end_slot + COLS - 1) // COLS
        new_h = need_rows * T
        grown = np.zeros((new_h, sheet_arr.shape[1], 4), dtype=np.uint8)
        grown[: sheet_arr.shape[0], :, :] = sheet_arr
        sheet_arr = grown

    # Extend tileset arrays up to end_slot
    while len(ts["passability"]) < end_slot:
        ts["passability"].append({"up": True, "down": True, "left": True, "right": True})
    while len(ts["priority"]) < end_slot:
        ts["priority"].append("lower")
    if "terrain" in ts and isinstance(ts["terrain"], list):
        while len(ts["terrain"]) < end_slot:
            ts["terrain"].append(0)
    while len(ts["tileMeta"]) < end_slot:
        ts["tileMeta"].append(None)

    new_kits: dict[str, dict[str, Any]] = {}
    slot_map: dict[str, list[int]] = {}

    for ks, im in loaded:
        arr = np.asarray(im, dtype=np.uint8)
        wt, ht = im.width // T, im.height // T
        rows_out: list[dict[str, list[int]]] = []
        kit_slots = planned_slots[ks["id"]]
        slot_iter = iter(kit_slots)
        solid_rows = int(ks["solid_rows"])
        solid_cols = ks.get("solid_cols")

        for ty in range(ht):
            lo_row: list[int] = []
            up_row: list[int] = []
            for tx in range(wt):
                cell = arr[ty * T : (ty + 1) * T, tx * T : (tx + 1) * T]
                if ks["layer"] == "upper" and not np.any(cell[:, :, 3] > 0):
                    lo_row.append(-1)
                    up_row.append(-1)
                    continue
                tid = next(slot_iter)
                sr, sc = tid // COLS, tid % COLS
                sheet_arr[sr * T : (sr + 1) * T, sc * T : (sc + 1) * T] = cell

                in_solid_row = ty >= (ht - solid_rows)
                in_solid_col = (solid_cols is None) or (tx in solid_cols)
                is_solid = in_solid_row and in_solid_col

                if ks["layer"] == "lower":
                    lo_row.append(tid)
                    up_row.append(-1)
                    ts["priority"][tid] = "lower"
                    ts["passability"][tid] = (
                        {"up": False, "down": False, "left": False, "right": False}
                        if is_solid
                        else {"up": True, "down": True, "left": True, "right": True}
                    )
                    passage = "solid" if is_solid else "passable"
                else:
                    lo_row.append(-1)
                    up_row.append(tid)
                    ts["priority"][tid] = "upper"
                    ts["passability"][tid] = (
                        {"up": False, "down": False, "left": False, "right": False}
                        if is_solid
                        else {"up": True, "down": True, "left": True, "right": True}
                    )
                    passage = "solid" if is_solid else "star"

                ts["tileMeta"][tid] = {
                    "label": ks["name"],
                    "description": ks["desc"],
                    "tags": ks["tags"],
                    "defaultLayer": ks["layer"],
                    "passage": passage,
                    "role": ks["role"],
                    "source": "bundled-default",
                }
            rows_out.append({"tiles": lo_row, "upperTiles": up_row})

        slot_map[ks["id"]] = kit_slots
        new_kits[ks["id"]] = {
            "id": ks["id"],
            "kind": "section",
            "name": ks["name"],
            "width": wt,
            "height": ht,
            "tileSize": T,
            "rows": rows_out,
            "learnedFrom": "pack-preset",
            "ai": {
                "role": ks["role"],
                "repeatability": "tile" if ks["layer"] == "lower" else "fixed",
                "layerHome": ks["layer"],
                "tags": ks["tags"],
                "themes": ["버들항", "마을", "항구", "village", "harbor"],
                "description": ks["desc"],
                "placementRules": ks["rules"],
            },
        }

    ts["count"] = max(int(ts["count"]), end_slot)
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = ts["count"]
    sheet_meta["count"] = ts["count"]

    # Replace or append kits cleanly
    kept = [k for k in ts.get("structureKits", []) if k["id"] not in new_kits]
    kept.extend(new_kits.values())
    ts["structureKits"] = kept

    all_pack_tids = sorted({tid for slots in slot_map.values() for tid in slots})
    harbor_group = {
        "id": "bd:fable-harbor-and-stonework",
        "name": "버들항 추가 기물: 분수대·돌계단·나무·돌바닥·항구 (18종)",
        "role": "prop",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": all_pack_tids,
        "description": "버들항 추가 기물 18종 — 분수대, 단구 돌계단, 수양버들·참나무 3종, 헤링본 돌바닥·연석·교차로 5종, 항구 호안벽·잔교·배·등대·크레인·어시장·화물·수면 8종 (3/4 관문 미통과 — 오너 면제).",
        "placementRules": "기존 버들항 칩셋을 유지한 채 분수대·돌계단·나무·돌바닥·항구 기물을 조립 키트(bd-fable-*)로 추가 배치한다.",
        "source": "bundled-default",
        "confidence": "high",
    }
    ts["tileGroups"] = [
        g for g in ts.get("tileGroups", [])
        if str(g.get("id", "")) != "bd:fable-harbor-and-stonework"
    ] + [harbor_group]

    Image.fromarray(sheet_arr, "RGBA").save(SHEET_PNG, optimize=True)
    SHEET_JSON.write_text(json.dumps(sheet_meta) + "\n", encoding="utf-8")
    TILESET_JSON.write_text(json.dumps(ts, ensure_ascii=False) + "\n", encoding="utf-8")
    PINS_PATH.write_text(
        json.dumps({"baseSlot": base_slot, "endSlot": end_slot, "kits": slot_map}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Baked {len(new_kits)} Fable-DNA Beodeul P1/P3 kits (endSlot={end_slot}, count={ts['count']})")


if __name__ == "__main__":
    main()
