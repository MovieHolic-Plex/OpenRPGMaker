#!/usr/bin/env python3
"""Slice & bake wizarding-ogv2-v5 modular building parts + 42 assembled houses into wizarding_world."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "jp-city"))
import bake_lib as BL  # noqa: E402
from pack_wizarding_v5 import ITEMS_META, PIECES_DIR as V5_PIECES_DIR  # noqa: E402
from house_recipes_v5 import V5ModularBank, HOUSE_RECIPES_42, assemble_house_recipe  # noqa: E402

T = 16
V5_WAIVER_BATCH_ID = "owner-ogv2-wizarding-v5-modular-houses-2026-11-30"
HOUSE_PARTS_OUT = ROOT / "src" / "assets" / "wizardingHouseParts.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}


def verify_v5_gate_items(check_gate_fn) -> None:
    for pid, _ko, _stype, gkind, _place, _tags, _desc in ITEMS_META:
        check_gate_fn(V5_PIECES_DIR / f"{pid}.png", gkind, pid)


def _cell_sha16(im: Image.Image) -> str:
    normed = BL.norm(im)
    return hashlib.sha256(normed.tobytes()).hexdigest()[:16]


def bake_v5_sections(
    *,
    alloc_slot,
    new_kits: list[dict],
    new_groups: list[dict],
    expected_kits: dict[str, Image.Image],
    dry: bool = False,
) -> dict[str, object]:
    bank = V5ModularBank()

    mod_walls_tids: list[int] = []
    mod_roofs_tids: list[int] = []
    mod_facades_tids: list[int] = []
    mod_houses_tids: list[int] = []

    parts_export: dict[str, object] = {
        "version": 1,
        "tilesetId": "wizarding_world",
        "walls": {},
        "jetty": [],
        "parapet": [],
        "roofs": {},
        "stamps": {},
        "forecourts": {},
        "houses": [],
    }

    # 1) Raw Modular Wall Sheets -> lower SOLID
    wall_names_ko = {
        "gothic-ashlar": "고딕 석회암 성벽",
        "tudor-cream": "튜더 크림 반목조벽",
        "dark-brick": "마법 상점가 적벽돌벽",
        "slate-tower": "고원 청회색 점판암벽",
        "glass-conservatory": "연철 유리온실 외벽",
    }
    for wkey, wgrid in bank.walls.items():
        ko = wall_names_ko[wkey]
        rows_ids: list[list[int]] = []
        for ry, row_imgs in enumerate(wgrid):
            r_ids: list[int] = []
            for cx, cim in enumerate(row_imgs):
                tid = alloc_slot(
                    f"wzv5:wall:{wkey}:{ry}_{cx}",
                    cim,
                    SOLID,
                    "lower",
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 조립식 외벽 모듈 칸. (3/4 관문 미통과 — 오너 면제 {V5_WAIVER_BATCH_ID})",
                        "role": "wall",
                        "passage": "solid",
                        "defaultLayer": "lower",
                        "tags": ["wizarding", "외벽", "모듈집", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx in (1, 2) else "fixed",
                    },
                )
                mod_walls_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["walls"][wkey] = rows_ids  # type: ignore[index]

    # Jetty beam band (3x1 lower SOLID)
    jetty_ids: list[int] = []
    for cx, cim in enumerate(bank.jetty):
        tid = alloc_slot(
            f"wzv5:band:jetty:{cx}",
            cim,
            SOLID,
            "lower",
            {
                "label": f"튜더 2층 돌출 코벨보 ({cx+1}/3)",
                "description": f"상층 돌출 목조 코벨 받침 띠장 모듈. (3/4 관문 미통과 — 오너 면제 {V5_WAIVER_BATCH_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "lower",
                "tags": ["wizarding", "외벽", "돌출보", "모듈집"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if cx == 1 else "fixed",
            },
        )
        mod_walls_tids.append(tid)
        jetty_ids.append(tid)
    parts_export["jetty"] = jetty_ids

    # Walkable forecourt tiles (reuse content-pinned lower PASS slots)
    for fkey, fim, fko in (
        ("stone", bank.forecourt_stone, "건물 중정 판석 마당"),
        ("snow", bank.forecourt_snow, "건물 중정 눈길 조약돌 마당"),
    ):
        ftid = alloc_slot(
            f"wzv5:forecourt:{fkey}",
            fim,
            PASS,
            "lower",
            {
                "label": fko,
                "description": f"다중 날개(L·ㄷ) 건물 앞마당 통행 바닥 칸 — {fko}.",
                "role": "terrain",
                "passage": "passable",
                "defaultLayer": "lower",
                "tags": ["wizarding", "안뜰", "모듈집", fko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            },
        )
        parts_export["forecourts"][fkey] = ftid  # type: ignore[index]

    # 2) Raw Modular Roof Sheets -> row 0 ridges/gable-peaks on upper (PASS), opaque slopes/eaves/valleys on lower (SOLID)
    roof_names_ko = {
        "slate": "청석 슬레이트 지붕",
        "amethyst": "자수정 보라 기와 지붕",
        "verdigris": "청록 동판 파티나 지붕",
        "crimson": "진홍 테라코타 기와 지붕",
        "mint": "세이지 민트 상점 지붕",
        "snow-slate": "설원 눈 덮인 슬레이트 지붕",
        "snow-timber": "설원 눈 덮인 목재 기와 지붕",
        "glass-arch": "연철 유리온실 아치 지붕",
    }
    for rkey, rgrid in bank.roofs.items():
        ko = roof_names_ko[rkey]
        rows_ids = []
        for ry, row_imgs in enumerate(rgrid):
            r_ids = []
            for cx, cim in enumerate(row_imgs):
                is_top_ridge = ry == 0
                tid = alloc_slot(
                    f"wzv5:roof:{rkey}:{ry}_{cx}",
                    cim,
                    PASS if is_top_ridge else SOLID,
                    "upper" if is_top_ridge else "lower",
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 조립식 지붕 모듈 칸. (3/4 관문 미통과 — 오너 면제 {V5_WAIVER_BATCH_ID})",
                        "role": "roof",
                        "passage": "passable" if is_top_ridge else "solid",
                        "defaultLayer": "upper" if is_top_ridge else "lower",
                        **({"layerBacking": "none"} if is_top_ridge else {}),
                        "tags": ["wizarding", "지붕", "모듈집", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx == 1 else "fixed",
                    },
                )
                if is_top_ridge:
                    mod_facades_tids.append(tid)
                else:
                    mod_roofs_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["roofs"][rkey] = rows_ids  # type: ignore[index]

    # 3) 18 Standalone Swappable Facade & Roof Addon Stamps (upper layer kits + parts_export["stamps"])
    meta_by_id = {m[0]: m for m in ITEMS_META}
    for skey, sim in bank.stamps.items():
        pid = f"wz-v5-{skey}"
        _pid, ko, _stype, _gkind, _place, tags, desc = meta_by_id[pid]
        sw, sh = sim.width // T, sim.height // T
        expected_kits[pid] = sim
        krows = []
        stamp_grid: list[list[int]] = []
        for ry in range(sh):
            ups: list[int] = []
            for rx in range(sw):
                cell = sim.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    ups.append(-1)
                    continue
                is_over = skey.startswith(("roof-chimney-", "roof-dormer", "turret-")) and ry == 0
                tid = alloc_slot(
                    f"wzv5:stamp:{skey}:{rx},{ry}",
                    cell,
                    PASS if is_over else SOLID,
                    "upper",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {V5_WAIVER_BATCH_ID})",
                        "role": "building" if skey.startswith(("door-", "bay-", "turret-", "parapet-")) else "prop",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": ["wizarding", "파사드", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                mod_facades_tids.append(tid)
                ups.append(tid)
            krows.append({"tiles": [-1] * sw, "upperTiles": ups})
            stamp_grid.append(ups)
        parts_export["stamps"][skey] = stamp_grid  # type: ignore[index]
        if skey == "parapet-crenel":
            parts_export["parapet"] = stamp_grid[0]

        new_kits.append({
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": sw,
            "height": sh,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} ({sw}×{sh}칸 교체형 파사드·지붕 파츠). {desc} — 3/4 관문 미통과 — 오너 면제({V5_WAIVER_BATCH_ID}).",
                "placementRules": "조립식 외벽·지붕(lower) 위의 상위 레이어(upper)에 겹쳐 찍어 창문·쇼윈도·문·포탑·굴뚝을 조합한다.",
                "tags": ["wizarding", "modular-part", *tags, ko],
                "role": "building" if skey.startswith(("door-", "bay-", "turret-", "parapet-")) else "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["마법 학교"],
                "origin": "ai",
                "confidence": "high",
            },
        })

    # 4) 42 Pre-Assembled Combinatorial Houses/Shops/Mansions/Castles/Conservatories (deduplicated cells!)
    for recipe in HOUSE_RECIPES_42:
        ah = assemble_house_recipe(recipe, bank)
        W, H = recipe.w, recipe.h
        expected_kits[recipe.id] = ah.image
        krows = []
        for ry in range(H):
            los = [-1] * W
            ups = [-1] * W
            for rx in range(W):
                cell = ah.image.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                if (rx, ry) in ah.forecourt_cells:
                    fkey = "snow" if recipe.roof.startswith("snow-") else "stone"
                    los[rx] = int(parts_export["forecourts"][fkey])  # type: ignore[index]
                    continue
                is_over = ry in ah.overhead_rows
                sha16 = _cell_sha16(cell)
                pin_key = f"wzv5:hcell:{'o' if is_over else 's'}:{sha16}"
                tid = alloc_slot(
                    pin_key,
                    cell,
                    PASS if is_over else SOLID,
                    "upper",
                    {
                        "label": f"{recipe.ko} ({rx+1},{ry+1})",
                        "description": f"{recipe.desc} (3/4 관문 미통과 — 오너 면제 {V5_WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": ["wizarding", "building", *recipe.tags, recipe.ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                mod_houses_tids.append(tid)
                ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        new_kits.append({
            "id": recipe.id,
            "kind": "section",
            "name": recipe.ko,
            "width": W,
            "height": H,
            "tileSize": 16,
            "rows": krows,
            "parts": [{
                "id": "door",
                "kind": "entrance",
                "dx": ah.door_dx,
                "dy": ah.door_dy,
                "w": ah.door_w,
                "h": 1,
                "note": "출입구",
            }],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{recipe.ko} {W}×{H}칸(모듈 조립 건물). {recipe.desc} — 3/4 관문 미통과 — 오너 면제({V5_WAIVER_BATCH_ID}).",
                "placementRules": "마법 아카데미·상점가·설원 마을 야외 건물 키트. 출입문 바로 아래 접근칸을 길로 연결한다.",
                "tags": ["wizarding", "building", "modular-house", *recipe.tags, recipe.ko],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["마법 학교"],
                "origin": "ai",
                "confidence": "high",
                "access": [{"dx": ah.door_dx + k, "dy": H if (ah.door_dy + 1 < H and not ah.forecourt_cells) else (ah.door_dy + 1)} for k in range(ah.door_w)],
            },
        })
        parts_export["houses"].append({  # type: ignore[attr-defined]
            "id": recipe.id,
            "name": recipe.ko,
            "shape": recipe.shape,
            "width": W,
            "height": H,
            "wall": recipe.wall,
            "roof": recipe.roof,
            "snow": recipe.roof.startswith("snow-"),
            "doorDx": ah.door_dx,
            "doorDy": ah.door_dy,
            "doorW": ah.door_w,
            "tags": recipe.tags,
        })

    new_groups.append({
        "id": "wz:wz-v5-mod-walls",
        "name": "마법 아카데미·상점가 v5 조립식 외벽·돌출보·온실벽",
        "role": "wall",
        "defaultLayer": "lower",
        "layerHome": "lower",
        "tileIds": sorted(set(mod_walls_tids)),
        "description": "석회암·튜더 반목조·적벽돌·점판암 외벽 9슬라이스, 2층 코벨 돌출보, 유리온실 외벽 모듈 칸 모음.",
        "placementRules": "하위 레이어(lower)에 외벽과 기단을 원하는 폭·층수로 칠한 뒤 상위 레이어에 창·문을 얹는다.",
        "source": "bundled-default",
        "confidence": "high",
    })
    new_groups.append({
        "id": "wz:wz-v5-mod-roofs",
        "name": "마법 아카데미·상점가 v5 조립식 지붕·박공·골이음",
        "role": "roof",
        "defaultLayer": "lower",
        "layerHome": "lower",
        "tileIds": sorted(set(mod_roofs_tids)),
        "description": "슬레이트·자수정·청록동판·진홍·민트·설원·유리아치 지붕 경사면, 처마, 정면 삼각 박공, L·T·ㄷ 날개 골이음 칸 모음.",
        "placementRules": "하위 레이어(lower)에 지붕 몸체·처마·날개 골이음을 칠하고 용마루·굴뚝·도머창은 상위 레이어에 얹는다.",
        "source": "bundled-default",
        "confidence": "high",
    })
    new_groups.append({
        "id": "wz:wz-v5-mod-facades",
        "name": "마법 아카데미·상점가 v5 조립식 용마루·창문·쇼윈도·문·포탑",
        "role": "building",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(mod_facades_tids)),
        "description": "지붕 용마루, 고딕/튜더 창문, 마도서·물약·과자·마도구 돌출 쇼윈도, 출입문, 도머창, 굴뚝, 원형 고깔 포탑, 흉벽, 무문자 간판 칸 모음.",
        "placementRules": "상위 레이어(upper)에서 외벽·지붕 위에 자유롭게 조합해 수십 종의 맞춤형 건물을 완성한다.",
        "source": "bundled-default",
        "confidence": "high",
    })
    new_groups.append({
        "id": "wz:wz-v5-modular-houses",
        "name": "마법 아카데미·상점가 v5 완성 조립 집·성채·온실 42종",
        "role": "building",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(mod_houses_tids)),
        "description": "타일 조립 키트로 완성된 골목 상점·설원 여관·연립 테라스·L/ㄴ/T/ㄷ 다중 날개 저택·쌍포탑 성채·유리온실 42종 건물 칸 모음.",
        "placementRules": "건물 프리팹(wz-v5-house-01 ~ wz-v5-house-42) 단위로 찍거나 wizardingHouseKit 조립기로 변형한다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    if not dry:
        HOUSE_PARTS_OUT.write_text(json.dumps(parts_export, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    return {
        "v5_addon_kits": len(bank.stamps),
        "v5_houses": len(HOUSE_RECIPES_42),
        "v5_unique_house_cells": len(set(mod_houses_tids)),
    }
