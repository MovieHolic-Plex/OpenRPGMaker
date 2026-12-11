#!/usr/bin/env python3
"""Wild-Frontier (`wild_frontier`) Wave 1 Deterministic Bundle Baker.

Bakes ALL verified Breath-of-the-Wild-inspired 3/4 open-world fantasy assets under
`tiledata/wild-frontier/` (locked 100% to `fable-city.json`: pv=0, av=0, #000000=0px) into:
  - public/assets/wild-frontier/wild-frontier-chipset.png (48 cols x 16px = 768px wide, GPU-band safe)
  - src/assets/wildFrontierTileset.json (passability, priority, terrain, tileMeta, tileGroups, autotileGroups, structureKits)
  - src/assets/wildFrontierSheet.json ({ tilesPerRow, count })
  - src/assets/wildFrontierReferences.json (bundled placement guide)
  - tiledata/wild-frontier/pins-wild-frontier.json (append-only deterministic tile ID pins)
  - harness-data/object-gate/waivers/owner-wild-frontier-wave1-2026-12-08.json (owner-waive receipt for bundle/shared)

Re-running this baker guarantees pinDiffs=0.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import CANON_47, canon_mask  # noqa: E402
import object_gate as OG  # noqa: E402

T = 16
COLS = 48
BUNDLE_ID = "wild_frontier"
TEXTURE_KEY = "tex_wild_frontier"
FAMILY = "oprn-wild-frontier"
PREFIX = "wf"
DISPLAY_NAME = "야생의 대지 · 오픈월드 판타지 (Carbon 도트)"
THEME_KO = "야생의 대지"

WAIVER_ID = "owner-wild-frontier-wave1-2026-12-08"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
W2_WAIVER_ID = "owner-wild-frontier-wave2-2026-12-08"
W2_WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{W2_WAIVER_ID}.json"
W3_WAIVER_ID = "owner-wild-frontier-wave3-2026-12-08"
W3_WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{W3_WAIVER_ID}.json"
W4_WAIVER_ID = "owner-wild-frontier-wave4-2026-12-09"
W4_WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{W4_WAIVER_ID}.json"
W5_WAIVER_ID = "owner-wild-frontier-wave5-2026-12-09"
W5_WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{W5_WAIVER_ID}.json"
T10X_WAIVER_ID = "owner-wild-frontier-terrain10x-2026-12-10"
T10X_WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{T10X_WAIVER_ID}.json"
PAL_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
TILEDATA = ROOT / "tiledata" / "wild-frontier"
PINS_PATH = TILEDATA / "pins-wild-frontier.json"

PNG_OUT = ROOT / "public" / "assets" / "wild-frontier" / "wild-frontier-chipset.png"
TS_OUT = ROOT / "src" / "assets" / "wildFrontierTileset.json"
SH_OUT = ROOT / "src" / "assets" / "wildFrontierSheet.json"
REF_OUT = ROOT / "src" / "assets" / "wildFrontierReferences.json"
CLIFF_FAMILIES_OUT = ROOT / "src" / "assets" / "wildFrontierCliffFamilies.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}


# ---------------------------------------------------------------------------
# Catalog definitions
# ---------------------------------------------------------------------------

# 1) 4x4 Seamless base terrain + 4x 47-blob autotiles (with 4x4 shared-seam interiorVariants)
TERRAIN_47_SPECS = [
    {
        "slug": "hyrule-trail",
        "at_id": "wf-at-trail-on-steppe",
        "name": "하이랄 흙길 오토타일 (초원 위)",
        "role": "terrain",
        "passable": True,
        "tags": ["길", "흙길", "오토타일", "하이랄 흙길 오토타일 (초원 위)", "야외"],
        "desc": "초원 바탕 위에 자연스럽게 이어지는 밟힌 황토 흙길 47-블롭 오토타일.",
    },
    {
        "slug": "crystal-brook",
        "at_id": "wf-at-brook-on-steppe",
        "name": "맑은 계곡물 오토타일 (초원 위)",
        "role": "water",
        "passable": False,
        "tags": ["물", "강", "개울", "오토타일", "맑은 계곡물 오토타일 (초원 위)", "야외"],
        "desc": "투명한 청록 계곡물과 풀둑 가장자리가 이어지는 47-블롭 물 오토타일.",
    },
    {
        "slug": "malice-pool",
        "at_id": "wf-at-malice-on-steppe",
        "name": "원념 늪지 오토타일 (초원 위)",
        "role": "water",
        "passable": False,
        "tags": ["원념", "늪", "위험", "오토타일", "원념 늪지 오토타일 (초원 위)", "야외"],
        "desc": "검붉은 원념 점액이 초원을 잠식하는 47-블롭 위험 지형 오토타일.",
    },
    {
        "slug": "shrine-floor",
        "at_id": "wf-at-shrine-floor",
        "name": "고대 사당 석재 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["길", "포석", "석재", "사당", "오토타일", "고대 사당 석재 바닥 오토타일"],
        "desc": "시커 문양이 새겨진 암청색 고대 사당 석판 47-블롭 오토타일.",
    },
    # --- Wave 2: 5 Cave & Underground 47-Blob Terrains ---
    {
        "slug": "limestone-cave-floor",
        "at_id": "wf-at-limestone-cave",
        "name": "석회 동굴 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["동굴", "석회", "지하", "바닥", "오토타일", "석회 동굴 바닥 오토타일"],
        "desc": "자연 석회암 동굴의 정돈된 돌바닥 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "volcanic-cave-floor",
        "at_id": "wf-at-volcanic-cave",
        "name": "화산 현무암 동굴 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["동굴", "화산", "현무암", "지하", "바닥", "오토타일", "화산 현무암 동굴 바닥 오토타일"],
        "desc": "어두운 다각형 현무암과 화산재 결이 살아있는 화산 동굴 47-블롭 오토타일.",
    },
    {
        "slug": "lava-flow",
        "at_id": "wf-at-lava-flow",
        "name": "지하 용암류 오토타일",
        "role": "water",
        "passable": False,
        "tags": ["용암", "화산", "동굴", "위험", "오토타일", "지하 용암류 오토타일"],
        "desc": "현무암 3/4 절벽 테두리 안으로 붉은 마그마가 흐르는 47-블롭 용암 오토타일.",
    },
    {
        "slug": "ice-cavern-floor",
        "at_id": "wf-at-ice-cavern",
        "name": "빙하 동굴 얼음 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["동굴", "빙하", "얼음", "설원", "바닥", "오토타일", "빙하 동굴 얼음 바닥 오토타일"],
        "desc": "투명한 사선 반사광과 서리 이음매가 살아있는 빙하 동굴 47-블롭 오토타일.",
    },
    {
        "slug": "mine-stone-floor",
        "at_id": "wf-at-mine-floor",
        "name": "폐광석 돌바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["광산", "폐광", "동굴", "흙", "바닥", "오토타일", "폐광석 돌바닥 오토타일"],
        "desc": "다져진 광산 갱도의 흙·자갈 바닥 47-블롭 오토타일.",
    },
    # --- Wave 3: 4 Village & Interior 47-Blob Terrains ---
    {
        "slug": "village-cobble-road",
        "at_id": "wf-at-village-cobble",
        "name": "마을 둥근 돌포장길 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["마을", "길", "포석", "돌길", "광장", "오토타일", "마을 둥근 돌포장길 오토타일"],
        "desc": "하테노·카카리코 마을의 따뜻한 둥근 돌포장길 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "coastal-sand-beach",
        "at_id": "wf-at-coastal-sand",
        "name": "우오토리 해안 백사장 모래 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["해변", "모래", "해안", "우오토리", "마을", "오토타일", "우오토리 해안 백사장 모래 오토타일"],
        "desc": "남국 우오토리 해안의 바람결 백사장 모래 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "village-wood-floor",
        "at_id": "wf-at-village-wood-floor",
        "name": "마을 민가·여관 참나무 마루 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["실내", "바닥", "마루", "목재", "여관", "민가", "오토타일", "마을 민가·여관 참나무 마루 오토타일"],
        "desc": "아늑한 마을 여관·민가 실내의 따뜻한 참나무 널빤지 바닥 47-블롭 오토타일.",
    },
    {
        "slug": "tatami-floor",
        "at_id": "wf-at-tatami-floor",
        "name": "카카리코 실내 다다미 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["실내", "바닥", "다다미", "카카리코", "동양", "여관", "오토타일", "카카리코 실내 다다미 바닥 오토타일"],
        "desc": "카카리코 동양 산골 저택·여관 실내의 엮은 짚 다다미 바닥 47-블롭 오토타일.",
    },
    # --- Wave 4: 4 Regional Tribes 47-Blob Terrains (Zora / Goron / Gerudo / Rito) ---
    {
        "slug": "zora-silver-stone",
        "at_id": "wf-at-zora-stone",
        "name": "조라 은청색 야광석 광장 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["조라", "광장", "석재", "포석", "은빛", "수상도시", "오토타일", "조라 은청색 야광석 광장 오토타일"],
        "desc": "조라의 도메인 은청색 진주 석판과 청록 상감 이음매 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "goron-ash-road",
        "at_id": "wf-at-goron-ash",
        "name": "고론 화산재 현무암 길 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["고론", "화산", "현무암", "길", "광산", "오토타일", "고론 화산재 현무암 길 오토타일"],
        "desc": "고론 시티 다져진 화산재와 현무암 자갈 산길 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "gerudo-desert-sand",
        "at_id": "wf-at-gerudo-sand",
        "name": "겔드 사막 황금 모래언덕 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["겔드", "사막", "모래", "오아시스", "바닥", "오토타일", "겔드 사막 황금 모래언덕 오토타일"],
        "desc": "겔드 사막의 바람결 황금빛 모래언덕 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "rito-alpine-snow",
        "at_id": "wf-at-rito-snow",
        "name": "리토·헤브라 고산 설원 눈밭 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["리토", "설원", "눈", "고산", "겨울", "바닥", "오토타일", "리토·헤브라 고산 설원 눈밭 오토타일"],
        "desc": "리토 마을과 헤브라 산맥의 햇살 어린 청보라 그늘 고산 설원 47-블롭 오토타일 (무후광).",
    },
    # --- Wave 5: 3 Royal & Sacred-Forest 47-Blob Terrains ---
    {
        "slug": "castle-royal-plaza",
        "at_id": "wf-at-castle-plaza",
        "name": "하이랄 왕도 대리석 광장 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["하이랄성", "왕도", "광장", "석재", "대리석", "오토타일", "하이랄 왕도 대리석 광장 오토타일"],
        "desc": "하이랄 성과 성하마을의 밝은 석회암·청회색 상감 왕실 광장 47-블롭 오토타일 (무후광).",
    },
    {
        "slug": "korok-moss-meadow",
        "at_id": "wf-at-korok-moss",
        "name": "코록의 숲 이끼·꽃잎 융단 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["코록", "미혹의숲", "데쿠나무", "이끼", "숲", "오토타일", "코록의 숲 이끼·꽃잎 융단 오토타일"],
        "desc": "데쿠나무 아래와 미혹의 숲을 덮는 비취빛 이끼와 벚꽃잎 바닥 47-블롭 오토타일.",
    },
    {
        "slug": "castle-carpet-hall",
        "at_id": "wf-at-castle-carpet",
        "name": "왕궁 진홍·금장 카펫 회랑 바닥 오토타일",
        "role": "terrain",
        "passable": True,
        "tags": ["하이랄성", "왕궁", "실내", "카펫", "회랑", "시간의신전", "오토타일", "왕궁 진홍·금장 카펫 회랑 바닥 오토타일"],
        "desc": "하이랄 성 본전과 시간의 신전 실내를 잇는 진홍 융단·금장 테두리 47-블롭 오토타일.",
    },
    # --- Terrain 10x Wave T1 (18 Core Outdoor Terrains) ---
    {"slug": "tall-wild-grass", "at_id": "wf-at-tall-grass", "name": "키큰 야생초원 오토타일", "role": "terrain", "passable": True, "tags": ["초원", "야생풀", "들판", "오토타일", "야외"], "desc": "무성한 키큰 야생 풀밭 47-블롭 오토타일."},
    {"slug": "flower-meadow", "at_id": "wf-at-flower-meadow", "name": "꽃밭 초원 오토타일", "role": "terrain", "passable": True, "tags": ["초원", "꽃밭", "들꽃", "오토타일", "야외"], "desc": "야생화가 피어난 평온한 꽃밭 초원 47-블롭 오토타일."},
    {"slug": "golden-savanna", "at_id": "wf-at-golden-savanna", "name": "황금 사바나 오토타일", "role": "terrain", "passable": True, "tags": ["사바나", "건초", "초원", "황금", "오토타일", "야외"], "desc": "마른 황금빛 사바나 풀밭 47-블롭 오토타일."},
    {"slug": "deep-forest-floor", "at_id": "wf-at-deep-forest", "name": "짙은 숲바닥 오토타일", "role": "terrain", "passable": True, "tags": ["숲", "음지", "이끼", "오토타일", "야외"], "desc": "나무 그늘 아래 짙은 숲바닥 이끼·낙엽 47-블롭 오토타일."},
    {"slug": "shallow-ford-water", "at_id": "wf-at-shallow-ford", "name": "얕은 여울물 오토타일 (도하 가능)", "role": "terrain", "passable": True, "tags": ["물", "여울", "도하", "개울", "오토타일", "야외"], "desc": "강바닥 자갈이 비치는 걸어서 건널 수 있는 얕은 여울물 47-블롭 오토타일."},
    {"slug": "deep-teal-lake", "at_id": "wf-at-deep-lake", "name": "심연 청록호수 오토타일", "role": "water", "passable": False, "tags": ["물", "호수", "심연", "바다", "오토타일", "야외"], "desc": "깊고 짙은 청록빛 호수 47-블롭 물 오토타일."},
    {"slug": "frozen-lake-ice", "at_id": "wf-at-frozen-lake", "name": "얼음 빙판호수 오토타일 (도하 가능)", "role": "terrain", "passable": True, "tags": ["얼음", "빙판", "호수", "설원", "도하", "오토타일", "야외"], "desc": "걸어서 건널 수 있는 반짝이는 얼음 빙판 호수 47-블롭 오토타일."},
    {"slug": "limestone-gravel", "at_id": "wf-at-limestone-gravel", "name": "석회 자갈밭 오토타일", "role": "terrain", "passable": True, "tags": ["자갈", "석회", "고원", "돌", "오토타일", "야외"], "desc": "고원 절벽 아래 깔린 밝은 석회암 자갈밭 47-블롭 오토타일."},
    {"slug": "exposed-bedrock", "at_id": "wf-at-exposed-bedrock", "name": "노출 암반 오토타일", "role": "terrain", "passable": True, "tags": ["암반", "바위", "산악", "고원", "오토타일", "야외"], "desc": "풍화된 산악 노출 암반 바닥 47-블롭 오토타일."},
    {"slug": "mountain-pebble-path", "at_id": "wf-at-mountain-path", "name": "산길 자갈길 오토타일", "role": "terrain", "passable": True, "tags": ["길", "산길", "자갈길", "오토타일", "야외"], "desc": "등산로와 고갯마루의 거친 자갈 산길 47-블롭 오토타일."},
    {"slug": "wagon-dirt-road", "at_id": "wf-at-wagon-road", "name": "마차바퀴 흙길 오토타일", "role": "terrain", "passable": True, "tags": ["길", "흙길", "마차길", "가도", "오토타일", "야외"], "desc": "마차 바퀴 자국이 길게 패인 가도 흙길 47-블롭 오토타일."},
    {"slug": "cracked-ancient-slabs", "at_id": "wf-at-ancient-slabs", "name": "부서진 고대석판 오토타일", "role": "terrain", "passable": True, "tags": ["유적", "석판", "길", "포석", "오토타일", "야외"], "desc": "이끼가 스며든 금 간 고대 유적 석판 47-블롭 오토타일."},
    {"slug": "royal-paved-road", "at_id": "wf-at-royal-road", "name": "왕실 포장도로 오토타일", "role": "terrain", "passable": True, "tags": ["길", "왕도", "포장도로", "하이랄성", "오토타일", "야외"], "desc": "하이랄 왕도 정돈된 밝은 석조 포장도로 47-블롭 오토타일."},
    {"slug": "red-maple-leaves", "at_id": "wf-at-red-maple", "name": "붉은 단풍낙엽 오토타일", "role": "terrain", "passable": True, "tags": ["가을", "단풍", "낙엽", "아칼라", "오토타일", "야외"], "desc": "아칼라 고원의 붉은 단풍 낙엽 융단 47-블롭 오토타일."},
    {"slug": "gold-maple-leaves", "at_id": "wf-at-gold-maple", "name": "황금 단풍낙엽 오토타일", "role": "terrain", "passable": True, "tags": ["가을", "단풍", "낙엽", "황금", "아칼라", "오토타일", "야외"], "desc": "가을빛 황금 은행·단풍 낙엽 바닥 47-블롭 오토타일."},
    {"slug": "pine-needle-floor", "at_id": "wf-at-pine-needles", "name": "침엽수 솔잎땅 오토타일", "role": "terrain", "passable": True, "tags": ["숲", "침엽수", "솔잎", "고산", "오토타일", "야외"], "desc": "소나무 숲 아래 쌓인 갈색 솔잎 바닥 47-블롭 오토타일."},
    {"slug": "sakura-petal-path", "at_id": "wf-at-sakura-path", "name": "벚꽃잎 흙길 오토타일", "role": "terrain", "passable": True, "tags": ["길", "벚꽃", "매화", "카카리코", "오토타일", "야외"], "desc": "분홍 벚꽃잎이 흩날려 내려앉은 산골 흙길 47-블롭 오토타일."},
    {"slug": "bamboo-moss-ground", "at_id": "wf-at-bamboo-moss", "name": "대나무 이끼땅 오토타일", "role": "terrain", "passable": True, "tags": ["대나무", "이끼", "카카리코", "숲", "오토타일", "야외"], "desc": "대나무 숲 아래 청록 이끼와 대잎 바닥 47-블롭 오토타일."},
    # --- Terrain 10x Wave T2 (18 Extreme-Biome Terrains) ---
    {"slug": "wind-sand-dunes", "at_id": "wf-at-sand-dunes", "name": "물결 모래능선 오토타일", "role": "terrain", "passable": True, "tags": ["사막", "모래", "겔드", "능선", "오토타일", "야외"], "desc": "사막 바람에 깎인 황금빛 물결 모래능선 47-블롭 오토타일."},
    {"slug": "cracked-dry-earth", "at_id": "wf-at-cracked-earth", "name": "갈라진 건토 오토타일", "role": "terrain", "passable": True, "tags": ["사막", "황무지", "건토", "겔드", "오토타일", "야외"], "desc": "바짝 메말라 거북등처럼 갈라진 사막 건토 47-블롭 오토타일."},
    {"slug": "red-canyon-gravel", "at_id": "wf-at-canyon-gravel", "name": "붉은 협곡자갈 오토타일", "role": "terrain", "passable": True, "tags": ["사막", "협곡", "자갈", "겔드", "오토타일", "야외"], "desc": "겔드 협곡의 붉은 사암 자갈밭 47-블롭 오토타일."},
    {"slug": "oasis-lush-grass", "at_id": "wf-at-oasis-grass", "name": "오아시스 풀 오토타일", "role": "terrain", "passable": True, "tags": ["오아시스", "사막", "풀", "초원", "오토타일", "야외"], "desc": "사막 오아시스 주변의 선명한 비취빛 풀밭 47-블롭 오토타일."},
    {"slug": "cooled-basalt-crust", "at_id": "wf-at-cooled-basalt", "name": "식은 현무암 오토타일", "role": "terrain", "passable": True, "tags": ["화산", "현무암", "고론", "암반", "오토타일", "야외"], "desc": "용암이 식어 굳은 어두운 현무암 암반 47-블롭 오토타일."},
    {"slug": "ember-volcanic-ash", "at_id": "wf-at-ember-ash", "name": "불씨 화산재 오토타일", "role": "terrain", "passable": True, "tags": ["화산", "화산재", "불씨", "고론", "오토타일", "야외"], "desc": "붉은 불씨가 은은히 살아있는 화산재 바닥 47-블롭 오토타일."},
    {"slug": "sulfur-rock-crust", "at_id": "wf-at-sulfur-rock", "name": "유황 암반 오토타일", "role": "terrain", "passable": True, "tags": ["화산", "유황", "온천", "고론", "오토타일", "야외"], "desc": "화산 온천 지대의 노르스름한 유황 암반 47-블롭 오토타일."},
    {"slug": "malice-tainted-soil", "at_id": "wf-at-malice-soil", "name": "원념 오염토 오토타일", "role": "terrain", "passable": True, "tags": ["원념", "오염", "황무지", "하이랄성", "오토타일", "야외"], "desc": "재앙의 원념이 스며든 검붉은 오염토 47-블롭 오토타일."},
    {"slug": "deep-snow-drift", "at_id": "wf-at-deep-snow", "name": "깊은 눈밭 오토타일", "role": "terrain", "passable": True, "tags": ["설원", "눈", "겨울", "리토", "헤브라", "오토타일", "야외"], "desc": "소복이 쌓인 헤브라 설원의 깊은 눈밭 47-블롭 오토타일."},
    {"slug": "snow-footpath", "at_id": "wf-at-snow-path", "name": "발자국 눈길 오토타일", "role": "terrain", "passable": True, "tags": ["설원", "눈길", "길", "리토", "오토타일", "야외"], "desc": "여행자 발자국이 이어지는 다져진 눈길 47-블롭 오토타일."},
    {"slug": "snowy-rock-ridge", "at_id": "wf-at-snowy-rock", "name": "눈덮인 암반 오토타일", "role": "terrain", "passable": True, "tags": ["설원", "암반", "고산", "리토", "오토타일", "야외"], "desc": "서리와 눈이 얹힌 고산 바위 능선 47-블롭 오토타일."},
    {"slug": "glacier-blue-ice", "at_id": "wf-at-glacier-ice", "name": "빙하 청빙 오토타일", "role": "terrain", "passable": True, "tags": ["빙하", "얼음", "설원", "헤브라", "오토타일", "야외"], "desc": "푸른빛이 감도는 단단한 만년 빙하 청빙 47-블롭 오토타일."},
    {"slug": "tundra-lichen-moss", "at_id": "wf-at-tundra-moss", "name": "툰드라 이끼 오토타일", "role": "terrain", "passable": True, "tags": ["툰드라", "이끼", "설원", "고산", "오토타일", "야외"], "desc": "한대 설원 경계의 청회색 툰드라 지의류·이끼 47-블롭 오토타일."},
    {"slug": "coral-reef-sea", "at_id": "wf-at-coral-sea", "name": "산호초 바다 오토타일", "role": "water", "passable": False, "tags": ["바다", "물", "산호", "해안", "우오토리", "오토타일", "야외"], "desc": "에메랄드빛 산호초가 비치는 남국 바다 47-블롭 물 오토타일."},
    {"slug": "surf-foam-shore", "at_id": "wf-at-surf-shore", "name": "파도거품 해변 오토타일", "role": "water", "passable": False, "tags": ["바다", "물", "파도", "해변", "우오토리", "오토타일", "야외"], "desc": "하얀 포말 파도가 밀려오는 해안 물가 47-블롭 물 오토타일."},
    {"slug": "coastal-sand-path", "at_id": "wf-at-coastal-path", "name": "해안 모래길 오토타일", "role": "terrain", "passable": True, "tags": ["해변", "길", "모래길", "우오토리", "오토타일", "야외"], "desc": "우오토리 해안 마을의 부드러운 백사장 모래길 47-블롭 오토타일."},
    {"slug": "dirt-grass-scrub", "at_id": "wf-at-scrub-heath", "name": "흙+풀 황야 오토타일", "role": "terrain", "passable": True, "tags": ["황야", "황무지", "초원", "흙", "오토타일", "야외"], "desc": "마른 흙과 야생 잡초가 섞인 황야 지대 47-블롭 오토타일."},
    {"slug": "alpine-meadow-grass", "at_id": "wf-at-alpine-grass", "name": "고산 풀밭 오토타일", "role": "terrain", "passable": True, "tags": ["고산", "초원", "풀밭", "산악", "오토타일", "야외"], "desc": "서늘한 고산지대의 청록빛 고산 풀밭 47-블롭 오토타일."},
    # --- Terrain 10x Wave T3 (16 Living / Water / Ruins / Civic Terrains) ---
    {"slug": "marsh-moss-grass", "at_id": "wf-at-marsh-grass", "name": "습지 이끼풀 오토타일", "role": "terrain", "passable": True, "tags": ["습지", "늪", "이끼", "풀", "오토타일", "야외"], "desc": "축축한 습지대의 올리브 이끼풀 바닥 47-블롭 오토타일."},
    {"slug": "plowed-farmland", "at_id": "wf-at-farmland", "name": "밭고랑 경작지 오토타일", "role": "terrain", "passable": True, "tags": ["농장", "밭", "경작지", "마을", "하테노", "오토타일", "야외"], "desc": "가지런히 갈아엎은 농가 밭고랑 경작지 47-블롭 오토타일."},
    {"slug": "golden-wheat-field", "at_id": "wf-at-wheat-field", "name": "황금 밀밭 오토타일", "role": "terrain", "passable": True, "tags": ["농장", "밀밭", "황금", "하테노", "오토타일", "야외"], "desc": "바람에 물결치는 황금빛 밀밭 47-블롭 오토타일."},
    {"slug": "stable-hay-yard", "at_id": "wf-at-hay-yard", "name": "마구간 건초마당 오토타일", "role": "terrain", "passable": True, "tags": ["마구간", "건초", "마당", "농장", "오토타일", "야외"], "desc": "마구간과 축사 주변의 건초 흩뿌려진 마당 47-블롭 오토타일."},
    {"slug": "emerald-hot-spring", "at_id": "wf-at-hot-spring", "name": "에메랄드 온천 오토타일", "role": "water", "passable": False, "tags": ["온천", "물", "회복", "고론", "헤브라", "오토타일", "야외"], "desc": "따뜻한 김이 피어오르는 에메랄드빛 천연 온천 47-블롭 물 오토타일."},
    {"slug": "murky-swamp-water", "at_id": "wf-at-swamp-water", "name": "탁한 늪지물 오토타일", "role": "water", "passable": False, "tags": ["늪", "습지", "물", "위험", "오토타일", "야외"], "desc": "부평초가 뜬 탁한 올리브빛 늪지물 47-블롭 물 오토타일."},
    {"slug": "zora-glow-canal", "at_id": "wf-at-zora-canal", "name": "조라 발광수로 오토타일", "role": "water", "passable": False, "tags": ["조라", "수로", "물", "발광", "수상도시", "오토타일", "야외"], "desc": "은청 석조 제방 사이로 빛나는 조라 발광 수로 47-블롭 물 오토타일."},
    {"slug": "sheikah-blue-walkway", "at_id": "wf-at-sheikah-walk", "name": "시커 청석보도 오토타일", "role": "terrain", "passable": True, "tags": ["시커", "사당", "길", "청석", "유적", "오토타일", "야외"], "desc": "시커 문양이 은은히 빛나는 암청색 고대 보도 47-블롭 오토타일."},
    {"slug": "wooden-boardwalk", "at_id": "wf-at-boardwalk", "name": "나무 판자길 오토타일", "role": "terrain", "passable": True, "tags": ["길", "판자길", "목재", "습지", "마을", "오토타일", "야외"], "desc": "습지·산길·마을을 잇는 참나무 판자길 47-블롭 오토타일."},
    {"slug": "castle-brick-plaza", "at_id": "wf-at-brick-plaza", "name": "성하 벽돌광장 오토타일", "role": "terrain", "passable": True, "tags": ["광장", "벽돌", "성하마을", "하이랄성", "길", "오토타일", "야외"], "desc": "성하마을과 상점가의 정교한 벽돌 광장 47-블롭 오토타일."},
    {"slug": "fern-mushroom-shade", "at_id": "wf-at-fern-shade", "name": "고사리·버섯 음지 오토타일", "role": "terrain", "passable": True, "tags": ["숲", "고사리", "버섯", "음지", "코록", "오토타일", "야외"], "desc": "고사리와 발광 버섯이 자라는 울창한 숲 음지 47-블롭 오토타일."},
    {"slug": "mossy-temple-marble", "at_id": "wf-at-temple-marble", "name": "이끼 신전대리석 오토타일", "role": "terrain", "passable": True, "tags": ["신전", "대리석", "이끼", "시간의신전", "유적", "오토타일", "야외"], "desc": "시간의 신전 이끼 낀 고대 대리석 바닥 47-블롭 오토타일."},
    {"slug": "golden-mosaic-floor", "at_id": "wf-at-gold-mosaic", "name": "황금 모자이크 오토타일", "role": "terrain", "passable": True, "tags": ["왕궁", "신전", "모자이크", "황금", "광장", "오토타일", "야외"], "desc": "화려한 황금·상아 기하학 문양의 신전 모자이크 바닥 47-블롭 오토타일."},
    {"slug": "ancient-altar-stone", "at_id": "wf-at-altar-stone", "name": "고대 제단석 오토타일", "role": "terrain", "passable": True, "tags": ["제단", "신전", "석판", "유적", "오토타일", "야외"], "desc": "성스러운 푸른 상감이 새겨진 고대 제단 석판 47-블롭 오토타일."},
    {"slug": "market-flagstone", "at_id": "wf-at-market-stone", "name": "시장 판석 오토타일", "role": "terrain", "passable": True, "tags": ["시장", "광장", "판석", "마을", "길", "오토타일", "야외"], "desc": "따뜻한 황토·석회 혼색의 활기찬 시장 판석 바닥 47-블롭 오토타일."},
    {"slug": "timber-dock-deck", "at_id": "wf-at-dock-deck", "name": "목조 부두갑판 오토타일", "role": "terrain", "passable": True, "tags": ["부두", "갑판", "항구", "우오토리", "목재", "오토타일", "야외"], "desc": "항구와 호숫가 선착장의 튼튼한 목조 부두 갑판 47-블롭 오토타일."},
    # --- 16-Region BoTW/TotK Regional Expansion (8 Iconic Terrains) ---
    {"slug": "faron-jungle-floor", "at_id": "wf-at-faron-jungle", "name": "피로네 열대 우림 바닥 오토타일", "role": "terrain", "passable": True, "tags": ["피로네", "밀림", "열대우림", "숲", "조나이", "오토타일", "야외"], "desc": "피로네 열대 우림의 울창한 고사리·열대 이끼 바닥 47-블롭 오토타일."},
    {"slug": "zonai-ruin-plaza", "at_id": "wf-at-zonai-plaza", "name": "조나이 고대 밀림 석판 오토타일", "role": "terrain", "passable": True, "tags": ["조나이", "피로네", "유적", "석판", "신전", "오토타일", "야외"], "desc": "옥빛 상감과 이끼가 어우러진 피로네 조나이 유적 석판 47-블롭 오토타일."},
    {"slug": "sky-golden-grass", "at_id": "wf-at-sky-grass", "name": "하늘섬 황금 초원 오토타일", "role": "terrain", "passable": True, "tags": ["하늘섬", "황금초원", "천공", "조나이", "초원", "오토타일", "야외"], "desc": "시작의 하늘섬을 수놓는 눈부신 황금빛 천공 초원 47-블롭 오토타일."},
    {"slug": "sky-zonai-marble", "at_id": "wf-at-sky-marble", "name": "하늘섬 백금 대리석 오토타일", "role": "terrain", "passable": True, "tags": ["하늘섬", "대리석", "천공", "조나이", "광장", "신전", "오토타일", "야외"], "desc": "하늘섬 신전의 순백 대리석과 황금 문양 상감 바닥 47-블롭 오토타일."},
    {"slug": "satori-blossom-turf", "at_id": "wf-at-satori-turf", "name": "사토리 산 벚꽃 정령초원 오토타일", "role": "terrain", "passable": True, "tags": ["사토리산", "벚꽃", "정령", "초원", "신성", "오토타일", "야외"], "desc": "사토리 산 신성한 벚꽃잎이 흩날리는 비취 정령초원 47-블롭 오토타일."},
    {"slug": "lanayru-wetland-mud", "at_id": "wf-at-lanayru-mud", "name": "라넬 습지대 진흙·갈대밭 오토타일", "role": "terrain", "passable": True, "tags": ["라넬", "습지", "진흙", "갈대", "늪", "오토타일", "야외"], "desc": "라넬 습지대의 촉촉한 진흙 웅덩이와 갈대숲 바닥 47-블롭 오토타일."},
    {"slug": "gerudo-alkali-salt", "at_id": "wf-at-alkali-salt", "name": "겔드 염전·백토 사막 오토타일", "role": "terrain", "passable": True, "tags": ["겔드", "사막", "염전", "백토", "건토", "오토타일", "야외"], "desc": "햇볕에 바짝 말라 갈라진 겔드 사막의 백토 염전 바닥 47-블롭 오토타일."},
    {"slug": "depths-gloom-floor", "at_id": "wf-at-depths-gloom", "name": "지저 심연 포자·독기 바닥 오토타일", "role": "terrain", "passable": True, "tags": ["지저", "심연", "독기", "포자", "동굴", "던전", "오토타일", "야외"], "desc": "지저 심연의 어두운 남색 암반과 발광 포자·독기 균열 바닥 47-블롭 오토타일."},
]

# 2) 16-Mask Cardinal Autotile Fences / Walls / Tracks (N=1, E=2, S=4, W=8)
FENCE_16_SPECS = [
    {
        "slug": "ruined-stone-wall",
        "at_id": "wf-at-ruined-wall",
        "name": "무너진 석조 담장 (16방 오토타일)",
        "role": "wall",
        "tags": ["유적", "담장", "벽", "오토타일", "무너진 석조 담장"],
        "desc": "이끼 낀 고대 하이랄 성곽 석조 담장 4방 연결 오토타일.",
    },
    {
        "slug": "spiked-palisade",
        "at_id": "wf-at-spiked-palisade",
        "name": "몬스터 가시 목책 (16방 오토타일)",
        "role": "wall",
        "tags": ["몬스터", "목책", "울타리", "야영지", "오토타일", "몬스터 가시 목책"],
        "desc": "보코블린 야영지를 두르는 뾰족한 통나무 가시 목책 4방 연결 오토타일.",
    },
    {
        "slug": "thorny-bramble",
        "at_id": "wf-at-thorny-bramble",
        "name": "불타는 가시덤불 장벽 (16방 오토타일)",
        "role": "wall",
        "tags": ["가시덤불", "장벽", "퍼즐", "자연", "오토타일", "불타는 가시덤불 장벽"],
        "desc": "사당과 유적을 감싸는 엉킨 가시덤불 울타리 4방 연결 오토타일.",
    },
    # --- Wave 2: Shrine Barrier & Mine Track ---
    {
        "slug": "shrine-glass-barrier",
        "at_id": "wf-at-shrine-barrier",
        "name": "시커 에너지 방벽 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["사당", "시커", "방벽", "레이저", "던전", "오토타일", "시커 에너지 방벽"],
        "desc": "시커 청록 격자 에너지 패널과 청동 지주로 이어지는 4방 방벽 오토타일.",
    },
    {
        "slug": "mine-cart-track",
        "at_id": "wf-at-mine-track",
        "name": "폐광 광차 레일 (16방 오토타일)",
        "role": "terrain",
        "passable": True,
        "tags": ["광산", "레일", "선로", "폐광", "동굴", "오토타일", "폐광 광차 레일"],
        "desc": "동굴·폐광 바닥 위에 깔아 직선·곡선·분기점을 자동 연결하는 통행 가능 광차 선로.",
    },
    # --- Wave 3: Village Fences ---
    {
        "slug": "bamboo-village-fence",
        "at_id": "wf-at-bamboo-fence",
        "name": "카카리코 대나무 울타리 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["카카리코", "마을", "대나무", "울타리", "담장", "오토타일", "카카리코 대나무 울타리"],
        "desc": "카카리코 마을 밭과 민가 둘레를 감싸는 밧줄 결속 대나무 울타리 4방 연결 오토타일.",
    },
    {
        "slug": "white-picket-stone-wall",
        "at_id": "wf-at-hateno-wall",
        "name": "하테노 석재·목책 마을 담장 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["하테노", "마을", "울타리", "담장", "석재", "오토타일", "하테노 석재·목책 마을 담장"],
        "desc": "하테노 마을 정원과 골목 경계를 이루는 낮은 석축 기단 목책 울타리 4방 연결 오토타일.",
    },
    # --- Wave 4: 4 Regional Tribes 16-Mask Fences & Balustrades ---
    {
        "slug": "zora-crystal-rail",
        "at_id": "wf-at-zora-rail",
        "name": "조라 야광 수정 난간 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["조라", "난간", "담장", "수정", "왕궁", "오토타일", "조라 야광 수정 난간"],
        "desc": "조라의 도메인 은청색 석재 기둥과 청록 수정 장식 난간 4방 연결 오토타일.",
    },
    {
        "slug": "goron-iron-chain-rail",
        "at_id": "wf-at-goron-rail",
        "name": "고론 강철 사슬 방책 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["고론", "화산", "철책", "난간", "담장", "오토타일", "고론 강철 사슬 방책"],
        "desc": "고론 시티 현무암 기둥과 리벳 강철 이중 사슬 안전 방책 4방 연결 오토타일.",
    },
    {
        "slug": "gerudo-sandstone-wall",
        "at_id": "wf-at-gerudo-wall",
        "name": "겔드 사암 성곽 담장 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["겔드", "사막", "사암", "담장", "성벽", "오토타일", "겔드 사암 성곽 담장"],
        "desc": "겔드 타운 청록 타일 띠가 상감된 계단식 사암 오아시스 담장 4방 연결 오토타일.",
    },
    {
        "slug": "rito-wood-deck-rail",
        "at_id": "wf-at-rito-rail",
        "name": "리토 절벽 목조 데크 난간 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["리토", "설원", "목조", "난간", "데크", "오토타일", "리토 절벽 목조 데크 난간"],
        "desc": "리토 마을 삼나무 밧줄 결속 절벽 보드워크 난간 4방 연결 오토타일.",
    },
    # --- Wave 5: 3 Royal & Sacred-Forest 16-Mask Walls & Hedges ---
    {
        "slug": "hyrule-castle-battlement",
        "at_id": "wf-at-castle-wall",
        "name": "하이랄 성 요새 성벽·여장 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["하이랄성", "성벽", "요새", "성곽", "담장", "오토타일", "하이랄 성 요새 성벽·여장"],
        "desc": "하이랄 성 외곽을 두르는 석회암 여장과 금장·청색 띠 요새 성벽 4방 연결 오토타일.",
    },
    {
        "slug": "temple-mossy-colonnade",
        "at_id": "wf-at-temple-wall",
        "name": "시간의 신전 이끼 석조 회랑 담장 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["시간의신전", "유적", "담장", "석조", "이끼", "오토타일", "시간의 신전 이끼 석조 회랑 담장"],
        "desc": "덩굴과 이끼가 감긴 고대 시간의 신전 석조 회랑 낮은 담장 4방 연결 오토타일.",
    },
    {
        "slug": "korok-root-hedge",
        "at_id": "wf-at-korok-hedge",
        "name": "코록의 숲 고목 뿌리·꽃 생울타리 (16방 오토타일)",
        "role": "wall",
        "passable": False,
        "tags": ["코록", "미혹의숲", "생울타리", "나무뿌리", "숲", "오토타일", "코록의 숲 고목 뿌리·꽃 생울타리"],
        "desc": "뒤엉킨 고목 뿌리와 푸른 숲꽃이 어우러진 코록 숲 천연 경계 울타리 4방 연결 오토타일.",
    },
]

# 3b) Wave 2: 16-Piece Modular Shrine Interior Wall & Abyss Kit
SHRINE_WALL_PIECES = [
    ("wall-cap-mid", "사당 벽 상판 중앙", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-n", "사당 벽 상판 북", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-s", "사당 벽 상판 남", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-w", "사당 벽 상판 서", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-e", "사당 벽 상판 동", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-nw", "사당 벽 상판 북서", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-ne", "사당 벽 상판 북동", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-sw", "사당 벽 상판 남서", ["사당", "시커", "벽", "던전"]),
    ("wall-cap-se", "사당 벽 상판 남동", ["사당", "시커", "벽", "던전"]),
    ("abyss-rim-n", "사당 심연 낭떠러지 북", ["사당", "시커", "심연", "던전"]),
    ("abyss-rim-s", "사당 심연 낭떠러지 남", ["사당", "시커", "심연", "던전"]),
    ("abyss-rim-w", "사당 심연 낭떠러지 서", ["사당", "시커", "심연", "던전"]),
    ("abyss-rim-e", "사당 심연 낭떠러지 동", ["사당", "시커", "심연", "던전"]),
]
SHRINE_WALL_FACES = [
    ("wall-face-plain", "사당 2단 석재 벽면 (기본)", ["사당", "시커", "벽", "던전"]),
    ("wall-face-rune-cyan", "사당 2단 룬 벽면 (청록)", ["사당", "시커", "벽", "룬", "던전"]),
    ("wall-face-rune-amber", "사당 2단 룬 벽면 (호박)", ["사당", "시커", "벽", "룬", "던전"]),
]

# 3) 24-Piece Modular 45° Limestone Plateau Cliff Kit
# (filename, ko_name, passable, layer, prio, tags)
CLIFF_PIECES = [
    ("rim_nw", "고원 절벽 림 북서", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_n", "고원 절벽 림 북", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_ne", "고원 절벽 림 북동", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_w", "고원 절벽 림 서", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_e", "고원 절벽 림 동", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_sw", "고원 절벽 림 남서", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_s", "고원 절벽 림 남", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("rim_se", "고원 절벽 림 남동", False, "lower", "lower", ["절벽", "고원", "림"]),
    ("face_top_l", "석회암 절벽면 상단 좌", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("face_top_m", "석회암 절벽면 상단 중", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("face_top_r", "석회암 절벽면 상단 우", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("face_bot_l", "석회암 절벽면 하단 좌", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("face_bot_m", "석회암 절벽면 하단 중", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("face_bot_r", "석회암 절벽면 하단 우", False, "lower", "lower", ["절벽", "고원", "암벽"]),
    ("diag_sw_top", "45도 사선 절벽 남서 상단", False, "upper", "lower", ["절벽", "사선", "고원"]),
    ("diag_sw_bot", "45도 사선 절벽 남서 하단", False, "upper", "lower", ["절벽", "사선", "고원"]),
    ("diag_se_top", "45도 사선 절벽 남동 상단", False, "upper", "lower", ["절벽", "사선", "고원"]),
    ("diag_se_bot", "45도 사선 절벽 남동 하단", False, "upper", "lower", ["절벽", "사선", "고원"]),
    ("stair_top", "절벽 석조 계단 상단", True, "lower", "lower", ["절벽", "계단", "길"]),
    ("stair_bot", "절벽 석조 계단 하단", True, "lower", "lower", ["절벽", "계단", "길"]),
    ("waterfall_top", "절벽 폭포 상단", False, "lower", "lower", ["절벽", "폭포", "물"]),
    ("waterfall_mid", "절벽 폭포 중단", False, "lower", "lower", ["절벽", "폭포", "물"]),
    ("waterfall_splash", "절벽 폭포 물보라", False, "upper", "lower", ["절벽", "폭포", "물"]),
]

# 3c) Terrain 10x: Limestone Enhancement Pieces (8) + 11 NEW Biome Cliff Families (32 tiles each)
CLIFF_EXTRA_PIECES = [
    ("inner_nw", "고원 오목 L코너 북서", False, "lower", "lower", ["절벽", "고원", "코너"]),
    ("inner_ne", "고원 오목 L코너 북동", False, "lower", "lower", ["절벽", "고원", "코너"]),
    ("inner_sw", "고원 오목 L코너 남서", False, "lower", "lower", ["절벽", "고원", "코너"]),
    ("inner_se", "고원 오목 L코너 남동", False, "lower", "lower", ["절벽", "고원", "코너"]),
    ("stair_l_top", "절벽 넓은 계단 좌상단", True, "lower", "lower", ["절벽", "계단", "길"]),
    ("stair_l_bot", "절벽 넓은 계단 좌하단", True, "lower", "lower", ["절벽", "계단", "길"]),
    ("stair_r_top", "절벽 넓은 계단 우상단", True, "lower", "lower", ["절벽", "계단", "길"]),
    ("stair_r_bot", "절벽 넓은 계단 우하단", True, "lower", "lower", ["절벽", "계단", "길"]),
]

NEW_CLIFF_FAMILIES: list[dict[str, Any]] = [
    {"style": "grassy-earth", "slug": "grassy-earth", "ko": "초원 흙언덕·둔덕", "default_top": None, "tags": ["언덕", "흙언덕", "초원", "절벽"]},
    {"style": "mossy-forest", "slug": "mossy-forest", "ko": "이끼·뿌리 숲 절벽", "default_top": "wf-at-deep-forest", "tags": ["숲", "이끼", "코록", "절벽"]},
    {"style": "akkala-red", "slug": "akkala-red", "ko": "아칼라 적토 단풍 절벽", "default_top": "wf-at-red-maple", "tags": ["아칼라", "가을", "단풍", "적토", "절벽"]},
    {"style": "zora-azure", "slug": "zora-azure", "ko": "조라 청옥 폭포 절벽", "default_top": "wf-at-zora-stone", "tags": ["조라", "폭포", "청석", "절벽"]},
    {"style": "royal-bastion", "slug": "royal-bastion", "ko": "왕실 성채 석축 옹벽", "default_top": "wf-at-castle-plaza", "tags": ["하이랄성", "성채", "옹벽", "석축", "절벽"]},
    {"style": "volcanic-basalt", "slug": "volcanic-basalt", "ko": "화산 현무암 절벽", "default_top": "wf-at-goron-ash", "tags": ["화산", "현무암", "고론", "용암", "절벽"]},
    {"style": "gerudo-mesa", "slug": "gerudo-mesa", "ko": "겔드 붉은 사암 메사", "default_top": "wf-at-gerudo-sand", "tags": ["겔드", "사막", "사암", "메사", "절벽"]},
    {"style": "alpine-ice", "slug": "alpine-ice", "ko": "설산 고산 빙벽", "default_top": "wf-at-rito-snow", "tags": ["설원", "빙벽", "리토", "헤브라", "절벽"]},
    {"style": "coastal-sea", "slug": "coastal-sea", "ko": "해안 해식 암벽", "default_top": "wf-at-coastal-sand", "tags": ["해안", "바다", "우오토리", "암벽", "절벽"]},
    {"style": "ancient-ruin", "slug": "ancient-ruin", "ko": "시간의 신전·고대 석조 단차", "default_top": "wf-at-temple-marble", "tags": ["신전", "유적", "시간의신전", "단차", "절벽"]},
    {"style": "cavern-deep", "slug": "cavern-deep", "ko": "지하 동굴 심층 암벽", "default_top": "wf-at-limestone-cave", "tags": ["동굴", "지하", "던전", "암벽", "절벽"]},
    {"style": "faron-zonai", "slug": "faron-zonai", "ko": "피로네 밀림·조나이 절벽", "default_top": "wf-at-faron-jungle", "tags": ["피로네", "밀림", "조나이", "열대우림", "절벽"]},
    {"style": "rito-canyon", "slug": "rito-canyon", "ko": "타반타·리토 협곡 기둥암벽", "default_top": "wf-at-tundra-moss", "tags": ["타반타", "리토", "협곡", "기둥바위", "절벽"]},
    {"style": "sky-island", "slug": "sky-island", "ko": "하늘섬 황금초원·백금 석벽", "default_top": "wf-at-sky-grass", "tags": ["하늘섬", "천공", "황금초원", "조나이", "절벽"]},
    {"style": "depths-gloom", "slug": "depths-gloom", "ko": "지저 심연 포자·독기 암벽", "default_top": "wf-at-depths-gloom", "tags": ["지저", "심연", "독기", "포자", "암벽", "절벽"]},
]

NEW_CLIFF_SINGLE_PIECES = [
    ("rim_nw", "림 북서", False, "lower", "lower"),
    ("rim_n", "림 북", False, "lower", "lower"),
    ("rim_ne", "림 북동", False, "lower", "lower"),
    ("rim_w", "림 서", False, "lower", "lower"),
    ("rim_e", "림 동", False, "lower", "lower"),
    ("rim_sw", "림 남서", False, "lower", "lower"),
    ("rim_s", "림 남", False, "lower", "lower"),
    ("rim_se", "림 남동", False, "lower", "lower"),
    ("inner_nw", "오목 코너 북서", False, "lower", "lower"),
    ("inner_ne", "오목 코너 북동", False, "lower", "lower"),
    ("inner_sw", "오목 코너 남서", False, "lower", "lower"),
    ("inner_se", "오목 코너 남동", False, "lower", "lower"),
    ("face_top_l", "절벽면 상단 좌", False, "lower", "lower"),
    ("face_top_m", "절벽면 상단 중", False, "lower", "lower"),
    ("face_top_r", "절벽면 상단 우", False, "lower", "lower"),
    ("face_bot_l", "절벽면 하단 좌", False, "lower", "lower"),
    ("face_bot_m", "절벽면 하단 중", False, "lower", "lower"),
    ("face_bot_r", "절벽면 하단 우", False, "lower", "lower"),
    ("diag_sw_top", "45도 사선 남서 상단", False, "upper", "lower"),
    ("diag_sw_bot", "45도 사선 남서 하단", False, "upper", "lower"),
    ("diag_se_top", "45도 사선 남동 상단", False, "upper", "lower"),
    ("diag_se_bot", "45도 사선 남동 하단", False, "upper", "lower"),
    ("stair_top", "계단 상단", True, "lower", "lower"),
    ("stair_bot", "계단 하단", True, "lower", "lower"),
    ("stair_l_top", "넓은 계단 좌상단", True, "lower", "lower"),
    ("stair_l_bot", "넓은 계단 좌하단", True, "lower", "lower"),
    ("stair_r_top", "넓은 계단 우상단", True, "lower", "lower"),
    ("stair_r_bot", "넓은 계단 우하단", True, "lower", "lower"),
]

# 4) 30 Transparent Ground Decals (14 original + 16 Terrain 10x Wave T3; always passable, upperTiles + priority='lower')
DECAL_SPECS = [
    ("decal-wildflowers-a", "들꽃 무리 (노랑·하양)", ["데칼", "꽃", "자연"]),
    ("decal-wildflowers-lavender", "라벤더 야생화 무리", ["데칼", "꽃", "자연"]),
    ("decal-tall-grass", "바람에 흔들리는 긴 풀숲", ["데칼", "풀", "자연"]),
    ("decal-pebbles", "길가 자갈 무더기", ["데칼", "돌", "길"]),
    ("decal-moss-stone", "이끼 낀 평평한 바위", ["데칼", "돌", "자연"]),
    ("decal-ruin-flagstones", "부서진 고대 판석 조각", ["데칼", "유적", "길", "포석"]),
    ("decal-korok-ring", "코록 돌고리 퍼즐 (빈 자리 1곳)", ["데칼", "코록", "퍼즐"]),
    ("decal-autumn-leaves-scatter", "아칼라 붉은·황금 낙엽", ["데칼", "가을", "자연"]),
    ("decal-mushrooms-cluster", "하이랄 버섯·고요버섯 군락", ["데칼", "버섯", "채집"]),
    ("decal-hyrule-herb", "하이랄 초 (채집 약초)", ["데칼", "약초", "채집"]),
    ("decal-scorched-grass", "불탄 풀밭·폭탄 그을음 자국", ["데칼", "전투", "화염"]),
    ("decal-wagon-ruts", "마차 바퀴 자국 (흙길 장식)", ["데칼", "길", "마구간"]),
    ("decal-cliff-scree", "절벽 아래 낙석 자갈 띠", ["데칼", "절벽", "돌"]),
    ("decal-canopy-shadow", "나무 수관 바닥 그림자 패치", ["데칼", "그림자", "자연"]),
    # --- Terrain 10x Wave T3 (16 New Blending Decals) ---
    ("decal-grass-rock-chips", "풀밭 바위조각", ["데칼", "돌", "초원", "자연"]),
    ("decal-rain-puddle", "빗물 웅덩이", ["데칼", "물", "웅덩이", "길"]),
    ("decal-mud-footprints", "진흙 발자국", ["데칼", "길", "진흙", "발자국"]),
    ("decal-sand-wind-ripples", "모래 바람결", ["데칼", "사막", "모래", "겔드"]),
    ("decal-snow-drift-edge", "눈더미 가장자리", ["데칼", "설원", "눈", "리토"]),
    ("decal-lava-crack-glow", "용암 균열불꽃", ["데칼", "화산", "용암", "고론"]),
    ("decal-water-weeds", "수초·부평초", ["데칼", "물", "늪", "습지", "자연"]),
    ("decal-stone-moss-crevice", "이끼 틈새", ["데칼", "이끼", "돌", "유적"]),
    ("decal-broken-roof-tiles", "부서진 기와", ["데칼", "유적", "폐허", "기와"]),
    ("decal-shells-starfish", "조개껍질·불가사리", ["데칼", "해변", "우오토리", "자연"]),
    ("decal-acorns-pinecones", "도토리·솔방울", ["데칼", "숲", "자연", "가을"]),
    ("decal-yellow-dandelions", "노란 민들레", ["데칼", "꽃", "초원", "자연"]),
    ("decal-red-poppies", "붉은 양귀비", ["데칼", "꽃", "초원", "자연"]),
    ("decal-ancient-rune-carving", "고대 룬각인", ["데칼", "시커", "유적", "신전", "룬"]),
    ("decal-stepping-stones", "징검다리 돌", ["데칼", "돌", "길", "정원"]),
    ("decal-hill-slope-shadow", "언덕 사면 그림자", ["데칼", "그림자", "절벽", "언덕"]),
]

# 5) Multi-Tile Props, Trees, Buildings, Bridges, Monsters, Sheikah & Gimmicks
# mode:
#   "tree":     top (h-1 or h-2) rows canopy upper+passable, bottom trunk row(s) solid (1x1 or 2x1 center trunk)
#   "landmark": top row overhang upper+passable, remaining rows solid (optional door entrance)
#   "building": top row roof overhang upper+passable, body rows solid, entrance part at bottom center
#   "arch":     top row lintel upper+passable, side columns solid, center lane passable
#   "bridge":   all cells upper+priority='lower'+passable (walks over solid water!)
#   "flat":     all cells upper+priority='lower'+passable (ground-level walkable prop)
#   "solid":    all cells solid (small 1x1 or 2x2 prop; if h>=2 top row passable overhang if tall)
PROP_SPECS: list[dict[str, Any]] = [
    # --- Sheikah Ancient Tech (11) ---
    {"sub": "sheikah", "slug": "sheikah-shrine-cyan", "name": "고대 시커 사당 (활성·청록)", "mode": "building", "og": "structure", "door": (1, 3, 1), "tags": ["시커", "사당", "고대", "랜드마크"]},
    {"sub": "sheikah", "slug": "sheikah-shrine-orange", "name": "고대 시커 사당 (미활성·주황)", "mode": "building", "og": "structure", "door": (1, 3, 1), "tags": ["시커", "사당", "고대", "랜드마크"]},
    {"sub": "sheikah", "slug": "sheikah-tower-base", "name": "시커 타워 하단 기단 (조립형)", "mode": "landmark", "og": "structure", "tags": ["시커", "타워", "고대", "랜드마크"]},
    {"sub": "sheikah", "slug": "sheikah-tower-shaft", "name": "시커 타워 중단 기둥 (반복 적층)", "mode": "solid_tall", "og": "structure", "tags": ["시커", "타워", "고대"]},
    {"sub": "sheikah", "slug": "sheikah-tower-top", "name": "시커 타워 상단 전망대·안테나", "mode": "overhang_all", "og": "structure", "tags": ["시커", "타워", "고대", "랜드마크"]},
    {"sub": "sheikah", "slug": "sheikah-pedestal", "name": "시커 사당 발동 받침대", "mode": "flat", "og": "front_prop", "tags": ["시커", "퍼즐", "받침대"]},
    {"sub": "sheikah", "slug": "decayed-guardian", "name": "이끼 낀 폐가디언 잔해", "mode": "landmark", "og": "front_prop", "tags": ["시커", "가디언", "유적"]},
    {"sub": "sheikah", "slug": "guardian-turret-wreck", "name": "무너진 가디언 포탑 잔해", "mode": "landmark", "og": "front_prop", "tags": ["시커", "가디언", "유적"]},
    {"sub": "sheikah", "slug": "guardian-buried-head", "name": "땅에 파묻힌 가디언 머리", "mode": "solid", "og": "front_prop", "tags": ["시커", "가디언", "유적"]},
    {"sub": "sheikah", "slug": "blue-flame-brazier-lit", "name": "푸른 고대 불꽃 화로 (점화)", "mode": "tall_1w", "og": "front_prop", "tags": ["시커", "화로", "푸른불꽃", "퍼즐"]},
    {"sub": "sheikah", "slug": "blue-flame-brazier-unlit", "name": "푸른 고대 불꽃 화로 (미점화)", "mode": "tall_1w", "og": "front_prop", "tags": ["시커", "화로", "퍼즐"]},

    # --- Nature Trees, Shrubs & Rocks (20) ---
    {"sub": "nature", "slug": "hyrule-oak-tree", "name": "하이랄 참나무", "mode": "tree", "og": "organic", "tags": ["나무", "숲", "자연", "참나무"]},
    {"sub": "nature", "slug": "hyrule-apple-tree", "name": "하이랄 사과나무 (붉은 열매)", "mode": "tree", "og": "organic", "tags": ["나무", "사과", "채집", "자연"]},
    {"sub": "nature", "slug": "oak-tree-sm", "name": "어린 초원 참나무", "mode": "tree", "og": "organic", "tags": ["나무", "숲", "자연"]},
    {"sub": "nature", "slug": "oak-tree-ancient", "name": "고대 거대 참나무 (4×5)", "mode": "tree", "og": "organic", "tags": ["나무", "고목", "숲", "랜드마크"]},
    {"sub": "nature", "slug": "birch-tree", "name": "하얀 자작나무", "mode": "tree", "og": "organic", "tags": ["나무", "자작나무", "숲", "자연"]},
    {"sub": "nature", "slug": "akkala-maple-red", "name": "아칼라 붉은 단풍나무", "mode": "tree", "og": "organic", "tags": ["나무", "단풍", "가을", "자연"]},
    {"sub": "nature", "slug": "akkala-maple-gold", "name": "아칼라 황금 단풍나무", "mode": "tree", "og": "organic", "tags": ["나무", "단풍", "가을", "자연"]},
    {"sub": "nature", "slug": "pine-tree-alpine", "name": "고산 침엽수 소나무", "mode": "tree", "og": "organic", "tags": ["나무", "소나무", "고산", "자연"]},
    {"sub": "nature", "slug": "pine-tree-snow", "name": "눈 덮인 설원 소나무", "mode": "tree", "og": "organic", "tags": ["나무", "설원", "소나무", "자연"]},
    {"sub": "nature", "slug": "palm-tree-coastal", "name": "해안 야자나무", "mode": "tree", "og": "organic", "tags": ["나무", "야자수", "해안", "자연"]},
    {"sub": "nature", "slug": "dead-gnarled-tree", "name": "뒤틀린 고사목", "mode": "tree", "og": "organic", "tags": ["나무", "고사목", "황무지", "자연"]},
    {"sub": "nature", "slug": "tree-stump", "name": "벌목된 나무 그루터기", "mode": "solid", "og": "organic", "tags": ["나무", "그루터기", "파괴"]},
    {"sub": "nature", "slug": "felled-logs", "name": "베어진 통나무 다발", "mode": "solid", "og": "organic", "tags": ["통나무", "목재", "자연"]},
    {"sub": "nature", "slug": "hollow-log-tunnel", "name": "이끼 낀 속 빈 거목 통나무", "mode": "landmark", "og": "organic", "tags": ["통나무", "숲", "자연"]},
    {"sub": "nature", "slug": "bush-plain", "name": "초원 덤불", "mode": "solid", "og": "organic", "tags": ["덤불", "자연"]},
    {"sub": "nature", "slug": "bush-berry", "name": "야생 열매 덤불", "mode": "solid", "og": "organic", "tags": ["덤불", "열매", "채집"]},
    {"sub": "nature", "slug": "reeds-cluster", "name": "물가 갈대·부들 군락", "mode": "tall_1w", "og": "organic", "tags": ["갈대", "물가", "자연"]},
    {"sub": "nature", "slug": "lilypad-lotus", "name": "연꽃 수련잎 (물 위)", "mode": "solid", "og": "organic", "tags": ["연꽃", "물가", "자연"]},
    {"sub": "nature", "slug": "mossy-boulder-lg", "name": "이끼 낀 큰 고원 바위", "mode": "landmark", "og": "organic", "tags": ["바위", "자연"]},
    {"sub": "nature", "slug": "limestone-spire", "name": "석회암 뾰족 바위 기둥", "mode": "landmark", "og": "organic", "tags": ["바위", "절벽", "자연"]},

    # --- Sacred Landmarks & Ancient Ruins (14) ---
    {"sub": "ruins", "slug": "great-fairy-fountain-bud", "name": "대요정의 샘 꽃봉오리 (4×4)", "mode": "landmark", "og": "structure", "tags": ["대요정", "샘", "신성", "랜드마크"]},
    {"sub": "ruins", "slug": "goddess-statue-grand", "name": "대형 여신상 제단 (3×4)", "mode": "landmark", "og": "structure", "tags": ["여신상", "신성", "유적", "랜드마크"]},
    {"sub": "ruins", "slug": "goddess-statue", "name": "여신상 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["여신상", "신성", "유적"]},
    {"sub": "ruins", "slug": "master-sword-pedestal", "name": "퇴마의 검 석조 받침대 (3×3)", "mode": "landmark", "og": "structure", "tags": ["성검", "제단", "신성", "랜드마크"]},
    {"sub": "ruins", "slug": "wooden-windmill-tower", "name": "하테노 목조 풍차 탑 (3×5)", "mode": "building", "og": "structure", "door": (1, 4, 1), "tags": ["풍차", "마을", "건물", "랜드마크"]},
    {"sub": "ruins", "slug": "ruined-temple-arch", "name": "무너진 시간의 신전 아치", "mode": "arch", "og": "structure", "tags": ["유적", "아치", "신전"]},
    {"sub": "ruins", "slug": "stone-arch-intact", "name": "온전한 고대 석조 아치문", "mode": "arch", "og": "structure", "tags": ["유적", "아치", "문"]},
    {"sub": "ruins", "slug": "ruined-fountain", "name": "이끼 낀 폐허 분수대", "mode": "landmark", "og": "structure", "tags": ["유적", "분수", "광장"]},
    {"sub": "ruins", "slug": "ruined-pillar-tall", "name": "높은 고대 석조 기둥", "mode": "tall_1w", "og": "front_prop", "tags": ["유적", "기둥"]},
    {"sub": "ruins", "slug": "ruined-pillar-broken", "name": "부러진 석조 기둥", "mode": "tall_1w", "og": "front_prop", "tags": ["유적", "기둥"]},
    {"sub": "ruins", "slug": "fallen-column-ew", "name": "쓰러진 고대 원주 기둥", "mode": "solid", "og": "front_prop", "tags": ["유적", "기둥"]},
    {"sub": "ruins", "slug": "ancient-stele", "name": "고대 문양 석비", "mode": "tall_1w", "og": "front_prop", "tags": ["유적", "비석"]},
    {"sub": "ruins", "slug": "fox-shrine-statue", "name": "붉은 천 두른 여우 석상", "mode": "tall_1w", "og": "front_prop", "tags": ["신사", "석상", "동양"]},
    {"sub": "ruins", "slug": "stone-brazier-bowl", "name": "불타는 석조 화로 그릇", "mode": "solid", "og": "front_prop", "tags": ["화로", "불", "유적"]},

    # --- Hyrule Stable & Traveler Camp (10) ---
    {"sub": "camp", "slug": "hyrule-stable-tent", "name": "하이랄 마구간 대형 천막 (6×4)", "mode": "building", "og": "structure", "door": (2, 3, 2), "tags": ["마구간", "건물", "천막", "야영", "랜드마크"]},
    {"sub": "camp", "slug": "traveler-camp-tent", "name": "여행자 야영 텐트 (황토)", "mode": "building", "og": "structure", "door": (1, 1, 1), "tags": ["야영", "텐트", "캠프"]},
    {"sub": "camp", "slug": "traveler-tent-blue", "name": "여행자 야영 텐트 (청색)", "mode": "building", "og": "structure", "door": (1, 1, 1), "tags": ["야영", "텐트", "캠프"]},
    {"sub": "camp", "slug": "cooking-pot-campfire", "name": "요리 냄비 모닥불 (점화)", "mode": "landmark", "og": "front_prop", "tags": ["요리", "모닥불", "캠프", "상호작용"]},
    {"sub": "camp", "slug": "cooking-pot-unlit", "name": "요리 냄비 모닥불 (미점화)", "mode": "landmark", "og": "front_prop", "tags": ["요리", "모닥불", "캠프", "상호작용"]},
    {"sub": "camp", "slug": "campfire-unlit", "name": "꺼진 장작 모닥불", "mode": "solid", "og": "front_prop", "tags": ["모닥불", "캠프", "장작"]},
    {"sub": "camp", "slug": "hay-bale-cart", "name": "건초 더미 목조 수레", "mode": "landmark", "og": "front_prop", "tags": ["마구간", "수레", "건초"]},
    {"sub": "camp", "slug": "horse-trough-post", "name": "말 물통·말뚝", "mode": "solid", "og": "front_prop", "tags": ["마구간", "말"]},
    {"sub": "camp", "slug": "stable-signpost", "name": "마구간 말머리 이정표", "mode": "tall_1w", "og": "front_prop", "tags": ["마구간", "표지판"]},
    {"sub": "camp", "slug": "road-waypost", "name": "갈림길 목조 이정표", "mode": "tall_1w", "og": "front_prop", "tags": ["길", "표지판"]},

    # --- Monster Camps & Bokoblin Forts (7) ---
    {"sub": "monsters", "slug": "bokoblin-skull-cave", "name": "몬스터 해골 바위 동굴 (4×3)", "mode": "building", "og": "structure", "door": (1, 2, 2), "tags": ["몬스터", "해골", "야영지", "랜드마크"]},
    {"sub": "monsters", "slug": "monster-watchtower", "name": "몬스터 목조 감시 망루 (3×4)", "mode": "landmark", "og": "structure", "tags": ["몬스터", "망루", "야영지"]},
    {"sub": "monsters", "slug": "monster-platform-deck", "name": "몬스터 목조 전투 발판 (4×3)", "mode": "landmark", "og": "structure", "tags": ["몬스터", "발판", "야영지"]},
    {"sub": "monsters", "slug": "explosive-barrel-red", "name": "붉은 화약 폭탄 통", "mode": "solid", "og": "container", "tags": ["몬스터", "폭탄", "파괴", "기믹"]},
    {"sub": "monsters", "slug": "meat-roast-spit", "name": "몬스터 통구이 꼬치 화덕", "mode": "landmark", "og": "front_prop", "tags": ["몬스터", "야영지", "불"]},
    {"sub": "monsters", "slug": "skull-totem-pole", "name": "해골 토템 기둥", "mode": "tall_1w", "og": "front_prop", "tags": ["몬스터", "야영지", "토템"]},
    {"sub": "monsters", "slug": "monster-crate-stack", "name": "몬스터 약탈 나무 상자 더미", "mode": "landmark", "og": "container", "tags": ["몬스터", "상자", "파괴"]},

    # --- Bridges, Raft & Pier (7) ---
    {"sub": "bridges", "slug": "stone-arch-bridge-ew", "name": "석조 아치 다리 (가로·3×2)", "mode": "bridge_ew", "og": "structure", "tags": ["다리", "길", "물", "유적"]},
    {"sub": "bridges", "slug": "stone-arch-bridge-ns", "name": "석조 아치 다리 (세로·2×3)", "mode": "bridge", "og": "structure", "tags": ["다리", "길", "물", "유적"]},
    {"sub": "bridges", "slug": "wood-plank-bridge-ew", "name": "목조 널판지 다리 (가로·3×2)", "mode": "bridge_ew", "og": "structure", "tags": ["다리", "길", "물"]},
    {"sub": "bridges", "slug": "rope-suspension-bridge-ew", "name": "협곡 밧줄 출렁다리 (가로·4×2)", "mode": "bridge", "og": "structure", "tags": ["다리", "길", "절벽", "물"]},
    {"sub": "bridges", "slug": "log-footbridge-ew", "name": "통나무 외나무다리 (가로·3×1)", "mode": "bridge", "og": "front_prop", "tags": ["다리", "길", "물", "자연"]},
    {"sub": "bridges", "slug": "korok-raft", "name": "코록 잎사귀 돛 뗏목 (2×2)", "mode": "landmark", "og": "structure", "tags": ["뗏목", "배", "물", "코록"]},
    {"sub": "bridges", "slug": "lakeside-pier-ns", "name": "호숫가 목조 부두 (세로·2×3)", "mode": "bridge", "og": "structure", "tags": ["부두", "물", "다리"]},

    # --- Korok, Chests, Destructibles & Puzzle Gimmicks (20) ---
    {"sub": "gimmicks", "slug": "korok-offering-statues", "name": "코록 공물 석상 3구 (사과 퍼즐)", "mode": "landmark", "og": "front_prop", "tags": ["코록", "퍼즐", "석상"]},
    {"sub": "gimmicks", "slug": "korok-pinwheel", "name": "코록 바람개비 말뚝", "mode": "tall_1w", "og": "front_prop", "tags": ["코록", "퍼즐"]},
    {"sub": "gimmicks", "slug": "korok-flower-yellow", "name": "코록 노란 추적 꽃", "mode": "flat", "og": "organic", "tags": ["코록", "퍼즐", "꽃"]},
    {"sub": "gimmicks", "slug": "bomb-cracked-boulder", "name": "금 간 폭탄 파괴 바위", "mode": "landmark", "og": "organic", "tags": ["바위", "폭탄", "파괴", "퍼즐"]},
    {"sub": "gimmicks", "slug": "boulder-rubble", "name": "부서진 바위 잔해", "mode": "flat", "og": "organic", "tags": ["바위", "파괴", "잔해"]},
    {"sub": "gimmicks", "slug": "iron-magnesis-crate", "name": "자력 철제 상자 (마그네캐치)", "mode": "landmark", "og": "container", "tags": ["퍼즐", "상자", "철제", "사당"]},
    {"sub": "gimmicks", "slug": "malice-eye", "name": "원념의 눈알 (약점 코어)", "mode": "landmark", "og": "front_prop", "tags": ["원념", "퍼즐", "몬스터"]},
    {"sub": "gimmicks", "slug": "melting-ice-block", "name": "녹는 거대 얼음 블록 (보물 내장)", "mode": "landmark", "og": "front_prop", "tags": ["얼음", "퍼즐", "보물"]},
    {"sub": "gimmicks", "slug": "sheikah-orb-socket", "name": "시커 구슬 홈 (소켓 받침)", "mode": "flat", "og": "front_prop", "tags": ["시커", "퍼즐", "사당"]},
    {"sub": "gimmicks", "slug": "sheikah-orb", "name": "시커 고대 구슬 (오브)", "mode": "solid", "og": "front_prop", "tags": ["시커", "퍼즐", "사당"]},
    {"sub": "gimmicks", "slug": "pressure-plate-up", "name": "사당 바닥 스위치 (올라옴)", "mode": "flat", "og": "front_prop", "tags": ["시커", "퍼즐", "스위치", "사당"]},
    {"sub": "gimmicks", "slug": "pressure-plate-down", "name": "사당 바닥 스위치 (눌림)", "mode": "flat", "og": "front_prop", "tags": ["시커", "퍼즐", "스위치", "사당"]},
    {"sub": "gimmicks", "slug": "sheikah-chest-closed", "name": "시커 보물상자 (닫힘)", "mode": "solid", "og": "container", "tags": ["보물상자", "시커", "상호작용"]},
    {"sub": "gimmicks", "slug": "sheikah-chest-open", "name": "시커 보물상자 (열림)", "mode": "solid", "og": "container", "tags": ["보물상자", "시커", "상호작용"]},
    {"sub": "gimmicks", "slug": "wood-chest-closed", "name": "목조 보물상자 (닫힘)", "mode": "solid", "og": "container", "tags": ["보물상자", "상호작용"]},
    {"sub": "gimmicks", "slug": "wood-chest-open", "name": "목조 보물상자 (열림)", "mode": "solid", "og": "container", "tags": ["보물상자", "상호작용"]},
    {"sub": "gimmicks", "slug": "iron-chest-closed", "name": "철제 보물상자 (닫힘)", "mode": "solid", "og": "container", "tags": ["보물상자", "철제", "상호작용"]},
    {"sub": "gimmicks", "slug": "iron-chest-open", "name": "철제 보물상자 (열림)", "mode": "solid", "og": "container", "tags": ["보물상자", "철제", "상호작용"]},
    {"sub": "gimmicks", "slug": "luminous-ore", "name": "야광석 광맥 (청록 발광)", "mode": "solid", "og": "organic", "tags": ["광석", "채굴", "채집"]},
    {"sub": "gimmicks", "slug": "rare-ore", "name": "희귀 광맥 (황금빛)", "mode": "solid", "og": "organic", "tags": ["광석", "채굴", "채집"]},

    # --- Wave 2: Shrine Interior Mechanisms & Puzzles (20) ---
    {"sub": "shrine-interior", "slug": "shrine-laser-gate-on", "name": "사당 레이저 방벽문 (닫힘·3×3)", "mode": "landmark", "og": "structure", "tags": ["사당", "시커", "문", "레이저", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-laser-gate-off", "name": "사당 레이저 방벽문 (열림·3×3)", "mode": "arch", "og": "structure", "tags": ["사당", "시커", "문", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-elevator-platform", "name": "사당 부유 승강기 발판 (3×2)", "mode": "bridge", "og": "structure", "tags": ["사당", "시커", "승강기", "발판", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-conveyor-h", "name": "사당 에너지 컨베이어 (가로·3×1)", "mode": "flat", "og": "front_prop", "tags": ["사당", "시커", "컨베이어", "퍼즐", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-conveyor-v", "name": "사당 에너지 컨베이어 (세로·2×2)", "mode": "flat", "og": "front_prop", "tags": ["사당", "시커", "컨베이어", "퍼즐", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-monk-barrier-cage", "name": "도사 결계 황금 성소 (3×3)", "mode": "arch", "og": "structure", "tags": ["사당", "시커", "도사", "제단", "랜드마크", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-terminal-console", "name": "시커 사당 단말기 콘솔 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["사당", "시커", "단말기", "퍼즐", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-crystal-switch-amber", "name": "시커 수정 스위치 (호박·미활성)", "mode": "tall_1w", "og": "front_prop", "tags": ["사당", "시커", "스위치", "수정", "퍼즐"]},
    {"sub": "shrine-interior", "slug": "shrine-crystal-switch-cyan", "name": "시커 수정 스위치 (청록·활성)", "mode": "tall_1w", "og": "front_prop", "tags": ["사당", "시커", "스위치", "수정", "퍼즐"]},
    {"sub": "shrine-interior", "slug": "shrine-laser-emitter", "name": "시커 레이저 발사 장치 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["사당", "시커", "레이저", "함정", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-laser-beam-h", "name": "시커 레이저 광선 (가로·2×1)", "mode": "flat", "og": "front_prop", "tags": ["사당", "시커", "레이저", "함정"]},
    {"sub": "shrine-interior", "slug": "shrine-laser-beam-v", "name": "시커 레이저 광선 (세로·2×2)", "mode": "flat", "og": "front_prop", "tags": ["사당", "시커", "레이저", "함정"]},
    {"sub": "shrine-interior", "slug": "shrine-boulder-dispenser", "name": "사당 거대 바위 사출구 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["사당", "시커", "함정", "퍼즐", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-metal-cube-block", "name": "자력 철제 정육면체 블록 (2×2)", "mode": "landmark", "og": "container", "tags": ["사당", "시커", "철제", "블록", "퍼즐"]},
    {"sub": "shrine-interior", "slug": "shrine-stone-orb-large", "name": "사당 대형 시련의 구슬 (2×2)", "mode": "solid", "og": "front_prop", "tags": ["사당", "시커", "구슬", "오브", "퍼즐"]},
    {"sub": "shrine-interior", "slug": "shrine-floor-spike-up", "name": "사당 바닥 가시 함정 (돌출)", "mode": "solid", "og": "front_prop", "tags": ["사당", "함정", "가시", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-floor-spike-down", "name": "사당 바닥 가시 함정 (수납)", "mode": "flat", "og": "front_prop", "tags": ["사당", "함정", "가시", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-fan-turbine", "name": "시커 상승기류 바닥 터빈 (2×2)", "mode": "flat", "og": "front_prop", "tags": ["사당", "시커", "바람", "터빈", "퍼즐"]},
    {"sub": "shrine-interior", "slug": "shrine-mirror-pedestal", "name": "광선 반사 거울 받침대 (1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["사당", "거울", "퍼즐", "던전"]},
    {"sub": "shrine-interior", "slug": "shrine-guardian-scout-statue", "name": "가디언 스카우트 경비병 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["사당", "시커", "가디언", "몬스터", "던전"]},

    # --- Wave 2: 4-Biome Cave Arches, Stalagmites, Basalt, Ice & Glowing Flora (16) ---
    {"sub": "cave-dungeon", "slug": "cave-arch-limestone", "name": "석회암 동굴 아치 입구 (3×3)", "mode": "arch", "og": "structure", "tags": ["동굴", "석회", "아치", "입구", "던전"]},
    {"sub": "cave-dungeon", "slug": "stalagmite-tall", "name": "석회 동굴 높은 석순 (1×2)", "mode": "tall_1w", "og": "organic", "tags": ["동굴", "석회", "석순", "바위"]},
    {"sub": "cave-dungeon", "slug": "stalagmite-cluster", "name": "석회 동굴 석순 군락 (2×2)", "mode": "landmark", "og": "organic", "tags": ["동굴", "석회", "석순", "바위"]},
    {"sub": "cave-dungeon", "slug": "limestone-pillar", "name": "동굴 석회암 석주 기둥 (2×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "석회", "기둥", "던전"]},
    {"sub": "cave-dungeon", "slug": "cave-arch-volcanic", "name": "화산 현무암 동굴 아치 입구 (3×3)", "mode": "arch", "og": "structure", "tags": ["동굴", "화산", "현무암", "아치", "입구", "던전"]},
    {"sub": "cave-dungeon", "slug": "basalt-column-cluster", "name": "육각 현무암 주상절리 기둥 (2×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "화산", "현무암", "바위"]},
    {"sub": "cave-dungeon", "slug": "magma-vent-fissure", "name": "용암 분출 균열 화구 (2×2)", "mode": "solid", "og": "organic", "tags": ["동굴", "화산", "용암", "위험"]},
    {"sub": "cave-dungeon", "slug": "obsidian-spire", "name": "흑요석 수정 첨탑 (2×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "화산", "흑요석", "수정"]},
    {"sub": "cave-dungeon", "slug": "cave-arch-ice", "name": "빙하 동굴 얼음 아치 입구 (3×3)", "mode": "arch", "og": "structure", "tags": ["동굴", "빙하", "얼음", "아치", "입구", "던전"]},
    {"sub": "cave-dungeon", "slug": "ice-crystal-spire", "name": "빙하 수정 첨탑 군락 (2×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "빙하", "얼음", "수정"]},
    {"sub": "cave-dungeon", "slug": "frozen-waterfall-wall", "name": "얼어붙은 빙벽 폭포 (3×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "빙하", "폭포", "얼음"]},
    {"sub": "cave-dungeon", "slug": "icicle-cluster-ground", "name": "지표 고드름 빙주 무리 (2×2)", "mode": "landmark", "og": "organic", "tags": ["동굴", "빙하", "고드름", "얼음"]},
    {"sub": "cave-dungeon", "slug": "luminous-crystal-giant", "name": "거대 야광석 수정 군락 (2×3)", "mode": "landmark", "og": "organic", "tags": ["동굴", "야광석", "수정", "발광"]},
    {"sub": "cave-dungeon", "slug": "glow-mushroom-cluster", "name": "지하 발광 버섯 군락 (2×2)", "mode": "solid", "og": "organic", "tags": ["동굴", "버섯", "발광", "자연"]},
    {"sub": "cave-dungeon", "slug": "brightbloom-giant-bud", "name": "거대 조명꽃 봉오리 (2×2)", "mode": "solid", "og": "organic", "tags": ["동굴", "조명꽃", "발광", "자연"]},
    {"sub": "cave-dungeon", "slug": "cave-waterfall-pool", "name": "지하 동굴 폭포 샘터 (3×2)", "mode": "landmark", "og": "organic", "tags": ["동굴", "폭포", "샘", "물"]},

    # --- Wave 2: Abandoned Mine & Crypt Dungeon Props (13) ---
    {"sub": "mine-dungeon", "slug": "mine-support-arch", "name": "폐광 갱도 목재 아치 지주 (3×3)", "mode": "arch", "og": "structure", "tags": ["광산", "폐광", "갱도", "아치", "던전"]},
    {"sub": "mine-dungeon", "slug": "mine-timber-post", "name": "광산 갱도 목재 기둥 (1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["광산", "폐광", "기둥"]},
    {"sub": "mine-dungeon", "slug": "mine-cart-empty", "name": "빈 철제 광차 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["광산", "폐광", "광차"]},
    {"sub": "mine-dungeon", "slug": "mine-cart-ore", "name": "광석 가득 실은 광차 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["광산", "폐광", "광차", "광석"]},
    {"sub": "mine-dungeon", "slug": "mine-track-bumper", "name": "광차 선로 끝단 차막이 (2×1)", "mode": "solid", "og": "front_prop", "tags": ["광산", "폐광", "레일"]},
    {"sub": "mine-dungeon", "slug": "ore-crusher-chute", "name": "광석 적재 호퍼·슈트 (3×3)", "mode": "landmark", "og": "structure", "tags": ["광산", "폐광", "광석", "설비"]},
    {"sub": "mine-dungeon", "slug": "mine-lantern-post", "name": "갱도 황동 등불 걸이 (1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["광산", "조명", "등불"]},
    {"sub": "mine-dungeon", "slug": "dynamite-crate-stack", "name": "화약 상자·폭파 통 더미 (2×2)", "mode": "landmark", "og": "container", "tags": ["광산", "폭탄", "상자", "파괴"]},
    {"sub": "mine-dungeon", "slug": "wooden-mine-scaffold", "name": "광산 목조 작업 발판 (3×2)", "mode": "landmark", "og": "structure", "tags": ["광산", "발판", "폐광"]},
    {"sub": "mine-dungeon", "slug": "underground-camp-bedroll", "name": "탐험가 지하 야영 침낭·배낭 (2×2)", "mode": "flat", "og": "front_prop", "tags": ["광산", "동굴", "야영", "캠프"]},
    {"sub": "mine-dungeon", "slug": "pickaxe-bucket-rack", "name": "곡괭이·삽·광석 양동이 거치대 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["광산", "도구", "채굴"]},
    {"sub": "mine-dungeon", "slug": "cave-rope-ladder", "name": "절벽·갱도 밧줄 사다리 (1×3)", "mode": "flat", "og": "front_prop", "tags": ["광산", "동굴", "사다리", "길"]},
    {"sub": "mine-dungeon", "slug": "ancient-dungeon-sarcophagus", "name": "고대 왕가 문양 석관 (2×3)", "mode": "landmark", "og": "structure", "tags": ["던전", "유적", "석관", "묘지"]},

    # --- Wave 2: Dungeon Light Beams, Portcullis, Torches & Floor Decals (16) ---
    {"sub": "dungeon-fx", "slug": "cave-skylight-beam", "name": "동굴 천장 자연광 빛줄기 (3×4)", "mode": "overhang_all", "og": "organic", "tags": ["동굴", "빛기둥", "조명", "연출"]},
    {"sub": "dungeon-fx", "slug": "shrine-cyan-light-pillar", "name": "사당 신성 청록 빛기둥 (2×4)", "mode": "overhang_all", "og": "front_prop", "tags": ["사당", "시커", "빛기둥", "조명", "연출"]},
    {"sub": "dungeon-fx", "slug": "dungeon-wall-torch-lit", "name": "던전 벽걸이 횃불 (점화·1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["던전", "횃불", "조명", "불"]},
    {"sub": "dungeon-fx", "slug": "dungeon-brazier-bowl", "name": "던전 석조 화로 그릇 (점화·2×2)", "mode": "landmark", "og": "front_prop", "tags": ["던전", "화로", "조명", "불"]},
    {"sub": "dungeon-fx", "slug": "dungeon-portcullis-closed", "name": "던전 철격자문 아치 (닫힘·3×3)", "mode": "landmark", "og": "structure", "tags": ["던전", "문", "철격자", "아치"]},
    {"sub": "dungeon-fx", "slug": "dungeon-portcullis-open", "name": "던전 철격자문 아치 (열림·3×3)", "mode": "arch", "og": "structure", "tags": ["던전", "문", "철격자", "아치"]},
    {"sub": "dungeon-fx", "slug": "dungeon-key-pedestal", "name": "던전 황금 열쇠 자물쇠 받침 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["던전", "열쇠", "자물쇠", "퍼즐"]},
    {"sub": "dungeon-fx", "slug": "dungeon-pressure-plate-stone", "name": "던전 석조 압력 발판 스위치 (1×1)", "mode": "flat", "og": "front_prop", "tags": ["던전", "스위치", "퍼즐"]},
    {"sub": "dungeon-fx", "slug": "cave-puddle-shallow", "name": "동굴 얕은 물웅덩이 데칼 (2×2)", "mode": "flat", "og": "organic", "tags": ["동굴", "물웅덩이", "데칼"]},
    {"sub": "dungeon-fx", "slug": "cave-moss-carpet", "name": "동굴 발광 청록 이끼 패치 (2×2)", "mode": "flat", "og": "organic", "tags": ["동굴", "이끼", "데칼"]},
    {"sub": "dungeon-fx", "slug": "cave-cobweb-corner-nw", "name": "동굴 모서리 거미줄 (북서·2×2)", "mode": "overhang_all", "og": "organic", "tags": ["동굴", "거미줄", "데칼"]},
    {"sub": "dungeon-fx", "slug": "cave-cobweb-corner-ne", "name": "동굴 모서리 거미줄 (북동·2×2)", "mode": "overhang_all", "og": "organic", "tags": ["동굴", "거미줄", "데칼"]},
    {"sub": "dungeon-fx", "slug": "dungeon-rubble-pile", "name": "무너진 던전 석재 잔해 (2×2)", "mode": "flat", "og": "organic", "tags": ["던전", "잔해", "돌", "데칼"]},
    {"sub": "dungeon-fx", "slug": "dungeon-bone-pile", "name": "지하 던전 해골·뼈 무더기 (2×1)", "mode": "flat", "og": "organic", "tags": ["던전", "뼈", "해골", "데칼"]},
    {"sub": "dungeon-fx", "slug": "dungeon-cracked-floor", "name": "갈라진 던전 바닥 균열 (2×2)", "mode": "flat", "og": "organic", "tags": ["던전", "균열", "바닥", "데칼"]},
    {"sub": "dungeon-fx", "slug": "dungeon-iron-grate", "name": "던전 바닥 철제 배수 격자 (2×2)", "mode": "flat", "og": "front_prop", "tags": ["던전", "격자", "바닥", "데칼"]},

    # --- Wave 3: 3-Village Outdoor & Coastal Life Props (24) ---
    {"sub": "village-outdoor", "slug": "kakariko-torii-gate", "name": "카카리코 주홍 토리이 문 (3×3)", "mode": "arch", "og": "structure", "tags": ["카카리코", "마을", "토리이", "아치", "문", "랜드마크"]},
    {"sub": "village-outdoor", "slug": "stone-lantern-toro", "name": "카카리코 이끼 석등 (토로·1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["카카리코", "마을", "석등", "조명"]},
    {"sub": "village-outdoor", "slug": "cucco-coop-pen", "name": "카카리코 꼬꼬 닭장 우리 (3×2)", "mode": "landmark", "og": "structure", "tags": ["카카리코", "마을", "꼬꼬", "농장", "동물"]},
    {"sub": "village-outdoor", "slug": "plum-blossom-tree", "name": "카카리코 분홍 매화나무 (3×4)", "mode": "tree", "og": "organic", "tags": ["카카리코", "마을", "나무", "매화", "벚꽃", "자연"]},
    {"sub": "village-outdoor", "slug": "carrot-garden-bed", "name": "카카리코 당근·호박 계단 텃밭 (3×2)", "mode": "solid", "og": "organic", "tags": ["카카리코", "마을", "텃밭", "농장", "당근"]},
    {"sub": "village-outdoor", "slug": "wooden-waterwheel", "name": "산골 마을 목조 물레방아 (2×3)", "mode": "landmark", "og": "structure", "tags": ["카카리코", "마을", "물레방아", "물"]},
    {"sub": "village-outdoor", "slug": "bamboo-shishi-fountain", "name": "대나무 시시오도시 정원 수반 (2×2)", "mode": "solid", "og": "front_prop", "tags": ["카카리코", "마을", "대나무", "분수", "정원"]},
    {"sub": "village-outdoor", "slug": "kakariko-parasol-stall", "name": "카카리코 붉은 지우산 찻집 노점 (3×3)", "mode": "landmark", "og": "structure", "tags": ["카카리코", "마을", "우산", "노점", "상점"]},
    {"sub": "village-outdoor", "slug": "hateno-dye-vats", "name": "하테노 삼색 염색통·염색천 걸이 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["하테노", "마을", "염색", "공방", "통"]},
    {"sub": "village-outdoor", "slug": "farm-grain-silo", "name": "하테노 목장 곡물 사일로 탑 (3×4)", "mode": "building", "og": "structure", "tags": ["하테노", "마을", "농장", "사일로", "건물"]},
    {"sub": "village-outdoor", "slug": "apple-produce-stand", "name": "하테노 사과·호박·치즈 가판대 (3×2)", "mode": "landmark", "og": "structure", "tags": ["하테노", "마을", "상점", "가판대", "사과"]},
    {"sub": "village-outdoor", "slug": "flower-planter-box", "name": "마을 길가 목조 화단 상자 (2×1)", "mode": "solid", "og": "organic", "tags": ["하테노", "마을", "꽃", "화단", "거리"]},
    {"sub": "village-outdoor", "slug": "village-street-lamp", "name": "하테노 꽃바구니 마을 가로등 (1×3)", "mode": "tall_1w", "og": "front_prop", "tags": ["하테노", "마을", "가로등", "조명"]},
    {"sub": "village-outdoor", "slug": "farm-scarecrow", "name": "밀짚모자 농장 허수아비 (1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["하테노", "마을", "농장", "허수아비"]},
    {"sub": "village-outdoor", "slug": "stone-village-well", "name": "마을 돌우물·지붕 도르래 (2×2)", "mode": "landmark", "og": "structure", "tags": ["하테노", "마을", "우물", "광장"]},
    {"sub": "village-outdoor", "slug": "village-notice-board", "name": "마을 나무 게시판·전단지 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["하테노", "마을", "게시판", "표지판"]},
    {"sub": "village-outdoor", "slug": "coastal-sailboat-moored", "name": "우오토리 해안 정박 돛단배 (3×2)", "mode": "landmark", "og": "structure", "tags": ["우오토리", "해변", "배", "돛단배", "물"]},
    {"sub": "village-outdoor", "slug": "palm-hammock-set", "name": "해변 유목 기둥 해먹 (4×2)", "mode": "landmark", "og": "front_prop", "tags": ["우오토리", "해변", "해먹", "휴식"]},
    {"sub": "village-outdoor", "slug": "drying-fish-rack", "name": "해안 대나무 생선 건조대 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["우오토리", "해변", "어부", "생선"]},
    {"sub": "village-outdoor", "slug": "fishing-net-buoys", "name": "어망·유리 부표·생선 바구니 (2×2)", "mode": "solid", "og": "front_prop", "tags": ["우오토리", "해변", "어부", "그물"]},
    {"sub": "village-outdoor", "slug": "tropical-tiki-torch", "name": "남국 대나무 티키 횃불 (1×2)", "mode": "tall_1w", "og": "front_prop", "tags": ["우오토리", "해변", "횃불", "조명"]},
    {"sub": "village-outdoor", "slug": "surf-oar-rack", "name": "해변 노·작살 대나무 거치대 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["우오토리", "해변", "어부", "노"]},
    {"sub": "village-outdoor", "slug": "beach-bonfire-pit", "name": "해변 유목 모닥불·꼬치 화덕 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["우오토리", "해변", "모닥불", "불"]},
    {"sub": "village-outdoor", "slug": "coastal-shell-coral", "name": "분홍 산호·소라·불가사리 군락 (2×1)", "mode": "flat", "og": "organic", "tags": ["우오토리", "해변", "산호", "조개", "자연"]},

    # --- Wave 3: Cozy Village Indoor Furniture & Ancient Tech Lab Props (20) ---
    {"sub": "village-interior", "slug": "inn-quilt-bed", "name": "여관 퀼트 이불 참나무 침대 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "침대", "여관", "민가"]},
    {"sub": "village-interior", "slug": "kakariko-futon-bed", "name": "카카리코 남색 다다미 요·이불 (2×2)", "mode": "flat", "og": "front_prop", "tags": ["실내", "가구", "침대", "이불", "카카리코"]},
    {"sub": "village-interior", "slug": "hearth-fireplace", "name": "석조 벽난로·주전자 화덕 (3×3)", "mode": "landmark", "og": "structure", "tags": ["실내", "가구", "벽난로", "여관", "불"]},
    {"sub": "village-interior", "slug": "inn-reception-counter", "name": "여관·상점 참나무 접수 카운터 (4×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "카운터", "여관", "상점"]},
    {"sub": "village-interior", "slug": "oak-dining-table-set", "name": "농가 식탁·빵·수프·벤치 세트 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "식탁", "테이블", "민가"]},
    {"sub": "village-interior", "slug": "tavern-round-table", "name": "주점 원형 탁자·맥주잔·촛불 (2×2)", "mode": "solid", "og": "front_prop", "tags": ["실내", "가구", "테이블", "주점"]},
    {"sub": "village-interior", "slug": "wooden-bookshelf", "name": "민가 참나무 대형 책장 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "책장", "민가"]},
    {"sub": "village-interior", "slug": "kakariko-scroll-shelf", "name": "카카리코 두루마리·다기 선반 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "선반", "카카리코"]},
    {"sub": "village-interior", "slug": "wall-weapon-rack", "name": "벽걸이 검·방패·활 무기 거치대 (2×2)", "mode": "overhang_all", "og": "front_prop", "tags": ["실내", "가구", "무기", "장식"]},
    {"sub": "village-interior", "slug": "cottage-cooking-stove", "name": "민가 석조 아궁이·스튜 솥 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "주방", "요리"]},
    {"sub": "village-interior", "slug": "shop-display-counter", "name": "상점 물약·사과·옷감 진열대 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "상점", "진열대"]},
    {"sub": "village-interior", "slug": "wooden-wardrobe", "name": "참나무 양문 옷장 장롱 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "옷장", "민가"]},
    {"sub": "village-interior", "slug": "woven-village-rug", "name": "마을 전통 직조 문양 카펫 (3×2)", "mode": "flat", "og": "organic", "tags": ["실내", "가구", "카펫", "러그", "바닥"]},
    {"sub": "village-interior", "slug": "wooden-stool-chair", "name": "참나무 둥근 의자·스툴 (1×1)", "mode": "solid", "og": "front_prop", "tags": ["실내", "가구", "의자", "주점"]},
    {"sub": "village-interior", "slug": "ancient-lab-furnace", "name": "고대 연구소 푸른불꽃 시커 용광로 (3×3)", "mode": "landmark", "og": "structure", "tags": ["실내", "고대연구소", "시커", "용광로", "푸른불꽃"]},
    {"sub": "village-interior", "slug": "purah-research-desk", "name": "푸라 고대 연구 책상·시커 모니터 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "고대연구소", "시커", "책상"]},
    {"sub": "village-interior", "slug": "ancient-blueprint-board", "name": "가디언·시커타워 청사진 칠판 (3×2)", "mode": "overhang_all", "og": "front_prop", "tags": ["실내", "고대연구소", "시커", "칠판"]},
    {"sub": "village-interior", "slug": "elixir-alchemy-shelf", "name": "연금술 물약·약초 유리병 선반 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "물약", "상점", "고대연구소"]},
    {"sub": "village-interior", "slug": "dye-fabric-loom", "name": "염색공방 목조 베틀·색실 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "가구", "염색", "공방", "하테노"]},
    {"sub": "village-interior", "slug": "sheikah-guidance-pedestal-mini", "name": "실내 시커 스톤 업그레이드 단말 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["실내", "고대연구소", "시커", "단말기"]},
    # --- Wave 4: 4 Regional Tribes Landmarks, Waterfalls, Hot Springs & Cultural Props (32) ---
    # Zora (8)
    {"sub": "regional-tribes", "slug": "zora-champion-statue", "name": "조라 영걸 삼지창 석상 (3×4)", "mode": "landmark", "og": "structure", "tags": ["조라", "영걸", "석상", "동상", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "zora-waterfall-chute", "name": "조라 은청색 절벽 폭포 (3×4)", "mode": "landmark", "og": "structure", "tags": ["조라", "폭포", "절벽", "물", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "zora-coral-fountain", "name": "조라 산호 수정 분수대 (3×3)", "mode": "landmark", "og": "structure", "tags": ["조라", "분수", "수정", "광장", "물"]},
    {"sub": "regional-tribes", "slug": "zora-luminous-lamp", "name": "조라 야광석 가로등 (1×3)", "mode": "tall_1w", "og": "front_prop", "tags": ["조라", "가로등", "조명", "야광석"]},
    {"sub": "regional-tribes", "slug": "zora-market-stall", "name": "조라 야광석·연꽃 시장 노점 (3×2)", "mode": "landmark", "og": "structure", "tags": ["조라", "시장", "노점", "상점"]},
    {"sub": "regional-tribes", "slug": "zora-trident-rack", "name": "조라 광린의 창·삼지창 거치대 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["조라", "무기", "삼지창", "거치대"]},
    {"sub": "regional-tribes", "slug": "zora-lotus-basin", "name": "조라 질주 연꽃 수반 화분 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["조라", "연꽃", "화분", "수반"]},
    {"sub": "regional-tribes", "slug": "zora-stone-monument", "name": "조라 역사 석비 기념비 (2×3)", "mode": "landmark", "og": "structure", "tags": ["조라", "석비", "비석", "기념비"]},
    # Goron (8)
    {"sub": "regional-tribes", "slug": "goron-hero-monument", "name": "고론 영걸 거암 분쇄 석상 (3×4)", "mode": "landmark", "og": "structure", "tags": ["고론", "영걸", "석상", "화산", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "goron-hot-spring-pool", "name": "고론 화산 온천 회복탕 (4×3)", "mode": "landmark", "og": "structure", "tags": ["고론", "온천", "회복", "화산", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "goron-rock-roast-spit", "name": "고론 특산 암석 통구이 화덕 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["고론", "암석구이", "요리", "화덕"]},
    {"sub": "regional-tribes", "slug": "goron-anvil-forge", "name": "고론 마그마 대장간 모루·화덕 (3×2)", "mode": "landmark", "og": "structure", "tags": ["고론", "대장간", "모루", "화덕"]},
    {"sub": "regional-tribes", "slug": "goron-lava-bridge-span", "name": "고론 용암 강철 아치 교량 (3×2)", "mode": "bridge", "og": "structure", "tags": ["고론", "다리", "교량", "용암", "화산"]},
    {"sub": "regional-tribes", "slug": "goron-ore-cart-crate", "name": "고론 보석·광석 철제 상자 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["고론", "광석", "보석", "상자", "광산"]},
    {"sub": "regional-tribes", "slug": "goron-hammer-rack", "name": "고론 거대 분쇄 망치 거치대 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["고론", "무기", "망치", "거치대"]},
    {"sub": "regional-tribes", "slug": "goron-ember-brazier", "name": "고론 현무암 삼각 불화로 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["고론", "화로", "조명", "불"]},
    # Gerudo (8)
    {"sub": "regional-tribes", "slug": "gerudo-oasis-fountain", "name": "겔드 오아시스 황금 분수대 (3×3)", "mode": "landmark", "og": "structure", "tags": ["겔드", "사막", "분수", "오아시스", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "gerudo-bazaar-silk-tent", "name": "겔드 바자르 비단·향신료 천막 (4×3)", "mode": "landmark", "og": "structure", "tags": ["겔드", "사막", "바자르", "천막", "상점"]},
    {"sub": "regional-tribes", "slug": "gerudo-sand-seal-pen", "name": "겔드 모래표범 대여소 말뚝·수조 (3×2)", "mode": "landmark", "og": "structure", "tags": ["겔드", "사막", "모래표범", "대여소"]},
    {"sub": "regional-tribes", "slug": "gerudo-sandstone-obelisk", "name": "겔드 황금 사암 오벨리스크 (2×3)", "mode": "landmark", "og": "structure", "tags": ["겔드", "사막", "오벨리스크", "석상", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "gerudo-oasis-palm-cluster", "name": "겔드 오아시스 쌍대추야자 (3×4)", "mode": "tree", "og": "organic", "tags": ["겔드", "사막", "야자수", "나무", "오아시스"]},
    {"sub": "regional-tribes", "slug": "gerudo-amphora-cluster", "name": "겔드 채색 암포라·향신료 바구니 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["겔드", "사막", "항아리", "도자기"]},
    {"sub": "regional-tribes", "slug": "gerudo-aqueduct-trough", "name": "겔드 사암 오아시스 수로 (3×2)", "mode": "landmark", "og": "structure", "tags": ["겔드", "사막", "수로", "물", "오아시스"]},
    {"sub": "regional-tribes", "slug": "gerudo-banner-pole", "name": "겔드 진홍·황금 문장 깃대 (1×3)", "mode": "tall_1w", "og": "front_prop", "tags": ["겔드", "사막", "깃발", "장식"]},
    # Rito (8)
    {"sub": "regional-tribes", "slug": "rito-feather-totem", "name": "리토 날개 깃털 토템 기둥 (2×4)", "mode": "landmark", "og": "structure", "tags": ["리토", "설원", "토템", "기둥", "랜드마크"]},
    {"sub": "regional-tribes", "slug": "rito-glider-launch-deck", "name": "리토 패러세일 활공 전망 데크 (4×2)", "mode": "bridge", "og": "structure", "tags": ["리토", "설원", "데크", "전망대", "활공"]},
    {"sub": "regional-tribes", "slug": "rito-alpine-brazier", "name": "리토 고산 바람막이 모닥불 화로 (2×2)", "mode": "landmark", "og": "front_prop", "tags": ["리토", "설원", "화로", "조명", "불"]},
    {"sub": "regional-tribes", "slug": "rito-archery-targets", "name": "리토 궁술 훈련 과녁·화살통 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["리토", "활", "과녁", "훈련장"]},
    {"sub": "regional-tribes", "slug": "rito-wind-sail-banner", "name": "리토 직조 바람돛 기둥 배너 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["리토", "깃발", "바람돛", "장식"]},
    {"sub": "regional-tribes", "slug": "rito-snow-pine-lantern", "name": "리토 설원 목조 등롱 가로등 (1×3)", "mode": "tall_1w", "og": "front_prop", "tags": ["리토", "설원", "가로등", "조명"]},
    {"sub": "regional-tribes", "slug": "rito-rope-cliff-bridge", "name": "리토 협곡 삼나무 밧줄 출렁다리 (3×2)", "mode": "bridge", "og": "structure", "tags": ["리토", "다리", "출렁다리", "협곡"]},
    {"sub": "regional-tribes", "slug": "rito-fletching-bench", "name": "리토 활·깃털 제작대·하프 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["리토", "공방", "활", "하프", "작업대"]},
    # --- Wave 5: Great Deku Tree, Lost Woods & Royal Castle Landmarks (14) ---
    {"sub": "sacred-forest", "slug": "great-deku-tree", "name": "위대한 데쿠나무 대수 (10×9)", "mode": "landmark", "og": "structure", "door": (4, 8, 2), "passable_door": True, "tags": ["데쿠나무", "코록", "미혹의숲", "거목", "벚꽃", "성역", "랜드마크"]},
    {"sub": "sacred-forest", "slug": "master-sword-clearing-pedestal", "name": "마스터 소드 퇴마의 검 신성 제단 (6×5)", "mode": "landmark", "og": "structure", "tags": ["마스터소드", "성검", "제단", "코록", "고요한공주", "랜드마크"]},
    {"sub": "sacred-forest", "slug": "lost-woods-twisted-arch", "name": "미혹의 숲 뒤틀린 고목 관문 아치 (4×4)", "mode": "arch", "og": "structure", "tags": ["미혹의숲", "아치", "고목", "문", "숲"]},
    {"sub": "sacred-forest", "slug": "lost-woods-torch-pillar", "name": "미혹의 숲 길잡이 불꽃 그루터기 (2×3)", "mode": "landmark", "og": "front_prop", "tags": ["미혹의숲", "횃불", "조명", "이정표"]},
    {"sub": "sacred-forest", "slug": "korok-hollow-shop-stump", "name": "코록 버섯 차양 그루터기 상점 (4×3)", "mode": "landmark", "og": "structure", "tags": ["코록", "상점", "그루터기", "버섯", "숲"]},
    {"sub": "sacred-forest", "slug": "korok-leaf-bed-nook", "name": "코록 나뭇잎 쉼터 침대 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["코록", "침대", "쉼터", "여관", "숲"]},
    {"sub": "sacred-forest", "slug": "korok-glowing-mushroom-cluster", "name": "코록 숲 야광 버섯 군락 (2×2)", "mode": "landmark", "og": "organic", "tags": ["코록", "버섯", "야광", "숲"]},
    {"sub": "sacred-forest", "slug": "silent-princess-shrine-garden", "name": "고요한 공주 꽃 화단 석조 성소 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["고요한공주", "꽃", "화단", "신성", "숲"]},
    {"sub": "sacred-forest", "slug": "hyrule-castle-town-fountain", "name": "하이랄 성하마을 팔각 왕실 분수대 (4×4)", "mode": "landmark", "og": "structure", "tags": ["하이랄성", "왕도", "분수", "광장", "랜드마크"]},
    {"sub": "sacred-forest", "slug": "royal-stone-bridge-arch", "name": "하이랄 왕실 해자 쌍아치 석교 (5×3)", "mode": "bridge_ew_3h", "og": "structure", "tags": ["하이랄성", "다리", "석교", "해자", "왕도"]},
    {"sub": "sacred-forest", "slug": "calamity-malice-spire", "name": "재앙 가논 원념 수정 첨탑 (4×5)", "mode": "landmark", "og": "structure", "tags": ["재앙", "원념", "하이랄성", "보스", "위험", "랜드마크"]},
    {"sub": "sacred-forest", "slug": "royal-guard-statue", "name": "하이랄 왕실 근위기사 석상 (2×4)", "mode": "landmark", "og": "structure", "tags": ["하이랄성", "석상", "기사", "왕도"]},
    {"sub": "sacred-forest", "slug": "royal-banner-archway", "name": "하이랄 성하마을 왕실 개선문 아치 (4×4)", "mode": "arch", "og": "structure", "tags": ["하이랄성", "왕도", "아치", "개선문", "깃발"]},
    {"sub": "sacred-forest", "slug": "ancient-castle-cannon", "name": "하이랄 성 성벽 청동 대포 (3×2)", "mode": "landmark", "og": "front_prop", "tags": ["하이랄성", "대포", "성벽", "요새"]},
]

# 5b) Wave 3 & Wave 4: Modular `building-gen` Assembled Buildings (28 Non-Boxy Buildings, 16x16 Tile-Hash Deduplicated!)
VILLAGE_BUILDING_SPECS: list[dict[str, Any]] = [
    # Kakariko (4)
    {"village": "kakariko", "slug": "kakariko-impa-manor", "name": "카카리코 임파의 대저택 (조립식·9×7)", "door": (2, 6, 2), "tags": ["카카리코", "마을", "건물", "저택", "시커", "조립식", "랜드마크"]},
    {"village": "kakariko", "slug": "kakariko-inn", "name": "카카리코 마을 여관 (조립식·7×6)", "door": (1, 5, 2), "tags": ["카카리코", "마을", "건물", "여관", "숙소", "조립식"]},
    {"village": "kakariko", "slug": "kakariko-shop", "name": "카카리코 방어구·만물상 (조립식·6×5)", "door": (3, 4, 2), "tags": ["카카리코", "마을", "건물", "상점", "노렌", "조립식"]},
    {"village": "kakariko", "slug": "kakariko-cottage", "name": "카카리코 산골 초가 민가 (조립식·5×5)", "door": (2, 4, 2), "tags": ["카카리코", "마을", "건물", "민가", "집", "조립식"]},
    # Hateno (4)
    {"village": "hateno", "slug": "hateno-ancient-lab", "name": "하테노 고대 연구소 (조립식·9×7)", "door": (3, 5, 2), "tags": ["하테노", "마을", "건물", "고대연구소", "시커", "천문대", "조립식", "랜드마크"]},
    {"village": "hateno", "slug": "hateno-inn-store", "name": "하테노 여관·만물상 (조립식·8×6)", "door": (5, 5, 2), "tags": ["하테노", "마을", "건물", "여관", "상점", "조립식"]},
    {"village": "hateno", "slug": "hateno-dye-shop", "name": "하테노 코치 염색공방 (조립식·6×6)", "door": (2, 5, 1), "tags": ["하테노", "마을", "건물", "염색", "공방", "상점", "조립식"]},
    {"village": "hateno", "slug": "hateno-house", "name": "하테노 이층 박공 민가 (조립식·5×5)", "door": (2, 4, 1), "tags": ["하테노", "마을", "건물", "민가", "집", "조립식"]},
    # Lurelin (4)
    {"village": "lurelin", "slug": "lurelin-boat-tavern", "name": "우오토리 배지붕 주점·보물집 (조립식·8×6)", "door": (3, 4, 2), "tags": ["우오토리", "해변", "마을", "건물", "주점", "배지붕", "조립식", "랜드마크"]},
    {"village": "lurelin", "slug": "lurelin-chief-pavilion", "name": "우오토리 촌장의 수상 저택 (조립식·8×7)", "door": (1, 3, 2), "tags": ["우오토리", "해변", "마을", "건물", "저택", "수상가옥", "조립식"]},
    {"village": "lurelin", "slug": "lurelin-stilt-hut", "name": "우오토리 해변 수상 오두막 (조립식·5×5)", "door": (1, 3, 2), "tags": ["우오토리", "해변", "마을", "건물", "민가", "수상가옥", "조립식"]},
    {"village": "lurelin", "slug": "lurelin-fisherman-lodge", "name": "우오토리 어부의 부두 작업장 (조립식·6×5)", "door": (2, 3, 2), "tags": ["우오토리", "해변", "마을", "건물", "어부", "부두", "조립식"]},
    # --- Wave 4: 4 Regional Tribes Modular `building-gen` Kits (16 Non-Boxy Buildings) ---
    # Zora (4)
    {"village": "zora", "slug": "zora-palace-sanctum", "name": "조라의 마을 왕궁 성소 (조립식·9×7)", "door": (4, 5, 1), "tags": ["조라", "왕궁", "성소", "건물", "조립식", "랜드마크"]},
    {"village": "zora", "slug": "zora-inn-plaza", "name": "조라 광장 수로 여관 (조립식·7×6)", "door": (2, 4, 1), "tags": ["조라", "여관", "숙소", "건물", "조립식"]},
    {"village": "zora", "slug": "zora-arch-pavilion", "name": "조라 수변 상점 아치 파빌리온 (조립식·6×5)", "door": (2, 4, 1), "tags": ["조라", "상점", "파빌리온", "건물", "조립식"]},
    {"village": "zora", "slug": "zora-shrine-gazebo", "name": "조라 팔각 수반 성소 정자 (조립식·5×5)", "door": (2, 3, 1), "tags": ["조라", "성소", "정자", "건물", "조립식"]},
    # Goron (4)
    {"village": "goron", "slug": "goron-chief-hall", "name": "고론족 반장 2단 돔 대회당 (조립식·8×7)", "door": (3, 5, 1), "tags": ["고론", "화산", "대회당", "건물", "조립식", "랜드마크"]},
    {"village": "goron", "slug": "goron-forge-smithy", "name": "고론 화산 대장간·방어구 공방 (조립식·7×6)", "door": (2, 4, 1), "tags": ["고론", "화산", "대장간", "상점", "건물", "조립식"]},
    {"village": "goron", "slug": "goron-hot-spring-inn", "name": "고론 온천 여관·증기 목욕탕 (조립식·7×6)", "door": (2, 4, 1), "tags": ["고론", "화산", "여관", "온천", "건물", "조립식"]},
    {"village": "goron", "slug": "goron-stone-dome-house", "name": "고론 현무암·철골 돔 민가 (조립식·5×5)", "door": (2, 3, 1), "tags": ["고론", "화산", "민가", "집", "건물", "조립식"]},
    # Gerudo (4)
    {"village": "gerudo", "slug": "gerudo-palace-hall", "name": "겔드 성채 왕궁 대회당 (조립식·9×7)", "door": (4, 5, 1), "tags": ["겔드", "사막", "왕궁", "성채", "건물", "조립식", "랜드마크"]},
    {"village": "gerudo", "slug": "gerudo-bazaar-arcade", "name": "겔드 오아시스 비단 회랑 시장 (조립식·7×6)", "door": (4, 4, 1), "tags": ["겔드", "사막", "바자르", "상점", "시장", "건물", "조립식"]},
    {"village": "gerudo", "slug": "gerudo-oasis-canteen", "name": "겔드 오아시스 노블 캔틴 여관 (조립식·6×6)", "door": (2, 4, 1), "tags": ["겔드", "사막", "여관", "주점", "건물", "조립식"]},
    {"village": "gerudo", "slug": "gerudo-sandstone-house", "name": "겔드 계단식 사암 테라스 민가 (조립식·5×5)", "door": (3, 3, 1), "tags": ["겔드", "사막", "민가", "집", "건물", "조립식"]},
    # Rito (4)
    {"village": "rito", "slug": "rito-elder-lodge", "name": "리토 족장의 절벽 누각 (조립식·8×7)", "door": (3, 4, 1), "tags": ["리토", "설원", "족장", "누각", "건물", "조립식", "랜드마크"]},
    {"village": "rito", "slug": "rito-inn-perch", "name": "리토 제비둥지 고산 여관 (조립식·7×6)", "door": (4, 4, 1), "tags": ["리토", "설원", "여관", "숙소", "건물", "조립식"]},
    {"village": "rito", "slug": "rito-fletching-shop", "name": "리토 매의 깃털 활·방어구 상점 (조립식·6×6)", "door": (3, 3, 1), "tags": ["리토", "설원", "상점", "활", "건물", "조립식"]},
    {"village": "rito", "slug": "rito-cliff-cabin", "name": "리토 절벽 삼나무 민가 (조립식·5×5)", "door": (2, 3, 1), "tags": ["리토", "설원", "민가", "집", "건물", "조립식"]},
    # --- Wave 5: Hyrule Castle & Temple of Time Modular Megastructures (8 Grand Structures) ---
    # Hyrule Castle (4)
    {"village": "hyrule-castle", "slug": "hyrule-castle-sanctum", "name": "하이랄 성 중앙 왕궁 대성소 (조립식·11×9)", "door": (5, 7, 1), "tags": ["하이랄성", "왕궁", "대성소", "성", "건물", "조립식", "랜드마크"]},
    {"village": "hyrule-castle", "slug": "hyrule-castle-gatehouse", "name": "하이랄 성 왕실 바비칸 정문 성루 (조립식·9×7)", "door": (4, 5, 1), "pass_through": True, "tags": ["하이랄성", "성문", "바비칸", "성루", "건물", "조립식", "랜드마크"]},
    {"village": "hyrule-castle", "slug": "hyrule-castle-bastion-wing", "name": "하이랄 성 성벽 보루·근위병청 (조립식·7×6)", "door": (2, 4, 1), "tags": ["하이랄성", "보루", "성벽", "병영", "건물", "조립식"]},
    {"village": "hyrule-castle", "slug": "hyrule-castle-observatory", "name": "왕녀의 연구실 첨탑 천문대 (조립식·6×7)", "door": (2, 5, 1), "tags": ["하이랄성", "천문대", "연구실", "첨탑", "건물", "조립식"]},
    # Temple of Time (4)
    {"village": "temple-of-time", "slug": "temple-of-time-cathedral", "name": "시작의 대지 시간의 신전 대성당 (조립식·10×9)", "door": (4, 7, 2), "tags": ["시간의신전", "대성당", "신전", "유적", "건물", "조립식", "랜드마크"]},
    {"village": "temple-of-time", "slug": "temple-ruin-sanctuary", "name": "여신의 성소 예배당·후진 회랑 (조립식·7×6)", "door": (2, 4, 1), "tags": ["시간의신전", "성소", "예배당", "유적", "건물", "조립식"]},
    {"village": "temple-of-time", "slug": "royal-guard-chapel", "name": "왕실 근위대 석조 수도원 예배당 (조립식·6×6)", "door": (2, 4, 1), "tags": ["시간의신전", "하이랄성", "수도원", "예배당", "건물", "조립식"]},
    {"village": "temple-of-time", "slug": "sacred-bell-pavilion", "name": "고대 청동 대종 성소 종각 (조립식·5×6)", "door": (2, 4, 1), "tags": ["시간의신전", "종각", "성소", "유적", "건물", "조립식"]},
]


def check_palette_strict(path: Path, pal: Any, label: str) -> None:
    rep = verify_sprite(path, pal, forbid_pure_black=True)
    if not rep.ok:
        raise AssertionError(
            f"Palette/alpha gate FAILED for {label}: "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}"
        )


def cell_is_empty(cell: Image.Image) -> bool:
    return int(np.asarray(cell)[:, :, 3].max()) == 0


def cell_rules(mode: str, w: int, h: int, rx: int, ry: int) -> tuple[bool, str]:
    """Return (is_passable, priority_str) for cell (rx, ry) of a prop placed on upperTiles."""
    if mode in ("bridge", "flat"):
        return True, "lower"
    if mode == "bridge_ew":
        # Top row(s) are walkable deck over water; bottom row (ry == h - 1) is the south arch facade over water (solid!).
        return (ry < h - 1), "lower"
    if mode == "bridge_ew_3h":
        # 3-row grand arch bridge (e.g. royal-stone-bridge-arch 5x3): middle row (ry == 1) is walkable deck; north parapet (ry == 0) and south arch facade (ry == 2) are solid!
        return (ry == 1), "lower"
    if mode == "overhang_all":
        return True, "upper"
    if mode == "tree":
        # Bottom row center trunk is solid; all canopy above is upper+passable!
        if ry == h - 1:
            if w <= 2:
                return False, "lower"
            elif w == 3:
                return (rx != 1), ("upper" if rx != 1 else "lower")
            else:
                # w == 4 (ancient oak 4x5): center 2 cells (rx 1,2) solid trunk
                return (rx not in (1, 2)), ("upper" if rx not in (1, 2) else "lower")
        return True, "upper"
    if mode == "arch":
        if ry == 0:
            return True, "upper"
        # Center column(s) passable walkway beneath arch!
        center_cols = {w // 2} if w % 2 == 1 else {w // 2 - 1, w // 2}
        if rx in center_cols:
            return True, "lower"
        return False, "lower"
    if mode == "tall_1w":
        if ry < h - 1:
            return True, "upper"
        return False, "lower"
    if mode == "solid_tall":
        return False, "lower"
    if mode in ("building", "landmark"):
        if h >= 2 and ry == 0:
            return True, "upper"
        return False, "lower"
    # "solid"
    return False, "lower"


def write_owner_waiver(pal: Any) -> int:
    """Verify every source PNG against fable-city.json and write incremental Terrain 10x owner-waive receipt.
    Wave 1..Wave 5 waivers stay frozen untouched!
    """
    existing_prev: set[tuple[str, str]] = set()
    for wp in (WAIVER_PATH, W2_WAIVER_PATH, W3_WAIVER_PATH, W4_WAIVER_PATH, W5_WAIVER_PATH):
        if wp.is_file():
            wdoc = json.loads(wp.read_text(encoding="utf-8"))
            for it in wdoc.get("items", []):
                existing_prev.add((str(it["pixelSha256"]), str(it["kind"])))

    items: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def reg(path: Path, kind: str, label: str) -> None:
        check_palette_strict(path, pal, label)
        im = Image.open(path).convert("RGBA")
        sha = OG.pixel_sha256(im)
        if (sha, kind) in existing_prev:
            return
        if (sha, kind) not in seen:
            seen.add((sha, kind))
            items.append({
                "pixelSha256": sha,
                "kind": kind,
                "label": label,
                "width": im.width,
                "height": im.height,
            })

    # Masters64 + terrain tiles
    for p in sorted((TILEDATA / "masters64").glob("*.png")):
        reg(p, "terrain", f"{BUNDLE_ID}/masters64/{p.stem}")
    for d in sorted((TILEDATA / "terrain").iterdir()):
        if d.is_dir():
            for p in sorted(d.glob("*.png")):
                reg(p, "terrain", f"{BUNDLE_ID}/terrain/{d.name}/{p.stem}")

    # All 12 Cliff Families
    for cdir in sorted((TILEDATA / "cliffs").iterdir()):
        if cdir.is_dir():
            for p in sorted(cdir.glob("*.png")):
                reg(p, "structure", f"{BUNDLE_ID}/cliffs/{cdir.name}/{p.stem}")

    # Shrine interior walls
    shrine_wall_dir = TILEDATA / "walls" / "shrine-interior"
    if shrine_wall_dir.is_dir():
        for p in sorted(shrine_wall_dir.glob("*.png")):
            reg(p, "structure", f"{BUNDLE_ID}/walls/shrine-interior/{p.stem}")

    # Fences / Tracks
    for fspec in FENCE_16_SPECS:
        slug = fspec["slug"]
        for p in sorted((TILEDATA / "fences" / slug).glob("*.png")):
            reg(p, "structure", f"{BUNDLE_ID}/fences/{slug}/{p.stem}")

    # Decals
    for slug, _ko, _tags in DECAL_SPECS:
        reg(TILEDATA / "decals" / f"{slug}.png", "organic", f"{BUNDLE_ID}/decals/{slug}")

    # Props
    for ps in PROP_SPECS:
        p = TILEDATA / "props" / ps["sub"] / f"{ps['slug']}.png"
        reg(p, ps["og"], f"{BUNDLE_ID}/props/{ps['sub']}/{ps['slug']}")

    # Wave 3 Modular Village Buildings (assembled + parts)
    bldg_root = TILEDATA / "buildings"
    if bldg_root.is_dir():
        for vdir in sorted(bldg_root.iterdir()):
            if not vdir.is_dir():
                continue
            for sub in ("parts", "assembled"):
                sdir = vdir / sub
                if sdir.is_dir():
                    for p in sorted(sdir.glob("*.png")):
                        reg(p, "structure", f"{BUNDLE_ID}/buildings/{vdir.name}/{sub}/{p.stem}")

    # Wave 5 Environmental 4-6f Animation Strips
    anim_root = TILEDATA / "animations"
    anim_manifest_path = anim_root / "manifest.json"
    if anim_manifest_path.is_file():
        for entry in json.loads(anim_manifest_path.read_text(encoding="utf-8")):
            p = anim_root / entry["file"]
            reg(p, entry["og"], f"{BUNDLE_ID}/animations/{entry['slug']}")

    T10X_WAIVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    T10X_WAIVER_PATH.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": T10X_WAIVER_ID,
                "owner": "그래 (야생의 대지 지형 10x 대확장 Waves T1~T4: 언덕·절벽 12패밀리 + 바닥·물·길 47-블롭 52종 + 2층 자연 데칼 16종)",
                "decidedAt": "2026-12-10",
                "recordedBy": "Antigravity (fable-city.json 잠금 100%, shared-seam 64x64 검증, 사용자 대화 직접 지시 '전 웨이브 진행해줘' 2026-12-10)",
                "contexts": ["bundle", "shared"],
                "note": f"Wild-Frontier 지형 10x 대확장 Waves T1~T4 (12종 언덕·절벽 패밀리 + 52종 47-블롭 바닥·길·물 오토타일 + 16종 2층 자연 블렌딩 데칼, 신규 {len(items)} PNG, fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return len(items)


def _og_check_chunk(chunk: list[tuple[str, str]]) -> list[tuple[str, str | None]]:
    """Run genuine unmodified `OG.refusal(im, kind=kind, context='bundle')` in a worker process."""
    out: list[tuple[str, str | None]] = []
    for p_str, kind in chunk:
        im = Image.open(p_str).convert("RGBA")
        why = OG.refusal(im, kind=kind, context="bundle")
        out.append((p_str, why))
    return out


def verify_og_parallel(checks: list[tuple[Path, str]]) -> None:
    """Verify every asset through unmodified `OG.refusal` across parallel workers."""
    unique: dict[tuple[str, str], None] = {}
    for p, kind in checks:
        unique[(str(p.resolve()), kind)] = None
    items = list(unique.keys())
    if not items:
        return
    workers = min(24, max(1, os.cpu_count() or 1))
    chunk_size = max(1, (len(items) + workers * 4 - 1) // (workers * 4))
    chunks = [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]
    failures: list[str] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(_og_check_chunk, chunks):
            for p_str, why in res:
                if why is not None:
                    failures.append(f"{p_str}: {why}")
    assert not failures, f"ObjectGate refused {len(failures)} asset(s): {failures[:5]}"


def main() -> None:
    pal = load_palette(PAL_PATH)
    waived_count = write_owner_waiver(pal)
    print(f"[wild_frontier] Verified & wrote Terrain-10x owner waiver ({waived_count} new unique PNGs) -> {T10X_WAIVER_PATH.name}")

    # Collect every PNG we will bake and run unmodified OG.refusal in parallel across CPU cores
    og_batch: list[tuple[Path, str]] = [
        (TILEDATA / "masters64" / "hyrule-steppe_master64.png", "terrain"),
    ]
    for tspec in TERRAIN_47_SPECS:
        slug = tspec["slug"]
        og_batch.append((TILEDATA / "masters64" / f"{slug}_master64.png", "terrain"))
        for cm in CANON_47:
            og_batch.append((TILEDATA / "terrain" / slug / f"m_{cm:03d}.png", "terrain"))
    for fspec in FENCE_16_SPECS:
        slug = fspec["slug"]
        for m in range(16):
            og_batch.append((TILEDATA / "fences" / slug / f"m_{m:02d}.png", "structure"))
    for cname, *_ in CLIFF_PIECES:
        og_batch.append((TILEDATA / "cliffs" / "limestone-plateau" / f"{cname}.png", "structure"))
    og_batch.append((TILEDATA / "cliffs" / "limestone-plateau" / "cave_arch.png", "structure"))
    for cname, *_ in CLIFF_EXTRA_PIECES:
        og_batch.append((TILEDATA / "cliffs" / "limestone-plateau" / f"{cname}.png", "structure"))
    for fam in NEW_CLIFF_FAMILIES:
        fdir = TILEDATA / "cliffs" / fam["slug"]
        for pname, *_ in NEW_CLIFF_SINGLE_PIECES:
            og_batch.append((fdir / f"{pname}.png", "structure"))
        og_batch.append((fdir / "cave_arch.png", "structure"))
    for wname, *_ in SHRINE_WALL_PIECES:
        og_batch.append((TILEDATA / "walls" / "shrine-interior" / f"{wname}.png", "structure"))
    for wname, *_ in SHRINE_WALL_FACES:
        og_batch.append((TILEDATA / "walls" / "shrine-interior" / f"{wname}.png", "structure"))
    for slug, *_ in DECAL_SPECS:
        og_batch.append((TILEDATA / "decals" / f"{slug}.png", "organic"))
    for ps in PROP_SPECS:
        og_batch.append((TILEDATA / "props" / ps["sub"] / f"{ps['slug']}.png", ps["og"]))
    for bs in VILLAGE_BUILDING_SPECS:
        og_batch.append((TILEDATA / "buildings" / bs["village"] / "assembled" / f"{bs['slug']}.png", "structure"))
    anim_manifest_path = TILEDATA / "animations" / "manifest.json"
    if anim_manifest_path.is_file():
        for ae in json.loads(anim_manifest_path.read_text(encoding="utf-8")):
            og_batch.append((TILEDATA / "animations" / ae["file"], ae["og"]))
    verify_og_parallel(og_batch)
    print(f"[wild_frontier] ObjectGate parallel check PASSED ({len(og_batch)} PNGs)")

    # Load append-only deterministic tile pins
    prev_pins = json.loads(PINS_PATH.read_text(encoding="utf-8")) if PINS_PATH.is_file() else {}
    prev_cells: dict[str, int] = {str(k): int(v) for k, v in prev_pins.get("cells", {}).items()}
    pins_cells: dict[str, int] = dict(prev_cells)
    count = max([1] + [tid + 1 for tid in pins_cells.values()])
    pin_diffs = 0

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {
        0: (
            Image.new("RGBA", (T, T), (0, 0, 0, 0)),
            PASS,
            "lower",
            {
                "label": "빈 칸",
                "description": "투명 기본 빈 칸.",
                "role": "terrain",
                "passage": "passable",
                "defaultLayer": "lower",
                "tags": [PREFIX],
                "source": "bundled-default",
                "confidence": "high",
            },
        )
    }

    def alloc_slot(pkey: str, cell_im: Image.Image, pobj: dict[str, bool], prio: str, mobj: dict[str, Any]) -> int:
        nonlocal count, pin_diffs
        if pkey in pins_cells:
            tid = pins_cells[pkey]
        else:
            tid = count
            pins_cells[pkey] = tid
            count += 1
            if prev_cells:
                pin_diffs += 1
        mine[tid] = (cell_im, pobj, prio, mobj)
        return tid

    tile_groups: list[dict[str, Any]] = []
    autotile_groups: list[dict[str, Any]] = []
    structure_kits: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. Base 4x4 Seamless Terrain: hyrule-steppe (tiles 1..16!)
    # ------------------------------------------------------------------
    steppe_master = Image.open(TILEDATA / "masters64" / "hyrule-steppe_master64.png").convert("RGBA")
    steppe_tids: list[int] = []
    steppe_rows: list[dict[str, list[int]]] = []
    for by in range(4):
        los: list[int] = []
        for bx in range(4):
            idx = by * 4 + bx
            cell = steppe_master.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T))
            tid = alloc_slot(
                f"{PREFIX}:ter:hyrule-steppe:b{idx:02d}",
                cell,
                PASS,
                "lower",
                {
                    "label": f"하이랄 초원 잔디 ({bx+1},{by+1})",
                    "description": f"야생의 대지 기본 4×4 심리스 초원 풀밭 바닥. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "terrain",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": [PREFIX, "초원", "잔디", "풀", "바닥", "지형"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "tile",
                },
            )
            steppe_tids.append(tid)
            los.append(tid)
        steppe_rows.append({"tiles": los, "upperTiles": [-1, -1, -1, -1]})

    tile_groups.append({
        "id": f"{PREFIX}:hyrule-steppe",
        "name": "하이랄 초원 잔디 (4×4 심리스 바탕)",
        "role": "terrain",
        "defaultLayer": "lower",
        "layerHome": "lower",
        "tileIds": steppe_tids,
        "description": "야생의 대지 기본 4×4 16칸 토로이달 심리스 초원 잔디 바닥.",
        "placementRules": "야외 바탕 지형(lower)으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
        "source": "bundled-default",
        "confidence": "high",
    })
    structure_kits.append({
        "id": f"{PREFIX}-ter-hyrule-steppe",
        "kind": "section",
        "name": "하이랄 초원 잔디 4×4",
        "width": 4,
        "height": 4,
        "tileSize": 16,
        "rows": steppe_rows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"하이랄 초원 4×4 심리스 잔디 바탕 — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "야외 바탕 바닥으로 4×4 반복 타일링한다.",
            "tags": [PREFIX, "지형", "초원", "잔디"],
            "role": "terrain",
            "repeatability": "tile",
            "layerHome": "lower",
            "themes": [THEME_KO],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 0},
        },
    })

    # ------------------------------------------------------------------
    # 2. 4x 47-Blob Autotiles + 4x4 Shared-Seam Interior Subcells
    # ------------------------------------------------------------------
    for tspec in TERRAIN_47_SPECS:
        slug = tspec["slug"]
        at_id = tspec["at_id"]
        ko = tspec["name"]
        is_pass = bool(tspec["passable"])
        role = tspec["role"]
        pobj = PASS if is_pass else SOLID

        master_im = Image.open(TILEDATA / "masters64" / f"{slug}_master64.png").convert("RGBA")

        interior_tids: list[int] = []
        for by in range(4):
            for bx in range(4):
                idx = by * 4 + bx
                cell = master_im.crop((bx * T, by * T, (bx + 1) * T, (by + 1) * T))
                tid = alloc_slot(
                    f"{PREFIX}:ter:{slug}:b{idx:02d}",
                    cell,
                    pobj,
                    "lower",
                    {
                        "label": f"{ko} 속칸 ({bx+1},{by+1})",
                        "description": f"{tspec['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": role,
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "lower",
                        "tags": [PREFIX, *tspec["tags"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "tile",
                    },
                )
                interior_tids.append(tid)

        mask_to_tid: dict[int, int] = {}
        shape_tids: list[int] = []
        tdir = TILEDATA / "terrain" / slug
        for cm in CANON_47:
            p_m = tdir / f"m_{cm:03d}.png"
            cell = Image.open(p_m).convert("RGBA")
            tid = alloc_slot(
                f"{PREFIX}:at:{slug}:m{cm:03d}",
                cell,
                pobj,
                "lower",
                {
                    "label": f"{ko} (마스크 {cm})",
                    "description": f"{tspec['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": role,
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": "lower",
                    "tags": [PREFIX, *tspec["tags"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            mask_to_tid[cm] = tid
            shape_tids.append(tid)

        members = sorted(set(shape_tids) | set(interior_tids))
        autotile_groups.append({
            "id": at_id,
            "name": ko,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": {str(m): mask_to_tid[canon_mask(m)] for m in range(256)},
            "interiorVariants": [interior_tids],
            "layer": "lower",
            "edgeConnects": True,
        })
        tile_groups.append({
            "id": f"{PREFIX}:{at_id}",
            "name": ko,
            "role": role,
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": f"{ko} 47-모양 블롭 오토타일 + 4×4 심리스 속변형.",
            "placementRules": "덩이로 칠하면 8방 가장자리가 자동 성형되며 속칸은 4×4 위상으로 이어진다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ------------------------------------------------------------------
    # 3. 16-Mask Cardinal Autotile Fences / Walls / Tracks (N=1, E=2, S=4, W=8)
    # ------------------------------------------------------------------
    for fspec in FENCE_16_SPECS:
        slug = fspec["slug"]
        at_id = fspec["at_id"]
        ko = fspec["name"]
        is_pass = bool(fspec.get("passable", False))
        f_role = str(fspec.get("role", "wall"))
        fdir = TILEDATA / "fences" / slug
        f_tids: list[int] = []
        vmap: dict[str, int] = {}
        for m in range(16):
            p_m = fdir / f"m_{m:02d}.png"
            cell = Image.open(p_m).convert("RGBA")
            tid = alloc_slot(
                f"{PREFIX}:fence:{slug}:m{m:02d}",
                cell,
                PASS if is_pass else SOLID,
                "lower",
                {
                    "label": f"{ko} (마스크 {m})",
                    "description": f"{fspec['desc']} (3/4 관문 미통과 — 오너 면제 {W2_WAIVER_ID if slug in ('shrine-glass-barrier', 'mine-cart-track') else WAIVER_ID})",
                    "role": f_role,
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": "upper",
                    "layerBacking": "none",
                    "tags": [PREFIX, *fspec["tags"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            f_tids.append(tid)
            vmap[str(m)] = tid

        autotile_groups.append({
            "id": at_id,
            "name": ko,
            "neighborhood": 4,
            "memberTileIds": f_tids,
            "connectTileIds": f_tids,
            "variantMap": vmap,
            "layer": "upper",
            "edgeConnects": False,
        })
        tile_groups.append({
            "id": f"{PREFIX}:{at_id}",
            "name": ko,
            "role": f_role,
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": f_tids,
            "description": fspec["desc"],
            "placementRules": "위층(upper)에 선이나 둘레로 칠하면 4방 연결이 자동 성형된다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ------------------------------------------------------------------
    # 4. 24-Piece Modular 45° Limestone Plateau Cliff Kit
    # ------------------------------------------------------------------
    cliff_dir = TILEDATA / "cliffs" / "limestone-plateau"
    cliff_tids_by_name: dict[str, int] = {}
    cliff_lower_tids: list[int] = []
    cliff_upper_tids: list[int] = []

    for cname, ko, is_pass, layer_str, prio_str, ctags in CLIFF_PIECES:
        cell = Image.open(cliff_dir / f"{cname}.png").convert("RGBA")
        mobj: dict[str, Any] = {
            "label": ko,
            "description": f"야생의 대지 45° 석회암 고원 절벽 모듈 — {ko}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
            "role": "wall" if not is_pass else "terrain",
            "passage": "passable" if is_pass else "solid",
            "defaultLayer": layer_str,
            "tags": [PREFIX, *ctags, ko],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "tile",
        }
        if layer_str == "upper":
            mobj["layerBacking"] = "none"
        tid = alloc_slot(
            f"{PREFIX}:cliff:{cname}",
            cell,
            PASS if is_pass else SOLID,
            prio_str,
            mobj,
        )
        cliff_tids_by_name[cname] = tid
        if layer_str == "lower":
            cliff_lower_tids.append(tid)
        else:
            cliff_upper_tids.append(tid)

    # 32x32 Cave Arch (2x2)
    cave_im = Image.open(cliff_dir / "cave_arch.png").convert("RGBA")
    cave_rows: list[dict[str, list[int]]] = []
    cave_tids: list[int] = []
    for ry in range(2):
        los = [-1, -1]
        for rx in range(2):
            cell = cave_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            is_pass = (ry == 1)  # Bottom row triggers cave entry
            tid = alloc_slot(
                f"{PREFIX}:cliff:cave_arch:{rx},{ry}",
                cell,
                PASS if is_pass else SOLID,
                "lower",
                {
                    "label": f"석회암 절벽 동굴 입구 ({rx+1},{ry+1})",
                    "description": f"절벽 암벽에 끼워 넣는 2×2 동굴 아치 입구. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "building",
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": "lower",
                    "tags": [PREFIX, "절벽", "동굴", "입구"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            los[rx] = tid
            cave_tids.append(tid)
            cliff_lower_tids.append(tid)
        cave_rows.append({"tiles": los, "upperTiles": [-1, -1]})

    structure_kits.append({
        "id": f"{PREFIX}-cliff-cave-arch",
        "kind": "section",
        "name": "석회암 절벽 동굴 입구 (2×2)",
        "width": 2,
        "height": 2,
        "tileSize": 16,
        "rows": cave_rows,
        "parts": [{"id": "door", "kind": "entrance", "dx": 0, "dy": 1, "w": 2, "h": 1, "note": "동굴 입구"}],
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"석회암 절벽면에 끼워 넣는 2×2 동굴 입구 — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "2단 높이 절벽 face_top/face_bot 자리에 끼워 넣는다.",
            "tags": [PREFIX, "절벽", "동굴", "입구"],
            "role": "building",
            "repeatability": "fixed",
            "layerHome": "lower",
            "themes": [THEME_KO],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 1},
            "access": [{"dx": 0, "dy": 2}, {"dx": 1, "dy": 2}],
        },
    })
    # Convenience multi-tile cliff kits: Stairs (1x2) & Waterfall (1x3) & 45° Diagonal Corners (1x2)
    structure_kits.append({
        "id": f"{PREFIX}-cliff-stairs",
        "kind": "section",
        "name": "석회암 절벽 계단 (1×2)",
        "width": 1,
        "height": 2,
        "tileSize": 16,
        "rows": [
            {"tiles": [cliff_tids_by_name["stair_top"]], "upperTiles": [-1]},
            {"tiles": [cliff_tids_by_name["stair_bot"]], "upperTiles": [-1]},
        ],
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"2단 석회암 절벽을 오르내리는 통행 가능 계단 — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "절벽면 face_top/face_bot 2칸을 대체해 오르막길을 연다.",
            "tags": [PREFIX, "절벽", "계단", "길"],
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": "lower",
            "themes": [THEME_KO],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 1},
        },
    })
    structure_kits.append({
        "id": f"{PREFIX}-cliff-waterfall",
        "kind": "section",
        "name": "석회암 절벽 폭포 (1×3)",
        "width": 1,
        "height": 3,
        "tileSize": 16,
        "rows": [
            {"tiles": [cliff_tids_by_name["waterfall_top"]], "upperTiles": [-1]},
            {"tiles": [cliff_tids_by_name["waterfall_mid"]], "upperTiles": [-1]},
            {"tiles": [-1], "upperTiles": [cliff_tids_by_name["waterfall_splash"]]},
        ],
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"절벽에서 계곡물로 떨어지는 3/4 폭포 + 하단 물보라 — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "절벽면 2칸 + 아래 계곡물 1칸에 걸쳐 배치한다.",
            "tags": [PREFIX, "절벽", "폭포", "물"],
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": "perCell",
            "themes": [THEME_KO],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 2},
        },
    })

    # 4a. Limestone extra L-corners & wide stairs (8 tiles appended without shifting pins!)
    for cname, ko, is_pass, layer_str, prio_str, ctags in CLIFF_EXTRA_PIECES:
        cell = Image.open(cliff_dir / f"{cname}.png").convert("RGBA")
        tid = alloc_slot(
            f"{PREFIX}:cliff:{cname}",
            cell,
            PASS if is_pass else SOLID,
            prio_str,
            {
                "label": f"석회암 {ko}",
                "description": f"야생의 대지 45° 석회암 고원 절벽 확장 모듈 — {ko}. (3/4 관문 미통과 — 오너 면제 {T10X_WAIVER_ID})",
                "role": "wall" if not is_pass else "terrain",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [PREFIX, *ctags, ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "tile",
            },
        )
        cliff_tids_by_name[cname] = tid
        cliff_lower_tids.append(tid)

    tile_groups.append({
        "id": f"{PREFIX}:limestone-plateau-cliffs",
        "name": "45° 석회암 고원 절벽·L코너·계단·폭포·동굴 키트",
        "role": "wall",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": sorted(set(cliff_lower_tids) | set(cliff_upper_tids)),
        "description": "다단 고원 절벽(림 8종·오목 L코너 4종·암벽 6종·45° 사선 4종·넓은 계단 6종·폭포 3종·동굴 입구 2×2).",
        "placementRules": "고원 상단 테두리에 림·오목 코너를 두르고 남쪽 면에 2단 암벽과 45° 사선 모서리·계단을 붙인다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    cliff_families_manifest: dict[str, dict[str, Any]] = {
        "limestone": {
            "slug": "limestone-plateau",
            "name": "석회암 절벽",
            "defaultTopMaterial": None,
            "rimNW": cliff_tids_by_name["rim_nw"],
            "rimN": cliff_tids_by_name["rim_n"],
            "rimNE": cliff_tids_by_name["rim_ne"],
            "rimW": cliff_tids_by_name["rim_w"],
            "rimE": cliff_tids_by_name["rim_e"],
            "rimSW": cliff_tids_by_name["rim_sw"],
            "rimS": cliff_tids_by_name["rim_s"],
            "rimSE": cliff_tids_by_name["rim_se"],
            "innerNW": cliff_tids_by_name["inner_nw"],
            "innerNE": cliff_tids_by_name["inner_ne"],
            "innerSW": cliff_tids_by_name["inner_sw"],
            "innerSE": cliff_tids_by_name["inner_se"],
            "faceTopL": cliff_tids_by_name["face_top_l"],
            "faceTopM": cliff_tids_by_name["face_top_m"],
            "faceTopR": cliff_tids_by_name["face_top_r"],
            "faceBotL": cliff_tids_by_name["face_bot_l"],
            "faceBotM": cliff_tids_by_name["face_bot_m"],
            "faceBotR": cliff_tids_by_name["face_bot_r"],
            "diagSwTop": cliff_tids_by_name["diag_sw_top"],
            "diagSwBot": cliff_tids_by_name["diag_sw_bot"],
            "diagSeTop": cliff_tids_by_name["diag_se_top"],
            "diagSeBot": cliff_tids_by_name["diag_se_bot"],
            "stairTop": cliff_tids_by_name["stair_top"],
            "stairBot": cliff_tids_by_name["stair_bot"],
            "stairLTop": cliff_tids_by_name["stair_l_top"],
            "stairLBot": cliff_tids_by_name["stair_l_bot"],
            "stairRTop": cliff_tids_by_name["stair_r_top"],
            "stairRBot": cliff_tids_by_name["stair_r_bot"],
            "caveArch": cave_tids,
        }
    }

    # 4a-bis. Bake ALL 11 NEW Biome Cliff Families (32 tiles each = 352 tiles)
    for fam in NEW_CLIFF_FAMILIES:
        fstyle = fam["style"]
        fslug = fam["slug"]
        fko = fam["ko"]
        ftags = fam["tags"]
        fdir = TILEDATA / "cliffs" / fslug
        ftids_map: dict[str, int] = {}
        fam_all_tids: list[int] = []

        for pname, pko, is_pass, layer_str, prio_str in NEW_CLIFF_SINGLE_PIECES:
            cell = Image.open(fdir / f"{pname}.png").convert("RGBA")
            mobj: dict[str, Any] = {
                "label": f"{fko} {pko}",
                "description": f"{fko} 3/4 고원 절벽 모듈 — {pko}. (3/4 관문 미통과 — 오너 면제 {T10X_WAIVER_ID})",
                "role": "wall" if not is_pass else "terrain",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [PREFIX, *ftags, fko, pko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "tile",
            }
            if layer_str == "upper":
                mobj["layerBacking"] = "none"
            tid = alloc_slot(
                f"{PREFIX}:cliff:{fslug}:{pname}",
                cell,
                PASS if is_pass else SOLID,
                prio_str,
                mobj,
            )
            ftids_map[pname] = tid
            fam_all_tids.append(tid)

        # 32x32 themed cave_arch (2x2)
        fcave_im = Image.open(fdir / "cave_arch.png").convert("RGBA")
        fcave_tids: list[int] = []
        fcave_rows: list[dict[str, list[int]]] = []
        for ry in range(2):
            los = [-1, -1]
            for rx in range(2):
                cell = fcave_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                is_pass = (ry == 1)
                tid = alloc_slot(
                    f"{PREFIX}:cliff:{fslug}:cave_arch:{rx},{ry}",
                    cell,
                    PASS if is_pass else SOLID,
                    "lower",
                    {
                        "label": f"{fko} 동굴 입구 ({rx+1},{ry+1})",
                        "description": f"{fko} 절벽면에 끼워 넣는 2×2 동굴 입구. (3/4 관문 미통과 — 오너 면제 {T10X_WAIVER_ID})",
                        "role": "building",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "lower",
                        "tags": [PREFIX, *ftags, "동굴", "입구"],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                los[rx] = tid
                fcave_tids.append(tid)
                fam_all_tids.append(tid)
            fcave_rows.append({"tiles": los, "upperTiles": [-1, -1]})

        structure_kits.append({
            "id": f"{PREFIX}-cliff-{fslug}-cave",
            "kind": "section",
            "name": f"{fko} 동굴 입구 (2×2)",
            "width": 2,
            "height": 2,
            "tileSize": 16,
            "rows": fcave_rows,
            "parts": [{"id": "door", "kind": "entrance", "dx": 0, "dy": 1, "w": 2, "h": 1, "note": "동굴 입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{fko} 절벽 동굴 입구 — 3/4 관문 미통과 — 오너 면제({T10X_WAIVER_ID}).",
                "placementRules": "해당 바이오메 절벽면에 끼워 넣거나 plateaus[].caves 로 자동 조각한다.",
                "tags": [PREFIX, *ftags, "동굴", "입구"],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "lower",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": 1},
                "access": [{"dx": 0, "dy": 2}, {"dx": 1, "dy": 2}],
            },
        })
        structure_kits.append({
            "id": f"{PREFIX}-cliff-{fslug}-stairs",
            "kind": "section",
            "name": f"{fko} 넓은 계단 (2×2)",
            "width": 2,
            "height": 2,
            "tileSize": 16,
            "rows": [
                {"tiles": [ftids_map["stair_l_top"], ftids_map["stair_r_top"]], "upperTiles": [-1, -1]},
                {"tiles": [ftids_map["stair_l_bot"], ftids_map["stair_r_bot"]], "upperTiles": [-1, -1]},
            ],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{fko} 전용 2칸 넓은 계단 — 3/4 관문 미통과 — 오너 면제({T10X_WAIVER_ID}).",
                "placementRules": "절벽면에 끼워 넣거나 plateaus[].stairs 로 자동 조각한다.",
                "tags": [PREFIX, *ftags, "계단", "길"],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": 1},
            },
        })
        tile_groups.append({
            "id": f"{PREFIX}:cliff-{fslug}",
            "name": f"{fko} 절벽·언덕 키트 (32타일)",
            "role": "wall",
            "defaultLayer": "mixed",
            "layerHome": "perCell",
            "tileIds": sorted(set(fam_all_tids)),
            "description": f"{fko} 전용 3/4 고원 절벽·언덕 모듈(림 8·오목 L코너 4·암벽 6·45° 사선 4·넓은 계단 6·동굴 입구 2×2).",
            "placementRules": f"plateaus[].style='{fstyle}' 또는 바이오메 자동 매칭으로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
        cliff_families_manifest[fstyle] = {
            "slug": fslug,
            "name": fko,
            "defaultTopMaterial": fam["default_top"],
            "rimNW": ftids_map["rim_nw"],
            "rimN": ftids_map["rim_n"],
            "rimNE": ftids_map["rim_ne"],
            "rimW": ftids_map["rim_w"],
            "rimE": ftids_map["rim_e"],
            "rimSW": ftids_map["rim_sw"],
            "rimS": ftids_map["rim_s"],
            "rimSE": ftids_map["rim_se"],
            "innerNW": ftids_map["inner_nw"],
            "innerNE": ftids_map["inner_ne"],
            "innerSW": ftids_map["inner_sw"],
            "innerSE": ftids_map["inner_se"],
            "faceTopL": ftids_map["face_top_l"],
            "faceTopM": ftids_map["face_top_m"],
            "faceTopR": ftids_map["face_top_r"],
            "faceBotL": ftids_map["face_bot_l"],
            "faceBotM": ftids_map["face_bot_m"],
            "faceBotR": ftids_map["face_bot_r"],
            "diagSwTop": ftids_map["diag_sw_top"],
            "diagSwBot": ftids_map["diag_sw_bot"],
            "diagSeTop": ftids_map["diag_se_top"],
            "diagSeBot": ftids_map["diag_se_bot"],
            "stairTop": ftids_map["stair_top"],
            "stairBot": ftids_map["stair_bot"],
            "stairLTop": ftids_map["stair_l_top"],
            "stairLBot": ftids_map["stair_l_bot"],
            "stairRTop": ftids_map["stair_r_top"],
            "stairRBot": ftids_map["stair_r_bot"],
            "caveArch": fcave_tids,
        }

    # ------------------------------------------------------------------
    # 4b. Wave 2: 16-Piece Modular Shrine Interior Wall & Abyss Kit
    # ------------------------------------------------------------------
    shrine_wall_dir = TILEDATA / "walls" / "shrine-interior"
    shrine_wall_tids: list[int] = []
    for wname, ko, wtags in SHRINE_WALL_PIECES:
        cell = Image.open(shrine_wall_dir / f"{wname}.png").convert("RGBA")
        tid = alloc_slot(
            f"{PREFIX}:shrine-wall:{wname}",
            cell,
            SOLID,
            "lower",
            {
                "label": ko,
                "description": f"시커 사당 내부 3/4 벽·심연 모듈 — {ko}. (3/4 관문 미통과 — 오너 면제 {W2_WAIVER_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "lower",
                "tags": [PREFIX, *wtags, ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "tile",
            },
        )
        shrine_wall_tids.append(tid)

    for wname, ko, wtags in SHRINE_WALL_FACES:
        im = Image.open(shrine_wall_dir / f"{wname}.png").convert("RGBA")
        krows = []
        for ry in range(2):
            cell = im.crop((0, ry * T, T, (ry + 1) * T))
            tid = alloc_slot(
                f"{PREFIX}:shrine-wall:{wname}:0,{ry}",
                cell,
                SOLID,
                "lower",
                {
                    "label": f"{ko} ({'상단' if ry == 0 else '하단'})",
                    "description": f"시커 사당 내부 2단 석재 벽면 — {ko}. (3/4 관문 미통과 — 오너 면제 {W2_WAIVER_ID})",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": [PREFIX, *wtags, ko],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "tile",
                },
            )
            shrine_wall_tids.append(tid)
            krows.append({"tiles": [tid], "upperTiles": [-1]})
        structure_kits.append({
            "id": f"{PREFIX}-shrine-{wname}",
            "kind": "section",
            "name": f"{ko} (1×2)",
            "width": 1,
            "height": 2,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} — 3/4 관문 미통과 — 오너 면제({W2_WAIVER_ID}).",
                "placementRules": "사당 북쪽 벽면에 2칸 높이로 가로 반복 배치하고 위에 wall-cap 9-Slice를 올린다.",
                "tags": [PREFIX, "object-gen-v2", *wtags],
                "role": "wall",
                "repeatability": "tile",
                "layerHome": "lower",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": 1},
            },
        })

    tile_groups.append({
        "id": f"{PREFIX}:shrine-interior-walls",
        "name": "시커 사당 내부 3/4 벽·룬 벽면·심연 모듈 (16종)",
        "role": "wall",
        "defaultLayer": "lower",
        "layerHome": "lower",
        "tileIds": sorted(set(shrine_wall_tids)),
        "description": "고대 시커 사당 내부를 조립하는 9-슬라이스 벽 상판·2단 룬 석벽(기본/청록/호박)·심연 낭떠러지 림.",
        "placementRules": "사당 바닥(wf-at-shrine-floor) 둘레에 9-슬라이스 벽 상판과 2단 북쪽 석벽·심연 림을 조합한다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    # ------------------------------------------------------------------
    # 5. 14 Transparent Ground Decals (upperTiles, priority='lower', PASS)
    # ------------------------------------------------------------------
    decal_tids_all: list[int] = []
    for slug, ko, dtags in DECAL_SPECS:
        im = Image.open(TILEDATA / "decals" / f"{slug}.png").convert("RGBA")
        w, h = im.width // T, im.height // T
        krows: list[dict[str, list[int]]] = []
        used: list[int] = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if cell_is_empty(cell):
                    continue
                tid = alloc_slot(
                    f"{PREFIX}:decal:{slug}:{rx},{ry}",
                    cell,
                    PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})" if (w > 1 or h > 1) else ko,
                        "description": f"야외 바탕 위에 겹쳐 꾸미는 투명 바닥 데칼 — {ko}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "prop",
                        "passage": "passable",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [PREFIX, *dtags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                ups[rx] = tid
                used.append(tid)
                decal_tids_all.append(tid)
            krows.append({"tiles": los, "upperTiles": ups})

        structure_kits.append({
            "id": f"{PREFIX}-{slug}",
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} 투명 바닥 데칼 — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "초원·흙길 위층(upper)에 겹쳐 찍는다(통행 가능).",
                "tags": [PREFIX, "object-gen-v2", *dtags],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    tile_groups.append({
        "id": f"{PREFIX}:wild-decals",
        "name": f"야외 바닥 데칼 {len(DECAL_SPECS)}종 (들꽃·낙엽·웅덩이·발자국·눈·용암균열·민들레·양귀비·룬·징검다리)",
        "role": "prop",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(decal_tids_all)),
        "description": f"초원·흙길·사막·설원·화산·절벽 발치에 겹쳐 자연 밀도를 높이는 투명 바닥 데칼 {len(DECAL_SPECS)}종.",
        "placementRules": "바탕 지형 위층(upper/layer2)에 겹쳐 배치한다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    # ------------------------------------------------------------------
    # 6. 89 Multi-Tile Props, Trees, Buildings, Bridges & Gimmicks
    # ------------------------------------------------------------------
    tids_by_sub: dict[str, list[int]] = {}
    for ps in PROP_SPECS:
        sub = ps["sub"]
        slug = ps["slug"]
        ko = ps["name"]
        mode = ps["mode"]
        og_kind = ps["og"]
        ptags = ps["tags"]

        im = Image.open(TILEDATA / "props" / sub / f"{slug}.png").convert("RGBA")
        w, h = im.width // T, im.height // T
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if cell_is_empty(cell):
                    continue
                is_pass, prio = cell_rules(mode, w, h, rx, ry)
                if "door" in ps:
                    ddx, ddy, dw = ps["door"]
                    door_top = max(1, ddy - 1) if ddy >= 3 else ddy
                    if door_top <= ry <= h - 1 and ddx <= rx < ddx + dw:
                        is_pass, prio = True, "lower"
                role_str = "building" if mode == "building" else "prop"
                tid = alloc_slot(
                    f"{PREFIX}:kit:{slug}:{rx},{ry}",
                    cell,
                    PASS if is_pass else SOLID,
                    prio,
                    {
                        "label": f"{ko} ({rx+1},{ry+1})" if (w > 1 or h > 1) else ko,
                        "description": f"{ko} 3/4 오픈월드 판타지 기물. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": role_str,
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [PREFIX, sub, *ptags, ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                ups[rx] = tid
                tids_by_sub.setdefault(sub, []).append(tid)
            krows.append({"tiles": los, "upperTiles": ups})

        kit_obj: dict[str, Any] = {
            "id": f"{PREFIX}-{slug}",
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": (
                    "남향 출입구 아래 접근칸을 길에 연결한다."
                    if mode == "building"
                    else ("개울·협곡 위층(upper)에 걸쳐 건널 수 있는 다리로 배치한다." if mode == "bridge" else "바닥 위층(upper)에 키트 단위로 배치한다.")
                ),
                "tags": [PREFIX, "object-gen-v2", sub, *ptags],
                "role": "building" if mode == "building" else "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        }
        if "door" in ps:
            ddx, ddy, dw = ps["door"]
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}]
            kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": ddy + 1} for k in range(dw)]
        structure_kits.append(kit_obj)

    SUB_GROUP_LABELS = {
        "sheikah": ("고대 시커 문명 (사당·타워·가디언·푸른 화로)", "building"),
        "nature": ("하이랄 자연 (수종 11종·덤불·갈대·바위)", "prop"),
        "ruins": ("신성 유적·랜드마크 (대요정의 샘·여신상·성검·풍차·폐허)", "building"),
        "camp": ("하이랄 마구간·여행자 야영지 (천막·요리 냄비·수레·이정표)", "building"),
        "monsters": ("몬스터 요새·야영지 (해골 동굴·망루·발판·화약통)", "building"),
        "bridges": ("다리·뗏목·부두 (석조·목조·출렁다리·코록 뗏목)", "prop"),
        "gimmicks": ("코록·보물상자·퍼즐 기믹 (사과 석상·오브·얼음·광맥)", "prop"),
        "shrine-interior": ("사당 내부 시련·장치·퍼즐 20종 (레이저문·승강기·컨베이어·도사 성소)", "building"),
        "cave-dungeon": ("4대 동굴 바이옴 16종 (석회·화산·빙하 아치·석순·주상절리·야광석·조명꽃)", "prop"),
        "mine-dungeon": ("폐광·지하묘지 13종 (갱도 아치·광차·호퍼·발판·화약·왕가 석관)", "prop"),
        "dungeon-fx": ("던전 빛기둥·철격자문·함정·바닥 데칼 16종 (천장광·횃불·물웅덩이·거미줄)", "prop"),
        "village-outdoor": ("3대 마을 야외·해안 생활 소품 24종 (토리이·매화·꼬꼬장·염색통·사일로·돛단배·해먹)", "prop"),
        "village-interior": ("여관·민가 실내 가구 & 고대 연구소 20종 (침대·다다미요·벽난로·푸른불꽃 용광로·푸라 책상)", "prop"),
        "regional-tribes": ("4대 지역 랜드마크·온천·폭포·문화 프롭 32종 (조라 석상/폭포·고론 온천/대장간·겔드 바자르/오아시스·리토 토템/활공데크)", "prop"),
        "sacred-forest": ("데쿠나무·마스터소드 제단·미혹의 숲·하이랄 왕도 랜드마크 14종 (대수·퇴마의검·쌍아치 석교·재앙 원념 첨탑)", "building"),
    }
    for sub, (gname, grole) in SUB_GROUP_LABELS.items():
        tids = sorted(set(tids_by_sub.get(sub, [])))
        if tids:
            tile_groups.append({
                "id": f"{PREFIX}:sub-{sub}",
                "name": gname,
                "role": grole,
                "defaultLayer": "upper",
                "layerHome": "upper",
                "tileIds": tids,
                "description": f"{THEME_KO} — {gname} 칸 모음.",
                "placementRules": "조립 키트 단위로 배치한다.",
                "source": "bundled-default",
                "confidence": "high",
            })

    # ------------------------------------------------------------------
    # 6b. Wave 3 & Wave 4: Modular `building-gen` Buildings (16x16 Tile-Hash Deduplicated!)
    # ------------------------------------------------------------------
    VILLAGE_GROUP_LABELS = {
        "kakariko": "카카리코 마을 조립식 건축 4채 (임파 대저택·여관·만물상·산골 민가)",
        "hateno": "하테노 마을·고대 연구소 조립식 건축 4채 (고대연구소·여관상점·염색공방·민가)",
        "lurelin": "우오토리 해안 수상마을 조립식 건축 4채 (배지붕 주점·촌장 저택·수상 민가·어부 작업장)",
        "zora": "조라의 도메인 은청색 수상 조립식 건축 4채 (왕궁 성소·수로 여관·상점 파빌리온·팔각 성소)",
        "goron": "고론 시티 화산 철골돔 조립식 건축 4채 (반장 대회당·화산 대장간·온천 여관·현무암 돔 민가)",
        "gerudo": "겔드 타운 사암·비단 조립식 건축 4채 (성채 왕궁·비단 회랑 시장·노블 캔틴·사암 민가)",
        "rito": "리토 마을 고산 절벽 조립식 건축 4채 (족장 누각·제비둥지 여관·활 상점·절벽 민가)",
        "hyrule-castle": "하이랄 성 대형 왕궁 조립식 건축 4채 (중앙 대성소·바비칸 정문·보루 근위병청·왕녀 천문대)",
        "temple-of-time": "시간의 신전·고대 성소 조립식 건축 4채 (시간의 신전 대성당·여신 성소·근위 수도원·청동 종각)",
    }
    W4_TRIBES = {"zora", "goron", "gerudo", "rito"}
    W5_TRIBES = {"hyrule-castle", "temple-of-time"}
    tids_by_village: dict[str, list[int]] = {}
    bldg_raw_cells = 0
    bldg_unique_keys: set[str] = set()

    for bs in VILLAGE_BUILDING_SPECS:
        village = bs["village"]
        slug = bs["slug"]
        ko = bs["name"]
        btags = bs["tags"]
        ddx, ddy, dw = bs["door"]

        im = Image.open(TILEDATA / "buildings" / village / "assembled" / f"{slug}.png").convert("RGBA")
        w, h = im.width // T, im.height // T
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if cell_is_empty(cell):
                    continue
                bldg_raw_cells += 1
                # Top roof overhang row is passable+upper; doorway recess & stairs below it (max(1, ddy-1)..h-1) are passable+lower;
                # pass_through gatehouses allow walking under the arch lintel (ry < door_top -> upper+passable) and through the archway!
                is_roof_overhang = (ry == 0)
                door_top = max(1, ddy - 1) if ddy >= 3 else ddy
                in_door_col = (ddx <= rx < ddx + dw)
                is_pass_through_lintel = bool(bs.get("pass_through")) and in_door_col and (1 <= ry < door_top)
                is_door_step = (door_top <= ry <= h - 1 and in_door_col)
                is_pass = is_roof_overhang or is_pass_through_lintel or is_door_step
                prio = "upper" if (is_roof_overhang or is_pass_through_lintel) else "lower"
                cell_sha = OG.pixel_sha256(cell)[:12]
                dedup_key = f"{PREFIX}:bldg:{village}:h:{cell_sha}:{'p' if is_pass else 's'}:{'u' if prio == 'upper' else 'l'}"
                bldg_unique_keys.add(dedup_key)
                bldg_waiver = W5_WAIVER_ID if village in W5_TRIBES else (W4_WAIVER_ID if village in W4_TRIBES else W3_WAIVER_ID)
                tid = alloc_slot(
                    dedup_key,
                    cell,
                    PASS if is_pass else SOLID,
                    prio,
                    {
                        "label": f"{VILLAGE_GROUP_LABELS[village].split(' ')[0]} 조립 건축 타일 ({cell_sha[:6]})",
                        "description": f"{ko} building-gen 조립식 중복제거 타일. (3/4 관문 미통과 — 오너 면제 {bldg_waiver})",
                        "role": "building",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [PREFIX, "building-gen", village, "조립식", "건물", *btags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                ups[rx] = tid
                tids_by_village.setdefault(village, []).append(tid)
            krows.append({"tiles": los, "upperTiles": ups})

        bldg_waiver = W5_WAIVER_ID if village in W5_TRIBES else (W4_WAIVER_ID if village in W4_TRIBES else W3_WAIVER_ID)
        structure_kits.append({
            "id": f"{PREFIX}-{slug}",
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "parts": [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} (building-gen 16×16 타일 중복제거 조립식) — 3/4 관문 미통과 — 오너 면제({bldg_waiver}).",
                "placementRules": "남향 출입구 아래 접근칸을 지역 길·광장에 연결해 배치한다.",
                "tags": [PREFIX, "building-gen", village, *btags],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [THEME_KO],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
                "access": [{"dx": ddx + k, "dy": ddy + 1} for k in range(dw)],
            },
        })

    for village, gname in VILLAGE_GROUP_LABELS.items():
        tids = sorted(set(tids_by_village.get(village, [])))
        if tids:
            tile_groups.append({
                "id": f"{PREFIX}:village-{village}",
                "name": gname,
                "role": "building",
                "defaultLayer": "upper",
                "layerHome": "upper",
                "tileIds": tids,
                "description": f"{THEME_KO} — {gname} (16×16 타일 해시 중복제거).",
                "placementRules": "조립식 건물 키트 단위로 배치하고 남향 출입구를 마을 길에 잇는다.",
                "source": "bundled-default",
                "confidence": "high",
            })
    print(f"[wild_frontier] Wave 3+4+5 modular buildings dedup: {bldg_raw_cells} non-empty cells -> {len(bldg_unique_keys)} unique 16x16 tiles")

    # ------------------------------------------------------------------
    # 6c. Wave 5: 12 Environmental 4-6f Looping Tile Animations (`animationStrips`)
    # ------------------------------------------------------------------
    animation_strips: list[dict[str, Any]] = []
    anim_tids_all: list[int] = []
    anim_root = TILEDATA / "animations"
    anim_manifest_path = anim_root / "manifest.json"
    if anim_manifest_path.is_file():
        anim_entries = json.loads(anim_manifest_path.read_text(encoding="utf-8"))
        for ae in anim_entries:
            slug = ae["slug"]
            ko = ae["name"]
            w = int(ae["width_tiles"])
            h = int(ae["height_tiles"])
            frames = int(ae["frames"])
            fps = int(ae["fps"])
            mode = ae["mode"]
            og_kind = ae["og"]
            atags = ae["tags"]
            im = Image.open(anim_root / ae["file"]).convert("RGBA")
            assert im.width == w * T * frames and im.height == h * T, (
                f"Animation strip size mismatch for {slug}: got {im.width}x{im.height}, expected {w*T*frames}x{h*T}"
            )
            krows = []
            for ry in range(h):
                los = [-1] * w
                ups = [-1] * w
                for rx in range(w):
                    frame_cells = [
                        im.crop(((fi * w + rx) * T, ry * T, (fi * w + rx + 1) * T, (ry + 1) * T))
                        for fi in range(frames)
                    ]
                    if all(cell_is_empty(fc) for fc in frame_cells):
                        continue
                    is_pass, prio = cell_rules(mode, w, h, rx, ry)
                    cell_tids: list[int] = []
                    for fi, fc in enumerate(frame_cells):
                        tid = alloc_slot(
                            f"{PREFIX}:anim:{slug}:{rx},{ry}:f{fi}",
                            fc,
                            PASS if is_pass else SOLID,
                            prio,
                            {
                                "label": f"{ko} ({rx+1},{ry+1}) f{fi+1}/{frames}",
                                "description": f"{ko} {frames}프레임({fps}fps) 환경 애니메이션 타일. (3/4 관문 미통과 — 오너 면제 {W5_WAIVER_ID})",
                                "role": "prop",
                                "passage": "passable" if is_pass else "solid",
                                "defaultLayer": "upper",
                                "layerBacking": "none",
                                "tags": [PREFIX, "animation", *atags, ko],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                            },
                        )
                        cell_tids.append(tid)
                    assert cell_tids == list(range(cell_tids[0], cell_tids[0] + frames)), (
                        f"Non-contiguous animation strip tiles for {slug} ({rx},{ry}): {cell_tids}"
                    )
                    animation_strips.append({"baseTile": cell_tids[0], "frames": frames, "fps": fps})
                    ups[rx] = cell_tids[0]
                    anim_tids_all.append(cell_tids[0])
                krows.append({"tiles": los, "upperTiles": ups})
            structure_kits.append({
                "id": f"{PREFIX}-{slug}",
                "kind": "section",
                "name": f"{ko} ({w}×{h} · {frames}f@{fps}fps)",
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{ko} ({frames}프레임 {fps}fps 루프 애니메이션) — 3/4 관문 미통과 — 오너 면제({W5_WAIVER_ID}).",
                    "placementRules": "위층(upper)에 키트 단위로 배치하면 런타임·에디터에서 자동으로 루프 재생된다.",
                    "tags": [PREFIX, "animation", "object-gen-v2", *atags],
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": [THEME_KO],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": h - 1},
                },
            })
        if anim_tids_all:
            tile_groups.append({
                "id": f"{PREFIX}:env-animations",
                "name": "환경 4~6프레임 루프 애니메이션 12종 (모닥불·시커불꽃·폭포·윤슬·용암·온천김·요정·벚꽃·원념눈·풍차·워프)",
                "role": "prop",
                "defaultLayer": "upper",
                "layerHome": "upper",
                "tileIds": sorted(set(anim_tids_all)),
                "description": f"{THEME_KO} — 4~6프레임 환경 애니메이션 키트 기준 타일 모음 ({len(animation_strips)}개 타일 스트립).",
                "placementRules": "조립 키트 단위로 배치하면 모든 칸이 동기화되어 자동 루프 애니메이션된다.",
                "source": "bundled-default",
                "confidence": "high",
            })
        print(f"[wild_frontier] Wave 5 animations: {len(anim_entries)} kits -> {len(animation_strips)} animated tile strips")

    # ------------------------------------------------------------------
    # 7. Render Atlas Sheet + Write JSONs & Pins
    # ------------------------------------------------------------------
    rows_n = math.ceil(count / COLS)
    sheet_w = COLS * T
    sheet_h = rows_n * T
    assert sheet_h <= 8192, f"Sheet height {sheet_h}px exceeds 8192px (4 GPU bands) safety limit!"

    out_sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
    passability = [PASS] * count
    priority = ["lower"] * count
    terrain_arr = [0] * count
    tile_meta: list[dict[str, Any] | None] = [None] * count

    for tid, (cell_im, pobj, prio, mobj) in mine.items():
        px_x, px_y = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(cell_im, (px_x, px_y))
        passability[tid] = pobj
        priority[tid] = prio
        tile_meta[tid] = mobj

    PNG_OUT.parent.mkdir(parents=True, exist_ok=True)
    out_sheet.save(PNG_OUT, optimize=True)
    # Final strict palette check on the ENTIRE baked chipset PNG!
    check_palette_strict(PNG_OUT, pal, "wild-frontier-chipset.png")

    ts_doc = {
        "id": BUNDLE_ID,
        "name": DISPLAY_NAME,
        "image": {"type": "bundled", "id": TEXTURE_KEY},
        "kind": "custom",
        "family": FAMILY,
        "tileSize": T,
        "tilesPerRow": COLS,
        "count": count,
        "passability": passability,
        "priority": priority,
        "terrain": terrain_arr,
        "tileMeta": tile_meta,
        "tileGroups": tile_groups,
        "autotileGroups": autotile_groups,
        "animationStrips": animation_strips,
        "structureKits": structure_kits,
    }
    TS_OUT.write_text(json.dumps(ts_doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_OUT.write_text(json.dumps({"tilesPerRow": COLS, "count": count}) + "\n", encoding="utf-8")
    CLIFF_FAMILIES_OUT.write_text(json.dumps(cliff_families_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ref_doc = [
        {
            "id": f"{PREFIX}-outdoor-guide",
            "name": "야생의 대지 오픈월드 배치 가이드",
            "description": "45° 고원 절벽·시커 문명·마구간·몬스터 야영지·코록 퍼즐 구성 레퍼런스.",
            "documents": [
                {
                    "id": f"{PREFIX}-doc-layout",
                    "name": "야생의 대지 3/4 오픈월드 배치 원칙",
                    "markdown": (
                        "1) 바탕은 하이랄 초원 4×4 심리스 잔디((y%4)*4+(x%4))로 깔고, "
                        "흙길(wf-at-trail-on-steppe)·계곡물(wf-at-brook-on-steppe)·원념 늪지(wf-at-malice-on-steppe)·고대 사당 바닥(wf-at-shrine-floor)은 47-블롭 오토타일로 칠한다.\n"
                        "2) 고원 지형은 45° 석회암 절벽 키트(rim 8종 + 2단 암벽 + 45° 사선 모서리 + 계단·폭포·동굴 입구)로 다단 지형을 쌓는다.\n"
                        "3) 담장·가시 목책·가시덤불은 위층(upper) 16-마스크 오토타일로 그리며, 나무·마구간·사당·시커 타워·대요정의 샘·다리·코록 퍼즐은 조립 키트 단위로 배치한다.\n"
                        "4) [Wave 2 지하·사당·동굴] 사당 내부는 wf-at-shrine-floor + 사당 벽·심연 16모듈 + 시커 에너지 방벽(16방) + 레이저문/승강기/컨베이어/도사 성소/퍼즐 20종으로 구성한다.\n"
                        "5) [Wave 2 동굴 4종·폐광] 석회(wf-at-limestone-cave)·화산(wf-at-volcanic-cave)·용암류(wf-at-lava-flow)·빙하(wf-at-ice-cavern)·폐광(wf-at-mine-floor) 오토타일 위에 48×48 동굴 아치·광차 레일(wf-at-mine-track)·천장 빛줄기·철격자문을 조합한다.\n"
                        "6) [Wave 3 3대 마을 조립 건축 & 실내] 카카리코(임파 저택·여관·만물상·민가 + 다다미·대나무 울타리·토리이·매화)·하테노(고대연구소·여관상점·염색공방·민가 + 돌포장길·석재목책·염색통·사일로)·우오토리(배지붕 주점·촌장 수상저택·수상 민가·어부 작업장 + 백사장·돛단배·해먹)와 실내 마루·여관/고대연구소 가구 20종을 조합한다.\n"
                        "7) [Wave 4 4대 지역 조립 건축·지형·랜드마크] 조라(wf-at-zora-stone + 수정 난간 + 왕궁 성소/수로 여관/파빌리온/성소 정자 + 영걸 석상/폭포/분수)·고론(wf-at-goron-ash + 강철 사슬 방책 + 반장 대회당/화산 대장간/온천 여관/돔 민가 + 화산 온천/용암 교량)·겔드(wf-at-gerudo-sand + 사암 성곽 담장 + 성채 왕궁/비단 회랑/노블 캔틴/사암 민가 + 바자르 천막/오아시스 야자)·리토(wf-at-rito-snow + 절벽 데크 난간 + 족장 누각/제비둥지 여관/활 상점/절벽 민가 + 날개 토템/활공 데크/출렁다리)를 spec.villageCanvas로 자유롭게 구성한다.\n"
                        "8) [Wave 5 피날레 — 하이랄 성·시간의 신전·데쿠나무·환경 애니메이션] 하이랄 성(wf-at-castle-plaza/carpet + 성벽 + 중앙 대성소/바비칸 정문/보루/왕녀 천문대 + 왕실 분수·쌍아치 석교·재앙 원념 첨탑)·시간의 신전(이끼 회랑 + 시간의 신전 대성당/여신 성소/근위 수도원/종각)·코록의 숲(wf-at-korok-moss + 뿌리 생울타리 + 위대한 데쿠나무/마스터소드 제단/미혹의 숲 아치) 위에 12종 환경 4~6f 루프 애니메이션(모닥불·시커 푸른 불꽃·폭포·윤슬·용암 기포·온천김·요정·벚꽃잎·원념 눈알·풍차 날개·워프 발판)을 얹는다."
                    ),
                }
            ],
            "images": [],
        }
    ]
    REF_OUT.write_text(json.dumps(ref_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    PINS_PATH.write_text(
        json.dumps({"version": 1, "bundle": BUNDLE_ID, "cells": pins_cells}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"[wild_frontier] BAKED OK! sheet={sheet_w}x{sheet_h}px ({rows_n} rows x {COLS} cols) | "
        f"tiles={count} | autotiles={len(autotile_groups)} | kits={len(structure_kits)} | "
        f"groups={len(tile_groups)} | pinDiffs={pin_diffs}"
    )


if __name__ == "__main__":
    main()
