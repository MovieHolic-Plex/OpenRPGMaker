#!/usr/bin/env python3
"""버들항 12종 자연·분위기 물 색깔 팔레트 그림판 굽기 (8프레임 물결, Carbon 도트).

  python3 scripts/content/beodeul-water/bake_palettes.py                     # 굽는다
  python3 scripts/content/beodeul-water/bake_palettes.py --check             # 현재 파일과 같은지 + 무결성 검증
  python3 scripts/content/beodeul-water/bake_palettes.py --verify-sheet PATH # 5×4 연못(둑·깊이 덧그림 포함) 검수 시트

출력:
- public/assets/beodeul-water-palettes/chipset.png (128×192 RGBA, 8열×12행, 16×16 타일 96칸, 불투명 alpha=255, #000000 0화소)
- src/assets/beodeulWaterPalettes.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT_PNG = ROOT / "public/assets/beodeul-water-palettes/chipset.png"
OUT_JSON = ROOT / "src/assets/beodeulWaterPalettes.json"

BEODEUL_SHEET = ROOT / "public/assets/beodeul-city/beodeul-city-chipset.png"
WATER_JSON = ROOT / "src/assets/beodeulWater.json"
WATER_PNG = ROOT / "public/assets/beodeul-water/chipset.png"

T = 16
COLS = 8
ROWS = 12
FRAMES = 8


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


# 12종 승인된 Carbon 물 팔레트 정본 (batch_a / batch_b / batch_c)
# tones: (c_trough, c_base, c_swell, c_ripple, c_crest, c_glint) — 모두 각 배치 JSON의 승인된 팔레트 색상만 사용
STYLES: list[dict[str, Any]] = [
    {
        "id": "crystal_azure",
        "fps": 6,
        "depthMode": "full",
        "ko": "맑은 하늘빛 계곡물",
        "en": "Crystal Azure Brook",
        "palette": ["#1b4c78", "#1b5e96", "#2475b5", "#3391d4", "#4cb0e8", "#73cff7", "#acebff", "#edfdff"],
        "tones": ("#2475b5", "#3391d4", "#4cb0e8", "#73cff7", "#acebff", "#edfdff"),
        "motif": "brook",
        "offset": (0, 0),
        "tags": [
            "물", "맑은 물", "강", "개울", "시내", "계곡물", "하늘빛", "청정", "냇물",
            "water", "river", "brook", "stream", "azure", "clear", "creek",
        ],
    },
    {
        "id": "emerald_lagoon",
        "fps": 6,
        "depthMode": "full",
        "ko": "에메랄드 비취 연못",
        "en": "Emerald Jade Pond",
        "palette": ["#154742", "#145951", "#1c7065", "#278a7a", "#3ca893", "#63c7ad", "#9ce6cb", "#e0fcee"],
        "tones": ("#1c7065", "#278a7a", "#3ca893", "#63c7ad", "#9ce6cb", "#e0fcee"),
        "motif": "pond",
        "offset": (5, 1),
        "tags": [
            "물", "연못", "비취", "에메랄드", "청록", "초록물", "석호", "오아시스", "호수",
            "emerald", "jade", "lagoon", "pond", "oasis", "teal", "green water",
        ],
    },
    {
        "id": "cobalt_lake",
        "fps": 5,
        "depthMode": "full",
        "ko": "깊은 코발트 호수",
        "en": "Deep Cobalt Lake",
        "palette": ["#1b2e61", "#1d3273", "#25458f", "#315cad", "#4377c9", "#6298e3", "#96c5f7", "#e0f2ff"],
        "tones": ("#25458f", "#315cad", "#4377c9", "#6298e3", "#96c5f7", "#e0f2ff"),
        "motif": "lake",
        "offset": (9, 0),
        "tags": [
            "물", "호수", "깊은 물", "코발트", "푸른 호수", "산정호수", "강", "바다", "저수지",
            "cobalt", "deep lake", "alpine lake", "deep blue", "lake", "reservoir",
        ],
    },
    {
        "id": "spring_mint",
        "fps": 7,
        "depthMode": "gentle",
        "ko": "맑은 샘물·여울",
        "en": "Clear Spring Shallows",
        "palette": ["#1c585b", "#227075", "#2c878c", "#3a9fa0", "#4eb7b1", "#6bcfc3", "#91e5d6", "#c0f7ea", "#ecfffb"],
        "tones": ("#3a9fa0", "#4eb7b1", "#6bcfc3", "#91e5d6", "#c0f7ea", "#ecfffb"),
        "extra": {"pebble_lo": "#2c878c", "pebble_hi": "#3a9fa0"},
        "motif": "shallows",
        "offset": (3, 1),
        "tags": [
            "샘물", "여울", "약수", "얕은 물", "민트", "청록", "옹달샘", "개울", "실개천",
            "spring", "shallows", "mint", "fountain", "shoal", "brook", "aqua",
        ],
    },
    {
        "id": "sunset_amber",
        "fps": 5,
        "depthMode": "gentle",
        "ko": "노을빛 황금 호수",
        "en": "Golden Sunset Water",
        "palette": ["#36294a", "#4f355c", "#704264", "#99535c", "#c46d4e", "#e09448", "#f2bf5e", "#fae596"],
        "tones": ("#99535c", "#c46d4e", "#e09448", "#f2bf5e", "#fae596", "#fae596"),
        "extra": {"dusk": "#704264"},
        "motif": "sunset",
        "offset": (7, 0),
        "tags": [
            "노을", "석양", "황혼", "저녁", "황금빛", "금빛 물", "가을", "노을 호수", "일몰",
            "sunset", "dusk", "twilight", "amber", "golden", "evening", "autumn",
        ],
    },
    {
        "id": "moonlit_indigo",
        "fps": 5,
        "depthMode": "full",
        "ko": "달빛 밤호수",
        "en": "Moonlit Silver-Indigo",
        "palette": ["#18203b", "#233059", "#32467a", "#47629c", "#6482bd", "#8da8db", "#bdd1f2", "#eef5ff"],
        "tones": ("#32467a", "#47629c", "#6482bd", "#8da8db", "#bdd1f2", "#eef5ff"),
        "motif": "moonlit",
        "offset": (11, 1),
        "tags": [
            "밤", "달빛", "야경", "밤호수", "남색", "은빛", "심야", "새벽", "밤강",
            "moonlit", "moonlight", "night", "indigo", "midnight", "silver", "nocturne",
        ],
    },
    {
        "id": "milky_onsen",
        "fps": 4,
        "depthMode": "rim_only",
        "ko": "우윳빛 노천 온천",
        "en": "Milky Turquoise Onsen",
        "palette": ["#47858f", "#5ca1a8", "#73b8bd", "#8ecfd1", "#aae0e0", "#c8f0ee", "#ebfcfb"],
        "tones": ("#73b8bd", "#8ecfd1", "#aae0e0", "#c8f0ee", "#ebfcfb", "#ebfcfb"),
        "extra": {"mineral_lo": "#5ca1a8"},
        "motif": "onsen",
        "offset": (4, 0),
        "tags": [
            "온천", "노천탕", "우윳빛", "유황온천", "탕", "목욕탕", "스파", "광천수", "온수",
            "onsen", "hot spring", "thermal", "spa", "bath", "milky", "mineral",
        ],
    },
    {
        "id": "glacial_ice",
        "fps": 4,
        "depthMode": "gentle",
        "ko": "빙하 호수",
        "en": "Glacial Frost Water",
        "palette": ["#1d4873", "#286091", "#387cb0", "#4f9bcf", "#70b9e8", "#9ad5f5", "#c7ecff", "#f0fbff"],
        "tones": ("#387cb0", "#4f9bcf", "#70b9e8", "#9ad5f5", "#c7ecff", "#f0fbff"),
        "motif": "glacial",
        "offset": (13, 1),
        "tags": [
            "빙하", "얼음물", "설원", "겨울", "북방", "찬물", "서리", "극지", "빙판",
            "glacial", "glacier", "ice", "frost", "arctic", "winter", "snow", "frozen", "cold",
        ],
    },
    {
        "id": "forest_marsh",
        "fps": 4,
        "depthMode": "full",
        "ko": "이끼 숲 늪지",
        "en": "Mossy Woodland Marsh",
        "palette": ["#182b26", "#223b33", "#2f4d41", "#3f6351", "#537a61", "#6e9672", "#8fb868", "#cfe6cc"],
        "tones": ("#2f4d41", "#3f6351", "#537a61", "#6e9672", "#6e9672", "#cfe6cc"),
        "extra": {"duckweed": "#8fb868"},
        "motif": "marsh",
        "offset": (6, 0),
        "tags": [
            "늪", "늪지", "습지", "이끼", "숲", "웅덩이", "밀림", "수풀", "개구리밥",
            "marsh", "swamp", "bog", "wetland", "moss", "woodland", "forest", "murky", "mire",
        ],
    },
    {
        "id": "starlight_violet",
        "fps": 6,
        "depthMode": "gentle",
        "ko": "별빛 마력샘",
        "en": "Starlight Arcane Spring",
        "palette": ["#1b1638", "#2a2154", "#3d3075", "#564599", "#7866bd", "#a393e3", "#7ce8f5", "#eef7ff"],
        "tones": ("#3d3075", "#564599", "#7866bd", "#a393e3", "#7ce8f5", "#eef7ff"),
        "motif": "starlight",
        "offset": (2, 1),
        "tags": [
            "별빛", "마력", "마법", "신비", "요정", "보라빛", "성수", "환상", "우주", "마력샘",
            "starlight", "arcane", "magic", "mystic", "fairy", "violet", "purple", "astral", "mana",
        ],
    },
    {
        "id": "sakura_petal",
        "fps": 5,
        "depthMode": "gentle",
        "ko": "벚꽃 맑은 못",
        "en": "Blossom Garden Pond",
        "palette": ["#1a4759", "#235c70", "#2f758a", "#4191a3", "#5cb0bd", "#84cfcf", "#d4f5f2", "#eb8dad", "#ffdbe8"],
        "tones": ("#2f758a", "#4191a3", "#5cb0bd", "#84cfcf", "#d4f5f2", "#d4f5f2"),
        "extra": {"petal_hi": "#ffdbe8", "petal_lo": "#eb8dad"},
        "motif": "sakura",
        "offset": (8, 0),
        "tags": [
            "벚꽃", "봄", "꽃잎", "정원", "연못", "후원", "낙화", "분홍", "산수",
            "sakura", "cherry blossom", "petal", "blossom", "spring", "garden pond", "floral",
        ],
    },
    {
        "id": "tropical_reef",
        "fps": 7,
        "depthMode": "full",
        "ko": "열대 산호 바다",
        "en": "Tropical Coral Sea",
        "palette": ["#143678", "#1b4f9c", "#1f6ec2", "#2291d6", "#28b8db", "#3de0d8", "#87f5e8", "#f2fcff"],
        "tones": ("#1f6ec2", "#2291d6", "#28b8db", "#3de0d8", "#87f5e8", "#f2fcff"),
        "motif": "reef",
        "offset": (12, 0),
        "tags": [
            "바다", "열대", "산호", "해변", "남국", "섬", "해양", "리조트", "휴양지", "에메랄드 바다",
            "tropical", "coral", "reef", "ocean", "sea", "beach", "island", "caribbean", "turquoise",
        ],
    },
]


def put(tile: np.ndarray, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    """토러스(mod 16) 좌표에 화소를 찍는다."""
    tile[y % T, x % T] = rgba


def put_span(tile: np.ndarray, x0: int, y: int, w: int, rgba: tuple[int, int, int, int]) -> None:
    """가로 w화소 단색 수평 스트로크를 토러스(mod 16)로 끊김 없이 찍는다."""
    yy = y % T
    for i in range(w):
        tile[yy, (x0 + i) % T] = rgba


def put_run(tile: np.ndarray, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    """가로 1px 다색 화소 줄을 토러스(mod 16)로 끊김 없이 찍는다."""
    yy = y % T
    for i, c in enumerate(colors):
        tile[yy, (x0 + i) % T] = c


def synthesize_frame(style: dict[str, Any], f: int) -> np.ndarray:
    """한 물 스타일의 f번째(0..7) 16×16 토러스 연속 도트 프레임을 합성한다.

    정통 RPG 16px 수면 도트 원리 (체커보드·지그재그·가로줄 벽지 현상 완전 배제):
    - 수면의 약 70~76%를 고요하고 맑은 주조 물빛(c_base)으로 비워 두어, beodeulWater.json 의
      곡선 물가(shore) 및 다단 깊이(deep) 덧그림과 결합될 때 자연스러운 수심 그라데이션이 살아나게 한다.
    - 그 위에 길이가 서로 다른 비대칭 수평 물결 베개(c_swell, +1px/frame 쌍대 드리프트 및 +2px/frame 드리프트)와
      가느다란 물골 그림자(c_trough), 정교한 1px 수평 물비늘·윤슬(c_ripple / c_crest / c_glint)을
      토러스(mod 16) 경계를 가로질러 배치해 5×4 타일링 시 격자 이음새가 0이 되게 한다.
    """
    c_trough, c_base, c_swell, c_ripple, c_crest, c_glint = [hex_rgba(h) for h in style["tones"]]
    extra = {k: hex_rgba(v) for k, v in style.get("extra", {}).items()}
    ox, oy = style["offset"]
    motif = style["motif"]

    tile = np.empty((T, T, 4), dtype=np.uint8)
    tile[:, :] = c_base

    # ── 1) 은은한 수중 수평 물결 결 (c_swell & c_trough) ─────────────────────────
    # 쌍대 +1px/frame 레이어 (8px 간격 쌍으로 배치되어 8프레임 뒤 정확히 자리를 맞바꾸며 복귀!)
    for pair_x, row_y, w1, w2 in ((1, 2, 5, 4), (5, 10, 4, 5)):
        bx1 = (ox + pair_x + f) % T
        bx2 = (ox + pair_x + 8 + f) % T
        by = (oy + row_y) % T
        put_span(tile, bx1, by, w1, c_swell)
        put_span(tile, bx2, by, w2, c_swell)

    # 비대칭 +2px/frame 수평 물결 베개 3곳 (서로 다른 길이·높이로 경계 x=15→0 을 자연스럽게 가로지름)
    swell_sites = (
        (2, 3, 6),
        (10, 8, 5),
        (6, 13, 6),
    )
    for sx, sy, sw in swell_sites:
        put_span(tile, ox + sx + 2 * f, oy + sy, sw, c_swell)

    # 잔잔한 물골(c_trough) 수평 그림자 가닥 (과하지 않게 3곳만 얇게 넣어 깊이 결 형성)
    trough_sites = (
        (9, 1, 4),
        (3, 6, 5),
        (12, 12, 4),
    )
    for tx, ty, tw in trough_sites:
        put_span(tile, ox + tx + 2 * f, oy + ty, tw, c_trough)

    # ── 2) 스타일별 전용 바탕 디테일 ────────────────────────────────────────────
    if motif == "shallows":
        # 맑은 샘물·여울: 물바닥에 가라앉은 은은한 둥근 조약돌 2점 (위로 물비늘이 흘러감)
        peb_lo, peb_hi = extra["pebble_lo"], extra["pebble_hi"]
        put_run(tile, ox + 7, oy + 5, [peb_lo, peb_hi])
        put(tile, ox + 8, oy + 6, peb_hi)
        put_run(tile, ox + 14, oy + 14, [peb_hi, peb_lo])

    elif motif == "sunset":
        # 노을 호수: 석양의 자주빛 물골 한 줄을 은은하게 추가해 황금 윤슬과 대비
        dusk = extra["dusk"]
        put_span(tile, ox + 4 + 2 * f, oy + 7, 4, dusk)
        put_span(tile, ox + 12 + 2 * f, oy + 15, 3, dusk)

    elif motif == "onsen":
        # 우윳빛 온천: 부드러운 광천수 바닥 그늘과 넓은 크림색 구름 결
        min_lo = extra["mineral_lo"]
        put_span(tile, ox + 8 + 2 * f, oy + 5, 4, min_lo)
        put_span(tile, ox + 1 + 2 * f, oy + 11, 3, min_lo)
        # 2px 두께의 부드러운 우유 구름 스월 두 덩이
        for idx, (ax, ay, poff) in enumerate(((2, 3, 3), (10, 9, 7), (6, 14, 1))):
            pf = (f + poff) % FRAMES
            cx = (ox + ax + 2 * f) % T
            cy = (oy + ay) % T
            if pf in (2, 3, 4):
                put_run(tile, cx - 2, cy, [c_swell, c_ripple, c_crest, c_ripple, c_swell])
                put_run(tile, cx - 1, cy + 1, [c_swell, c_ripple, c_swell])
            else:
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])
        return tile

    # ── 3) 기사 행마(knight's-move) 3점 비정렬 수평 물비늘 & 윤슬 호흡 ──────────
    # (2, 3), (10, 8), (6, 13): 세로 간격 5·5·6, 가로 간격 +8·-4·-4 → 정사각 격자감 완벽 제거
    # 위상 (3, 6, 1): f=0 에서도 첫 번째 사이트가 정점(pf=3)이라 정지 화면에서도 윤슬이 자연스럽게 반짝임
    wavelets = (
        (2, 3, 3),
        (10, 8, 6),
        (6, 13, 1),
    )

    for idx, (ax, ay, poff) in enumerate(wavelets):
        pf = (f + poff) % FRAMES
        cx = (ox + ax + 2 * f) % T
        cy = (oy + ay) % T

        if motif == "sunset":
            # 노을 호수: 길게 뻗은 황금빛 석양 반사 리본
            if pf in (3, 4) and idx < 2:
                put_run(tile, cx - 2, cy, [c_swell, c_ripple, c_crest, c_glint, c_ripple, c_swell])
            elif pf in (2, 5):
                put_run(tile, cx - 2, cy, [c_swell, c_ripple, c_crest, c_ripple, c_swell])
            else:
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])

        elif motif == "marsh":
            # 이끼 숲 늪지: 가장 고요한 수면 — 잔물결을 절제하고 개구리밥과 이슬 1점만 강조
            if idx == 0:
                if pf == 3:
                    put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_glint, c_swell])
                elif pf in (2, 4, 5):
                    put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])
            elif idx == 1 and pf in (1, 2, 3, 4):
                put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])

        elif motif == "starlight":
            # 별빛 마력샘: 타일당 한 번에 1개의 별빛만 교차로 빛나 과밀하지 않고 보석처럼 영롱함
            if idx == 0:
                if pf == 3:
                    put_run(tile, cx - 1, cy, [c_crest, c_glint, c_crest])
                    put(tile, cx, cy - 1, c_ripple)
                    put(tile, cx, cy + 1, c_ripple)
                elif pf in (2, 4):
                    put_run(tile, cx - 1, cy, [c_ripple, c_crest, c_ripple])
                elif pf in (1, 5):
                    put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])
            elif idx == 1:
                # 반대 위상(f=4 부근)에서 청록 아케인 별빛이 교차 점등
                pf_alt = (f + 7) % FRAMES
                if pf_alt == 3:
                    put_run(tile, cx - 1, cy, [c_crest, c_glint, c_crest])
                elif pf_alt in (2, 4):
                    put_run(tile, cx, cy, [c_ripple, c_crest])
                else:
                    put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])
            else:
                if pf in (2, 3, 4):
                    put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])

        elif motif == "sakura":
            # 벚꽃 맑은 못: 맑고 잔잔한 수평 물비늘
            if idx in (0, 2):
                if pf in (2, 3, 4):
                    put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_crest, c_ripple, c_swell])
                elif pf in (1, 5):
                    put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])
                else:
                    put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])
            else:
                if pf in (2, 3, 4):
                    put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])

        elif motif == "moonlit":
            # 달빛 밤호수: 가늘고 차가운 은청색 달빛 물비늘
            if pf == 3 and idx == 0:
                put_run(tile, cx - 1, cy, [c_ripple, c_crest, c_glint, c_crest, c_ripple])
            elif pf in (2, 4) and idx < 2:
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_crest, c_ripple, c_swell])
            elif pf in (1, 3, 5):
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])
            else:
                put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])

        else:
            # 맑은 계곡물 · 비취 연못 · 코발트 호수 · 샘물 여울 · 빙하 호수 · 열대 산호 바다
            allow_glint = (idx == 0) or (idx == 1 and motif in ("shallows", "reef"))
            if pf == 3 and allow_glint:
                put_run(tile, cx - 2, cy, [c_swell, c_ripple, c_crest, c_glint, c_crest, c_ripple])
            elif pf in (2, 4) and idx < 2:
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_crest, c_crest, c_ripple])
            elif pf in (1, 3, 5):
                put_run(tile, cx - 1, cy, [c_swell, c_ripple, c_ripple, c_swell])
            else:
                put_run(tile, cx, cy, [c_swell, c_ripple, c_swell])

    # ── 4) 부유 시그니처 디테일 (개구리밥 · 벚꽃잎) ─────────────────────────────
    if motif == "marsh":
        dw = extra["duckweed"]
        sway_x = (ox + 9 + (1 if f in (2, 3, 4, 5) else 0)) % T
        sway_y = (oy + 5 + (1 if f in (4, 5, 6) else 0)) % T
        put_run(tile, sway_x, sway_y, [dw, c_ripple])
        sway_x2 = (ox + 1 + (1 if f in (5, 6, 7, 0) else 0)) % T
        put(tile, sway_x2, oy + 12, dw)

    elif motif == "sakura":
        pet_hi, pet_lo = extra["petal_hi"], extra["petal_lo"]
        px = (ox + 6 + 2 * f) % T
        py = (oy + 7 + (1 if f in (2, 3, 4) else 0)) % T
        put_run(tile, px - 1, py, [c_ripple, pet_hi, pet_lo])

    return tile


def build_all() -> tuple[np.ndarray, dict[str, Any]]:
    sheet = np.zeros((ROWS * T, COLS * T, 4), dtype=np.uint8)
    palettes_meta: list[dict[str, Any]] = []

    for row, style in enumerate(STYLES):
        for f in range(FRAMES):
            tile = synthesize_frame(style, f)
            sheet[row * T:(row + 1) * T, f * T:(f + 1) * T] = tile
        palettes_meta.append({
            "id": style["id"],
            "row": row,
            "baseTile": row * COLS,
            "frames": FRAMES,
            "fps": style["fps"],
            "depthMode": style["depthMode"],
            "ko": style["ko"],
            "en": style["en"],
            "tags": style["tags"],
        })

    doc = {
        "version": 1,
        "texture": "tex_beodeul_water_palettes",
        "tileSize": T,
        "tilesPerRow": COLS,
        "count": ROWS * COLS,
        "palettes": palettes_meta,
    }
    return sheet, doc


def validate_sheet(sheet: np.ndarray, doc: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    if sheet.shape != (ROWS * T, COLS * T, 4):
        errs.append(f"크기 불일치: {sheet.shape} != {(ROWS * T, COLS * T, 4)}")
    if not np.all(sheet[..., 3] == 255):
        errs.append("불투명 위반: alpha != 255 화소 존재")
    black = int(np.sum((sheet[..., 0] == 0) & (sheet[..., 1] == 0) & (sheet[..., 2] == 0)))
    if black > 0:
        errs.append(f"순흑(#000000) 위반: {black}px")
    if len(doc["palettes"]) != ROWS or doc["count"] != ROWS * COLS:
        errs.append("메타 개수 불일치")

    for row, style in enumerate(STYLES):
        allowed = {hex_rgba(h)[:3] for h in style["palette"]}
        dx_wraps, dx_ins, dy_wraps, dy_ins = [], [], [], []
        for f in range(FRAMES):
            tile = sheet[row * T:(row + 1) * T, f * T:(f + 1) * T]
            colors = {tuple(int(v) for v in rgb) for rgb in tile[..., :3].reshape(-1, 3)}
            bad = colors - allowed
            if bad:
                errs.append(f"row {row} ({style['id']}) frame {f}: 팔레트 밖 색 {bad}")
            tf = tile[..., :3].astype(np.float64)
            dx_ins.append(np.abs(tf[:, 1:, :] - tf[:, :-1, :]).mean())
            dx_wraps.append(np.abs(tf[:, 0, :] - tf[:, -1, :]).mean())
            dy_ins.append(np.abs(tf[1:, :, :] - tf[:-1, :, :]).mean())
            dy_wraps.append(np.abs(tf[0, :, :] - tf[-1, :, :]).mean())
        if float(np.mean(dx_wraps)) > float(np.mean(dx_ins)) * 1.35 + 4.0:
            errs.append(f"row {row} ({style['id']}): 좌우 경계 이음새 의심 ({np.mean(dx_wraps):.1f} vs {np.mean(dx_ins):.1f})")
        if float(np.mean(dy_wraps)) > float(np.mean(dy_ins)) * 1.35 + 6.0:
            errs.append(f"row {row} ({style['id']}): 상하 경계 이음새 의심 ({np.mean(dy_wraps):.1f} vs {np.mean(dy_ins):.1f})")
    return errs


def alpha_over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    """RGBA src를 불투명 dst 위에 알파 합성한다."""
    out = dst.copy().astype(np.float64)
    a = src[..., 3:4].astype(np.float64) / 255.0
    out[..., :3] = src[..., :3].astype(np.float64) * a + out[..., :3] * (1.0 - a)
    out[..., 3] = 255.0
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
            "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/home/main/.local/share/fonts/NanumSquareRoundR.ttf",
            "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for p in candidates:
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def render_verify_sheet(sheet: np.ndarray, out_path: pathlib.Path) -> None:
    """beodeulWater.json 의 실제 shore + deep 덧그림과 버들항 풀 타일 737 위에 12종 5×4 연못 검수 시트를 그린다."""
    beodeul_im = np.array(Image.open(BEODEUL_SHEET).convert("RGBA"))
    gr_r, gr_c = divmod(737, 128)
    grass = beodeul_im[gr_r * T:(gr_r + 1) * T, gr_c * T:(gr_c + 1) * T].copy()

    w_table = json.loads(WATER_JSON.read_text(encoding="utf-8"))
    w_sheet = np.array(Image.open(WATER_PNG).convert("RGBA"))
    w_cols = int(w_table["tilesPerRow"])

    def water_overlay_cell(idx: int) -> np.ndarray:
        r, c = divmod(idx, w_cols)
        return w_sheet[r * T:(r + 1) * T, c * T:(c + 1) * T]

    n8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
    pw, ph = 7, 6

    def is_wet(x: int, y: int) -> bool:
        return 1 <= x <= 5 and 1 <= y <= 4

    def is_inner(x: int, y: int) -> bool:
        return 2 <= x <= 4 and 2 <= y <= 3

    scale = 3
    cols_grid, rows_grid = 3, 4
    pad = 16
    header_h = 34
    pond_px_w, pond_px_h = pw * T * scale, ph * T * scale
    raw_strip_h = 2 * T * scale
    frames_strip_h = T * 2
    card_w = pond_px_w + 20
    card_h = header_h + pond_px_h + 8 + raw_strip_h + 8 + frames_strip_h + 14

    canvas_w = pad + cols_grid * (card_w + pad)
    canvas_h = 46 + pad + rows_grid * (card_h + pad)
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (20, 24, 31, 255))
    draw = ImageDraw.Draw(canvas)

    font_title = load_font(16, bold=True)
    font_sub = load_font(12, bold=False)

    draw.text(
        (pad, 14),
        "버들항 12종 물 색깔 팔레트 검수 — 5×4 연못 (풀 737 + beodeulWater shore/deep 덧그림) + 순수 연속 타일링 + 8프레임",
        fill=(232, 238, 247, 255),
        font=font_title,
    )

    for idx, style in enumerate(STYLES):
        gc = idx % cols_grid
        gr = idx // cols_grid
        x0 = pad + gc * (card_w + pad)
        y0 = 46 + pad + gr * (card_h + pad)

        draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=8, fill=(30, 36, 46, 255), outline=(58, 68, 84, 255))
        label = f"{idx:02d} {style['id']} · {style['ko']} ({style['depthMode']}, {style['fps']}fps)"
        draw.text((x0 + 10, y0 + 9), label, fill=(224, 232, 245, 255), font=font_sub)

        water_f0 = sheet[idx * T:(idx + 1) * T, 0:T]
        patch = np.zeros((ph * T, pw * T, 4), dtype=np.uint8)

        for cy in range(ph):
            for cx in range(pw):
                if not is_wet(cx, cy):
                    cell = grass.copy()
                else:
                    cell = water_f0.copy()
                    if not is_inner(cx, cy):
                        mask = 0
                        for b, (dx, dy) in enumerate(n8):
                            if is_wet(cx + dx, cy + dy):
                                mask |= 1 << b
                        ov_idx = int(w_table["shore"][mask])
                        if ov_idx >= 0:
                            cell = alpha_over(cell, water_overlay_cell(ov_idx))
                    else:
                        dmode = style["depthMode"]
                        if dmode == "rim_only":
                            ov_idx = int(w_table["shore"][255])
                            if ov_idx >= 0:
                                cell = alpha_over(cell, water_overlay_cell(ov_idx))
                        else:
                            mask = 0
                            for b, (dx, dy) in enumerate(n8):
                                if is_inner(cx + dx, cy + dy):
                                    mask |= 1 << b
                            ov = water_overlay_cell(int(w_table["deep"][0][mask])).copy()
                            if dmode == "gentle":
                                ov[..., 3] = (ov[..., 3].astype(np.uint16) * 65 // 100).astype(np.uint8)
                            cell = alpha_over(cell, ov)
                patch[cy * T:(cy + 1) * T, cx * T:(cx + 1) * T] = cell

        pond_img = Image.fromarray(patch, "RGBA").resize((pond_px_w, pond_px_h), Image.Resampling.NEAREST)
        canvas.paste(pond_img, (x0 + 10, y0 + header_h))

        raw_tiled = np.tile(water_f0, (2, pw, 1))
        raw_img = Image.fromarray(raw_tiled, "RGBA").resize((pond_px_w, raw_strip_h), Image.Resampling.NEAREST)
        canvas.paste(raw_img, (x0 + 10, y0 + header_h + pond_px_h + 8))

        strip_row = sheet[idx * T:(idx + 1) * T, :]
        strip_img = Image.fromarray(strip_row, "RGBA").resize((COLS * T * 2, T * 2), Image.Resampling.NEAREST)
        canvas.paste(strip_img, (x0 + 10, y0 + header_h + pond_px_h + 8 + raw_strip_h + 8))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, optimize=True)
    print(f"검수 시트 저장: {out_path} ({canvas.size[0]}×{canvas.size[1]})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="재생성 결과가 디스크 파일과 일치하고 무결성을 만족하는지 검사")
    ap.add_argument("--verify-sheet", type=pathlib.Path, default=None, help="5×4 연못 합성 검수 시트 PNG 출력 경로")
    args = ap.parse_args()

    sheet, doc = build_all()
    errs = validate_sheet(sheet, doc)
    if errs:
        for e in errs:
            print(f"[오류] {e}", file=sys.stderr)
        sys.exit(1)

    text = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"

    if args.check:
        same_json = OUT_JSON.exists() and OUT_JSON.read_text(encoding="utf-8") == text
        same_png = OUT_PNG.exists() and np.array_equal(np.array(Image.open(OUT_PNG).convert("RGBA")), sheet)
        if same_json and same_png:
            print(f"같다 — {OUT_PNG.relative_to(ROOT)} ({COLS*T}×{ROWS*T}, {ROWS*COLS}칸) · {OUT_JSON.relative_to(ROOT)}")
            sys.exit(0)
        print("다르다 — 다시 구워야 한다", file=sys.stderr)
        sys.exit(1)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet, "RGBA").save(OUT_PNG, optimize=True)
    OUT_JSON.write_text(text, encoding="utf-8")
    print(
        f"썼다: {OUT_PNG.relative_to(ROOT)} ({OUT_PNG.stat().st_size} B) · "
        f"{OUT_JSON.relative_to(ROOT)} ({OUT_JSON.stat().st_size} B)"
    )

    if args.verify_sheet is not None:
        render_verify_sheet(sheet, args.verify_sheet)


if __name__ == "__main__":
    main()
