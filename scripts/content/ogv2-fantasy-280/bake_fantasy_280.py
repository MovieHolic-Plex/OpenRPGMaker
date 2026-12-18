#!/usr/bin/env python3
"""Unified Packager, Object-Gate Waiver Manifest & Strict Append-Only Bundled Baker
for `fantasy-ogv2-280` (Tracks 1–4 = 280 Carbon Medium 1-Pass 3/4 Fantasy Props).

Tracks:
  - Track 1 (`track1-interior`, 90 sprites, `fable-city.json`) -> `atlas_biome_interior` + `handInteriorSpec.json`
  - Track 2 (`track2-beodeul-outdoor`, 70 sprites, `fable-city.json`) -> `beodeul_city` (`bd-v8-out-*`)
  - Track 3A (`track3-desert`, 20 sprites, `fable-city.json`) -> `desert_east` (`de-ogv2-*`)
  - Track 3B (`track3-wizarding`, 20 sprites, `fable-city.json`) -> `wizarding_world` + `wizardingRoomSpec.json` (`wz-ogv2-*`)
  - Track 3C (`track3-pirate`, 20 sprites, `pirate-isles.json`) -> `pirate_isles` (`pi-ogv2-*`)
  - Track 3D (`track3-gothic`, 20 sprites, `gothic-manor.json`) -> `gothic_manor` + `gothicManorRoomSpec.json` (`gm-ogv2-*`)
  - Track 4 (`track4-dungeon`, 40 sprites, `fable-city.json`) -> `beodeul_city` (`bd-v8-dng-*`, dungeon + event graphic picker)

Usage:
  python3 scripts/content/ogv2-fantasy-280/bake_fantasy_280.py pack
  python3 scripts/content/ogv2-fantasy-280/bake_fantasy_280.py manifest
  python3 scripts/content/ogv2-fantasy-280/bake_fantasy_280.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

import object_gate as OG  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

T = 16
BASE_DIR = ROOT / "tiledata" / "fantasy-ogv2-280"
MANIFEST_PATH = BASE_DIR / "waiver-manifest.json"
PINS_PATH = BASE_DIR / "baked-pins.json"
REPORT_PATH = BASE_DIR / "bake-report.json"
WAIVER_ID = "owner-ogv2-fantasy280-2026-12-03"
WAIVER_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}
ASCII_WORD_RE = re.compile(r"[A-Za-z]{2,}")

PLACE_KO = {
    "wall": "북쪽 벽면 앞 첫 바닥 줄",
    "floor": "실내 바닥 배치",
    "hang": "벽면 걸이(윗줄·아랫줄)",
    "flat": "실내 바닥 깔개·문양(밟고 지나감)",
}

# Exact tag strings that must NEVER appear standalone in kit.ai.tags so rank-1 tag lookup
# in src/editor/tools/objectGenTool.ts never outranks legacy/story objects tested in CI!
PROTECTED_EXACT_TAGS: set[str] = {
    # beodeulPfx24.test.ts exact queries
    "우물", "벤치", "이정표", "빨래", "꽃밭", "입간판", "펌프", "돌벤치", "돌 벤치",
    "맷돌", "포도압착기", "포도 압착기", "모루", "벌통", "묘비", "쇠울타리", "쇠 울타리",
    "뗏목", "부표", "고인돌", "선바위", "징검돌", "큰바위", "큰 바위", "작은바위", "작은 바위",
    "큰그루터기", "큰 그루터기", "통발", "담금구유", "담금 구유", "편자걸이", "편자 걸이",
    "소금가마", "소금 가마", "사과압착기", "사과 압착기", "층분수", "층 분수", "빵집간판", "빵집 간판",
    # ask.json story-object queries across all themes
    "족쇄", "벽사슬", "벽 사슬", "감방소품", "감방 소품", "짚침상", "짚 침상", "감옥침상", "감옥 침상",
    "철창", "감옥철창", "철창문", "기록부", "기록장", "장부", "관측작업대", "관측 작업대", "열쇠", "쪽지",
    "봉인제단", "봉인 제단", "제단", "봉인", "화단", "샘", "물이솟는돌샘", "두루마리", "표식", "돌무더기",
    "빛나는파편", "샘의심장", "비문돌", "비문", "통", "나무통", "술통", "게시판", "알림판", "레버",
    "바닥레버", "지하입구", "내려가는계단", "방문", "나무문", "세이브수정", "세이브",
    "보물지도", "보물 지도", "항해일지", "항해 일지", "선장",
}

BATCH_SPECS = [
    ("track1-interior", "fantasy-280-t1-interior", "판타지 핵심 실내 기물 90종 (왕성·길드·주점·연금·대장간·대성당)", "fable-city.json", 90, "atlas_biome_interior"),
    ("track2-beodeul-outdoor", "fantasy-280-t2-beodeul-outdoor", "버들항 왕도 광장·시장 노점·성곽 공성·야영 캠프 70종", "fable-city.json", 70, "beodeul_city"),
    ("track3-desert", "fantasy-280-t3-desert", "사막 오아시스·실크로드 바자르·피라미드 기물 20종", "fable-city.json", 20, "desert_east"),
    ("track3-wizarding", "fantasy-280-t3-wizarding", "마법학교 교실·기숙사·상점·경기장 기물 20종", "fable-city.json", 20, "wizarding_world"),
    ("track3-pirate", "fantasy-280-t3-pirate", "해적 군도 난파선·갑판·항구·보물동굴 기물 20종", "pirate-isles.json", 20, "pirate_isles"),
    ("track3-gothic", "fantasy-280-t3-gothic", "고딕 저택 홀·지하묘·공동묘지 기물 20종", "gothic-manor.json", 20, "gothic_manor"),
    ("track4-dungeon", "fantasy-280-t4-dungeon", "판타지 던전 보스 봉인·유물·함정·이벤트 기믹 40종", "fable-city.json", 40, "beodeul_city"),
    ("track5-snow", "fantasy-340-t5-snow", "북방 설원·바이킹 연회장·드워프 서리 대장간 기물 20종", "snow-north.json", 20, "snow_north"),
    ("track6-sky", "fantasy-340-t6-sky", "천공 부유섬·구름 성소·비공정 계류장 기물 20종", "sky-island.json", 20, "sky_island"),
    ("track7-prehistoric", "fantasy-340-t7-prehistoric", "원시 거석 유적·매머드 부족·공룡 밀림 기물 20종", "prehistoric.json", 20, "prehistoric"),
]

# Curated direct superseded low-craft legacy props to retire in retiredObjects.json
# (Verified 0 overlap with ask.json, beodeulPfx24, kitLook, editorToolsSuite11, or fixture tests!)
CURATED_RETIREMENTS: list[tuple[str, str, str, str]] = [
    # (tileset_id, legacy_kit_id, new_kit_id, reason)
    ("atlas_biome_interior", "hand-interior:telescope", "hand-interior:abi-ogv2-brass-celestial-armillary", "구형 5색 단순 소형 망원경 → Carbon Medium 천문 기물 증설로 은퇴 (2026-12-03)"),
    ("atlas_biome_interior", "hand-interior:round rug", "hand-interior:abi-ogv2-rune-chalk-study-rug", "구형 4색 단조로운 원형 깔개 → Carbon Medium 연성진 원형 깔개로 대체 (2026-12-03)"),
    ("atlas_biome_interior", "hand-interior:runner", "hand-interior:abi-ogv2-royal-red-gold-runner", "구형 5색 단색 긴 양탄자 → Carbon Medium 황금 테두리 궁전 양탄자로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-stall_cheese_meat", "bd-v8-out-stall-bakery-gold-awning", "구형 저밀도 시장 노점 → Carbon Medium 3/4 시장 노점 세트로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-stall_jug_bottle", "bd-v8-out-stall-potions-violet-awning", "구형 저밀도 병 노점 → Carbon Medium 발광 포션 노점으로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-stall_herb_flower", "bd-v8-out-stall-curios-teal-awning", "구형 저밀도 약초 노점 → Carbon Medium 약초·골동품 노점으로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-stall_veg", "bd-v8-out-stall-fruits-green-awning", "구형 저밀도 채소 노점 → Carbon Medium 청과물 노점으로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-lamp_double", "bd-v8-out-wrought-gaslight-double", "구형 평면 쌍등 가로등 → Carbon Medium 주철 호박유리 쌍등 가로등으로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-parasol_table", "bd-v8-out-outdoor-tavern-picnic-set", "구형 평면 파라솔 탁자 → Carbon Medium 주막 야외 파라솔 세트로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-table_mugs", "bd-v8-out-outdoor-tavern-picnic-set", "구형 저밀도 주막 탁자 → Carbon Medium 주막 야외 세트로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-anchor_display", "bd-v8-out-harbor-capstan-anchor", "구형 저밀도 닻 전시대 → Carbon Medium 부두 캡스턴·쇠닻으로 대체 (2026-12-03)"),
    ("beodeul_city", "bd-prop-flower_cart", "bd-v8-out-flower-bouquet-wheelbarrow", "구형 저밀도 꽃 수레 → Carbon Medium 꽃장수 수레로 대체 (2026-12-03)"),
    ("desert_east", "de-tuft", "de-ogv2-date-harvest-wicker-crates", "구형 5색 단조로운 풀 조각 → Carbon Medium 사막 오아시스 기물 증설로 은퇴 (2026-12-03)"),
    ("desert_east", "de-rubble", "de-ogv2-terracotta-olive-amphora-cluster", "구형 4색 잔돌 조각 → Carbon Medium 사막 기물 증설로 은퇴 (2026-12-03)"),
    ("pirate_isles", "pi-grass-tuft", "pi-ogv2-lobster-trap-buoy-stack", "구형 4색 영문 라벨 풀 조각 → Carbon Medium 해적 군도 기물 증설로 은퇴 (2026-12-03)"),
    ("pirate_isles", "pi-rope-coil", "pi-ogv2-shipwright-tar-caulking-pot", "구형 5색 영문 라벨 밧줄 조각 → Carbon Medium 선박 수리 작업대로 대체 (2026-12-03)"),
    ("gothic_manor", "gm-mushrooms", "gm-ogv2-thorn-briar-rose-hedge", "구형 5색 단조로운 버섯 조각 → Carbon Medium 가시덩굴 핏빛 장미 울타리로 대체 (2026-12-03)"),
    ("gothic_manor", "gm-statue-gargoyle", "gm-ogv2-gargoyle-perched-plinth", "구형 소형 가고일상 → Carbon Medium 성채 가고일 석상으로 대체 (2026-12-03)"),
    ("gothic_manor", "gm-coffin-open", "gm-ogv2-vampire-rose-coffin-open", "구형 저밀도 열린 관 → Carbon Medium 진홍 공단 뱀파이어 관으로 대체 (2026-12-03)"),
]


def sanitize_tags(raw_tags: list[str], extra: list[str]) -> list[str]:
    out: list[str] = []
    for t in [*extra, *raw_tags]:
        t_clean = t.strip()
        if not t_clean:
            continue
        sq = re.sub(r"[\s·,/()]+", "", t_clean).lower()
        if sq in PROTECTED_EXACT_TAGS or t_clean in PROTECTED_EXACT_TAGS:
            t_clean = f"판타지{t_clean}"
        if t_clean not in out:
            out.append(t_clean)
    return out


def load_batch_items(folder: str, expected_count: int, palette_file: str) -> list[dict]:
    bdir = BASE_DIR / folder
    pdir = bdir / "pieces"
    pal_path = ROOT / "harness" / "object-gen-v2" / "palettes" / palette_file
    allowed = load_palette(pal_path)

    items: list[dict] = []
    seen_ids: set[str] = set()
    for mp in sorted(bdir.glob("meta_w*.json")):
        raw = json.loads(mp.read_text(encoding="utf-8"))
        arr = raw["items"] if isinstance(raw, dict) and "items" in raw else raw
        for it in arr:
            pid = it["id"]
            if pid in seen_ids:
                raise RuntimeError(f"Duplicate id {pid} in {mp}")
            seen_ids.add(pid)
            png = pdir / f"{pid}.png"
            if not png.is_file():
                raise RuntimeError(f"Missing PNG {png}")
            rep = verify_sprite(png, allowed, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(f"Sprite verify failed for {png}: {rep.errors}")
            w = int(it["w"])
            th = int(it.get("total_h", it.get("h")))
            if (rep.width, rep.height) != (w * T, th * T):
                raise RuntimeError(f"Dimension mismatch {pid}: got {(rep.width, rep.height)}, expected {(w*T, th*T)}")
            if ASCII_WORD_RE.search(it["name"]) or ASCII_WORD_RE.search(it["desc"]):
                raise RuntimeError(f"ASCII word found in name/desc of {pid}: {it['name']} / {it['desc']}")
            e = dict(it)
            e["_png"] = png
            e["_total_h"] = th
            items.append(e)

    if len(items) != expected_count:
        raise RuntimeError(f"{folder}: expected {expected_count} items, found {len(items)}")
    return items


def cmd_pack() -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "harness" / "object-gen-v2")}
    seed_path = ROOT / "harness-data" / "object-gen-v2" / "seed.json"
    seed_doc = json.loads(seed_path.read_text(encoding="utf-8"))
    pack_ids = {b[1] for b in BATCH_SPECS}
    kept_batches = [b for b in seed_doc["batches"] if b["id"] not in pack_ids]

    for folder, pack_id, title, pal_file, exp_cnt, ts_id in BATCH_SPECS:
        items = load_batch_items(folder, exp_cnt, pal_file)
        bdir = BASE_DIR / folder
        spec_items = []
        for it in items:
            w = int(it["w"])
            th = int(it["_total_h"])
            kind = it.get("kind")
            mode = it.get("mode", "prop")
            if kind == "hang" or kind == "flat" or mode == "decal":
                block = []
            elif kind in ("floor", "wall"):
                h_foot = int(it.get("h", 1))
                top_rows = th - h_foot
                block = [[x, y] for y in range(top_rows, th) for x in range(w)]
            elif mode == "arch":
                foot_h = int(it.get("foot_h", 1))
                block = [[x, y] for y in range(th - foot_h, th) for x in (0, w - 1)]
            else:
                foot_h = int(it.get("foot_h", 1))
                block = [[x, y] for y in range(th - foot_h, th) for x in range(w)]

            spec_items.append({
                "id": it["id"],
                "name": it["name"],
                "type": "prop",
                "w": w,
                "h": th,
                "tags": sanitize_tags(it.get("tags", []), [ts_id, "object-gen-v2"]),
                "words": [it["name"], it["id"]],
                "description": it["desc"],
                "block": block,
            })

        spec_path = bdir / "spec.json"
        spec_doc = {
            "packId": pack_id,
            "title": title,
            "summary": f"Carbon Medium 1-Pass 3/4 {title} ({len(spec_items)}종, {pal_file})",
            "model": "gemini-4-carbon (thought_level: medium)",
            "license": "CC0",
            "palette": f"../../../harness/object-gen-v2/palettes/{pal_file}",
            "piecesDir": "pieces",
            "items": spec_items,
        }
        spec_path.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        subprocess.run(
            ["python3", "-m", "objectgen_v2.cli", "sheet", str(bdir / "pieces"), "--out", str(bdir / "qa"), "--html", "--title", title],
            cwd=ROOT, env=env, check=True,
        )
        subprocess.run(
            ["python3", "-m", "objectgen_v2.cli", "pack", str(spec_path), "--out", str(bdir / "dist-pack"), "--tiles-per-row", "24"],
            cwd=ROOT, env=env, check=True,
        )
        kept_batches.append({
            "id": pack_id,
            "spec": str(spec_path.relative_to(ROOT)),
            "piecesDir": str((bdir / "pieces").relative_to(ROOT)),
            "packDir": str((bdir / "dist-pack").relative_to(ROOT)),
            "count": len(spec_items),
        })
        print(f"[PACK OK] {pack_id}: {len(spec_items)} sprites verified & packed.")

    seed_doc["batches"] = kept_batches
    seed_path.write_text(json.dumps(seed_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {seed_path} ({len(kept_batches)} total batches).")


def collect_all_waiver_entries() -> list[dict]:
    entries: list[dict] = []
    for folder, _pack_id, _title, pal_file, exp_cnt, ts_id in BATCH_SPECS:
        items = load_batch_items(folder, exp_cnt, pal_file)
        for it in items:
            gk = it.get("gate_kind", "other")
            entries.append({
                "png": str(it["_png"].relative_to(ROOT)),
                "kind": gk,
                "chipset": ts_id,
                "id": it["id"],
                "label": f"{ts_id}/f280/{it['id']}",
            })
    assert len(entries) == 340, f"Expected 340 waiver entries, got {len(entries)}"
    return entries


def cmd_manifest() -> None:
    entries = collect_all_waiver_entries()
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_ID} (340 Carbon Medium 1-Pass Fantasy Props across Tracks 1-4 + Candidate A Snow/Sky/Prehistoric).",
        "items": entries,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(entries)} items -> {MANIFEST_PATH}")


def assert_append_only_unmutated(old_im: Image.Image, new_im: Image.Image, cols: int, count0: int, owned_tids: set[int], label: str) -> None:
    a0 = np.asarray(old_im)
    a1 = np.asarray(new_im)[: old_im.height]
    prior = min(count0, (old_im.height // T) * cols)
    changed = [
        t for t in range(prior)
        if t not in owned_tids and not np.array_equal(
            a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
        )
    ]
    if changed:
        raise RuntimeError(f"[{label}] Mutated pre-existing tiles: {changed[:10]}")


def bake_indoor_item_into_tileset(
    it: dict,
    ts_id: str,
    theme_ko: str,
    kit_prefix: str,
    alloc_slot,
    rs_objs: dict,
    used_desc_place: set[str],
) -> dict:
    oid = it["id"]
    ko = it["name"]
    desc = it["desc"]
    w = int(it["w"])
    th = int(it["_total_h"])
    kind = it["kind"]  # floor | wall | hang | flat
    h_foot = 0 if kind == "hang" else int(it["h"])
    up_px = th * T if kind == "hang" else int(it["up"])
    place = PLACE_KO[kind]

    # Guarantee globally unique (desc, place) for editorToolsSuite11
    dp_key = f"{desc} {place}"
    if dp_key in used_desc_place:
        suffix = f" ({ko[:6]})"
        desc = (desc[: 58 - len(suffix)] + suffix).strip()
        dp_key = f"{desc} {place}"
    assert len(desc) <= 60 and dp_key not in used_desc_place, f"Duplicate/long desc on {oid}: {desc}"
    used_desc_place.add(dp_key)

    im = Image.open(it["_png"]).convert("RGBA")
    top_dy = -(th if kind == "hang" else (up_px // T))
    cells = []
    krows = []
    safe_tags = sanitize_tags(it.get("tags", []), ["실내", theme_ko])

    for ry in range(th):
        dy = (ry if kind in ("hang", "flat") else top_dy + ry)
        ups = []
        for rx in range(w):
            cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            if not cell.getbbox():
                ups.append(-1)
                continue
            if kind == "flat":
                is_walk = True
                prio = "lower"
                layer_num = 2
            elif kind == "hang":
                is_walk = True
                prio = "upper"
                layer_num = 3
            else:
                is_walk = dy < 0
                prio = "upper"
                layer_num = 3

            tid = alloc_slot(
                f"f280:{ts_id}:in:{oid}:{rx},{ry}",
                cell,
                dict(PASS if is_walk else SOLID),
                prio,
                {
                    "label": f"{ko} ({rx+1},{ry+1})",
                    "description": f"{desc} ({WAIVER_NOTE})",
                    "role": "prop",
                    "passage": "passable" if is_walk else "solid",
                    "defaultLayer": "upper",
                    "tags": safe_tags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                    "layerBacking": "none",
                },
            )
            cells.append([rx, dy, tid, layer_num])
            ups.append(tid)
        krows.append({"tiles": [-1] * w, "upperTiles": ups})

    rs_entry = {
        "ko": ko,
        "w": w,
        "h": h_foot,
        "up": up_px,
        "kind": kind,
        "category": it["category"],
        "category_ko": it["category_ko"],
        "desc": desc,
        "tags": safe_tags,
        "place": place,
        "use": list(it.get("use") or []),
        "cells": cells,
    }
    if "surfaceRow" in it:
        rs_entry["surfaceRow"] = int(it["surfaceRow"])
    rs_objs[oid] = rs_entry

    snap = "wall" if kind in ("wall", "hang") else "floor"
    return {
        "id": f"{kit_prefix}{oid}",
        "kind": "section",
        "name": ko,
        "width": w,
        "height": th,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "spec": {"view": {"footRows": max(1, h_foot if h_foot > 0 else 1)}},
        "ai": {
            "description": f"{desc} — {WAIVER_NOTE}",
            "placementRules": place,
            "tags": safe_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": "upper",
            "themes": [theme_ko],
            "origin": "ai",
            "confidence": "high",
            "snap": snap,
            "anchor": {"dx": 0, "dy": max(0, th - 1)},
        },
    }


def bake_outdoor_item_into_tileset(
    it: dict,
    ts_id: str,
    themes_list: list[str],
    alloc_slot,
) -> dict:
    pid = it["id"]
    ko = it["name"]
    desc = it["desc"]
    w = int(it["w"])
    h = int(it["_total_h"])
    foot_h = int(it.get("foot_h", 1))
    mode = it.get("mode", "prop")  # prop | arch | decal
    im = Image.open(it["_png"]).convert("RGBA")
    safe_tags = sanitize_tags(it.get("tags", []), [ts_id, "object-gen-v2"])

    krows = []
    for ry in range(h):
        ups = []
        for rx in range(w):
            cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            if not cell.getbbox():
                ups.append(-1)
                continue
            if mode == "decal":
                is_walk = True
                prio = "lower"
            elif mode == "arch":
                is_foot = ry >= h - foot_h and rx in (0, w - 1)
                is_walk = not is_foot
                prio = "upper"
            else:
                is_foot = ry >= h - foot_h
                is_walk = not is_foot
                prio = "upper"

            tid = alloc_slot(
                f"f280:{ts_id}:out:{pid}:{rx},{ry}",
                cell,
                dict(PASS if is_walk else SOLID),
                prio,
                {
                    "label": f"{ko} ({rx+1},{ry+1})",
                    "description": f"{desc} ({WAIVER_NOTE})",
                    "role": "prop",
                    "passage": "passable" if is_walk else "solid",
                    "defaultLayer": "upper",
                    "tags": safe_tags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                    "layerBacking": "none",
                },
            )
            ups.append(tid)
        krows.append({"tiles": [-1] * w, "upperTiles": ups})

    return {
        "id": pid,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "spec": {"view": {"footRows": max(1, foot_h if foot_h > 0 else 1)}},
        "ai": {
            "description": f"{desc} — {WAIVER_NOTE}",
            "placementRules": "바닥 데칼(위층 lower 우선순위, 밟고 지나감)." if mode == "decal" else f"{themes_list[0]} 위층 배치.",
            "tags": safe_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": "upper",
            "themes": themes_list,
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": max(0, h - 1)},
        },
    }


def cmd_bake(dry: bool = False, only_theme: str | None = None) -> dict:
    # 1. Verify object-gate bundle clearance on all 340 sprites FIRST
    entries = collect_all_waiver_entries()
    blocked = []
    for ent in entries:
        im = Image.open(ROOT / ent["png"]).convert("RGBA")
        why = OG.refusal(im, kind=ent["kind"], context="bundle")
        if why is not None:
            blocked.append((ent["label"], why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구 막힘 {len(blocked)}건:\n"
            + "\n".join(f"  {lbl}: {why}" for lbl, why in blocked[:10])
        )
    print("[GATE OK] All 340 sprites cleared object-gate bundle check via owner-waive.")

    all_pins = json.loads(PINS_PATH.read_text(encoding="utf-8")) if PINS_PATH.exists() else {}

    t1_items = load_batch_items("track1-interior", 90, "fable-city.json")
    t2_items = load_batch_items("track2-beodeul-outdoor", 70, "fable-city.json")
    t3_de = load_batch_items("track3-desert", 20, "fable-city.json")
    t3_wz = load_batch_items("track3-wizarding", 20, "fable-city.json")
    t3_pi = load_batch_items("track3-pirate", 20, "pirate-isles.json")
    t3_gm = load_batch_items("track3-gothic", 20, "gothic-manor.json")
    t4_dng = load_batch_items("track4-dungeon", 40, "fable-city.json")
    t5_sn = load_batch_items("track5-snow", 20, "snow-north.json")
    t6_si = load_batch_items("track6-sky", 20, "sky-island.json")
    t7_ph = load_batch_items("track7-prehistoric", 20, "prehistoric.json")

    targets_cfg = {
        "atlas_biome_interior": (
            ROOT / "public/assets/atlas-interior/interior-chipset.png",
            ROOT / "src/assets/atlasBiomeInteriorTileset.json",
            ROOT / "src/assets/atlasBiomeInteriorSheet.json",
            ROOT / "src/assets/handInteriorSpec.json",
            "아틀라스 실내",
        ),
        "beodeul_city": (
            ROOT / "public/assets/beodeul-city/beodeul-city-chipset.png",
            ROOT / "src/assets/beodeulCityTileset.json",
            ROOT / "src/assets/beodeulCitySheet.json",
            None,
            "버들항",
        ),
        "desert_east": (
            ROOT / "public/assets/desert-east/desert-east-chipset.png",
            ROOT / "src/assets/desertEastTileset.json",
            ROOT / "src/assets/desertEastSheet.json",
            None,
            "사막·동양풍",
        ),
        "wizarding_world": (
            ROOT / "public/assets/wizarding-world/wizarding-world-chipset.png",
            ROOT / "src/assets/wizardingWorldTileset.json",
            ROOT / "src/assets/wizardingWorldSheet.json",
            ROOT / "src/assets/wizardingRoomSpec.json",
            "마법학교·마법사가",
        ),
        "pirate_isles": (
            ROOT / "public/assets/pirate-isles/pirate-isles-chipset.png",
            ROOT / "src/assets/pirateIslesTileset.json",
            ROOT / "src/assets/pirateIslesSheet.json",
            None,
            "해적군도·항구",
        ),
        "gothic_manor": (
            ROOT / "public/assets/gothic-manor/gothic-manor-chipset.png",
            ROOT / "src/assets/gothicManorTileset.json",
            ROOT / "src/assets/gothicManorSheet.json",
            ROOT / "src/assets/gothicManorRoomSpec.json",
            "고딕 저택",
        ),
        "snow_north": (
            ROOT / "public/assets/snow-north/snow-north-chipset.png",
            ROOT / "src/assets/snowNorthTileset.json",
            ROOT / "src/assets/snowNorthSheet.json",
            None,
            "북방 설원",
        ),
        "sky_island": (
            ROOT / "public/assets/sky-island/sky-island-chipset.png",
            ROOT / "src/assets/skyIslandTileset.json",
            ROOT / "src/assets/skyIslandSheet.json",
            None,
            "천공 부유섬",
        ),
        "prehistoric": (
            ROOT / "public/assets/prehistoric/prehistoric-chipset.png",
            ROOT / "src/assets/prehistoricTileset.json",
            ROOT / "src/assets/prehistoricSheet.json",
            None,
            "선사 원시 세계",
        ),
    }

    report_themes: dict[str, dict] = {}

    def run_tileset_bake(ts_id: str, build_fn) -> None:
        png_p, ts_p, sh_p, rs_p, theme_ko = targets_cfg[ts_id]
        old_sheet = Image.open(png_p).convert("RGBA")
        ts = json.loads(ts_p.read_text(encoding="utf-8"))
        rs = json.loads(rs_p.read_text(encoding="utf-8")) if rs_p else None
        own: dict[str, int] = all_pins.setdefault(ts_id, {})

        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])
        count = max([count0] + [v + 1 for v in own.values()])
        mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}

        def alloc_slot(pkey: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
            nonlocal count
            if pkey in own:
                tid = own[pkey]
            else:
                tid = count
                count += 1
                own[pkey] = tid
            mine[tid] = (cell_im, pass_obj, prio, meta_obj)
            return tid

        new_kits = build_fn(alloc_slot, ts, rs, theme_ko)
        new_ids = {k["id"] for k in new_kits}
        kept_kits = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids]
        existing_names = {k.get("name") for k in kept_kits}
        for k in new_kits:
            if k["name"] in existing_names:
                k["name"] = f"{theme_ko} {k['name']}"
            existing_names.add(k["name"])

        rows_n = math.ceil(count / cols)
        new_sheet = Image.new("RGBA", (cols * T, max(old_sheet.height, rows_n * T)), (0, 0, 0, 0))
        new_sheet.paste(old_sheet, (0, 0))
        for tid, (cell_im, *_r) in mine.items():
            px_x, px_y = (tid % cols) * T, (tid // cols) * T
            new_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
            new_sheet.paste(cell_im, (px_x, px_y))

        assert_append_only_unmutated(old_sheet, new_sheet, cols, count0, set(own.values()), ts_id)

        while len(ts["passability"]) < count:
            ts["passability"].append(dict(PASS))
        while len(ts["priority"]) < count:
            ts["priority"].append("lower")
        while len(ts["terrain"]) < count:
            ts["terrain"].append(0)
        while len(ts["tileMeta"]) < count:
            ts["tileMeta"].append({"label": "", "description": ""})

        for tid, (_im, p_obj, prio, m_obj) in mine.items():
            ts["passability"][tid] = p_obj
            ts["priority"][tid] = prio
            ts["terrain"][tid] = 0
            ts["tileMeta"][tid] = m_obj

        ts["count"] = count
        if ts.get("libraryEnd") is not None:
            ts["libraryEnd"] = count
        ts["structureKits"] = kept_kits + new_kits

        gid = f"{ts_id[:3]}:ogv2-fantasy280"
        if isinstance(ts.get("tileGroups"), list):
            ts["tileGroups"] = [g for g in ts["tileGroups"] if g.get("id") != gid]
            ts["tileGroups"].append({
                "id": gid,
                "name": f"판타지 대증설 Carbon 기물 ({theme_ko})",
                "role": "prop",
                "defaultLayer": "upper",
                "tileIds": sorted(mine.keys()),
                "description": f"{theme_ko} 판타지 기물 증설 ({len(new_kits)}종). {WAIVER_NOTE}",
                "placementRules": "키트째 위층에 찍는다.",
                "source": "bundled-default",
                "confidence": "high",
                "layerHome": "upper",
            })

        report_themes[ts_id] = {
            "count_before": count0,
            "count_after": count,
            "kits_added": len(new_kits),
            "cells_added": len(mine),
            "sheet_size": [new_sheet.width, new_sheet.height],
            "room_spec_objects": len(rs["objects"]) if rs else None,
        }

        if not dry:
            tmp_pins = PINS_PATH.with_suffix(".json.tmp")
            tmp_pins.write_text(json.dumps(all_pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            tmp_pins.replace(PINS_PATH)
            new_sheet.save(png_p, optimize=True)
            ts_p.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            sep_sh = (",", ": ") if ts_id == "atlas_biome_interior" else (",", ":")
            sh_p.write_text(json.dumps({"count": count, "tilesPerRow": cols}, ensure_ascii=False, separators=sep_sh) + "\n", encoding="utf-8")
            if rs_p and rs is not None:
                rs_p.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    # Track 1 -> atlas_biome_interior
    def build_abi(alloc_slot, _ts, rs, theme_ko):
        assert rs is not None
        # Remove previous f280 objects on re-bake before collecting existing desc+place pairs
        new_oids = {it["id"] for it in t1_items}
        for k in list(rs["objects"].keys()):
            if k in new_oids:
                del rs["objects"][k]
        used_dp = {f"{o.get('desc','')} {o.get('place','')}" for o in rs["objects"].values()}
        return [
            bake_indoor_item_into_tileset(it, "atlas_biome_interior", theme_ko, "hand-interior:", alloc_slot, rs["objects"], used_dp)
            for it in t1_items
        ]

    # Track 2 + Track 4 -> beodeul_city
    def build_beodeul(alloc_slot, _ts, _rs, theme_ko):
        kits = [
            bake_outdoor_item_into_tileset(it, "beodeul_city", [theme_ko, "왕도", "중세 판타지"], alloc_slot)
            for it in t2_items
        ]
        for it in t4_dng:
            dthemes = ["dungeon", "던전", *(it.get("dungeon_themes") or [])]
            kits.append(bake_outdoor_item_into_tileset(it, "beodeul_city", dthemes, alloc_slot))
        return kits

    # Track 3A -> desert_east
    def build_desert(alloc_slot, _ts, _rs, theme_ko):
        return [bake_outdoor_item_into_tileset(it, "desert_east", [theme_ko], alloc_slot) for it in t3_de]

    # Track 3B -> wizarding_world
    def build_wizarding(alloc_slot, _ts, rs, theme_ko):
        assert rs is not None
        new_oids = {it["id"] for it in t3_wz if it.get("scope") == "indoor"}
        for k in list(rs["objects"].keys()):
            if k in new_oids:
                del rs["objects"][k]
        used_dp = {f"{o.get('desc','')} {o.get('place','')}" for o in rs["objects"].values()}
        kits = []
        for it in t3_wz:
            if it.get("scope") == "indoor":
                kits.append(bake_indoor_item_into_tileset(it, "wizarding_world", theme_ko, "", alloc_slot, rs["objects"], used_dp))
            else:
                kits.append(bake_outdoor_item_into_tileset(it, "wizarding_world", [theme_ko], alloc_slot))
        return kits

    # Track 3C -> pirate_isles
    def build_pirate(alloc_slot, _ts, _rs, theme_ko):
        return [bake_outdoor_item_into_tileset(it, "pirate_isles", ["해적", "열대 섬", "항구"], alloc_slot) for it in t3_pi]

    # Track 3D -> gothic_manor
    def build_gothic(alloc_slot, _ts, rs, theme_ko):
        assert rs is not None
        new_oids = {it["id"] for it in t3_gm if it.get("scope") == "indoor"}
        for k in list(rs["objects"].keys()):
            if k in new_oids:
                del rs["objects"][k]
        used_dp = {f"{o.get('desc','')} {o.get('place','')}" for o in rs["objects"].values()}
        kits = []
        for it in t3_gm:
            if it.get("scope") == "indoor":
                kits.append(bake_indoor_item_into_tileset(it, "gothic_manor", theme_ko, "", alloc_slot, rs["objects"], used_dp))
            else:
                kits.append(bake_outdoor_item_into_tileset(it, "gothic_manor", ["고딕 호러", theme_ko], alloc_slot))
        return kits

    def build_snow(alloc_slot, _ts, _rs, theme_ko):
        return [bake_outdoor_item_into_tileset(it, "snow_north", ["설원", "북방", theme_ko], alloc_slot) for it in t5_sn]

    def build_sky(alloc_slot, _ts, _rs, theme_ko):
        return [bake_outdoor_item_into_tileset(it, "sky_island", ["하늘섬", "천공", theme_ko], alloc_slot) for it in t6_si]

    def build_prehistoric(alloc_slot, _ts, _rs, theme_ko):
        return [bake_outdoor_item_into_tileset(it, "prehistoric", ["원시", "선사", theme_ko], alloc_slot) for it in t7_ph]

    theme_builders = [
        ("atlas_biome_interior", build_abi),
        ("beodeul_city", build_beodeul),
        ("desert_east", build_desert),
        ("wizarding_world", build_wizarding),
        ("pirate_isles", build_pirate),
        ("gothic_manor", build_gothic),
        ("snow_north", build_snow),
        ("sky_island", build_sky),
        ("prehistoric", build_prehistoric),
    ]
    for tid_k, bfn in theme_builders:
        if only_theme is None or only_theme == tid_k:
            run_tileset_bake(tid_k, bfn)

    if only_theme is not None:
        return report_themes.get(only_theme, {})

    # Retire curated low-craft duplicates in retiredObjects.json (verifying existence in structureKits!)
    ret_path = ROOT / "src/assets/retiredObjects.json"
    ret_doc = json.loads(ret_path.read_text(encoding="utf-8"))
    ret_objs = ret_doc.setdefault("objects", {})
    retired_added = 0
    for ts_id, old_kid, new_kid, reason in CURATED_RETIREMENTS:
        ts_data = json.loads(targets_cfg[ts_id][1].read_text(encoding="utf-8"))
        kit_ids = {k["id"] for k in ts_data.get("structureKits", [])}
        if old_kid not in kit_ids:
            continue
        bucket = ret_objs.setdefault(ts_id, {})
        if old_kid not in bucket:
            bucket[old_kid] = {"reason": reason, "replacedBy": new_kid}
            retired_added += 1

    if not dry:
        ret_path.write_text(json.dumps(ret_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        PINS_PATH.write_text(json.dumps(all_pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "waiver": WAIVER_ID,
        "note": "3/4 관문 미통과 — 오너 면제",
        "total_new_props": 340,
        "retired_legacy_duplicates": retired_added,
        "themes": report_themes,
    }
    if not dry:
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(("DRY OK:" if dry else "BAKED FANTASY 280 OK:"), json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pack"
    if cmd == "pack":
        cmd_pack()
    elif cmd == "manifest":
        cmd_manifest()
    elif cmd == "bake":
        cmd_bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
