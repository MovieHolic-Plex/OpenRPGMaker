#!/usr/bin/env python3
"""Bake Carbon-Medium object-gen-v2 Pirate Ship Deck modular tileset & props into pirate_isles.

Produces:
  - Waiver manifest (`tiledata/pirate-isles/ship-deck-ogv2/waiver-manifest.json`)
  - Pinned-slot bake into:
      public/assets/pirate-isles/pirate-isles-chipset.png
      src/assets/pirateIslesTileset.json
      src/assets/pirateIslesSheet.json
  - Also writes an oprn-store-pack/1 bundle in `tiledata/pirate-isles/ship-deck-ogv2/dist-pack`.

Usage:
  python3 scripts/content/pirate-isles/bake_ship_deck_ogv2.py manifest
  python3 scripts/content/pirate-isles/bake_ship_deck_ogv2.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2"
PIECES_DIR = BATCH_DIR / "pieces"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked-pirate-ship-deck.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "pirate-isles" / "pirate-isles-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "pirateIslesTileset.json"
SH_PATH = ROOT / "src" / "assets" / "pirateIslesSheet.json"

WAIVER_BATCH_ID = "owner-ogv2-pirate-ship-deck-2026-12-07"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# Terrain: 64x64 seamless walkable teak ship deck planking (4x4 tiles)
TERRAIN_SPEC = (
    "pi-ship-deck-planks",
    "pi-ship-deck-terrain.png",
    4,
    4,
    "해적선 티크 갑판 널빤지 바닥",
    "바닷바람에 닳은 따뜻한 티크 선박 갑판 널빤지 바닥(4×4 무이음 변형).",
    ["해적군도", "해적선", "갑판", "바닥", "선박"],
)

# Upper-layer ship architecture & props:
# (id, file, gate_kind, w, h, pass_mode, door, ko, desc, tags)
# pass_mode:
#   "building"      -> ry==0 passable overhead, ry>=1 solid
#   "mast"          -> ry<h-1 passable overhead, bottom row solid only at center cols (1..w-2)
#   "bottom_solid"  -> ry<h-1 passable overhead, ry==h-1 solid
#   "all_solid"     -> every non-empty tile solid
#   "walkable_flat" -> every non-empty tile passable, priority="lower", defaultLayer="upper"
SHIP_PIECES = [
    (
        "pi-ship-stern-cabin",
        "pi-ship-stern-cabin.png",
        "structure",
        7,
        6,
        "building",
        (3, 1),
        "해적선 고물 선장실 목조 선루",
        "난간이 둘린 고물갑판 지붕과 격자 유리창·쌍등불·아치형 참나무 선장실 출입구를 갖춘 목조 선루.",
        ["해적선", "갑판", "선장실", "선루", "건물"],
    ),
    (
        "pi-ship-mainmast-sail",
        "pi-ship-mainmast-sail.png",
        "structure",
        4,
        6,
        "mast",
        None,
        "해적선 검은 돛대 주마스트",
        "까마귀 망루와 가로 활대·해골 문양 검은 범포·밧줄 사다리가 드리운 대형 범선 주마스트.",
        ["해적선", "갑판", "돛대", "검은돛", "마스트"],
    ),
    (
        "pi-ship-bow-prow",
        "pi-ship-bow-prow.png",
        "structure",
        5,
        4,
        "all_solid",
        None,
        "해적선 뱃머리 선수상 활대",
        "바다 위로 뾰족이 내민 참나무 뱃머리와 금빛 선수상·밧줄 감긴 경사 활대.",
        ["해적선", "갑판", "뱃머리", "선수상", "선체"],
    ),
    (
        "pi-ship-cargo-hatch",
        "pi-ship-cargo-hatch.png",
        "low_furniture",
        2,
        2,
        "all_solid",
        None,
        "해적선 갑판 목조 화물 해치",
        "무쇠 경첩과 나무 격자 창살 아래 어두운 선창으로 이어지는 갑판 화물 해치.",
        ["해적선", "갑판", "해치", "선창"],
    ),
    (
        "pi-ship-quarterdeck-steps",
        "pi-ship-quarterdeck-steps.png",
        "terrain",
        2,
        2,
        "walkable_flat",
        None,
        "해적선 고물갑판 목조 계단",
        "황동 발판 띠와 마호가니 난간이 달린 선박 고물갑판 연결 계단.",
        ["해적선", "갑판", "계단", "선루"],
    ),
    (
        "pi-ship-bulwark-n",
        "pi-ship-bulwark-n.png",
        "structure",
        2,
        2,
        "bottom_solid",
        None,
        "해적선 북측 뱃전 목조 난간",
        "밧줄 묶음 핀과 참나무 보강재가 이어진 범선 북측 뱃전 난간.",
        ["해적선", "갑판", "뱃전", "난간", "선체"],
    ),
    (
        "pi-ship-hull-s",
        "pi-ship-hull-s.png",
        "structure",
        2,
        3,
        "all_solid",
        None,
        "해적선 남측 포문 외벽 선체",
        "뱃전 난간 아래 짙은 티크 외벽 판자와 여닫이 함포 포문·바다 물보라 흘수선 선체.",
        ["해적선", "갑판", "선체", "외벽", "포문"],
    ),
    (
        "pi-ship-hull-corner-sw",
        "pi-ship-hull-corner-sw.png",
        "structure",
        2,
        3,
        "all_solid",
        None,
        "해적선 남서 고물 곡면 선체",
        "황금 장식 띠와 곡면 목조 늑골·물보라 흘수선이 감싸는 고물 남서 모서리 선체.",
        ["해적선", "갑판", "선체", "고물", "모서리"],
    ),
    (
        "pi-ship-hull-corner-se",
        "pi-ship-hull-corner-se.png",
        "structure",
        2,
        3,
        "all_solid",
        None,
        "해적선 남동 선수 곡면 선체",
        "닻줄 구멍과 뱃머리로 좁아지는 곡면 목조 외벽·물보라 흘수선의 남동 모서리 선체.",
        ["해적선", "갑판", "선체", "선수", "모서리"],
    ),
    (
        "pi-ship-bulwark-w",
        "pi-ship-bulwark-w.png",
        "structure",
        1,
        2,
        "all_solid",
        None,
        "해적선 서측 고물 뱃전 난간",
        "고물 좌측 가장자리를 두르는 두꺼운 참나무 선박 뱃전 난간.",
        ["해적선", "갑판", "뱃전", "난간", "선체"],
    ),
    (
        "pi-ship-bulwark-e",
        "pi-ship-bulwark-e.png",
        "structure",
        1,
        2,
        "all_solid",
        None,
        "해적선 동측 선수 뱃전 난간",
        "뱃머리 우측 가장자리를 두르는 두꺼운 참나무 선박 뱃전 난간.",
        ["해적선", "갑판", "뱃전", "난간", "선체"],
    ),
    (
        "pi-ship-capstan-bell",
        "pi-ship-capstan-bell.png",
        "low_furniture",
        2,
        2,
        "bottom_solid",
        None,
        "해적선 닻 권양기와 황동 선박종",
        "굵은 닻줄이 감긴 목조 권양기 캡스턴과 아치 목틀에 걸린 황동 선박종.",
        ["해적선", "갑판", "권양기", "선박종", "소품"],
    ),
    (
        "pi-ship-rules-post",
        "pi-ship-rules-post.png",
        "tall_furniture",
        1,
        2,
        "bottom_solid",
        None,
        "해적선 항해 규율 양피지 기둥",
        "단검과 붉은 밀랍 인장으로 해적 선상 규율 양피지를 꽂아 둔 참나무 기둥.",
        ["해적선", "갑판", "게시판", "규율", "소품"],
    ),
    (
        "pi-ship-rigging-shroud",
        "pi-ship-rigging-shroud.png",
        "structure",
        2,
        3,
        "bottom_solid",
        None,
        "해적선 돛대 밧줄 사다리 슈라우드",
        "뱃전 활차 블록에서 돛대 위쪽으로 비스듬히 뻗은 밧줄 그물 사다리.",
        ["해적선", "갑판", "밧줄", "돛대", "장비"],
    ),
    (
        "pi-ship-deck-lantern",
        "pi-ship-deck-lantern.png",
        "column",
        1,
        2,
        "bottom_solid",
        None,
        "해적선 갑판 계선주 폭풍 등불",
        "밧줄이 감긴 계선주 기둥 위 따뜻한 호박빛을 밝히는 황동 폭풍 등불.",
        ["해적선", "갑판", "등불", "조명", "소품"],
    ),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    tid, fname, tw, th, *_ = TERRAIN_SPEC
    tp = PIECES_DIR / fname
    tim = Image.open(tp).convert("RGBA")
    assert tim.size == (tw * T, th * T), f"{tid}: {tim.size} != {(tw * T, th * T)}"
    assert_no_pure_black(tim, tid)
    out.append((tp, "terrain", f"pirate_isles/ship_deck_ogv2/{tid}"))
    for pid, pf, gk, w, h, *_ in SHIP_PIECES:
        p = PIECES_DIR / pf
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((p, gk, f"pirate_isles/ship_deck_ogv2/{pid}"))
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Pirate Ship Deck Carbon Medium 16 pieces).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake(dry: bool = False) -> None:
    for p, gk, lbl in all_manifest_entries():
        why = OG.refusal(Image.open(p).convert("RGBA"), kind=gk, context="bundle")
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘: {lbl}: {why}")

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    # 1) Walkable 4x4 ship deck terrain
    ter_id, ter_file, tw, th, ter_ko, ter_desc, ter_tags = TERRAIN_SPEC
    assert not ENGLISH_WORD_RE.search(ter_ko), f"ASCII in {ter_ko}"
    tim = Image.open(PIECES_DIR / ter_file).convert("RGBA")
    ter_rows = []
    for ry in range(th):
        lows = []
        for rx in range(tw):
            cell = tim.crop((rx * T, ry * T, rx * T + T, ry * T + T))
            tid = alloc_slot(
                f"ogv2ship:terrain:{ter_id}:{rx},{ry}",
                cell,
                PASS,
                "lower",
                {
                    "label": f"{ter_ko} ({rx},{ry})",
                    "description": f"{ter_desc} — 걸을 수 있는 땅(아래층). (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                    "role": "terrain",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": ["pirate_isles", "terrain", *ter_tags, ter_ko],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                },
            )
            lows.append(tid)
        ter_rows.append({"tiles": lows, "upperTiles": [-1] * tw})

    new_kits.append(
        {
            "id": ter_id,
            "kind": "section",
            "name": ter_ko,
            "width": tw,
            "height": th,
            "tileSize": 16,
            "rows": ter_rows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ter_desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "해적선 갑판 아래층 바닥 타일(4×4 순환 반복).",
                "tags": ["pirate_isles", "terrain", *ter_tags, ter_ko],
                "role": "terrain",
                "repeatability": "repeat",
                "layerHome": "lower",
                "themes": ["해적군도·항구", "해적선"],
                "origin": "ai",
                "confidence": "high",
            },
        }
    )

    # 2) Upper-layer modular ship architecture & props
    for pid, pf, _gk, w, h, pass_mode, door, ko, desc, tags in SHIP_PIECES:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII in {ko}"
        im = Image.open(PIECES_DIR / pf).convert("RGBA")
        krows = []
        is_bld = pass_mode == "building"
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if pass_mode == "walkable_flat":
                    p_obj = PASS
                    prio = "lower"
                    passage = "passable"
                    extra_meta = {"locked": True}
                elif pass_mode == "building":
                    is_over = ry == 0
                    p_obj = PASS if is_over else SOLID
                    prio = "upper"
                    passage = "passable" if is_over else "solid"
                    extra_meta = {}
                elif pass_mode == "mast":
                    is_trunk = ry == h - 1 and (1 <= rx <= max(1, w - 2))
                    p_obj = SOLID if is_trunk else PASS
                    prio = "upper"
                    passage = "solid" if is_trunk else "passable"
                    extra_meta = {}
                elif pass_mode == "bottom_solid":
                    is_solid = ry == h - 1
                    p_obj = SOLID if is_solid else PASS
                    prio = "upper"
                    passage = "solid" if is_solid else "passable"
                    extra_meta = {}
                else:  # all_solid
                    p_obj = SOLID
                    prio = "upper"
                    passage = "solid"
                    extra_meta = {}
                tid = alloc_slot(
                    f"ogv2ship:piece:{pid}:{rx},{ry}",
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building" if is_bld else "prop",
                        "passage": passage,
                        "defaultLayer": "upper",
                        "tags": ["pirate_isles", "building" if is_bld else "prop", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if "bulwark" in pid or "hull-s" in pid else "fixed",
                        "layerBacking": "none",
                        **extra_meta,
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        kit_obj: dict = {
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "해적선 갑판 야외 위층 배치.",
                "tags": ["pirate_isles", "building" if is_bld else "prop", *tags, ko],
                "role": "building" if is_bld else "prop",
                "repeatability": "repeat" if "bulwark" in pid or "hull-s" in pid else "fixed",
                "layerHome": "upper",
                "themes": ["해적군도·항구", "해적선"],
                "origin": "ai",
                "confidence": "high",
                **({"access": [{"dx": door[0] + dx, "dy": h} for dx in range(door[1])]} if door else {"snap": "floor", "anchor": {"dx": 0, "dy": h - 1}}),
            },
        }
        if door:
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": door[0], "dy": h - 1, "w": door[1], "h": 1, "note": "선장실 출입구"}]
        new_kits.append(kit_obj)

    new_ids = {k["id"] for k in new_kits}
    kept = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids]
    existing_names = {k.get("name") for k in kept}
    for k in new_kits:
        assert k["name"] not in existing_names, f"Name collision: {k['name']}"

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_) in mine.items():
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), ((tid % cols) * T, (tid // cols) * T))
        out_sheet.paste(cell_im, ((tid % cols) * T, (tid // cols) * T))

    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for tid, (_im, p_obj, prio, m_obj) in mine.items():
        ts["passability"][tid] = p_obj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = m_obj

    ts["count"] = count
    ts["structureKits"] = kept + new_kits

    summary = {
        "batch": WAIVER_BATCH_ID,
        "tiles_before": count0,
        "tiles_after": count,
        "kits_added": len(new_kits),
        "sheet_size": list(out_sheet.size),
    }
    if dry:
        print("DRY OK:", json.dumps(summary, ensure_ascii=False))
        return
    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED PIRATE SHIP DECK OK:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
