"""Unified Remaster & Append-Only Baker for `worldmap-terrain-v2` (Full Worldmap Overhaul).

1. Remasters legacy slots `0..3822` IN-PLACE (keeping every legacy slot index, brush ID,
   variantMap, and passability contract 100% intact) using the hand-pixelled Astra 6.3 Medium
   v3 overworld masters — eliminating all old procedural Perlin noise, Voronoi water, and
   blocky pyramid mountains across `authorWorldMap()` and every existing map!
2. Appends/updates `worldmap-terrain-v2` starting at slot `3823`:
   - 28 overworld brushes (16 Wave-A/B + 12 WM-Phase-1/2: river, lava, toxic bog, frozen sea,
     frost tundra, jungle canopy, volcano peaks, golden farmland, dirt trail, royal cobble road,
     steam railway, pine taiga, badlands mesa; plus remastered sakura grove & blighted mire)
   - 3 walkable overworld bridge kits (wood / stone / steel, H & V = 6 tiles)
   - 24 multi-genre overworld landmarks (1x 48x48 Royal Castle + 23x 32x32 landmarks)
   - 6 maritime & overworld decorative prop kits (16x16: galleon, airship, whirlpool, reefs, pier, obelisk)

Guarantees `sheetHeightPx <= 8192` (WebGL limit) and idempotent slot pinning via
`tiledata/worldmap-editor/pins-worldmap-terrain-v2.json`.

Usage:
  PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.bake_worldmap_terrain_v2 [--dry] [--no-reskin-legacy]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .palette import load_palette, verify_sprite
from .terrain_packs import CANON_MASKS, MASKS_16, T, canon_mask, verify_terrain_pack_dir

REPO_ROOT = Path(__file__).resolve().parents[3]
COLS = 12
SHEET_PNG = REPO_ROOT / "public/assets/worldmap-icons/worldmap-authoring.png"
SHEET_JSON = REPO_ROOT / "src/assets/worldmapAuthoringSheet.json"
COUNTS_JSON = REPO_ROOT / "src/assets/bundledSheetCounts.json"
BRUSHES_PREVIEW = REPO_ROOT / "public/assets/worldmap-icons-references/authoring/brushes.png"
PINS_JSON = REPO_ROOT / "tiledata/worldmap-editor/pins-worldmap-terrain-v2.json"
LEGACY_PIXELS_JSON = REPO_ROOT / "tiledata/worldmap-editor/authoring/pixels.json"
OBJECTS_MANIFEST_JSON = REPO_ROOT / "tiledata/worldmap-editor/objects_v2_manifest.json"
OBJECTS_V2_DIR = REPO_ROOT / "tiledata/worldmap-editor/objects_v2"
OBJECTS_CATALOG_JSON = REPO_ROOT / "src/assets/worldmapV2ObjectsCatalog.json"

WORLDMAP_V2_SPECS: list[dict[str, Any]] = [
    # --- Existing 16 v2 brushes (keep order so existing pin slots stay stable) ---
    # Fantasy / Coastal Overworld (4)
    {
        "slug": "wm-v2-deep-ocean",
        "kind": "wm_v2_deep_ocean",
        "name": "v2 심해·대양 수역",
        "en": "Overworld Deep Sapphire Ocean",
        "family": "fantasy",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-emerald-plains",
        "kind": "wm_v2_emerald_plains",
        "name": "v2 에메랄드 대륙 평원",
        "en": "Overworld Emerald Continent Plains",
        "family": "fantasy",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-highland-forest",
        "kind": "wm_v2_highland_forest",
        "name": "v2 고원 울창한 숲",
        "en": "Overworld Highland Dense Forest",
        "family": "fantasy",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-alpine-peaks",
        "kind": "wm_v2_alpine_peaks",
        "name": "v2 만년설 알파인 산맥",
        "en": "Overworld Snow-Capped Alpine Peaks",
        "family": "fantasy",
        "category": "cover",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
    },
    # Eastern / Murim & Edo Overworld (3)
    {
        "slug": "wm-v2-sakura-grove",
        "kind": "wm_v2_sakura_grove",
        "name": "v2 동양 벚꽃·대나무 산림",
        "en": "Overworld Sakura & Bamboo Grove",
        "family": "eastern",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
    },
    {
        "slug": "wm-v2-karst-peaks",
        "kind": "wm_v2_karst_peaks",
        "name": "v2 무림 기암·계림 산맥",
        "en": "Overworld Murim Karst Peaks",
        "family": "eastern",
        "category": "cover",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/murim-wuxia.json",
    },
    {
        "slug": "wm-v2-terraced-fields",
        "kind": "wm_v2_terraced_fields",
        "name": "v2 동양 계단식 논밭 평야",
        "en": "Overworld Terraced Rice Plains",
        "family": "eastern",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/sengoku-edo.json",
    },
    # Desert & Tropical Isles Overworld (3)
    {
        "slug": "wm-v2-golden-dunes",
        "kind": "wm_v2_golden_dunes",
        "name": "v2 사막 황금 모래언덕",
        "en": "Overworld Golden Sand Dunes",
        "family": "desert",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
    {
        "slug": "wm-v2-coral-atoll",
        "kind": "wm_v2_coral_atoll",
        "name": "v2 열대 산호초 해역",
        "en": "Overworld Tropical Coral Atoll Sea",
        "family": "desert",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/pirate-isles.json",
    },
    {
        "slug": "wm-v2-red-canyon-peaks",
        "kind": "wm_v2_red_canyon_peaks",
        "name": "v2 붉은 사암 메사 산맥",
        "en": "Overworld Red Sandstone Mesa Range",
        "family": "desert",
        "category": "cover",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
    # Modern / Cyberpunk / SF Overworld (3)
    {
        "slug": "wm-v2-megacity-sprawl",
        "kind": "wm_v2_megacity_sprawl",
        "name": "v2 현대·사이버 메가시티 구역",
        "en": "Overworld Megacity Urban Sprawl",
        "family": "modern-sf",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/chipsets/cyberpunk_city/palette.json",
    },
    {
        "slug": "wm-v2-highway-network",
        "kind": "wm_v2_highway_network",
        "name": "v2 광역 고속도로·간선망",
        "en": "Overworld Continental Highway Network",
        "family": "modern-sf",
        "category": "route",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 4,
        "verifyKind": "fence",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-wasteland-crater",
        "kind": "wm_v2_wasteland_crater",
        "name": "v2 황무지·분화구 대지",
        "en": "Overworld Wasteland Ash & Crater",
        "family": "modern-sf",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/wasteland-ruins.json",
    },
    # Gothic / Sky-Island / Arcane Overworld (3)
    {
        "slug": "wm-v2-cloud-sea",
        "kind": "wm_v2_cloud_sea",
        "name": "v2 하늘섬 뭉게구름 바다",
        "en": "Overworld Celestial Cloud Sea",
        "family": "arcane",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/sky-island.json",
    },
    {
        "slug": "wm-v2-crystal-peaks",
        "kind": "wm_v2_crystal_peaks",
        "name": "v2 마력·에테르 수정 산맥",
        "en": "Overworld Arcane Crystal Spires",
        "family": "arcane",
        "category": "cover",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/hunter-gate.json",
    },
    {
        "slug": "wm-v2-blighted-mire",
        "kind": "wm_v2_blighted_mire",
        "name": "v2 고딕 저주받은 가시숲",
        "en": "Overworld Gothic Blighted Briarwood",
        "family": "arcane",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/gothic-manor.json",
    },
    # --- WM-Phase 1 & 2: 12 New Core Overworld Terrain, Water, Road & Rail Brushes ---
    {
        "slug": "wm-v2-azure-river",
        "kind": "wm_v2_azure_river",
        "name": "v2 대륙 청류 강·하천",
        "en": "Overworld Azure Continental River",
        "family": "fantasy",
        "category": "water",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 4,
        "verifyKind": "fence",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-volcanic-lava",
        "kind": "wm_v2_volcanic_lava",
        "name": "v2 화산 용암·마그마 수역",
        "en": "Overworld Volcanic Magma Sea",
        "family": "arcane",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-toxic-bog",
        "kind": "wm_v2_toxic_bog",
        "name": "v2 독늪·부패 습지 수역",
        "en": "Overworld Cursed Toxic Bog",
        "family": "arcane",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-frozen-sea",
        "kind": "wm_v2_frozen_sea",
        "name": "v2 극지 빙해·유빙 해역",
        "en": "Overworld Arctic Frozen Sea",
        "family": "fantasy",
        "category": "water",
        "layer": "lower",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "water",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
    },
    {
        "slug": "wm-v2-frost-tundra",
        "kind": "wm_v2_frost_tundra",
        "name": "v2 만년설원·빙하 평원",
        "en": "Overworld Frost Tundra & Snowfields",
        "family": "fantasy",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
    },
    {
        "slug": "wm-v2-jungle-canopy",
        "kind": "wm_v2_jungle_canopy",
        "name": "v2 열대우림·정글 밀림",
        "en": "Overworld Tropical Jungle Canopy",
        "family": "desert",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-volcano-peaks",
        "kind": "wm_v2_volcano_peaks",
        "name": "v2 화산·분화구 산맥",
        "en": "Overworld Volcanic Caldera Peaks",
        "family": "arcane",
        "category": "cover",
        "layer": "upper",
        "walkable": False,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-golden-farmland",
        "kind": "wm_v2_golden_farmland",
        "name": "v2 풍요로운 밀밭·농경지",
        "en": "Overworld Golden Wheat Farmland",
        "family": "fantasy",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-dirt-trail",
        "kind": "wm_v2_dirt_trail",
        "name": "v2 판타지 대륙 흙길·마차로",
        "en": "Overworld Fantasy Dirt Trail",
        "family": "fantasy",
        "category": "route",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 4,
        "verifyKind": "fence",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-royal-cobble-road",
        "kind": "wm_v2_royal_cobble_road",
        "name": "v2 왕도 석판 대도",
        "en": "Overworld Royal Paved Highway",
        "family": "fantasy",
        "category": "route",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 4,
        "verifyKind": "fence",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-steam-railway",
        "kind": "wm_v2_steam_railway",
        "name": "v2 대륙 횡단 증기 철도",
        "en": "Overworld Continental Steam Railway",
        "family": "modern-sf",
        "category": "route",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 4,
        "verifyKind": "fence",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
    },
    {
        "slug": "wm-v2-pine-taiga",
        "kind": "wm_v2_pine_taiga",
        "name": "v2 북방 침엽수·설원 숲",
        "en": "Overworld Northern Pine Taiga",
        "family": "fantasy",
        "category": "cover",
        "layer": "upper",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "upper_blob",
        "palette": "harness/object-gen-v2/palettes/snow-north.json",
    },
    {
        "slug": "wm-v2-badlands-mesa",
        "kind": "wm_v2_badlands_mesa",
        "name": "v2 사바나·붉은 황야 대지",
        "en": "Overworld Red-Earth Badlands & Savanna",
        "family": "desert",
        "category": "land",
        "layer": "lower",
        "walkable": True,
        "neighborhood": 8,
        "verifyKind": "biome",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
    },
]

WORLDMAP_V2_BRIDGES: list[dict[str, Any]] = [
    {"id": "v2-bridge-wood-h", "file": "wood_h.png", "name": "v2 나무 다리 · 가로", "en": "Overworld Timber Bridge (H)", "axis": "horizontal"},
    {"id": "v2-bridge-wood-v", "file": "wood_v.png", "name": "v2 나무 다리 · 세로", "en": "Overworld Timber Bridge (V)", "axis": "vertical"},
    {"id": "v2-bridge-stone-h", "file": "stone_h.png", "name": "v2 석조 아치교 · 가로", "en": "Overworld Stone Arch Bridge (H)", "axis": "horizontal"},
    {"id": "v2-bridge-stone-v", "file": "stone_v.png", "name": "v2 석조 아치교 · 세로", "en": "Overworld Stone Arch Bridge (V)", "axis": "vertical"},
    {"id": "v2-bridge-steel-h", "file": "steel_h.png", "name": "v2 철도·강철 교량 · 가로", "en": "Overworld Steel Truss Bridge (H)", "axis": "horizontal"},
    {"id": "v2-bridge-steel-v", "file": "steel_v.png", "name": "v2 철도·강철 교량 · 세로", "en": "Overworld Steel Truss Bridge (V)", "axis": "vertical"},
]

WORLDMAP_V2_LANDMARKS: list[dict[str, Any]] = [
    # Existing 6 landmarks (keep exact order/ids for pin stability)
    {"slug": "wm-v2-landmark-pagoda", "id": "v2-pagoda-citadel", "name": "동양 오층탑 · 무림 본산", "en": "Eastern Pagoda Citadel", "family": "eastern", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/sengoku-edo.json"},
    {"slug": "wm-v2-landmark-oasis-citadel", "id": "v2-oasis-citadel", "name": "사막 오아시스 성채 도시", "en": "Desert Oasis Citadel", "family": "desert", "width": 2, "height": 2, "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json"},
    {"slug": "wm-v2-landmark-cyber-spire", "id": "v2-cyber-spire", "name": "사이버 메가코프 첨탑 본부", "en": "Cyber Megacorp Spire", "family": "modern-sf", "width": 2, "height": 2, "palette": "harness/object-gen-v2/chipsets/cyberpunk_city/palette.json"},
    {"slug": "wm-v2-landmark-steam-clocktower", "id": "v2-steam-clocktower", "name": "스팀펑크 시계탑 공업도시", "en": "Steampunk Clocktower City", "family": "modern-sf", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-sky-sanctuary", "id": "v2-sky-sanctuary", "name": "하늘섬 천공 백대리석 신전", "en": "Sky Marble Sanctuary", "family": "arcane", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/sky-island.json"},
    {"slug": "wm-v2-landmark-gothic-castle", "id": "v2-gothic-castle", "name": "고딕 첨탑 암흑 성채", "en": "Gothic Spire Castle", "family": "arcane", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/gothic-manor.json"},
    # WM-Phase 3: 18 New Multi-Genre Overworld Landmarks (1x 3x3 + 17x 2x2)
    {"slug": "wm-v2-landmark-royal-castle", "id": "v2-royal-castle", "name": "왕국 대성채 · 수도 성", "en": "Grand Kingdom Capital Citadel", "family": "fantasy", "width": 3, "height": 3, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-meadow-village", "id": "v2-meadow-village", "name": "초원 평화 마을", "en": "Fantasy Meadow Village", "family": "fantasy", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-harbor-port", "id": "v2-harbor-port", "name": "해안 무역 항구도시", "en": "Coastal Harbor Trade Port", "family": "fantasy", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-dungeon-cave", "id": "v2-dungeon-cave", "name": "고대 던전 동굴 입구", "en": "Ancient Dungeon Cave Entrance", "family": "fantasy", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-wizard-tower", "id": "v2-wizard-tower", "name": "비전 마법사 대탑", "en": "Arcane Wizard Great Tower", "family": "arcane", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-edo-tenshu", "id": "v2-edo-tenshu", "name": "에도 천수각 성곽", "en": "Sengoku Edo Tenshukaku Castle", "family": "eastern", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/sengoku-edo.json"},
    {"slug": "wm-v2-landmark-mountain-shrine", "id": "v2-mountain-shrine", "name": "동양 도리이 산사·신사", "en": "Eastern Mountain Shrine & Torii", "family": "eastern", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/sengoku-edo.json"},
    {"slug": "wm-v2-landmark-river-ferry", "id": "v2-river-ferry", "name": "강변 나루터 객잔 마을", "en": "Murim Riverside Ferry Village", "family": "eastern", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/murim-wuxia.json"},
    {"slug": "wm-v2-landmark-pyramid-ruins", "id": "v2-pyramid-ruins", "name": "사막 고대 피라미드 유적", "en": "Ancient Desert Pyramid Ruins", "family": "desert", "width": 2, "height": 2, "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json"},
    {"slug": "wm-v2-landmark-pirate-cove", "id": "v2-pirate-cove", "name": "해적 만 해골 요새 항구", "en": "Pirate Cove Fortress Harbor", "family": "desert", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/pirate-isles.json"},
    {"slug": "wm-v2-landmark-coral-lighthouse", "id": "v2-coral-lighthouse", "name": "산호초 해안 대등대", "en": "Coral Atoll Grand Lighthouse", "family": "desert", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/pirate-isles.json"},
    {"slug": "wm-v2-landmark-spaceport", "id": "v2-spaceport", "name": "궤도 우주항·발사 기지", "en": "Orbital Spaceport Complex", "family": "modern-sf", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/hunter-gate.json"},
    {"slug": "wm-v2-landmark-wasteland-bunker", "id": "v2-wasteland-bunker", "name": "황무지 볼트 벙커 기지", "en": "Wasteland Vault Bunker Base", "family": "modern-sf", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/wasteland-ruins.json"},
    {"slug": "wm-v2-landmark-grand-station", "id": "v2-grand-station", "name": "증기 철도 중앙 대역사", "en": "Steampunk Grand Railway Terminal", "family": "modern-sf", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-nordic-fort", "id": "v2-nordic-fort", "name": "북방 설원 바이킹 요새", "en": "Northern Frost Viking Holdfast", "family": "fantasy", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/snow-north.json"},
    {"slug": "wm-v2-landmark-volcano-citadel", "id": "v2-volcano-citadel", "name": "화산 분화구 마왕성", "en": "Volcanic Demon Lord Citadel", "family": "arcane", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/fable-city.json"},
    {"slug": "wm-v2-landmark-swamp-ruins", "id": "v2-swamp-ruins", "name": "저주받은 늪지 고대 폐허", "en": "Cursed Bog Sunken Ruins", "family": "arcane", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/gothic-manor.json"},
    {"slug": "wm-v2-landmark-megalith-altar", "id": "v2-megalith-altar", "name": "선사 거석 환상열석 제단", "en": "Prehistoric Megalith Stone Circle", "family": "desert", "width": 2, "height": 2, "palette": "harness/object-gen-v2/palettes/prehistoric.json"},
]

WORLDMAP_V2_PROPS: list[dict[str, Any]] = [
    {"id": "v2-prop-galleon-ship", "file": "galleon-ship.png", "name": "대양 범선", "en": "Sailing Galleon Ship", "walkable": True, "family": "fantasy"},
    {"id": "v2-prop-sky-airship", "file": "sky-airship.png", "name": "천공 비공정", "en": "Sky Airship", "walkable": True, "family": "modern-sf"},
    {"id": "v2-prop-sea-whirlpool", "file": "sea-whirlpool.png", "name": "대양 소용돌이", "en": "Ocean Whirlpool Hazard", "walkable": False, "family": "fantasy"},
    {"id": "v2-prop-sea-reefs", "file": "sea-reefs.png", "name": "해안 암초 군락", "en": "Coastal Sea Reefs", "walkable": False, "family": "desert"},
    {"id": "v2-prop-wooden-pier", "file": "wooden-pier.png", "name": "항구 목조 부두", "en": "Coastal Timber Pier", "walkable": True, "family": "fantasy"},
    {"id": "v2-prop-ancient-obelisk", "file": "ancient-obelisk.png", "name": "고대 웨이포인트 오벨리스크", "en": "Ancient Waypoint Obelisk", "walkable": False, "family": "arcane"},
]


def _verify_upper_blob_dir(rdir: Path, palette_path: Path) -> list[str]:
    allowed = load_palette(palette_path)
    errs: list[str] = []
    for m in CANON_MASKS:
        p = rdir / f"m_{m:03d}.png"
        if not p.is_file():
            errs.append(f"missing {p.name}")
            continue
        im = Image.open(p).convert("RGBA")
        if im.size != (T, T):
            errs.append(f"{p.name}: expected 16x16, got {im.size}")
            continue
        res = verify_sprite(p, allowed)
        if res.palette_violations > 0:
            errs.append(f"{p.name}: pv={res.palette_violations}")
        if res.alpha_violations > 0:
            errs.append(f"{p.name}: av={res.alpha_violations}")
        arr = np.asarray(im)
        blk = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
        if blk > 0:
            errs.append(f"{p.name}: pure_black={blk}")
    return errs


def _verify_single_png(p: Path, allowed: set[tuple[int, int, int]], size: tuple[int, int] = (T, T)) -> list[str]:
    errs: list[str] = []
    if not p.is_file():
        return [f"missing {p}"]
    im = Image.open(p).convert("RGBA")
    if im.size != size:
        errs.append(f"{p.name}: expected {size}, got {im.size}")
    res = verify_sprite(p, allowed, forbid_pure_black=True)
    if res.palette_violations > 0:
        errs.append(f"{p.name}: pv={res.palette_violations}")
    if res.alpha_violations > 0:
        errs.append(f"{p.name}: av={res.alpha_violations}")
    if res.pure_black_pixels > 0:
        errs.append(f"{p.name}: pure_black={res.pure_black_pixels}")
    if res.errors:
        errs.extend(f"{p.name}: {e}" for e in res.errors)
    return errs


def _verify_slice_png(
    p: Path,
    allowed: set[tuple[int, int, int]],
    expected_crop: Image.Image,
) -> list[str]:
    """Verify a 16x16 slice tile (allows fully transparent outer corners on tapered tall spires)."""
    errs: list[str] = []
    if not p.is_file():
        return [f"missing {p}"]
    im = Image.open(p).convert("RGBA")
    if im.size != (T, T):
        return [f"{p.name}: expected {(T, T)}, got {im.size}"]
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    av = int(((alpha > 0) & (alpha < 255)).sum())
    if av > 0:
        errs.append(f"{p.name}: av={av}")
    opaque = alpha == 255
    if bool(opaque.any()):
        rgb = arr[:, :, :3][opaque]
        blk = int(((rgb[:, 0] == 0) & (rgb[:, 1] == 0) & (rgb[:, 2] == 0)).sum())
        if blk > 0:
            errs.append(f"{p.name}: pure_black={blk}")
        uniq = {tuple(int(c) for c in row) for row in np.unique(rgb, axis=0)}
        pv = sum(1 for col in uniq if col not in allowed)
        if pv > 0:
            errs.append(f"{p.name}: pv={pv}")
    if not np.array_equal(arr, np.asarray(expected_crop.convert("RGBA"))):
        errs.append(f"{p.name}: slice pixel mismatch vs landmark.png")
    return errs


def _tint_rgb(rgb: np.ndarray, mul: tuple[float, float, float], add: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> np.ndarray:
    arr = rgb.astype(np.float32)
    out = np.empty_like(arr)
    for c in range(3):
        out[:, :, c] = np.clip(arr[:, :, c] * mul[c] + add[c], 8.0, 248.0)
    return out.astype(np.uint8)


def _reskin_legacy_atlas(
    out_sheet: Image.Image,
    data: dict[str, Any],
    loaded: dict[str, dict[int, Image.Image]],
    bridge_loaded: dict[str, Image.Image],
) -> int:
    """Remaster legacy slots 0..3822 in-place using Astra 6.3 Medium v3 masters (0 slot index shifts)."""
    p_cfg = json.loads(LEGACY_PIXELS_JSON.read_text(encoding="utf-8"))
    q_cfg = {k: np.array([list(row) for row in rows]) for k, rows in p_cfg["quarters"].items()}

    def quarter(v: bool, h: bool, d: bool) -> np.ndarray:
        return q_cfg["outer"] if not v and not h else q_cfg["north"] if not v else q_cfg["north"].T if not h else q_cfg["inner"] if not d else q_cfg["body"]

    def rgb_of(slug: str, mask: int = 255) -> np.ndarray:
        return np.asarray(loaded[slug][mask].convert("RGB"), dtype=np.uint8).copy()

    def outer_rgb(slug: str) -> np.ndarray:
        p = REPO_ROOT / "tiledata/worldmap-editor/terrain_v2" / slug / "outer.png"
        return np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8).copy()

    tex: dict[str, np.ndarray] = {
        "sea": rgb_of("wm-v2-deep-ocean"),
        "river": rgb_of("wm-v2-deep-ocean"),
        "lava": rgb_of("wm-v2-volcanic-lava"),
        "toxic": rgb_of("wm-v2-toxic-bog"),
        "grass": rgb_of("wm-v2-emerald-plains"),
        "sand": rgb_of("wm-v2-golden-dunes"),
        "dune": _tint_rgb(rgb_of("wm-v2-golden-dunes"), (1.03, 0.98, 0.90)),
        "snow": rgb_of("wm-v2-frost-tundra"),
        "tundra": _tint_rgb(rgb_of("wm-v2-frost-tundra"), (0.86, 0.90, 0.94)),
        "glacier": _tint_rgb(rgb_of("wm-v2-frost-tundra"), (0.78, 0.92, 1.04), (0, 6, 12)),
        "dirt": _tint_rgb(rgb_of("wm-v2-badlands-mesa"), (0.90, 0.88, 0.84)),
        "savanna": _tint_rgb(rgb_of("wm-v2-golden-farmland"), (0.94, 0.90, 0.78)),
        "red": rgb_of("wm-v2-badlands-mesa"),
        "ash": rgb_of("wm-v2-wasteland-crater"),
        "swamp": outer_rgb("wm-v2-toxic-bog"),
        "jungle": _tint_rgb(rgb_of("wm-v2-emerald-plains"), (0.76, 0.88, 0.78)),
        "farm": rgb_of("wm-v2-golden-farmland"),
        "crop": rgb_of("wm-v2-terraced-fields"),
    }

    def rgba_tile(rgb: np.ndarray) -> np.ndarray:
        return np.dstack((rgb, np.full((T, T), 255, np.uint8)))

    def make_blob(kind: str, bg: str, mask: int) -> Image.Image:
        grid = np.full((T, T), ".", dtype="<U1")
        for qx, qy, vb, hb, db in [(0, 0, 1, 8, 128), (1, 0, 1, 2, 16), (0, 1, 4, 8, 64), (1, 1, 4, 2, 32)]:
            q = quarter(bool(mask & vb), bool(mask & hb), bool(mask & db))
            if qx:
                q = np.fliplr(q)
            if qy:
                q = np.flipud(q)
            grid[qy * 8 : qy * 8 + 8, qx * 8 : qx * 8 + 8] = q
        fg = tex.get(kind, tex["grass"])
        bgt = tex.get(bg, tex["sea"])
        a = rgba_tile(fg)
        a[grid == "o", :3] = bgt[grid == "o"]
        wet = kind in ("river", "lava", "toxic", "sea")
        shore = bg == "sea" or wet
        icy = kind in ("snow", "glacier", "tundra")
        rim = ((196, 220, 232) if icy else (192, 174, 122)) if bg == "sea" else (136, 166, 134) if wet else tuple(int(v) for v in fg[5, 5])
        shade = (54, 92, 58) if not icy else (112, 152, 178)
        foam = (122, 172, 198)
        if kind in ("river", "sea"):
            rim = {"grass": (158, 166, 114), "sand": (192, 162, 108), "snow": (190, 216, 228)}.get(bg, rim)
            shade = (34, 72, 116)
        elif kind == "lava":
            rim, foam, shade = (186, 82, 28), (118, 86, 54), (72, 24, 14)
        elif kind == "toxic":
            rim, foam, shade = (98, 126, 62), (104, 138, 72), (44, 58, 32)
        if shore:
            a[grid == "e", :3] = rim
            a[grid == "f", :3] = foam
            a[grid == "i", :3] = shade
        else:
            # Soft organic blend between two land biomes (NO artificial sand border!)
            blend_e = np.clip(fg.astype(np.float32) * 0.65 + bgt.astype(np.float32) * 0.35, 8, 248).astype(np.uint8)
            blend_f = np.clip(fg.astype(np.float32) * 0.25 + bgt.astype(np.float32) * 0.75, 8, 248).astype(np.uint8)
            a[grid == "e", :3] = blend_e[grid == "e"]
            a[grid == "f", :3] = blend_f[grid == "f"]
            a[grid == "i", :3] = fg[grid == "i"]
        return Image.fromarray(a, "RGBA")

    upper_map = {
        "forest": "wm-v2-highland-forest",
        "conifer": "wm-v2-pine-taiga",
        "jungleforest": "wm-v2-jungle-canopy",
        "deadforest": "wm-v2-blighted-mire",
        "snowforest": "wm-v2-pine-taiga",
        "mountain": "wm-v2-karst-peaks",
        "snowmountain": "wm-v2-alpine-peaks",
        "volcano": "wm-v2-volcano-peaks",
        "mesa": "wm-v2-red-canyon-peaks",
    }

    def paste_slot(tid: int, im: Image.Image) -> None:
        px, py = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px, py))
        out_sheet.paste(im, (px, py))

    updated = 0
    # 1. Plain slots 0..14
    for tid in range(min(15, len(data["tiles"]))):
        k = data["tiles"][tid]["kind"]
        if k in tex:
            paste_slot(tid, Image.fromarray(rgba_tile(tex[k]), "RGBA"))
            updated += 1

    # 2. All legacy brushes (those not starting with wm_v2_)
    for b in data["brushes"]:
        kind = b.get("kind", "")
        if kind.startswith("wm_v2_"):
            continue
        bg = b.get("background", "grass")
        vm = b.get("variantMap") or {}
        seen_tids: set[int] = set()
        for mask_s, tid in vm.items():
            tid_i = int(tid)
            if tid_i in seen_tids or tid_i >= 3823:
                continue
            seen_tids.add(tid_i)
            m_int = int(mask_s)
            if kind in upper_map:
                cm = canon_mask(m_int)
                paste_slot(tid_i, loaded[upper_map[kind]][cm])
                updated += 1
            elif kind == "road":
                base = Image.fromarray(rgba_tile(tex.get(bg, tex["grass"])), "RGBA")
                base.alpha_composite(loaded["wm-v2-dirt-trail"][m_int & 15])
                paste_slot(tid_i, base)
                updated += 1
            elif kind in ("bridge-horizontal", "bridge-vertical"):
                cm = canon_mask(m_int)
                river_bg = "grass" if bg == "water" else bg
                base = make_blob("river", river_bg, cm)
                br_im = bridge_loaded["v2-bridge-wood-h" if kind == "bridge-horizontal" else "v2-bridge-wood-v"]
                base.alpha_composite(br_im)
                paste_slot(tid_i, base)
                updated += 1
            else:
                cm = canon_mask(m_int)
                paste_slot(tid_i, make_blob(kind, bg, cm))
                updated += 1
    return updated


def bake_worldmap_v2(*, dry: bool = False, reskin_legacy: bool = True) -> dict[str, Any]:
    loaded: dict[str, dict[int, Image.Image]] = {}
    errors: list[str] = []

    for spec in WORLDMAP_V2_SPECS:
        slug = spec["slug"]
        rdir = REPO_ROOT / "tiledata/worldmap-editor/terrain_v2" / slug
        pal_path = REPO_ROOT / spec["palette"]
        if not rdir.is_dir():
            errors.append(f"Missing folder {rdir}")
            continue
        vkind = spec["verifyKind"]
        if vkind == "upper_blob":
            errs = _verify_upper_blob_dir(rdir, pal_path)
            if errs:
                errors.append(f"{slug}: {errs[:5]}")
        else:
            ok, _m, errs = verify_terrain_pack_dir(rdir, kind=vkind, palette_path=pal_path)
            if not ok:
                errors.append(f"{slug}: {errs[:5]}")

        imgs: dict[int, Image.Image] = {}
        if spec["neighborhood"] == 8:
            for m in CANON_MASKS:
                p = rdir / f"m_{m:03d}.png"
                if p.is_file():
                    imgs[m] = Image.open(p).convert("RGBA")
                else:
                    errors.append(f"Missing {p}")
        else:
            for m in MASKS_16:
                p = rdir / f"m_{m:02d}.png"
                if p.is_file():
                    imgs[m] = Image.open(p).convert("RGBA")
                else:
                    errors.append(f"Missing {p}")
        loaded[slug] = imgs

    # Verify 6 overworld bridges
    fable_pal = load_palette(REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json")
    bridge_loaded: dict[str, Image.Image] = {}
    bdir = REPO_ROOT / "tiledata/worldmap-editor/terrain_v2/wm-v2-overworld-bridges"
    for br in WORLDMAP_V2_BRIDGES:
        p = bdir / br["file"]
        errs = _verify_single_png(p, fable_pal)
        if errs:
            errors.extend(f"bridge/{br['id']}: {e}" for e in errs)
        else:
            bridge_loaded[br["id"]] = Image.open(p).convert("RGBA")

    # Verify 24 overworld landmarks (2x2 or 3x3)
    landmark_loaded: dict[str, list[list[Image.Image]]] = {}
    for lm in WORLDMAP_V2_LANDMARKS:
        slug = lm["slug"]
        rdir = REPO_ROOT / "tiledata/worldmap-editor/landmarks_v2" / slug
        pal = load_palette(REPO_ROOT / lm["palette"])
        w_t, h_t = int(lm["width"]), int(lm["height"])
        rows_im: list[list[Image.Image]] = []
        for dy in range(h_t):
            row_im: list[Image.Image] = []
            for dx in range(w_t):
                p = rdir / f"t_{dx}_{dy}.png"
                errs = _verify_single_png(p, pal)
                if errs:
                    errors.extend(f"{slug}: {e}" for e in errs)
                    continue
                row_im.append(Image.open(p).convert("RGBA"))
            rows_im.append(row_im)
        landmark_loaded[slug] = rows_im

    # Verify 6 maritime & overworld props (16x16)
    prop_loaded: dict[str, Image.Image] = {}
    pdir = REPO_ROOT / "tiledata/worldmap-editor/props_v2"
    for pr in WORLDMAP_V2_PROPS:
        p = pdir / pr["file"]
        errs = _verify_single_png(p, fable_pal)
        if errs:
            errors.extend(f"prop/{pr['id']}: {e}" for e in errs)
        else:
            prop_loaded[pr["id"]] = Image.open(p).convert("RGBA")

    # Verify optional 200-object worldmap expansion manifest (`tiledata/worldmap-editor/objects_v2_manifest.json`)
    manifest_objects: list[dict[str, Any]] = []
    obj_loaded: dict[str, list[list[Image.Image]]] = {}
    pal_cache: dict[str, set[tuple[int, int, int]]] = {}
    if OBJECTS_MANIFEST_JSON.is_file():
        manifest_data = json.loads(OBJECTS_MANIFEST_JSON.read_text(encoding="utf-8"))
        manifest_objects = list(manifest_data.get("objects") or [])
        for obj in manifest_objects:
            slug = str(obj["slug"])
            w_t, h_t = int(obj["width"]), int(obj["height"])
            pal_rel = str(obj["palette"])
            if pal_rel not in pal_cache:
                pal_cache[pal_rel] = load_palette(REPO_ROOT / pal_rel)
            pal = pal_cache[pal_rel]
            odir = OBJECTS_V2_DIR / slug
            lm_png = odir / "landmark.png"
            lm_errs = _verify_single_png(lm_png, pal, size=(w_t * T, h_t * T))
            if lm_errs:
                errors.extend(f"obj/{slug}: {e}" for e in lm_errs)
                continue
            full_im = Image.open(lm_png).convert("RGBA")
            rows_im: list[list[Image.Image]] = []
            for dy in range(h_t):
                row_im: list[Image.Image] = []
                for dx in range(w_t):
                    sp = odir / f"t_{dx}_{dy}.png"
                    crop_im = full_im.crop((dx * T, dy * T, (dx + 1) * T, (dy + 1) * T))
                    serrs = _verify_slice_png(sp, pal, crop_im)
                    if serrs:
                        errors.extend(f"obj/{slug}: {e}" for e in serrs)
                        continue
                    row_im.append(Image.open(sp).convert("RGBA"))
                rows_im.append(row_im)
            obj_loaded[slug] = rows_im

    if errors:
        raise RuntimeError("worldmap-v2 verification failed:\n" + "\n".join(errors[:25]))

    sheet0 = Image.open(SHEET_PNG).convert("RGBA")
    data = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    count0 = int(data["count"])
    before_arr = np.asarray(sheet0)

    owned_brush_ids = {f"worldmap-brush-{s['kind']}-any" for s in WORLDMAP_V2_SPECS}

    prev_own = json.loads(PINS_JSON.read_text(encoding="utf-8")) if PINS_JSON.is_file() else {}
    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and prev_own.get("cells"):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own["cells"].items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), "worldmap-v2 pinned tid < baseCount"
    own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, Any]]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, tile_meta: dict[str, Any]) -> int:
        nonlocal count
        if pkey in own["cells"]:
            tid = own["cells"][pkey]
        else:
            tid = count
            own["cells"][pkey] = tid
            count += 1
        mine[tid] = (cell_im, tile_meta)
        return tid

    new_brushes: list[dict[str, Any]] = []
    for spec in WORLDMAP_V2_SPECS:
        slug = spec["slug"]
        kind = spec["kind"]
        name = spec["name"]
        layer = spec["layer"]
        walkable = bool(spec["walkable"])
        nb = int(spec["neighborhood"])
        imgs = loaded[slug]
        used_tids: dict[int, int] = {}
        tile_list: list[int] = []

        if nb == 8:
            for m in CANON_MASKS:
                pkey = f"wm2:{slug}:m:{m:03d}"
                tmeta = {"kind": kind, "background": "any", "label": name, "layer": layer, "walkable": walkable}
                tid = alloc_slot(pkey, imgs[m], tmeta)
                used_tids[m] = tid
                tile_list.append(tid)
            vm = {str(m): used_tids[canon_mask(m)] for m in range(256)}
        else:
            for m in MASKS_16:
                pkey = f"wm2:{slug}:m:{m:02d}"
                tmeta = {"kind": kind, "background": "any", "label": name, "layer": layer, "walkable": walkable}
                tid = alloc_slot(pkey, imgs[m], tmeta)
                used_tids[m] = tid
                tile_list.append(tid)
            vm = {str(m): used_tids[m] for m in MASKS_16}

        new_brushes.append({
            "id": f"worldmap-brush-{kind}-any",
            "name": name,
            "kind": kind,
            "background": "any",
            "layer": layer,
            "neighborhood": nb,
            "tiles": tile_list,
            "variantMap": vm,
        })

    # Allocate 24 landmarks (2x2 or 3x3)
    new_landmarks: list[dict[str, Any]] = []
    for lm in WORLDMAP_V2_LANDMARKS:
        slug = lm["slug"]
        w_t, h_t = int(lm["width"]), int(lm["height"])
        rows_im = landmark_loaded[slug]
        rows_tids: list[list[int]] = []
        for dy in range(h_t):
            row_tids: list[int] = []
            for dx in range(w_t):
                bottom = dy == h_t - 1
                entrance = bottom and dx == (w_t // 2)
                walk = (not bottom) or entrance
                pkey = f"wm2:lm:{slug}:{dx}:{dy}"
                tmeta = {
                    "kind": "worldmap_v2_landmark",
                    "background": "any",
                    "label": f"{lm['name']} 입구" if entrance else lm["name"],
                    "layer": "upper",
                    "walkable": walk,
                }
                row_tids.append(alloc_slot(pkey, rows_im[dy][dx], tmeta))
            rows_tids.append(row_tids)
        new_landmarks.append({
            "id": lm["id"],
            "slug": slug,
            "name": lm["name"],
            "en": lm["en"],
            "family": lm["family"],
            "width": w_t,
            "height": h_t,
            "rows": rows_tids,
        })

    # Allocate 6 walkable overworld bridge tiles
    new_bridges: list[dict[str, Any]] = []
    for br in WORLDMAP_V2_BRIDGES:
        pkey = f"wm2:bridge:{br['id']}"
        tmeta = {
            "kind": f"wm_v2_bridge_{br['axis']}",
            "background": "any",
            "label": br["name"],
            "layer": "upper",
            "walkable": True,
        }
        tid = alloc_slot(pkey, bridge_loaded[br["id"]], tmeta)
        new_bridges.append({
            "id": br["id"],
            "name": br["name"],
            "en": br["en"],
            "axis": br["axis"],
            "tile": tid,
        })

    # Allocate 6 maritime & map decorative props
    new_props: list[dict[str, Any]] = []
    for pr in WORLDMAP_V2_PROPS:
        pkey = f"wm2:prop:{pr['id']}"
        tmeta = {
            "kind": "worldmap_v2_prop",
            "background": "any",
            "label": pr["name"],
            "layer": "upper",
            "walkable": bool(pr["walkable"]),
        }
        tid = alloc_slot(pkey, prop_loaded[pr["id"]], tmeta)
        new_props.append({
            "id": pr["id"],
            "name": pr["name"],
            "en": pr["en"],
            "family": pr["family"],
            "walkable": bool(pr["walkable"]),
            "tile": tid,
        })

    # Allocate 200-object worldmap expansion (multi-tile -> landmarks, 1x1 -> props)
    catalog_landmarks: list[dict[str, Any]] = []
    catalog_props: list[dict[str, Any]] = []
    for obj in manifest_objects:
        slug = str(obj["slug"])
        oid = str(obj["id"])
        w_t, h_t = int(obj["width"]), int(obj["height"])
        rows_im = obj_loaded[slug]
        if w_t > 1 or h_t > 1:
            rows_tids: list[list[int]] = []
            for dy in range(h_t):
                row_tids: list[int] = []
                for dx in range(w_t):
                    bottom = dy == h_t - 1
                    entrance = bottom and dx == (w_t // 2)
                    walk = (not bottom) or entrance
                    pkey = f"wm2:obj:{slug}:{dx}:{dy}"
                    tmeta = {
                        "kind": "worldmap_v2_landmark",
                        "background": "any",
                        "label": f"{obj['name']} 입구" if entrance else obj["name"],
                        "layer": "upper",
                        "walkable": walk,
                    }
                    row_tids.append(alloc_slot(pkey, rows_im[dy][dx], tmeta))
                rows_tids.append(row_tids)
            entry = {
                "id": oid,
                "slug": slug,
                "name": obj["name"],
                "en": obj["en"],
                "family": obj["family"],
                "width": w_t,
                "height": h_t,
                "rows": rows_tids,
            }
            new_landmarks.append(entry)
            catalog_landmarks.append({
                "id": oid,
                "slug": slug,
                "family": obj["family"],
                "width": w_t,
                "height": h_t,
                "ko": obj["name"],
                "en": obj["en"],
            })
        else:
            walk = bool(obj["walkable"])
            pkey = f"wm2:obj:{slug}:0:0"
            tmeta = {
                "kind": "worldmap_v2_prop",
                "background": "any",
                "label": obj["name"],
                "layer": "upper",
                "walkable": walk,
            }
            tid = alloc_slot(pkey, rows_im[0][0], tmeta)
            new_props.append({
                "id": oid,
                "name": obj["name"],
                "en": obj["en"],
                "family": obj["family"],
                "walkable": walk,
                "tile": tid,
            })
            catalog_props.append({
                "id": oid,
                "family": obj["family"],
                "walkable": walk,
                "ko": obj["name"],
                "en": obj["en"],
            })

    rows_n = math.ceil(count / COLS)
    final_h = max(sheet0.height, rows_n * T)
    assert final_h <= 8192, f"worldmap-authoring.png height {final_h} exceeds WebGL 8192px limit"
    added = count - base_count
    print(
        f"[bake_worldmap_v2] baseCount={base_count} -> newCount={count} (+{added} tiles), "
        f"{len(new_brushes)} v2 brushes, {len(new_bridges)} bridges, {len(new_landmarks)} landmarks, "
        f"{len(new_props)} props, sheet={COLS*T}x{final_h}px"
    )

    if dry:
        return {
            "dry": True,
            "baseCount": base_count,
            "newCount": count,
            "addedTiles": added,
            "brushes": len(new_brushes),
            "bridges": len(new_bridges),
            "landmarks": len(new_landmarks),
            "props": len(new_props),
            "sheetHeightPx": final_h,
        }

    out_sheet = Image.new("RGBA", (COLS * T, final_h), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))

    reskinned_legacy = 0
    if reskin_legacy:
        reskinned_legacy = _reskin_legacy_atlas(out_sheet, data, loaded, bridge_loaded)

    for tid, (cell_im, _tm) in mine.items():
        px_x, px_y = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    pin_diffs = 0
    if not reskin_legacy:
        after_arr = np.asarray(out_sheet)
        all_own_tids = set(own["cells"].values())
        for tid_chk in range(count0):
            if tid_chk in all_own_tids:
                continue
            x0, y0 = (tid_chk % COLS) * T, (tid_chk // COLS) * T
            if y0 + T <= before_arr.shape[0]:
                if not np.array_equal(before_arr[y0:y0 + T, x0:x0 + T], after_arr[y0:y0 + T, x0:x0 + T]):
                    pin_diffs += 1
        assert pin_diffs == 0, f"worldmap-v2: pin_diffs={pin_diffs} != 0"

    out_sheet.save(SHEET_PNG, optimize=True)

    tiles_meta = list(data["tiles"])
    while len(tiles_meta) < count:
        tiles_meta.append({"kind": "sea", "background": "plain", "label": "바다", "layer": "lower", "walkable": False})
    for tid, (_im, tm) in mine.items():
        tiles_meta[tid] = tm

    kept_brushes = [b for b in data["brushes"] if b.get("id") not in owned_brush_ids]
    all_brushes = kept_brushes + new_brushes

    data["count"] = count
    data["tiles"] = tiles_meta
    data["brushes"] = all_brushes
    data["bridges"] = new_bridges
    data["landmarks"] = new_landmarks
    data["props"] = new_props
    data["sha256"] = hashlib.sha256(SHEET_PNG.read_bytes()).hexdigest()
    SHEET_JSON.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    counts_data = json.loads(COUNTS_JSON.read_text(encoding="utf-8"))
    counts_data["tex_worldmap_authoring"]["count"] = count
    COUNTS_JSON.write_text(json.dumps(counts_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    PINS_JSON.parent.mkdir(parents=True, exist_ok=True)
    PINS_JSON.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if manifest_objects:
        OBJECTS_CATALOG_JSON.write_text(
            json.dumps(
                {"version": 1, "landmarks": catalog_landmarks, "props": catalog_props},
                ensure_ascii=False,
                separators=(",", ":"),
            ) + "\n",
            encoding="utf-8",
        )

    # Regenerate brushes.png contact preview
    preview = Image.new("RGBA", (8 * 64, ((len(all_brushes) + 7) // 8) * 64), (28, 36, 44, 255))
    for i, b in enumerate(all_brushes):
        is_v2 = b.get("kind", "").startswith("wm_v2_")
        vm = b.get("variantMap", {})
        sample_tid = int(vm.get("255", vm.get("0", b["tiles"][0])) if is_v2 and b.get("layer") == "lower" else vm.get("0", b["tiles"][0]))
        sx, sy = (sample_tid % COLS) * T, (sample_tid // COLS) * T
        cell = out_sheet.crop((sx, sy, sx + T, sy + T))
        preview.paste(cell.resize((64, 64), Image.Resampling.NEAREST), ((i % 8) * 64, (i // 8) * 64))
    BRUSHES_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    preview.save(BRUSHES_PREVIEW)

    return {
        "dry": False,
        "baseCount": base_count,
        "newCount": count,
        "addedTiles": added,
        "reskinnedLegacyTiles": reskinned_legacy,
        "brushes": len(new_brushes),
        "totalBrushes": len(all_brushes),
        "bridges": len(new_bridges),
        "landmarks": len(new_landmarks),
        "props": len(new_props),
        "sheetHeightPx": final_h,
        "pinDiffs": pin_diffs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Remaster & bake worldmap-terrain-v2 Astra v3 overworld atlas.")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--no-reskin-legacy", action="store_true")
    args = ap.parse_args(argv)
    res = bake_worldmap_v2(dry=args.dry, reskin_legacy=not args.no_reskin_legacy)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
