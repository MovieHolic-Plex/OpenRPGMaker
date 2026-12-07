#!/usr/bin/env python3
"""Bake Round 12→13 Carbon Medium object-gen-v2 packs into:
  - modern_campus (School Rooftop 9 pieces + solid overcast sky-void tile)
  - modern_city   (School Rooftop 9 pieces + Seoul 24h CVS & Neon 3 pieces + indoor RoomSpec entry for microwave station)
  - sky_island    (Airship Dock & Ancient Wind Shrine 5 pieces)

Usage:
  python3 scripts/content/bake_r12_ogv2_pack.py manifest
  python3 scripts/content/bake_r12_ogv2_pack.py bake [--dry]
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

ROOF_DIR = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2"
ROOF_PIECES = ROOF_DIR / "pieces"
SKY_DIR = ROOT / "tiledata" / "sky-island" / "dock-ogv2"
SKY_PIECES = SKY_DIR / "pieces"

MANIFEST_PATH = ROOF_DIR / "waiver-manifest-r12.json"
REPORT_PATH = ROOF_DIR / "bake-report-r12.json"
WAIVER_BATCH_ID = "owner-ogv2-r12-rooftop-cvs-skydock-2026-12-07"
T = 16
ENGLISH_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# 1) Walkable 4x4 concrete rooftop floor terrain
ROOF_TERRAIN = (
    "mc-roof-floor-planks",
    ROOF_PIECES / "mc-roof-floor-terrain.png",
    4,
    4,
    "학교 옥상 방수 콘크리트 바닥",
    "비에 젖은 학교 옥상 방수 콘크리트 슬래브 바닥(4×4 무이음 변형).",
    ["학교", "옥상", "콘크리트", "바닥", "캠퍼스"],
)

# 2) School rooftop structures & props (baked into BOTH modern_campus and modern_city)
# (id, path, gate_kind, w, h, pass_mode, door, ko, desc, tags)
ROOF_ITEMS = [
    (
        "mc-roof-stairwell-penthouse",
        ROOF_PIECES / "mc-roof-stairwell-penthouse.png",
        "structure",
        5,
        4,
        "building",
        (2, 1),
        "학교 옥상 계단실 출입구 옥탑",
        "콘크리트 처마와 철제 방화문·환기 루버·측면 사다리가 달린 학교 옥상 계단실 옥탑.",
        ["학교", "옥상", "계단실", "옥탑", "출입구"],
    ),
    (
        "mc-roof-fence-n",
        ROOF_PIECES / "mc-roof-fence-n.png",
        "structure",
        2,
        3,
        "bottom_solid",
        None,
        "학교 옥상 북측 철망 안전 펜스",
        "낮은 콘크리트 난간 위로 높게 세워진 아연도금 마름모 철망 학교 옥상 펜스.",
        ["학교", "옥상", "철망", "펜스", "난간"],
    ),
    (
        "mc-roof-fence-s",
        ROOF_PIECES / "mc-roof-fence-s.png",
        "structure",
        2,
        2,
        "all_solid",
        None,
        "학교 옥상 남측 콘크리트 파라펫 난간",
        "옥상 남쪽 가장자리를 막아 주는 콘크리트 파라펫 벽과 강관 안전 난간.",
        ["학교", "옥상", "파라펫", "난간"],
    ),
    (
        "mc-roof-water-tank",
        ROOF_PIECES / "mc-roof-water-tank.png",
        "structure",
        3,
        3,
        "bottom_two_solid",
        None,
        "학교 옥상 고가 철골 물탱크",
        "강철 트러스 다리 위로 올라선 원통형 학교 옥상 급수 물탱크와 점검 사다리.",
        ["학교", "옥상", "물탱크", "설비"],
    ),
    (
        "mc-roof-hvac-unit",
        ROOF_PIECES / "mc-roof-hvac-unit.png",
        "low_furniture",
        2,
        2,
        "bottom_solid",
        None,
        "학교 옥상 쌍열 에어컨 실외기",
        "콘크리트 받침 위 원형 환풍팬 그릴과 동배관이 연결된 옥상 대형 실외기.",
        ["학교", "옥상", "실외기", "공조기"],
    ),
    (
        "mc-roof-puddle-drain",
        ROOF_PIECES / "mc-roof-puddle-drain.png",
        "terrain",
        2,
        2,
        "walkable_flat",
        None,
        "학교 옥상 빗물 웅덩이와 배수구",
        "흐린 하늘이 비치는 빗물 웅덩이와 주철 옥상 배수구 격자.",
        ["학교", "옥상", "웅덩이", "배수구", "비"],
    ),
    (
        "mc-roof-bench-weathered",
        ROOF_PIECES / "mc-roof-bench-weathered.png",
        "seat",
        2,
        1,
        "all_solid",
        None,
        "학교 옥상 낡은 철제 나무 벤치",
        "비바람에 바랜 나무 살대와 강관 다리로 만든 옥상 휴식 벤치.",
        ["학교", "옥상", "벤치", "의자"],
    ),
    (
        "mc-roof-bulkhead-light",
        ROOF_PIECES / "mc-roof-bulkhead-light.png",
        "column",
        1,
        2,
        "bottom_solid",
        None,
        "학교 옥상 방수 철망 투광등 기둥",
        "전선관 기둥 끝에 철망 보호대가 씌워진 학교 옥상 산업용 방수등.",
        ["학교", "옥상", "조명", "투광등"],
    ),
]

# 3) Seoul 24h Convenience Store & Neon Street props (baked into modern_city + indoor microwave RoomSpec)
CVS_NEON_ITEMS = [
    (
        "mc-cvs-microwave-station",
        ROOF_PIECES / "mc-cvs-microwave-station.png",
        "low_furniture",
        2,
        2,
        "bottom_solid",
        None,
        "편의점 셀프 전자레인지·온수 라면대",
        "스테인리스 전자레인지와 컵라면 온수기·컵라면 용기가 놓인 24시 편의점 시식 조리대.",
        ["편의점", "전자레인지", "컵라면", "현대", "실내"],
    ),
    (
        "mc-cvs-promo-stand",
        ROOF_PIECES / "mc-cvs-promo-stand.png",
        "tall_furniture",
        1,
        2,
        "bottom_solid",
        None,
        "편의점 원플러스원 행사 입간판",
        "음료·간식 행사 전단지가 꽂힌 붉은빛 접이식 편의점 입구 입간판.",
        ["편의점", "입간판", "행사", "전단지", "현대"],
    ),
    (
        "mc-kr-neon-sign-vertical",
        ROOF_PIECES / "mc-kr-neon-sign-vertical.png",
        "structure",
        1,
        3,
        "bottom_solid",
        None,
        "서울 번화가 세로형 네온사인 간판",
        "시안·마젠타·호박빛으로 빛나는 한국 밤거리 철제 세로 네온 간판.",
        ["번화가", "네온사인", "간판", "서울", "밤거리"],
    ),
]

# 4) Sky Island Airship Dock & Ancient Wind Shrine props (baked into sky_island)
SKY_ITEMS = [
    (
        "si-dock-gangplank-ns",
        SKY_PIECES / "si-dock-gangplank-ns.png",
        "structure",
        2,
        3,
        "walkable_flat",
        None,
        "하늘섬 비공정 남북 승선 계단판",
        "황동 난간과 밧줄이 달린 남북 방향 하늘섬 비공정 탑승 목조 승선교.",
        ["하늘섬", "비공정", "부두", "승선교", "계단"],
    ),
    (
        "si-dock-weather-vane",
        SKY_PIECES / "si-dock-weather-vane.png",
        "column",
        1,
        2,
        "bottom_solid",
        None,
        "하늘섬 항로 황동 풍향계 기둥",
        "시안 바람 수정구와 황금 화살촉이 회전하는 하늘섬 비공정 항로 풍향계.",
        ["하늘섬", "부두", "풍향계", "항로", "소품"],
    ),
    (
        "si-dock-cargo-parcel",
        SKY_PIECES / "si-dock-cargo-parcel.png",
        "container",
        2,
        2,
        "bottom_solid",
        None,
        "하늘섬 부두 파란 밧줄 특송 화물 상자",
        "황동 꼬리표가 달린 파란 천 포장 특송 소포와 목조 항공 화물 궤짝.",
        ["하늘섬", "부두", "화물", "소포", "상자"],
    ),
    (
        "si-dock-pier-railing",
        SKY_PIECES / "si-dock-pier-railing.png",
        "structure",
        2,
        1,
        "all_solid",
        None,
        "하늘섬 목조 부두 계선주 밧줄 난간",
        "푸른 에테르 소형 등과 굵은 밧줄이 드리워진 하늘섬 목조 부두 가장자리 난간.",
        ["하늘섬", "부두", "난간", "계선주"],
    ),
    (
        "si-ruin-winged-statue",
        SKY_PIECES / "si-ruin-winged-statue.png",
        "figure",
        2,
        3,
        "bottom_solid",
        None,
        "하늘 신전 이끼 낀 고대 날개 수호석상",
        "이끼가 낀 백대리석 날개와 발광 시안 룬 받침이 남은 고대 하늘 신전 수호상.",
        ["하늘섬", "신전", "유적", "석상", "수호상"],
    ),
]


def assert_no_pure_black(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    mask = (arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)
    cnt = int(mask.sum())
    assert cnt == 0, f"{label}: found {cnt} pure #000000 pixels"


def make_sky_void_tile() -> Image.Image:
    """Create a 16x16 palette-locked solid overcast twilight sky/horizon tile (fable-city.json ramps, zero #000000)."""
    im = Image.new("RGBA", (16, 16), (29, 40, 56, 255))  # ink[1] #1d2838
    px = im.load()
    c0 = (29, 40, 56, 255)   # #1d2838
    c1 = (44, 56, 73, 255)   # #2c3849
    for y in range(16):
        for x in range(16):
            if (x + y * 3) % 7 == 0 and y % 2 == 0:
                px[x, y] = c1
            else:
                px[x, y] = c0
    return im


def all_manifest_entries() -> list[tuple[Path, str, str]]:
    out: list[tuple[Path, str, str]] = []
    tid, tp, tw, th, *_ = ROOF_TERRAIN
    tim = Image.open(tp).convert("RGBA")
    assert tim.size == (tw * T, th * T), f"{tid}: {tim.size}"
    assert_no_pure_black(tim, tid)
    out.append((tp, "terrain", f"modern_campus/rooftop_ogv2/{tid}"))
    for pid, pp, gk, w, h, *_ in [*ROOF_ITEMS, *CVS_NEON_ITEMS, *SKY_ITEMS]:
        im = Image.open(pp).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w * T, h * T)}"
        assert_no_pure_black(im, pid)
        out.append((pp, gk, f"ogv2_r12/{pid}"))
    return out


def write_manifest() -> None:
    items = [{"png": str(p.relative_to(ROOT)), "kind": gk, "label": lbl} for p, gk, lbl in all_manifest_entries()]
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (R12→R13 Rooftop + Seoul CVS/Neon + Sky Dock 17 pieces).",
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
    terrain: tuple | None,
    include_sky_void: bool,
    rs_path: Path | None,
    dry: bool,
) -> dict:
    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    rs = json.loads(rs_path.read_text(encoding="utf-8")) if rs_path and rs_path.exists() else None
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

    # Optional solid overcast sky-void tile for rooftop perimeter
    if include_sky_void:
        sky_im = make_sky_void_tile()
        sky_tid = alloc_slot(
            f"ogv2r12:{theme}:sky_void:0,0",
            sky_im,
            SOLID,
            "lower",
            {
                "label": "옥상 바깥 흐린 하늘 경계",
                "description": "학교 옥상 바깥 추락 방지 흐린 하늘·허공 경계 타일(막힘).",
                "role": "terrain",
                "passage": "solid",
                "defaultLayer": "lower",
                "tags": [theme, "옥상", "하늘", "경계"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            },
        )
        groups = [g for g in ts.get("tileGroups", []) if g.get("id") != "mc:mc-roof-sky"]
        groups.append({
            "id": "mc:mc-roof-sky",
            "name": "옥상 바깥 흐린 하늘 경계",
            "role": "terrain",
            "tileIds": [sky_tid],
            "description": "학교 옥상 바깥 추락 방지 흐린 하늘·허공 경계 타일(막힘).",
            "placementRules": "옥상 바깥 경계(아래층, 막힘).",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "source": "bundled-default",
            "confidence": "high",
        })
        ts["tileGroups"] = groups

    # Optional walkable 4x4 terrain
    if terrain is not None:
        ter_id, ter_path, tw, th, ter_ko, ter_desc, ter_tags = terrain
        assert not ENGLISH_WORD_RE.search(ter_ko), f"ASCII in {ter_ko}"
        tim = Image.open(ter_path).convert("RGBA")
        ter_rows = []
        ter_tids: list[int] = []
        for ry in range(th):
            lows = []
            for rx in range(tw):
                cell = tim.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                tid = alloc_slot(
                    f"ogv2r12:{theme}:terrain:{ter_id}:{rx},{ry}",
                    cell,
                    PASS,
                    "lower",
                    {
                        "label": f"{ter_ko} ({rx},{ry})",
                        "description": f"{ter_desc} — 걸을 수 있는 땅(아래층). (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "terrain",
                        "passage": "passable",
                        "defaultLayer": "lower",
                        "tags": [theme, "terrain", *ter_tags, ter_ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                lows.append(tid)
                ter_tids.append(tid)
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
                    "placementRules": f"{theme_ko} 옥상 아래층 바닥 타일(4×4 순환 반복).",
                    "tags": [theme, "terrain", *ter_tags, ter_ko],
                    "role": "terrain",
                    "repeatability": "repeat",
                    "layerHome": "lower",
                    "themes": [theme_ko],
                    "origin": "ai",
                    "confidence": "high",
                },
            }
        )
        if include_sky_void:
            groups = [g for g in ts.get("tileGroups", []) if g.get("id") != "mc:mc-roof-floor"]
            groups.append({
                "id": "mc:mc-roof-floor",
                "name": ter_ko,
                "role": "terrain",
                "tileIds": ter_tids,
                "description": f"{ter_desc} — 걸을 수 있는 옥상 방수 콘크리트 바닥(아래층).",
                "placementRules": "옥상 바닥(아래층, 4×4 무이음 반복).",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "source": "bundled-default",
                "confidence": "high",
            })
            ts["tileGroups"] = groups

    # Upper-layer items
    for pid, pp, _gk, w, h, pass_mode, door, ko, desc, tags in items:
        assert not ENGLISH_WORD_RE.search(ko), f"ASCII in {ko}"
        im = Image.open(pp).convert("RGBA")
        krows = []
        is_bld = pass_mode == "building"
        room_cells = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if pass_mode == "walkable_flat":
                    p_obj, prio, passage, extra_meta = PASS, "lower", "passable", {"locked": True}
                elif pass_mode == "building":
                    is_over = ry == 0
                    p_obj, prio, passage, extra_meta = (PASS if is_over else SOLID), "upper", ("passable" if is_over else "solid"), {}
                elif pass_mode == "bottom_two_solid":
                    is_solid = ry >= h - 2
                    p_obj, prio, passage, extra_meta = (SOLID if is_solid else PASS), "upper", ("solid" if is_solid else "passable"), {}
                elif pass_mode == "bottom_solid":
                    is_solid = ry == h - 1
                    p_obj, prio, passage, extra_meta = (SOLID if is_solid else PASS), "upper", ("solid" if is_solid else "passable"), {}
                else:
                    p_obj, prio, passage, extra_meta = SOLID, "upper", "solid", {}
                tid = alloc_slot(
                    f"ogv2r12:{theme}:piece:{pid}:{rx},{ry}",
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{ry})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building" if is_bld else "prop",
                        "passage": passage,
                        "defaultLayer": "upper",
                        "tags": [theme, "building" if is_bld else "prop", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if "fence" in pid or "railing" in pid else "fixed",
                        "layerBacking": "none",
                        **extra_meta,
                    },
                )
                ups.append(tid)
                room_cells.append([rx, ry - (h - 1), tid, 3])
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
                "placementRules": f"{theme_ko} 야외/실내 위층 배치.",
                "tags": [theme, "building" if is_bld else "prop", *tags, ko],
                "role": "building" if is_bld else "prop",
                "repeatability": "repeat" if "fence" in pid or "railing" in pid else "fixed",
                "layerHome": "upper",
                "themes": [theme_ko],
                "origin": "ai",
                "confidence": "high",
                **({"access": [{"dx": door[0] + dx, "dy": h} for dx in range(door[1])]} if door else {"snap": "floor", "anchor": {"dx": 0, "dy": h - 1}}),
            },
        }
        if door:
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": door[0], "dy": h - 1, "w": door[1], "h": 1, "note": "옥상 출입구"}]
        new_kits.append(kit_obj)

        # Register microwave station inside modernCityRoomSpec.json so indoor 24h convenience stores can place it!
        if rs is not None and pid == "mc-cvs-microwave-station":
            rs["objects"][pid] = {
                "ko": ko,
                "w": w,
                "h": 1,
                "up": (h - 1) * T,
                "kind": "wall",
                "surface": False,
                "use": ["open", "search"],
                "desc": desc,
                "tags": tags,
                "place": "편의점 벽면 앞 첫 바닥 줄",
                "category": "mc-shop",
                "category_ko": "편의점·상점",
                "cells": room_cells,
            }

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

    res = {
        "tiles_before": count0,
        "tiles_after": count,
        "kits_added": len(new_kits),
        "sheet_size": list(out_sheet.size),
    }
    if not dry:
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
        if rs_path and rs is not None:
            rs_path.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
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
            "modern_campus": bake_into_tileset(
                "modern_campus",
                "현대 학교·캠퍼스",
                ROOT / "public" / "assets" / "modern-campus" / "modern-campus-chipset.png",
                ROOT / "src" / "assets" / "modernCampusTileset.json",
                ROOT / "src" / "assets" / "modernCampusSheet.json",
                ROOF_DIR / "baked-modern-campus.json",
                ROOF_ITEMS,
                ROOF_TERRAIN,
                True,
                None,
                dry,
            ),
            "modern_city": bake_into_tileset(
                "modern_city",
                "현대 서울·도시",
                ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png",
                ROOT / "src" / "assets" / "modernCityTileset.json",
                ROOT / "src" / "assets" / "modernCitySheet.json",
                ROOF_DIR / "baked-modern-city.json",
                [*ROOF_ITEMS, *CVS_NEON_ITEMS],
                ROOF_TERRAIN,
                False,
                ROOT / "src" / "assets" / "modernCityRoomSpec.json",
                dry,
            ),
            "sky_island": bake_into_tileset(
                "sky_island",
                "하늘섬·부유군도",
                ROOT / "public" / "assets" / "sky-island" / "sky-island-chipset.png",
                ROOT / "src" / "assets" / "skyIslandTileset.json",
                ROOT / "src" / "assets" / "skyIslandSheet.json",
                SKY_DIR / "baked-sky-island.json",
                SKY_ITEMS,
                None,
                False,
                None,
                dry,
            ),
        },
    }
    if dry:
        print("DRY OK:", json.dumps(summary, ensure_ascii=False))
        return
    REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED R12 OGV2 PACK OK:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
