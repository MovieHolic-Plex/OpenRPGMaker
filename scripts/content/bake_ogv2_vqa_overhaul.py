#!/usr/bin/env python3
"""Append-only Carbon Medium (object-gen-v2) baker for jp_city & gothic_manor VQA overhaul.

Bakes:
  - jp_city (+20): 5 3/4 cars, 3 clustered boulevard trees, 3 3/4 bikes, gaado-light, lamp-post,
                   3 vending machines, bench, stone-lantern, cv-hotcase, plus phase4 curve-mirror-orange
  - gothic_manor (+20): fireplace-n, pew, armchair, chair-n, chair-s, candelabra, stand-lamp,
                        bookshelf-a, bookshelf-b, rug-persian, coffin-closed, coffin-open,
                        cart-wood, hedgerow, wardrobe, desk, sofa, table-round, wine-rack, stove

Usage:
  python3 scripts/content/bake_ogv2_vqa_overhaul.py manifest
  python3 scripts/content/bake_ogv2_vqa_overhaul.py gate
  python3 scripts/content/bake_ogv2_vqa_overhaul.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

WAIVER_BATCH_ID = "owner-ogv2-vqa-overhaul-2026-12-01"
MANIFEST_PATH = ROOT / "tiledata" / "jp-city" / "ogv2-vqa-overhaul" / "waiver-manifest.json"
OWN_PATH = ROOT / "tiledata" / "jp-city" / "ogv2-vqa-overhaul" / "baked.json"
REPORT_PATH = ROOT / "tiledata" / "jp-city" / "ogv2-vqa-overhaul" / "bake-report.json"
T = 16

BUNDLES = {
    "jp_city": ("jpCity", "public/assets/jp-city/jp-city-chipset.png", "일본 도시"),
    "gothic_manor": ("gothicManor", "public/assets/gothic-manor/gothic-manor-chipset.png", "고딕 저택"),
}

# pass_mode:
#   "bottom"      -> bottom row solid, upper rows overhead star (walkable)
#   "all_solid"   -> every non-empty cell solid
#   "trunk_mid"   -> 3x4 tree: ONLY (1, 3) centered trunk solid, rest overhead star
#   "decal"       -> 100% walkable lower floor decal
#   "body_2rows"  -> bottom 2 rows solid, top rows overhead star
#   "fireplace"   -> 3x4 wall fireplace: ry >= 1 solid, top ry == 0 overhead
# (bundle_id, kit_id, png_rel, gate_kind, w, h, pass_mode, ko, desc, tags)
ITEMS = [
    # ── jp_city (20) ──
    ("jp_city", "jp-c-car-white", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-car-white.png",
     "other", 4, 2, "all_solid", "흰색 일본 소형 승용차(3/4)", "3/4 시점 흰색 일본 소형 세단.", ["jp-city", "other", "car", "자동차"]),
    ("jp_city", "jp-c-car-silver", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-car-silver.png",
     "other", 4, 2, "all_solid", "은색 일본 승용차(3/4)", "3/4 시점 은색 일본 세단.", ["jp-city", "other", "car", "자동차"]),
    ("jp_city", "jp-c-car-black", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-car-black.png",
     "other", 4, 2, "all_solid", "검은색 일본 세단(3/4)", "3/4 시점 짙은 먹색 일본 세단.", ["jp-city", "other", "car", "자동차"]),
    ("jp_city", "jp-c-car-red", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-car-red.png",
     "other", 4, 2, "all_solid", "붉은 일본 해치백(3/4)", "3/4 시점 붉은 일본 해치백.", ["jp-city", "other", "car", "자동차"]),
    ("jp_city", "jp-c-car-blue", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-car-blue.png",
     "other", 4, 2, "all_solid", "파란 일본 경승합차(3/4)", "3/4 시점 파란 일본 경승합 밴.", ["jp-city", "other", "car", "자동차"]),
    ("jp_city", "jp-c-tree-sakura", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-tree-sakura.png",
     "other", 3, 4, "trunk_mid", "벚나무 가로수(군집 수관)", "다층 군집 벚꽃 수관과 중앙 줄기 화강석 보호판 가로수.", ["jp-city", "other", "sakura", "나무", "벚나무"]),
    ("jp_city", "jp-c-tree-zelkova", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-tree-zelkova.png",
     "other", 3, 4, "trunk_mid", "느티나무 가로수(군집 수관)", "다층 녹음 수관과 중앙 줄기 보호판 느티나무.", ["jp-city", "other", "zelkova", "나무", "가로수"]),
    ("jp_city", "jp-c-tree-ginkgo", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-tree-ginkgo.png",
     "other", 3, 4, "trunk_mid", "은행나무 가로수(군집 수관)", "황금빛 가을 수관과 중앙 줄기 보호판 은행나무.", ["jp-city", "other", "ginkgo", "나무", "은행나무"]),
    ("jp_city", "jp-c-bike-sora", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-bike-sora.png",
     "other", 2, 2, "bottom", "하늘색 일본 마마차리 자전거(3/4)", "앞바구니가 달린 3/4 시점 하늘색 생활 자전거.", ["jp-city", "bike", "자전거"]),
    ("jp_city", "jp-c-bike-aka", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-bike-aka.png",
     "other", 2, 2, "bottom", "붉은 일본 마마차리 자전거(3/4)", "앞바구니가 달린 3/4 시점 붉은 생활 자전거.", ["jp-city", "bike", "자전거"]),
    ("jp_city", "jp-c-bike-midori", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-bike-midori.png",
     "other", 2, 2, "bottom", "초록 일본 통근 자전거(3/4)", "3/4 시점 초록 일본 통근 자전거.", ["jp-city", "bike", "자전거"]),
    ("jp_city", "jp-c-gaado-light", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-gaado-light.png",
     "other", 1, 2, "bottom", "일본 주철 볼라드 가로등", "따뜻한 호박빛 유리갓의 낮은 주철 볼라드 조명.", ["jp-city", "lamp", "가로등"]),
    ("jp_city", "jp-c-lamp-post", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-lamp-post.png",
     "other", 1, 4, "bottom", "일본 현대 곡선 가로등", "슬림 강철 기둥과 따뜻한 전등 갓 가로등.", ["jp-city", "lamp", "가로등"]),
    ("jp_city", "jp-c-vending-aka", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-vending-aka.png",
     "box", 2, 2, "bottom", "붉은 일본 음료 자판기(3/4)", "3단 음료 진열창과 윗면이 보이는 붉은 자판기.", ["jp-city", "vending", "자판기"]),
    ("jp_city", "jp-c-vending-sora", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-vending-sora.png",
     "box", 2, 2, "bottom", "파란 일본 음료 자판기(3/4)", "3단 음료 진열창과 청백 외관의 일본 자판기.", ["jp-city", "vending", "자판기"]),
    ("jp_city", "jp-c-vending-midori", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-vending-midori.png",
     "box", 2, 2, "bottom", "초록 일본 녹차 자판기(3/4)", "녹차 병 진열창과 딥그린 외관의 일본 자판기.", ["jp-city", "vending", "자판기"]),
    ("jp_city", "jp-c-bench", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-bench.png",
     "low_furniture", 2, 1, "all_solid", "일본 공원 목재 벤치(3/4)", "주철 팔걸이와 목재 살대 공원 벤치.", ["jp-city", "bench", "벤치"]),
    ("jp_city", "jp-c-stone-lantern", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-stone-lantern.png",
     "other", 1, 2, "bottom", "이끼 낀 일본 석등롱", "화강석 지붕과 은은한 불빛 창이 있는 석등롱.", ["jp-city", "lantern", "석등롱"]),
    ("jp_city", "jp-c-in-cv-hotcase", "tiledata/jp-city/ogv2-vqa-overhaul/pieces/jp-c-in-cv-hotcase.png",
     "low_furniture", 1, 1, "all_solid", "편의점 핫스낵 보온 진열장(3/4)", "튀김·고로케 트레이가 보이는 3/4 스테인리스 유리 보온장.", ["jp-city", "konbini", "핫케이스"]),
    ("jp_city", "jp-c-curve-mirror", "tiledata/jp-city/ogv2-phase4-jp/pieces/jp-ogv2-curve-mirror-orange.png",
     "other", 1, 3, "bottom", "일본 주황 갓 도로 반사경", "주황색 갓과 볼록 거울이 달린 일본 골목 커브미러.", ["jp-city", "curve_mirror", "커브미러"]),

    # ── gothic_manor (20) ──
    ("gothic_manor", "gm-c-fireplace-n", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-fireplace-n.png",
     "structure", 3, 4, "fireplace", "고딕 조각 석조 벽난로(북벽)", "첨두 아치 화로와 붉은 불꽃·촛대 선반·태피스트리 문장 석조 벽난로.", ["gothic", "fireplace", "벽난로"]),
    ("gothic_manor", "gm-c-pew", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-pew.png",
     "low_furniture", 3, 1, "all_solid", "고딕 예배당 조각 장의자", "짙은 호두나무 조각 옆판과 3/4 좌판의 예배당 긴 의자.", ["gothic", "chapel", "pew", "장의자"]),
    ("gothic_manor", "gm-c-armchair", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-armchair.png",
     "low_furniture", 1, 2, "bottom", "고딕 붉은 벨벳 안락의자", "마호가니 팔걸이와 깊은 크림슨 벨벳 날개등받이 안락의자.", ["gothic", "armchair", "안락의자"]),
    ("gothic_manor", "gm-c-chair-n", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-chair-n.png",
     "low_furniture", 1, 1, "all_solid", "고딕 식탁 의자(북향)", "북쪽 식탁을 바라보는 조각 오크 고딕 하이백 의자.", ["gothic", "dining", "chair", "의자"]),
    ("gothic_manor", "gm-c-chair-s", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-chair-s.png",
     "low_furniture", 1, 1, "all_solid", "고딕 식탁 의자(남향)", "남쪽 식탁을 바라보는 붉은 벨벳 방석 조각 오크 의자.", ["gothic", "dining", "chair", "의자"]),
    ("gothic_manor", "gm-c-candelabra", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-candelabra.png",
     "other", 1, 2, "bottom", "고딕 연철 3구 스탠드 촛대", "고풍스러운 황동·연철 삼각 받침과 따뜻한 밀랍초 촛대.", ["gothic", "candelabra", "촛대"]),
    ("gothic_manor", "gm-c-stand-lamp", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-stand-lamp.png",
     "other", 1, 2, "bottom", "빅토리아 스테인드글라스 플로어 램프", "호박·버건디 주름 갓과 황동 기둥의 고딕 스탠드 조명.", ["gothic", "lamp", "스탠드"]),
    ("gothic_manor", "gm-c-bookshelf-a", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-bookshelf-a.png",
     "tall_furniture", 2, 3, "body_2rows", "고딕 대형 장서 책장 A", "고서와 금박 양장본이 빼곡한 짙은 호두나무 대형 책장.", ["gothic", "library", "bookshelf", "책장"]),
    ("gothic_manor", "gm-c-bookshelf-b", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-bookshelf-b.png",
     "tall_furniture", 2, 3, "body_2rows", "고딕 천구의·두루마리 책장 B", "황동 천구의·양피지 두루마리·약병이 섞인 서재 책장.", ["gothic", "library", "bookshelf", "책장"]),
    ("gothic_manor", "gm-c-rug-persian", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-rug-persian.png",
     "other", 3, 2, "decal", "고딕 버건디 페르시아 양탄자", "금실 다이아몬드 문양과 술 장식이 있는 버건디 직조 양탄자.", ["gothic", "rug", "양탄자"]),
    ("gothic_manor", "gm-c-coffin-closed", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-coffin-closed.png",
     "low_furniture", 2, 1, "all_solid", "고딕 호두나무 육각 관(닫힘)", "은빛 십자 부조와 황동 손잡이가 달린 짙은 목재 관.", ["gothic", "coffin", "관"]),
    ("gothic_manor", "gm-c-coffin-open", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-coffin-open.png",
     "low_furniture", 2, 2, "all_solid", "고딕 열린 목재 관(붉은 새틴)", "크림슨 새틴 안감과 비스듬히 기대어 둔 뚜껑의 열린 관.", ["gothic", "coffin", "열린관"]),
    ("gothic_manor", "gm-c-cart-wood", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-cart-wood.png",
     "other", 2, 2, "all_solid", "고딕 저택 목재 짐수레(3/4)", "3/4 상판 적재함과 마대 자루·철테 바퀴가 보이는 수레.", ["gothic", "cart", "수레"]),
    ("gothic_manor", "gm-c-hedgerow", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-hedgerow.png",
     "other", 4, 1, "all_solid", "고딕 가시 장미 생울타리", "다층 암녹색 잎 군집과 붉은 장미 봉오리가 핀 정원 울타리.", ["gothic", "hedge", "생울타리"]),
    ("gothic_manor", "gm-c-wardrobe", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-wardrobe.png",
     "tall_furniture", 2, 3, "body_2rows", "고딕 마호가니 대형 옷장", "아치형 양문과 황동 열쇠구멍 장식의 고딕 대형 옷장.", ["gothic", "wardrobe", "옷장"]),
    ("gothic_manor", "gm-c-desk", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-desk.png",
     "low_furniture", 2, 2, "all_solid", "고딕 서재 오크 책상", "에메랄드 가죽 매트·펼친 마도서·깃펜·촛불이 놓인 서재 책상.", ["gothic", "desk", "책상"]),
    ("gothic_manor", "gm-c-sofa", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-sofa.png",
     "low_furniture", 3, 2, "all_solid", "고딕 크림슨 벨벳 체스터필드 소파", "롤 팔걸이와 3단 퀼팅 쿠션의 크림슨 벨벳 응접 소파.", ["gothic", "sofa", "소파"]),
    ("gothic_manor", "gm-c-table-round", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-table-round.png",
     "low_furniture", 1, 1, "all_solid", "고딕 둥근 응접 티테이블", "레이스 도일리와 은제 찻주전자가 놓인 원형 소탁자.", ["gothic", "table", "탁자"]),
    ("gothic_manor", "gm-c-wine-rack", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-wine-rack.png",
     "low_furniture", 2, 2, "all_solid", "고딕 지하실 오크 와인 선반", "에메랄드·호박색 빈티지 와인병이 가득 꽂힌 마름모 격자 시렁.", ["gothic", "cellar", "와인선반"]),
    ("gothic_manor", "gm-c-stove", "tiledata/gothic-manor/ogv2-vqa-overhaul/pieces/gm-c-stove.png",
     "low_furniture", 2, 2, "all_solid", "빅토리아 주철 고딕 화덕 레인지", "구리 주전자와 끓는 냄비·은은한 화실 불빛의 주철 화덕.", ["gothic", "kitchen", "화덕"]),
]


def cell_is_solid(pass_mode: str, rx: int, ry: int, w: int, h: int) -> bool:
    if pass_mode == "decal":
        return False
    if pass_mode == "all_solid":
        return True
    if pass_mode == "trunk_mid":
        return rx == (w // 2) and ry == (h - 1)
    if pass_mode == "body_2rows":
        return ry >= max(0, h - 2)
    if pass_mode == "fireplace":
        return ry >= 1
    return ry == (h - 1)


def write_manifest() -> None:
    seen = set()
    m_items = []
    for bundle_id, kit_id, png_rel, gk, w, h, *_r in ITEMS:
        p = ROOT / png_rel
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{kit_id}: {im.size} != {(w * T, h * T)}"
        arr = np.asarray(im)
        cnt = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
        assert cnt == 0, f"{kit_id}: {cnt} pure black px"
        if png_rel not in seen:
            seen.add(png_rel)
            m_items.append({"png": png_rel, "kind": gk, "label": f"{bundle_id}/{kit_id}"})
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} ({len(m_items)} Carbon Medium pieces across jp_city & gothic_manor).",
                "items": m_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(m_items)} unique PNGs -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for bundle_id, kit_id, png_rel, gk, *_r in ITEMS:
        im = Image.open(ROOT / png_rel).convert("RGBA")
        why = OG.refusal(im, kind=gk, context="bundle")
        if why is None:
            opened.append(f"{bundle_id}/{kit_id}")
        else:
            blocked.append((f"{bundle_id}/{kit_id}", why))
    return opened, blocked


def bake(dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit("3/4 관문 출구에서 막힘 %d:\n" % len(blocked) + "\n".join("  %s: %s" % b for b in blocked))

    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "bundles": {}}
    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    by_bundle: dict[str, list[tuple]] = {}
    for it in ITEMS:
        by_bundle.setdefault(it[0], []).append(it)

    summary = {}
    for bundle_id, b_items in by_bundle.items():
        stem, png_rel, theme_ko = BUNDLES[bundle_id]
        png_path = ROOT / png_rel
        ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"

        sheet = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])
        b_own: dict[str, int] = own["bundles"].setdefault(bundle_id, {})
        count = max([count0] + [v + 1 for v in b_own.values()])

        mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
        new_kits = []

        for _bid, kit_id, item_png, _gk, w, h, pass_mode, ko, desc, tags in b_items:
            im = Image.open(ROOT / item_png).convert("RGBA")
            krows = []
            for ry in range(h):
                lows = []
                ups = []
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                    if not cell.getbbox():
                        lows.append(-1)
                        ups.append(-1)
                        continue
                    solid = cell_is_solid(pass_mode, rx, ry, w, h)
                    is_decal = pass_mode == "decal"
                    pkey = f"{kit_id}:{rx},{ry}"
                    if pkey in b_own:
                        tid = b_own[pkey]
                    else:
                        tid = count
                        count += 1
                        b_own[pkey] = tid
                    prio = "lower" if (solid or is_decal) else "upper"
                    mine[tid] = (
                        cell,
                        SOLID if solid else PASS,
                        prio,
                        {
                            "label": f"{ko} ({rx},{ry})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                            "role": "prop",
                            "passage": "blocked" if solid else ("walkable" if is_decal else "overhead"),
                            "defaultLayer": "lower" if is_decal else "upper",
                            "tags": ["Carbon 그림", bundle_id, *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    if is_decal:
                        lows.append(-1)
                        ups.append(tid)
                    else:
                        lows.append(-1)
                        ups.append(tid)
                krows.append({"tiles": lows, "upperTiles": ups})

            new_kits.append(
                {
                    "id": kit_id,
                    "kind": "section",
                    "name": ko,
                    "width": w,
                    "height": h,
                    "tileSize": T,
                    "rows": krows,
                    "learnedFrom": "db-authored",
                    "ai": {
                        "description": f"{desc} 3/4 관문 미통과 — 오너 면제 그림({WAIVER_BATCH_ID}).",
                        "placementRules": "키트째 위층에 찍는다.",
                        "tags": ["Carbon 그림", bundle_id, *tags],
                        "role": "prop",
                        "repeatability": "fixed",
                        "layerHome": "lower" if pass_mode == "decal" else "upper",
                        "themes": [theme_ko],
                        "origin": "ai",
                        "confidence": "high",
                        "snap": "floor",
                        "anchor": {"dx": w // 2 if pass_mode == "trunk_mid" else 0, "dy": h - 1},
                    },
                }
            )

        rows_n = math.ceil(count / cols)
        new_h = max(sheet.height, rows_n * T)
        assert new_h <= 8192, (bundle_id, new_h)
        out_sheet = Image.new("RGBA", (cols * T, new_h), (0, 0, 0, 0))
        out_sheet.paste(sheet, (0, 0))
        for tid, (cell, *_rest) in mine.items():
            tx, ty = (tid % cols) * T, (tid // cols) * T
            out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (tx, ty))
            out_sheet.paste(cell, (tx, ty))

        # Strict append-only guarantee on all prior non-owned tiles
        owned_tids = set(mine.keys())
        a0 = np.asarray(sheet)
        a1 = np.asarray(out_sheet)[: sheet.height]
        prior_slots = min(count0, (sheet.height // T) * cols)
        changed = [
            t
            for t in range(prior_slots)
            if t not in owned_tids
            and not np.array_equal(
                a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
                a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            )
        ]
        assert not changed, (bundle_id, "prior tiles mutated", changed[:10])

        for key in ("passability", "priority", "terrain", "tileMeta"):
            while len(ts[key]) < count:
                ts[key].append(
                    dict(SOLID)
                    if key == "passability"
                    else "lower"
                    if key == "priority"
                    else 0
                    if key == "terrain"
                    else {"label": "", "description": "사용하지 않는 칸.", "source": "unknown"}
                )

        for tid, (_cell, pdict, prio, meta) in mine.items():
            ts["passability"][tid] = dict(pdict)
            ts["priority"][tid] = prio
            ts["terrain"][tid] = 0
            ts["tileMeta"][tid] = meta

        ts["count"] = max(count0, count)
        if ts.get("libraryEnd") is not None:
            ts["libraryEnd"] = ts["count"]

        gid = f"{bundle_id}:ogv2-vqa-overhaul"
        if isinstance(ts.get("tileGroups"), list):
            ts["tileGroups"] = [g for g in ts["tileGroups"] if g.get("id") != gid]
            ts["tileGroups"].append(
                {
                    "id": gid,
                    "name": f"Carbon VQA 전면 리메이크({theme_ko})",
                    "role": "prop",
                    "defaultLayer": "upper",
                    "tileIds": sorted(mine.keys()),
                    "description": f"object-gen-v2 Carbon Medium VQA 전면 리메이크 {len(new_kits)}종. 3/4 관문 미통과 — 오너 면제 그림({WAIVER_BATCH_ID}).",
                    "placementRules": "키트째 위층에 찍는다.",
                    "source": "bundled-default",
                    "confidence": "high",
                    "layerHome": "upper",
                }
            )

        new_ids = {k["id"] for k in new_kits}
        ts["structureKits"] = [k for k in ts["structureKits"] if k["id"] not in new_ids] + new_kits

        summary[bundle_id] = {
            "count_before": count0,
            "count_after": ts["count"],
            "added_cells": len(mine),
            "kits": [k["id"] for k in new_kits],
            "sheet": [out_sheet.width, out_sheet.height],
            "prior_tiles_changed": 0,
        }

        if not dry:
            out_sheet.save(png_path, optimize=True)
            ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            if sh_path.exists():
                sh_path.write_text(json.dumps({"count": ts["count"], "tilesPerRow": cols}, ensure_ascii=False, separators=(",", ": ")) + "\n", encoding="utf-8")
            OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not dry:
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "bake"
    if cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        opened, blocked = check_gate()
        print(f"gate: open={len(opened)} blocked={len(blocked)}")
        for b in blocked:
            print(f"  BLOCKED {b[0]}: {b[1]}")
        sys.exit(1 if blocked else 0)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv)
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
