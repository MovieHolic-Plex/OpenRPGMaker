"""Additive Multi-World Baker for `object-gen-v5` (`object-gen-v2 terrain`) Astra v3 Expansion Packs.

Additively appends verified 16x16 terrain sets (48x32 3-variant non-repeating cliffs with 5x2 wide
facade kits, 4-way 16-mask upper-layer fences, and 8-way 47-blob water/biome autotiles) into:
  - `beodeul-city`   (8 sets: 4 chiseled 48x32 cliffs + 4 fantasy fences)
  - `murim-wuxia`    (2 sets: jade-mountain-cliff + lotus-pond)
  - `desert-east`    (2 sets: sandstone-mesa-cliff + oasis-spring)
  - `sengoku-edo`    (2 sets: ishigaki-rampart + koi-moat)
  - `cyberpunk-city` (2 sets: neon-megawall-cliff + rain-neon-canal)

Guarantees `pinDiffs == 0` on all pre-existing non-owned tiles and supports idempotent re-baking
via per-world pin lockfiles `tiledata/<world>/bgen-pins/pins-terrain-v3.json`.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .palette import load_palette, verify_sprite
from .terrain_pack_cliffs import CLIFF_TILE_NAMES, CLIFF_VARIANT_TILE_NAMES
from .terrain_packs import (
    CANON_MASKS,
    INTERIOR_4X4_PATTERN,
    MASKS_16,
    T,
    canon_mask,
    verify_terrain_pack_dir,
)

BRIDGE_TILE_NAMES: tuple[str, ...] = ("h_l", "h_m", "h_r", "v_t", "v_m", "v_b")
WATERFALL_TILE_NAMES: tuple[str, ...] = ("top_l", "top_m", "top_r", "mid_l", "mid_m", "mid_r", "bot_l", "bot_m", "bot_r")
PORTAL_TILE_NAMES: tuple[str, ...] = ("t_0_0", "t_1_0", "t_2_0", "t_0_1", "t_1_1", "t_2_1")
CLIFF_MID_TILE_NAMES: tuple[str, ...] = ("face_mid_l", "face_mid_m0", "face_mid_m1", "face_mid_m2", "face_mid_r", "stair_mid")
PILLAR_1W_TILE_NAMES: tuple[str, ...] = ("cap", "shaft_a", "shaft_b", "base", "broken_top")
PILLAR_2W_TILE_NAMES: tuple[str, ...] = (
    "cap_l", "cap_r", "shaft_a_l", "shaft_a_r", "shaft_b_l", "shaft_b_r", "base_l", "base_r", "broken_l", "broken_r",
)

REPO_ROOT = Path(__file__).resolve().parents[3]
RPG_MANIFEST_JSON = REPO_ROOT / "tiledata/rpg_terrain_v3_manifest.json"
RPG_CATALOG_JSON = REPO_ROOT / "src/assets/rpgTerrainV3Catalog.json"
PASS = {"up": True, "down": True, "left": True, "right": True}
BLOCK = {"up": False, "down": False, "left": False, "right": False}

# Exact tags protected in beodeul-city catalog tests (never emit standalone on new tiles/kits)
BEODEUL_PROTECTED_EXACT_TAGS: set[str] = {
    "우물", "벤치", "이정표", "빨래", "꽃밭", "입간판", "펌프", "돌벤치", "돌 벤치",
    "맷돌", "포도압착기", "포도 압착기", "모루", "벌통", "묘비", "쇠울타리", "쇠 울타리",
    "뗏목", "부표", "고인돌", "선바위", "징검돌", "큰바위", "큰 바위", "작은바위", "작은 바위",
    "큰그루터기", "큰 그루터기", "통발", "담금구유", "담금 구유", "편자걸이", "편자 걸이",
    "소금가마", "소금 가마", "사과압착기", "사과 압착기", "층분수", "층 분수", "빵집간판", "빵집 간판",
    "족쇄", "벽사슬", "벽 사슬", "감방소품", "감방 소품", "짚침상", "짚 침상", "감옥침상", "감옥 침상",
    "철창", "감옥철창", "철창문", "기록부", "기록장", "장부", "관측작업대", "관측 작업대", "열쇠", "쪽지",
    "봉인제단", "봉인 제단", "제단", "봉인", "화단", "샘", "물이솟는돌샘", "두루마리", "표식", "돌무더기",
    "빛나는파편", "샘의심장", "비문돌", "비문", "통", "나무통", "술통", "게시판", "알림판", "레버",
    "바닥레버", "지하입구", "내려가는계단", "방문", "나무문", "세이브수정", "세이브",
    "보물지도", "보물 지도", "항해일지", "항해 일지", "선장",
}


def _sanitize_tags(tags: list[str], world_slug: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in tags:
        t = raw.strip()
        if not t or t in seen:
            continue
        if world_slug == "beodeul-city" and t in BEODEUL_PROTECTED_EXACT_TAGS:
            continue
        seen.add(t)
        out.append(t)
    return out


def _rim_passability(name: str) -> dict[str, bool]:
    suffix = name.split("_", 1)[1]
    return {
        "up": "n" not in suffix,
        "down": True,
        "left": "w" not in suffix,
        "right": "e" not in suffix,
    }


WORLD_TERRAIN_SPECS: dict[str, dict[str, Any]] = {
    "beodeul-city": {
        "prefix": "bd",
        "theme": "버들항 판타지",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "sheetPng": "public/assets/beodeul-city/beodeul-city-chipset.png",
        "tilesetJson": "src/assets/beodeulCityTileset.json",
        "sheetJson": "src/assets/beodeulCitySheet.json",
        "pinsJson": "tiledata/beodeul-city/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "meadow-limestone",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/cliffs/meadow-limestone",
                "name": "버들항 초원 석회암 절벽",
                "en": "Beodeul Meadow Limestone Cliff",
                "tags": ["beodeul", "cliff", "절벽", "초원절벽", "석회암절벽", "언덕단차"],
                "keywords": ["초원절벽", "석회암절벽", "버들항언덕"],
            },
            {
                "slug": "harbor-seawall",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/cliffs/harbor-seawall",
                "name": "버들항 석축 항구 방파제",
                "en": "Beodeul Stone Harbor Seawall",
                "tags": ["beodeul", "cliff", "방파제", "항구석축", "부두단차"],
                "keywords": ["항구방파제", "돌부두", "선착장단차"],
            },
            {
                "slug": "castle-rampart",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/cliffs/castle-rampart",
                "name": "왕국 성채 석조 단차",
                "en": "Medieval Kingdom Stone Rampart",
                "tags": ["beodeul", "cliff", "성벽단차", "석축성채", "중세성벽"],
                "keywords": ["성채석축", "왕국성벽", "성곽단차"],
            },
            {
                "slug": "alpine-frost-cliff",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/cliffs/alpine-frost-cliff",
                "name": "북방 설산 빙벽 절벽",
                "en": "Northern Alpine Frost Cliff",
                "tags": ["beodeul", "cliff", "설산절벽", "빙벽", "눈절벽"],
                "keywords": ["설산절벽", "빙벽", "고원눈단차"],
            },
        ],
        "fences": [
            {
                "slug": "meadow-stone-wall",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/fences/meadow-stone-wall",
                "name": "버들항 이끼 돌담",
                "en": "Beodeul Mossy Dry-Stone Wall",
                "tags": ["beodeul", "fence", "돌담", "시골돌담", "이끼돌담"],
                "keywords": ["돌담", "시골담장", "석조울타리"],
            },
            {
                "slug": "timber-palisade",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/fences/timber-palisade",
                "name": "마을 원목 목책 울타리",
                "en": "Village Hewn Timber Palisade",
                "tags": ["beodeul", "fence", "목책", "나무울타리", "목재울타리"],
                "keywords": ["목책", "통나무울타리", "마을울타리"],
            },
            {
                "slug": "manor-iron-fence",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/fences/manor-iron-fence",
                "name": "귀족 저택 철제 펜스",
                "en": "Noble Manor Wrought-Iron Fence",
                "tags": ["beodeul", "fence", "철제펜스", "저택울타리", "귀족펜스"],
                "keywords": ["저택펜스", "철제울타리", "귀족담장"],
            },
            {
                "slug": "garden-hedge",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/fences/garden-hedge",
                "name": "장미 정원 생울타리",
                "en": "Rose Garden Trimmed Hedge",
                "tags": ["beodeul", "fence", "생울타리", "정원생울타리", "관목담"],
                "keywords": ["생울타리", "정원관목", "장미울타리"],
            },
        ],
        "waters": [],
        "bridges": [
            {
                "slug": "stone-arch-bridge",
                "dir": "tiledata/beodeul-city/terrain_packs_v3/bridges/stone-arch-bridge",
                "name": "버들항 석조 아치 다리",
                "en": "Beodeul Stone Arch Water Bridge",
                "tags": ["beodeul", "bridge", "다리", "석조다리", "아치교"],
                "keywords": ["석조다리", "아치다리", "강다리"],
            },
        ],
    },
    "murim-wuxia": {
        "prefix": "mu",
        "theme": "무림 무협",
        "palette": "harness/object-gen-v2/palettes/murim-wuxia.json",
        "sheetPng": "public/assets/murim-wuxia/murim-wuxia-chipset.png",
        "tilesetJson": "src/assets/murimWuxiaTileset.json",
        "sheetJson": "src/assets/murimWuxiaSheet.json",
        "pinsJson": "tiledata/murim-wuxia/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "jade-mountain-cliff",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/cliffs/jade-mountain-cliff",
                "name": "무림 기암괴석 산악 절벽",
                "en": "Murim Jade Mountain Cliff",
                "tags": ["murim", "cliff", "무림절벽", "기암절벽", "산악단차"],
                "keywords": ["무림절벽", "기암괴석", "문파산길"],
            },
            {
                "slug": "sect-stone-terrace",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/cliffs/sect-stone-terrace",
                "name": "무림 문파 석축 테라스",
                "en": "Murim Sect Carved Stone Terrace",
                "tags": ["murim", "cliff", "문파석축", "석축테라스", "도장단차"],
                "keywords": ["문파석축", "도장단차", "청석테라스"],
            },
        ],
        "fences": [
            {
                "slug": "tiled-sect-wall",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/fences/tiled-sect-wall",
                "name": "무림 기와 담장",
                "en": "Murim Whitewashed Tiled Sect Wall",
                "tags": ["murim", "fence", "기와담장", "문파담장", "무림울타리"],
                "keywords": ["기와담장", "문파담장", "객잔담장"],
            },
        ],
        "waters": [
            {
                "slug": "lotus-pond",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/waters/lotus-pond",
                "name": "무림 비취 연꽃 연못",
                "en": "Murim Jade Lotus Pond",
                "passable": False,
                "tags": ["murim", "water", "연못", "연꽃연못", "비취호수"],
                "keywords": ["연못", "연꽃연못", "정원수계"],
            },
        ],
        "roads": [
            {
                "slug": "blue-stone-road",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/roads/blue-stone-road",
                "name": "무림 청석판 대도",
                "en": "Murim Blue-Stone Flagstone Road",
                "passable": True,
                "tags": ["murim", "road", "청석길", "무림도로", "문파석판길"],
                "keywords": ["청석판길", "무림대도", "돌길"],
            },
        ],
        "biomes": [
            {
                "slug": "bamboo-courtyard",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/biomes/bamboo-courtyard",
                "name": "대숲 이끼 정원 바닥",
                "en": "Bamboo Courtyard Mossy Ground",
                "passable": True,
                "tags": ["murim", "biome", "대숲정원", "이끼안뜰", "무림마당"],
                "keywords": ["대숲바닥", "문파안뜰", "이끼정원"],
            },
        ],
        "bridges": [
            {
                "slug": "jade-pavilion-bridge",
                "dir": "tiledata/murim-wuxia/terrain_packs_v3/bridges/jade-pavilion-bridge",
                "name": "무림 비취·주칠 목교",
                "en": "Murim Jade & Lacquer Pavilion Bridge",
                "tags": ["murim", "bridge", "다리", "목교", "주칠다리", "연못다리"],
                "keywords": ["무림다리", "주칠목교", "연못다리"],
            },
        ],
    },
    "desert-east": {
        "prefix": "de",
        "theme": "동방 사막 오아시스",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
        "sheetPng": "public/assets/desert-east/desert-east-chipset.png",
        "tilesetJson": "src/assets/desertEastTileset.json",
        "sheetJson": "src/assets/desertEastSheet.json",
        "pinsJson": "tiledata/desert-east/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "sandstone-mesa-cliff",
                "dir": "tiledata/desert-east/terrain_packs_v3/cliffs/sandstone-mesa-cliff",
                "name": "사막 사암 협곡 절벽",
                "en": "Desert Sandstone Mesa Cliff",
                "tags": ["desert", "cliff", "사막절벽", "사암협곡", "메사단차"],
                "keywords": ["사암절벽", "협곡단차", "사막언덕"],
            },
            {
                "slug": "bazaar-adobe-terrace",
                "dir": "tiledata/desert-east/terrain_packs_v3/cliffs/bazaar-adobe-terrace",
                "name": "바자르 흙벽돌 단차",
                "en": "Desert Bazaar Adobe Terrace",
                "tags": ["desert", "cliff", "바자르단차", "흙벽돌옹벽", "사막테라스"],
                "keywords": ["흙벽돌단차", "바자르옹벽", "시장단차"],
            },
        ],
        "fences": [
            {
                "slug": "adobe-parapet-wall",
                "dir": "tiledata/desert-east/terrain_packs_v3/fences/adobe-parapet-wall",
                "name": "사막 흙벽돌 난간 담장",
                "en": "Desert Sun-Baked Adobe Parapet Wall",
                "tags": ["desert", "fence", "흙벽돌담장", "사막담장", "바자르난간"],
                "keywords": ["흙벽돌담", "사막울타리", "점토담장"],
            },
        ],
        "waters": [
            {
                "slug": "oasis-spring",
                "dir": "tiledata/desert-east/terrain_packs_v3/waters/oasis-spring",
                "name": "사막 에메랄드 오아시스 수계",
                "en": "Desert Emerald Oasis Spring",
                "passable": False,
                "tags": ["desert", "water", "오아시스", "사막호수", "샘물"],
                "keywords": ["오아시스", "사막연못", "청록수계"],
            },
        ],
        "roads": [
            {
                "slug": "caravan-sandstone-road",
                "dir": "tiledata/desert-east/terrain_packs_v3/roads/caravan-sandstone-road",
                "name": "사막 사암 대상로",
                "en": "Desert Caravan Sandstone Road",
                "passable": True,
                "tags": ["desert", "road", "대상로", "사암도로", "사막길"],
                "keywords": ["대상로", "사암길", "바자르도로"],
            },
        ],
        "biomes": [
            {
                "slug": "mosaic-courtyard",
                "dir": "tiledata/desert-east/terrain_packs_v3/biomes/mosaic-courtyard",
                "name": "오아시스 모자이크 안뜰",
                "en": "Desert Mosaic Tile Courtyard",
                "passable": True,
                "tags": ["desert", "biome", "모자이크안뜰", "사막광장", "궁전바닥"],
                "keywords": ["모자이크바닥", "사막안뜰", "오아시스광장"],
            },
        ],
        "bridges": [
            {
                "slug": "sandstone-canal-bridge",
                "dir": "tiledata/desert-east/terrain_packs_v3/bridges/sandstone-canal-bridge",
                "name": "사막 사암 아치 운하교",
                "en": "Desert Sandstone Canal Arch Bridge",
                "tags": ["desert", "bridge", "다리", "사암다리", "오아시스다리"],
                "keywords": ["사암다리", "사막운하교", "오아시스교량"],
            },
        ],
    },
    "sengoku-edo": {
        "prefix": "se",
        "theme": "전국 에도",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
        "sheetPng": "public/assets/sengoku-edo/sengoku-edo-chipset.png",
        "tilesetJson": "src/assets/sengokuEdoTileset.json",
        "sheetJson": "src/assets/sengokuEdoSheet.json",
        "pinsJson": "tiledata/sengoku-edo/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "ishigaki-rampart",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/cliffs/ishigaki-rampart",
                "name": "에도 성곽 이시가키 석축",
                "en": "Sengoku Ishigaki Castle Stone Wall",
                "tags": ["sengoku", "edo", "cliff", "이시가키", "성곽석축", "에도단차"],
                "keywords": ["이시가키", "성곽석축", "천수각단차"],
            },
            {
                "slug": "cedar-mountain-cliff",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/cliffs/cedar-mountain-cliff",
                "name": "삼나무 산길 암반 절벽",
                "en": "Sengoku Cedar Mountain Rock Cliff",
                "tags": ["sengoku", "edo", "cliff", "삼나무절벽", "산길암반", "에도절벽"],
                "keywords": ["산길절벽", "삼나무단차", "신사절벽"],
            },
        ],
        "fences": [
            {
                "slug": "plaster-tile-wall",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/fences/plaster-tile-wall",
                "name": "에도 회벽 기와 담장",
                "en": "Edo White-Plaster Tiled Wall",
                "tags": ["sengoku", "edo", "fence", "회벽담장", "에도담장", "성하마을담"],
                "keywords": ["회벽담장", "에도기와담", "무사저택담"],
            },
        ],
        "waters": [
            {
                "slug": "koi-moat",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/waters/koi-moat",
                "name": "성곽 해자 · 잉어 수로",
                "en": "Castle Stone Moat & Koi Canal",
                "passable": False,
                "tags": ["sengoku", "edo", "water", "해자", "성곽수로", "잉어연못"],
                "keywords": ["해자", "성곽수로", "에도운하"],
            },
        ],
        "roads": [
            {
                "slug": "kaido-cobble-road",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/roads/kaido-cobble-road",
                "name": "에도 가도 석판길",
                "en": "Edo Kaido Cobble Highway",
                "passable": True,
                "tags": ["sengoku", "edo", "road", "가도", "에도도로", "석판길"],
                "keywords": ["에도가도", "성하마을길", "석판도로"],
            },
        ],
        "biomes": [
            {
                "slug": "zen-raked-gravel",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/biomes/zen-raked-gravel",
                "name": "선종 가레산스이 자갈 정원",
                "en": "Zen Raked Gravel Temple Garden",
                "passable": True,
                "tags": ["sengoku", "edo", "biome", "자갈정원", "가레산스이", "사찰정원"],
                "keywords": ["자갈정원", "선종정원", "고산수바닥"],
            },
        ],
        "bridges": [
            {
                "slug": "vermilion-taiko-bridge",
                "dir": "tiledata/sengoku-edo/terrain_packs_v3/bridges/vermilion-taiko-bridge",
                "name": "에도 주홍 타이코바시 목교",
                "en": "Edo Vermilion Taiko-Bashi Bridge",
                "tags": ["sengoku", "edo", "bridge", "다리", "타이코바시", "해자다리"],
                "keywords": ["타이코바시", "주홍목교", "에도다리"],
            },
        ],
    },
    "cyberpunk-city": {
        "prefix": "cp",
        "theme": "사이버펑크 도시",
        "palette": "harness/object-gen-v2/chipsets/cyberpunk_city/palette.json",
        "sheetPng": "public/assets/cyberpunk-city/cyberpunk-city-chipset.png",
        "tilesetJson": "src/assets/cyberpunkCityTileset.json",
        "sheetJson": "src/assets/cyberpunkCitySheet.json",
        "pinsJson": "tiledata/cyberpunk-city/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "neon-megawall-cliff",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/cliffs/neon-megawall-cliff",
                "name": "사이버 메가스트럭처 단차 옹벽",
                "en": "Cyberpunk Megastructure Retaining Cliff",
                "tags": ["cyberpunk", "cliff", "사이버옹벽", "메가스트럭처", "네온단차"],
                "keywords": ["사이버옹벽", "강철단차", "고가층계"],
            },
            {
                "slug": "undercity-pipe-wall",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/cliffs/undercity-pipe-wall",
                "name": "언더시티 배관 단차벽",
                "en": "Cyberpunk Undercity Pipe Retaining Wall",
                "tags": ["cyberpunk", "cliff", "언더시티벽", "배관옹벽", "지하단차"],
                "keywords": ["언더시티옹벽", "배관단차", "하층도시벽"],
            },
        ],
        "fences": [
            {
                "slug": "holo-security-barrier",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/fences/holo-security-barrier",
                "name": "홀로그램 보안 방벽",
                "en": "Cyberpunk Hologram Security Barrier",
                "tags": ["cyberpunk", "fence", "홀로그램방벽", "보안울타리", "사이버펜스"],
                "keywords": ["보안방벽", "홀로펜스", "레이저차단막"],
            },
        ],
        "waters": [
            {
                "slug": "rain-neon-canal",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/waters/rain-neon-canal",
                "name": "네온 반사 도심 빗물 운하",
                "en": "Neon-Lit Urban Rain Canal",
                "passable": False,
                "tags": ["cyberpunk", "water", "네온운하", "사이버수로", "빗물운하"],
                "keywords": ["네온운하", "사이버수로", "도심하천"],
            },
        ],
        "roads": [
            {
                "slug": "rain-neon-asphalt",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/roads/rain-neon-asphalt",
                "name": "빗물 네온 아스팔트 도로",
                "en": "Rain-Slick Neon Asphalt Road",
                "passable": True,
                "tags": ["cyberpunk", "road", "네온도로", "빗물아스팔트", "사이버도로"],
                "keywords": ["네온아스팔트", "사이버거리", "야간도로"],
            },
        ],
        "biomes": [
            {
                "slug": "grated-catwalk-deck",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/biomes/grated-catwalk-deck",
                "name": "공업 스틸 그레이팅 데크",
                "en": "Industrial Steel Grated Catwalk Deck",
                "passable": True,
                "tags": ["cyberpunk", "biome", "그레이팅데크", "철망바닥", "공업데크"],
                "keywords": ["그레이팅", "철망통로", "메가데크"],
            },
        ],
        "bridges": [
            {
                "slug": "neon-steel-bridge",
                "dir": "tiledata/cyberpunk-city/terrain_packs_v3/bridges/neon-steel-bridge",
                "name": "사이버 네온 강철 보도교",
                "en": "Cyberpunk Neon Steel Footbridge",
                "tags": ["cyberpunk", "bridge", "다리", "네온다리", "강철보도교"],
                "keywords": ["네온보도교", "사이버다리", "운하철교"],
            },
        ],
    },
    "steampunk-city": {
        "prefix": "sp",
        "theme": "스팀펑크 도시",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "sheetPng": "public/assets/steampunk-city/steampunk-city-chipset.png",
        "tilesetJson": "src/assets/steampunkCityTileset.json",
        "sheetJson": "src/assets/steampunkCitySheet.json",
        "pinsJson": "tiledata/steampunk-city/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "brass-brick-viaduct",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/cliffs/brass-brick-viaduct",
                "name": "스팀펑크 벽돌·황동 고가 옹벽",
                "en": "Steampunk Brass & Brick Viaduct Cliff",
                "tags": ["steampunk", "cliff", "스팀펑크옹벽", "황동벽돌단차", "고가옹벽"],
                "keywords": ["황동옹벽", "벽돌고가", "증기단차"],
            },
            {
                "slug": "soot-stone-embankment",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/cliffs/soot-stone-embankment",
                "name": "그을음 석축 운하 제방",
                "en": "Steampunk Soot-Stained Stone Embankment",
                "tags": ["steampunk", "cliff", "운하제방", "그을음석축", "공업단차"],
                "keywords": ["운하제방", "석축제방", "공업석벽"],
            },
        ],
        "fences": [
            {
                "slug": "wrought-brass-rail",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/fences/wrought-brass-rail",
                "name": "주철·황동 난간 펜스",
                "en": "Steampunk Wrought-Iron & Brass Railing",
                "tags": ["steampunk", "fence", "황동난간", "주철펜스", "증기울타리"],
                "keywords": ["황동난간", "주철난간", "빅토리아펜스"],
            },
        ],
        "waters": [
            {
                "slug": "steam-canal",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/waters/steam-canal",
                "name": "스팀펑크 증기 운하",
                "en": "Steampunk Industrial Steam Canal",
                "passable": False,
                "tags": ["steampunk", "water", "증기운하", "스팀수로", "공업운하"],
                "keywords": ["증기운하", "스팀수로", "공업하천"],
            },
        ],
        "roads": [
            {
                "slug": "victorian-cobble-road",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/roads/victorian-cobble-road",
                "name": "빅토리아 조약돌 마차로",
                "en": "Victorian Cobblestone Carriage Road",
                "passable": True,
                "tags": ["steampunk", "road", "빅토리아도로", "조약돌길", "마차로"],
                "keywords": ["조약돌도로", "마차길", "증기도시도로"],
            },
        ],
        "biomes": [
            {
                "slug": "brass-boiler-deck",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/biomes/brass-boiler-deck",
                "name": "황동 리벳 보일러실 데크",
                "en": "Brass Riveted Boiler-Room Deck",
                "passable": True,
                "tags": ["steampunk", "biome", "보일러데크", "황동바닥", "기관실바닥"],
                "keywords": ["보일러실바닥", "황동판데크", "공장바닥"],
            },
        ],
        "bridges": [
            {
                "slug": "brass-rivet-bridge",
                "dir": "tiledata/steampunk-city/terrain_packs_v3/bridges/brass-rivet-bridge",
                "name": "스팀펑크 황동 리벳 철교",
                "en": "Steampunk Brass Riveted Canal Bridge",
                "tags": ["steampunk", "bridge", "다리", "황동철교", "증기운하교"],
                "keywords": ["황동철교", "리벳다리", "운하철교"],
            },
        ],
    },
    "snow-north": {
        "prefix": "sn",
        "theme": "북방 설원",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
        "sheetPng": "public/assets/snow-north/snow-north-chipset.png",
        "tilesetJson": "src/assets/snowNorthTileset.json",
        "sheetJson": "src/assets/snowNorthSheet.json",
        "pinsJson": "tiledata/snow-north/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "glacier-ice-cliff",
                "dir": "tiledata/snow-north/terrain_packs_v3/cliffs/glacier-ice-cliff",
                "name": "북방 빙하 얼음 절벽",
                "en": "Northern Glacier Ice Cliff",
                "tags": ["snow", "cliff", "빙하절벽", "얼음절벽", "설원단차"],
                "keywords": ["빙하절벽", "얼음벽", "북방단차"],
            },
        ],
        "fences": [
            {
                "slug": "frost-pine-palisade",
                "dir": "tiledata/snow-north/terrain_packs_v3/fences/frost-pine-palisade",
                "name": "북방 서리 소나무 목책",
                "en": "Northern Frost-Capped Pine Palisade",
                "tags": ["snow", "fence", "서리목책", "설원울타리", "북방목책"],
                "keywords": ["서리목책", "눈덮인울타리", "북방담장"],
            },
        ],
        "waters": [
            {
                "slug": "hot-spring",
                "dir": "tiledata/snow-north/terrain_packs_v3/waters/hot-spring",
                "name": "설원 노천 온천 수계",
                "en": "Alpine Geothermal Hot Spring",
                "passable": False,
                "tags": ["snow", "water", "설원온천", "노천온천", "온천수"],
                "keywords": ["온천", "설원온천", "지열샘"],
            },
        ],
        "roads": [
            {
                "slug": "packed-snow-trail",
                "dir": "tiledata/snow-north/terrain_packs_v3/roads/packed-snow-trail",
                "name": "다져진 설원 썰매길",
                "en": "Packed Snow Sled Trail",
                "passable": True,
                "tags": ["snow", "road", "눈길", "설원도로", "썰매길"],
                "keywords": ["설원길", "다진눈길", "북방산길"],
            },
        ],
        "biomes": [
            {
                "slug": "nordic-timber-floor",
                "dir": "tiledata/snow-north/terrain_packs_v3/biomes/nordic-timber-floor",
                "name": "노르딕 원목 대청 마루",
                "en": "Nordic Warm Timber Hall Floor",
                "passable": True,
                "tags": ["snow", "biome", "노르딕마루", "원목바닥", "산장바닥"],
                "keywords": ["노르딕바닥", "산장마루", "북방목재바닥"],
            },
        ],
    },
    "gothic-manor": {
        "prefix": "gm",
        "theme": "고딕 저택",
        "palette": "harness/object-gen-v2/palettes/gothic-manor.json",
        "sheetPng": "public/assets/gothic-manor/gothic-manor-chipset.png",
        "tilesetJson": "src/assets/gothicManorTileset.json",
        "sheetJson": "src/assets/gothicManorSheet.json",
        "pinsJson": "tiledata/gothic-manor/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "crypt-stone-terrace",
                "dir": "tiledata/gothic-manor/terrain_packs_v3/cliffs/crypt-stone-terrace",
                "name": "고딕 석조 지하묘지 단차",
                "en": "Gothic Crypt Stone Retaining Terrace",
                "tags": ["gothic", "cliff", "고딕단차", "석조테라스", "저택석축"],
                "keywords": ["고딕석축", "묘지단차", "저택옹벽"],
            },
        ],
        "fences": [
            {
                "slug": "gothic-spear-fence",
                "dir": "tiledata/gothic-manor/terrain_packs_v3/fences/gothic-spear-fence",
                "name": "고딕 첨탑 창살 철제 펜스",
                "en": "Gothic Spear-Tipped Wrought Iron Fence",
                "tags": ["gothic", "fence", "고딕펜스", "창살울타리", "묘지울타리"],
                "keywords": ["고딕철책", "창살펜스", "저택철제울타리"],
            },
        ],
        "waters": [
            {
                "slug": "moonlit-moat",
                "dir": "tiledata/gothic-manor/terrain_packs_v3/waters/moonlit-moat",
                "name": "달빛 고딕 저택 해자",
                "en": "Moonlit Gothic Manor Moat",
                "passable": False,
                "tags": ["gothic", "water", "달빛해자", "고딕연못", "저택수로"],
                "keywords": ["달빛해자", "고딕수조", "어둠연못"],
            },
        ],
        "roads": [
            {
                "slug": "moonlit-cobble-path",
                "dir": "tiledata/gothic-manor/terrain_packs_v3/roads/moonlit-cobble-path",
                "name": "달빛 고딕 석판 진입로",
                "en": "Moonlit Gothic Flagstone Path",
                "passable": True,
                "tags": ["gothic", "road", "고딕도로", "달빛석판길", "저택진입로"],
                "keywords": ["달빛돌길", "고딕진입로", "묘지석판길"],
            },
        ],
        "biomes": [
            {
                "slug": "velvet-checker-hall",
                "dir": "tiledata/gothic-manor/terrain_packs_v3/biomes/velvet-checker-hall",
                "name": "고딕 벨벳·대리석 체커 홀",
                "en": "Gothic Velvet & Marble Checker Hall",
                "passable": True,
                "tags": ["gothic", "biome", "체커대리석", "고딕홀바닥", "저택실내"],
                "keywords": ["체커바닥", "저택연회장", "고딕실내바닥"],
            },
        ],
    },
    "sky-island": {
        "prefix": "si",
        "theme": "하늘섬",
        "palette": "harness/object-gen-v2/palettes/sky-island.json",
        "sheetPng": "public/assets/sky-island/sky-island-chipset.png",
        "tilesetJson": "src/assets/skyIslandTileset.json",
        "sheetJson": "src/assets/skyIslandSheet.json",
        "pinsJson": "tiledata/sky-island/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "cloud-marble-cliff",
                "dir": "tiledata/sky-island/terrain_packs_v3/cliffs/cloud-marble-cliff",
                "name": "하늘섬 백대리석 부유 절벽",
                "en": "Sky Island Cloud Marble Cliff",
                "tags": ["sky-island", "cliff", "하늘섬절벽", "대리석절벽", "부유단차"],
                "keywords": ["천공절벽", "백대리석단차", "하늘언덕"],
            },
        ],
        "fences": [
            {
                "slug": "marble-balustrade",
                "dir": "tiledata/sky-island/terrain_packs_v3/fences/marble-balustrade",
                "name": "하늘섬 백대리석 발코니 난간",
                "en": "Celestial White Marble Balustrade",
                "tags": ["sky-island", "fence", "대리석난간", "천공난간", "발코니난간"],
                "keywords": ["대리석난간", "하늘섬울타리", "신전난간"],
            },
        ],
        "waters": [
            {
                "slug": "aether-pool",
                "dir": "tiledata/sky-island/terrain_packs_v3/waters/aether-pool",
                "name": "하늘섬 에테르 성수 연못",
                "en": "Celestial Aether Spring Pool",
                "passable": False,
                "tags": ["sky-island", "water", "에테르연못", "천공수계", "성수샘"],
                "keywords": ["에테르샘", "하늘연못", "성수"],
            },
        ],
        "roads": [
            {
                "slug": "gilded-marble-walk",
                "dir": "tiledata/sky-island/terrain_packs_v3/roads/gilded-marble-walk",
                "name": "금장 백대리석 천공 산책로",
                "en": "Gilded White-Marble Sky Walkway",
                "passable": True,
                "tags": ["sky-island", "road", "대리석도로", "천공산책로", "하늘섬길"],
                "keywords": ["대리석산책로", "금장도로", "신전통로"],
            },
        ],
        "biomes": [
            {
                "slug": "sunlit-sky-meadow",
                "dir": "tiledata/sky-island/terrain_packs_v3/biomes/sunlit-sky-meadow",
                "name": "햇살 하늘섬 초원 화단",
                "en": "Sunlit Sky-Island Meadow Turf",
                "passable": True,
                "tags": ["sky-island", "biome", "하늘초원", "부유섬잔디", "천공화단"],
                "keywords": ["하늘섬초원", "천공잔디", "부유화단"],
            },
        ],
    },
    "pirate-isles": {
        "prefix": "pi",
        "theme": "해적 군도",
        "palette": "harness/object-gen-v2/palettes/pirate-isles.json",
        "sheetPng": "public/assets/pirate-isles/pirate-isles-chipset.png",
        "tilesetJson": "src/assets/pirateIslesTileset.json",
        "sheetJson": "src/assets/pirateIslesSheet.json",
        "pinsJson": "tiledata/pirate-isles/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "coral-sea-cliff",
                "dir": "tiledata/pirate-isles/terrain_packs_v3/cliffs/coral-sea-cliff",
                "name": "해적 군도 산호 해안 절벽",
                "en": "Pirate Isles Coral Sea Cliff",
                "tags": ["pirate", "cliff", "산호절벽", "해안절벽", "섬단차"],
                "keywords": ["해안절벽", "산호단애", "열대언덕"],
            },
        ],
        "fences": [
            {
                "slug": "rope-bollard-fence",
                "dir": "tiledata/pirate-isles/terrain_packs_v3/fences/rope-bollard-fence",
                "name": "부두 밧줄·계선주 난간",
                "en": "Harbor Pier Rope & Bollard Fence",
                "tags": ["pirate", "fence", "밧줄난간", "부두울타리", "선착장난간"],
                "keywords": ["밧줄울타리", "계선주난간", "항구울타리"],
            },
        ],
        "waters": [
            {
                "slug": "tropical-lagoon",
                "dir": "tiledata/pirate-isles/terrain_packs_v3/waters/tropical-lagoon",
                "name": "열대 산호초 에메랄드 라군",
                "en": "Tropical Turquoise Coral Lagoon",
                "passable": False,
                "tags": ["pirate", "water", "라군", "열대바다", "산호초바다"],
                "keywords": ["열대라군", "산호바다", "에메랄드해변"],
            },
        ],
        "roads": [
            {
                "slug": "driftwood-boardwalk",
                "dir": "tiledata/pirate-isles/terrain_packs_v3/roads/driftwood-boardwalk",
                "name": "해변 유목 나무 판자길",
                "en": "Coastal Driftwood Plank Boardwalk",
                "passable": True,
                "tags": ["pirate", "road", "판자길", "부두산책로", "해변목도"],
                "keywords": ["유목판자길", "해변목도", "부두나무길"],
            },
        ],
        "biomes": [
            {
                "slug": "ship-plank-deck",
                "dir": "tiledata/pirate-isles/terrain_packs_v3/biomes/ship-plank-deck",
                "name": "범선 갑판 목재 바닥",
                "en": "Galleon Wooden Ship Plank Deck",
                "passable": True,
                "tags": ["pirate", "biome", "갑판바닥", "범선갑판", "선박바닥"],
                "keywords": ["범선갑판", "해적선바닥", "부두갑판"],
            },
        ],
    },
    "wasteland-ruins": {
        "prefix": "wl",
        "theme": "폐허 황무지",
        "palette": "harness/object-gen-v2/palettes/wasteland-ruins.json",
        "sheetPng": "public/assets/wasteland-ruins/wasteland-ruins-chipset.png",
        "tilesetJson": "src/assets/wastelandRuinsTileset.json",
        "sheetJson": "src/assets/wastelandRuinsSheet.json",
        "pinsJson": "tiledata/wasteland-ruins/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "rusted-rebar-cliff",
                "dir": "tiledata/wasteland-ruins/terrain_packs_v3/cliffs/rusted-rebar-cliff",
                "name": "폐허 철근 붕괴 제방 절벽",
                "en": "Wasteland Rusted Rebar Embankment",
                "tags": ["wasteland", "cliff", "폐허절벽", "붕괴옹벽", "철근제방"],
                "keywords": ["폐허옹벽", "철근단차", "황무지제방"],
            },
        ],
        "fences": [
            {
                "slug": "scrap-barbed-fence",
                "dir": "tiledata/wasteland-ruins/terrain_packs_v3/fences/scrap-barbed-fence",
                "name": "폐철판·철조망 바리케이드",
                "en": "Wasteland Scrap-Metal Barbed Barricade",
                "tags": ["wasteland", "fence", "철조망울타리", "고철바리케이드", "폐허담장"],
                "keywords": ["철조망", "폐철판담장", "황무지바리케이드"],
            },
        ],
        "waters": [
            {
                "slug": "toxic-sump",
                "dir": "tiledata/wasteland-ruins/terrain_packs_v3/waters/toxic-sump",
                "name": "황무지 오염 화학 폐수웅덩이",
                "en": "Wasteland Irradiated Chemical Sump",
                "passable": False,
                "tags": ["wasteland", "water", "화학폐수", "오염웅덩이", "황무지독늪"],
                "keywords": ["화학폐수", "오염수", "독성웅덩이"],
            },
        ],
        "roads": [
            {
                "slug": "cracked-highway",
                "dir": "tiledata/wasteland-ruins/terrain_packs_v3/roads/cracked-highway",
                "name": "균열 폐허 아스팔트 도로",
                "en": "Cracked Wasteland Ruined Highway",
                "passable": True,
                "tags": ["wasteland", "road", "폐허도로", "균열고속도로", "황무지도로"],
                "keywords": ["폐허아스팔트", "부서진도로", "황무지국도"],
            },
        ],
        "biomes": [
            {
                "slug": "scrap-metal-floor",
                "dir": "tiledata/wasteland-ruins/terrain_packs_v3/biomes/scrap-metal-floor",
                "name": "녹슨 고철판 거점 바닥",
                "en": "Rusted Welded Scrap-Metal Floor",
                "passable": True,
                "tags": ["wasteland", "biome", "고철바닥", "폐철판바닥", "거점바닥"],
                "keywords": ["고철판바닥", "벙커바닥", "황무지기지바닥"],
            },
        ],
    },
    "wizarding-world": {
        "prefix": "wz",
        "theme": "마법 학교",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "sheetPng": "public/assets/wizarding-world/wizarding-world-chipset.png",
        "tilesetJson": "src/assets/wizardingWorldTileset.json",
        "sheetJson": "src/assets/wizardingWorldSheet.json",
        "pinsJson": "tiledata/wizarding-world/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "arcane-castle-cliff",
                "dir": "tiledata/wizarding-world/terrain_packs_v3/cliffs/arcane-castle-cliff",
                "name": "마법성 하이랜드 암반 석축",
                "en": "Arcane Highland Castle Cliff",
                "tags": ["wizarding", "cliff", "마법성절벽", "하이랜드절벽", "성채암반"],
                "keywords": ["마법성단차", "고원석축", "성채절벽"],
            },
        ],
        "fences": [
            {
                "slug": "wrought-lantern-wall",
                "dir": "tiledata/wizarding-world/terrain_packs_v3/fences/wrought-lantern-wall",
                "name": "마법성 주철 랜턴 석조 담장",
                "en": "Wizarding Stone & Wrought-Iron Wall",
                "tags": ["wizarding", "fence", "마법성담장", "랜턴석조담", "기숙사울타리"],
                "keywords": ["마법성울타리", "석조철책", "학교담장"],
            },
        ],
        "waters": [
            {
                "slug": "enchanted-lake",
                "dir": "tiledata/wizarding-world/terrain_packs_v3/waters/enchanted-lake",
                "name": "마법성 신비의 검은 호수",
                "en": "Enchanted Highland Castle Loch",
                "passable": False,
                "tags": ["wizarding", "water", "마법호수", "검은호수", "신비호수"],
                "keywords": ["검은호수", "마법호수", "성호수"],
            },
        ],
        "roads": [
            {
                "slug": "cobble-alley-road",
                "dir": "tiledata/wizarding-world/terrain_packs_v3/roads/cobble-alley-road",
                "name": "마법 상점가 자갈 골목길",
                "en": "Wizarding Cobblestone Market Alley",
                "passable": True,
                "tags": ["wizarding", "road", "마법골목길", "상점가도로", "자갈길"],
                "keywords": ["마법상점가길", "자갈골목", "성채도로"],
            },
        ],
        "biomes": [
            {
                "slug": "great-hall-flagstone",
                "dir": "tiledata/wizarding-world/terrain_packs_v3/biomes/great-hall-flagstone",
                "name": "마법 학교 대연회장 판석 바닥",
                "en": "Great Hall Polished Flagstone Floor",
                "passable": True,
                "tags": ["wizarding", "biome", "대연회장바닥", "성채판석", "마법학교바닥"],
                "keywords": ["연회장판석", "성채실내바닥", "기숙사복도"],
            },
        ],
    },
    "farm-valley": {
        "prefix": "fm",
        "theme": "농장 계곡",
        "palette": "harness/object-gen-v2/palettes/farm-valley.json",
        "sheetPng": "public/assets/farm-valley/farm-valley-chipset.png",
        "tilesetJson": "src/assets/farmValleyTileset.json",
        "sheetJson": "src/assets/farmValleySheet.json",
        "pinsJson": "tiledata/farm-valley/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "meadow-earth-bank",
                "dir": "tiledata/farm-valley/terrain_packs_v3/cliffs/meadow-earth-bank",
                "name": "농장 계곡 초원 흙언덕 단차",
                "en": "Farm Valley Sunlit Earth Bank",
                "tags": ["farm", "cliff", "농장언덕", "흙언덕", "계곡단차"],
                "keywords": ["흙언덕", "농장단차", "목장언덕"],
            },
        ],
        "fences": [
            {
                "slug": "white-picket-fence",
                "dir": "tiledata/farm-valley/terrain_packs_v3/fences/white-picket-fence",
                "name": "목장 하얀 말뚝 울타리",
                "en": "Countryside White Picket Fence",
                "tags": ["farm", "fence", "하얀울타리", "목장울타리", "말뚝울타리"],
                "keywords": ["하얀말뚝", "목장펜스", "농장울타리"],
            },
        ],
        "waters": [
            {
                "slug": "creek-brook",
                "dir": "tiledata/farm-valley/terrain_packs_v3/waters/creek-brook",
                "name": "농장 계곡 맑은 시냇물",
                "en": "Sunlit Countryside Farm Brook",
                "passable": False,
                "tags": ["farm", "water", "시냇물", "농장개울", "계곡물"],
                "keywords": ["시냇물", "개울가", "농장하천"],
            },
        ],
        "roads": [
            {
                "slug": "country-dirt-lane",
                "dir": "tiledata/farm-valley/terrain_packs_v3/roads/country-dirt-lane",
                "name": "시골 농장 다짐 흙길",
                "en": "Sunlit Countryside Dirt Lane",
                "passable": True,
                "tags": ["farm", "road", "시골흙길", "농장길", "목장도로"],
                "keywords": ["다짐흙길", "농장도로", "마을오솔길"],
            },
        ],
        "biomes": [
            {
                "slug": "plowed-crop-soil",
                "dir": "tiledata/farm-valley/terrain_packs_v3/biomes/plowed-crop-soil",
                "name": "농장 이랑 밭흙 경작지",
                "en": "Plowed Furrowed Crop Field Soil",
                "passable": True,
                "tags": ["farm", "biome", "밭흙", "경작지", "농장이랑"],
                "keywords": ["밭흙", "경작지", "텃밭이랑"],
            },
        ],
    },
    "prehistoric": {
        "prefix": "ph",
        "theme": "선사 시대",
        "palette": "harness/object-gen-v2/palettes/prehistoric.json",
        "sheetPng": "public/assets/prehistoric/prehistoric-chipset.png",
        "tilesetJson": "src/assets/prehistoricTileset.json",
        "sheetJson": "src/assets/prehistoricSheet.json",
        "pinsJson": "tiledata/prehistoric/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "volcanic-basalt-cliff",
                "dir": "tiledata/prehistoric/terrain_packs_v3/cliffs/volcanic-basalt-cliff",
                "name": "선사 정글 현무암 원시 절벽",
                "en": "Prehistoric Jungle Basalt Cliff",
                "tags": ["prehistoric", "cliff", "원시절벽", "정글절벽", "현무암단애"],
                "keywords": ["원시절벽", "정글바위", "선사단차"],
            },
        ],
        "fences": [
            {
                "slug": "bone-log-palisade",
                "dir": "tiledata/prehistoric/terrain_packs_v3/fences/bone-log-palisade",
                "name": "원시 뼈·통나무 부족 목책",
                "en": "Prehistoric Tribal Bone & Log Palisade",
                "tags": ["prehistoric", "fence", "부족목책", "뼈울타리", "원시목책"],
                "keywords": ["부족울타리", "원시목책", "뼈통나무담"],
            },
        ],
        "waters": [
            {
                "slug": "tar-pit-pool",
                "dir": "tiledata/prehistoric/terrain_packs_v3/waters/tar-pit-pool",
                "name": "선사 원시 지열 타르 늪",
                "en": "Primordial Geothermal Tar Pool",
                "passable": False,
                "tags": ["prehistoric", "water", "타르늪", "원시늪", "지열웅덩이"],
                "keywords": ["타르늪", "원시지열", "선사연못"],
            },
        ],
        "roads": [
            {
                "slug": "red-clay-trail",
                "dir": "tiledata/prehistoric/terrain_packs_v3/roads/red-clay-trail",
                "name": "선사 붉은 황토 오솔길",
                "en": "Prehistoric Red Clay Jungle Trail",
                "passable": True,
                "tags": ["prehistoric", "road", "황토길", "원시오솔길", "정글길"],
                "keywords": ["붉은황토길", "선사오솔길", "부족통로"],
            },
        ],
        "biomes": [
            {
                "slug": "fern-jungle-floor",
                "dir": "tiledata/prehistoric/terrain_packs_v3/biomes/fern-jungle-floor",
                "name": "고대 양치류 정글 숲바닥",
                "en": "Ancient Fern Jungle Floor",
                "passable": True,
                "tags": ["prehistoric", "biome", "양치류정글", "원시숲바닥", "선사초원"],
                "keywords": ["정글숲바닥", "양치류바닥", "원시이끼"],
            },
        ],
    },
    "sf-station": {
        "prefix": "sf",
        "theme": "SF 정거장",
        "palette": "harness/object-gen-v2/palettes/hunter-gate.json",
        "sheetPng": "public/assets/sf-station/sf-station-chipset.png",
        "tilesetJson": "src/assets/sfStationTileset.json",
        "sheetJson": "src/assets/sfStationSheet.json",
        "pinsJson": "tiledata/sf-station/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "bulkhead-deck-cliff",
                "dir": "tiledata/sf-station/terrain_packs_v3/cliffs/bulkhead-deck-cliff",
                "name": "우주정거장 티타늄 격벽 단차",
                "en": "SF Station Titanium Bulkhead Deck",
                "tags": ["sf", "cliff", "격벽단차", "우주선갑판", "SF단차"],
                "keywords": ["격벽단차", "갑판계단", "정거장벽"],
            },
        ],
        "fences": [
            {
                "slug": "energy-glass-rail",
                "dir": "tiledata/sf-station/terrain_packs_v3/fences/energy-glass-rail",
                "name": "정거장 강화유리 에너지 난간",
                "en": "Orbital Energy-Glass Safety Railing",
                "tags": ["sf", "fence", "에너지난간", "강화유리난간", "정거장펜스"],
                "keywords": ["강화유리난간", "우주선난간", "에너지방벽"],
            },
        ],
        "waters": [
            {
                "slug": "hydroponic-basin",
                "dir": "tiledata/sf-station/terrain_packs_v3/waters/hydroponic-basin",
                "name": "우주정거장 수경재배 냉각수조",
                "en": "Orbital Hydroponic Coolant Basin",
                "passable": False,
                "tags": ["sf", "water", "수경수조", "정거장냉각수", "SF수조"],
                "keywords": ["수경수조", "냉각수조", "궤도수조"],
            },
        ],
        "roads": [
            {
                "slug": "corridor-deck-lane",
                "dir": "tiledata/sf-station/terrain_packs_v3/roads/corridor-deck-lane",
                "name": "우주정거장 중앙 통로 유도선",
                "en": "Orbital Station Guided Corridor Lane",
                "passable": True,
                "tags": ["sf", "road", "정거장통로", "유도선복도", "SF통로"],
                "keywords": ["정거장복도", "우주선통로", "유도선도로"],
            },
        ],
        "biomes": [
            {
                "slug": "titanium-hex-floor",
                "dir": "tiledata/sf-station/terrain_packs_v3/biomes/titanium-hex-floor",
                "name": "티타늄 육각 모듈 갑판 바닥",
                "en": "Titanium Hex-Grid Station Floor",
                "passable": True,
                "tags": ["sf", "biome", "티타늄바닥", "육각갑판", "정거장바닥"],
                "keywords": ["티타늄갑판", "육각모듈바닥", "함선바닥"],
            },
        ],
    },
    "occult-zombie": {
        "prefix": "oz",
        "theme": "K-오컬트",
        "palette": "harness/object-gen-v2/palettes/occult-zombie.json",
        "sheetPng": "public/assets/occult-zombie/occult-zombie-chipset.png",
        "tilesetJson": "src/assets/occultZombieTileset.json",
        "sheetJson": "src/assets/occultZombieSheet.json",
        "pinsJson": "tiledata/occult-zombie/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "talisman-stone-wall",
                "dir": "tiledata/occult-zombie/terrain_packs_v3/cliffs/talisman-stone-wall",
                "name": "오컬트 낡은 사당 석축 옹벽",
                "en": "Occult Weathered Shrine Retaining Wall",
                "tags": ["occult", "cliff", "사당석축", "오컬트옹벽", "골목단차"],
                "keywords": ["사당옹벽", "부적석축", "폐골목단차"],
            },
        ],
        "fences": [
            {
                "slug": "rusted-corrugated-wall",
                "dir": "tiledata/occult-zombie/terrain_packs_v3/fences/rusted-corrugated-wall",
                "name": "녹슨 함석판 골목 가림막",
                "en": "Rusted Corrugated-Tin Alley Fence",
                "tags": ["occult", "fence", "함석담장", "녹슨가림막", "폐골목펜스"],
                "keywords": ["함석판담장", "녹슨울타리", "봉쇄가림막"],
            },
        ],
        "waters": [
            {
                "slug": "blood-mist-stream",
                "dir": "tiledata/occult-zombie/terrain_packs_v3/waters/blood-mist-stream",
                "name": "오컬트 핏빛 안개 하천",
                "en": "Occult Crimson-Mist Drainage Stream",
                "passable": False,
                "tags": ["occult", "water", "핏빛하천", "안개수로", "오컬트물"],
                "keywords": ["핏빛수로", "저주하천", "음산한물"],
            },
        ],
        "roads": [
            {
                "slug": "damp-alley-asphalt",
                "dir": "tiledata/occult-zombie/terrain_packs_v3/roads/damp-alley-asphalt",
                "name": "습기 찬 밤골목 아스팔트",
                "en": "Damp Night-Alley Asphalt Road",
                "passable": True,
                "tags": ["occult", "road", "밤골목도로", "젖은아스팔트", "폐골목길"],
                "keywords": ["밤골목아스팔트", "뒷골목도로", "폐가도로"],
            },
        ],
        "biomes": [
            {
                "slug": "worn-linoleum-floor",
                "dir": "tiledata/occult-zombie/terrain_packs_v3/biomes/worn-linoleum-floor",
                "name": "낡은 폐건물 리놀륨 바닥",
                "en": "Worn Abandoned Hospital Linoleum Floor",
                "passable": True,
                "tags": ["occult", "biome", "리놀륨바닥", "폐병원바닥", "폐건물실내"],
                "keywords": ["폐병원바닥", "낡은장판", "폐교복도바닥"],
            },
        ],
    },
    "hunter-gate": {
        "prefix": "hg",
        "theme": "헌터 게이트",
        "palette": "harness/object-gen-v2/palettes/hunter-gate.json",
        "sheetPng": "public/assets/hunter-gate/hunter-gate-chipset.png",
        "tilesetJson": "src/assets/hunterGateTileset.json",
        "sheetJson": "src/assets/hunterGateSheet.json",
        "pinsJson": "tiledata/hunter-gate/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "mana-crystal-cliff",
                "dir": "tiledata/hunter-gate/terrain_packs_v3/cliffs/mana-crystal-cliff",
                "name": "게이트 던전 마석 암반 절벽",
                "en": "Hunter Gate Mana Crystal Cliff",
                "tags": ["hunter", "cliff", "마석절벽", "게이트절벽", "던전암반"],
                "keywords": ["마석절벽", "게이트단차", "던전절벽"],
            },
        ],
        "fences": [
            {
                "slug": "mana-pylon-barrier",
                "dir": "tiledata/hunter-gate/terrain_packs_v3/fences/mana-pylon-barrier",
                "name": "마석 파일런 결계 울타리",
                "en": "Mana Pylon Arcane Barrier Fence",
                "tags": ["hunter", "fence", "결계울타리", "마석파일런", "게이트방벽"],
                "keywords": ["마력결계", "파일런방벽", "던전울타리"],
            },
        ],
        "waters": [
            {
                "slug": "mana-rift-pool",
                "dir": "tiledata/hunter-gate/terrain_packs_v3/waters/mana-rift-pool",
                "name": "게이트 던전 마력 균열 수계",
                "en": "Dungeon Mana Rift Spring Pool",
                "passable": False,
                "tags": ["hunter", "water", "마력수조", "게이트연못", "균열샘"],
                "keywords": ["마력연못", "균열수계", "던전샘"],
            },
        ],
        "roads": [
            {
                "slug": "obsidian-rune-path",
                "dir": "tiledata/hunter-gate/terrain_packs_v3/roads/obsidian-rune-path",
                "name": "흑요석 룬 던전 통로",
                "en": "Obsidian Rune-Inlaid Dungeon Path",
                "passable": True,
                "tags": ["hunter", "road", "룬통로", "흑요석도로", "던전길"],
                "keywords": ["흑요석길", "룬던전통로", "게이트도로"],
            },
        ],
        "biomes": [
            {
                "slug": "crystal-cavern-floor",
                "dir": "tiledata/hunter-gate/terrain_packs_v3/biomes/crystal-cavern-floor",
                "name": "수정 동굴 마석 암반 바닥",
                "en": "Mana-Crystal Cavern Stone Floor",
                "passable": True,
                "tags": ["hunter", "biome", "수정동굴바닥", "마석암반", "던전바닥"],
                "keywords": ["수정동굴", "마석바닥", "게이트암반"],
            },
        ],
    },
    "modern-campus": {
        "prefix": "mcmp",
        "theme": "현대 캠퍼스",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "sheetPng": "public/assets/modern-campus/modern-campus-chipset.png",
        "tilesetJson": "src/assets/modernCampusTileset.json",
        "sheetJson": "src/assets/modernCampusSheet.json",
        "pinsJson": "tiledata/modern-campus/bgen-pins/pins-terrain-v3.json",
        "cliffs": [
            {
                "slug": "campus-brick-terrace",
                "dir": "tiledata/modern-campus/terrain_packs_v3/cliffs/campus-brick-terrace",
                "name": "대학 캠퍼스 적벽돌 광장 단차",
                "en": "University Campus Red-Brick Terrace",
                "tags": ["campus", "cliff", "캠퍼스단차", "적벽돌옹벽", "학교계단"],
                "keywords": ["캠퍼스옹벽", "적벽돌단차", "광장계단"],
            },
        ],
        "fences": [
            {
                "slug": "campus-hedge-rail",
                "dir": "tiledata/modern-campus/terrain_packs_v3/fences/campus-hedge-rail",
                "name": "캠퍼스 화단 관목·철제 난간",
                "en": "Campus Trimmed Hedge & Iron Railing",
                "tags": ["campus", "fence", "캠퍼스난간", "학교울타리", "화단관목난간"],
                "keywords": ["교정울타리", "화단난간", "캠퍼스펜스"],
            },
        ],
        "waters": [
            {
                "slug": "campus-koi-pond",
                "dir": "tiledata/modern-campus/terrain_packs_v3/waters/campus-koi-pond",
                "name": "캠퍼스 식물원 연못 수계",
                "en": "Campus Botanical Reflection Pond",
                "passable": False,
                "tags": ["campus", "water", "캠퍼스연못", "학교연못", "생태연못"],
                "keywords": ["캠퍼스연못", "식물원연못", "교정연못"],
            },
        ],
        "roads": [
            {
                "slug": "campus-brick-walk",
                "dir": "tiledata/modern-campus/terrain_packs_v3/roads/campus-brick-walk",
                "name": "대학 교정 적벽돌 보도블록",
                "en": "University Campus Red-Brick Walkway",
                "passable": True,
                "tags": ["campus", "road", "교정보도블록", "캠퍼스산책로", "적벽돌길"],
                "keywords": ["캠퍼스보도", "적벽돌산책로", "대학로"],
            },
        ],
        "biomes": [
            {
                "slug": "lecture-wood-floor",
                "dir": "tiledata/modern-campus/terrain_packs_v3/biomes/lecture-wood-floor",
                "name": "강의동 원목 마루 바닥",
                "en": "University Lecture-Hall Wood Floor",
                "passable": True,
                "tags": ["campus", "biome", "강의실바닥", "교실마루", "원목복도"],
                "keywords": ["강의실마루", "교실바닥", "도서관마루"],
            },
        ],
    },
    "atlas-biome-interior": {
        "prefix": "ai",
        "theme": "실내 · 던전 · 보스 아레나 공용",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "sheetPng": "public/assets/atlas-interior/interior-chipset.png",
        "tilesetJson": "src/assets/atlasBiomeInteriorTileset.json",
        "sheetJson": "src/assets/atlasBiomeInteriorSheet.json",
        "pinsJson": "tiledata/atlas-biome-interior/bgen-pins/pins-terrain-v3.json",
        "cliffs": [],
        "fences": [],
        "waters": [],
        "roads": [],
        "biomes": [],
        "bridges": [],
        "tracks": [],
        "waterfalls": [],
        "portals": [],
    },
}


def _merge_rpg_manifest_specs() -> None:
    """Merge 90-pack RPG terrain expansion manifest (`tiledata/rpg_terrain_v3_manifest.json`) into WORLD_TERRAIN_SPECS."""
    if not RPG_MANIFEST_JSON.is_file():
        return
    mdata = json.loads(RPG_MANIFEST_JSON.read_text(encoding="utf-8"))
    cat_map = {
        "cliff": "cliffs",
        "fence": "fences",
        "water": "waters",
        "road": "roads",
        "biome": "biomes",
        "bridge": "bridges",
        "track": "tracks",
        "waterfall": "waterfalls",
        "portal": "portals",
        "pillar": "pillars",
        "wall_bay": "wallBays",
        "wall_overlay": "wallOverlays",
    }
    for item in mdata.get("packs") or []:
        w = item["world"]
        if w not in WORLD_TERRAIN_SPECS:
            continue
        ck = cat_map[item["category"]]
        lst = WORLD_TERRAIN_SPECS[w].setdefault(ck, [])
        if any(s["slug"] == item["slug"] for s in lst):
            continue
        tags = list(item.get("tags") or [])
        kws = list(tags) + [item["slug"], item["name"]]
        entry: dict[str, Any] = {
            "slug": item["slug"],
            "dir": item["dir"],
            "name": item["name"],
            "en": item["en"],
            "palette": item["palette"],
            "passable": bool(item.get("passable", True)),
            "tags": [w, item["category"], item["pillar"]] + tags,
            "keywords": kws[:8],
            "pillar": item["pillar"],
        }
        if item.get("width") is not None:
            entry["width"] = int(item["width"])
        if item.get("height") is not None:
            entry["height"] = int(item["height"])
        if item.get("parentWall"):
            entry["parentWall"] = str(item["parentWall"])
        if item.get("bayKind"):
            entry["bayKind"] = str(item["bayKind"])
        if item.get("overlayKind"):
            entry["overlayKind"] = str(item["overlayKind"])
        if item.get("climbable"):
            entry["climbable"] = True
        if item.get("extensibleHeight"):
            entry["extensibleHeight"] = True
        if item.get("alphaEdge"):
            entry["alphaEdge"] = True
        if item.get("edgeStyle"):
            entry["edgeStyle"] = str(item["edgeStyle"])
        if item.get("terrainPriority") is not None:
            entry["terrainPriority"] = int(item["terrainPriority"])
        lst.append(entry)


_merge_rpg_manifest_specs()


def bake_world(world_slug: str, *, dry: bool = False) -> dict[str, Any]:
    cfg = WORLD_TERRAIN_SPECS[world_slug]
    pfx = cfg["prefix"]
    theme = cfg["theme"]
    default_pal_path = REPO_ROOT / cfg["palette"]
    pal_set_cache: dict[str, set[tuple[int, int, int]]] = {}

    def _spec_pal_path(spec: dict[str, Any]) -> Path:
        return REPO_ROOT / spec.get("palette", cfg["palette"])

    def _spec_pal_set(spec: dict[str, Any]) -> set[tuple[int, int, int]]:
        pp = _spec_pal_path(spec)
        key = str(pp)
        if key not in pal_set_cache:
            pal_set_cache[key] = load_palette(pp)
        return pal_set_cache[key]

    # 1. Verify every pack folder strictly against its palette
    errors: list[str] = []
    cliff_loaded: dict[str, dict[str, Image.Image]] = {}
    cliff_mid_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("cliffs", []):
        rdir = REPO_ROOT / spec["dir"]
        ok, _m, errs = verify_terrain_pack_dir(rdir, kind="cliff", palette_path=_spec_pal_path(spec))
        if not ok:
            errors.append(f"{world_slug}/cliff/{spec['slug']}: {errs[:5]}")
        imgs: dict[str, Image.Image] = {}
        for name in list(CLIFF_TILE_NAMES) + list(CLIFF_VARIANT_TILE_NAMES):
            p = rdir / f"{name}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
            imgs[f"{name}.png"] = im
        cliff_loaded[spec["slug"]] = imgs
        if (rdir / "face_mid_l.png").is_file():
            allowed_pal = _spec_pal_set(spec)
            mid_imgs: dict[str, Image.Image] = {}
            for mname in CLIFF_MID_TILE_NAMES:
                mp = rdir / f"{mname}.png"
                if not mp.is_file():
                    errors.append(f"Missing {mp}")
                    continue
                mim = Image.open(mp).convert("RGBA")
                if mim.size != (T, T):
                    errors.append(f"{mp}: expected 16x16, got {mim.size}")
                    continue
                res = verify_sprite(mp, allowed_pal, forbid_pure_black=True)
                if res.errors:
                    errors.append(f"{mp}: {'; '.join(res.errors)}")
                mid_imgs[f"{mname}.png"] = mim
            cliff_mid_loaded[spec["slug"]] = mid_imgs

    fence_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("fences", []):
        rdir = REPO_ROOT / spec["dir"]
        ok, _m, errs = verify_terrain_pack_dir(rdir, kind="fence", palette_path=_spec_pal_path(spec))
        if not ok:
            errors.append(f"{world_slug}/fence/{spec['slug']}: {errs[:5]}")
        imgs = {}
        for m in MASKS_16:
            p = rdir / f"m_{m:02d}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
            imgs[f"m_{m:02d}.png"] = im
        fence_loaded[spec["slug"]] = imgs

    track_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("tracks", []):
        rdir = REPO_ROOT / spec["dir"]
        ok, _m, errs = verify_terrain_pack_dir(rdir, kind="fence", palette_path=_spec_pal_path(spec))
        if not ok:
            errors.append(f"{world_slug}/track/{spec['slug']}: {errs[:5]}")
        imgs = {}
        for m in MASKS_16:
            p = rdir / f"m_{m:02d}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
            imgs[f"m_{m:02d}.png"] = im
        track_loaded[spec["slug"]] = imgs

    blob_categories = [
        ("waters", "water", "water", "water", False),
        ("roads", "road", "road", "path", True),
        ("biomes", "biome", "biome", "ground", True),
    ]
    blob_loaded: dict[str, dict[str, dict[str, Image.Image]]] = {"waters": {}, "roads": {}, "biomes": {}}
    blob_files = [f"m_{m:03d}.png" for m in CANON_MASKS] + [f"v_{i}.png" for i in range(5)] + ["outer.png"]
    for cat_key, vkind, _mid, _role, _def_pass in blob_categories:
        for spec in cfg.get(cat_key, []):
            rdir = REPO_ROOT / spec["dir"]
            is_alpha = bool(spec.get("alphaEdge", False))
            allowed_pal = _spec_pal_set(spec) if is_alpha else None
            if not is_alpha:
                ok, _m, errs = verify_terrain_pack_dir(rdir, kind=vkind, palette_path=_spec_pal_path(spec))
                if not ok:
                    errors.append(f"{world_slug}/{vkind}/{spec['slug']}: {errs[:5]}")
            imgs = {}
            for fname in blob_files:
                p = rdir / fname
                if not p.is_file():
                    errors.append(f"Missing {p}")
                    continue
                im = Image.open(p).convert("RGBA")
                if im.size != (T, T):
                    errors.append(f"{p}: expected 16x16, got {im.size}")
                if is_alpha and allowed_pal is not None:
                    res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
                    if res.errors:
                        errors.append(f"{p}: {'; '.join(res.errors)}")
                imgs[fname] = im
            blob_loaded[cat_key][spec["slug"]] = imgs

    bridge_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("bridges", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        imgs = {}
        for bname in BRIDGE_TILE_NAMES:
            p = rdir / f"{bname}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
                continue
            res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
            if res.errors:
                errors.append(f"{p}: {'; '.join(res.errors)}")
            imgs[f"{bname}.png"] = im
        bridge_loaded[spec["slug"]] = imgs

    waterfall_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("waterfalls", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        imgs = {}
        for wname in WATERFALL_TILE_NAMES:
            p = rdir / f"{wname}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
                continue
            res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
            if res.errors:
                errors.append(f"{p}: {'; '.join(res.errors)}")
            imgs[f"{wname}.png"] = im
        waterfall_loaded[spec["slug"]] = imgs

    portal_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("portals", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        imgs = {}
        for pname in PORTAL_TILE_NAMES:
            p = rdir / f"{pname}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
                continue
            res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
            if res.errors:
                errors.append(f"{p}: {'; '.join(res.errors)}")
            imgs[f"{pname}.png"] = im
        portal_loaded[spec["slug"]] = imgs

    pillar_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("pillars", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        pw = int(spec.get("width", 1))
        names = PILLAR_2W_TILE_NAMES if pw == 2 else PILLAR_1W_TILE_NAMES
        imgs = {}
        for pname in names:
            p = rdir / f"{pname}.png"
            if not p.is_file():
                errors.append(f"Missing {p}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (T, T):
                errors.append(f"{p}: expected 16x16, got {im.size}")
                continue
            res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
            if res.errors:
                errors.append(f"{p}: {'; '.join(res.errors)}")
            imgs[f"{pname}.png"] = im
        pillar_loaded[spec["slug"]] = imgs

    wall_bay_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("wallBays", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        bw = int(spec.get("width", 1))
        bh = int(spec.get("height", 3))
        imgs = {}
        for r in range(bh):
            for c in range(bw):
                pname = f"t_{c}_{r}"
                p = rdir / f"{pname}.png"
                if not p.is_file():
                    errors.append(f"Missing {p}")
                    continue
                im = Image.open(p).convert("RGBA")
                if im.size != (T, T):
                    errors.append(f"{p}: expected 16x16, got {im.size}")
                    continue
                if np.any(np.asarray(im)[:, :, 3] != 255):
                    errors.append(f"{p}: wall_bay tile must be opaque (alpha==255)")
                    continue
                res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
                if res.errors:
                    errors.append(f"{p}: {'; '.join(res.errors)}")
                imgs[f"{pname}.png"] = im
        wall_bay_loaded[spec["slug"]] = imgs

    wall_overlay_loaded: dict[str, dict[str, Image.Image]] = {}
    for spec in cfg.get("wallOverlays", []):
        rdir = REPO_ROOT / spec["dir"]
        allowed_pal = _spec_pal_set(spec)
        ow = int(spec.get("width", 1))
        oh = int(spec.get("height", 2))
        imgs = {}
        for r in range(oh):
            for c in range(ow):
                pname = f"t_{c}_{r}"
                p = rdir / f"{pname}.png"
                if not p.is_file():
                    errors.append(f"Missing {p}")
                    continue
                im = Image.open(p).convert("RGBA")
                if im.size != (T, T):
                    errors.append(f"{p}: expected 16x16, got {im.size}")
                    continue
                res = verify_sprite(p, allowed_pal, forbid_pure_black=True)
                if res.errors:
                    errors.append(f"{p}: {'; '.join(res.errors)}")
                imgs[f"{pname}.png"] = im
        wall_overlay_loaded[spec["slug"]] = imgs

    if errors:
        raise RuntimeError(f"Verification failed for {world_slug}:\n" + "\n".join(errors[:25]))

    # 2. Load tileset, sheet PNG, and pin lockfile
    png_path = REPO_ROOT / cfg["sheetPng"]
    ts_path = REPO_ROOT / cfg["tilesetJson"]
    sh_path = REPO_ROOT / cfg["sheetJson"]
    pins_path = REPO_ROOT / cfg["pinsJson"]
    pins_path.parent.mkdir(parents=True, exist_ok=True)

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    owned_at_ids: set[str] = set()
    owned_tg_ids: set[str] = set()
    owned_kit_ids: set[str] = set()
    for s in cfg["cliffs"]:
        slug = s["slug"]
        owned_tg_ids.update({
            f"{pfx}:cliff-{slug}",
            f"{pfx}:cliff-{slug}-variants",
            f"{pfx}:stair-{slug}",
            f"{pfx}:cliff-{slug}-mid",
        })
        owned_kit_ids.update({
            f"{pfx}-cliff-{slug}-facade",
            f"{pfx}-cliff-{slug}-facade-wide",
            f"{pfx}-stair-{slug}-section",
            f"{pfx}-cliff-{slug}-facade-tall3",
            f"{pfx}-cliff-{slug}-facade-wide-tall3",
            f"{pfx}-stair-{slug}-tall3",
            f"{pfx}-cliff-{slug}-facade-tall4",
            f"{pfx}-cliff-{slug}-facade-wide-tall4",
            f"{pfx}-stair-{slug}-tall4",
        })
    for s in cfg["fences"]:
        slug = s["slug"]
        owned_at_ids.add(f"{pfx}-at-fence-{slug}")
        owned_tg_ids.add(f"{pfx}:at-fence-{slug}")
    for cat_key, _vkind, id_mid, _role, _def_pass in blob_categories:
        for s in cfg.get(cat_key, []):
            slug = s["slug"]
            owned_at_ids.add(f"{pfx}-at-{id_mid}-{slug}")
            owned_tg_ids.update({f"{pfx}:at-{id_mid}-{slug}", f"{pfx}:at-{id_mid}-outer-{slug}"})
    for s in cfg.get("bridges", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:bridge-{slug}")
        owned_kit_ids.update({f"{pfx}-bridge-{slug}-h", f"{pfx}-bridge-{slug}-v"})
    for s in cfg.get("tracks", []):
        slug = s["slug"]
        owned_at_ids.add(f"{pfx}-at-track-{slug}")
        owned_tg_ids.add(f"{pfx}:at-track-{slug}")
    for s in cfg.get("waterfalls", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:waterfall-{slug}")
        owned_kit_ids.update({f"{pfx}-waterfall-{slug}", f"{pfx}-waterfall-{slug}-mid"})
    for s in cfg.get("portals", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:portal-{slug}")
        owned_kit_ids.add(f"{pfx}-portal-{slug}")
    for s in cfg.get("pillars", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:pillar-{slug}")
        owned_kit_ids.update({
            f"{pfx}-pillar-{slug}-h2",
            f"{pfx}-pillar-{slug}-h3",
            f"{pfx}-pillar-{slug}-h4",
            f"{pfx}-pillar-{slug}-broken",
        })
    for s in cfg.get("wallBays", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:wall-bay-{slug}")
        owned_kit_ids.add(f"{pfx}-wall-bay-{slug}")
    for s in cfg.get("wallOverlays", []):
        slug = s["slug"]
        owned_tg_ids.add(f"{pfx}:wall-overlay-{slug}")
        owned_kit_ids.add(f"{pfx}-wall-overlay-{slug}")

    prev_own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and prev_own.get("cells"):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), f"{world_slug}: pinned tid < base_count"
    own = {"version": 1, "world": world_slug, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, Any], dict[str, bool], str]] = {}

    def alloc_slot(
        pkey: str,
        cell_im: Image.Image,
        mobj: dict[str, Any],
        passability: dict[str, bool],
        priority: str = "lower",
    ) -> int:
        nonlocal count
        if pkey in own["cells"]:
            slot_tid = own["cells"][pkey]
        else:
            slot_tid = count
            own["cells"][pkey] = slot_tid
            count += 1
        mine[slot_tid] = (cell_im, mobj, passability, priority)
        return slot_tid

    new_autotiles: list[dict[str, Any]] = []
    new_groups: list[dict[str, Any]] = []
    new_kits: list[dict[str, Any]] = []

    # 3. Bake Cliffs (16 standard + 6 extra 48x32 variants → 3x2 + 5x2 wide + 1x2 stair)
    for spec in cfg["cliffs"]:
        slug = spec["slug"]
        cg_id = f"{pfx}:cliff-{slug}"
        vg_id = f"{pfx}:cliff-{slug}-variants"
        sg_id = f"{pfx}:stair-{slug}"
        cname = spec["name"]
        ctags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{cname} ({spec['en']}) — 키워드: {kw_str}. "
            "상단 테두리 + 48×32 무반복 3/4 남향 2칸 높이 절벽면 + 통행 가능 계단 단차 세트."
        )
        imgs = cliff_loaded[slug]
        tmap: dict[str, int] = {}
        cliff_tids: list[int] = []
        stair_tids: list[int] = []

        for name in CLIFF_TILE_NAMES:
            pkey = f"{pfx}:cliff:{slug}:{name}"
            if name.startswith("rim_"):
                mobj = {
                    "label": f"{cname} 상단 테두리 ({name})",
                    "description": desc,
                    "role": "edge",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": ctags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                tid = alloc_slot(pkey, imgs[f"{name}.png"], mobj, _rim_passability(name), "lower")
                cliff_tids.append(tid)
            elif name.startswith("face_"):
                mobj = {
                    "label": f"{cname} 절벽면 ({name})",
                    "description": desc,
                    "role": "edge",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ctags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                tid = alloc_slot(pkey, imgs[f"{name}.png"], mobj, BLOCK, "lower")
                cliff_tids.append(tid)
            else:
                mobj = {
                    "label": f"{cname} 계단 ({name})",
                    "description": f"{cname} 단차를 오르내리는 통행 가능 계단.",
                    "role": "path",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": _sanitize_tags(ctags + ["계단", "stairs", "stair"], world_slug),
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                tid = alloc_slot(pkey, imgs[f"{name}.png"], mobj, PASS, "lower")
                stair_tids.append(tid)
            tmap[name] = tid

        vtmap: dict[str, int] = {}
        variant_tids: list[int] = []
        for vname in CLIFF_VARIANT_TILE_NAMES:
            vpkey = f"{pfx}:cliff:{slug}:{vname}"
            if vname.startswith("rim_"):
                base_rim = "rim_n" if vname.startswith("rim_n") else "rim_s"
                vmobj = {
                    "label": f"{cname} 상단 테두리 변주 ({vname})",
                    "description": desc,
                    "role": "edge",
                    "passage": "passable",
                    "defaultLayer": "lower",
                    "tags": ctags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                vtid = alloc_slot(vpkey, imgs[f"{vname}.png"], vmobj, _rim_passability(base_rim), "lower")
            else:
                vmobj = {
                    "label": f"{cname} 절벽면 변주 ({vname})",
                    "description": desc,
                    "role": "edge",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ctags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                vtid = alloc_slot(vpkey, imgs[f"{vname}.png"], vmobj, BLOCK, "lower")
            vtmap[vname] = vtid
            variant_tids.append(vtid)

        new_groups.extend([
            {
                "id": cg_id,
                "name": cname,
                "role": "edge",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": cliff_tids,
                "description": desc,
                "placementRules": "상단 고지대 가장자리에 rim_*을 두르고 남쪽 아래 2줄에 face_top/bot을 깔아 3/4 고저차 단차를 만든다.",
                "source": "bundled-default",
                "confidence": "high",
            },
            {
                "id": vg_id,
                "name": f"{cname} · 무반복 변주",
                "role": "edge",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": variant_tids,
                "description": f"{cname} 48×32 3-변주 연속 암벽·테두리 변주 타일 묶음.",
                "placementRules": "긴 절벽 구간에 m0/m1/m2를 번갈아 배치해 16px 반복감을 제거한다.",
                "source": "bundled-default",
                "confidence": "high",
            },
            {
                "id": sg_id,
                "name": f"{cname} · 계단",
                "role": "path",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": stair_tids,
                "description": f"{cname} 절벽면에 끼워 고지대와 저지대를 잇는 1×2 통행 가능 계단.",
                "placementRules": "절벽 face_top/face_bot 두 줄을 대체해 세로 2칸 계단으로 배치한다.",
                "source": "bundled-default",
                "confidence": "high",
            },
        ])

        new_kits.extend([
            {
                "id": f"{pfx}-cliff-{slug}-facade",
                "kind": "section",
                "name": f"{cname} 절벽면 (3×2)",
                "width": 3,
                "height": 2,
                "tileSize": T,
                "rows": [
                    {"tiles": [tmap["face_top_l"], tmap["face_top_m"], tmap["face_top_r"]], "upperTiles": [-1, -1, -1]},
                    {"tiles": [tmap["face_bot_l"], tmap["face_bot_m"], tmap["face_bot_r"]], "upperTiles": [-1, -1, -1]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{cname}({spec['en']}) 3/4 남향 2칸 높이 절벽 단면(3×2).",
                    "placementRules": "1층(lower). 좁은 3칸 고지대 남쪽 끝에 배치.",
                    "tags": ctags,
                    "role": "edge",
                    "repeatability": "repeat",
                    "layerHome": "lower",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "horizontal",
                },
            },
            {
                "id": f"{pfx}-cliff-{slug}-facade-wide",
                "kind": "section",
                "name": f"{cname} 무반복 절벽면 (5×2)",
                "width": 5,
                "height": 2,
                "tileSize": T,
                "rows": [
                    {"tiles": [tmap["face_top_l"], tmap["face_top_m"], vtmap["face_top_m1"], vtmap["face_top_m2"], tmap["face_top_r"]], "upperTiles": [-1, -1, -1, -1, -1]},
                    {"tiles": [tmap["face_bot_l"], tmap["face_bot_m"], vtmap["face_bot_m1"], vtmap["face_bot_m2"], tmap["face_bot_r"]], "upperTiles": [-1, -1, -1, -1, -1]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{cname}({spec['en']}) 48×32 연속 3-변주 무반복 절벽 단면(5×2).",
                    "placementRules": "1층(lower). 넓은 고지대·언덕 남쪽 끝에 5×2 단위로 배치해 16px 반복 줄무늬를 제거한다.",
                    "tags": _sanitize_tags(ctags + ["wide-cliff", "non-repeating"], world_slug),
                    "role": "edge",
                    "repeatability": "repeat",
                    "layerHome": "lower",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "horizontal",
                },
            },
            {
                "id": f"{pfx}-stair-{slug}-section",
                "kind": "section",
                "name": f"{cname} 계단 (1×2)",
                "width": 1,
                "height": 2,
                "tileSize": T,
                "rows": [
                    {"tiles": [tmap["stair_top"]], "upperTiles": [-1]},
                    {"tiles": [tmap["stair_bot"]], "upperTiles": [-1]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{cname}({spec['en']}) 절벽면에 끼워 오르내리는 1×2 계단.",
                    "placementRules": "1층(lower). 절벽면 2줄 위치에 배치해 통행 가능한 오르막·내리막을 만든다.",
                    "tags": _sanitize_tags(ctags + ["계단", "stairs", "stair"], world_slug),
                    "role": "path",
                    "repeatability": "repeat",
                    "layerHome": "lower",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "horizontal",
                },
            },
        ])

        if slug in cliff_mid_loaded:
            mimgs = cliff_mid_loaded[slug]
            mtmap: dict[str, int] = {}
            mid_tids: list[int] = []
            for mname in CLIFF_MID_TILE_NAMES:
                is_stair_mid = mname == "stair_mid"
                pkey = f"{pfx}:cliff:{slug}:{mname}"
                mobj = {
                    "label": f"{cname} ({mname})",
                    "description": f"{cname}({spec['en']}) 가변 높이 N칸 세로 확장 중단 타일.",
                    "role": "path" if is_stair_mid else "edge",
                    "passage": "passable" if is_stair_mid else "solid",
                    "defaultLayer": "lower",
                    "tags": _sanitize_tags(ctags + (["계단", "stairs", "stair"] if is_stair_mid else ["variable-height", "tall-wall"]), world_slug),
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat",
                }
                tid = alloc_slot(pkey, mimgs[f"{mname}.png"], mobj, PASS if is_stair_mid else BLOCK, "lower")
                mtmap[mname] = tid
                mid_tids.append(tid)
            new_groups.append({
                "id": f"{pfx}:cliff-{slug}-mid",
                "name": f"{cname} · N칸 확장 중단",
                "role": "edge",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": mid_tids,
                "description": f"{cname} 3·4·5·N칸 세로 확장용 중단 암벽/벽면(l/m0/m1/m2/r) 및 중단 계단 타일 묶음.",
                "placementRules": "face_top과 face_bot 사이에 원하는 높이만큼 세로 반복 배치한다(3칸=1줄, 4칸=2줄, N칸=N-2줄).",
                "source": "bundled-default",
                "confidence": "high",
            })
            row_top3 = {"tiles": [tmap["face_top_l"], tmap["face_top_m"], tmap["face_top_r"]], "upperTiles": [-1, -1, -1]}
            row_mid3 = {"tiles": [mtmap["face_mid_l"], mtmap["face_mid_m0"], mtmap["face_mid_r"]], "upperTiles": [-1, -1, -1]}
            row_bot3 = {"tiles": [tmap["face_bot_l"], tmap["face_bot_m"], tmap["face_bot_r"]], "upperTiles": [-1, -1, -1]}
            row_top5 = {"tiles": [tmap["face_top_l"], tmap["face_top_m"], vtmap["face_top_m1"], vtmap["face_top_m2"], tmap["face_top_r"]], "upperTiles": [-1, -1, -1, -1, -1]}
            row_mid5 = {"tiles": [mtmap["face_mid_l"], mtmap["face_mid_m0"], mtmap["face_mid_m1"], mtmap["face_mid_m2"], mtmap["face_mid_r"]], "upperTiles": [-1, -1, -1, -1, -1]}
            row_bot5 = {"tiles": [tmap["face_bot_l"], tmap["face_bot_m"], vtmap["face_bot_m1"], vtmap["face_bot_m2"], tmap["face_bot_r"]], "upperTiles": [-1, -1, -1, -1, -1]}
            for h_val, mid_count in ((3, 1), (4, 2)):
                h_tag = f"tall{h_val}"
                new_kits.extend([
                    {
                        "id": f"{pfx}-cliff-{slug}-facade-{h_tag}",
                        "kind": "section",
                        "name": f"{cname} 절벽면 (3×{h_val})",
                        "width": 3,
                        "height": h_val,
                        "tileSize": T,
                        "rows": [row_top3] + [dict(row_mid3) for _ in range(mid_count)] + [row_bot3],
                        "learnedFrom": "db-authored",
                        "ai": {
                            "description": f"{cname}({spec['en']}) {h_val}칸 높이 고천장/대절벽 단면(3×{h_val}).",
                            "placementRules": f"1층(lower). {h_val}칸 높이 벽·절벽에 배치. 더 높이려면 mid 행을 세로 반복한다.",
                            "tags": _sanitize_tags(ctags + [h_tag, "variable-height"], world_slug),
                            "role": "edge",
                            "repeatability": "repeat",
                            "layerHome": "lower",
                            "themes": [theme],
                            "origin": "ai",
                            "confidence": "high",
                            "growthAxis": "horizontal",
                        },
                    },
                    {
                        "id": f"{pfx}-cliff-{slug}-facade-wide-{h_tag}",
                        "kind": "section",
                        "name": f"{cname} 무반복 절벽면 (5×{h_val})",
                        "width": 5,
                        "height": h_val,
                        "tileSize": T,
                        "rows": [row_top5] + [dict(row_mid5) for _ in range(mid_count)] + [row_bot5],
                        "learnedFrom": "db-authored",
                        "ai": {
                            "description": f"{cname}({spec['en']}) {h_val}칸 높이 3-변주 무반복 단면(5×{h_val}).",
                            "placementRules": f"1층(lower). 넓은 {h_val}칸 고천장·대협곡 단차에 5×{h_val} 단위로 배치.",
                            "tags": _sanitize_tags(ctags + ["wide-cliff", h_tag, "variable-height"], world_slug),
                            "role": "edge",
                            "repeatability": "repeat",
                            "layerHome": "lower",
                            "themes": [theme],
                            "origin": "ai",
                            "confidence": "high",
                            "growthAxis": "horizontal",
                        },
                    },
                    {
                        "id": f"{pfx}-stair-{slug}-{h_tag}",
                        "kind": "section",
                        "name": f"{cname} 계단 (1×{h_val})",
                        "width": 1,
                        "height": h_val,
                        "tileSize": T,
                        "rows": (
                            [{"tiles": [tmap["stair_top"]], "upperTiles": [-1]}]
                            + [{"tiles": [mtmap["stair_mid"]], "upperTiles": [-1]} for _ in range(mid_count)]
                            + [{"tiles": [tmap["stair_bot"]], "upperTiles": [-1]}]
                        ),
                        "learnedFrom": "db-authored",
                        "ai": {
                            "description": f"{cname}({spec['en']}) {h_val}칸 높이 절벽·벽체 전용 1×{h_val} 계단.",
                            "placementRules": f"1층(lower). {h_val}칸 절벽면에 끼워 통행 가능한 긴 계단을 만든다.",
                            "tags": _sanitize_tags(ctags + ["계단", "stairs", "stair", h_tag], world_slug),
                            "role": "path",
                            "repeatability": "repeat",
                            "layerHome": "lower",
                            "themes": [theme],
                            "origin": "ai",
                            "confidence": "high",
                            "growthAxis": "horizontal",
                        },
                    },
                ])

    # 4. Bake Fences (4-way 16-mask upper-layer solid)
    for spec in cfg["fences"]:
        slug = spec["slug"]
        at_id = f"{pfx}-at-fence-{slug}"
        tg_id = f"{pfx}:at-fence-{slug}"
        fname = spec["name"]
        ftags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{fname} ({spec['en']}) — 키워드: {kw_str}. "
            "투명 배경 4방 16-마스크 울타리·담장 오토타일(상위 레이어, 통행 차단)."
        )
        imgs = fence_loaded[slug]
        vm: dict[str, int] = {}
        members: list[int] = []
        for m in MASKS_16:
            pkey = f"{pfx}:at-fence:{slug}:m:{m:02d}"
            mobj = {
                "label": f"{fname} (mask {m})",
                "description": desc,
                "role": "edge",
                "passage": "solid",
                "defaultLayer": "upper",
                "tags": ftags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "auto",
            }
            tid = alloc_slot(pkey, imgs[f"m_{m:02d}.png"], mobj, BLOCK, "lower")
            vm[str(m)] = tid
            members.append(tid)

        new_autotiles.append({
            "id": at_id,
            "name": fname,
            "neighborhood": 4,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": vm,
            "layer": "upper",
            "edgeConnects": True,
        })
        new_groups.append({
            "id": tg_id,
            "name": fname,
            "role": "edge",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": members,
            "description": desc,
            "placementRules": "상위 레이어(upper)에 선형·사각 테두리로 그리면 4방 연결(ㄱ·T·십자)이 자동 완성된다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # 5. Bake Waters, Roads, and Biomes (8-way 47-blob + 4x4 interiorVariants + outer bank/ground)
    for cat_key, _vkind, id_mid, role, default_passable in blob_categories:
        for spec in cfg.get(cat_key, []):
            slug = spec["slug"]
            at_id = f"{pfx}-at-{id_mid}-{slug}"
            tg_id = f"{pfx}:at-{id_mid}-{slug}"
            outer_tg_id = f"{pfx}:at-{id_mid}-outer-{slug}"
            wname = spec["name"]
            wtags = _sanitize_tags(list(spec["tags"]), world_slug)
            passable = bool(spec.get("passable", default_passable))
            pf = PASS if passable else BLOCK
            passage_label = "passable" if passable else "blocked"
            kw_str = " · ".join(spec["keywords"])
            desc = (
                f"{wname} ({spec['en']}) — 키워드: {kw_str}. "
                "64×64 공유 이음매 8방 47-블롭 오토타일(4×4 내부 변주 포함)."
            )
            imgs = blob_loaded[cat_key][slug]
            canon_tids: dict[int, int] = {}
            members = []
            for m in CANON_MASKS:
                pkey = f"{pfx}:at-{id_mid}:{slug}:m:{m:03d}"
                mobj = {
                    "label": f"{wname} (mask {m})",
                    "description": desc,
                    "role": role,
                    "passage": passage_label,
                    "defaultLayer": "lower",
                    "tags": wtags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                }
                tid = alloc_slot(pkey, imgs[f"m_{m:03d}.png"], mobj, pf, "lower")
                canon_tids[m] = tid
                members.append(tid)

            var_tids: list[int] = [canon_tids[255]]
            for vi in range(5):
                pkey = f"{pfx}:at-{id_mid}:{slug}:v:{vi}"
                mobj = {
                    "label": f"{wname} (내부 변주 {vi + 1})",
                    "description": desc,
                    "role": role,
                    "passage": passage_label,
                    "defaultLayer": "lower",
                    "tags": wtags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                }
                vtid = alloc_slot(pkey, imgs[f"v_{vi}.png"], mobj, pf, "lower")
                var_tids.append(vtid)
                members.append(vtid)

            outer_pkey = f"{pfx}:at-{id_mid}:{slug}:outer"
            outer_mobj = {
                "label": f"{wname} 주변 지면",
                "description": f"{wname} 외곽과 맞물리는 주변 지면 타일.",
                "role": "ground",
                "passage": "passable",
                "defaultLayer": "lower",
                "tags": wtags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            }
            outer_tid = alloc_slot(outer_pkey, imgs["outer.png"], outer_mobj, PASS, "lower")

            vm = {str(m): canon_tids[canon_mask(m)] for m in range(256)}
            interior_4x4 = [var_tids[idx] for idx in INTERIOR_4X4_PATTERN]
            is_alpha = bool(spec.get("alphaEdge", False))
            at_entry: dict[str, Any] = {
                "id": at_id,
                "name": wname,
                "neighborhood": 8,
                "memberTileIds": members,
                "connectTileIds": members,
                "variantMap": vm,
                "interiorVariants": [interior_4x4],
                "interiorMode": "hash",
                "layer": "lowerOverlay" if is_alpha else "lower",
                "edgeConnects": True,
            }
            if is_alpha:
                at_entry["alphaEdge"] = True
                if spec.get("terrainPriority") is not None:
                    at_entry["terrainPriority"] = int(spec["terrainPriority"])

            new_autotiles.append(at_entry)
            new_groups.append({
                "id": tg_id,
                "name": wname,
                "role": role,
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": members,
                "description": desc,
                "placementRules": (
                    "2층(lowerOverlay) 투명 알파 엣지 47-블롭. 어떤 1층 바닥 위에 칠해도 외곽이 투명하게 스며들며 8방 경계와 4×4 내부 변주가 자동 연결된다."
                    if is_alpha
                    else "1층(lower)에 칠하면 8방 47-블롭 경계와 4×4 내부 변주가 자동 연결된다."
                ),
                "source": "bundled-default",
                "confidence": "high",
            })
            new_groups.append({
                "id": outer_tg_id,
                "name": f"{wname} · 외곽 지면",
                "role": "ground",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": [outer_tid],
                "description": f"{wname} 바깥 경계와 매끄럽게 이어지는 기본 지면.",
                "placementRules": "주변 바닥에 깔아 경계를 자연스럽게 맞춘다.",
                "source": "bundled-default",
                "confidence": "high",
            })

    # 6. Bake Walkable Water Bridges (upper-layer priority='lower' overriding impassable water below)
    for spec in cfg.get("bridges", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:bridge-{slug}"
        bname_ko = spec["name"]
        btags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{bname_ko} ({spec['en']}) — 키워드: {kw_str}. "
            "투명 배경 상위 레이어(upper) 통행 가능 수상 교량(가로 3×1 · 세로 1×3 킷)."
        )
        imgs = bridge_loaded[slug]
        bmap: dict[str, int] = {}
        btids: list[int] = []
        for piece in BRIDGE_TILE_NAMES:
            pkey = f"{pfx}:bridge:{slug}:{piece}"
            mobj = {
                "label": f"{bname_ko} ({piece})",
                "description": desc,
                "role": "path",
                "passage": "passable",
                "defaultLayer": "upper",
                "tags": btags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            }
            # MZ top-down collision: upperTiles with priority='lower' + PASS overrides impassable water on lowerTiles
            tid = alloc_slot(pkey, imgs[f"{piece}.png"], mobj, PASS, "lower")
            bmap[piece] = tid
            btids.append(tid)

        new_groups.append({
            "id": tg_id,
            "name": bname_ko,
            "role": "path",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": btids,
            "description": desc,
            "placementRules": "물(하위 레이어) 위의 상위 레이어(upper)에 놓아 통행 가능한 다리를 만든다.",
            "source": "bundled-default",
            "confidence": "high",
        })
        new_kits.extend([
            {
                "id": f"{pfx}-bridge-{slug}-h",
                "kind": "section",
                "name": f"{bname_ko} 가로 (3×1)",
                "width": 3,
                "height": 1,
                "tileSize": T,
                "rows": [
                    {"tiles": [-1, -1, -1], "upperTiles": [bmap["h_l"], bmap["h_m"], bmap["h_r"]]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{bname_ko}({spec['en']}) 가로 3×1 수상 통행 교량.",
                    "placementRules": "상위 레이어(upper). 수로·연못·운하 위를 가로질러 배치하며, 하위 물 타일을 지우지 않고 통행 가능하게 덮는다.",
                    "tags": btags,
                    "role": "path",
                    "repeatability": "repeat",
                    "layerHome": "upper",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "horizontal",
                },
            },
            {
                "id": f"{pfx}-bridge-{slug}-v",
                "kind": "section",
                "name": f"{bname_ko} 세로 (1×3)",
                "width": 1,
                "height": 3,
                "tileSize": T,
                "rows": [
                    {"tiles": [-1], "upperTiles": [bmap["v_t"]]},
                    {"tiles": [-1], "upperTiles": [bmap["v_m"]]},
                    {"tiles": [-1], "upperTiles": [bmap["v_b"]]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{bname_ko}({spec['en']}) 세로 1×3 수상 통행 교량.",
                    "placementRules": "상위 레이어(upper). 수로·연못·운하 위를 세로로 건너게 배치하며, 하위 물 타일을 지우지 않고 통행 가능하게 덮는다.",
                    "tags": btags,
                    "role": "path",
                    "repeatability": "repeat",
                    "layerHome": "upper",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "vertical",
                },
            },
        ])

    # 7. Bake Walkable 16-Mask Upper Tracks (rails, drains, conduits, leylines)
    for spec in cfg.get("tracks", []):
        slug = spec["slug"]
        at_id = f"{pfx}-at-track-{slug}"
        tg_id = f"{pfx}:at-track-{slug}"
        tname = spec["name"]
        ttags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{tname} ({spec['en']}) — 키워드: {kw_str}. "
            "투명 배경 4방 16-마스크 상위 레이어 통행 가능 선로·배수로·도관 오토타일."
        )
        imgs = track_loaded[slug]
        vm: dict[str, int] = {}
        members: list[int] = []
        for m in MASKS_16:
            pkey = f"{pfx}:at-track:{slug}:m:{m:02d}"
            mobj = {
                "label": f"{tname} (mask {m})",
                "description": desc,
                "role": "path",
                "passage": "passable",
                "defaultLayer": "upper",
                "tags": ttags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "auto",
            }
            tid = alloc_slot(pkey, imgs[f"m_{m:02d}.png"], mobj, PASS, "lower")
            vm[str(m)] = tid
            members.append(tid)

        new_autotiles.append({
            "id": at_id,
            "name": tname,
            "neighborhood": 4,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": vm,
            "layer": "upper",
            "edgeConnects": True,
        })
        new_groups.append({
            "id": tg_id,
            "name": tname,
            "role": "path",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": members,
            "description": desc,
            "placementRules": "상위 레이어(upper)에 선형으로 깔면 4방 연결(직선·곡선·분기·교차)이 자동 완성되며 통행 가능하다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # 8. Bake 3/4 Waterfalls (3x3 cascade + repeatable 3x1 middle strip)
    for spec in cfg.get("waterfalls", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:waterfall-{slug}"
        wname_ko = spec["name"]
        wtags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = f"{wname_ko} ({spec['en']}) — 키워드: {kw_str}. 절벽 위에 얹는 3×3 3/4 낙차 폭포 킷."
        imgs = waterfall_loaded[slug]
        wmap: dict[str, int] = {}
        wtids: list[int] = []
        for piece in WATERFALL_TILE_NAMES:
            pkey = f"{pfx}:waterfall:{slug}:{piece}"
            mobj = {
                "label": f"{wname_ko} ({piece})",
                "description": desc,
                "role": "water",
                "passage": "blocked",
                "defaultLayer": "upper",
                "tags": wtags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat",
            }
            tid = alloc_slot(pkey, imgs[f"{piece}.png"], mobj, BLOCK, "lower")
            wmap[piece] = tid
            wtids.append(tid)
        new_groups.append({
            "id": tg_id,
            "name": wname_ko,
            "role": "water",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": wtids,
            "description": desc,
            "placementRules": "절벽면(cliff) 위 상위 레이어(upper)에 3×3으로 놓아 수직 낙차 폭포를 연출한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
        new_kits.extend([
            {
                "id": f"{pfx}-waterfall-{slug}",
                "kind": "section",
                "name": f"{wname_ko} (3×3)",
                "width": 3,
                "height": 3,
                "tileSize": T,
                "rows": [
                    {"tiles": [-1, -1, -1], "upperTiles": [wmap["top_l"], wmap["top_m"], wmap["top_r"]]},
                    {"tiles": [-1, -1, -1], "upperTiles": [wmap["mid_l"], wmap["mid_m"], wmap["mid_r"]]},
                    {"tiles": [-1, -1, -1], "upperTiles": [wmap["bot_l"], wmap["bot_m"], wmap["bot_r"]]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": desc,
                    "placementRules": "절벽·단차 위 상위 레이어에 3×3으로 배치한다.",
                    "tags": wtags,
                    "role": "water",
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                },
            },
            {
                "id": f"{pfx}-waterfall-{slug}-mid",
                "kind": "section",
                "name": f"{wname_ko} 연장 구간 (3×1)",
                "width": 3,
                "height": 1,
                "tileSize": T,
                "rows": [
                    {"tiles": [-1, -1, -1], "upperTiles": [wmap["mid_l"], wmap["mid_m"], wmap["mid_r"]]},
                ],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{wname_ko} 높은 절벽용 세로 연장 스트립(3×1).",
                    "placementRules": "긴 절벽 폭포의 중단부에 세로로 반복 배치한다.",
                    "tags": wtags,
                    "role": "water",
                    "repeatability": "repeat",
                    "layerHome": "upper",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "vertical",
                },
            },
        ])

    # 9. Bake Cliffside Cave / Mine Entrance Portals (3x2 with bottom-center walkable entrance)
    for spec in cfg.get("portals", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:portal-{slug}"
        pname_ko = spec["name"]
        ptags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        desc = f"{pname_ko} ({spec['en']}) — 키워드: {kw_str}. 절벽면에 끼우는 3×2 동굴·광산 입구 킷."
        imgs = portal_loaded[slug]
        pmap: dict[str, int] = {}
        ptids: list[int] = []
        for piece in PORTAL_TILE_NAMES:
            is_entrance = piece == "t_1_1"
            is_top = piece.endswith("_0")
            walk = is_entrance or is_top
            pkey = f"{pfx}:portal:{slug}:{piece}"
            mobj = {
                "label": f"{pname_ko} 입구" if is_entrance else f"{pname_ko} ({piece})",
                "description": desc,
                "role": "path" if is_entrance else "edge",
                "passage": "star" if is_top else ("passable" if is_entrance else "solid"),
                "defaultLayer": "upper",
                "tags": _sanitize_tags(ptags + (["입구"] if is_entrance else []), world_slug),
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            tid = alloc_slot(pkey, imgs[f"{piece}.png"], mobj, PASS if walk else BLOCK, "upper" if is_top else "lower")
            pmap[piece] = tid
            ptids.append(tid)
        new_groups.append({
            "id": tg_id,
            "name": pname_ko,
            "role": "edge",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": ptids,
            "description": desc,
            "placementRules": "절벽면 3×2 자리에 올려 동굴·광산 진입 입구를 만든다(하단 중앙 칸 통행 가능).",
            "source": "bundled-default",
            "confidence": "high",
        })
        new_kits.append({
            "id": f"{pfx}-portal-{slug}",
            "kind": "section",
            "name": f"{pname_ko} (3×2)",
            "width": 3,
            "height": 2,
            "tileSize": T,
            "rows": [
                {"tiles": [-1, -1, -1], "upperTiles": [pmap["t_0_0"], pmap["t_1_0"], pmap["t_2_0"]]},
                {"tiles": [-1, -1, -1], "upperTiles": [pmap["t_0_1"], pmap["t_1_1"], pmap["t_2_1"]]},
            ],
            "learnedFrom": "db-authored",
            "ai": {
                "description": desc,
                "placementRules": "절벽면 위에 3×2로 배치하며 하단 중앙(t_1_1)에 맵 이동 이벤트를 건다.",
                "tags": ptags,
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [theme],
                "origin": "ai",
                "confidence": "high",
            },
        })

    # 10. Bake Variable-Height Freestanding Pillars (1xN & 2xN; base blocks, shaft/cap priority='upper' walk-behind)
    for spec in cfg.get("pillars", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:pillar-{slug}"
        pname_ko = spec["name"]
        ptags = _sanitize_tags(list(spec["tags"]), world_slug)
        kw_str = " · ".join(spec["keywords"])
        pw = int(spec.get("width", 1))
        names = PILLAR_2W_TILE_NAMES if pw == 2 else PILLAR_1W_TILE_NAMES
        desc = (
            f"{pname_ko} ({spec['en']}) — 키워드: {kw_str}. "
            f"{pw}칸 폭 자유 높이(2·3·4·N칸) 독립 기둥 모듈(주초 통행 차단, 기둥몸·주두 priority=upper 뒤로 지나감)."
        )
        imgs = pillar_loaded[slug]
        pmap: dict[str, int] = {}
        ptids: list[int] = []
        for piece in names:
            is_base = piece.startswith("base")
            pkey = f"{pfx}:pillar:{slug}:{piece}"
            mobj = {
                "label": f"{pname_ko} ({piece})",
                "description": desc,
                "role": "prop",
                "passage": "solid" if is_base else "star",
                "defaultLayer": "upper",
                "tags": ptags,
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if piece.startswith("shaft") else "fixed",
            }
            tid = alloc_slot(
                pkey,
                imgs[f"{piece}.png"],
                mobj,
                BLOCK if is_base else PASS,
                "lower" if is_base else "upper",
            )
            pmap[piece] = tid
            ptids.append(tid)
        new_groups.append({
            "id": tg_id,
            "name": pname_ko,
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": ptids,
            "description": desc,
            "placementRules": "상위 레이어에 base(하단 1칸 차단) + shaft×(H-2) + cap(상단, priority=upper) 순으로 쌓아 2~N칸 자유 높이 기둥을 세운다.",
            "source": "bundled-default",
            "confidence": "high",
        })
        def _prow(prefix_name: str) -> dict[str, Any]:
            if pw == 2:
                return {"tiles": [-1, -1], "upperTiles": [pmap[f"{prefix_name}_l"], pmap[f"{prefix_name}_r"]]}
            p_key = "broken_top" if prefix_name == "broken" else prefix_name
            return {"tiles": [-1], "upperTiles": [pmap[p_key]]}

        for h_suffix, h_label, row_seq in [
            ("h2", f"{pw}×2", ["cap", "base"]),
            ("h3", f"{pw}×3", ["cap", "shaft_a", "base"]),
            ("h4", f"{pw}×4", ["cap", "shaft_a", "shaft_b", "base"]),
            ("broken", f"{pw}×2 폐허", ["broken", "base"]),
        ]:
            new_kits.append({
                "id": f"{pfx}-pillar-{slug}-{h_suffix}",
                "kind": "section",
                "name": f"{pname_ko} ({h_label})",
                "width": pw,
                "height": len(row_seq),
                "tileSize": T,
                "rows": [_prow(r) for r in row_seq],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{pname_ko}({spec['en']}) {h_label} 독립 기둥 키트.",
                    "placementRules": "상위 레이어에 배치. 바닥 1칸만 통행을 막고 상단 기둥몸·주두 뒤로 캐릭터가 통과한다.",
                    "tags": _sanitize_tags(ptags + [h_suffix, "variable-height"], world_slug),
                    "role": "prop",
                    "repeatability": "repeat",
                    "layerHome": "upper",
                    "themes": [theme],
                    "origin": "ai",
                    "confidence": "high",
                    "growthAxis": "vertical",
                },
            })

    # 11. Bake Modular Drop-In Wall Feature Bays (H=2 and H=3 plain, door, window, feature modules)
    for spec in cfg.get("wallBays", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:wall-bay-{slug}"
        bname_ko = spec["name"]
        bw = int(spec.get("width", 1))
        bh = int(spec.get("height", 3))
        parent_wall = str(spec.get("parentWall", ""))
        bay_kind = str(spec.get("bayKind", "feature"))
        btags = _sanitize_tags(
            list(spec["tags"]) + [f"parent:{parent_wall}", bay_kind, "wall-bay", f"{bw}x{bh}", f"H{bh}"],
            world_slug,
        )
        kw_str = " · ".join(spec["keywords"])
        desc = (
            f"{bname_ko} ({spec['en']}) — 키워드: {kw_str}. "
            f"`{parent_wall}` {bh}칸 높이 벽면에 이음새 없이 삽입하는 {bw}×{bh} {bay_kind} 벽면 모듈."
        )
        imgs = wall_bay_loaded[slug]
        bmap: dict[tuple[int, int], int] = {}
        btids: list[int] = []
        for r in range(bh):
            for c in range(bw):
                piece = f"t_{c}_{r}"
                pkey = f"{pfx}:wall-bay:{slug}:{piece}"
                mobj = {
                    "label": f"{bname_ko} ({piece})",
                    "description": desc,
                    "role": "edge",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": btags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat" if bay_kind == "plain" else "fixed",
                }
                tid = alloc_slot(pkey, imgs[f"{piece}.png"], mobj, BLOCK, "lower")
                bmap[(c, r)] = tid
                btids.append(tid)
        if bay_kind == "plain":
            prules = f"1층(lower). `{parent_wall}` {bh}칸 높이 벽면의 60~70%를 차분한 평벽으로 채워 창·문·기능 베이가 돋보이게 한다."
        elif bay_kind == "door":
            prules = f"1층(lower). `{parent_wall}` {bh}칸 높이 평벽 사이에 {bw}×{bh} 넓은 출입문을 삽입하고, 바로 앞 바닥 칸(y+{bh})에 상호작용/맵 이동 이벤트를 연결한다."
        else:
            prules = f"1층(lower). `{parent_wall}` {bh}칸 높이 평벽 사이에 {bw}×{bh} 벽면 기능 베이({bay_kind})를 자연스러운 간격으로 끼워 넣는다."
        new_groups.append({
            "id": tg_id,
            "name": bname_ko,
            "role": "edge",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": btids,
            "description": desc,
            "placementRules": prules,
            "source": "bundled-default",
            "confidence": "high",
        })
        new_kits.append({
            "id": f"{pfx}-wall-bay-{slug}",
            "kind": "section",
            "name": f"{bname_ko} ({bw}×{bh})",
            "width": bw,
            "height": bh,
            "tileSize": T,
            "rows": [
                {"tiles": [bmap[(c, r)] for c in range(bw)], "upperTiles": [-1] * bw}
                for r in range(bh)
            ],
            "learnedFrom": "db-authored",
            "ai": {
                "description": desc,
                "placementRules": prules,
                "tags": btags,
                "role": "edge",
                "repeatability": "repeat" if bay_kind == "plain" else "fixed",
                "layerHome": "lower",
                "themes": [theme],
                "origin": "ai",
                "confidence": "high",
                "growthAxis": "horizontal" if bay_kind == "plain" else "none",
            },
        })

    # 12. Bake Transparent Upper-Layer Wall Overlays (combinatorial wall_overlay x ANY H=2/H=3 wall!)
    for spec in cfg.get("wallOverlays", []):
        slug = spec["slug"]
        tg_id = f"{pfx}:wall-overlay-{slug}"
        oname_ko = spec["name"]
        ow = int(spec.get("width", 1))
        oh = int(spec.get("height", 2))
        ov_kind = str(spec.get("overlayKind", "decor"))
        is_climb = bool(spec.get("climbable", False))
        otags = _sanitize_tags(
            list(spec["tags"]) + [ov_kind, "wall-overlay", f"{ow}x{oh}"] + (["계단", "stairs", "climbable"] if is_climb else []),
            world_slug,
        )
        kw_str = " · ".join(spec["keywords"])
        compat_str = "모든 H=2/H=3 평벽·절벽" if oh == 2 else "모든 H=3 확장 평벽·절벽"
        desc = (
            f"{oname_ko} ({spec['en']}) — 키워드: {kw_str}. "
            f"투명 배경 상위 레이어(upper) {ow}×{oh} 조합형 벽면 오버레이({ov_kind}). {compat_str} 위에 자유롭게 조합 가능."
        )
        imgs = wall_overlay_loaded[slug]
        omap: dict[tuple[int, int], int] = {}
        otids: list[int] = []
        for r in range(oh):
            for c in range(ow):
                piece = f"t_{c}_{r}"
                pkey = f"{pfx}:wall-overlay:{slug}:{piece}"
                mobj = {
                    "label": f"{oname_ko} ({piece})",
                    "description": desc,
                    "role": "path" if is_climb else "prop",
                    "passage": "passable" if is_climb else "solid",
                    "defaultLayer": "upper",
                    "tags": otags,
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "repeat" if is_climb else "fixed",
                }
                tid = alloc_slot(pkey, imgs[f"{piece}.png"], mobj, PASS if is_climb else BLOCK, "lower")
                omap[(c, r)] = tid
                otids.append(tid)
        if is_climb:
            orules = "상위 레이어(upper). 절벽·벽면 위에 세로로 얹으면 캐릭터가 오르내릴 수 있는 통행 가능 사다리/등반 덩굴이 된다."
        elif ov_kind == "door":
            orules = f"상위 레이어(upper). 어느 평벽 위에든 {ow}×{oh} 넓은 출입문을 얹고, 바로 앞 바닥 칸에 맵 이동 이벤트를 연결한다."
        else:
            orules = f"상위 레이어(upper). 어느 H=2/H=3 평벽·절벽 위에든 {ow}×{oh} 오버레이를 얹어 무한한 벽면 조합을 만든다."
        new_groups.append({
            "id": tg_id,
            "name": oname_ko,
            "role": "path" if is_climb else "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": otids,
            "description": desc,
            "placementRules": orules,
            "source": "bundled-default",
            "confidence": "high",
        })
        new_kits.append({
            "id": f"{pfx}-wall-overlay-{slug}",
            "kind": "section",
            "name": f"{oname_ko} ({ow}×{oh})",
            "width": ow,
            "height": oh,
            "tileSize": T,
            "rows": [
                {"tiles": [-1] * ow, "upperTiles": [omap[(c, r)] for c in range(ow)]}
                for r in range(oh)
            ],
            "learnedFrom": "db-authored",
            "ai": {
                "description": desc,
                "placementRules": orules,
                "tags": otags,
                "role": "path" if is_climb else "prop",
                "repeatability": "repeat" if is_climb else "fixed",
                "layerHome": "upper",
                "themes": [theme],
                "origin": "ai",
                "confidence": "high",
                "growthAxis": "none",
            },
        })

    rows_n = math.ceil(count / cols)
    final_h = max(sheet0.height, rows_n * T)
    if world_slug != "beodeul-city":
        assert final_h <= 8192, f"{world_slug}: sheet height {final_h}px exceeds WebGL 8192px limit"
    added_unique = count - base_count
    print(
        f"[bake_world:{world_slug}] baseCount={base_count} -> newCount={count} (+{added_unique} tiles), "
        f"{len(new_autotiles)} autotiles, {len(new_groups)} groups, {len(new_kits)} kits, "
        f"sheet={cols*T}x{final_h}px"
    )

    if dry:
        return {
            "world": world_slug,
            "dry": True,
            "baseCount": base_count,
            "newCount": count,
            "addedUniqueTiles": added_unique,
            "autotiles": len(new_autotiles),
            "groups": len(new_groups),
            "kits": len(new_kits),
            "sheetHeightPx": final_h,
        }

    out_sheet = Image.new("RGBA", (cols * T, final_h), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, _mobj, _pf, _prio) in mine.items():
        px_x, px_y = (slot_tid % cols) * T, (slot_tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    pin_diffs = 0
    all_own_tids = set(own["cells"].values())
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        x0, y0 = (tid_chk % cols) * T, (tid_chk // cols) * T
        if y0 + T <= before_arr.shape[0]:
            if not np.array_equal(before_arr[y0:y0 + T, x0:x0 + T], after_arr[y0:y0 + T, x0:x0 + T]):
                pin_diffs += 1
    assert pin_diffs == 0, f"{world_slug}: pin_diffs={pin_diffs} != 0"

    out_sheet.save(png_path, optimize=True)

    # Extend arrays in tileset JSON
    ts["count"] = count
    for key, default_val in [
        ("passability", PASS),
        ("priority", "lower"),
        ("terrain", 0),
        ("tileMeta", None),
    ]:
        arr = ts.setdefault(key, [])
        while len(arr) < count:
            arr.append(dict(default_val) if isinstance(default_val, dict) else default_val)

    for slot_tid, (_im, mobj, pf, prio) in mine.items():
        ts["passability"][slot_tid] = dict(pf)
        ts["priority"][slot_tid] = prio
        ts["terrain"][slot_tid] = 0
        ts["tileMeta"][slot_tid] = mobj

    ts["autotileGroups"] = [a for a in ts.get("autotileGroups", []) if a.get("id") not in owned_at_ids] + new_autotiles
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") not in owned_tg_ids] + new_groups
    ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in owned_kit_ids] + new_kits

    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    sh_data = json.loads(sh_path.read_text(encoding="utf-8"))
    sh_data["count"] = count
    sh_path.write_text(json.dumps(sh_data, ensure_ascii=False) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "world": world_slug,
        "dry": False,
        "baseCount": base_count,
        "newCount": count,
        "addedUniqueTiles": added_unique,
        "autotiles": len(new_autotiles),
        "groups": len(new_groups),
        "kits": len(new_kits),
        "sheetHeightPx": final_h,
        "pinDiffs": pin_diffs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bake object-gen-v5 Astra v3 terrain packs into world bundles.")
    ap.add_argument("--worlds", default="all", help="Comma-separated world slugs or 'all'")
    ap.add_argument("--dry", action="store_true", help="Verify and print counts without writing files")
    args = ap.parse_args(argv)

    targets = list(WORLD_TERRAIN_SPECS.keys()) if args.worlds == "all" else [w.strip() for w in args.worlds.split(",") if w.strip()]
    results = []
    for w in targets:
        if w not in WORLD_TERRAIN_SPECS:
            raise SystemExit(f"Unknown world: {w}. Valid: {', '.join(WORLD_TERRAIN_SPECS.keys())}")
        results.append(bake_world(w, dry=args.dry))
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
