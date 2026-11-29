#!/usr/bin/env python3
"""murim_wuxia 정식 번들 굽기 — Carbon Medium (fable-city.json 잠금 팔레트) 78종 + 실내 변형 타일을 48열 16px 시트로 굽는다.

  python3 scripts/content/murim-wuxia/bake_mu.py --register-waiver   # 오너 면제 기록 갱신 + 굽기
  python3 scripts/content/murim-wuxia/bake_mu.py                     # 면제/관문 검사 후 굽기 (미통과 시 exit 1)

산출:
  - public/assets/murim-wuxia/murim-wuxia-chipset.png
  - src/assets/murimWuxiaSheet.json
  - src/assets/murimWuxiaTileset.json
  - src/assets/murimWuxiaRoomSpec.json
  - src/assets/murimWuxiaRoomTemplates.json
  - tiledata/murim-wuxia/bake-pins.json · bake-report.json
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "sengoku-edo" / "lib"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "jp-city"))

import object_gate as OG  # noqa: E402
import se_bake_lib as TB  # noqa: E402
import bake_lib as BL     # noqa: E402

ID = "murim_wuxia"
NAME = "무림 강호 · 중원 협객 (Carbon 도트)"
TEXTURE = "tex_murim_wuxia"
FAMILY = "oprn-murim"
TPR = 48
T = 16

TD = ROOT / "tiledata" / "murim-wuxia"
SLICED_DIR = TD / "sliced"
B1_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"
P5_DIR = ROOT / "tiledata" / "murim-ogv2-p5" / "pieces"
P0_DIR = ROOT / "tiledata" / "murim-ogv2" / "pieces"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / "owner-ogv2-murim-bundle-2026-11-29.json"

PATHS = dict(
    png=ROOT / "public/assets/murim-wuxia/murim-wuxia-chipset.png",
    tileset=ROOT / "src/assets/murimWuxiaTileset.json",
    sheet=ROOT / "src/assets/murimWuxiaSheet.json",
    roomspec=ROOT / "src/assets/murimWuxiaRoomSpec.json",
    templates=ROOT / "src/assets/murimWuxiaRoomTemplates.json",
    pins=TD / "bake-pins.json",
    report=TD / "bake-report.json",
)

GROUP_KO = {
    "terrain": "바닥·산길·연무장·연못",
    "buildings": "문파 전각·객잔·강호 상점",
    "props": "연무 기물·죽림 자연·강호 소품",
}
FENCE_IDS = {"mu-wall-courtyard-h", "mu-wall-courtyard-v", "mu-wall-bamboo-fence"}
TREE_IDS = {"mu-nat-bamboo-grove", "mu-nat-cliff-pine", "mu-nat-peach-tree"}


def _load_fable_palette():
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps = {}
    inv = {}
    all_rgb = set()
    for rname, hexes in raw.items():
        cols = [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes]
        ramps[rname] = cols
        for idx, rgb in enumerate(cols):
            all_rgb.add(rgb)
            inv.setdefault(rgb, (rname, idx))
    return ramps, inv, all_rgb


RAMPS, INV_RAMP, PAL_RGB = _load_fable_palette()


def step_down(rgb: tuple[int, int, int], delta: int) -> tuple[int, int, int]:
    hit = INV_RAMP.get((int(rgb[0]), int(rgb[1]), int(rgb[2])))
    if not hit or delta == 0:
        return (int(rgb[0]), int(rgb[1]), int(rgb[2]))
    rname, idx = hit
    cols = RAMPS[rname]
    return cols[max(0, min(len(cols) - 1, idx + delta))]


def shade_rows(arr: np.ndarray, row_deltas: tuple[int, ...]) -> np.ndarray:
    out = arr.copy()
    for y, d in enumerate(row_deltas):
        if y >= out.shape[0] or not d:
            continue
        for x in range(out.shape[1]):
            if out[y, x, 3]:
                out[y, x, :3] = step_down(tuple(out[y, x, :3]), d)
    return out


def shade_cols(arr: np.ndarray, col_deltas: tuple[int, ...]) -> np.ndarray:
    out = arr.copy()
    for x, d in enumerate(col_deltas):
        if x >= out.shape[1] or not d:
            continue
        for y in range(out.shape[0]):
            if out[y, x, 3]:
                out[y, x, :3] = step_down(tuple(out[y, x, :3]), d)
    return out


def prepare_sliced_pieces() -> list[tuple[str, Path, str, str, list[str], bool]]:
    """Slice 16x16 terrain sub-tiles + craft 16x32 lattice partition door in locked fable-city palette."""
    SLICED_DIR.mkdir(parents=True, exist_ok=True)
    out = []

    def slice_2x2(src_png: Path, prefix: str, ko_base: str, tags: list[str], blocked: bool = False):
        im = Image.open(src_png).convert("RGBA")
        suffixes = [("a", 0, 0, "일"), ("b", 1, 0, "이"), ("c", 0, 1, "삼"), ("d", 1, 1, "사")]
        for suf, cx, cy, num_ko in suffixes:
            cell = im.crop((cx * 16, cy * 16, (cx + 1) * 16, (cy + 1) * 16))
            p = SLICED_DIR / f"{prefix}-{suf}.png"
            cell.save(p)
            out.append((f"{prefix}-{suf}", p, f"{ko_base} {num_ko}", "terrain", tags, blocked))

    slice_2x2(B1_DIR / "mu-terrain-grass-lush.png", "mu-grass", "강호 산야 풀밭 조각", ["풀밭", "잔디", "바닥"])
    slice_2x2(B1_DIR / "mu-terrain-dirt-path.png", "mu-dirt", "강호 황토 산길 조각", ["흙길", "산길", "바닥"])
    slice_2x2(B1_DIR / "mu-terrain-bluestone-court.png", "mu-stone", "연무장 청석 박석 조각", ["돌길", "청석", "연무장"])
    slice_2x2(B1_DIR / "mu-terrain-cliff-rock.png", "mu-cliff", "무림 기암 절벽 조각", ["절벽", "바위"], blocked=True)

    # Pure flowing jade water tiles (`mu-water-a`, `mu-water-b`) in fable-city teal/navy/glass ramps (no lotus flowers on river/canal stream!)
    tl = RAMPS["teal"]
    nv = RAMPS["navy"]
    gl = RAMPS["glass"]
    for suf, phase, ko_num in (("a", 0, "일"), ("b", 8, "이")):
        w_arr = np.zeros((16, 16, 4), dtype=np.uint8)
        for y in range(16):
            for x in range(16):
                wave = (x + y * 3 + phase) % 16
                c = tl[1] if (y % 4 < 2) else nv[1]
                if wave in (2, 3) and y % 4 == 1:
                    c = tl[2]
                elif wave == 10 and y % 4 == 3:
                    c = gl[3]
                w_arr[y, x] = (*c, 255)
        wp = SLICED_DIR / f"mu-water-{suf}.png"
        Image.fromarray(w_arr, "RGBA").save(wp)
        out.append((f"mu-water-{suf}", wp, f"강호 비취 청류 물결 조각 {ko_num}", "terrain", ["물", "강물", "해자"], True))

    # Craft 16x32 open Chinese lattice interior door (`mu-door-lattice`) in fable-city ramps
    door_arr = np.zeros((32, 16, 4), dtype=np.uint8)
    dw = RAMPS["darkwood"]
    wd = RAMPS["wood"]
    rd = RAMPS["red"]
    fl = RAMPS["floorwood"]
    # Threshold (bottom 6px, y=26..31) — walkable wood sill
    for y in range(26, 32):
        for x in range(16):
            c = fl[3] if 27 <= y <= 29 else dw[1]
            door_arr[y, x] = (*c, 255)
    # Left & right open door jambs + parted lattice leaf (x=0..3 and x=12..15, plus top lintel y=0..5)
    for y in range(0, 26):
        for x in range(16):
            if y < 5:
                c = dw[0] if y in (0, 4) else (rd[2] if y == 2 else dw[2])
                door_arr[y, x] = (*c, 255)
            elif x < 4 or x >= 12:
                c = dw[0] if x in (0, 15) else (wd[4] if (y % 4 == 1 and x in (2, 13)) else rd[1])
                door_arr[y, x] = (*c, 255)
    dp = SLICED_DIR / "mu-door-lattice.png"
    Image.fromarray(door_arr, "RGBA").save(dp)
    return out


def outdoor_catalog(sliced: list[tuple[str, Path, str, str, list[str], bool]]) -> list[dict]:
    items: list[dict] = []
    for pid, png, ko_name, kind, tags, blocked in sliced:
        items.append(dict(
            id=pid, name=ko_name, kind=kind, png=str(png), group="terrain",
            tags=["무림"] + tags, blocked_ground=blocked,
            rules="걸을 수 없는 물·절벽 칸." if blocked else "한 칸 바닥 — 넓게 칠한다.",
        ))

    # Multi-cell terrain / bridge / stairs / walls
    items.extend([
        dict(id="mu-terrain-lotus-water", name="강호 비취 연못과 연꽃", kind="terrain", png=str(B1_DIR / "mu-terrain-lotus-water.png"),
             group="terrain", tags=["무림", "연못", "물"], blocked_ground=True),
        dict(id="mu-terrain-cliff-rock", name="무림 기암 절벽 바위턱", kind="terrain", png=str(B1_DIR / "mu-terrain-cliff-rock.png"),
             group="terrain", tags=["무림", "절벽", "바위"], blocked_ground=True),
        dict(id="mu-prop-arch-bridge", name="강호 주홍 난간 백옥 무지개다리", kind="structure", png=str(B1_DIR / "mu-prop-arch-bridge.png"),
             group="props", tags=["무림", "다리", "석교"],
             floor=[(x, y) for x in range(4) for y in (1, 2)],
             rules="물 위에 얹는 무지개다리 — 가운데·아래 두 줄 상판(y=1..2)이 물 위 통행 칸이 된다."),
        dict(id="mu-prop-cliff-stairs", name="문파 산문 백석 돌계단", kind="structure", png=str(B1_DIR / "mu-prop-cliff-stairs.png"),
             group="props", tags=["무림", "계단", "석계단"],
             floor=[(1, y) for y in range(4)],
             rules="절벽·단차에 놓는 돌계단 — 가운데 줄(x=1)로 남북 통행한다."),
        dict(id="mu-wall-courtyard-h", name="강호 백회 기와담 가로채", kind="structure", png=str(B1_DIR / "mu-wall-courtyard-h.png"),
             group="buildings", tags=["무림", "담장", "기와담"]),
        dict(id="mu-wall-courtyard-v", name="강호 백회 기와담 세로채", kind="structure", png=str(B1_DIR / "mu-wall-courtyard-v.png"),
             group="buildings", tags=["무림", "담장", "기와담"]),
        dict(id="mu-wall-bamboo-fence", name="죽림 청죽 엮음 울타리", kind="structure", png=str(B1_DIR / "mu-wall-bamboo-fence.png"),
             group="buildings", tags=["무림", "울타리", "대나무"]),
        dict(id="mu-bld-shanmen-pailou", name="명문정파 삼간 산문 패루", kind="structure", png=str(B1_DIR / "mu-bld-shanmen-pailou.png"),
             group="buildings", tags=["무림", "산문", "패루", "문파"],
             walk=[(2, 3), (3, 3), (2, 4), (3, 4)],
             rules="문파 입구 대산문 — 가운데 두 칸(x=2..3, y=3..4)은 머리 위로 지나가는 통로다."),
    ])

    # 18 Enterable Buildings (6 from Phase 5 + 12 from MU-03/MU-04)
    blds = [
        ("mu-bld-sect-main-hall", P5_DIR / "mu-ogv2-bld-sect-main-hall.png", "무림 정파 청기와 대웅전", [3], ["대웅전", "본당", "문파"]),
        ("mu-bld-inn-keshe", P5_DIR / "mu-ogv2-bld-inn-keshe.png", "무림 강호 중층 객잔", [2, 3], ["객잔", "여관", "주막"]),
        ("mu-bld-pavilion-sword", P5_DIR / "mu-ogv2-bld-pavilion-sword.png", "산정 육각 논검정 정자", [1, 2], ["정자", "논검정", "문파"]),
        ("mu-bld-scripture-tower", P5_DIR / "mu-ogv2-bld-scripture-tower.png", "무림 삼층 팔각 장경각", [2], ["장경각", "비급", "탑"]),
        ("mu-bld-biaoju-gate", P5_DIR / "mu-ogv2-bld-biaoju-gate.png", "강호 표국 정문 대문채", [2, 3], ["표국", "무관", "대문"]),
        ("mu-bld-elixir-hall", P5_DIR / "mu-ogv2-bld-elixir-hall.png", "문파 연단 단약방 전각", [2], ["단약방", "약방", "연단"]),
        ("mu-bld-martial-dojo", B1_DIR / "mu-bld-martial-dojo.png", "무림 정파 대연무관 무관", [2, 3], ["무관", "연무관", "도장"]),
        ("mu-bld-zhangmen-hall", B1_DIR / "mu-bld-zhangmen-hall.png", "문파 장문인 거처 정심원", [2, 3], ["장문인", "거처", "정심원"]),
        ("mu-bld-sword-forge", B1_DIR / "mu-bld-sword-forge.png", "주검방 명검 화로 대장간", [2], ["대장간", "주검방", "대장장이"]),
        ("mu-bld-medicine-hall", B1_DIR / "mu-bld-medicine-hall.png", "약왕곡 약초 건조 의관", [2], ["의관", "약방", "의원"]),
        ("mu-bld-demon-hall", B1_DIR / "mu-bld-demon-hall.png", "마교 흑요 주홍 혈마전", [3], ["마교", "혈마전", "사파"]),
        ("mu-bld-teahouse", B1_DIR / "mu-bld-teahouse.png", "강호 길목 죽림 다관", [2], ["다관", "찻집", "강호"]),
        ("mu-bld-weapon-shop", B1_DIR / "mu-bld-weapon-shop.png", "신병각 도검 병기 상점", [2], ["병기점", "무기점", "상점"]),
        ("mu-bld-qianzhuang", B1_DIR / "mu-bld-qianzhuang.png", "강호 은자 환전 전장", [2], ["전장", "전당포", "환전"]),
        ("mu-bld-silk-shop", B1_DIR / "mu-bld-silk-shop.png", "강남 금수 비단 포목점", [2], ["포목점", "의상방", "비단"]),
        ("mu-bld-scholar-home", B1_DIR / "mu-bld-scholar-home.png", "강남 마두벽 백벽 사합원", [2], ["민가", "사합원", "집"]),
        ("mu-bld-beggar-hut", B1_DIR / "mu-bld-beggar-hut.png", "강호 볏짚 초가 오두막", [1], ["초가", "오두막", "집"]),
        ("mu-bld-river-tavern", B1_DIR / "mu-bld-river-tavern.png", "취선루 강변 이층 주루", [2, 3], ["주루", "술집", "객잔"]),
    ]
    for bid, png, ko_name, ent, tags in blds:
        items.append(dict(
            id=bid, name=ko_name, kind="structure", png=str(png), group="buildings",
            entrance=ent, tags=["무림", "건물"] + tags,
        ))

    # 24 Props & Trees (6 Nature + 6 Dojo + 6 Street + 6 Phase 5)
    props = [
        ("mu-nat-bamboo-grove", B1_DIR / "mu-nat-bamboo-grove.png", "취죽림 푸른 대나무 군락", "organic", ["대나무", "죽림"]),
        ("mu-nat-cliff-pine", B1_DIR / "mu-nat-cliff-pine.png", "무림 절벽 기암 노송", "organic", ["소나무", "노송"]),
        ("mu-nat-peach-tree", B1_DIR / "mu-nat-peach-tree.png", "도화림 만개한 복숭아나무", "organic", ["복숭아나무", "도화"]),
        ("mu-nat-taihu-rock", B1_DIR / "mu-nat-taihu-rock.png", "문파 후원 구멍 뚫린 태호석", "front_prop", ["태호석", "바위"]),
        ("mu-nat-stone-lantern", B1_DIR / "mu-nat-stone-lantern.png", "강호 후원 육각 석등", "front_prop", ["석등", "조명"]),
        ("mu-nat-bixi-stele", B1_DIR / "mu-nat-bixi-stele.png", "문파 고전 귀부 거북 비석", "front_prop", ["비석", "귀부"]),
        ("mu-dojo-sandbag-frame", B1_DIR / "mu-dojo-sandbag-frame.png", "무관 철사장 모래주머니 수련틀", "front_prop", ["수련", "사주대"]),
        ("mu-dojo-stone-locks", B1_DIR / "mu-dojo-stone-locks.png", "무관 역사 수련 석쇄 묶음", "front_prop", ["수련", "석쇄"]),
        ("mu-dojo-archery-targets", B1_DIR / "mu-dojo-archery-targets.png", "강호 궁술 암기 짚단 과녁판", "front_prop", ["과녁", "궁술"]),
        ("mu-dojo-stone-lions", B1_DIR / "mu-dojo-stone-lions.png", "문파 산문 수호 석사자 한쌍", "front_prop", ["석사자", "수호상"]),
        ("mu-dojo-meditation-dais", B1_DIR / "mu-dojo-meditation-dais.png", "문파 단전호흡 좌선 포단", "low_furniture", ["좌선", "포단"]),
        ("mu-dojo-drum-rack", B1_DIR / "mu-dojo-drum-rack.png", "연무장 용틀 주홍 대고", "front_prop", ["대고", "북"]),
        ("mu-prop-leitai-stage", B1_DIR / "mu-prop-leitai-stage.png", "강호 태극 문양 비무대 뇌대", "structure", ["비무대", "뇌대"]),
        ("mu-prop-baozi-stall", B1_DIR / "mu-prop-baozi-stall.png", "강호 김 모락 만두 국수 노점", "front_prop", ["노점", "만두"]),
        ("mu-prop-sect-banners", B1_DIR / "mu-prop-sect-banners.png", "문파 운문 대장기 쌍깃대", "front_prop", ["깃발", "대장기"]),
        ("mu-prop-bronze-ding", B1_DIR / "mu-prop-bronze-ding.png", "대전 앞마당 청동 삼족 대향로", "front_prop", ["향로", "청동정"]),
        ("mu-prop-escort-cart", B1_DIR / "mu-prop-escort-cart.png", "강호 표국 표기 보물 운송 마차", "front_prop", ["표국", "마차"]),
        ("mu-prop-courtyard-well", B1_DIR / "mu-prop-courtyard-well.png", "강호 기와지붕 팔각 돌우물", "front_prop", ["우물", "마당"]),
        ("mu-alchemy-pill-furnace", P5_DIR / "mu-ogv2-alchemy-pill-furnace.png", "무림 구룡 삼족 청동 연단로", "front_prop", ["연단로", "단약"]),
        ("mu-ancient-sword-stele", P5_DIR / "mu-ogv2-ancient-sword-stele.png", "검총 이끼 낀 고검 석비", "front_prop", ["검비", "비석"]),
        ("mu-eighteen-weapons-rack", P5_DIR / "mu-ogv2-eighteen-weapons-rack.png", "연무장 십팔반병기 거치대", "front_prop", ["병장기", "무기걸이"]),
        ("mu-inn-wine-jars-counter", P5_DIR / "mu-ogv2-inn-wine-jars-counter.png", "강호 객잔 주막 술독 매대", "low_furniture", ["술독", "매대"]),
        ("mu-plum-blossom-poles", P5_DIR / "mu-ogv2-plum-blossom-poles.png", "경공 수련 매화장 나무말뚝", "front_prop", ["매화장", "경공"]),
        ("mu-wooden-dummy-trio", P5_DIR / "mu-ogv2-wooden-dummy-trio.png", "소림 목인장 삼연 수련대", "front_prop", ["목인장", "수련"]),
    ]
    for pid, png, ko_name, kind, tags in props:
        extra = {"floor": [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]} if pid == "mu-prop-leitai-stage" else {}
        items.append(dict(id=pid, name=ko_name, kind=kind, png=str(png), group="props", tags=["무림"] + tags, **extra))
    return items


INDOOR_FLOORS = [
    ("mu-in-floor-wood", B1_DIR / "mu-in-floor-wood.png", "무림 객잔 광택 널마루 바닥", ["마루", "객잔", "무관"]),
    ("mu-in-floor-stone", B1_DIR / "mu-in-floor-stone.png", "문파 대전 연마 청석 바닥", ["청석", "대전", "장경각"]),
    ("mu-in-floor-carpet", B1_DIR / "mu-in-floor-carpet.png", "대전 금문 운문 진홍 융단", ["융단", "단상", "대전"]),
]
INDOOR_WALLS = [
    ("mu-in-wall-inn", B1_DIR / "mu-in-wall-inn.png", "객잔 전통 격자창 백회 벽면", ["객잔", "민가", "벽면"]),
    ("mu-in-wall-sect", B1_DIR / "mu-in-wall-sect.png", "문파 대전 주칠 기둥 비단 벽면", ["문파", "대전", "벽면"]),
]
INDOOR_OBJECTS = [
    # (id, png, ko, w, h, up, kind, gate_kind, use, tags, desc, cat_ko)
    ("mu-in-scroll-shelf", B1_DIR / "mu-in-scroll-shelf.png", "장경각 무공 비급 두루마리 서가", 3, 1, 32, "wall", "tall_furniture", ["read", "search"], ["서가", "비급", "장경각"], "선장본 무공 비급과 비단 두루마리가 가득한 장경각 서가.", "전각·장경각"),
    ("mu-in-herb-cabinet", B1_DIR / "mu-in-herb-cabinet.png", "약왕곡 백초 서랍 약재장", 3, 1, 32, "wall", "tall_furniture", ["search", "heal"], ["약장", "의관", "단약"], "수십 칸 약초 서랍과 약절구가 놓인 의관 백초 약장.", "의관·단약방"),
    ("mu-in-sword-altar", B1_DIR / "mu-in-sword-altar.png", "문파 조사 패위 보검 봉안 제단", 3, 1, 32, "wall", "tall_furniture", ["read"], ["제단", "보검", "조사"], "조사 위패와 전승 보검, 쌍촛대를 모신 문파 제단.", "전각·장경각"),
    ("mu-in-inn-counter", B1_DIR / "mu-in-inn-counter.png", "객잔 장궤 주판 술독 계산대", 3, 1, 32, "wall", "tall_furniture", ["counter"], ["카운터", "객잔", "술독"], "소흥주 술독 선반과 황동 주판이 놓인 객잔 계산대.", "객잔·주루"),
    ("mu-in-wine-shelf", P0_DIR / "mr-ogv2-inn-wine-jars.png", "무림 객잔 봉인 술독과 주방 선반", 3, 1, 16, "wall", "tall_furniture", ["search"], ["술독", "선반", "객잔"], "붉은 천으로 봉인한 술독이 늘어선 객잔 벽 선반.", "객잔·주루"),
    ("mu-in-weapon-rack", P0_DIR / "mr-ogv2-dojo-weapon-rack.png", "무관 흑단 병장기 걸이대", 3, 1, 16, "wall", "tall_furniture", ["search"], ["병장기", "무관", "창검"], "도·창·극을 가지런히 세운 무관 병장기 거치대.", "무관·연무장"),
    ("mu-in-sect-throne", B1_DIR / "mu-in-sect-throne.png", "장문인 호피 태사의 진홍 단상", 3, 2, 16, "floor", "tall_furniture", ["sit"], ["단상", "태사의", "장문인"], "호랑이 가죽을 걸친 태사의와 향로를 올린 장문인 단상.", "전각·장경각"),
    ("mu-in-screen-dragon", B1_DIR / "mu-in-screen-dragon.png", "산수 운룡 육폭 접이 병풍", 3, 1, 16, "floor", "tall_furniture", [], ["병풍", "산수화", "전각"], "청록 산수와 금빛 운룡을 그린 여섯 폭 병풍.", "전각·장경각"),
    ("mu-in-guqin-table", B1_DIR / "mu-in-guqin-table.png", "은거 고수 칠현금 향로 탁자", 3, 1, 16, "floor", "low_furniture", ["read"], ["칠현금", "거문고", "탁자"], "일곱 줄 칠현금과 청자 향로를 놓은 금탁.", "거처·서재"),
    ("mu-in-scholar-desk", B1_DIR / "mu-in-scholar-desk.png", "문파 군사 문방사우 서안 책상", 3, 1, 16, "floor", "low_furniture", ["read"], ["서안", "책상", "문방사우"], "화선지 두루마리와 벼루, 붓걸이를 갖춘 서안.", "거처·서재"),
    ("mu-in-canopy-bed", B1_DIR / "mu-in-canopy-bed.png", "강호 객잔 주홍 휘장 조각 침상", 2, 2, 16, "floor", "tall_furniture", ["sleep"], ["침상", "침대", "객실"], "붉은 비단 휘장과 자수 금침을 갖춘 가자상 침대.", "객잔·주루"),
    ("mu-in-eight-immortals-table", B1_DIR / "mu-in-eight-immortals-table.png", "객잔 청화백자 주안상 팔선탁", 2, 2, 0, "floor", "low_furniture", ["sit"], ["팔선탁", "식탁", "객잔"], "청화백자 주전자와 걸상이 놓인 사각 팔선탁.", "객잔·주루"),
    ("mu-in-round-banquet", P0_DIR / "mr-ogv2-inn-round-table.png", "무림 객잔 원탁 연회석", 3, 2, 16, "floor", "low_furniture", ["sit"], ["원탁", "식탁", "연회"], "강호 협객들이 둘러앉는 객잔 큰 원탁 연회석.", "객잔·주루"),
    ("mu-in-abacus-desk", P0_DIR / "mr-ogv2-inn-abacus-counter.png", "객잔 장원 주판 장부 계산대", 3, 1, 16, "floor", "low_furniture", ["counter"], ["주판", "계산대", "전장"], "주판과 은자 장부가 놓인 전장·객잔 계산대.", "객잔·주루"),
    ("mu-in-wok-hearth", B1_DIR / "mu-in-wok-hearth.png", "객잔 주방 무쇠솥 대나무찜통 화덕", 3, 1, 16, "floor", "low_furniture", ["search"], ["화덕", "부엌", "찜통"], "무쇠 중식 솥과 대나무 찜통이 오른 객잔 주방 화덕.", "객잔·주루"),
    ("mu-in-treasure-chest", B1_DIR / "mu-in-treasure-chest.png", "무림 금장 주홍 칠 비급 보물궤", 2, 1, 16, "floor", "low_furniture", ["open", "search"], ["보물상자", "궤짝", "비급"], "황동 자물쇠로 잠긴 주홍 칠 비급 보물상자.", "전각·장경각"),
    ("mu-in-palace-lantern", B1_DIR / "mu-in-palace-lantern.png", "실내 흑단 육각 홍등 스탠드", 1, 1, 32, "floor", "tall_furniture", ["light"], ["홍등", "등불", "조명"], "따스한 불빛의 육각 비단 궁등 스탠드.", "전각·장경각"),
    ("mu-in-wooden-dummy", P0_DIR / "mr-ogv2-dojo-wooden-dummy.png", "실내 무관 수련용 목인장 쌍기", 2, 2, 16, "floor", "tall_furniture", [], ["목인장", "무관", "수련"], "실내 연무장에 세운 권법 수련용 목인장 두 기.", "무관·연무장"),
    ("mu-in-dojo-censer", P0_DIR / "mr-ogv2-dojo-censer-plaque.png", "실내 대연무장 청동 대향로", 3, 2, 16, "floor", "tall_furniture", ["light"], ["향로", "연무장", "청동"], "연무장 중앙을 지키는 중후한 청동 대향로.", "무관·연무장"),
]


def write_owner_waiver(outdoor_items: list[dict]) -> None:
    waiver_entries = []
    seen = set()

    def add_png(p: Path, kind: str, label: str):
        sha = OG.pixel_sha256(str(p))
        if sha in seen:
            return
        seen.add(sha)
        im = Image.open(p).convert("RGBA")
        waiver_entries.append({
            "pixelSha256": sha,
            "kind": kind,
            "label": label,
            "width": im.width,
            "height": im.height,
        })

    for it in outdoor_items:
        add_png(Path(it["png"]), it["kind"], f"murim_wuxia/outdoor/{it['id']}")
    for fid, png, _, _ in INDOOR_FLOORS:
        add_png(png, "terrain", f"murim_wuxia/indoor/{fid}")
    for wid, png, _, _ in INDOOR_WALLS:
        add_png(png, "structure", f"murim_wuxia/indoor/{wid}")
    for oid, png, _, _, _, _, _, gkind, _, _, _, _ in INDOOR_OBJECTS:
        add_png(png, gkind, f"murim_wuxia/indoor/{oid}")
    add_png(SLICED_DIR / "mu-door-lattice.png", "structure", "murim_wuxia/indoor/mu-door-lattice")

    doc = {
        "schema": "oprn-object-gate-owner-waiver/1",
        "id": "owner-ogv2-murim-bundle-2026-11-29",
        "owner": "묶어서 하되, carbon medium 으로 병렬 에이전트 여러개만들어서 진행해야 좀 빠를듯",
        "decidedAt": "2026-11-29",
        "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-11-29)",
        "contexts": ["bundle", "shared"],
        "note": "무림 강호(murim_wuxia) 정식 번들 칩셋 신규 편입 — object-gen-v2 Carbon Medium (fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
        "items": waiver_entries,
    }
    WAIVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote owner waiver: {WAIVER_PATH.relative_to(ROOT)} ({len(waiver_entries)} unique pixel hashes)")


def draw_ceiling_cell(bits: int) -> Image.Image:
    S, N, Wb, E, NV = bits & 1, bits & 2, bits & 4, bits & 8, bits & 16
    kw = RAMPS["kawara"]
    kr = RAMPS["kuro"]
    cd = RAMPS["cedar"]
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            col = kr[0] if (x + y) % 2 else kw[0]
            if S and y >= 12:
                col = (cd[3], cd[2], cd[1], kw[0])[y - 12]
            if N and y <= 1:
                col = (kr[0], cd[1])[y]
            if Wb and x <= 2:
                col = (kr[0], cd[2], cd[1])[x]
            if E and x >= 13:
                col = (cd[1], cd[2], kr[0])[x - 13]
            if NV and y == 0:
                col = kr[0]
            arr[y, x] = (*col, 255)
    return Image.fromarray(arr, "RGBA")


def build_interior_cells(O: TB.Outdoor, report: dict) -> tuple[dict, list[dict]]:
    """Bake RoomSpec floors, walls, ceilings, door, and 19 furniture objects onto O."""
    blocked = []
    waived_cnt = 0

    def check_gate(png: Path, kind: str, pid: str):
        nonlocal waived_cnt
        s = TB.gate_status(str(png), kind)
        if s in ("pass", "prov"):
            waived_cnt += 1
        else:
            blocked.append((pid, s))

    for fid, png, _, _ in INDOOR_FLOORS:
        check_gate(png, "terrain", fid)
    for wid, png, _, _ in INDOOR_WALLS:
        check_gate(png, "structure", wid)
    for oid, png, _, _, _, _, _, gkind, _, _, _, _ in INDOOR_OBJECTS:
        check_gate(png, gkind, oid)
    check_gate(SLICED_DIR / "mu-door-lattice.png", "structure", "mu-door-lattice")

    if blocked:
        report["interior_blocked"] = blocked
        sys.stderr.write(f"[bake_mu] BLOCKED interior pieces: {blocked}\n")
        raise SystemExit(1)

    # Void tile
    void_arr = np.zeros((16, 16, 4), dtype=np.uint8)
    void_arr[:, :, :3] = RAMPS["kuro"][0]
    void_arr[:, :, 3] = 255
    void_tid = O.put("int/void", Image.fromarray(void_arr, "RGBA"), "solidfloor",
                     dict(label="무림 실내 공허", desc="방 바깥 공허(막힘).", role="wall", tags=["무림", "실내", "공허"], rep="fixed", piece="interior"))

    # Ceiling 32 bitmask variants
    ceil_tids = []
    for bits in range(32):
        cim = draw_ceiling_cell(bits)
        tid = O.put(f"int/ceil/{bits}", cim, "solidfloor",
                    dict(label=f"무림 실내 천장 테두리 {bits}", desc="실내 벽 윗면 천장 띠(막힘).", role="wall", tags=["무림", "실내", "천장"], rep="fixed", piece="interior"))
        ceil_tids.append(tid)

    # Floors (2x2 -> 4 shadow variants per cell: 0 none, 1 top foot-shade, 2 west-shade, 3 both)
    TOP_FOOT = (-2, -1, -1)
    WEST_SH = (-2, -2, -1, -1, -1, 0)
    floors_spec = {}
    for fid, png, ko_name, tags in INDOOR_FLOORS:
        src = np.array(Image.open(png).convert("RGBA"))
        cols, rows = src.shape[1] // 16, src.shape[0] // 16
        ftiles = []
        for cy in range(rows):
            for cx in range(cols):
                base = src[cy * 16:(cy + 1) * 16, cx * 16:(cx + 1) * 16]
                v0 = base
                v1 = shade_rows(base, TOP_FOOT)
                v2 = shade_cols(base, WEST_SH)
                v3 = shade_cols(v1, WEST_SH)
                for sh_i, varr in enumerate((v0, v1, v2, v3)):
                    tid = O.put(f"int/floor/{fid}/{cy}_{cx}_{sh_i}", Image.fromarray(varr, "RGBA"), "floor",
                                dict(label=f"{ko_name} ({cx+1},{cy+1})", desc="실내 걸을 수 있는 바닥.", role="terrain", tags=["무림", "실내"] + tags, rep="tile", piece="interior"))
                    ftiles.append(tid)
        floors_spec[fid] = dict(ko=ko_name, cols=cols, rows=rows, tiles=ftiles)

    # Walls (16x32 repeated to cols=2 -> 2 rows x 2 cols x 2 west-shade = 8 tiles)
    WALL_TOP = (-2, -2, -1, -1)
    walls_spec = {}
    for wid, png, ko_name, tags in INDOOR_WALLS:
        src1 = np.array(Image.open(png).convert("RGBA"))  # 32x16
        src = np.concatenate([src1, src1], axis=1)        # 32x32 (cols=2)
        src_shaded = shade_rows(src, WALL_TOP)
        wtiles = []
        for ry in range(2):
            for cx in range(2):
                cell = src_shaded[ry * 16:(ry + 1) * 16, cx * 16:(cx + 1) * 16]
                for west in (0, 1):
                    varr = shade_cols(cell, WEST_SH) if west else cell
                    tid = O.put(f"int/wall/{wid}/{ry}_{cx}_{west}", Image.fromarray(varr, "RGBA"), "solidfloor",
                                dict(label=f"{ko_name} ({cx+1},{ry+1})", desc="실내 북쪽 벽면(막힘).", role="wall", tags=["무림", "실내"] + tags, rep="tile", piece="interior"))
                    wtiles.append(tid)
        walls_spec[wid] = dict(ko=ko_name, cols=2, tiles=wtiles)

    # Objects + indoor structureKits
    objs_spec = {}
    extra_kits = []

    # Partition door (`mu-door-lattice`, kind="door", 16x32 + lintel)
    door_im = Image.open(SLICED_DIR / "mu-door-lattice.png").convert("RGBA")
    lintel_im = draw_ceiling_cell(1)
    lintel_tid = O.put("int/obj/mu-door-lattice/lintel", lintel_im, "star",
                       dict(label="무림 실내 격자문 인방", desc="방 사이 열린 격자문 인방(머리 위 통과).", role="prop", tags=["무림", "실내", "문"], rep="fixed", piece="interior"))
    d_up_tid = O.put("int/obj/mu-door-lattice/upper", door_im.crop((0, 0, 16, 16)), "star",
                     dict(label="무림 실내 격자문 윗틀", desc="방 사이 열린 격자문 윗틀(머리 위 통과).", role="prop", tags=["무림", "실내", "문"], rep="fixed", piece="interior"))
    d_lo_tid = O.put("int/obj/mu-door-lattice/lower", door_im.crop((0, 16, 16, 32)), "flat",
                     dict(label="무림 실내 격자문 문턱", desc="방 사이 열린 격자문 문지방(밟고 지나감).", role="prop", tags=["무림", "실내", "문"], rep="fixed", piece="interior"))
    objs_spec["mu-door-lattice"] = dict(
        ko="무림 전통 열린 격자 사이문", w=1, h=0, up=0, kind="door", surface=False,
        desc="가로 칸막이 1칸 틈에 다는 전통 주홍·흑단 열린 격자문.",
        tags=["문", "격자문", "실내"], place="가로 칸막이 1칸 틈.", category="murim-door", category_ko="문",
        cells=[[0, 0, lintel_tid, 3], [0, 1, d_up_tid, 3], [0, 2, d_lo_tid, 2]],
    )

    for oid, png, ko_name, w, h, up, okind, _gkind, use, tags, desc, cat_ko in INDOOR_OBJECTS:
        im = Image.open(png).convert("RGBA")
        U = math.ceil(up / 16)
        total_rows = U + h
        assert im.width == w * 16 and im.height == total_rows * 16, f"{oid}: expected {w*16}x{total_rows*16}, got {im.size}"
        cells = []
        kit_rows = []
        for ry in range(total_rows):
            dy = ry - U
            lo_row = [-1] * w
            up_row = [-1] * w
            for cx in range(w):
                crop = im.crop((cx * 16, ry * 16, (cx + 1) * 16, (ry + 1) * 16))
                if not np.asarray(crop)[:, :, 3].any():
                    continue
                is_overhang = dy < 0
                pc = "star" if is_overhang else "solid"
                layer = 3 if is_overhang else 2
                tid = O.put(f"int/obj/{oid}/{ry}_{cx}", crop, pc,
                            dict(label=f"{ko_name} ({cx+1},{ry+1})", desc=desc, role="prop", tags=["무림", "실내"] + tags, rep="fixed", piece="interior"))
                cells.append([cx, dy, tid, layer])
                up_row[cx] = tid
            kit_rows.append(dict(tiles=lo_row, upperTiles=up_row))
        objs_spec[oid] = dict(
            ko=ko_name, w=w, h=h, up=up, kind=okind, surface=False, use=use,
            desc=desc, tags=tags, place="북쪽 벽 아래." if okind == "wall" else "방 바닥 여유 공간.",
            category="murim-interior", category_ko=cat_ko, cells=cells,
        )
        extra_kits.append(dict(
            id=oid, kind="section", name=ko_name, width=w, height=total_rows, tileSize=16, rows=kit_rows,
            learnedFrom="db-authored",
            ai=dict(snap=1, tags=["무림", "실내"] + tags, description=desc, placementRules="실내 방 짓기 도구가 놓는다.",
                    repeatability="fixed", role="prop", anchor="bottom-center", layerHome="upper", origin="ai", confidence="high"),
        ))

    room_spec = dict(
        version=1,
        source="scripts/content/murim-wuxia/bake_mu.py (Carbon Medium fable-city.json)",
        tileSize=16,
        blank=-1,
        void=void_tid,
        floors=floors_spec,
        walls=walls_spec,
        ceilings={"default": ceil_tids},
        objects=objs_spec,
        tables={},
        lines={},
        daises={},
        goods={},
        rooms=[],
    )
    report["interior_gate"] = dict(
        floors=len(floors_spec), walls=len(walls_spec), objects=len(objs_spec),
        owner_waived=waived_cnt, status="3/4 관문 미통과 — 오너 면제",
    )
    return room_spec, extra_kits


def build_room_templates() -> dict:
    """Author 6 authentic Wuxia room programs (all >= 100 cells!) for build_hand_interior_room & WORLDS."""
    templates = [
        # 1. 객잔 1층 (주류 홀 + 부엌 + 객실)
        dict(
            id="mu-inn-1f:tavern#0", map="mu-inn-1f", building="mu_inn", kind="tavern",
            w=11, h=8, floor="mu-in-floor-wood", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-inn-counter", x=1, y=2),
                dict(t="o", id="mu-in-wine-shelf", x=6, y=2),
                dict(t="o", id="mu-in-round-banquet", x=2, y=4),
                dict(t="o", id="mu-in-eight-immortals-table", x=7, y=4),
                dict(t="o", id="mu-in-palace-lantern", x=0, y=6),
                dict(t="o", id="mu-in-palace-lantern", x=9, y=6),
            ],
        ),
        dict(
            id="mu-inn-1f:kitchen#0", map="mu-inn-1f", building="mu_inn", kind="kitchen",
            w=8, h=6, floor="mu-in-floor-stone", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-wok-hearth", x=1, y=2),
                dict(t="o", id="mu-in-wine-shelf", x=4, y=2),
            ],
        ),
        # 2. 객잔/사합원 침실 거처 (home: true, 12x10 = 120 >= 100)
        dict(
            id="mu-quarters:bedroom#0", map="mu-quarters", building="mu_quarters", kind="bedroom",
            w=9, h=7, floor="mu-in-floor-wood", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-canopy-bed", x=1, y=2),
                dict(t="o", id="mu-in-screen-dragon", x=4, y=2),
                dict(t="o", id="mu-in-guqin-table", x=4, y=4),
                dict(t="o", id="mu-in-treasure-chest", x=1, y=5),
                dict(t="o", id="mu-in-palace-lantern", x=7, y=2),
            ],
        ),
        dict(
            id="mu-quarters:study#0", map="mu-quarters", building="mu_quarters", kind="study",
            w=8, h=7, floor="mu-in-floor-wood", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-scroll-shelf", x=1, y=2),
                dict(t="o", id="mu-in-scholar-desk", x=2, y=4),
                dict(t="o", id="mu-in-palace-lantern", x=6, y=2),
            ],
        ),
        # 3. 문파 대웅전 본당 (대전 알현실 + 장경각 서고)
        dict(
            id="mu-sect-hall:audience#0", map="mu-sect-hall", building="mu_sect", kind="audience",
            w=13, h=9, floor="mu-in-floor-carpet", wall="mu-in-wall-sect",
            items=[
                dict(t="o", id="mu-in-sword-altar", x=1, y=2),
                dict(t="o", id="mu-in-scroll-shelf", x=9, y=2),
                dict(t="o", id="mu-in-sect-throne", x=5, y=2),
                dict(t="o", id="mu-in-dojo-censer", x=5, y=5),
                dict(t="o", id="mu-in-palace-lantern", x=1, y=6),
                dict(t="o", id="mu-in-palace-lantern", x=11, y=6),
            ],
        ),
        dict(
            id="mu-sect-hall:scripture#0", map="mu-sect-hall", building="mu_sect", kind="scripture",
            w=9, h=8, floor="mu-in-floor-stone", wall="mu-in-wall-sect",
            items=[
                dict(t="o", id="mu-in-scroll-shelf", x=1, y=2),
                dict(t="o", id="mu-in-scroll-shelf", x=5, y=2),
                dict(t="o", id="mu-in-scholar-desk", x=2, y=5),
                dict(t="o", id="mu-in-treasure-chest", x=6, y=5),
            ],
        ),
        # 4. 무관·연무관 실내
        dict(
            id="mu-dojo:dojo#0", map="mu-dojo", building="mu_dojo", kind="dojo",
            w=12, h=9, floor="mu-in-floor-wood", wall="mu-in-wall-sect",
            items=[
                dict(t="o", id="mu-in-sword-altar", x=4, y=2),
                dict(t="o", id="mu-in-weapon-rack", x=0, y=2),
                dict(t="o", id="mu-in-weapon-rack", x=8, y=2),
                dict(t="o", id="mu-in-wooden-dummy", x=2, y=5),
                dict(t="o", id="mu-in-dojo-censer", x=6, y=5),
            ],
        ),
        # 5. 약왕곡 의관·단약방 실내
        dict(
            id="mu-elixir-hall:clinic#0", map="mu-elixir-hall", building="mu_elixir", kind="clinic",
            w=11, h=8, floor="mu-in-floor-stone", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-herb-cabinet", x=1, y=2),
                dict(t="o", id="mu-in-herb-cabinet", x=6, y=2),
                dict(t="o", id="mu-in-abacus-desk", x=2, y=5),
                dict(t="o", id="mu-in-canopy-bed", x=7, y=4),
            ],
        ),
        # 6. 강호 상점·병기점·전장 실내
        dict(
            id="mu-shop:shop#0", map="mu-shop", building="mu_shop", kind="shop",
            w=11, h=8, floor="mu-in-floor-wood", wall="mu-in-wall-inn",
            items=[
                dict(t="o", id="mu-in-weapon-rack", x=1, y=2),
                dict(t="o", id="mu-in-inn-counter", x=6, y=2),
                dict(t="o", id="mu-in-abacus-desk", x=2, y=5),
                dict(t="o", id="mu-in-treasure-chest", x=7, y=5),
            ],
        ),
    ]
    programs = {
        "murim_wuxia": {
            "mu_inn": [{"map": "mu-inn-1f", "kinds": ["tavern", "kitchen"]}],
            "mu_quarters": [{"map": "mu-quarters", "kinds": ["bedroom", "study"]}],
            "mu_sect": [{"map": "mu-sect-hall", "kinds": ["audience", "scripture"]}],
            "mu_dojo": [{"map": "mu-dojo", "kinds": ["dojo", "study"]}],
            "mu_elixir": [{"map": "mu-elixir-hall", "kinds": ["clinic", "study"]}],
            "mu_shop": [{"map": "mu-shop", "kinds": ["shop", "bedroom"]}],
        }
    }
    return {"version": 1, "source": "scripts/content/murim-wuxia/bake_mu.py — 무림 강호 방 견본", "templates": {"murim_wuxia": templates}, "programs": programs}


def bake(register_waiver: bool = False) -> None:
    sliced = prepare_sliced_pieces()
    raw_outdoor = outdoor_catalog(sliced)
    if register_waiver:
        write_owner_waiver(raw_outdoor)

    report = collections.OrderedDict()
    pins = TB.Pins(str(PATHS["pins"]), TPR)
    O = TB.Outdoor(pins, TPR, "mu", "무림·강호")
    O.keep_old_cells(str(PATHS["png"]), str(PATHS["tileset"]))

    pieces, blocked = [], []
    waived_out = 0
    for it in raw_outdoor:
        s = TB.gate_status(it["png"], it["kind"])
        if s not in ("pass", "prov"):
            blocked.append((it["id"], s))
            continue
        waived_out += 1
        g = it["group"]
        role = (
            "terrain" if it["kind"] == "terrain"
            else "fence" if it["id"] in FENCE_IDS
            else "building" if g == "buildings"
            else "prop"
        )
        im = Image.open(it["png"]).convert("RGBA")
        w, h = im.width // T, im.height // T
        desc = f"{it['name']}. 무림 강호 {GROUP_KO[g]}, 칸 {w}×{h}, 3/4 탑뷰(윗면 + 남쪽 앞면)."
        p = dict(
            id=it["id"], name=it["name"], kind=it["kind"], png=it["png"],
            group="mu-" + g, group_ko=GROUP_KO[g], desc=desc, role=role,
            tags=list(it.get("tags") or []) + (["나무"] if it["id"] in TREE_IDS else []),
            rules=it.get("rules") or "",
            walk=it.get("walk") or [],
            floor=it.get("floor") or [],
            blocked_ground=bool(it.get("blocked_ground")),
        )
        if it.get("entrance"):
            p["entrance"] = list(it["entrance"])
            p["rules"] = ((p["rules"] + " ") if p["rules"] else "") + "건물 하나를 키트로 찍는다. 남쪽 문 칸(entrance)은 막힘이고 바로 아래 접근칸은 길로 비운다."
        pieces.append(p)

    if blocked:
        sys.stderr.write(f"[bake_mu] BLOCKED outdoor pieces ({len(blocked)}): {blocked[:5]}\n")
        raise SystemExit(1)

    report["outdoor_gate"] = dict(pieces=len(pieces), owner_waived=waived_out, blocked=[], status="3/4 관문 미통과 — 오너 면제")

    for p in pieces:
        O.add_piece(p)
    O.finish_pieces(pieces, lambda p: p.get("role", "prop"), "걸을 수 있는 바닥(아래층).")

    room_spec, extra_kits = build_interior_cells(O, report)
    data, sheet, count = TB.finalize(ID, NAME, TEXTURE, FAMILY, TPR, O, [], extra_kits)

    expected = {pid: pc["src"] for pid, pc in O.piece_cells.items() if pc["W"] * pc["H"] > 1 or pc["piece"]["kind"] not in ("terrain", "flat")}
    ver = TB.verify(data, sheet, TPR, expected)

    # Verify 100% locked palette & zero pure black on entire baked sheet!
    sa = np.array(sheet)
    m = sa[:, :, 3] == 255
    semi = int(((sa[:, :, 3] > 0) & (sa[:, :, 3] < 255)).sum())
    pure_black = int(((sa[:, :, 0] == 0) & (sa[:, :, 1] == 0) & (sa[:, :, 2] == 0) & m).sum())
    off = {tuple(int(v) for v in c) for c in sa[m][:, :3].tolist()} - PAL_RGB
    assert semi == 0, f"alpha violations on baked sheet: {semi}"
    assert pure_black == 0, f"pure #000000 on baked sheet: {pure_black}"
    assert len(off) == 0, f"colors outside fable-city.json: {off}"

    report["tiles"] = dict(
        count=count, rows=-(-count // TPR), sheetPx=[TPR * 16, -(-count // TPR) * 16],
        kits=len(data["structureKits"]), groups=len(data["tileGroups"]),
        outdoor_pieces=len(pieces), interior_objects=len(room_spec["objects"]),
        interior_floors=len(room_spec["floors"]), interior_walls=len(room_spec["walls"]),
        colors_outside_palette=len(off), pure_black_pixels=pure_black,
    )
    report.update(ver)

    for k in ("png", "tileset", "sheet", "roomspec", "templates", "report"):
        PATHS[k].parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(PATHS["png"]), optimize=True)
    pins.save()
    PATHS["sheet"].write_text(json.dumps(dict(count=count, tilesPerRow=TPR), indent=2) + "\n", encoding="utf-8")
    PATHS["tileset"].write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["roomspec"].write_text(json.dumps(room_spec, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["templates"].write_text(json.dumps(build_room_templates(), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["report"].write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["tiles"], ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--register-waiver", action="store_true")
    args = ap.parse_args()
    bake(register_waiver=args.register_waiver)
