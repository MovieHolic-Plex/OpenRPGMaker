#!/usr/bin/env python3
"""Bake Round 13→14 Carbon Medium object-gen-v2 polish pack (12 pieces) into:
  - pirate_isles  (4 pieces: candelabra, cabin door arch, pistol table, deck notice board)
  - modern_campus (3 pieces: rooftop west/east side fences + 1w north filler)
  - modern_city   (4 pieces: rooftop fences + iconic Korean orange-tarp pojangmacha stall)
  - sky_island    (4 pieces: sky bridge EW, errand notice board, vertical pier railing NS, mossy ruin arch)

Usage:
  python3 scripts/content/bake_r13_ogv2_pack.py manifest
  python3 scripts/content/bake_r13_ogv2_pack.py bake [--dry]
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
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

PI_PIECES = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
ROOF_DIR = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2"
ROOF_PIECES = ROOF_DIR / "pieces"
SKY_PIECES = ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "pieces"

MANIFEST_PATH = ROOF_DIR / "waiver-manifest-r13.json"
REPORT_PATH = ROOF_DIR / "bake-report-r13.json"
WAIVER_BATCH_ID = "owner-ogv2-r13-cabin-fences-pojang-sky-2026-12-07"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# (id, path, gate_kind, w, h, pass_mode, ko, desc, tags)
PI_ITEMS = [
    (
        "pi-cabin-candelabra",
        PI_PIECES / "pi-cabin-candelabra.png",
        "column",
        1,
        2,
        "bottom_solid",
        "해적 선장실 삼지 황동 촛대",
        "따뜻한 호박빛 불꽃이 타오르는 삼지 황동 스탠딩 촛대.",
        ["해적선", "선장실", "촛대", "조명", "실내"],
    ),
    (
        "pi-cabin-door-arch",
        PI_PIECES / "pi-cabin-door-arch.png",
        "structure",
        2,
        2,
        "arch_passable",
        "해적선 선실 목조 아치 문틀",
        "양옆 작은 황동 등불이 걸린 짙은 티크 선실 통로 아치 문틀.",
        ["해적선", "선실", "문틀", "아치", "실내"],
    ),
    (
        "pi-cabin-pistol-table",
        PI_PIECES / "pi-cabin-pistol-table.png",
        "low_furniture",
        2,
        2,
        "bottom_solid",
        "해적 선장 플린트락 권총·해도 협탁",
        "플린트락 권총과 말린 보물 해도·켜진 촛대가 놓인 선장실 목조 협탁.",
        ["해적선", "선장실", "권총", "협탁", "실내"],
    ),
    (
        "pi-deck-notice-board",
        PI_PIECES / "pi-deck-notice-board.png",
        "tall_furniture",
        2,
        2,
        "bottom_solid",
        "해적선 갑판 항해 규칙서 나무판",
        "단검과 밀랍 인장으로 항해 규칙서 양피지를 꽂고 등불을 건 갑판 게시판.",
        ["해적선", "갑판", "규칙서", "게시판", "소품"],
    ),
]

ROOF_FENCE_ITEMS = [
    (
        "mc-roof-fence-w",
        ROOF_PIECES / "mc-roof-fence-w.png",
        "structure",
        1,
        2,
        "all_solid",
        "학교 옥상 서측 철망 안전 펜스",
        "옥상 서쪽 가장자리를 막아 주는 아연도금 철망과 콘크리트 연석 펜스.",
        ["학교", "옥상", "철망", "펜스", "난간"],
    ),
    (
        "mc-roof-fence-e",
        ROOF_PIECES / "mc-roof-fence-e.png",
        "structure",
        1,
        2,
        "all_solid",
        "학교 옥상 동측 철망 안전 펜스",
        "옥상 동쪽 가장자리를 막아 주는 아연도금 철망과 콘크리트 연석 펜스.",
        ["학교", "옥상", "철망", "펜스", "난간"],
    ),
    (
        "mc-roof-fence-n-1w",
        ROOF_PIECES / "mc-roof-fence-n-1w.png",
        "structure",
        1,
        3,
        "bottom_solid",
        "학교 옥상 북측 일칸 철망 펜스",
        "옥탑 옆 홀수 칸 틈을 메우는 1칸 폭 북측 마름모 철망 안전 펜스.",
        ["학교", "옥상", "철망", "펜스", "난간"],
    ),
]

POJANG_ITEMS = [
    (
        "mc-kr-pojangmacha-stall",
        ROOF_PIECES / "mc-kr-pojangmacha-stall.png",
        "structure",
        4,
        3,
        "bottom_two_solid",
        "서울 밤거리 주황 천막 포장마차",
        "따뜻한 백열등과 김이 오르는 어묵·떡볶이 매대·플라스틱 의자가 놓인 한국 포장마차.",
        ["서울", "번화가", "포장마차", "밤거리", "야시장"],
    ),
]

SKY_ITEMS = [
    (
        "si-sky-bridge-ew",
        SKY_PIECES / "si-sky-bridge-ew.png",
        "structure",
        2,
        2,
        "walkable_flat",
        "하늘섬 동서 목조 황동 구름다리",
        "북쪽 황동 수정 난간과 따뜻한 참나무 널빤지가 이어진 공중 연결 다리.",
        ["하늘섬", "다리", "구름다리", "부두"],
    ),
    (
        "si-dock-notice-board",
        SKY_PIECES / "si-dock-notice-board.png",
        "tall_furniture",
        2,
        2,
        "bottom_solid",
        "하늘섬 부두 지붕 의뢰 게시판",
        "푸른 슬레이트 작은 지붕 아래 모험가 심부름 의뢰서가 빼곡히 붙은 부두 게시판.",
        ["하늘섬", "부두", "게시판", "의뢰", "소품"],
    ),
    (
        "si-dock-pier-railing-ns",
        SKY_PIECES / "si-dock-pier-railing-ns.png",
        "structure",
        1,
        2,
        "all_solid",
        "하늘섬 부두 동서 세로 밧줄 난간",
        "푸른 에테르 소형 등과 밧줄이 이어진 하늘섬 목조 부두 동서 가장자리 세로 난간.",
        ["하늘섬", "부두", "난간", "계선주"],
    ),
    (
        "si-ruin-broken-arch",
        SKY_PIECES / "si-ruin-broken-arch.png",
        "structure",
        4,
        3,
        "arch_wide",
        "하늘 신전 이끼 낀 고대 개선 아치문",
        "시안 바람 룬이 새겨진 백대리석 쌍기둥 사이로 걸어 통과하는 고대 하늘 신전 아치문.",
        ["하늘섬", "신전", "유적", "아치문", "유적문"],
    ),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    for pid, pp, gk, w, h, *_ in [*PI_ITEMS, *ROOF_FENCE_ITEMS, *POJANG_ITEMS, *SKY_ITEMS]:
        im = Image.open(pp).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((pp, gk, f"ogv2_r13/{pid}"))
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (R13→R14 12 polish pieces).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest ({len(items)} items) -> {MANIFEST_PATH}")


def bake_into_tileset(
    theme: str,
    theme_ko: str,
    png_path: Path,
    ts_path: Path,
    sh_path: Path,
    own_path: Path,
    items: list[tuple],
    dry: bool,
) -> dict:
    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    own = json.loads(own_path.read_text(encoding="utf-8")) if own_path.exists() else {"version": 1, "cells": {}}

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

    for pid, pp, _gk, w, h, pass_mode, ko, desc, tags in items:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII in {ko}"
        im = Image.open(pp).convert("RGBA")
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if pass_mode == "walkable_flat":
                    p_obj, prio, passage, extra = PASS, "lower", "passable", {"locked": True}
                elif pass_mode == "arch_passable":
                    p_obj, prio, passage, extra = PASS, "upper", "passable", {}
                elif pass_mode == "arch_wide":
                    is_pillar = ry == h - 1 and (rx == 0 or rx == w - 1)
                    p_obj, prio, passage, extra = (SOLID if is_pillar else PASS), "upper", ("solid" if is_pillar else "passable"), {}
                elif pass_mode == "bottom_two_solid":
                    is_solid = ry >= h - 2
                    p_obj, prio, passage, extra = (SOLID if is_solid else PASS), "upper", ("solid" if is_solid else "passable"), {}
                elif pass_mode == "bottom_solid":
                    is_solid = ry == h - 1
                    p_obj, prio, passage, extra = (SOLID if is_solid else PASS), "upper", ("solid" if is_solid else "passable"), {}
                else:
                    p_obj, prio, passage, extra = SOLID, "upper", "solid", {}
                tid = alloc_slot(
                    f"ogv2r13:{theme}:{pid}:{rx},{ry}",
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": passage,
                        "defaultLayer": "upper",
                        "tags": [theme, "prop", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if "fence" in pid or "railing" in pid or "bridge" in pid else "fixed",
                        "layerBacking": "none",
                        **extra,
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        new_kits.append(
            {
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
                    "placementRules": f"{theme_ko} 위층 배치.",
                    "tags": [theme, "prop", *tags, ko],
                    "role": "prop",
                    "repeatability": "repeat" if "fence" in pid or "railing" in pid or "bridge" in pid else "fixed",
                    "layerHome": "upper",
                    "themes": [theme_ko],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": h - 1},
                },
            }
        )

    new_ids = {k["id"] for k in new_kits}
    kept = [k for k in ts.get("structureKits", []) if k.get("id") not in new_ids]
    existing_names = {k.get("name") for k in kept}
    for k in new_kits:
        assert k["name"] not in existing_names, f"Name collision in {theme}: {k['name']}"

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

    res = {"tiles_before": count0, "tiles_after": count, "kits_added": len(new_kits), "sheet_size": list(out_sheet.size)}
    if not dry:
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        own_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return res


def bake(dry: bool = False) -> None:
    for p, gk, lbl in all_manifest_entries():
        why = OG.refusal(Image.open(p).convert("RGBA"), kind=gk, context="bundle")
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘: {lbl}: {why}")

    summary = {
        "batch": WAIVER_BATCH_ID,
        "themes": {
            "pirate_isles": bake_into_tileset(
                "pirate_isles",
                "해적군도·항구",
                ROOT / "public" / "assets" / "pirate-isles" / "pirate-isles-chipset.png",
                ROOT / "src" / "assets" / "pirateIslesTileset.json",
                ROOT / "src" / "assets" / "pirateIslesSheet.json",
                ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "baked-pirate-r13.json",
                PI_ITEMS,
                dry,
            ),
            "modern_campus": bake_into_tileset(
                "modern_campus",
                "현대 학교·캠퍼스",
                ROOT / "public" / "assets" / "modern-campus" / "modern-campus-chipset.png",
                ROOT / "src" / "assets" / "modernCampusTileset.json",
                ROOT / "src" / "assets" / "modernCampusSheet.json",
                ROOF_DIR / "baked-campus-r13.json",
                ROOF_FENCE_ITEMS,
                dry,
            ),
            "modern_city": bake_into_tileset(
                "modern_city",
                "현대 서울·도시",
                ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png",
                ROOT / "src" / "assets" / "modernCityTileset.json",
                ROOT / "src" / "assets" / "modernCitySheet.json",
                ROOF_DIR / "baked-city-r13.json",
                [*ROOF_FENCE_ITEMS, *POJANG_ITEMS],
                dry,
            ),
            "sky_island": bake_into_tileset(
                "sky_island",
                "하늘섬·부유군도",
                ROOT / "public" / "assets" / "sky-island" / "sky-island-chipset.png",
                ROOT / "src" / "assets" / "skyIslandTileset.json",
                ROOT / "src" / "assets" / "skyIslandSheet.json",
                ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "baked-sky-r13.json",
                SKY_ITEMS,
                dry,
            ),
        },
    }
    if dry:
        print("DRY OK:", json.dumps(summary, ensure_ascii=False))
        return
    REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED R13 OGV2 PACK OK:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
