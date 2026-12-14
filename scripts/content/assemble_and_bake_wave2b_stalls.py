#!/usr/bin/env python3
"""Wave 2B: Assemble, Owner-Waive, Bake & Retire 2-Layer Modular Stalls across 5 Worlds.

4 modular stall kits (44 1x parts total) compiled into 5 worlds (80 kits = 55 parts + 25 2-Layer compounds):
  1. cyberpunk_city (`cp_stall2` -> `cp-stall2-*`, palette `fable-city.json`)
  2. sengoku_edo    (`se_yatai2` -> `se-yatai2-*`, palette `sengoku-edo.json`)
  3. beodeul_city   (`bd_market2` -> `bd-market2-*`, palette `farm-valley.json`)
  4. farm_valley    (`bd_market2` -> `fm-market2-*`, palette `farm-valley.json`)
  5. desert_east    (`de_bazaar2` -> `de-bazaar2-*`, palette `desert_east/palette.json`)

Usage:
  python3 scripts/content/assemble_and_bake_wave2b_stalls.py assemble
  python3 scripts/content/assemble_and_bake_wave2b_stalls.py manifest
  python3 scripts/content/assemble_and_bake_wave2b_stalls.py bake
  python3 scripts/content/assemble_and_bake_wave2b_stalls.py retire
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

import object_gate as OG  # noqa: E402
from building_gen.palette import load_palette, verify_part_image  # noqa: E402

T = 16
STALLS_DIR = ROOT / "tiledata" / "modular-stalls"
MANIFEST_PATH = STALLS_DIR / "wave2b-waiver-manifest.json"
PREVIEW_DIR = ROOT / ".cache" / "wave2b-modular-stalls"
WAIVER_BATCH_ID = "owner-wave2b-stalls-2026-12-14"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}


def _parts_for(
    kit_prefix: str,
    out_prefix: str,
    label_prefix: str,
    ov_specs: list[tuple[str, str, list[str]]],
    seat_slug: str,
    seat_name: str,
    seat_tags: list[str],
    base_tags: list[str],
) -> list[dict[str, Any]]:
    parts: list[dict[str, Any]] = [
        {"id": f"{out_prefix}-roof-l", "src": f"{kit_prefix}-roof-l.png", "name": f"{label_prefix} 좌측 지붕 차양(1×1)", "role": "roof_left", "layer": "lower", "solid": False, "tags": [*base_tags, "roof", "modular"]},
        {"id": f"{out_prefix}-roof-m", "src": f"{kit_prefix}-roof-m.png", "name": f"{label_prefix} 중앙 지붕 차양(1×1)", "role": "roof_mid", "layer": "lower", "solid": False, "tags": [*base_tags, "roof", "modular"]},
        {"id": f"{out_prefix}-roof-r", "src": f"{kit_prefix}-roof-r.png", "name": f"{label_prefix} 우측 지붕 차양(1×1)", "role": "roof_right", "layer": "lower", "solid": False, "tags": [*base_tags, "roof", "modular"]},
        {"id": f"{out_prefix}-bay-l", "src": f"{kit_prefix}-bay-l.png", "name": f"{label_prefix} 좌측 기둥·판매대(1×2)", "role": "bay_left", "layer": "lower", "solid": True, "tags": [*base_tags, "bay", "modular"]},
        {"id": f"{out_prefix}-bay-m", "src": f"{kit_prefix}-bay-m.png", "name": f"{label_prefix} 중앙 카운터·판매대(1×2)", "role": "bay_mid", "layer": "lower", "solid": True, "tags": [*base_tags, "bay", "modular"]},
        {"id": f"{out_prefix}-bay-r", "src": f"{kit_prefix}-bay-r.png", "name": f"{label_prefix} 우측 기둥·판매대(1×2)", "role": "bay_right", "layer": "lower", "solid": True, "tags": [*base_tags, "bay", "modular"]},
    ]
    for ov_slug, ov_name, ov_tags in ov_specs:
        parts.append({
            "id": f"{out_prefix}-ov-{ov_slug}",
            "src": f"{kit_prefix}-ov-{ov_slug}.png",
            "name": f"{label_prefix} {ov_name} 오버레이(2L 상층)",
            "role": "wall_addon",
            "layer": "upper",
            "solid": False,
            "tags": [*base_tags, *ov_tags, "overlay"],
        })
    parts.append({
        "id": f"{out_prefix}-{seat_slug}",
        "src": f"{kit_prefix}-{seat_slug}.png",
        "name": f"{label_prefix} {seat_name}(2×2)",
        "role": "courtyard_prop",
        "layer": "lower",
        "solid": True,
        "tags": [*base_tags, *seat_tags, "seating"],
    })
    return parts


def _compounds_for(
    out_prefix: str,
    seat_slug: str,
    specs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for sp in specs:
        w = sp["w"]
        h = sp["h"]
        lower_ops: list[tuple[str, int, int]] = [
            (f"{out_prefix}-roof-l", 0, 0),
            *[(f"{out_prefix}-roof-m", x, 0) for x in range(1, w - 1)],
            (f"{out_prefix}-roof-r", w - 1, 0),
            (f"{out_prefix}-bay-l", 0, 1),
            *[(f"{out_prefix}-bay-m", x, 1) for x in range(1, w - 1)],
            (f"{out_prefix}-bay-r", w - 1, 1),
        ]
        if sp.get("seat_pos") is not None:
            sx, sy = sp["seat_pos"]
            lower_ops.append((f"{out_prefix}-{seat_slug}", sx, sy))
        upper_ops = [(f"{out_prefix}-ov-{ov}", gx, 1) for ov, gx in sp["overlays"]]
        out.append({
            "id": f"{out_prefix}-{sp['slug']}",
            "slug": sp["slug"],
            "w": w,
            "h": h,
            "name": sp["name"],
            "desc": sp["desc"],
            "door": sp["door"],
            "tier": sp["tier"],
            "extra_tags": sp.get("tags", []),
            "lower_ops": lower_ops,
            "upper_ops": upper_ops,
        })
    return out


WORLD_CONFIGS: list[dict[str, Any]] = [
    {
        "world": "cyberpunk_city",
        "kit_dir": "cp_stall2",
        "kit_prefix": "cp-stall2",
        "out_prefix": "cp-stall2",
        "short": "cp",
        "stem": "cyberpunkCity",
        "png": "public/assets/cyberpunk-city/cyberpunk-city-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["사이버펑크", "네온 야시장", "구룡 골목"],
        "base_tags": ["cyberpunk", "neon", "night-market", "stall", "yatai"],
        "parts": _parts_for(
            "cp-stall2", "cp-stall2", "사이버 네온 노점",
            [
                ("ramen", "심야 네온 라멘", ["ramen", "food"]),
                ("skewer", "합성꼬치 그릴", ["skewer", "food"]),
                ("drinks", "네온 칵테일·드링크", ["drinks", "bar"]),
                ("cyberware", "암시장 사이버웨어", ["cyberware", "tech"]),
            ],
            "seat-table", "야외 네온 드럼통 테이블·스툴", ["table", "drum"],
            ["cyberpunk", "neon", "night-market", "stall"],
        ),
        "compounds": _compounds_for("cp-stall2", "seat-table", [
            {
                "slug": "ramen-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "사이버 2-Layer 네온 라멘 야타이(3×3)",
                "desc": "building-gen-v2 조립형 3×3 사이버펑크 네온 라멘 포장마차",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("ramen", 1)], "tags": ["ramen", "food"],
            },
            {
                "slug": "cyberware-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "사이버 2-Layer 암시장 사이버웨어 부스(3×3)",
                "desc": "building-gen-v2 조립형 3×3 암시장 사이버웨어·데이터칩 노점",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("cyberware", 1)], "tags": ["cyberware", "kiosk"],
            },
            {
                "slug": "ramen-skewer-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "사이버 2-Layer 야시장 라멘·꼬치 더블 야타이(4×3)",
                "desc": "building-gen-v2 조립형 4×3 네온 라멘·합성꼬치 야시장 노점",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("ramen", 1), ("skewer", 2)], "tags": ["ramen", "skewer"],
            },
            {
                "slug": "drink-tech-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "사이버 2-Layer 네온 드링크·사이버웨어 바(4×3)",
                "desc": "building-gen-v2 조립형 4×3 네온 칵테일 바·암시장 테크 가판대",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("drinks", 1), ("cyberware", 2)], "tags": ["drinks", "cyberware"],
            },
            {
                "slug": "courtyard-5x5", "w": 5, "h": 5, "tier": "medium",
                "name": "사이버 2-Layer 야시장 야타이·드럼통 좌석 중정(5×5)",
                "desc": "building-gen-v2 조립형 5×5 사이버 야시장 3연속 노점과 네온 드럼통 좌석",
                "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
                "overlays": [("ramen", 1), ("drinks", 2), ("skewer", 3)],
                "seat_pos": (2, 3), "tags": ["courtyard", "night-market"],
            },
        ]),
        "retire": {
            "cp-ogv2-prop-newsstand-kiosk": "cp-stall2-cyberware-3x3",
            "cp-ogv2-prop-yatai-cyberware-stall": "cp-stall2-cyberware-3x3",
            "cp-ogv2-prop-yatai-drink-bar": "cp-stall2-drink-tech-4x3",
            "cp-ogv2-prop-yatai-ramen-stall": "cp-stall2-ramen-3x3",
            "cp-ogv2-prop-yatai-skewer-stall": "cp-stall2-ramen-skewer-4x3",
            "cp-ogv2-prop-yatai-takoyaki-stall": "cp-stall2-ramen-skewer-4x3",
            "cp-v1-prop-newsstand-kiosk": "cp-stall2-cyberware-3x3",
            "cp-v1-prop-yatai-drink-bar": "cp-stall2-drink-tech-4x3",
            "cp-v1-prop-yatai-ramen-stall": "cp-stall2-ramen-3x3",
            "cp-v1-prop-yatai-takoyaki-stall": "cp-stall2-ramen-skewer-4x3",
            "cp-w01-mkt-ramen": "cp-stall2-ramen-skewer-4x3",
            "cp-w03-slm-shack": "cp-stall2-courtyard-5x5",
        },
    },
    {
        "world": "sengoku_edo",
        "kit_dir": "se_yatai2",
        "kit_prefix": "se-yatai2",
        "out_prefix": "se-yatai2",
        "short": "se",
        "stem": "sengokuEdo",
        "png": "public/assets/sengoku-edo/sengoku-edo-chipset.png",
        "palette": "harness/building-gen/palettes/sengoku-edo.json",
        "themes": ["전국·에도", "에도 성하마을", "마츠리 야타이"],
        "base_tags": ["edo", "sengoku", "yatai", "festival", "stall"],
        "parts": _parts_for(
            "se-yatai2", "se-yatai2", "에도 목조 야타이",
            [
                ("dango", "삼색당고·말차 다점", ["dango", "tea"]),
                ("soba", "에도 소바·우동", ["soba", "noodle"]),
                ("fish", "신선 생선·어물전", ["fish", "market"]),
                ("masks", "축제 여우가면·초롱", ["masks", "festival"]),
            ],
            "seat-bench", "홍천 에도 찻집 평상·다과상", ["bench", "ochaya"],
            ["edo", "sengoku", "yatai", "stall"],
        ),
        "compounds": _compounds_for("se-yatai2", "seat-bench", [
            {
                "slug": "dango-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "에도 2-Layer 삼색당고·다점 야타이(3×3)",
                "desc": "building-gen-v2 조립형 3×3 에도 삼색당고·말차 찻집 야타이",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("dango", 1)], "tags": ["dango", "tea"],
            },
            {
                "slug": "soba-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "에도 2-Layer 소바·오뎅 포장마차 야타이(3×3)",
                "desc": "building-gen-v2 조립형 3×3 에도 밤거리 소바 야타이",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("soba", 1)], "tags": ["soba", "food"],
            },
            {
                "slug": "festival-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "에도 2-Layer 마츠리 가면·생선 야타이(4×3)",
                "desc": "building-gen-v2 조립형 4×3 축제 여우가면·어물전 더블 야타이",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("masks", 1), ("fish", 2)], "tags": ["masks", "fish"],
            },
            {
                "slug": "soba-dango-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "에도 2-Layer 성하마을 소바·당고 야타이(4×3)",
                "desc": "building-gen-v2 조립형 4×3 에도 소바·화과자 연립 야타이",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("soba", 1), ("dango", 2)], "tags": ["soba", "dango"],
            },
            {
                "slug": "ochaya-5x5", "w": 5, "h": 5, "tier": "medium",
                "name": "에도 2-Layer 야타이·홍천 찻집 평상 중정(5×5)",
                "desc": "building-gen-v2 조립형 5×5 에도 3연속 야타이와 홍천 평상 찻집 뜰",
                "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
                "overlays": [("dango", 1), ("soba", 2), ("masks", 3)],
                "seat_pos": (2, 3), "tags": ["courtyard", "ochaya"],
            },
        ]),
        "retire": {
            "se-f18-prop-ochaya-dango-tea-stall": "se-yatai2-ochaya-5x5",
            "se-ogv2-stall-fish": "se-yatai2-festival-4x3",
            "se-ogv2-stall-food": "se-yatai2-soba-3x3",
            "se-ogv2-stall-veg": "se-yatai2-festival-4x3",
            "se-ogv2-yatai-sushi-soba": "se-yatai2-soba-dango-4x3",
            "se-w02-fud-oden": "se-yatai2-soba-3x3",
            "se-w02-fud-soba": "se-yatai2-soba-3x3",
            "se-w02-fud-sush": "se-yatai2-festival-4x3",
            "se-w02-fud-temp": "se-yatai2-soba-dango-4x3",
            "se-w02-shp-ukiy": "se-yatai2-festival-4x3",
            "se-w02-snt-bell": "se-yatai2-festival-4x3",
            "se-w04-fst-fish": "se-yatai2-festival-4x3",
            "se-w04-fst-ice": "se-yatai2-dango-3x3",
            "se-w04-fst-ring": "se-yatai2-festival-4x3",
            "se-w04-fst-tako": "se-yatai2-soba-dango-4x3",
            "se-w05-ons-dng": "se-yatai2-dango-3x3",
        },
    },
    {
        "world": "beodeul_city",
        "kit_dir": "bd_market2",
        "kit_prefix": "bd-market2",
        "out_prefix": "bd-market2",
        "short": "bd",
        "stem": "beodeulCity",
        "png": "public/assets/beodeul-city/beodeul-city-chipset.png",
        "palette": "harness/building-gen/palettes/farm-valley.json",
        "themes": ["버들항", "중세 장터", "항구 시장"],
        "base_tags": ["beodeul", "medieval", "market", "stall"],
        "parts": _parts_for(
            "bd-market2", "bd-market2", "버들항 장터 가판",
            [
                ("bakery", "화덕빵·파이 빵집", ["bakery", "bread"]),
                ("cheese", "수제 치즈·꿀단지", ["cheese", "honey"]),
                ("flowers", "생화 화분·꽃다발", ["flowers", "florist"]),
                ("produce", "신선 과일·채소 청과", ["produce", "fruit"]),
            ],
            "seat-barrel", "오크통 원형 테이블·나무 스툴", ["barrel", "table"],
            ["beodeul", "medieval", "market", "stall"],
        ),
        "compounds": _compounds_for("bd-market2", "seat-barrel", [
            {
                "slug": "bakery-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "버들항 2-Layer 화덕빵·파이 장터 노점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 버들항 장터 빵집 차양 노점",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("bakery", 1)], "tags": ["bakery", "food"],
            },
            {
                "slug": "produce-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "버들항 2-Layer 청과물·채소 장터 노점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 버들항 신선 과일·채소 가판대",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("produce", 1)], "tags": ["produce", "fruit"],
            },
            {
                "slug": "bakery-cheese-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "버들항 2-Layer 빵·치즈·꿀 더블 장터(4×3)",
                "desc": "building-gen-v2 조립형 4×3 버들항 화덕빵·수제 치즈 연립 노점",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("bakery", 1), ("cheese", 2)], "tags": ["bakery", "cheese"],
            },
            {
                "slug": "flower-produce-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "버들항 2-Layer 꽃집·청과물 더블 장터(4×3)",
                "desc": "building-gen-v2 조립형 4×3 버들항 생화 화분·청과물 연립 노점",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("flowers", 1), ("produce", 2)], "tags": ["flowers", "produce"],
            },
            {
                "slug": "plaza-5x5", "w": 5, "h": 5, "tier": "medium",
                "name": "버들항 2-Layer 장터 3연립 노점·오크통 광장(5×5)",
                "desc": "building-gen-v2 조립형 5×5 버들항 시장 노점과 오크통 테이블 쉼터",
                "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
                "overlays": [("bakery", 1), ("cheese", 2), ("produce", 3)],
                "seat_pos": (2, 3), "tags": ["courtyard", "plaza"],
            },
        ]),
        "retire": {
            "bd-obj-awning-booth": "bd-market2-bakery-3x3",
            "bd-pick-desert-oasis-stall": "bd-market2-produce-3x3",
            "bd-pick-swamp-stilt-stall": "bd-market2-produce-3x3",
            "bd-pick-walled-market-cloth-stall": "bd-market2-flower-produce-4x3",
            "bd-v5-arcane-curio-stall": "bd-market2-bakery-cheese-4x3",
            "bd-v5-guild-weapon-stall": "bd-market2-bakery-cheese-4x3",
            "bd-v8-out-fishmonger-ice-stall": "bd-market2-produce-3x3",
            "bd-v8-out-stall-armor-blue-awning": "bd-market2-plaza-5x5",
            "bd-v8-out-stall-bakery-gold-awning": "bd-market2-bakery-3x3",
            "bd-v8-out-stall-curios-teal-awning": "bd-market2-flower-produce-4x3",
            "bd-v8-out-stall-fruits-green-awning": "bd-market2-produce-3x3",
            "bd-v8-out-stall-potions-violet-awning": "bd-market2-bakery-cheese-4x3",
            "bd-v8-out-stall-weapons-red-awning": "bd-market2-plaza-5x5",
        },
    },
    {
        "world": "farm_valley",
        "kit_dir": "bd_market2",
        "kit_prefix": "bd-market2",
        "out_prefix": "fm-market2",
        "short": "fm",
        "stem": "farmValley",
        "png": "public/assets/farm-valley/farm-valley-chipset.png",
        "palette": "harness/building-gen/palettes/farm-valley.json",
        "themes": ["농장·목장", "직거래 장터", "시골 마을"],
        "base_tags": ["farm", "valley", "market", "stall"],
        "parts": _parts_for(
            "bd-market2", "fm-market2", "농장 직거래 가판",
            [
                ("bakery", "화덕 파이·빵 매대", ["bakery", "pie"]),
                ("cheese", "수제 치즈·꿀 매대", ["cheese", "honey"]),
                ("flowers", "생화 화분 매대", ["flowers", "florist"]),
                ("produce", "유기농 채소·과일 매대", ["produce", "harvest"]),
            ],
            "seat-barrel", "농장 오크통 시음 테이블·스툴", ["barrel", "table"],
            ["farm", "valley", "market", "stall"],
        ),
        "compounds": _compounds_for("fm-market2", "seat-barrel", [
            {
                "slug": "bakery-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "농장 2-Layer 화덕 파이·빵 직거래 노점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 농장 수제 파이·빵 직판대",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("bakery", 1)], "tags": ["bakery", "pie"],
            },
            {
                "slug": "flower-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "농장 2-Layer 생화 화분 장터 노점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 농장 생화·허브 화분 직판대",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("flowers", 1)], "tags": ["flowers", "herb"],
            },
            {
                "slug": "cheese-bakery-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "농장 2-Layer 수제 치즈·꿀·빵 직판대(4×3)",
                "desc": "building-gen-v2 조립형 4×3 목장 치즈·벌꿀·화덕빵 연립 장터",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("cheese", 1), ("bakery", 2)], "tags": ["cheese", "bakery"],
            },
            {
                "slug": "harvest-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "농장 2-Layer 채소·과일·꽃 직거래 장터(4×3)",
                "desc": "building-gen-v2 조립형 4×3 농산물 수확물·생화 연립 노점",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("produce", 1), ("flowers", 2)], "tags": ["produce", "flowers"],
            },
            {
                "slug": "market-5x5", "w": 5, "h": 5, "tier": "medium",
                "name": "농장 2-Layer 파머스 마켓·오크통 시음 중정(5×5)",
                "desc": "building-gen-v2 조립형 5×5 농장 직거래 3연립 노점과 오크통 쉼터",
                "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
                "overlays": [("produce", 1), ("cheese", 2), ("bakery", 3)],
                "seat_pos": (2, 3), "tags": ["courtyard", "farmers-market"],
            },
        ]),
        "retire": {
            "fm-f18-prop-bakery-pie-stall": "fm-market2-bakery-3x3",
            "fm-f18-prop-cheese-honey-stall": "fm-market2-cheese-bakery-4x3",
            "fm-f18-prop-flower-stall": "fm-market2-flower-3x3",
            "fm-w01-mkt-stall-a": "fm-market2-harvest-4x3",
            "fm-w01-mkt-stall-b": "fm-market2-harvest-4x3",
            "fm-w01-mkt-stall-c": "fm-market2-cheese-bakery-4x3",
            "fm-w03-hrb-stall": "fm-market2-market-5x5",
        },
    },
    {
        "world": "desert_east",
        "kit_dir": "de_bazaar2",
        "kit_prefix": "de-bazaar2",
        "out_prefix": "de-bazaar2",
        "short": "de",
        "stem": "desertEast",
        "png": "public/assets/desert-east/desert-east-chipset.png",
        "palette": "harness/object-gen-v2/chipsets/desert_east/palette.json",
        "themes": ["사막·동양", "실크로드 바자르", "오아시스 시장"],
        "base_tags": ["desert", "bazaar", "souk", "silkroad", "stall"],
        "parts": _parts_for(
            "de-bazaar2", "de-bazaar2", "사막 바자르 매대",
            [
                ("spices", "오색 향신료·저울", ["spices", "herbs"]),
                ("carpets", "페르시아 양탄자·직물", ["carpets", "rugs"]),
                ("lanterns", "황동 램프·색유리 등불", ["lanterns", "brass"]),
                ("tea", "구리 찻주전자·다과", ["tea", "chai"]),
            ],
            "seat-rugs", "페르시아 양탄자·쿠션 다과 좌석", ["rugs", "cushion"],
            ["desert", "bazaar", "souk", "stall"],
        ),
        "compounds": _compounds_for("de-bazaar2", "seat-rugs", [
            {
                "slug": "spices-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "사막 2-Layer 오색 향신료 바자르 노점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 사막 바자르 향신료·과일 매대",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("spices", 1)], "tags": ["spices", "food"],
            },
            {
                "slug": "lanterns-3x3", "w": 3, "h": 3, "tier": "small",
                "name": "사막 2-Layer 황동 램프·색유리 등불 세공점(3×3)",
                "desc": "building-gen-v2 조립형 3×3 모자이크 색유리 램프 바자르 노점",
                "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
                "overlays": [("lanterns", 1)], "tags": ["lanterns", "craft"],
            },
            {
                "slug": "carpets-lanterns-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "사막 2-Layer 양탄자·황동 램프 실크로드 수크(4×3)",
                "desc": "building-gen-v2 조립형 4×3 페르시아 양탄자·황동 등불 연립 매대",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("carpets", 1), ("lanterns", 2)], "tags": ["carpets", "lanterns"],
            },
            {
                "slug": "spices-tea-4x3", "w": 4, "h": 3, "tier": "small",
                "name": "사막 2-Layer 향신료·동방 찻집 바자르(4×3)",
                "desc": "building-gen-v2 조립형 4×3 오색 향신료·구리 주전자 찻집 연립 노점",
                "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
                "overlays": [("spices", 1), ("tea", 2)], "tags": ["spices", "tea"],
            },
            {
                "slug": "souk-5x5", "w": 5, "h": 5, "tier": "medium",
                "name": "사막 2-Layer 그랜드 바자르·양탄자 찻자리 중정(5×5)",
                "desc": "building-gen-v2 조립형 5×5 사막 3연립 바자르와 페르시아 양탄자 다과석",
                "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
                "overlays": [("spices", 1), ("carpets", 2), ("tea", 3)],
                "seat_pos": (2, 3), "tags": ["courtyard", "grand-bazaar"],
            },
        ]),
        "retire": {
            "de-ogv2-brass-lamp-lantern-stall": "de-bazaar2-lanterns-3x3",
            "de-ogv2-magic-carpet-merchant-stall": "de-bazaar2-carpets-lanterns-4x3",
            "de-w01-bzr-frt": "de-bazaar2-spices-3x3",
            "de-w01-bzr-spc": "de-bazaar2-spices-3x3",
            "de-w01-bzr-tea": "de-bazaar2-spices-tea-4x3",
            "de-w01-crf-gls": "de-bazaar2-lanterns-3x3",
            "de-w01-crf-lmp": "de-bazaar2-lanterns-3x3",
            "de-w01-fod-bak": "de-bazaar2-spices-tea-4x3",
            "de-w01-fod-jce": "de-bazaar2-spices-tea-4x3",
            "de-w01-fod-keb": "de-bazaar2-spices-3x3",
            "de-w01-rug-stl": "de-bazaar2-carpets-lanterns-4x3",
            "de-w01-shp-bks": "de-bazaar2-carpets-lanterns-4x3",
            "de-w01-shp-inc": "de-bazaar2-spices-3x3",
            "de-w01-shp-prf": "de-bazaar2-souk-5x5",
        },
    },
]


def _part_path(cfg: dict[str, Any], pid: str) -> Path:
    for p in cfg["parts"]:
        if p["id"] == pid:
            return STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]
    raise KeyError(f"Unknown part id {pid} in {cfg['world']}")


def assemble_all() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for cfg in WORLD_CONFIGS:
        pal = load_palette(ROOT / cfg["palette"])
        # 1. Verify all 11 parts
        for p in cfg["parts"]:
            fp = STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]
            rep = verify_part_image(fp, pal)
            assert rep.ok, f"[{cfg['world']}] Part {p['id']} failed verify_part_image: {rep.errors}"

        # 2. Assemble all 5 2-Layer compounds purely from parts
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / cfg["world"]
        flats: list[tuple[str, Image.Image]] = []
        for c in cfg["compounds"]:
            w, h = c["w"] * T, c["h"] * T
            lo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            up = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            for pid, gx, gy in c["lower_ops"]:
                lo.alpha_composite(Image.open(_part_path(cfg, pid)).convert("RGBA"), (gx * T, gy * T))
            for pid, gx, gy in c["upper_ops"]:
                up.alpha_composite(Image.open(_part_path(cfg, pid)).convert("RGBA"), (gx * T, gy * T))
            fl = lo.copy()
            fl.alpha_composite(up, (0, 0))
            assert np.array_equal(np.asarray(Image.alpha_composite(lo, up)), np.asarray(fl)), f"{c['id']}: pixelDiff != 0"

            cdir = adir / c["slug"]
            cdir.mkdir(parents=True, exist_ok=True)
            lo.save(cdir / "lower.png")
            up.save(cdir / "upper.png")
            fl.save(cdir / "flat.png")

            rep = verify_part_image(cdir / "flat.png", pal)
            assert rep.ok, f"[{cfg['world']}] Compound {c['id']} failed verify_part_image: {rep.errors}"
            flats.append((c["slug"], fl))

        # 3. Render 4x preview sheet per world
        W1, H1 = 280, 156
        bg = Image.new("RGBA", (W1, H1), (36, 38, 48, 255))
        x_cur = 10
        for slug, fl in flats[:4]:
            bg.alpha_composite(fl, (x_cur, 12))
            x_cur += fl.width + 10
        # 5x5 courtyard on row 2
        bg.alpha_composite(flats[4][1], (10, 68))
        bg4 = bg.resize((W1 * 4, H1 * 4), Image.NEAREST)
        bg4.save(PREVIEW_DIR / f"{cfg['world']}_stalls_4x.png")
        print(f"ASSEMBLED {cfg['world']:15s}: 11 parts + 5 compounds PASS (pv=0, av=0, blk=0) -> {PREVIEW_DIR / (cfg['world'] + '_stalls_4x.png')}")


def write_manifest() -> None:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(p: Path, world: str, label: str) -> None:
        im = Image.open(p).convert("RGBA")
        if not im.getbbox():
            return
        sha = OG.pixel_sha256(im)
        if sha in seen:
            return
        seen.add(sha)
        items.append({
            "png": str(p.relative_to(ROOT)),
            "kind": "structure",
            "id": label,
            "label": f"{world}/{label}",
            "chipset": world,
        })

    for cfg in WORLD_CONFIGS:
        for p in cfg["parts"]:
            add(STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"], cfg["world"], p["id"])
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / cfg["world"]
        for c in cfg["compounds"]:
            for fn in ("lower.png", "upper.png", "flat.png"):
                add(adir / c["slug"] / fn, cfg["world"], f"{c['id']}:{fn}")

    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Wave 2B 5-world 2-layer modular stalls: 44 unique parts + 25 compiled compounds).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote Wave 2B waiver manifest ({len(items)} unique non-empty PNGs) -> {MANIFEST_PATH}")


def bake_all() -> None:
    # 1. Pre-check object-gate for EVERY non-empty image across all 5 worlds
    blocked: list[tuple[str, str]] = []
    for cfg in WORLD_CONFIGS:
        check_paths: list[tuple[str, Path]] = [
            (p["id"], STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]) for p in cfg["parts"]
        ]
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / cfg["world"]
        for c in cfg["compounds"]:
            for fn in ("lower.png", "upper.png", "flat.png"):
                fp = adir / c["slug"] / fn
                if Image.open(fp).convert("RGBA").getbbox():
                    check_paths.append((f"{c['id']}:{fn}", fp))
        for lbl, fp in check_paths:
            why = OG.refusal(str(fp), kind="structure", context="bundle")
            if why is not None:
                blocked.append((f"{cfg['world']}/{lbl}", why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n"
            + "\n".join(f"  {a}: {b}" for a, b in blocked[:15])
        )

    # 2. Bake each world strictly append-only
    for cfg in WORLD_CONFIGS:
        world = cfg["world"]
        png_path = ROOT / cfg["png"]
        ts_path = ROOT / "src" / "assets" / f"{cfg['stem']}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{cfg['stem']}Sheet.json"
        pins_path = STALLS_DIR / f"{world}-pins.json"

        sheet0 = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])
        before_arr = np.asarray(sheet0)

        prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
        own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
        count = max([count0] + [t + 1 for t in own_cells.values()])

        mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}

        def alloc_dedup(
            cell_im: Image.Image,
            is_pass: bool,
            layer_str: str,
            meta: dict[str, Any],
            unique_door_key: str | None = None,
        ) -> int:
            nonlocal count
            csha = hashlib.sha256(np.asarray(cell_im).tobytes()).hexdigest()[:24]
            if unique_door_key:
                key = f"{cfg['short']}:w2b:door:{unique_door_key}:{csha}"
            else:
                key = f"{cfg['short']}:w2b:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
            if key in own_cells:
                tid = own_cells[key]
                if tid not in mine:
                    mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
                return tid
            tid = count
            own_cells[key] = tid
            count += 1
            mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
            return tid

        themes_ko = cfg["themes"]
        new_kits: list[dict[str, Any]] = []

        # Bake 11 individual modular parts
        for p in cfg["parts"]:
            im = Image.open(STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]).convert("RGBA")
            w, h = im.width // T, im.height // T
            layer_str = p["layer"]
            is_pass = not bool(p["solid"])
            tags = list(dict.fromkeys([
                cfg["short"], "building-gen", "building-gen-v2", "layered-2l", "modular-part",
                "building", p["role"], *p["tags"],
            ]))
            rows = []
            for ry in range(h):
                lo_r, up_r = [-1] * w, [-1] * w
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    if not cell.getbbox():
                        continue
                    cell_full_opaque = bool((np.asarray(cell)[:, :, 3] == 255).all())
                    eff_layer = "upper" if (layer_str == "lower" and not cell_full_opaque) else layer_str
                    meta: dict[str, Any] = {
                        "label": f"{p['name']} ({rx + 1},{ry + 1})",
                        "description": f"building-gen-v2 2-Layer 모듈 파츠({eff_layer}) (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": eff_layer,
                        "tags": [*tags, p["name"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    if eff_layer == "upper":
                        meta["layerBacking"] = "none"
                    tid = alloc_dedup(cell, is_pass, eff_layer, meta)
                    if eff_layer == "lower":
                        lo_r[rx] = tid
                    else:
                        up_r[rx] = tid
                rows.append({"tiles": lo_r, "upperTiles": up_r})
            new_kits.append({
                "id": p["id"],
                "kind": "section",
                "name": p["name"],
                "width": w,
                "height": h,
                "tileSize": T,
                "rows": rows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"building-gen-v2 2-Layer 조립식 파츠({layer_str}): {p['name']} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                    "placementRules": "lower 노점 지붕·베이 파츠 위에 upper 투명 업종 오버레이를 겹쳐 2-Layer 노점을 조립한다.",
                    "tags": tags,
                    "role": "building",
                    "repeatability": "fixed",
                    "layerHome": layer_str,
                    "themes": themes_ko,
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": h - 1},
                },
            })

        # Bake 5 compiled 2-Layer modular compounds
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / world
        for c in cfg["compounds"]:
            lo_im = Image.open(adir / c["slug"] / "lower.png").convert("RGBA")
            up_im = Image.open(adir / c["slug"] / "upper.png").convert("RGBA")
            fl_im = Image.open(adir / c["slug"] / "flat.png").convert("RGBA")
            assert np.array_equal(np.asarray(Image.alpha_composite(lo_im, up_im)), np.asarray(fl_im)), f"{c['id']}: pixelDiff != 0"
            w, h = c["w"], c["h"]
            door = c["door"]
            tags = list(dict.fromkeys([
                cfg["short"], "building-gen", "building-gen-v2", "layered-2l", "modular-compound",
                "building", *cfg["base_tags"], *c["extra_tags"], f"tier:{c['tier']}", c["tier"],
            ]))
            rows = []
            for ry in range(h):
                lo_r, up_r = [-1] * w, [-1] * w
                for rx in range(w):
                    lc = lo_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    uc = up_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    is_door = bool(door["dx"] <= rx < door["dx"] + door["w"] and door["dy"] <= ry < door["dy"] + door["h"])
                    lhas = bool(lc.getbbox())
                    uhas = bool(uc.getbbox())
                    l_opaque = lhas and bool((np.asarray(lc)[:, :, 3] == 255).all())
                    if lhas and l_opaque:
                        meta_l: dict[str, Any] = {
                            "label": f"{c['name']} 하층({rx + 1},{ry + 1})",
                            "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                            "role": "building",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": [*tags, c["name"]],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        lo_r[rx] = alloc_dedup(lc, False, "lower", meta_l, unique_door_key=f"{c['id']}:L:{rx},{ry}" if is_door else None)
                        if uhas:
                            meta_u: dict[str, Any] = {
                                "label": f"{c['name']} 상층({rx + 1},{ry + 1})",
                                "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                                "role": "building",
                                "passage": "passable",
                                "defaultLayer": "upper",
                                "layerBacking": "none",
                                "tags": [*tags, c["name"]],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                            }
                            up_r[rx] = alloc_dedup(uc, True, "upper", meta_u)
                    elif lhas or uhas:
                        merged = Image.alpha_composite(lc, uc) if (lhas and uhas) else (lc if lhas else uc)
                        is_top_overhang = (ry == 0 and not is_door)
                        meta_e: dict[str, Any] = {
                            "label": f"{c['name']} 외곽({rx + 1},{ry + 1})",
                            "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                            "role": "building",
                            "passage": "passable" if is_top_overhang else "solid",
                            "defaultLayer": "upper",
                            "layerBacking": "none",
                            "tags": [*tags, c["name"]],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        up_r[rx] = alloc_dedup(
                            merged, is_top_overhang, "upper", meta_e,
                            unique_door_key=f"{c['id']}:U:{rx},{ry}" if is_door else None,
                        )
                rows.append({"tiles": lo_r, "upperTiles": up_r})
            new_kits.append({
                "id": c["id"],
                "kind": "section",
                "name": c["name"],
                "width": w,
                "height": h,
                "tileSize": T,
                "rows": rows,
                "parts": [{"id": "door", "kind": "entrance", **door, "note": "출입구"}],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{c['desc']} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                    "placementRules": "building-gen-v2 진정한 2-Layer 조립식 노점이다. 남향 카운터 앞 보행 도로와 광장 좌석을 연결한다.",
                    "tags": tags,
                    "role": "building",
                    "repeatability": "fixed",
                    "layerHome": "perCell",
                    "themes": themes_ko,
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": 0, "dy": h - 1},
                },
            })

        need_rows = math.ceil(count / cols)
        need_h = need_rows * T
        assert need_h <= 16384, f"[{world}] Sheet height {need_h} exceeds 16384px WebGL2 limit!"
        out_sheet = Image.new("RGBA", (cols * T, max(sheet0.height, need_h)), (0, 0, 0, 0))
        out_sheet.paste(sheet0, (0, 0))

        for tid, (cell_im, _p, _pr, _m) in mine.items():
            tx, ty = (tid % cols) * T, (tid // cols) * T
            out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (tx, ty))
            out_sheet.paste(cell_im, (tx, ty), cell_im)

        after_arr = np.asarray(out_sheet)
        changed_prior = 0
        for tid in range(count0):
            if tid in mine:
                continue
            tx, ty = (tid % cols) * T, (tid // cols) * T
            if not np.array_equal(before_arr[ty : ty + T, tx : tx + T], after_arr[ty : ty + T, tx : tx + T]):
                changed_prior += 1
        assert changed_prior == 0, f"[{world}] prior_tiles_changed={changed_prior} != 0!"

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

        new_ids = {k["id"] for k in new_kits}
        ts["structureKits"] = [k for k in ts["structureKits"] if k["id"] not in new_ids] + new_kits
        ts["count"] = count
        if ts.get("libraryEnd") is not None:
            ts["libraryEnd"] = count

        sh = json.loads(sh_path.read_text(encoding="utf-8"))
        sh["count"] = count
        sh["rows"] = need_rows

        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        pins_path.write_text(
            json.dumps({"version": 1, "waiverBatch": WAIVER_BATCH_ID, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"BAKED {world:15s}: kits=+{len(new_kits)} (11 parts + 5 compounds) | "
            f"tiles {count0}->{count} (+{count - count0}) | prior_tiles_changed={changed_prior} | sheet={out_sheet.size}"
        )


def retire_monolithic() -> None:
    rpath = ROOT / "src" / "assets" / "retiredObjects.json"
    data = json.loads(rpath.read_text(encoding="utf-8"))
    objs = data["objects"]
    added = 0
    for cfg in WORLD_CONFIGS:
        w = cfg["world"]
        wmap = objs.setdefault(w, {})
        for old_id, rep_id in cfg["retire"].items():
            if old_id in wmap:
                continue
            wmap[old_id] = {
                "reason": f"Wave 2B 2-Layer 모듈러 노점 전환(기존 통짜 노점 퇴역) → {rep_id} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID}, 2026-12-14)",
                "replacedBy": rep_id,
            }
            added += 1
    rpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Retired {added} monolithic stalls across 5 worlds -> {rpath}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "assemble"
    if cmd == "assemble":
        assemble_all()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake_all()
    elif cmd == "retire":
        retire_monolithic()
    else:
        raise SystemExit(f"Unknown command: {cmd}")
