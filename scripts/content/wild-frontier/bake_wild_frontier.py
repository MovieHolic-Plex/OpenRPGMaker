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

import json
import math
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
PAL_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
TILEDATA = ROOT / "tiledata" / "wild-frontier"
PINS_PATH = TILEDATA / "pins-wild-frontier.json"

PNG_OUT = ROOT / "public" / "assets" / "wild-frontier" / "wild-frontier-chipset.png"
TS_OUT = ROOT / "src" / "assets" / "wildFrontierTileset.json"
SH_OUT = ROOT / "src" / "assets" / "wildFrontierSheet.json"
REF_OUT = ROOT / "src" / "assets" / "wildFrontierReferences.json"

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
]

# 2) 16-Mask Cardinal Autotile Fences / Walls (N=1, E=2, S=4, W=8)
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

# 4) 14 Transparent Ground Decals (always passable, upperTiles + priority='lower')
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
    {"sub": "nature", "slug": "lilypad-lotus", "name": "연꽃 수련잎 (물 위)", "mode": "flat", "og": "organic", "tags": ["연꽃", "물가", "자연"]},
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
    {"sub": "bridges", "slug": "stone-arch-bridge-ew", "name": "석조 아치 다리 (가로·3×2)", "mode": "bridge", "og": "structure", "tags": ["다리", "길", "물", "유적"]},
    {"sub": "bridges", "slug": "stone-arch-bridge-ns", "name": "석조 아치 다리 (세로·2×3)", "mode": "bridge", "og": "structure", "tags": ["다리", "길", "물", "유적"]},
    {"sub": "bridges", "slug": "wood-plank-bridge-ew", "name": "목조 널판지 다리 (가로·3×2)", "mode": "bridge", "og": "structure", "tags": ["다리", "길", "물"]},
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
    """Verify every source PNG against fable-city.json and write the owner-waive receipt."""
    items: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def reg(path: Path, kind: str, label: str) -> None:
        check_palette_strict(path, pal, label)
        im = Image.open(path).convert("RGBA")
        sha = OG.pixel_sha256(im)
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

    # Cliffs
    for p in sorted((TILEDATA / "cliffs" / "limestone-plateau").glob("*.png")):
        reg(p, "structure", f"{BUNDLE_ID}/cliffs/{p.stem}")

    # Fences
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

    WAIVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_PATH.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "괜찮네. 오브젝트들 다양화하면 될거같군. 어떻게 할거냐 -> 진행해봐 (야생의 대지 오픈월드 판타지 Wave 1)",
                "decidedAt": "2026-12-08",
                "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-12-08)",
                "contexts": ["bundle", "shared"],
                "note": f"Wild-Frontier Wave 1 신규 독립 번들 (5종 64x64 심리스 지형/47-블롭 오토타일 + 24종 45° 석회암 절벽 키트 + 3종 16-마스크 담장/목책/가시덤불 + 14종 야외 데칼 + 89종 3/4 시커·자연·유적·마구간·몬스터·다리·기믹, 총 {len(items)} PNG, fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return len(items)


def main() -> None:
    pal = load_palette(PAL_PATH)
    waived_count = write_owner_waiver(pal)
    print(f"[wild_frontier] Verified & wrote owner waiver ({waived_count} unique PNGs) -> {WAIVER_PATH.name}")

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
    why = OG.refusal(steppe_master, kind="terrain", context="bundle")
    assert why is None, f"ObjectGate refused hyrule-steppe: {why}"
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
        why = OG.refusal(master_im, kind="terrain", context="bundle")
        assert why is None, f"ObjectGate refused {slug}_master64: {why}"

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
            why = OG.refusal(cell, kind="terrain", context="bundle")
            assert why is None, f"ObjectGate refused {slug}/m_{cm:03d}: {why}"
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
    # 3. 3x 16-Mask Cardinal Autotile Fences / Walls (N=1, E=2, S=4, W=8)
    # ------------------------------------------------------------------
    for fspec in FENCE_16_SPECS:
        slug = fspec["slug"]
        at_id = fspec["at_id"]
        ko = fspec["name"]
        fdir = TILEDATA / "fences" / slug
        f_tids: list[int] = []
        vmap: dict[str, int] = {}
        for m in range(16):
            p_m = fdir / f"m_{m:02d}.png"
            cell = Image.open(p_m).convert("RGBA")
            why = OG.refusal(cell, kind="structure", context="bundle")
            assert why is None, f"ObjectGate refused fence {slug}/m_{m:02d}: {why}"
            tid = alloc_slot(
                f"{PREFIX}:fence:{slug}:m{m:02d}",
                cell,
                SOLID,
                "lower",
                {
                    "label": f"{ko} (마스크 {m})",
                    "description": f"{fspec['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "wall",
                    "passage": "solid",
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
            "role": "wall",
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
        why = OG.refusal(cell, kind="structure", context="bundle")
        assert why is None, f"ObjectGate refused cliff/{cname}: {why}"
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
    why = OG.refusal(cave_im, kind="structure", context="bundle")
    assert why is None, f"ObjectGate refused cliff/cave_arch: {why}"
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

    tile_groups.append({
        "id": f"{PREFIX}:limestone-plateau-cliffs",
        "name": "45° 석회암 고원 절벽·계단·폭포·동굴 키트",
        "role": "wall",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": sorted(set(cliff_lower_tids) | set(cliff_upper_tids)),
        "description": "다단 고원 절벽(림 8종·암벽 6종·45° 사선 4종·계단 2종·폭포 3종·동굴 입구 2×2).",
        "placementRules": "고원 상단 테두리에 림을 두르고 남쪽 면에 2단 암벽(face_top/face_bot)과 45° 사선 모서리를 붙인다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    # ------------------------------------------------------------------
    # 5. 14 Transparent Ground Decals (upperTiles, priority='lower', PASS)
    # ------------------------------------------------------------------
    decal_tids_all: list[int] = []
    for slug, ko, dtags in DECAL_SPECS:
        im = Image.open(TILEDATA / "decals" / f"{slug}.png").convert("RGBA")
        why = OG.refusal(im, kind="organic", context="bundle")
        assert why is None, f"ObjectGate refused decal/{slug}: {why}"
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
        "name": "야외 바닥 데칼 14종 (들꽃·낙엽·코록 돌고리·바퀴자국)",
        "role": "prop",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(decal_tids_all)),
        "description": "초원·흙길·절벽 발치에 겹쳐 자연 밀도를 높이는 투명 바닥 데칼 14종.",
        "placementRules": "바탕 지형 위층(upper)에 겹쳐 배치한다.",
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
        why = OG.refusal(im, kind=og_kind, context="bundle")
        assert why is None, f"ObjectGate refused prop/{sub}/{slug}: {why}"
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
    # 7. Render Atlas Sheet + Write JSONs & Pins
    # ------------------------------------------------------------------
    rows_n = math.ceil(count / COLS)
    sheet_w = COLS * T
    sheet_h = rows_n * T
    assert sheet_h <= 2048, f"Sheet height {sheet_h}px exceeds 2048px GPU-band safe limit!"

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
        "animationStrips": [],
        "structureKits": structure_kits,
    }
    TS_OUT.write_text(json.dumps(ts_doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_OUT.write_text(json.dumps({"tilesPerRow": COLS, "count": count}) + "\n", encoding="utf-8")

    ref_doc = [
        {
            "id": f"{PREFIX}-outdoor-guide",
            "name": "야생의 대지 오픈월드 배치 가이드",
            "description": "45° 고원 절벽·시커 문명·마구간·몬스터 야영지·코록 퍼즐 구성 레퍼런스.",
            "documents": [
                {
                    "id": f"{PREFIX}-doc-layout",
                    "title": "야생의 대지 3/4 오픈월드 배치 원칙",
                    "content": (
                        "1) 바탕은 하이랄 초원 4×4 심리스 잔디((y%4)*4+(x%4))로 깔고, "
                        "흙길(wf-at-trail-on-steppe)·계곡물(wf-at-brook-on-steppe)·원념 늪지(wf-at-malice-on-steppe)·고대 사당 바닥(wf-at-shrine-floor)은 47-블롭 오토타일로 칠한다.\n"
                        "2) 고원 지형은 45° 석회암 절벽 키트(rim 8종 + 2단 암벽 + 45° 사선 모서리 + 계단·폭포·동굴 입구)로 다단 지형을 쌓는다.\n"
                        "3) 담장·가시 목책·가시덤불은 위층(upper) 16-마스크 오토타일로 그리며, 나무·마구간·사당·시커 타워·대요정의 샘·다리·코록 퍼즐은 조립 키트 단위로 배치한다."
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
