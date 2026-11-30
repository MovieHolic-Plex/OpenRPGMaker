#!/usr/bin/env python3
"""wizarding_world v2 Carbon Medium 확장 굽기 — 기존 0..2869 칸(원본 + Phase 7 15종)을 보존한 채
64종 신규 Carbon Medium 에셋 + 16px 야외 지형 분할 20종 + 실내 바닥/벽 변형 타일 + 방 견본 11종을 덧붙여 굽는다.

  python3 scripts/content/wizarding/bake_wz_v2.py        # 면제/관문 검사 후 굽기 (미통과·화소 변경 시 exit 1)
  python3 scripts/content/wizarding/bake_wz_v2.py --dry  # 보고만

오너 면제 기록(`harness-data/object-gate/waivers/*.json`)은 화소 해시에 묶인 별도 오너 결정으로만 관리하며 이 스크립트가 갱신하지 않는다.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "jp-city"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-wizarding-v3"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-wizarding-v5"))

import object_gate as OG  # noqa: E402
import bake_lib as BL     # noqa: E402
import autotile_v3 as AT  # noqa: E402
import bake_v5_into_wz as BV5  # noqa: E402

T = 16
TPR = 48
WAIVER_BATCH_ID = "owner-ogv2-wizarding-v2-2026-11-29"
V3_WAIVER_BATCH_ID = "owner-ogv2-wizarding-v3-floors-2026-11-29"
V4_WAIVER_BATCH_ID = "owner-ogv2-wizarding-v4-beodeul-overhaul-2026-11-29"

PIECES_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"
SLICED_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "sliced"
V3_BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3"
V3_PIECES_DIR = V3_BUNDLE_DIR / "pieces"
V3_AUTOTILE_DIR = V3_BUNDLE_DIR / "autotile"
V3_ASSEMBLED_DIR = V3_BUNDLE_DIR / "assembled"
V4_BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v4"
V4_PIECES_DIR = V4_BUNDLE_DIR / "pieces"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

PATHS = dict(
    png=ROOT / "public/assets/wizarding-world/wizarding-world-chipset.png",
    tileset=ROOT / "src/assets/wizardingWorldTileset.json",
    sheet=ROOT / "src/assets/wizardingWorldSheet.json",
    roomspec=ROOT / "src/assets/wizardingRoomSpec.json",
    templates=ROOT / "src/assets/wizardingRoomTemplates.json",
    pins=ROOT / "tiledata/wizarding/v2-pins.json",
    report=ROOT / "tiledata/wizarding/v2-bake-report.json",
)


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


def assert_clean_fable_sprite(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    semi = int(((arr[:, :, 3] > 0) & (arr[:, :, 3] < 255)).sum())
    if semi != 0:
        raise ValueError(f"{label}: semi-transparent pixels={semi}")
    vis = arr[:, :, 3] == 255
    pb = int(((arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0) & vis).sum())
    if pb != 0:
        raise ValueError(f"{label}: pure #000000 pixels={pb}")
    off = {tuple(int(v) for v in c) for c in arr[vis][:, :3].tolist()} - PAL_RGB
    if len(off) != 0:
        raise ValueError(f"{label}: off-palette colors={off}")


def wz_gate_disposition(png: str | Path, kind: str) -> str:
    p = str(png)
    sha = OG.pixel_sha256(p)
    why_bundle = OG.refusal(p, kind=kind, context="bundle")
    if why_bundle is None:
        if OG.read_owner_waiver(sha) and OG.refusal(p, kind=kind, context="store") is not None:
            return "owner_waived"
        return "pass"
    r = OG.read_receipt(sha)
    if r and r.get("kind") == kind and r.get("verdict") == "pass" and "보정되지 않았다" in why_bundle:
        return "provisional"
    return why_bundle


def gate_summary_status(passed: int, provisional: int, waived: int) -> str:
    if waived > 0 and passed == 0 and provisional == 0:
        return "3/4 관문 미통과 — 오너 면제"
    if waived > 0:
        return f"3/4 관문 부분 통과({passed}) · 임시({provisional}) · 오너 면제({waived})"
    if provisional > 0:
        return "3/4 관문 임시통과(프로필 미보정)"
    return "3/4 관문 통과"


# 1) Outdoor 2x2 Terrains -> sliced into 20 16x16 sub-tiles
OUTDOOR_TERRAINS = [
    ("wz-v2-ter-highland-grass", "스코틀랜드 고원 이끼 잔디", ["잔디", "풀밭", "바닥"], False),
    ("wz-v2-ter-castle-courtyard", "마법학교 안뜰 석회암 판석 길", ["포석", "돌길", "골목", "안뜰", "바닥"], False),
    ("wz-v2-ter-snow-cobble", "호그스미드 눈 내린 조약돌 골목", ["눈길", "골목", "포석", "호그스미드", "바닥"], False),
    ("wz-v2-ter-quidditch-turf", "퀴디치 경기장 백선 잔디 바닥", ["퀴디치", "잔디", "구장", "바닥"], False),
    ("wz-v2-ter-black-lake", "검은 호수 심연 물결 수면", ["검은호수", "물", "호수"], True),
]

# 2) 10 Enterable Buildings: (id, w, h, door_dx, door_w, ko, desc, tags)
OUTDOOR_BUILDINGS = [
    ("wz-v2-bld-great-hall", 8, 8, 3, 2, "마법학교 고딕 첨탑 대연회장 본관",
     "높은 슬레이트 박공지붕과 스테인드글라스 장미창, 쌍아치 참나무 정문을 갖춘 마법학교 대연회장 외관.",
     ["마법학교", "대연회장", "성채", "본관"]),
    ("wz-v2-bld-clocktower", 5, 9, 2, 1, "마법학교 황금 문자판 고딕 시계탑",
     "거대한 황금 룬 시계판과 가고일 부벽, 아치 출입문이 우뚝 솟은 성채 시계탑.",
     ["마법학교", "시계탑", "성채", "탑"]),
    ("wz-v2-bld-astronomy-tower", 5, 9, 2, 1, "마법학교 구리 천구의 고딕 천문탑",
     "청록색 구리 돔과 황동 천체망원경 관측 난간을 머리에 인 마법학교 최고층 천문탑.",
     ["마법학교", "천문탑", "관측소", "탑"]),
    ("wz-v2-bld-greenhouse", 6, 6, 2, 2, "마법학교 연철 유리 지붕 약초학 온실동",
     "연철 격자 유리 지붕 너머로 푸른 마법 식물과 약초 화분이 비치는 약초학 온실 건물.",
     ["마법학교", "온실", "약초학", "식물원"]),
    ("wz-v2-bld-honeydukes", 6, 6, 2, 2, "호그스미드 박하 지붕 마법 과자점 허니듀크",
     "민트색 지붕과 분홍 줄무늬 차양 아래 형형색색 사탕 병이 가득 진열된 마법 과자점.",
     ["마법학교", "호그스미드", "과자점", "상점"]),
    ("wz-v2-bld-three-broomsticks", 7, 7, 3, 1, "호그스미드 눈 덮인 박공 스리브룸스틱스 주점",
     "소복이 눈 쌓인 급경사 지붕과 세 자루 빗자루 간판, 따뜻한 호박빛 창문이 반기는 마을 여관 주점.",
     ["마법학교", "호그스미드", "주점", "여관"]),
    ("wz-v2-bld-tome-scroll-shop", 5, 6, 2, 1, "호그스미드 고서적 양피지 마법 서점",
     "깃펜 간판과 가죽 장정 마도서·두루마리가 쇼윈도에 쌓인 마법 서적 상점.",
     ["마법학교", "호그스미드", "서점", "상점"]),
    ("wz-v2-bld-joke-shop", 5, 6, 2, 1, "마법사가 보라·주황 장난감 폭죽 상점",
     "화려한 보라·주황 외벽과 별빛 폭죽 쇼윈도가 시선을 끄는 마법 장난감 가게.",
     ["마법학교", "호그스미드", "장난감점", "상점"]),
    ("wz-v2-bld-hagrid-hut", 5, 5, 2, 1, "금지된 숲 가장자리 호박밭 숲지기 돌오두막",
     "연기 피어오르는 굴뚝과 둥근 거친 돌담, 큼지막한 호박이 놓인 숲지기 오두막.",
     ["마법학교", "오두막", "숲지기", "금지된숲"]),
    ("wz-v2-bld-boathouse", 6, 6, 2, 2, "검은 호수 고딕 수문 나룻배 선착장 창고",
     "호수 수면 위로 고딕 석조 수문 아치와 등불 계류장이 열린 성채 보트 선착장.",
     ["마법학교", "보트창고", "선착장", "검은호수"]),
]

# 3) Outdoor Structures, Walls, Bridge, Gate, Trees & Props:
# (id, gate_kind, mode, w, h, ko, desc, tags)
OUTDOOR_STRUCTS_PROPS = [
    ("wz-v2-gate-boar-arch", "structure", "arch", 6, 5, "마법학교 날개 달린 멧돼지 석상 정문 아치",
     "양쪽 석주 위에 날개 달린 청동 멧돼지 수호상을 올리고 연철 문짝을 활짝 연 교문 아치.",
     ["마법학교", "교문", "정문", "아치"]),
    ("wz-v2-prop-viaduct-bridge", "structure", "bridge", 4, 3, "마법학교 고딕 석조 구름다리 보도교",
     "이끼 낀 아치 교각과 석조 난간 사이로 판석 길이 이어지는 호수·해자 석교.",
     ["마법학교", "다리", "석교", "수로"]),
    ("wz-v2-wall-cloister-h", "structure", "wall", 4, 3, "마법학교 고딕 회랑 아치 담장 가로채",
     "트레이서리 아치 창과 슬레이트 지붕을 얹은 석회암 성채 가로 회랑 담장.",
     ["마법학교", "회랑", "담장", "성벽"]),
    ("wz-v2-wall-cloister-v", "structure", "wall", 2, 4, "마법학교 고딕 회랑 아치 담장 세로채",
     "남북으로 이어지는 슬레이트 용마루와 석회암 부벽 성채 세로 회랑 담장.",
     ["마법학교", "회랑", "담장", "성벽"]),
    ("wz-v2-qd-tower-crimson", "structure", "prop", 3, 6, "퀴디치 경기장 진홍·황금 사자 응원 관람탑",
     "진홍과 황금 줄무늬 천막을 두른 높은 퀴디치 경기장 기숙사 응원 관람탑.",
     ["마법학교", "퀴디치", "관람탑"]),
    ("wz-v2-qd-tower-emerald", "structure", "prop", 3, 6, "퀴디치 경기장 에메랄드·은빛 뱀 응원 관람탑",
     "에메랄드와 은빛 휘장을 두른 퀴디치 경기장 기숙사 응원 관람탑.",
     ["마법학교", "퀴디치", "관람탑"]),
    ("wz-v2-qd-tower-cobalt", "structure", "prop", 3, 6, "퀴디치 경기장 코발트·청동 독수리 응원 관람탑",
     "푸른 코발트와 청동 깃발이 펄럭이는 퀴디치 경기장 기숙사 응원 관람탑.",
     ["마법학교", "퀴디치", "관람탑"]),
    ("wz-v2-qd-tower-amber", "structure", "prop", 3, 6, "퀴디치 경기장 황금·흑갈 오소리 응원 관람탑",
     "따뜻한 황금빛과 흑갈색 배너로 치장한 퀴디치 경기장 기숙사 응원 관람탑.",
     ["마법학교", "퀴디치", "관람탑"]),
    ("wz-v2-qd-goal-hoops", "front_prop", "prop", 5, 4, "퀴디치 경기장 황금 삼연속 득점 골대",
     "석조 받침대 위로 높이가 다른 세 개의 황금 원형 링이 솟은 퀴디치 득점 골대.",
     ["마법학교", "퀴디치", "골대"]),
    ("wz-v2-qd-trunk-rack", "low_furniture", "prop", 3, 2, "퀴디치 시합 공 궤짝과 비행 빗자루 거치대",
     "가죽 벨트로 묶인 퀴디치 공 궤짝과 윤기 나는 비행 빗자루 네 자루 거치대.",
     ["마법학교", "퀴디치", "빗자루"]),
    ("wz-v2-prop-courtyard-fountain", "structure", "prop", 4, 4, "성채 안뜰 독수리·가고일 팔각 석조 분수대",
     "팔각 석회암 수반 한가운데 날개 편 석상에서 맑은 물줄기가 솟는 성채 안뜰 분수.",
     ["마법학교", "분수대", "안뜰"]),
    ("wz-v2-prop-magic-streetlamp", "front_prop", "prop", 2, 3, "호그스미드 부엉이 이정표 연철 마법 가로등",
     "따뜻한 황금 등불과 나무 방향 표지판 위에 흰 부엉이가 앉아 있는 연철 가로등.",
     ["마법학교", "가로등", "호그스미드"]),
    ("wz-v2-prop-magic-boat", "front_prop", "prop", 2, 3, "검은 호수 뱃머리 등불 마법 나룻배",
     "뱃머리 연철 등불이 은은히 빛나는 신입생 도하용 참나무 마법 나룻배.",
     ["마법학교", "나룻배", "검은호수"]),
    ("wz-v2-prop-thestral-carriage", "front_prop", "prop", 5, 3, "마법학교 황동 초롱 검은 무인 마차",
     "진홍 벨벳 좌석과 금테 큰 바퀴, 따뜻한 황동 초롱을 단 고풍스러운 검은 마차.",
     ["마법학교", "마차", "탈것"]),
    ("wz-v2-nat-whomping-willow", "organic", "tree", 4, 4, "교정 옹이 진 거대 커다란 버드나무",
     "굵고 옹이 진 고목 줄기와 묵직하게 늘어진 가지가 위압감을 주는 마법 버드나무.",
     ["마법학교", "버드나무", "나무"]),
    ("wz-v2-nat-forbidden-pine", "organic", "tree", 3, 4, "금지된 숲 안개 낀 고대 전나무",
     "짙푸른 침엽 층과 이끼 낀 뿌리 옆 발광 버섯이 자라는 금지된 숲 거목.",
     ["마법학교", "전나무", "나무", "금지된숲"]),
    ("wz-v2-nat-pumpkin-patch", "front_prop", "prop", 3, 2, "숲지기 텃밭 대왕 호박 더미와 덩굴",
     "탐스럽게 익은 주황색 대왕 호박들과 푸른 덩굴 잎이 어우러진 텃밭 소품.",
     ["마법학교", "호박밭", "텃밭"]),
]

# 4) Indoor Surfaces (6 Floors, 5 Walls)
INDOOR_FLOORS = [
    ("wz-v2-in-floor-limestone", "마법학교 대연회장 밝은 석회암 판석", ["석회암", "대연회장", "성채"]),
    ("wz-v2-in-floor-oak", "마법도서관 헤링본 참나무 마루", ["마루", "도서관", "상점"]),
    ("wz-v2-in-floor-dungeon", "지하 마법약 교실 이끼 슬레이트 돌바닥", ["지하", "마법약교실", "돌바닥"]),
    ("wz-v2-in-floor-terracotta", "약초학 온실 테라코타 벽돌 바닥", ["온실", "벽돌", "약초학"]),
    ("wz-v2-in-floor-candy-check", "허니듀크 분홍·크림 체크 타일 바닥", ["과자점", "타일", "허니듀크"]),
    ("wz-v2-in-floor-carpet-crimson", "기숙사 금사 문양 진홍 양탄자 바닥", ["카펫", "기숙사", "양탄자"]),
]

# 4b) v3 Outdoor 4x4 Seamless Base Grounds & 47-Shape Blob Autotiles + 8 Calm 4x4 Indoor Floors
V3_OUTDOOR_GROUNDS = [
    ("wz-v3-ter-highland-grass", "스코틀랜드 고원 잔잔한 이끼 잔디", ["잔디", "풀밭", "바닥"]),
    ("wz-v3-ter-snowfield", "호그스미드 겨울 소복한 설원 바탕", ["호그스미드", "눈밭", "설원", "바닥"]),
]

V3_AUTOTILES = [
    ("black-lake", "검은 호수 심연 물가", ["검은호수", "물", "호수", "오토타일"], True),
    ("flagstone-road", "마법학교 석회암 판석 길", ["포석", "돌길", "안뜰", "오토타일"], False),
    ("snow-cobble", "호그스미드 눈둑 조약돌 거리", ["호그스미드", "조약돌", "눈길", "오토타일"], False),
    ("forest-dirt", "금지된 숲 이끼 오솔길", ["금지된숲", "흙길", "오솔길", "오토타일"], False),
    ("quidditch-turf", "퀴디치 경기장 줄깎기 잔디 구장", ["퀴디치", "구장", "잔디", "오토타일"], False),
]

V3_INDOOR_FLOORS = [
    ("wz-v3-in-floor-flagstone", "대연회장·회랑 넓은 석회암 슬래브 바닥", ["석회암", "대연회장", "성채"]),
    ("wz-v3-in-floor-oak-wide", "교실·도서관·주점 긴 참나무 널마루", ["마루", "도서관", "주점", "상점"]),
    ("wz-v3-in-floor-carpet-burgundy", "기숙사·휴게실 톤온톤 버건디 능직 양탄자", ["카펫", "기숙사", "양탄자"]),
    ("wz-v3-in-floor-dungeon-slate", "지하 마법약 교실 청회색 점판암 바닥", ["지하", "마법약교실", "돌바닥"]),
    ("wz-v3-in-floor-sweet-terrazzo", "허니듀크 크림·로즈 파스텔 테라조 타일", ["과자점", "타일", "허니듀크"]),
    ("wz-v3-in-floor-greenhouse-loam", "약초학 온실 다진 흙과 테라코타 디딤돌", ["온실", "흙바닥", "약초학"]),
    ("wz-v3-in-floor-infirmary-marble", "성채 병동 연마 회백색 대리석 바닥", ["병동", "대리석", "성채"]),
    ("wz-v3-in-floor-walnut-herringbone", "지팡이점·천문실 다크 월넛 헤링본 마루", ["지팡이점", "천문실", "헤링본", "마루"]),
]

INDOOR_WALLS = [
    ("wz-v2-in-wall-castle-arch", "마법학교 고딕 첨두창 석회암 벽면", ["성채", "대연회장", "벽면"]),
    ("wz-v2-in-wall-portrait", "움직이는 초상화 참나무 웨인스코팅 벽면", ["초상화", "기숙사", "도서관", "벽면"]),
    ("wz-v2-in-wall-greenhouse", "약초학 온실 덩굴 유리창 벽돌 벽면", ["온실", "유리창", "벽면"]),
    ("wz-v2-in-wall-sweetshop", "허니듀크 민트·분홍 줄무늬 상점 벽면", ["과자점", "상점", "벽면"]),
    ("wz-v2-in-wall-dungeon", "지하 마법약 교실 초록 횃불 석벽", ["지하", "마법약교실", "벽면"]),
]

# 4c) v4 Beodeul-Standard 3x2 (48x32) Calm Indoor Walls, 8px Wall-Top Edges, Doors/Sidedoors, Hangings, Stairs & Flora
V4_WALLS = [
    ("wz-v2-in-wall-castle-arch", "wall-castle-stone", "마법학교 다듬은 석회암 성벽", ["성채", "대연회장", "벽면"]),
    ("wz-v2-in-wall-portrait", "wall-oak-wainscot", "마법학교 회벽과 참나무 웨인스코팅 벽면", ["기숙사", "도서관", "웨인스코팅", "벽면"]),
    ("wz-v2-in-wall-greenhouse", "wall-greenhouse-brick", "약초학 온실 연철 유리창과 벽돌 벽면", ["온실", "유리창", "벽돌", "벽면"]),
    ("wz-v2-in-wall-sweetshop", "wall-shop-plaster", "호그스미드 상점 따뜻한 회벽·목재 징두리 벽면", ["상점", "과자점", "호그스미드", "벽면"]),
    ("wz-v2-in-wall-dungeon", "wall-dungeon-slate", "지하 마법약 교실 청회색 점판암 석벽", ["지하", "마법약교실", "점판암", "벽면"]),
    ("wz-v4-in-wall-infirmary-lime", "wall-infirmary-lime", "성채 병동 밝은 회백 석회암 벽면", ["병동", "천문실", "석회암", "벽면"]),
]

V4_EDGES = [
    ("default", "edge-stone", "석조 성벽 윗면 테두리"),
    ("oak", "edge-oak", "참나무 벽 윗면 테두리"),
    ("dungeon", "edge-dungeon", "지하 점판암 벽 윗면 테두리"),
]

V4_DOORS = [
    ("wz-v2-in-door-gothic", "door-gothic-arch", "door", "마법학교 석조 고딕 아치 열린 통로문",
     "가로 칸막이 1칸 틈에 다는 고딕 첨두 아치 열린 실내 통로문.", ["문", "고딕문", "실내"]),
    ("wz-v4-in-door-oak", "door-oak-frame", "door", "호그스미드·기숙사 참나무 문틀 통로문",
     "가로 칸막이 1칸 틈에 다는 참나무 문틀 열린 실내 통로문.", ["문", "참나무문", "실내"]),
    ("wz-v4-in-sidedoor-stone", "sidedoor-stone", "sidedoor", "성채 석조 옆 칸막이 트인 문목",
     "세로 칸막이 3줄 틈의 통로 칸에 다는 다듬은 돌 끝머리와 돌 문지방.", ["문", "옆문", "문목", "실내"]),
    ("wz-v4-in-sidedoor-oak", "sidedoor-oak", "sidedoor", "상점·기숙사 참나무 옆 칸막이 트인 문목",
     "세로 칸막이 3줄 틈의 통로 칸에 다는 참나무 끝머리와 나무 문지방.", ["문", "옆문", "문목", "실내"]),
]

V4_WALL_HANGINGS = [
    ("wz-v4-in-gothic-window", 2, 0, 0, "hang", "front_prop", [], "마법학교 고딕 첨두 스테인드글라스 창",
     "북쪽 석벽에 선택적으로 거는 밤하늘 빛 고딕 첨두 스테인드글라스 창문.",
     ["창문", "고딕", "스테인드글라스"], "wz-hall", "대연회장·복도"),
    ("wz-v4-in-portrait-cluster", 3, 0, 0, "hang", "front_prop", ["read"], "마법학교 비대칭 마법사 초상화 액자 묶음",
     "크기와 구도가 다른 세 점의 금테 마법사 초상화·풍경화 벽걸이 묶음.",
     ["초상화", "액자", "기숙사"], "wz-dorm", "기숙사·휴게실"),
    ("wz-v4-in-wall-sconce-pair", 2, 0, 0, "hang", "front_prop", [], "마법학교 연철 쌍횃불 벽걸이 촛대",
     "북쪽 석벽에 거는 따뜻한 불꽃의 연철 벽걸이 쌍횃불.",
     ["횃불", "조명", "지하"], "wz-hall", "대연회장·복도"),
]

V4_STAIRS = [
    ("wz-v4-stair-stone-up", 2, 3, "up", "마법학교 성채 석조 오르막 계단",
     "조각 석조 난간과 디딤돌이 북쪽으로 오르는 3/4 성채 돌계단.", ["계단", "stairs", "성채", "석조"]),
    ("wz-v4-stair-stone-down", 2, 2, "down", "마법학교 성채 석조 내리막 계단",
     "석조 난간 턱 안쪽으로 지하 층계참이 내려가는 3/4 성채 내리막 돌계단.", ["계단", "stairs", "성채", "지하"]),
    ("wz-v4-stair-oak-up", 2, 3, "up", "호그스미드·기숙사 참나무 오르막 계단",
     "깎은 기둥 난간과 따뜻한 참나무 디딤판으로 위층에 오르는 3/4 나무 계단.", ["계단", "stairs", "참나무", "실내"]),
    ("wz-v4-stair-oak-down", 2, 2, "down", "호그스미드·기숙사 참나무 내리막 계단",
     "참나무 난간 턱 너머 아래층으로 내려가는 3/4 나무 내리막 계단.", ["계단", "stairs", "참나무", "지하"]),
]

V4_OUTDOOR_PROPS = [
    ("wz-v4-nat-snow-pine", "organic", "tree", 3, 4, "호그스미드 눈 덮인 고대 전나무",
     "소복한 흰 눈더미가 짙푸른 침엽 가지 위에 얹혀 설원에 자연스럽게 녹아드는 전나무.",
     ["호그스미드", "눈소나무", "나무", "설원"]),
    ("wz-v4-nat-snow-pine-small", "organic", "tree", 2, 3, "호그스미드 작은 눈 덮인 가문비나무",
     "상점가 골목과 눈밭 가장자리를 채우는 아담한 눈 덮인 가문비나무.",
     ["호그스미드", "눈소나무", "나무", "설원"]),
    ("wz-v4-nat-highland-oak", "organic", "tree", 4, 4, "스코틀랜드 고원 거대 참나무",
     "풍성한 3/4 다층 수관과 묵직한 뿌리 밑동을 갖춘 고원 활엽 거목.",
     ["마법학교", "참나무", "나무", "숲"]),
    ("wz-v4-nat-courtyard-hedge", "structure", "prop", 3, 2, "성채 안뜰 석조 연석 회양목 생울타리",
     "다듬은 석회암 화단 연석 위에 단정히 깎은 3/4 회양목 생울타리.",
     ["마법학교", "생울타리", "정원", "안뜰"]),
    ("wz-v4-nat-lake-reeds-rock", "organic", "prop", 2, 2, "검은 호수 물가 갈대와 이끼 바위",
     "이끼 낀 고원 암석과 물가 부들·갈대 수풀이 어우러진 호숫가 자연물.",
     ["검은호수", "바위", "갈대", "자연"]),
]

V4_OGV2_UPGRADES = [
    ("wz-ogv2-house-hourglass-pedestal", 3, 1, 32, "wall", "tall_furniture", ["read"],
     "마법학교 사대 기숙사 보석 점수 모래시계대",
     "조각 석회암 기단과 고풍 청동 기둥 안에 루비·에메랄드·사파이어·호박 보석 모래가 담긴 점수대.",
     ["대연회장", "모래시계", "기숙사점수", "마법학교"], "wz-hall", "대연회장·복도"),
    ("wz-ogv2-floating-candelabra-hearth", 3, 1, 32, "wall", "tall_furniture", ["light"],
     "기숙사 휴게실 마법 불꽃 석조 벽난로",
     "문장 부조가 새겨진 깊은 석조 벽난로와 에메랄드·호박빛 마법 불꽃 및 황동 촛대.",
     ["기숙사", "휴게실", "벽난로", "조명"], "wz-dorm", "기숙사·휴게실"),
    ("wz-ogv2-sorting-lectern-owl", 3, 1, 32, "floor", "tall_furniture", ["read"],
     "마법학교 청동 부엉이 교장 연단",
     "버건디 양탄자가 깔린 석조 단상 위에 고풍 청동 부엉이 독서대와 마법서를 올린 연단.",
     ["대연회장", "연단", "교장석", "마법학교"], "wz-hall", "대연회장·복도"),
]

# 5) 20 Indoor Furniture Objects:
# (id, w, h, up, kind, gate_kind, use, ko, desc, tags, cat, cat_ko)
INDOOR_OBJECTS = [
    ("wz-v2-in-banners-four", 4, 0, 0, "hang", "front_prop", [], "대연회장 사대 기숙사 문장 실크 걸개 휘장",
     "사자·뱀·독수리·오소리 네 기숙사 금실 문장이 나란히 걸린 대연회장 벽면 휘장.",
     ["대연회장", "휘장", "기숙사"], "wz-hall", "대연회장·복도"),
    ("wz-v2-in-knight-armor", 2, 1, 32, "wall", "tall_furniture", ["search"], "성채 복도 미늘창 든 마법 판금 기사 갑옷",
     "석조 받침대 위 진홍 깃털 투구와 미늘창을 쥔 채 복도를 지키는 은빛 판금 갑주.",
     ["복도", "갑옷", "성채"], "wz-hall", "대연회장·복도"),
    ("wz-v2-in-talking-gargoyle", 2, 1, 32, "wall", "tall_furniture", ["read"], "교장실 입구 날개 편 석조 수호 가고일 석상",
     "암호를 말하면 길을 비켜 주는 날개 편 회백색 고딕 수호 가고일 석상.",
     ["복도", "가고일", "교장실"], "wz-hall", "대연회장·복도"),
    ("wz-v2-in-trophy-case", 3, 1, 32, "wall", "tall_furniture", ["read", "search"], "마법학교 황금 우승컵·방패 유리 트로피 진열장",
     "역대 퀴디치 우승컵과 기숙사 상패, 메달이 반짝이는 참나무 유리 진열장.",
     ["복도", "트로피", "진열장"], "wz-hall", "대연회장·복도"),
    ("wz-v2-in-student-desk", 3, 1, 16, "floor", "low_furniture", ["sit", "read"], "마법 교실 양피지·깃펜·잉크병 2인용 학생 책상",
     "펼친 양피지 두루마리와 흰 깃펜, 주문서가 놓인 2인용 참나무 수업 책상과 벤치.",
     ["교실", "책상", "수업"], "wz-class", "교실·도서관"),
    ("wz-v2-in-chalkboard-orrery", 3, 1, 32, "wall", "tall_furniture", ["read"], "마법 교실 천체 룬 칠판과 황동 혼천의 세트",
     "별자리 룬 도형이 그려진 대형 흑칠판과 회전하는 황동 행성 모형 혼천의.",
     ["교실", "칠판", "혼천의", "천문"], "wz-class", "교실·도서관"),
    ("wz-v2-in-divination-table", 2, 1, 16, "floor", "low_furniture", ["read"], "점술 교실 수정구슬과 찻잔 벨벳 원형 탁자",
     "금술 달린 진홍 벨벳 덮개 위로 푸른 빛 수정구슬과 찻잎 점 찻잔이 놓인 원탁.",
     ["점술", "수정구슬", "탁자"], "wz-class", "교실·도서관"),
    ("wz-v2-in-boggart-wardrobe", 2, 1, 32, "wall", "tall_furniture", ["open", "search"], "방어술 교실 거울 문짝 고풍 마호가니 옷장",
     "깎은 빗면 거울과 황동 열쇠 구멍이 달린 묵직한 고풍 보가트 실습 옷장.",
     ["교실", "기숙사", "옷장"], "wz-class", "교실·도서관"),
    ("wz-v2-in-library-reading", 3, 1, 16, "floor", "low_furniture", ["read", "sit"], "마법도서관 녹색 갓 램프와 마도서 열람 책상",
     "에메랄드 유리 갓 스탠드 불빛 아래 두꺼운 마법서와 책더미가 놓인 도서관 열람상.",
     ["도서관", "열람대", "책상"], "wz-class", "교실·도서관"),
    ("wz-v2-in-infirmary-bed", 2, 2, 16, "floor", "low_furniture", ["sleep", "heal"], "성채 병동 흰 연철 프레임 새하얀 입원 침대",
     "황동 구슬 장식 흰 철제 프레임에 빳빳한 흰 시트와 담요를 정돈한 병동 침대.",
     ["병동", "침대", "의무실"], "wz-infirmary", "병동·온실"),
    ("wz-v2-in-folding-screen", 3, 1, 16, "floor", "tall_furniture", [], "성채 병동 금빛 별문양 삼폭 가림막 병풍",
     "환자 침상을 아늑하게 가려 주는 크림색 천과 참나무 틀의 3폭 접이식 가림막.",
     ["병동", "병풍", "가림막"], "wz-infirmary", "병동·온실"),
    ("wz-v2-in-herb-planter", 3, 1, 16, "floor", "low_furniture", ["search"], "약초학 온실 발광 약초와 덩굴 긴 재배 화단",
     "붉은 벽돌과 나무 틀 안에 푸른 약초와 빛나는 황금 열매 덩굴이 자라는 긴 화단.",
     ["온실", "약초학", "화단"], "wz-infirmary", "병동·온실"),
    ("wz-v2-in-plush-sofa", 3, 1, 16, "floor", "low_furniture", ["sit"], "기숙사 휴게실 단추 누빔 진홍 벨벳 쿠션 소파",
     "벽난로 앞에 놓기 좋은 황금 쿠션과 진홍 단추 누빔 벨벳 3인용 푹신한 소파.",
     ["기숙사", "휴게실", "소파"], "wz-dorm", "기숙사·휴게실"),
    ("wz-v2-in-wizard-chess", 2, 1, 16, "floor", "low_furniture", ["sit"], "기숙사 휴게실 움직이는 석상 마법사 체스 탁자",
     "대리석 체스판 위에서 홍·백 기사 말들이 살아 움직이는 호두나무 게임 탁자.",
     ["기숙사", "휴게실", "체스"], "wz-dorm", "기숙사·휴게실"),
    ("wz-v2-in-steamer-trunk", 2, 1, 16, "floor", "low_furniture", ["open", "search"], "기숙사 황동 장식 학기 트렁크와 부엉이 새장",
     "기숙사 목도리와 책이 삐져나온 가죽 학기 트렁크 위에 흰 올빼미 황동 새장을 얹은 짐.",
     ["기숙사", "트렁크", "새장"], "wz-dorm", "기숙사·휴게실"),
    ("wz-v2-in-mirror-erised", 2, 1, 32, "wall", "tall_furniture", ["read"], "소망을 비추는 황금 박공 조각 전신 거울",
     "고대 명문이 새겨진 화려한 황금 첨탑 테두리와 발톱 받침을 갖춘 신비한 전신 거울.",
     ["거울", "소망의거울", "복도"], "wz-dorm", "기숙사·휴게실"),
    ("wz-v2-in-candy-shelves", 3, 1, 32, "wall", "tall_furniture", ["search", "counter"], "허니듀크 색색 유리병 사탕·초콜릿 진열 선반",
     "민트색 목조 장식장 가득 온갖 맛 강낭콩 젤리 병과 개구리 초콜릿 상자가 진열된 선반.",
     ["과자점", "허니듀크", "진열장"], "wz-shop", "호그스미드 상점·주점"),
    ("wz-v2-in-candy-table", 3, 1, 16, "floor", "low_furniture", ["search"], "허니듀크 줄무늬 식탁보 사탕 바구니 시식 매대",
     "분홍·크림 줄무늬 식탁보 위에 막대사탕 병과 케이크 상자를 풍성히 올린 중앙 매대.",
     ["과자점", "허니듀크", "매대"], "wz-shop", "호그스미드 상점·주점"),
    ("wz-v2-in-butterbeer-bar", 3, 1, 32, "wall", "tall_furniture", ["counter"], "스리브룸스틱스 오크통 거품 버터맥주 바 카운터",
     "참나무 맥주통 탭과 거품 넘치는 버터맥주 잔들이 늘어선 호그스미드 주점 바 카운터.",
     ["주점", "버터맥주", "카운터"], "wz-shop", "호그스미드 상점·주점"),
    ("wz-v2-in-tavern-booth", 3, 1, 16, "floor", "low_furniture", ["sit"], "스리브룸스틱스 황동 등불과 버터맥주 목조 부스석",
     "등받이 긴 나무 벤치 사이 참나무 식탁 위 거품 가득한 버터맥주 잔이 놓인 주점 좌석.",
     ["주점", "버터맥주", "식탁"], "wz-shop", "호그스미드 상점·주점"),
]


def ensure_sliced_terrains() -> list[tuple[str, Path, str, list[str], bool]]:
    SLICED_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for prefix, ko_base, tags, blocked in OUTDOOR_TERRAINS:
        src = Image.open(PIECES_DIR / f"{prefix}.png").convert("RGBA")
        assert_clean_fable_sprite(src, prefix)
        for suf, cx, cy, ko_num in [("a", 0, 0, "일"), ("b", 1, 0, "이"), ("c", 0, 1, "삼"), ("d", 1, 1, "사")]:
            sp = SLICED_DIR / f"{prefix}-{suf}.png"
            src.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T)).save(sp)
            out.append((f"{prefix}-{suf}", sp, f"{ko_base} 조각 {ko_num}", tags, blocked))
    return out


def build_room_templates() -> dict:
    """11 multi-room Wizarding World & Hogsmeade indoor programs (all >= 100 cells, calm 4x4 v3 floors!)."""
    templates = [
        # 1. 대연회장 & 초상화 회랑 (wz-great-hall)
        dict(
            id="wz-great-hall:great_hall#0", map="wz-great-hall", building="wz_great_hall", kind="great_hall",
            w=14, h=9, floor="wz-v3-in-floor-flagstone", wall="wz-v2-in-wall-castle-arch",
            items=[
                dict(t="o", id="wz-v2-in-banners-four", x=7, y=0),
                dict(t="o", id="wz-ogv2-house-hourglass-pedestal", x=1, y=2),
                dict(t="o", id="wz-v2-in-talking-gargoyle", x=11, y=2),
                dict(t="o", id="wz-ogv2-sorting-lectern-owl", x=7, y=3),
                dict(t="o", id="wz-ogv2-great-hall-feast-table", x=1, y=6),
                dict(t="o", id="wz-ogv2-great-hall-feast-table", x=8, y=6),
            ],
        ),
        dict(
            id="wz-great-hall:corridor#0", map="wz-great-hall", building="wz_great_hall", kind="corridor",
            w=12, h=7, floor="wz-v3-in-floor-flagstone", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-v4-in-portrait-cluster", x=3, y=0),
                dict(t="o", id="wz-v2-in-knight-armor", x=1, y=2),
                dict(t="o", id="wz-v2-in-trophy-case", x=6, y=2),
                dict(t="o", id="wz-v2-in-mirror-erised", x=9, y=2),
            ],
        ),

        # 2. 기숙사 휴게실 & 서재 라운지 (wz-common-room)
        dict(
            id="wz-common-room:common#0", map="wz-common-room", building="wz_common_room", kind="common",
            w=11, h=8, floor="wz-v3-in-floor-carpet-burgundy", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-ogv2-floating-candelabra-hearth", x=4, y=2),
                dict(t="o", id="wz-v2-in-trophy-case", x=1, y=2),
                dict(t="o", id="wz-v2-in-mirror-erised", x=8, y=2),
                dict(t="o", id="wz-v2-in-plush-sofa", x=2, y=5),
                dict(t="o", id="wz-v2-in-wizard-chess", x=7, y=5),
            ],
        ),
        dict(
            id="wz-common-room:study#0", map="wz-common-room", building="wz_common_room", kind="study",
            w=9, h=7, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-ogv2-chained-grimoire-shelves", x=1, y=2),
                dict(t="o", id="wz-v2-in-chalkboard-orrery", x=5, y=2),
                dict(t="o", id="wz-v2-in-library-reading", x=2, y=4),
                dict(t="o", id="wz-v2-in-divination-table", x=6, y=4),
            ],
        ),

        # 3. 기숙사 사주 침실 & 휴게실 (wz-dorm, home: true)
        dict(
            id="wz-dorm:dorm#0", map="wz-dorm", building="wz_dorm", kind="dorm",
            w=11, h=8, floor="wz-v3-in-floor-carpet-burgundy", wall="wz-v2-in-wall-castle-arch",
            items=[
                dict(t="o", id="wz-v4-in-gothic-window", x=4, y=0),
                dict(t="o", id="wz-v2-in-boggart-wardrobe", x=1, y=2),
                dict(t="o", id="wz-v2-in-mirror-erised", x=8, y=2),
                dict(t="o", id="wz-ogv2-fourposter-magic-bed", x=2, y=4),
                dict(t="o", id="wz-ogv2-fourposter-magic-bed", x=7, y=4),
                dict(t="o", id="wz-v2-in-steamer-trunk", x=2, y=6),
                dict(t="o", id="wz-v2-in-steamer-trunk", x=7, y=6),
            ],
        ),
        dict(
            id="wz-dorm:lounge#0", map="wz-dorm", building="wz_dorm", kind="lounge",
            w=9, h=7, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-v4-in-portrait-cluster", x=1, y=0),
                dict(t="o", id="wz-ogv2-floating-candelabra-hearth", x=5, y=2),
                dict(t="o", id="wz-v2-in-plush-sofa", x=1, y=4),
                dict(t="o", id="wz-v2-in-wizard-chess", x=6, y=4),
            ],
        ),

        # 4. 지하 마법약 교실 & 시약 창고 (wz-potions)
        dict(
            id="wz-potions:potions_lab#0", map="wz-potions", building="wz_potions", kind="potions_lab",
            w=12, h=8, floor="wz-v3-in-floor-dungeon-slate", wall="wz-v2-in-wall-dungeon",
            items=[
                dict(t="o", id="wz-v4-in-wall-sconce-pair", x=4, y=0),
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=1, y=2),
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=8, y=2),
                dict(t="o", id="wz-ogv2-cauldron-brewing-bench", x=2, y=5),
                dict(t="o", id="wz-ogv2-cauldron-brewing-bench", x=7, y=5),
            ],
        ),
        dict(
            id="wz-potions:apothecary_store#0", map="wz-potions", building="wz_potions", kind="apothecary_store",
            w=8, h=7, floor="wz-v3-in-floor-walnut-herringbone", wall="wz-v2-in-wall-dungeon",
            items=[
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=2, y=2),
                dict(t="o", id="wz-v2-in-student-desk", x=1, y=4),
                dict(t="o", id="wz-ogv2-pensieve-basin-stand", x=5, y=4),
            ],
        ),

        # 5. 도서관 금서구역 & 천문·점술 연구실 (wz-library)
        dict(
            id="wz-library:library_stacks#0", map="wz-library", building="wz_library", kind="library_stacks",
            w=12, h=8, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-ogv2-chained-grimoire-shelves", x=1, y=2),
                dict(t="o", id="wz-ogv2-chained-grimoire-shelves", x=5, y=2),
                dict(t="o", id="wz-v2-in-boggart-wardrobe", x=9, y=2),
                dict(t="o", id="wz-v2-in-library-reading", x=2, y=5),
                dict(t="o", id="wz-v2-in-library-reading", x=7, y=5),
            ],
        ),
        dict(
            id="wz-library:astronomy_study#0", map="wz-library", building="wz_library", kind="astronomy_study",
            w=9, h=7, floor="wz-v3-in-floor-walnut-herringbone", wall="wz-v4-in-wall-infirmary-lime",
            items=[
                dict(t="o", id="wz-v4-in-gothic-window", x=4, y=0),
                dict(t="o", id="wz-v2-in-chalkboard-orrery", x=1, y=2),
                dict(t="o", id="wz-v2-in-talking-gargoyle", x=6, y=2),
                dict(t="o", id="wz-v2-in-divination-table", x=2, y=4),
                dict(t="o", id="wz-ogv2-pensieve-basin-stand", x=5, y=4),
            ],
        ),

        # 6. 약초학 유리온실 & 모종실 (wz-greenhouse)
        dict(
            id="wz-greenhouse:conservatory#0", map="wz-greenhouse", building="wz_greenhouse", kind="conservatory",
            w=12, h=8, floor="wz-v3-in-floor-greenhouse-loam", wall="wz-v2-in-wall-greenhouse",
            items=[
                dict(t="o", id="wz-ogv2-mandrake-potting-table", x=2, y=3),
                dict(t="o", id="wz-ogv2-mandrake-potting-table", x=7, y=3),
                dict(t="o", id="wz-v2-in-herb-planter", x=2, y=5),
                dict(t="o", id="wz-v2-in-herb-planter", x=7, y=5),
            ],
        ),
        dict(
            id="wz-greenhouse:potting_shed#0", map="wz-greenhouse", building="wz_greenhouse", kind="potting_shed",
            w=8, h=7, floor="wz-v3-in-floor-flagstone", wall="wz-v2-in-wall-greenhouse",
            items=[
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=2, y=2),
                dict(t="o", id="wz-v2-in-herb-planter", x=2, y=4),
            ],
        ),

        # 7. 성채 병동 & 치유사 집무실 (wz-infirmary)
        dict(
            id="wz-infirmary:hospital_ward#0", map="wz-infirmary", building="wz_infirmary", kind="hospital_ward",
            w=12, h=8, floor="wz-v3-in-floor-infirmary-marble", wall="wz-v4-in-wall-infirmary-lime",
            items=[
                dict(t="o", id="wz-v4-in-gothic-window", x=5, y=0),
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=1, y=2),
                dict(t="o", id="wz-v2-in-mirror-erised", x=9, y=2),
                dict(t="o", id="wz-v2-in-infirmary-bed", x=2, y=4),
                dict(t="o", id="wz-v2-in-folding-screen", x=5, y=4),
                dict(t="o", id="wz-v2-in-infirmary-bed", x=9, y=4),
            ],
        ),
        dict(
            id="wz-infirmary:healer_office#0", map="wz-infirmary", building="wz_infirmary", kind="healer_office",
            w=8, h=7, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-v2-in-boggart-wardrobe", x=1, y=2),
                dict(t="o", id="wz-ogv2-potion-vial-cabinet", x=4, y=2),
                dict(t="o", id="wz-v2-in-library-reading", x=2, y=4),
            ],
        ),

        # 8. 부엉이 우편탑 & 접수 창구 (wz-owlery)
        dict(
            id="wz-owlery:owl_roost#0", map="wz-owlery", building="wz_owlery", kind="owl_roost",
            w=11, h=8, floor="wz-v3-in-floor-flagstone", wall="wz-v2-in-wall-castle-arch",
            items=[
                dict(t="o", id="wz-v2-in-talking-gargoyle", x=4, y=2),
                dict(t="o", id="wz-ogv2-owl-perch-roost", x=1, y=4),
                dict(t="o", id="wz-ogv2-owl-perch-roost", x=7, y=4),
                dict(t="o", id="wz-v2-in-steamer-trunk", x=4, y=5),
            ],
        ),
        dict(
            id="wz-owlery:post_counter#0", map="wz-owlery", building="wz_owlery", kind="post_counter",
            w=9, h=7, floor="wz-v3-in-floor-walnut-herringbone", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-ogv2-wand-boxes-counter", x=3, y=2),
                dict(t="o", id="wz-v2-in-student-desk", x=2, y=4),
            ],
        ),

        # 9. 허니듀크 마법 과자점 & 포장실 (wz-honeydukes)
        dict(
            id="wz-honeydukes:sweet_shop#0", map="wz-honeydukes", building="wz_honeydukes", kind="sweet_shop",
            w=11, h=8, floor="wz-v3-in-floor-sweet-terrazzo", wall="wz-v2-in-wall-sweetshop",
            items=[
                dict(t="o", id="wz-v2-in-candy-shelves", x=1, y=2),
                dict(t="o", id="wz-v2-in-candy-shelves", x=6, y=2),
                dict(t="o", id="wz-v2-in-candy-table", x=2, y=5),
                dict(t="o", id="wz-v2-in-candy-table", x=6, y=5),
            ],
        ),
        dict(
            id="wz-honeydukes:candy_backroom#0", map="wz-honeydukes", building="wz_honeydukes", kind="candy_backroom",
            w=8, h=7, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-sweetshop",
            items=[
                dict(t="o", id="wz-v2-in-candy-shelves", x=2, y=2),
                dict(t="o", id="wz-v2-in-steamer-trunk", x=2, y=4),
            ],
        ),

        # 10. 지팡이·마도서 상점 (wz-wandshop)
        dict(
            id="wz-wandshop:wand_parlor#0", map="wz-wandshop", building="wz_wandshop", kind="wand_parlor",
            w=11, h=8, floor="wz-v3-in-floor-walnut-herringbone", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-ogv2-wand-boxes-counter", x=1, y=2),
                dict(t="o", id="wz-ogv2-wand-boxes-counter", x=6, y=2),
                dict(t="o", id="wz-ogv2-pensieve-basin-stand", x=2, y=5),
                dict(t="o", id="wz-v2-in-student-desk", x=6, y=5),
            ],
        ),
        dict(
            id="wz-wandshop:tome_room#0", map="wz-wandshop", building="wz_wandshop", kind="tome_room",
            w=9, h=7, floor="wz-v3-in-floor-carpet-burgundy", wall="wz-v2-in-wall-castle-arch",
            items=[
                dict(t="o", id="wz-ogv2-chained-grimoire-shelves", x=1, y=2),
                dict(t="o", id="wz-v2-in-mirror-erised", x=6, y=2),
                dict(t="o", id="wz-v2-in-library-reading", x=2, y=4),
            ],
        ),

        # 11. 스리브룸스틱스 버터맥주 주점 & 응접실 (wz-three-broomsticks)
        dict(
            id="wz-three-broomsticks:butterbeer_pub#0", map="wz-three-broomsticks", building="wz_tavern", kind="butterbeer_pub",
            w=12, h=8, floor="wz-v3-in-floor-oak-wide", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-v2-in-butterbeer-bar", x=2, y=2),
                dict(t="o", id="wz-ogv2-floating-candelabra-hearth", x=7, y=2),
                dict(t="o", id="wz-v2-in-tavern-booth", x=2, y=5),
                dict(t="o", id="wz-v2-in-tavern-booth", x=7, y=5),
            ],
        ),
        dict(
            id="wz-three-broomsticks:inn_parlor#0", map="wz-three-broomsticks", building="wz_tavern", kind="inn_parlor",
            w=8, h=7, floor="wz-v3-in-floor-carpet-burgundy", wall="wz-v2-in-wall-portrait",
            items=[
                dict(t="o", id="wz-v2-in-trophy-case", x=2, y=2),
                dict(t="o", id="wz-v2-in-plush-sofa", x=1, y=4),
                dict(t="o", id="wz-v2-in-wizard-chess", x=5, y=4),
            ],
        ),
    ]
    programs = {
        "wizarding_world": {
            "wz_great_hall": [{"map": "wz-great-hall", "kinds": ["great_hall", "corridor"]}],
            "wz_common_room": [{"map": "wz-common-room", "kinds": ["common", "study"]}],
            "wz_dorm": [{"map": "wz-dorm", "kinds": ["lounge", "dorm"]}],
            "wz_potions": [{"map": "wz-potions", "kinds": ["potions_lab", "apothecary_store"]}],
            "wz_library": [{"map": "wz-library", "kinds": ["library_stacks", "astronomy_study"]}],
            "wz_greenhouse": [{"map": "wz-greenhouse", "kinds": ["conservatory", "potting_shed"]}],
            "wz_infirmary": [{"map": "wz-infirmary", "kinds": ["hospital_ward", "healer_office"]}],
            "wz_owlery": [{"map": "wz-owlery", "kinds": ["post_counter", "owl_roost"]}],
            "wz_honeydukes": [{"map": "wz-honeydukes", "kinds": ["sweet_shop", "candy_backroom"]}],
            "wz_wandshop": [{"map": "wz-wandshop", "kinds": ["wand_parlor", "tome_room"]}],
            "wz_tavern": [{"map": "wz-three-broomsticks", "kinds": ["butterbeer_pub", "inn_parlor"]}],
        }
    }
    return {
        "version": 1,
        "source": "scripts/content/wizarding/bake_wz_v2.py — 마법학교·호그스미드 Carbon v2 방 견본",
        "templates": {"wizarding_world": templates},
        "programs": programs,
    }


def verify_v2_gate(sliced: list[tuple[str, Path, str, list[str], bool]] | None = None) -> tuple[int, int, int]:
    """Fail-closed object-gate / owner-waiver check across all 84 PNGs before writing any outputs."""
    if sliced is None:
        sliced = ensure_sliced_terrains()
    passed_cnt = 0
    prov_cnt = 0
    waived_cnt = 0
    blocked: list[tuple[str, str]] = []

    def check_gate(png: Path, gkind: str, pid: str) -> None:
        nonlocal passed_cnt, prov_cnt, waived_cnt
        disp = wz_gate_disposition(png, gkind)
        if disp == "pass":
            passed_cnt += 1
        elif disp == "provisional":
            prov_cnt += 1
        elif disp == "owner_waived":
            waived_cnt += 1
        else:
            blocked.append((pid, disp))

    for sid, sp, _, _, _ in sliced:
        check_gate(sp, "terrain", sid)
    for prefix, *_r in OUTDOOR_TERRAINS:
        check_gate(PIECES_DIR / f"{prefix}.png", "terrain", prefix)
    for bid, *_r in OUTDOOR_BUILDINGS:
        check_gate(PIECES_DIR / f"{bid}.png", "structure", bid)
    for pid, gkind, *_r in OUTDOOR_STRUCTS_PROPS:
        check_gate(PIECES_DIR / f"{pid}.png", gkind, pid)
    for fid, *_r in INDOOR_FLOORS:
        check_gate(PIECES_DIR / f"{fid}.png", "terrain", fid)
    for wid, *_r in INDOOR_WALLS:
        check_gate(PIECES_DIR / f"{wid}.png", "structure", wid)
    check_gate(PIECES_DIR / "wz-v2-in-door-gothic.png", "structure", "wz-v2-in-door-gothic")
    for oid, _w, _h, _up, _kind, gkind, *_r in INDOOR_OBJECTS:
        check_gate(PIECES_DIR / f"{oid}.png", gkind, oid)

    # v3 4x4 low-contrast grounds, indoor floors, and 47-shape assembled autotile sheets
    for gid, *_r in V3_OUTDOOR_GROUNDS:
        check_gate(V3_PIECES_DIR / f"{gid}.png", "terrain", gid)
    for fid, *_r in V3_INDOOR_FLOORS:
        check_gate(V3_PIECES_DIR / f"{fid}.png", "terrain", fid)
    for at_id, *_r in V3_AUTOTILES:
        sample = V3_ASSEMBLED_DIR / f"wz-v3-at-{at_id}.png"
        check_gate(sample, "terrain", f"wz-v3-at-{at_id}")
        if sample.is_file():
            cset = AT.cell_set(sample)
            at_dir = V3_AUTOTILE_DIR / at_id
            for m in AT.CANON:
                mp = at_dir / f"m{m:03d}.png"
                if not mp.is_file() or Image.open(mp).convert("RGBA").tobytes() not in cset:
                    blocked.append((f"wz-v3-at-{at_id}/m{m:03d}", "견본 시트 화소 불일치/누락"))
            for b_idx in range(16):
                bp = at_dir / f"b{b_idx:02d}.png"
                if not bp.is_file() or Image.open(bp).convert("RGBA").tobytes() not in cset:
                    blocked.append((f"wz-v3-at-{at_id}/b{b_idx:02d}", "견본 시트 화소 불일치/누락"))

    # v4 Beodeul-standard indoor walls, 8px edges, doors/sidedoors, hangings, stairs, snow/highland flora & ogv2 upgrades
    for _wid, stem, *_r in V4_WALLS:
        check_gate(V4_PIECES_DIR / f"{stem}.png", "terrain", stem)
    for _eid, stem, *_r in V4_EDGES:
        check_gate(V4_PIECES_DIR / f"{stem}.png", "terrain", stem)
    for _did, stem, *_r in V4_DOORS:
        check_gate(V4_PIECES_DIR / f"{stem}.png", "structure", stem)
    for hid, _w, _h, _up, _okind, gkind, *_r in V4_WALL_HANGINGS:
        check_gate(V4_PIECES_DIR / f"{hid}.png", gkind, hid)
    for sid, *_r in V4_STAIRS:
        check_gate(V4_PIECES_DIR / f"{sid}.png", "structure", sid)
    for pid, gkind, *_r in V4_OUTDOOR_PROPS:
        check_gate(V4_PIECES_DIR / f"{pid}.png", gkind, pid)
    for oid, _w, _h, _up, _okind, gkind, *_r in V4_OGV2_UPGRADES:
        check_gate(V4_PIECES_DIR / f"{oid}.png", gkind, oid)
    BV5.verify_v5_gate_items(check_gate)

    if blocked:
        sys.stderr.write(f"[bake_wz_v2] BLOCKED sprites ({len(blocked)}): {blocked[:5]}\n")
        raise SystemExit(1)
    return passed_cnt, prov_cnt, waived_cnt


def _beodeul_edge_cell(e: Image.Image, b: int, d: int, void_rgba: tuple[int, int, int, int]) -> Image.Image:
    """Exact Beodeul 8px wall-top thickness border cell (scripts/content/beodeul-interiors/bake.py)."""
    out = Image.new("RGBA", (T, T), void_rgba)
    top, bot = e.crop((16, 8, 32, 16)), e.crop((16, 32, 32, 40))
    left, right = e.crop((8, 16, 16, 32)), e.crop((32, 16, 40, 32))
    post = {
        "nw": e.crop((8, 8, 16, 16)),
        "ne": e.crop((32, 8, 40, 16)),
        "sw": e.crop((8, 32, 16, 40)),
        "se": e.crop((32, 32, 40, 40)),
    }
    S, N, W, E = b & 1, b & 2, b & 4, b & 8
    if S:
        out.paste(top, (0, 8), top)
    if N:
        out.paste(bot, (0, 0), bot)
    if E:
        out.paste(left, (8, 0), left)
    if W:
        out.paste(right, (0, 0), right)
    for q, (ox, oy), on in (
        ("nw", (8, 8), (S and E) or (d & 2)),
        ("ne", (0, 8), (S and W) or (d & 1)),
        ("sw", (8, 0), (N and E) or (d & 8)),
        ("se", (0, 0), (N and W) or (d & 4)),
    ):
        if on:
            out.paste(post[q], (ox, oy), post[q])
    return out


def _beodeul_corner_keys() -> list[tuple[int, int]]:
    keys = []
    for b in range(32):
        S, N, W, E = b & 1, b & 2, b & 4, b & 8
        ok = [bit for bit, (p, q) in ((1, (S, W)), (2, (S, E)), (4, (N, W)), (8, (N, E))) if not p and not q]
        for d in range(1, 16):
            if d and all((d & bit) == 0 or bit in ok for bit in (1, 2, 4, 8)):
                keys.append((b, d))
    return keys


def bake_v2(dry: bool = False) -> dict:
    sliced = ensure_sliced_terrains()
    passed_cnt, prov_cnt, waived_cnt = verify_v2_gate(sliced)

    sheet0 = Image.open(PATHS["png"]).convert("RGBA")
    ts = json.loads(PATHS["tileset"].read_text(encoding="utf-8"))
    rs = json.loads(PATHS["roomspec"].read_text(encoding="utf-8"))
    own = json.loads(PATHS["pins"].read_text(encoding="utf-8")) if PATHS["pins"].exists() else {"version": 1, "cells": {}}

    # Strip any prior v2 entries so re-running bake_wz_v2 is 100% idempotent
    v2_pinned_tids = set(own["cells"].values())
    base_count = ts["count"]
    if v2_pinned_tids:
        min_v2 = min(v2_pinned_tids)
        # Keep non-v2 prefix count for reporting only
        base_count = min(base_count, min_v2)

    count = max([ts["count"]] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}
    PLACE = {"wall": "북쪽 벽면 앞 첫 바닥 줄", "floor": "실내 바닥 배치", "hang": "북쪽 벽면 윗줄 걸이"}

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_groups: list[dict] = []
    new_kits: list[dict] = []
    expected_kits: dict[str, Image.Image] = {}

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        assert_clean_fable_sprite(cell_im, pin_key)
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    # A) 20 Sliced 16x16 Outdoor Terrains (keep pinned tile slots intact for backward compatibility; omitted from active tileGroups)
    for sid, sp, ko_label, tags, is_blocked in sliced:
        cell_im = Image.open(sp).convert("RGBA")
        role = "water" if is_blocked else "terrain"
        alloc_slot(
            f"wzv2:ter:{sid}",
            cell_im,
            SOLID if is_blocked else PASS,
            "lower",
            {
                "label": ko_label,
                "description": f"{ko_label} (구형 v2 낱칸 — v3 4x4/오토타일로 대체됨).",
                "role": role,
                "passage": "solid" if is_blocked else "passable",
                "defaultLayer": "lower",
                "tags": ["wizarding", "retired", *tags],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            },
        )

    # B) 10 Enterable Outdoor Buildings
    blds_group_tids: list[int] = []
    for bid, w, h, door_dx, door_w, ko, desc, tags in OUTDOOR_BUILDINGS:
        im = Image.open(PIECES_DIR / f"{bid}.png").convert("RGBA")
        assert im.size == (w * T, h * T), f"{bid}: {im.size}"
        assert_clean_fable_sprite(im, bid)
        expected_kits[bid] = im
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not np.asarray(cell)[:, :, 3].any():
                    ups.append(-1)
                    continue
                is_overhead = ry == 0
                tid = alloc_slot(
                    f"wzv2:bld:{bid}:{rx},{ry}",
                    cell,
                    PASS if is_overhead else SOLID,
                    "upper",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_overhead else "solid",
                        "defaultLayer": "upper",
                        "tags": ["wizarding", "building", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                blds_group_tids.append(tid)
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})
        new_kits.append({
            "id": bid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "parts": [{"id": "door", "kind": "entrance", "dx": door_dx, "dy": h - 1, "w": door_w, "h": 1, "note": "출입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "마법학교·호그스미드 야외 위층 건물 키트. 남쪽 문 앞 접근칸을 길로 비운다.",
                "tags": ["wizarding", "building", *tags, ko],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["마법 학교"],
                "origin": "ai",
                "confidence": "high",
                "access": [{"dx": door_dx + dx, "dy": h} for dx in range(door_w)],
            },
        })

    # C) Outdoor Structures, Gate, Bridge, Cloister Walls, Towers, Trees & Props (v2 + v4 seasonal/highland flora)
    props_group_tids: list[int] = []
    bridge_deck_tids: list[int] = []
    combined_outdoor_props = [
        *(("v2", PIECES_DIR, WAIVER_BATCH_ID, *entry) for entry in OUTDOOR_STRUCTS_PROPS),
        *(("v4", V4_PIECES_DIR, V4_WAIVER_BATCH_ID, *entry) for entry in V4_OUTDOOR_PROPS),
    ]
    for gen_ver, pdir, wbatch, pid, _gkind, mode, w, h, ko, desc, tags in combined_outdoor_props:
        im = Image.open(pdir / f"{pid}.png").convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size}"
        assert_clean_fable_sprite(im, pid)
        expected_kits[pid] = im
        pin_ns = "wzv2:out" if gen_ver == "v2" else "wzv4:out"
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                if mode == "bridge" and ry == 1:
                    # Walkable lower-layer stone bridge deck across Black Lake water!
                    tid = alloc_slot(
                        f"{pin_ns}:{pid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} 상판 ({rx+1},{ry+1})",
                            "description": f"{desc} 물 위를 건너는 돌다리 통행 상판. (3/4 관문 미통과 — 오너 면제 {wbatch})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["wizarding", "다리", "돌길", "골목", *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    bridge_deck_tids.append(tid)
                    los[rx] = tid
                else:
                    if mode == "arch":
                        is_pass = (ry < 2) or (rx in (2, 3))
                        role = "building"
                    elif mode == "bridge":
                        is_pass = False
                        role = "wall"
                    elif mode == "wall":
                        is_pass = (ry == 0)
                        role = "wall"
                    else:
                        is_pass = (ry < h - 1)
                        role = "prop"
                    tid = alloc_slot(
                        f"{pin_ns}:{pid}:{rx},{ry}",
                        cell,
                        PASS if is_pass else SOLID,
                        "upper",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {wbatch})",
                            "role": role,
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": "upper",
                            "tags": ["wizarding", *tags, ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    props_group_tids.append(tid)
                    ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        kit_role = "building" if mode == "arch" else ("wall" if mode == "wall" else "prop")
        kit_ai = {
            "description": f"{ko} {w}×{h}칸. {desc} — 3/4 관문 미통과 — 오너 면제({wbatch}).",
            "placementRules": (
                "물 위에 놓는 구름다리 — 가운데 줄(y=1) 상판으로 건넌다."
                if mode == "bridge"
                else "교문 정문 아치 — 가운데 두 칸(x=2..3)으로 통과한다."
                if mode == "arch"
                else "마법학교·호그스미드 야외 위층 조립 키트."
            ),
            "tags": ["wizarding", *tags, ko],
            "role": kit_role,
            "repeatability": "fixed",
            "layerHome": "upper",
            "themes": ["마법 학교"],
            "origin": "ai",
            "confidence": "high",
        }
        if mode in ("prop", "tree"):
            kit_ai["snap"] = "floor"
            kit_ai["anchor"] = {"dx": w // 2, "dy": h - 1}
        new_kits.append({
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": kit_ai,
        })

    if blds_group_tids:
        new_groups.append({
            "id": "wz:wz-v2-buildings",
            "name": "마법학교·호그스미드 Carbon 건물 외관",
            "role": "building",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(blds_group_tids)),
            "description": "대연회장·시계탑·천문탑·온실·허니듀크·스리브룸스틱스 등 야외 건물 외관 칸 모음.",
            "placementRules": "건물 키트(wz-v2-bld-*) 단위로 위층에 찍는다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if bridge_deck_tids:
        new_groups.append({
            "id": "wz:wz-v2-bridge-deck",
            "name": "마법학교 구름다리 석조 상판",
            "role": "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(bridge_deck_tids)),
            "description": "구름다리 보도교의 걸을 수 있는 석조 상판 칸.",
            "placementRules": "wz-v2-prop-viaduct-bridge 키트가 물 위에 깐다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if props_group_tids:
        new_groups.append({
            "id": "wz:wz-v2-outdoor-props",
            "name": "마법학교·퀴디치·금지된숲 Carbon 기물",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(props_group_tids)),
            "description": "퀴디치 관람탑·골대·안뜰 분수·마차·나룻배·버드나무·전나무 등 야외 기물 칸 모음.",
            "placementRules": "다칸 기물 키트(wz-v2-*) 단위로 위층에 찍는다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # D) Keep historical v2 floor/wall/door pinned slots intact on out_sheet for backward compatibility (retired from RoomSpec)
    TOP_FOOT = (-2, -1, -1)
    WEST_SH = (-2, -2, -1, -1, -1, 0)
    WALL_TOP = (-2, -2, -1, -1)

    for fid, ko_name, tags in INDOOR_FLOORS:
        src = np.array(Image.open(PIECES_DIR / f"{fid}.png").convert("RGBA"))
        cols, rows = src.shape[1] // T, src.shape[0] // T
        for cy in range(rows):
            for cx in range(cols):
                base = src[cy * T:(cy + 1) * T, cx * T:(cx + 1) * T]
                v0 = base
                v1 = shade_rows(base, TOP_FOOT)
                v2 = shade_cols(base, WEST_SH)
                v3 = shade_cols(v1, WEST_SH)
                for sh_i, varr in enumerate((v0, v1, v2, v3)):
                    alloc_slot(
                        f"wzv2:in:floor:{fid}:{cy}_{cx}_{sh_i}",
                        Image.fromarray(varr, "RGBA"),
                        PASS,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{cy+1}, 그림자 {sh_i})",
                            "description": f"구형 v2 실내 바닥 — v3 4x4 저대비 바닥으로 대체됨.",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["wizarding", "retired", "실내", *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )

    for wid, ko_name, tags in INDOOR_WALLS:
        src1 = np.array(Image.open(PIECES_DIR / f"{wid}.png").convert("RGBA"))
        src = np.concatenate([src1, src1], axis=1)  # 32x32 (cols=2)
        src_shaded = shade_rows(src, WALL_TOP)
        for ry in range(2):
            for cx in range(2):
                cell = src_shaded[ry * T:(ry + 1) * T, cx * T:(cx + 1) * T]
                for west in (0, 1):
                    varr = shade_cols(cell, WEST_SH) if west else cell
                    alloc_slot(
                        f"wzv2:in:wall:{wid}:{ry}_{cx}_{west}",
                        Image.fromarray(varr, "RGBA"),
                        SOLID,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{ry+1}{' 서쪽' if west else ''})",
                            "description": f"구형 v2 실내 벽면 — v4 3x2 버들항 표준 벽면으로 대체됨.",
                            "role": "wall",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": ["wizarding", "retired", "실내", *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )

    # Historical v2 gothic door slots preserved on sheet; superseded by 3-row door-gothic-arch below
    door_im_v2 = Image.open(PIECES_DIR / "wz-v2-in-door-gothic.png").convert("RGBA")
    assert_clean_fable_sprite(door_im_v2, "wz-v2-in-door-gothic")
    full_door_im = Image.open(V4_PIECES_DIR / "door-gothic-arch.png").convert("RGBA")
    assert_clean_fable_sprite(full_door_im, "door-gothic-arch")
    lintel_tid = alloc_slot(
        "wzv2:in:door:wz-v2-in-door-gothic:lintel",
        full_door_im.crop((0, 0, T, T)),
        PASS,
        "upper",
        {
            "label": "마법학교 고딕 실내문 인방",
            "description": "방 사이 열린 고딕 아치문 인방(머리 위 통과).",
            "role": "prop",
            "passage": "passable",
            "defaultLayer": "upper",
            "tags": ["wizarding", "실내", "문"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
            "layerBacking": "none",
        },
    )
    d_up_tid = alloc_slot(
        "wzv2:in:door:wz-v2-in-door-gothic:upper",
        full_door_im.crop((0, T, T, 2 * T)),
        PASS,
        "upper",
        {
            "label": "마법학교 고딕 실내문 아치 윗틀",
            "description": "방 사이 열린 고딕 아치문 윗틀(머리 위 통과).",
            "role": "prop",
            "passage": "passable",
            "defaultLayer": "upper",
            "tags": ["wizarding", "실내", "문"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
            "layerBacking": "none",
        },
    )
    d_lo_tid = alloc_slot(
        "wzv2:in:door:wz-v2-in-door-gothic:lower",
        full_door_im.crop((0, 2 * T, T, 3 * T)),
        PASS,
        "lower",
        {
            "label": "마법학교 고딕 실내문 문설주·문턱",
            "description": "방 사이 열린 고딕 아치문 아래 문설주(밟고 지나감). 투명 덧그림: 붓은 위층, 캐릭터 밑에 그린다.",
            "role": "prop",
            "passage": "passable",
            "defaultLayer": "upper",
            "locked": True,
            "layerBacking": "none",
            "tags": ["wizarding", "실내", "문"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        },
    )

    # Preserve baseline Phase-7 wz-ogv2-* RoomSpec entries from previous roomspec before rebuilding rs cleanly
    prior_ogv2_rs = {
        k: v for k, v in rs.get("objects", {}).items()
        if k.startswith("wz-ogv2-")
    }
    clean_objs: collections.OrderedDict[str, dict] = collections.OrderedDict()

    # E) v4 Partition Doors & Open 3/4 Sidedoors (placed first so handInterior doorOf("door"|"sidedoor") selects defaults!)
    clean_objs["wz-v2-in-door-gothic"] = {
        "ko": "마법학교 석조 고딕 아치 열린 통로문",
        "w": 1, "h": 0, "up": 0, "kind": "door", "surface": False, "use": ["walk"],
        "desc": "가로 칸막이 1칸 틈에 다는 고딕 첨두 아치 열린 실내 통로문.",
        "tags": ["문", "고딕문", "실내"],
        "place": "가로 칸막이 1칸 틈.",
        "category": "wz-door", "category_ko": "문",
        "cells": [[0, 0, lintel_tid, 3], [0, 1, d_up_tid, 3], [0, 2, d_lo_tid, 2]],
    }
    for did, stem, dkind, ko, desc, tags in V4_DOORS:
        if did == "wz-v2-in-door-gothic":
            continue
        dim = Image.open(V4_PIECES_DIR / f"{stem}.png").convert("RGBA")
        assert dim.size == (T, 3 * T), f"{did}: {dim.size}"
        assert_clean_fable_sprite(dim, did)
        dcells = []
        for ry in range(3):
            dy = ry if dkind == "door" else (ry - 2)
            sill = ry == 2
            tid = alloc_slot(
                f"wzv4:in:{dkind}:{did}:{ry}",
                dim.crop((0, ry * T, T, (ry + 1) * T)),
                PASS,
                "lower" if sill else "upper",
                {
                    "label": f"{ko} ({ry+1}/3)",
                    "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {V4_WAIVER_BATCH_ID})",
                    "role": "prop",
                    "passage": "passable",
                    "defaultLayer": "upper",
                    **({"locked": True} if sill else {}),
                    "layerBacking": "none",
                    "tags": ["wizarding", "실내", *tags],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            dcells.append([0, dy, tid, 2 if sill else 3])
        clean_objs[did] = {
            "ko": ko, "w": 1, "h": 0, "up": 0, "kind": dkind, "surface": False, "use": ["walk"],
            "desc": desc, "tags": tags,
            "place": "가로 칸막이 1칸 틈." if dkind == "door" else "세로 칸막이 3줄 틈의 통로 칸.",
            "category": "wz-door", "category_ko": "문", "cells": dcells,
        }

    # Add baseline Phase-7 wz-ogv2-* furniture, then overwrite the 3 upgraded v4 ogv2 items in both clean_objs and new_kits
    for ok, ov in prior_ogv2_rs.items():
        clean_objs[ok] = ov

    # F) Indoor Furniture (20 v2 + 3 upgraded ogv2 + 3 v4 wall hangings) -> clean_objs + new_kits
    in_obj_tids: list[int] = []
    combined_indoor_objs = [
        *(("v2", PIECES_DIR, WAIVER_BATCH_ID, *entry) for entry in INDOOR_OBJECTS),
        *(("v4", V4_PIECES_DIR, V4_WAIVER_BATCH_ID, *entry) for entry in V4_OGV2_UPGRADES),
        *(("v4", V4_PIECES_DIR, V4_WAIVER_BATCH_ID, *entry) for entry in V4_WALL_HANGINGS),
    ]
    for gen_ver, pdir, wbatch, oid, w, h, up, okind, _gkind, use, ko, desc, tags, cat, cat_ko in combined_indoor_objs:
        im = Image.open(pdir / f"{oid}.png").convert("RGBA")
        assert_clean_fable_sprite(im, oid)
        expected_kits[oid] = im
        pin_ns = "wzv2:in:obj" if gen_ver == "v2" else "wzv4:in:obj"
        rows_px = im.height // T
        top_dy = 0 if okind == "hang" else -(up // T)
        cells = []
        krows = []
        for ry in range(rows_px):
            dy = top_dy + ry
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not np.asarray(cell)[:, :, 3].any():
                    ups.append(-1)
                    continue
                is_walk = (okind == "hang") or (dy < 0)
                layer = 3 if is_walk else 2
                tid = alloc_slot(
                    f"{pin_ns}:{oid}:{rx},{ry}",
                    cell,
                    PASS if is_walk else SOLID,
                    "upper",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {wbatch})",
                        "role": "prop",
                        "passage": "passable" if is_walk else "solid",
                        "defaultLayer": "upper",
                        "tags": ["wizarding", "실내", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                in_obj_tids.append(tid)
                cells.append([rx, dy, tid, layer])
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        clean_objs[oid] = {
            "ko": ko, "w": w, "h": h, "up": up, "kind": okind, "surface": False,
            "use": use, "desc": desc, "tags": tags, "place": PLACE[okind],
            "category": cat, "category_ko": cat_ko, "cells": cells,
        }
        snap_val = "wall-north" if okind in ("wall", "hang") else "floor"
        new_kits.append({
            "id": oid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": rows_px,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({wbatch}).",
                "placementRules": PLACE[okind],
                "tags": ["wizarding", "실내", *tags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["마법 학교"],
                "origin": "ai",
                "confidence": "high",
                "snap": snap_val,
                "anchor": {"dx": w // 2, "dy": max(0, rows_px - 1)},
            },
        })

    # F2) v4 Grounded 3/4 Stone & Oak Stairs (4) -> clean_objs + new_kits + wz:wz-v4-stairs group
    stairs_group_tids: list[int] = []
    for sid, w, h, sdir, ko, desc, tags in V4_STAIRS:
        im = Image.open(V4_PIECES_DIR / f"{sid}.png").convert("RGBA")
        assert im.size == (w * T, h * T), f"{sid}: {im.size}"
        assert_clean_fable_sprite(im, sid)
        expected_kits[sid] = im
        cells = []
        krows = []
        for ry in range(h):
            los = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                tid = alloc_slot(
                    f"wzv4:stair:{sid}:{rx},{ry}",
                    cell,
                    PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {V4_WAIVER_BATCH_ID})",
                        "role": "stairs",
                        "passage": "passable",
                        "defaultLayer": "lower",
                        "tags": ["wizarding", *tags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                stairs_group_tids.append(tid)
                cells.append([rx, ry, tid, 2])
                los[rx] = tid
            krows.append({"tiles": los, "upperTiles": [-1] * w})
        clean_objs[sid] = {
            "ko": ko, "w": w, "h": h, "up": 0, "kind": "flat", "surface": False,
            "stairs": sdir, "use": ["walk"], "desc": desc, "tags": tags,
            "place": "실내·성채 바닥 배치(밟고 층 이동).",
            "category": "wz-hall", "category_ko": "대연회장·복도", "cells": cells,
        }
        new_kits.append({
            "id": sid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({V4_WAIVER_BATCH_ID}).",
                "placementRules": "실내·야외 층 이동 지점에 배치한다.",
                "tags": ["wizarding", *tags, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower",
                "themes": ["마법 학교"],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": w // 2, "dy": h - 1},
            },
        })

    if in_obj_tids:
        new_groups.append({
            "id": "wz:wz-v2-indoor-furniture",
            "name": "마법학교·호그스미드 Carbon 실내 가구",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(in_obj_tids)),
            "description": "마법학교 교실·기숙사·병동·허니듀크·스리브룸스틱스 실내 가구 칸 모음.",
            "placementRules": "build_hand_interior_room 또는 가구 키트(wz-v2-in-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if stairs_group_tids:
        new_groups.append({
            "id": "wz:wz-v4-stairs",
            "name": "마법학교·호그스미드 석조·참나무 계단",
            "role": "prop",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(stairs_group_tids)),
            "description": "성채 석조 및 참나무 오르막·내리막 3/4 계단 칸 모음.",
            "placementRules": "계단 키트(wz-v4-stair-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # G) v3 4x4 Seamless Outdoor Base Grounds (2 x 16 = 32 tiles — placed at FRONT of new_groups so grassIds picks v3!)
    v3_terrain_groups: list[dict] = []
    for gid, ko_name, tags in V3_OUTDOOR_GROUNDS:
        src_im = Image.open(V3_PIECES_DIR / f"{gid}.png").convert("RGBA")
        assert_clean_fable_sprite(src_im, gid)
        gtids: list[int] = []
        for cy in range(4):
            for cx in range(4):
                cell = src_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
                tid = alloc_slot(
                    f"wzv3:ter:{gid}:{cy}_{cx}",
                    cell,
                    PASS,
                    "lower",
                    {
                        "label": f"{ko_name} ({cx+1},{cy+1})",
                        "description": f"{ko_name} — 4×4(64px) 주기로 심리스 연결되는 야외 기본 바닥. (3/4 관문 미통과 — 오너 면제 {V3_WAIVER_BATCH_ID})",
                        "role": "terrain",
                        "passage": "passable",
                        "defaultLayer": "lower",
                        "tags": ["wizarding", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                gtids.append(tid)
        v3_terrain_groups.append({
            "id": f"wz:{gid}",
            "name": ko_name,
            "role": "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": gtids,
            "description": f"{ko_name} (4×4 16칸 토로이달 심리스 바탕).",
            "placementRules": "야외 바탕 지형으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # H) v3 47-Shape + 16-Body (4x4) 256-Mask Blob Autotiles (5 x 63 = 315 tiles)
    new_autotiles: list[dict] = []
    for at_id, ko_name, tags, is_water in V3_AUTOTILES:
        at_dir = V3_AUTOTILE_DIR / at_id
        pobj = SOLID if is_water else PASS
        role = "water" if is_water else "terrain"
        passage = "solid" if is_water else "passable"
        tmap: dict[int, int] = {}
        for m in AT.CANON:
            cim = Image.open(at_dir / f"m{m:03d}.png").convert("RGBA")
            tid = alloc_slot(
                f"wzv3:at:{at_id}:m{m:03d}",
                cim,
                pobj,
                "lower",
                {
                    "label": f"{ko_name} (모양 {m})",
                    "description": f"{ko_name} 8방 블롭 오토타일 가장자리/몸통 칸. (3/4 관문 미통과 — 오너 면제 {V3_WAIVER_BATCH_ID})",
                    "role": role,
                    "passage": passage,
                    "defaultLayer": "lower",
                    "tags": ["wizarding", "오토타일", *tags],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            tmap[m] = tid
        bodies_tids: list[int] = []
        for b_idx in range(16):
            bim = Image.open(at_dir / f"b{b_idx:02d}.png").convert("RGBA")
            tid = alloc_slot(
                f"wzv3:at:{at_id}:b{b_idx:02d}",
                bim,
                pobj,
                "lower",
                {
                    "label": f"{ko_name} 속칸 ({b_idx % 4 + 1},{b_idx // 4 + 1})",
                    "description": f"{ko_name} 4×4(64px) 심리스 속칸 변형. (3/4 관문 미통과 — 오너 면제 {V3_WAIVER_BATCH_ID})",
                    "role": role,
                    "passage": passage,
                    "defaultLayer": "lower",
                    "tags": ["wizarding", "오토타일", *tags],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            bodies_tids.append(tid)

        members = sorted(set(tmap.values()) | set(bodies_tids))
        new_autotiles.append({
            "id": f"wz-v3-at-{at_id}",
            "name": f"{ko_name} (오토타일)",
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": {str(m): tmap[AT.canon(m)] for m in range(256)},
            "interiorVariants": [bodies_tids],
            "layer": "lower",
            "edgeConnects": True,
        })
        v3_terrain_groups.append({
            "id": f"wz:wz-v3-at-{at_id}",
            "name": ko_name,
            "role": role,
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": f"{ko_name} 47-모양 블롭 오토타일 + 4×4 심리스 속변형.",
            "placementRules": "덩이로 칠하면 8방 가장자리가 자동으로 성형되며 속칸(mask 255)은 4×4 위상으로 이어진다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    new_groups = v3_terrain_groups + new_groups

    # I) v3 Calm 4x4 Indoor Floors (8 x 16 x 4 shadow variants = 512 tiles) + v4 Beodeul-Standard Walls, Void & 8px Edges
    def _oklab_vec(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
        def _lin(v: int) -> float:
            x = v / 255.0
            return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
        rl, gl, bl = _lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2])
        l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
        m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
        s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
        return (
            (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0,
            (1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_) * 100.0,
            (0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_) * 100.0,
        )

    _lab_by_rgb = {rgb: _oklab_vec(rgb) for rgb in sorted(PAL_RGB)}
    _soft_dark_map: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for _rgb, _lab in _lab_by_rgb.items():
        _best = (999.0, _rgb)
        for _rgb2, _lab2 in _lab_by_rgb.items():
            _dl = _lab[0] - _lab2[0]
            if 2.0 <= _dl <= 7.5:
                _sc = abs(_dl - 4.0) + math.hypot(_lab[1] - _lab2[1], _lab[2] - _lab2[2]) * 0.8
                if _sc < _best[0]:
                    _best = (_sc, _rgb2)
        _soft_dark_map[_rgb] = _best[1]

    def _soft_shade(arr: np.ndarray, *, rows: int = 0, cols: int = 0) -> np.ndarray:
        out = arr.copy()
        for y in range(out.shape[0]):
            for x in range(out.shape[1]):
                if out[y, x, 3] and ((rows and y < rows) or (cols and x < cols)):
                    rgb_k = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                    out[y, x, :3] = _soft_dark_map.get(rgb_k, rgb_k)
        return out

    clean_floors: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for fid, ko_name, tags in V3_INDOOR_FLOORS:
        src = np.array(Image.open(V3_PIECES_DIR / f"{fid}.png").convert("RGBA"))
        cols, rows = src.shape[1] // T, src.shape[0] // T
        ftiles = []
        for cy in range(rows):
            for cx in range(cols):
                base = src[cy * T:(cy + 1) * T, cx * T:(cx + 1) * T]
                v0 = base
                v1 = _soft_shade(base, rows=2)
                v2 = _soft_shade(base, cols=2)
                v3 = _soft_shade(v1, cols=2)
                for sh_i, varr in enumerate((v0, v1, v2, v3)):
                    tid = alloc_slot(
                        f"wzv3:in:floor:{fid}:{cy}_{cx}_{sh_i}",
                        Image.fromarray(varr, "RGBA"),
                        PASS,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{cy+1}, 그림자 {sh_i})",
                            "description": f"마법학교 방 짓기 4×4 저대비 실내 바닥 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {V3_WAIVER_BATCH_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["wizarding", "room-kit", "방 짓기", "실내", *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    ftiles.append(tid)
        clean_floors[fid] = {"ko": ko_name, "cols": cols, "rows": rows, "tiles": ftiles}
    # Backward-compatible floor alias required by roomKit baseline checks
    clean_floors["castle-floor-flag"] = dict(clean_floors["wz-v3-in-floor-flagstone"])

    # J) v4 Calm 3x2 (48x32) Beodeul-Standard Indoor Walls + Solid Dark Void + 8px Wall-Top Edges & Corners
    clean_walls: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for wid, stem, ko_name, tags in V4_WALLS:
        src = np.array(Image.open(V4_PIECES_DIR / f"{stem}.png").convert("RGBA"))
        assert src.shape[:2] == (2 * T, 3 * T), f"{wid}: {src.shape}"
        src_shaded = _soft_shade(src, rows=2)
        wtiles = []
        for ry in range(2):
            for cx in range(3):
                cell = src_shaded[ry * T:(ry + 1) * T, cx * T:(cx + 1) * T]
                for west in (0, 1):
                    varr = _soft_shade(cell, cols=2) if west else cell
                    tid = alloc_slot(
                        f"wzv4:in:wall:{wid}:{ry}_{cx}_{west}",
                        Image.fromarray(varr, "RGBA"),
                        SOLID,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{ry+1}{' 서쪽' if west else ''})",
                            "description": f"마법학교 방 짓기 3열 버들항 표준 실내 벽면 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {V4_WAIVER_BATCH_ID})",
                            "role": "wall",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": ["wizarding", "room-kit", "방 짓기", "실내", *tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    wtiles.append(tid)
        clean_walls[wid] = {"ko": ko_name, "cols": 3, "tiles": wtiles}
    # Backward-compatible wall alias required by roomKit baseline checks
    clean_walls["castle"] = dict(clean_walls["wz-v2-in-wall-castle-arch"])

    void_rgba = (*RAMPS["kawara"][0], 255)
    void_tid = alloc_slot(
        "wzv4:in:void",
        Image.new("RGBA", (T, T), void_rgba),
        SOLID,
        "lower",
        {
            "label": "마법학교 실내 바깥 어둠(void)",
            "description": "방 밖 공허를 채우는 고요한 단색 어둠 칸.",
            "role": "wall",
            "passage": "solid",
            "defaultLayer": "lower",
            "tags": ["wizarding", "room-kit", "방 짓기", "실내"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        },
    )

    clean_ceilings: collections.OrderedDict[str, list[int]] = collections.OrderedDict()
    clean_corners: collections.OrderedDict[str, dict[str, int]] = collections.OrderedDict()
    ckeys = _beodeul_corner_keys()
    for eid, stem, ko_edge in V4_EDGES:
        e_im = Image.open(V4_PIECES_DIR / f"{stem}.png").convert("RGBA")
        assert e_im.size == (3 * T, 3 * T), f"{eid}: {e_im.size}"
        assert_clean_fable_sprite(e_im, stem)
        clean_ceilings[eid] = [
            alloc_slot(
                f"wzv4:in:edge:{eid}:{b}",
                _beodeul_edge_cell(e_im, b, 0, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} ({b})",
                    "description": f"방 둘레 8px 벽 윗면 두께 테두리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["wizarding", "room-kit", "벽 윗면", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b in range(32)
        ]
        clean_corners[eid] = {
            f"{b}:{d}": alloc_slot(
                f"wzv4:in:edge:{eid}:{b}:{d}",
                _beodeul_edge_cell(e_im, b, d, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} 모서리 ({b}:{d})",
                    "description": f"방 둘레 8px 벽 윗면 모서리 기둥 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["wizarding", "room-kit", "벽 윗면", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b, d in ckeys
        }

    rs["void"] = void_tid
    rs["floors"] = clean_floors
    rs["walls"] = clean_walls
    rs["ceilings"] = clean_ceilings
    rs["ceilingCorners"] = clean_corners
    rs["objects"] = clean_objs

    # K) v5 Tile-Modular Building Parts + 18 Addon Kits + 42 Assembled Houses
    v5_stats = BV5.bake_v5_sections(
        alloc_slot=alloc_slot,
        new_kits=new_kits,
        new_groups=new_groups,
        expected_kits=expected_kits,
        dry=dry,
    )

    # Assemble updated sheet & tileset arrays (preserving ALL previous pinned cells & metadata!)
    total_rows = math.ceil(count / TPR)
    if total_rows * T > BL.MAX_H:
        raise RuntimeError(f"Sheet height exceeded: {total_rows * T}")
    out_sheet = Image.new("RGBA", (TPR * T, total_rows * T), (0, 0, 0, 0))
    prev_h = min(sheet0.height, total_rows * T)
    out_sheet.paste(sheet0.crop((0, 0, TPR * T, prev_h)), (0, 0))

    while len(ts["passability"]) < count:
        ts["passability"].append(dict(SOLID))
        ts["priority"].append("lower")
        ts["terrain"].append(0)
        ts["tileMeta"].append({
            "label": "빈 칸",
            "description": "빈 칸 — 쓰지 않는다.",
            "source": "bundled-default",
        })

    for tid, (cim, pobj, prio, mobj) in mine.items():
        rx, ry = tid % TPR, tid // TPR
        out_sheet.paste(cim, (rx * T, ry * T))
        ts["passability"][tid] = pobj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    ts["count"] = count
    ts["libraryEnd"] = count

    # Purge ALL broken legacy v1/v2 tileGroups and autotileGroups — keep ONLY clean v3/v4/v2 groups & v3 47-blob autotiles!
    ts["tileGroups"] = new_groups
    ts["autotileGroups"] = new_autotiles

    new_kit_ids = {k["id"] for k in new_kits}
    kept_kits = []
    for k in ts["structureKits"]:
        if k["id"] in new_kit_ids or k["id"].startswith(("wz-v2-", "wz-v4-", "wz-v5-")):
            continue
        if k["id"].startswith("wz-ogv2-") and isinstance(k.get("ai"), dict) and k["ai"].get("snap") == "wall":
            k["ai"]["snap"] = "wall-north"
        kept_kits.append(k)
    ts["structureKits"] = kept_kits + new_kits

    # Mark unused legacy tileMeta entries (not referenced by any non-retired kit, active group, autotile, anim, or RoomSpec) as retired
    ret_doc = json.loads((ROOT / "src/assets/retiredObjects.json").read_text(encoding="utf-8"))
    wz_retired_ids = set(ret_doc.get("objects", {}).get("wizarding_world", {}).keys())
    active_tids: set[int] = {0, rs["void"]}
    for ag in ts["autotileGroups"]:
        active_tids.update(t for t in ag.get("memberTileIds", []) if t >= 0)
    for tg in ts["tileGroups"]:
        active_tids.update(t for t in tg.get("tileIds", []) if t >= 0)
    for st in ts.get("animationStrips") or []:
        bt = st.get("baseTile", -1)
        fr = st.get("frames", 1)
        if bt >= 0:
            active_tids.update(range(bt, bt + fr))
    for k in ts["structureKits"]:
        if k["id"] in wz_retired_ids:
            continue
        for r_obj in k.get("rows") or []:
            active_tids.update(t for t in (r_obj.get("tiles") or []) if t >= 0)
            active_tids.update(t for t in (r_obj.get("upperTiles") or []) if t >= 0)
    for c_arr in rs["ceilings"].values():
        active_tids.update(c_arr)
    for c_map in rs["ceilingCorners"].values():
        active_tids.update(c_map.values())
    for f_obj in rs["floors"].values():
        active_tids.update(f_obj["tiles"])
    for w_obj in rs["walls"].values():
        active_tids.update(w_obj["tiles"])
    for o_obj in rs["objects"].values():
        active_tids.update(c[2] for c in o_obj["cells"] if c[2] >= 0)

    for tid in range(1, count):
        if tid in active_tids:
            continue
        m = ts["tileMeta"][tid]
        if isinstance(m, dict):
            cur_tags = list(m.get("tags") or [])
            if "retired" not in cur_tags:
                cur_tags.append("retired")
                m["tags"] = cur_tags

    # Definition check & kit reassembly verification (explicit RuntimeError so python -O preserves them!)
    chk = BL.check_definition(ts, TPR)
    for code in ("group-prefix", "kit-prefix"):
        chk["by_code"].pop(code, None)
        chk["examples"].pop(code, None)
    chk["violations"] = sum(chk["by_code"].values())
    if chk["violations"] != 0:
        raise RuntimeError(f"Definition violations: {chk}")

    mismatched = [
        kid for kid, exp in expected_kits.items()
        if not BL.same_image(BL.reassemble(next(k for k in new_kits if k["id"] == kid), out_sheet, TPR), BL.norm(exp))
    ]
    if mismatched:
        raise RuntimeError(f"Reassembly mismatch: {mismatched}")

    summary = {
        "base_count": base_count,
        "count": count,
        "rows": total_rows,
        "sheetPx": [TPR * T, total_rows * T],
        "v2_kits_added": len(new_kits),
        "v5_modular": v5_stats,
        "total_kits": len(ts["structureKits"]),
        "roomspec_floors": len(rs["floors"]),
        "roomspec_walls": len(rs["walls"]),
        "roomspec_objects": len(rs["objects"]),
        "gate": {
            "checked": passed_cnt + prov_cnt + waived_cnt,
            "passed": passed_cnt,
            "provisional": prov_cnt,
            "owner_waived": waived_cnt,
            "status": gate_summary_status(passed_cnt, prov_cnt, waived_cnt),
        },
        "definition_violations": chk["violations"],
        "reassembly_mismatched": len(mismatched),
    }

    if dry:
        return summary

    out_sheet.save(PATHS["png"], optimize=True)
    PATHS["sheet"].write_text(json.dumps({"count": count, "tilesPerRow": TPR}, separators=(",", ": ")) + "\n", encoding="utf-8")
    PATHS["tileset"].write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["roomspec"].write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["templates"].write_text(json.dumps(build_room_templates(), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PATHS["pins"].write_text(json.dumps({"version": 1, "cells": dict(sorted(own["cells"].items(), key=lambda kv: kv[1]))}, indent=2) + "\n", encoding="utf-8")
    PATHS["report"].write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    res = bake_v2(dry=args.dry)
    print(json.dumps(res, ensure_ascii=False))
