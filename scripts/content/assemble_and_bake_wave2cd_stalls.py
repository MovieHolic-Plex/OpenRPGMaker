#!/usr/bin/env python3
"""Wave 2C + 2D: Assemble, Owner-Waive, Bake & Retire 2-Layer Modular Stalls across ALL 16 Remaining Worlds.

16 newly authored 2-Layer modular stall kits (176 1x parts) compiled into 17 world installations
(272 kits = 187 modular parts + 85 compiled 2-Layer compounds) across all 16 remaining worlds:
  Wave 2C (7 high-volume worlds, 8 kits):
    1. jp_city         (`jp_yatai2`  -> `jp-yatai2-*`,  palette `fable-city.json`)
    2. jp_city         (`jp_shrine2` -> `jp-shrine2-*`, palette `sengoku-edo.json`)
    3. modern_city     (`mc_kiosk2`  -> `mc-kiosk2-*`,  palette `fable-city.json`)
    4. steampunk_city  (`sp_stall2`  -> `sp-stall2-*`,  palette `fable-city.json`)
    5. murim_wuxia     (`mu_stall2`  -> `mu-stall2-*`,  palette `murim-wuxia.json`)
    6. sky_island      (`si_stall2`  -> `si-stall2-*`,  palette `sky-island.json`)
    7. snow_north      (`sn_stall2`  -> `sn-stall2-*`,  palette `snow-north.json`)
    8. wasteland_ruins (`wl_stall2`  -> `wl-stall2-*`,  palette `wasteland-ruins.json`)
  Wave 2D (9 remaining worlds, 8 dedicated kits + 1 campus kiosk installation):
    9. pirate_isles    (`pi_stall2`  -> `pi-stall2-*`,  palette `pirate-isles.json`)
   10. joseon_baram    (`jb_stall2`  -> `jb-stall2-*`,  palette `sengoku-edo.json`)
   11. sf_station      (`sf_stall2`  -> `sf-stall2-*`,  palette `hunter-gate.json`)
   12. occult_zombie   (`oz_stall2`  -> `oz-stall2-*`,  palette `occult-zombie.json`)
   13. gothic_manor    (`gm_stall2`  -> `gm-stall2-*`,  palette `gothic-manor.json`)
   14. prehistoric     (`pr_stall2`  -> `pr-stall2-*`,  palette `prehistoric.json`)
   15. wizarding_world (`wz_stall2`  -> `wz-stall2-*`,  palette `fable-city.json`)
   16. wild_frontier   (`wf_stall2`  -> `wf-stall2-*`,  palette `farm-valley.json`)
   17. modern_campus   (`mc_kiosk2`  -> `ca-kiosk2-*`,  palette `fable-city.json`)

Usage:
  python3 scripts/content/assemble_and_bake_wave2cd_stalls.py assemble
  python3 scripts/content/assemble_and_bake_wave2cd_stalls.py manifest
  python3 scripts/content/assemble_and_bake_wave2cd_stalls.py bake
  python3 scripts/content/assemble_and_bake_wave2cd_stalls.py retire
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

import object_gate as OG  # noqa: E402
from building_gen.palette import load_palette, verify_part_image  # noqa: E402

T = 16
STALLS_DIR = ROOT / "tiledata" / "modular-stalls"
MANIFEST_PATH = STALLS_DIR / "wave2cd-waiver-manifest.json"
PREVIEW_DIR = ROOT / ".cache" / "wave2cd-modular-stalls"
WAIVER_BATCH_ID = "owner-wave2cd-stalls-2026-12-14"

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


def _std5(
    out_prefix: str,
    seat_slug: str,
    world_ko: str,
    ov1: tuple[str, str],
    ov2: tuple[str, str],
    ov3: tuple[str, str],
    ov4: tuple[str, str],
    plaza_name: str,
) -> list[dict[str, Any]]:
    """Standard 5 compounds: two 3x3 single-bay, two 4x3 double-bay, one 5x5 courtyard plaza."""
    return _compounds_for(out_prefix, seat_slug, [
        {
            "slug": f"{ov1[0]}-3x3", "w": 3, "h": 3, "tier": "small",
            "name": f"{world_ko} 2-Layer {ov1[1]} 노점(3×3)",
            "desc": f"building-gen-v2 조립형 3×3 {world_ko} {ov1[1]} 노점",
            "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
            "overlays": [(ov1[0], 1)], "tags": [ov1[0]],
        },
        {
            "slug": f"{ov2[0]}-3x3", "w": 3, "h": 3, "tier": "small",
            "name": f"{world_ko} 2-Layer {ov2[1]} 노점(3×3)",
            "desc": f"building-gen-v2 조립형 3×3 {world_ko} {ov2[1]} 노점",
            "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
            "overlays": [(ov2[0], 1)], "tags": [ov2[0]],
        },
        {
            "slug": f"{ov1[0]}-{ov2[0]}-4x3", "w": 4, "h": 3, "tier": "small",
            "name": f"{world_ko} 2-Layer {ov1[1]}·{ov2[1]} 더블 노점(4×3)",
            "desc": f"building-gen-v2 조립형 4×3 {world_ko} {ov1[1]}·{ov2[1]} 연립 노점",
            "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
            "overlays": [(ov1[0], 1), (ov2[0], 2)], "tags": [ov1[0], ov2[0]],
        },
        {
            "slug": f"{ov3[0]}-{ov4[0]}-4x3", "w": 4, "h": 3, "tier": "small",
            "name": f"{world_ko} 2-Layer {ov3[1]}·{ov4[1]} 더블 노점(4×3)",
            "desc": f"building-gen-v2 조립형 4×3 {world_ko} {ov3[1]}·{ov4[1]} 연립 노점",
            "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
            "overlays": [(ov3[0], 1), (ov4[0], 2)], "tags": [ov3[0], ov4[0]],
        },
        {
            "slug": "plaza-5x5", "w": 5, "h": 5, "tier": "medium",
            "name": f"{world_ko} 2-Layer {plaza_name}(5×5)",
            "desc": f"building-gen-v2 조립형 5×5 {world_ko} 3연립 노점과 야외 쉼터 광장",
            "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
            "overlays": [(ov1[0], 1), (ov2[0], 2), (ov3[0], 3)],
            "seat_pos": (2, 3), "tags": ["courtyard", "plaza"],
        },
    ])


WORLD_CONFIGS: list[dict[str, Any]] = [
    # 1. jp_city — Festival Yatai & Mujin Stand
    {
        "world": "jp_city",
        "kit_dir": "jp_yatai2",
        "kit_prefix": "jp-yatai2",
        "out_prefix": "jp-yatai2",
        "short": "jp",
        "stem": "jpCity",
        "png": "public/assets/jp-city/jp-city-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["일본 도시", "여름 축제", "야타이", "상점가"],
        "base_tags": ["jp", "japanese", "festival", "yatai", "stall"],
        "parts": _parts_for(
            "jp-yatai2", "jp-yatai2", "일본 축제 야타이",
            [
                ("takoyaki", "타코야키 철판·문어 노렌", ["takoyaki", "food"]),
                ("kakigori", "카키고리 빙수·시럽", ["kakigori", "dessert"]),
                ("mujin", "시골 무인 야채판매대", ["mujin", "produce"]),
                ("ramen", "라멘 솥·붉은 초칭 등불", ["ramen", "noodle"]),
            ],
            "seat-bench", "홍천 축제 평상·맥주박스 테이블", ["bench", "festival"],
            ["jp", "japanese", "festival", "yatai", "stall"],
        ),
        "compounds": _std5(
            "jp-yatai2", "seat-bench", "일본 야타이",
            ("takoyaki", "타코야키"), ("kakigori", "빙수"),
            ("mujin", "무인 직판"), ("ramen", "라멘"),
            "여름 축제 야타이·평상 광장",
        ),
        "retire": {
            "jp-ogv2-st-yatai-tako": "jp-yatai2-takoyaki-3x3",
            "jp-ogv2-rg-yatai": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j01-mujin-stand-wood": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-tin": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-empty": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-flowers": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-eggs": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-melon": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-bamboo": "jp-yatai2-mujin-ramen-4x3",
            "jp-j01-mujin-stand-abandoned": "jp-yatai2-mujin-ramen-4x3",
            "jp-j04-yatai-takoyaki": "jp-yatai2-takoyaki-3x3",
            "jp-j04-yatai-yakisoba": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-yatai-kakigori": "jp-yatai2-kakigori-3x3",
            "jp-j04-yatai-ringoame": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-yatai-watagashi": "jp-yatai2-kakigori-3x3",
            "jp-j04-yatai-okonomi": "jp-yatai2-takoyaki-3x3",
            "jp-j04-yatai-ikayaki": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-yatai-taiyaki": "jp-yatai2-takoyaki-3x3",
            "jp-j04-yatai-ramune-ice": "jp-yatai2-kakigori-3x3",
            "jp-j04-yatai-yakitori": "jp-yatai2-mujin-ramen-4x3",
            "jp-j04-yatai-kingyo": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-yoyo": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-shateki": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-omen": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-wanage": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-superball": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-kuji": "jp-yatai2-plaza-5x5",
            "jp-j04-yatai-katanuki": "jp-yatai2-takoyaki-3x3",
            "jp-j04-yatai-closed-day": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-yatai-empty-frame": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-yokai-yatai-eerie": "jp-yatai2-mujin-ramen-4x3",
            "jp-j04-abandoned-yatai": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j04-ghost-booth-tent": "jp-yatai2-plaza-5x5",
            "jp-j05-fish-market-stall": "jp-yatai2-mujin-ramen-4x3",
            "jp-j08-school-kiosk-bread": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j09-fest-crepe-booth": "jp-yatai2-kakigori-3x3",
            "jp-j15-plat-kiosk-news": "jp-yatai2-mujin-ramen-4x3",
            "jp-j04-coin-booth-fest": "jp-yatai2-plaza-5x5",
            "jp-j04-furin-rack-wood": "jp-yatai2-kakigori-3x3",
            "jp-j04-lostchild-booth": "jp-yatai2-plaza-5x5",
            "jp-j06-onsen-manju-steam": "jp-yatai2-takoyaki-3x3",
            "jp-j10-akiba-kebab-cart": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j10-idol-goods-booth": "jp-yatai2-plaza-5x5",
            "jp-j12-florist-bucket-st": "jp-yatai2-mujin-ramen-4x3",
            "jp-j12-shoestore-display": "jp-yatai2-takoyaki-kakigori-4x3",
            "jp-j12-yaoya-melon-box": "jp-yatai2-mujin-ramen-4x3",
            "jp-j12-yaoya-veg-stand": "jp-yatai2-mujin-ramen-4x3",
            "jp-j13-hakata-ramen-yti": "jp-yatai2-mujin-ramen-4x3",
            "jp-j13-taiyaki-iron-st": "jp-yatai2-takoyaki-3x3",
        },
    },
    # 2. jp_city — Shinto Shrine Juyosho / Omamori / Hamaya Booth
    {
        "world": "jp_city",
        "kit_dir": "jp_shrine2",
        "kit_prefix": "jp-shrine2",
        "out_prefix": "jp-shrine2",
        "short": "jps",
        "stem": "jpCity",
        "png": "public/assets/jp-city/jp-city-chipset.png",
        "palette": "harness/building-gen/palettes/sengoku-edo.json",
        "themes": ["일본 신사", "수여소", "오마모리", "오미쿠지"],
        "base_tags": ["jp", "shrine", "juyosho", "booth", "stall"],
        "parts": _parts_for(
            "jp-shrine2", "jp-shrine2", "일본 신사 수여소",
            [
                ("omamori", "오마모리 부적 진열", ["omamori", "talisman"]),
                ("hamaya", "하마야 파마시·쿠마데", ["hamaya", "kumade"]),
                ("omikuji", "오미쿠지 제비뽑기함", ["omikuji", "fortune"]),
                ("ema", "에마 소원패·먹물 붓", ["ema", "plaque"]),
            ],
            "seat-teabench", "신사 주홍 쉼터 평상·석등", ["teabench", "lantern"],
            ["jp", "shrine", "juyosho", "booth", "stall"],
        ),
        "compounds": _std5(
            "jp-shrine2", "seat-teabench", "일본 신사 수여소",
            ("omamori", "오마모리 부적"), ("omikuji", "오미쿠지"),
            ("hamaya", "하마야"), ("ema", "에마 소원패"),
            "신사 수여소·주홍 쉼터 경내",
        ),
        "retire": {
            "jp-j03-omikuji-booth": "jp-shrine2-omikuji-3x3",
            "jp-j03-juyosho-booth": "jp-shrine2-omamori-omikuji-4x3",
            "jp-j03-hamaya-kumade-st": "jp-shrine2-hamaya-ema-4x3",
        },
    },
    # 3. modern_city — Urban Street Kiosk / Newsstand / Park Booth
    {
        "world": "modern_city",
        "kit_dir": "mc_kiosk2",
        "kit_prefix": "mc-kiosk2",
        "out_prefix": "mc-kiosk2",
        "short": "mck",
        "stem": "modernCity",
        "png": "public/assets/modern-city/modern-city-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["현대 도시", "가로판매대", "키오스크", "공원 매점"],
        "base_tags": ["modern", "kiosk", "newsstand", "booth", "stall"],
        "parts": _parts_for(
            "mc-kiosk2", "mc-kiosk2", "현대 가로판매대",
            [
                ("news", "신문·잡지·교통카드 가판", ["newsstand", "magazine"]),
                ("coffee", "테이크아웃 커피·메뉴판", ["coffee", "cafe"]),
                ("flowers", "길거리 생화 꽃가판", ["flowers", "florist"]),
                ("snacks", "온장 간식·음료 매점", ["snacks", "drinks"]),
            ],
            "seat-cafe", "노천 비스트로 테이블·화분", ["cafe", "table"],
            ["modern", "kiosk", "newsstand", "booth", "stall"],
        ),
        "compounds": _std5(
            "mc-kiosk2", "seat-cafe", "현대 가로판매대",
            ("news", "신문·잡지"), ("coffee", "테이크아웃 커피"),
            ("flowers", "플라워"), ("snacks", "스낵·음료 매점"),
            "도심 키오스크·노천 카페 쉼터",
        ),
        "retire": {
            "mc-prop-kr-oiljang-tent-a": "mc-kiosk2-flowers-snacks-4x3",
            "mc-prop-kr-oiljang-tent-b": "mc-kiosk2-flowers-snacks-4x3",
            "mc-ogv2-prop-stall-a": "mc-kiosk2-news-3x3",
            "mc-ogv2-prop-stall-b": "mc-kiosk2-coffee-3x3",
            "mc-ogv2-prop-stall-c": "mc-kiosk2-flowers-snacks-4x3",
            "mc-ogv2-prop-kiosk-a": "mc-kiosk2-news-3x3",
            "mc-ogv2-prop-kiosk-b": "mc-kiosk2-coffee-3x3",
            "mc-ogv2-prop-kiosk-c": "mc-kiosk2-news-coffee-4x3",
            "mc-ogv2-prop-newsstand-a": "mc-kiosk2-news-3x3",
            "mc-ogv2-prop-newsstand-b": "mc-kiosk2-news-3x3",
            "mc-ogv2-prop-newsstand-c": "mc-kiosk2-news-coffee-4x3",
            "mc-reg-jp-kiosk": "mc-kiosk2-news-coffee-4x3",
            "mc-reg-kr-kiosk": "mc-kiosk2-news-3x3",
            "mc-reg-cn-kiosk": "mc-kiosk2-flowers-snacks-4x3",
            "mc-reg-us-kiosk": "mc-kiosk2-coffee-3x3",
            "mc-reg-eu-kiosk": "mc-kiosk2-flowers-snacks-4x3",
            "mc-reg-sea-kiosk": "mc-kiosk2-flowers-snacks-4x3",
            "mc-reg-kp-kiosk": "mc-kiosk2-news-3x3",
            "mc-reg-af-kiosk": "mc-kiosk2-flowers-snacks-4x3",
            "mc-reg-latam-kiosk": "mc-kiosk2-coffee-3x3",
            "mc-reg-global-kiosk": "mc-kiosk2-plaza-5x5",
            "mo2k-c06-shaved-ice-stall": "mc-kiosk2-coffee-3x3",
            "mo2k-c12-subway-info-booth": "mc-kiosk2-news-3x3",
            "mo2k-c12-subway-kiosk-st": "mc-kiosk2-news-coffee-4x3",
            "mo2k-c12-rail-kiosk-ktx": "mc-kiosk2-news-coffee-4x3",
            "mo2k-c13-street-newsstand": "mc-kiosk2-news-3x3",
            "mo2k-c14-bike-rental-booth": "mc-kiosk2-plaza-5x5",
            "mo2k-c14-ringtoss-booth": "mc-kiosk2-plaza-5x5",
            "mo2k-c14-souvenir-cart-pk": "mc-kiosk2-flowers-snacks-4x3",
            "mo2k-c14-ticket-booth-pk": "mc-kiosk2-news-3x3",
            "mo2k-c15-merch-booth-live": "mc-kiosk2-plaza-5x5",
            "mo2k-c20-sakura-picnic-st": "mc-kiosk2-flowers-snacks-4x3",
            "mo2k-c20-souvenir-magnet": "mc-kiosk2-news-coffee-4x3",
            "mo2k-c20-xmas-market-hut": "mc-kiosk2-plaza-5x5",
            "mc-prop-cond-market-stall": "mc-kiosk2-flowers-snacks-4x3",
        },
    },
    # 4. steampunk_city — Victorian Brass & Iron Market Kiosk
    {
        "world": "steampunk_city",
        "kit_dir": "sp_stall2",
        "kit_prefix": "sp-stall2",
        "out_prefix": "sp-stall2",
        "short": "sp",
        "stem": "steampunkCity",
        "png": "public/assets/steampunk-city/steampunk-city-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["스팀펑크", "빅토리아 시장", "황동 가판대"],
        "base_tags": ["steampunk", "victorian", "brass", "kiosk", "stall"],
        "parts": _parts_for(
            "sp-stall2", "sp-stall2", "스팀펑크 황동 가판대",
            [
                ("clockwork", "태엽 톱니·회중시계", ["clockwork", "gear"]),
                ("newsboy", "빅토리아 가제트 신문가판", ["newsboy", "newsstand"]),
                ("elixir", "에테르 영약·유리병 약방", ["elixir", "alchemy"]),
                ("tea", "구리 사모바르 홍차·파이", ["tea", "samovar"]),
            ],
            "seat-iron", "주철 가로 벤치·황동 가스등", ["bench", "gaslamp"],
            ["steampunk", "victorian", "brass", "kiosk", "stall"],
        ),
        "compounds": _std5(
            "sp-stall2", "seat-iron", "스팀펑크 황동",
            ("clockwork", "태엽·시계"), ("newsboy", "신문 가판"),
            ("elixir", "영약 약방"), ("tea", "사모바르 홍차"),
            "빅토리아 마켓·주철 가스등 쉼터",
        ),
        "retire": {
            "sp-ogv2-newsboy-kiosk-brass": "sp-stall2-newsboy-3x3",
            "sp-v2-prop-newsstand-kiosk": "sp-stall2-newsboy-3x3",
            "sp-v2-prop-market-gear-stall": "sp-stall2-clockwork-3x3",
            "sp-v2-prop-market-roast-stall": "sp-stall2-elixir-tea-4x3",
            "sp-ogv2-v3-stall-flower-pavilion": "sp-stall2-plaza-5x5",
            "sp-ogv2-v3-stall-pie-samovar": "sp-stall2-elixir-tea-4x3",
            "sp-ogv2-v3-stall-antiquarian-books": "sp-stall2-clockwork-newsboy-4x3",
            "sp-ogv2-stall-fish": "sp-stall2-clockwork-newsboy-4x3",
            "sp-ogv2-stall-fruit": "sp-stall2-elixir-tea-4x3",
            "sp-w01-cty-ksk": "sp-stall2-newsboy-3x3",
        },
    },
    # 5. murim_wuxia — Jianghu Street Market & Teahouse Stall
    {
        "world": "murim_wuxia",
        "kit_dir": "mu_stall2",
        "kit_prefix": "mu-stall2",
        "out_prefix": "mu-stall2",
        "short": "mu",
        "stem": "murimWuxia",
        "png": "public/assets/murim-wuxia/murim-wuxia-chipset.png",
        "palette": "harness/building-gen/palettes/murim-wuxia.json",
        "themes": ["무림", "강호 장터", "만두 노점", "찻집 차막"],
        "base_tags": ["murim", "wuxia", "jianghu", "market", "stall"],
        "parts": _parts_for(
            "mu-stall2", "mu-stall2", "무림 강호 노점",
            [
                ("baozi", "대나무 찜통 만두·국수", ["baozi", "food"]),
                ("tea", "자사호 찻주전자·청자 다관", ["tea", "teahouse"]),
                ("herbs", "약초 다발·단약 백자단지", ["herbs", "apothecary"]),
                ("blades", "검보·도검·부적 족자", ["blades", "weapons"]),
            ],
            "seat-tea", "강호 목조 다탁·나무 의자", ["table", "tea"],
            ["murim", "wuxia", "jianghu", "market", "stall"],
        ),
        "compounds": _std5(
            "mu-stall2", "seat-tea", "무림 강호",
            ("baozi", "만두·국수"), ("tea", "길거리 차막"),
            ("herbs", "약재·단약"), ("blades", "병기·부적"),
            "강호 저잣거리·노천 다탁 쉼터",
        ),
        "retire": {
            "mu-prop-baozi-stall": "mu-stall2-baozi-3x3",
            "mu-w12-tea-stall-canopy": "mu-stall2-tea-3x3",
            "mu-w12-diviner-stall": "mu-stall2-herbs-blades-4x3",
            "mu-f18-prop-steamed-bun-noodle-stall": "mu-stall2-baozi-tea-4x3",
            "mu-f18-prop-jade-curio-peddler-stall": "mu-stall2-herbs-blades-4x3",
            "mu-w02-tea-stall": "mu-stall2-baozi-tea-4x3",
            "mu-w02-tea-roast": "mu-stall2-baozi-3x3",
            "mu-w02-mkt-art": "mu-stall2-herbs-blades-4x3",
            "mu-w02-mkt-fruit": "mu-stall2-baozi-3x3",
            "mu-w02-mkt-fan": "mu-stall2-tea-3x3",
            "mu-w02-mkt-mask": "mu-stall2-plaza-5x5",
            "mu-w02-tea-nood": "mu-stall2-baozi-tea-4x3",
        },
    },
    # 6. sky_island — Cloud Harbor Aether Bazaar Stall
    {
        "world": "sky_island",
        "kit_dir": "si_stall2",
        "kit_prefix": "si-stall2",
        "out_prefix": "si-stall2",
        "short": "si",
        "stem": "skyIsland",
        "png": "public/assets/sky-island/sky-island-chipset.png",
        "palette": "harness/building-gen/palettes/sky-island.json",
        "themes": ["천공섬", "부유항 시장", "에테르 수정 노점"],
        "base_tags": ["sky_island", "aether", "harbor", "market", "stall"],
        "parts": _parts_for(
            "si-stall2", "si-stall2", "천공섬 부유항 노점",
            [
                ("crystals", "빛나는 에테르 수정 진열", ["crystals", "aether"]),
                ("compass", "황동 아스트롤라베·항해도", ["compass", "navigation"]),
                ("fruits", "황금 구름멜론·하늘열매", ["fruits", "food"]),
                ("charms", "유리 풍경·깃털 부적", ["charms", "curios"]),
            ],
            "seat-cloud", "백목 천공 벤치·황동 다탁", ["bench", "cloud"],
            ["sky_island", "aether", "harbor", "market", "stall"],
        ),
        "compounds": _std5(
            "si-stall2", "seat-cloud", "천공섬",
            ("crystals", "에테르 수정"), ("compass", "천구 항해구"),
            ("fruits", "하늘 과실"), ("charms", "풍경·부적"),
            "부유항 바자·백목 쉼터 광장",
        ),
        "retire": {
            "si-ogv2-stall": "si-stall2-crystals-3x3",
            "si-f18-prop-crystal-market-stall": "si-stall2-crystals-compass-4x3",
            "si-f18-prop-skyfruit-bakery-stall": "si-stall2-fruits-charms-4x3",
            "si-w01-mkt-blu": "si-stall2-crystals-compass-4x3",
            "si-w01-mkt-gld": "si-stall2-plaza-5x5",
            "si-w01-mkt-frt": "si-stall2-fruits-charms-4x3",
            "si-w01-mkt-bak": "si-stall2-fruits-charms-4x3",
        },
    },
    # 7. snow_north — Nordic Timber & Fur Trading Post Stall
    {
        "world": "snow_north",
        "kit_dir": "sn_stall2",
        "kit_prefix": "sn-stall2",
        "out_prefix": "sn-stall2",
        "short": "sn",
        "stem": "snowNorth",
        "png": "public/assets/snow-north/snow-north-chipset.png",
        "palette": "harness/building-gen/palettes/snow-north.json",
        "themes": ["설원 북방", "겨울 교역소", "모피 노점"],
        "base_tags": ["snow_north", "nordic", "winter", "market", "stall"],
        "parts": _parts_for(
            "sn-stall2", "sn-stall2", "설원 북방 노점",
            [
                ("furs", "두꺼운 모피·사슴뿔 진열", ["furs", "pelts"]),
                ("stew", "김 나는 스튜 가마솥·빵", ["stew", "food"]),
                ("mead", "오크 벌꿀술 통·뿔잔", ["mead", "tavern"]),
                ("smith", "서리철 단검·가죽 주머니", ["smith", "weapons"]),
            ],
            "seat-hearth", "눈 덮인 통나무 벤치·화로", ["bench", "brazier"],
            ["snow_north", "nordic", "winter", "market", "stall"],
        ),
        "compounds": _std5(
            "sn-stall2", "seat-hearth", "설원 북방",
            ("furs", "모피·방한구"), ("stew", "온기 스튜"),
            ("mead", "벌꿀술"), ("smith", "서리철 공예"),
            "설원 교역소·모닥불 화로 쉼터",
        ),
        "retire": {
            "sn-f18-prop-fur-market-stall": "sn-stall2-furs-stew-4x3",
            "sn-ogv2-stall-fish": "sn-stall2-stew-3x3",
            "sn-ogv2-stall-fur": "sn-stall2-furs-3x3",
            "sn-ogv2-stall-wares": "sn-stall2-mead-smith-4x3",
            "sn-w01-mkt-stl": "sn-stall2-furs-stew-4x3",
            "sn-w01-mkt-fur": "sn-stall2-furs-3x3",
            "sn-w01-mkt-brw": "sn-stall2-mead-smith-4x3",
        },
    },
    # 8. wasteland_ruins — Corrugated Scrap Barter Stall
    {
        "world": "wasteland_ruins",
        "kit_dir": "wl_stall2",
        "kit_prefix": "wl-stall2",
        "out_prefix": "wl-stall2",
        "short": "wl",
        "stem": "wastelandRuins",
        "png": "public/assets/wasteland-ruins/wasteland-ruins-chipset.png",
        "palette": "harness/building-gen/palettes/wasteland-ruins.json",
        "themes": ["황무지", "고철 교역소", "물물교환 노점"],
        "base_tags": ["wasteland", "scrap", "barter", "market", "stall"],
        "parts": _parts_for(
            "wl-stall2", "wl-stall2", "황무지 고철 노점",
            [
                ("scrap", "고철 부품·배터리·공구", ["scrap", "salvage"]),
                ("water", "정수 제리캔·수통 물거래", ["water", "supplies"]),
                ("ammo", "탄약 상자·조명탄·덕트테이프", ["ammo", "weapons"]),
                ("meds", "구급함·통조림·스팀팩", ["meds", "medical"]),
            ],
            "seat-drum", "드럼통 교역 탁자·랜턴·상자 의자", ["drum", "camp"],
            ["wasteland", "scrap", "barter", "market", "stall"],
        ),
        "compounds": _std5(
            "wl-stall2", "seat-drum", "황무지 교역",
            ("scrap", "고철·부품"), ("water", "식수·정수"),
            ("ammo", "탄약·장비"), ("meds", "의약·식량"),
            "정착지 고철 교역·드럼통 쉼터",
        ),
        "retire": {
            "wl-ogv2-scrap-barter-stall": "wl-stall2-ammo-meds-4x3",
            "wl-w12-salvage-market-stall": "wl-stall2-scrap-water-4x3",
            "wl-f18-prop-chem-med-triage-stall": "wl-stall2-ammo-meds-4x3",
            "wl-f18-prop-ammo-gunsmith-stall": "wl-stall2-ammo-meds-4x3",
            "wr-ogv2-wl-stall-a": "wl-stall2-scrap-3x3",
            "wr-ogv2-wl-stall-b": "wl-stall2-water-3x3",
            "wl-w01-mkt-stl": "wl-stall2-plaza-5x5",
        },
    },
    # 9. pirate_isles — Caribbean Port-Royale Harbor & Smuggler Stall
    {
        "world": "pirate_isles",
        "kit_dir": "pi_stall2",
        "kit_prefix": "pi-stall2",
        "out_prefix": "pi-stall2",
        "short": "pi",
        "stem": "pirateIsles",
        "png": "public/assets/pirate-isles/pirate-isles-chipset.png",
        "palette": "harness/building-gen/palettes/pirate-isles.json",
        "themes": ["해적 항구", "열대 어시장", "밀수 노점"],
        "base_tags": ["pirate", "harbor", "tropical", "market", "stall"],
        "parts": _parts_for(
            "pi-stall2", "pi-stall2", "해적항 부두 노점",
            [
                ("rum", "럼주 오크통·유리병·황동잔", ["rum", "tavern"]),
                ("fish", "얼음 선어·랍스터·어망", ["fish", "seafood"]),
                ("spices", "향신료 포대·비단·열대과일", ["spices", "trade"]),
                ("loot", "보물지도·망원경·금화 상자", ["loot", "treasure"]),
            ],
            "seat-barrel", "부두 럼통 탁자·나무 상자 의자", ["barrel", "dock"],
            ["pirate", "harbor", "tropical", "market", "stall"],
        ),
        "compounds": _std5(
            "pi-stall2", "seat-barrel", "해적항 부두",
            ("rum", "럼주·주점"), ("fish", "어시장 선어"),
            ("spices", "향신료·비단"), ("loot", "항해·보물"),
            "포트 로열 항구 시장·럼통 광장",
        ),
        "retire": {
            "pi-ogv2-stall-fish": "pi-stall2-fish-3x3",
            "pi-ogv2-stall-fruit": "pi-stall2-spices-loot-4x3",
            "pi-f18-prop-rum-smuggler-market-stall": "pi-stall2-rum-fish-4x3",
            "pi-w01-mkt-spc": "pi-stall2-spices-loot-4x3",
            "pi-w01-mkt-jwl": "pi-stall2-spices-loot-4x3",
            "pi-w01-mkt-slk": "pi-stall2-spices-loot-4x3",
            "pi-w01-mkt-fsh": "pi-stall2-fish-3x3",
            "pi-w01-mkt-frt": "pi-stall2-spices-loot-4x3",
            "pi-w01-mkt-map": "pi-stall2-spices-loot-4x3",
            "pi-w01-mkt-rum": "pi-stall2-rum-3x3",
            "pi-w01-mkt-pot": "pi-stall2-rum-fish-4x3",
            "pi-w01-mkt-cge": "pi-stall2-plaza-5x5",
            "pi-w01-mkt-tnt": "pi-stall2-plaza-5x5",
            "pi-w03-fst-msk": "pi-stall2-plaza-5x5",
        },
    },
    # 10. joseon_baram — Traditional Joseon Jangteo Marketplace Stall
    {
        "world": "joseon_baram",
        "kit_dir": "jb_stall2",
        "kit_prefix": "jb-stall2",
        "out_prefix": "jb-stall2",
        "short": "jb",
        "stem": "joseonBaram",
        "png": "public/assets/joseon-baram/joseon-baram-chipset.png",
        "palette": "harness/building-gen/palettes/sengoku-edo.json",
        "themes": ["조선", "장터 좌판", "시전", "주막"],
        "base_tags": ["joseon", "jangteo", "market", "stall"],
        "parts": _parts_for(
            "jb-stall2", "jb-stall2", "조선 장터 좌판",
            [
                ("pots", "옹기 항아리·청자 사발", ["pots", "ceramics"]),
                ("cloth", "오방색 한복 비단·포목", ["cloth", "silk"]),
                ("fish", "엮은 굴비·명태 어물전", ["fish", "seafood"]),
                ("gookbap", "가마솥 국밥·막걸리 주전자", ["gookbap", "food"]),
            ],
            "seat-pyeongsang", "조선 평상·소반 막걸리상", ["pyeongsang", "bench"],
            ["joseon", "jangteo", "market", "stall"],
        ),
        "compounds": _std5(
            "jb-stall2", "seat-pyeongsang", "조선 장터",
            ("pots", "옹기·사기전"), ("cloth", "포목·비단전"),
            ("fish", "어물전"), ("gookbap", "국밥·막걸리"),
            "저잣거리 장터·평상 주막 마당",
        ),
        "retire": {
            "jb-market_stall": "jb-stall2-pots-3x3",
            "jb-market_stall_thatch": "jb-stall2-pots-cloth-4x3",
            "jb-market_stall_cloth": "jb-stall2-cloth-3x3",
            "jb-market_stall_pots": "jb-stall2-pots-3x3",
            "jb-ogv2-port-fish-stall": "jb-stall2-fish-gookbap-4x3",
        },
    },
    # 11. sf_station — Orbital Concourse Vendor Bay & Kiosk
    {
        "world": "sf_station",
        "kit_dir": "sf_stall2",
        "kit_prefix": "sf-stall2",
        "out_prefix": "sf-stall2",
        "short": "sf",
        "stem": "sfStation",
        "png": "public/assets/sf-station/sf-station-chipset.png",
        "palette": "harness/building-gen/palettes/hunter-gate.json",
        "themes": ["우주 정거장", "SF 콩코스", "배급 키오스크"],
        "base_tags": ["sf_station", "scifi", "orbital", "kiosk", "stall"],
        "parts": _parts_for(
            "sf-stall2", "sf-stall2", "우주정거장 키오스크",
            [
                ("noodle", "무중력 누들 배급·발광 메뉴", ["noodle", "food"]),
                ("tech", "홀로 데이터패드·플라즈마 공구", ["tech", "gear"]),
                ("med", "크라이오 스팀팩·의료 스캐너", ["med", "medical"]),
                ("synth", "영양 합성음료·에스프레소 유닛", ["synth", "drinks"]),
            ],
            "seat-pod", "합금 콩코스 벤치·홀로 테이블", ["pod", "table"],
            ["sf_station", "scifi", "orbital", "kiosk", "stall"],
        ),
        "compounds": _std5(
            "sf-stall2", "seat-pod", "우주정거장",
            ("noodle", "누들 배급"), ("tech", "테크 부품"),
            ("med", "의료 크라이오"), ("synth", "합성 음료"),
            "콩코스 상업 구역·홀로 라운지",
        ),
        "retire": {
            "sf-w01-mes-booth": "sf-stall2-noodle-3x3",
            "sf-w01-cor-kiosk": "sf-stall2-tech-3x3",
            "sf-w02-mkt-noodle": "sf-stall2-noodle-tech-4x3",
            "sf-w02-mkt-stall": "sf-stall2-med-synth-4x3",
            "sf-w03-plz-kiosk": "sf-stall2-plaza-5x5",
            "sf-ogv2-street-market-stall-a": "sf-stall2-noodle-tech-4x3",
        },
    },
    # 12. occult_zombie — Night-Market & Quarantine Alley Stall
    {
        "world": "occult_zombie",
        "kit_dir": "oz_stall2",
        "kit_prefix": "oz-stall2",
        "out_prefix": "oz-stall2",
        "short": "oz",
        "stem": "occultZombie",
        "png": "public/assets/occult-zombie/occult-zombie-chipset.png",
        "palette": "harness/building-gen/palettes/occult-zombie.json",
        "themes": ["오컬트 좀비", "야시장 골목", "생존 보급 노점"],
        "base_tags": ["occult_zombie", "nightmarket", "survival", "stall"],
        "parts": _parts_for(
            "oz-stall2", "oz-stall2", "오컬트 야시장 노점",
            [
                ("talismans", "부적·향로·방울 퇴마 좌판", ["talismans", "occult"]),
                ("rations", "통조림·생수·배터리 보급", ["rations", "supplies"]),
                ("hardware", "빠루·자물쇠·무전기 철물", ["hardware", "tools"]),
                ("wetmarket", "재래시장 채소 상자·저울", ["wetmarket", "produce"]),
            ],
            "seat-crates", "플라스틱 스툴·접이식 야시장 탁자", ["crates", "nightmarket"],
            ["occult_zombie", "nightmarket", "survival", "stall"],
        ),
        "compounds": _std5(
            "oz-stall2", "seat-crates", "오컬트 야시장",
            ("talismans", "퇴마·부적"), ("rations", "비상 식량"),
            ("hardware", "생존 철물"), ("wetmarket", "재래 좌판"),
            "격리 야시장·야간 탁자 쉼터",
        ),
        "retire": {
            "oz-w01-mkt-hdw": "oz-stall2-hardware-wetmarket-4x3",
            "oz-w01-mkt-meat": "oz-stall2-hardware-wetmarket-4x3",
            "oz-w01-mkt-veg": "oz-stall2-hardware-wetmarket-4x3",
            "oz-w01-mkt-elec": "oz-stall2-rations-3x3",
            "oz-w01-mkt-lock": "oz-stall2-hardware-wetmarket-4x3",
            "oz-w01-mkt-rice": "oz-stall2-rations-3x3",
            "oz-w01-mkt-cloth": "oz-stall2-talismans-3x3",
            "oz-w01-mkt-scale": "oz-stall2-talismans-rations-4x3",
            "oz-w01-mkt-wet": "oz-stall2-plaza-5x5",
            "oz-w01-fud-poja": "oz-stall2-talismans-rations-4x3",
            "oz-w04-aly-poj": "oz-stall2-talismans-rations-4x3",
        },
    },
    # 13. gothic_manor — Dark Gothic Apothecary & Curio Stall
    {
        "world": "gothic_manor",
        "kit_dir": "gm_stall2",
        "kit_prefix": "gm-stall2",
        "out_prefix": "gm-stall2",
        "short": "gm",
        "stem": "gothicManor",
        "png": "public/assets/gothic-manor/gothic-manor-chipset.png",
        "palette": "harness/building-gen/palettes/gothic-manor.json",
        "themes": ["고딕 저택", "밤거리 약방", "골동품 노점"],
        "base_tags": ["gothic_manor", "gothic", "apothecary", "market", "stall"],
        "parts": _parts_for(
            "gm-stall2", "gm-stall2", "고딕 마을 야시장 노점",
            [
                ("herbs", "마늘·밤약초·보라 영약", ["herbs", "apothecary"]),
                ("relics", "은촛대·고서·골동 성배", ["relics", "curios"]),
                ("candles", "밀랍 촛불·황동 랜턴·두루마리", ["candles", "light"]),
                ("silver", "은 단검·말뚝·성수병", ["silver", "hunter"]),
            ],
            "seat-stone", "고딕 석조 벤치·주철 촛대등", ["bench", "candelabrum"],
            ["gothic_manor", "gothic", "apothecary", "market", "stall"],
        ),
        "compounds": _std5(
            "gm-stall2", "seat-stone", "고딕 야시장",
            ("herbs", "약초·영약"), ("relics", "골동·성물"),
            ("candles", "밀랍 촛불"), ("silver", "은제 사냥구"),
            "고딕 야시장·석조 촛대 쉼터",
        ),
        "retire": {
            "gm-w04-vil-stl": "gm-stall2-herbs-relics-4x3",
        },
    },
    # 14. prehistoric — Stone-Age Tribal Barter Pavilion
    {
        "world": "prehistoric",
        "kit_dir": "pr_stall2",
        "kit_prefix": "pr-stall2",
        "out_prefix": "pr-stall2",
        "short": "pr",
        "stem": "prehistoric",
        "png": "public/assets/prehistoric/prehistoric-chipset.png",
        "palette": "harness/building-gen/palettes/prehistoric.json",
        "themes": ["선사 부족", "교역 장터", "물물교환 가판"],
        "base_tags": ["prehistoric", "tribal", "barter", "market", "stall"],
        "parts": _parts_for(
            "pr-stall2", "pr-stall2", "선사 부족 교역대",
            [
                ("amber", "호박 보석·소라껍질·이빨 목걸이", ["amber", "shells"]),
                ("flint", "흑요석 창촉·돌도끼 석기", ["flint", "obsidian"]),
                ("meats", "훈제 육포·토기·야생 열매", ["meats", "food"]),
                ("totems", "뼈 토템 조각·천연 안료", ["totems", "craft"]),
            ],
            "seat-bone", "평석 교역판·그루터기·모닥불", ["campfire", "stone"],
            ["prehistoric", "tribal", "barter", "market", "stall"],
        ),
        "compounds": _std5(
            "pr-stall2", "seat-bone", "선사 부족",
            ("amber", "호박·소라"), ("flint", "흑요석 석기"),
            ("meats", "훈제 육포"), ("totems", "뼈 토템"),
            "부족 교역 광장·모닥불 쉼터",
        ),
        "retire": {
            "pr-f18-prop-amber-barter-stall": "pr-stall2-amber-flint-4x3",
            "ph-w01-trd-stl": "pr-stall2-amber-flint-4x3",
        },
    },
    # 15. wizarding_world — Diagon Alley / Hogsmeade Enchanted Stall
    {
        "world": "wizarding_world",
        "kit_dir": "wz_stall2",
        "kit_prefix": "wz-stall2",
        "out_prefix": "wz-stall2",
        "short": "wz",
        "stem": "wizardingWorld",
        "png": "public/assets/wizarding-world/wizarding-world-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["마법 세계", "마법 상점가", "포션 가판대"],
        "base_tags": ["wizarding", "magic", "alley", "market", "stall"],
        "parts": _parts_for(
            "wz-stall2", "wz-stall2", "마법 거리 노점",
            [
                ("potions", "빛나는 마법 물약·미니 가마솥", ["potions", "alchemy"]),
                ("wands", "지팡이 벨벳 상자·마법 주문서", ["wands", "scrolls"]),
                ("sweets", "마법 캔디 병·초콜릿 개구리", ["sweets", "candy"]),
                ("owls", "부엉이 우편 저울·황동 새장", ["owls", "post"]),
            ],
            "seat-pub", "오크 마법 벤치·버터맥주 탁자", ["pub", "bench"],
            ["wizarding", "magic", "alley", "market", "stall"],
        ),
        "compounds": _std5(
            "wz-stall2", "seat-pub", "마법 거리",
            ("potions", "마법 물약"), ("wands", "지팡이·주문서"),
            ("sweets", "마법 과자"), ("owls", "부엉이 우편"),
            "마법 상점가·버터맥주 노천 광장",
        ),
        "retire": {
            "wz-w02-st-kiosk": "wz-stall2-potions-wands-4x3",
            "wz-w02-st-chestnut": "wz-stall2-sweets-owls-4x3",
        },
    },
    # 16. wild_frontier — Hyrule / Kakariko Outpost Trading Stall
    {
        "world": "wild_frontier",
        "kit_dir": "wf_stall2",
        "kit_prefix": "wf-stall2",
        "out_prefix": "wf-stall2",
        "short": "wf",
        "stem": "wildFrontier",
        "png": "public/assets/wild-frontier/wild-frontier-chipset.png",
        "palette": "harness/building-gen/palettes/farm-valley.json",
        "themes": ["야생 개척지", "마구간 교역", "카카리코 장터"],
        "base_tags": ["wild_frontier", "frontier", "outpost", "market", "stall"],
        "parts": _parts_for(
            "wf-stall2", "wf-stall2", "야생 개척지 노점",
            [
                ("apples", "사과·호박 수확 바구니", ["apples", "produce"]),
                ("herbs", "야생 약초·회복 비약", ["herbs", "elixir"]),
                ("arrows", "화살통·여행자 방패·배낭", ["arrows", "gear"]),
                ("fish", "민물 송어·푸른 진주 수조", ["fish", "zora"]),
            ],
            "seat-camp", "통나무 여행자 벤치·등불 기둥", ["camp", "bench"],
            ["wild_frontier", "frontier", "outpost", "market", "stall"],
        ),
        "compounds": _std5(
            "wf-stall2", "seat-camp", "야생 개척지",
            ("apples", "청과·호박"), ("herbs", "약초·비약"),
            ("arrows", "화살·모험장비"), ("fish", "강물고기·진주"),
            "개척지 교역·여행자 등불 쉼터",
        ),
        "retire": {
            "wf-kakariko-parasol-stall": "wf-stall2-apples-herbs-4x3",
            "wf-apple-produce-stand": "wf-stall2-apples-3x3",
            "wf-zora-market-stall": "wf-stall2-arrows-fish-4x3",
            "wf-w01-trd-hrb": "wf-stall2-herbs-3x3",
        },
    },
    # 17. modern_campus — Campus Festival & Student Plaza Kiosk (reuses mc_kiosk2 parts)
    {
        "world": "modern_campus",
        "kit_dir": "mc_kiosk2",
        "kit_prefix": "mc-kiosk2",
        "out_prefix": "ca-kiosk2",
        "short": "ca",
        "stem": "modernCampus",
        "png": "public/assets/modern-campus/modern-campus-chipset.png",
        "palette": "harness/building-gen/palettes/fable-city.json",
        "themes": ["현대 캠퍼스", "대학 축제", "학생회관 부스"],
        "base_tags": ["campus", "university", "festival", "kiosk", "booth"],
        "parts": _parts_for(
            "mc-kiosk2", "ca-kiosk2", "캠퍼스 축제 부스",
            [
                ("news", "학보·동아리 안내 가판", ["club", "info"]),
                ("coffee", "캠퍼스 커피·음료 부스", ["coffee", "cafe"]),
                ("flowers", "졸업·축제 꽃다발 부스", ["flowers", "festival"]),
                ("snacks", "학생회관 간식·매점 부스", ["snacks", "food"]),
            ],
            "seat-cafe", "캠퍼스 노천 카페 테이블·화분", ["cafe", "quad"],
            ["campus", "university", "festival", "kiosk", "booth"],
        ),
        "compounds": _std5(
            "ca-kiosk2", "seat-cafe", "캠퍼스 부스",
            ("news", "동아리 안내"), ("coffee", "커피·음료"),
            ("flowers", "축제 플라워"), ("snacks", "간식 매점"),
            "대학 축제 부스·광장 카페 쉼터",
        ),
        "retire": {
            "mc-ogv2-fest-tent-booth": "ca-kiosk2-news-coffee-4x3",
            "mc-ogv2-fest-snack-cart": "ca-kiosk2-flowers-snacks-4x3",
        },
    },
]


def _part_path(cfg: dict[str, Any], pid: str) -> Path:
    for p in cfg["parts"]:
        if p["id"] == pid:
            return STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]
    raise KeyError(f"Unknown part id {pid} in {cfg['world']}/{cfg['out_prefix']}")


def assemble_all() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for cfg in WORLD_CONFIGS:
        pal = load_palette(ROOT / cfg["palette"])
        for p in cfg["parts"]:
            fp = STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]
            rep = verify_part_image(fp, pal)
            if not rep.ok:
                raise ValueError(f"[{cfg['world']}/{cfg['out_prefix']}] Part {p['id']} failed verify_part_image: {rep.errors}")

        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / f"{cfg['world']}_{cfg['out_prefix']}"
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
            if not np.array_equal(np.asarray(Image.alpha_composite(lo, up)), np.asarray(fl)):
                raise ValueError(f"{c['id']}: composite pixelDiff != 0")

            cdir = adir / c["slug"]
            cdir.mkdir(parents=True, exist_ok=True)
            lo.save(cdir / "lower.png")
            up.save(cdir / "upper.png")
            fl.save(cdir / "flat.png")

            rep = verify_part_image(cdir / "flat.png", pal)
            if not rep.ok:
                raise ValueError(f"[{cfg['world']}/{cfg['out_prefix']}] Compound {c['id']} failed: {rep.errors}")
            flats.append((c["slug"], fl))

        W1, H1 = 280, 156
        bg = Image.new("RGBA", (W1, H1), (36, 38, 48, 255))
        x_cur = 10
        for _slug, fl in flats[:4]:
            bg.alpha_composite(fl, (x_cur, 12))
            x_cur += fl.width + 10
        bg.alpha_composite(flats[4][1], (10, 68))
        bg.resize((W1 * 4, H1 * 4), Image.NEAREST).save(PREVIEW_DIR / f"{cfg['world']}_{cfg['out_prefix']}_4x.png")
        print(f"ASSEMBLED {cfg['world']:15s} ({cfg['out_prefix']:10s}): 11 parts + 5 compounds PASS (pv=0, av=0, blk=0)")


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
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / f"{cfg['world']}_{cfg['out_prefix']}"
        for c in cfg["compounds"]:
            for fn in ("lower.png", "upper.png", "flat.png"):
                add(adir / c["slug"] / fn, cfg["world"], f"{c['id']}:{fn}")

    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Wave 2C+2D 16-world 2-layer modular stalls: 176 unique parts + 85 compiled compounds).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote Wave 2C+2D waiver manifest ({len(items)} unique non-empty PNGs) -> {MANIFEST_PATH}")


def bake_all() -> None:
    blocked: list[tuple[str, str]] = []
    for cfg in WORLD_CONFIGS:
        check_paths: list[tuple[str, Path]] = [
            (p["id"], STALLS_DIR / cfg["kit_dir"] / "parts" / p["src"]) for p in cfg["parts"]
        ]
        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / f"{cfg['world']}_{cfg['out_prefix']}"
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

    for cfg in WORLD_CONFIGS:
        world = cfg["world"]
        out_prefix = cfg["out_prefix"]
        png_path = ROOT / cfg["png"]
        ts_path = ROOT / "src" / "assets" / f"{cfg['stem']}Tileset.json"
        sh_path = ROOT / "src" / "assets" / f"{cfg['stem']}Sheet.json"
        pins_path = STALLS_DIR / f"{world}-{out_prefix}-pins.json"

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
                key = f"{cfg['short']}:w2cd:door:{unique_door_key}:{csha}"
            else:
                key = f"{cfg['short']}:w2cd:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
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

        adir = STALLS_DIR / cfg["kit_dir"] / "assembled" / f"{world}_{out_prefix}"
        for c in cfg["compounds"]:
            lo_im = Image.open(adir / c["slug"] / "lower.png").convert("RGBA")
            up_im = Image.open(adir / c["slug"] / "upper.png").convert("RGBA")
            fl_im = Image.open(adir / c["slug"] / "flat.png").convert("RGBA")
            if not np.array_equal(np.asarray(Image.alpha_composite(lo_im, up_im)), np.asarray(fl_im)):
                raise ValueError(f"{c['id']}: composite pixelDiff != 0")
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
        if need_h > 16384:
            raise ValueError(f"[{world}] Sheet height {need_h} exceeds 16384px WebGL2 limit!")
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
        if changed_prior != 0:
            raise ValueError(f"[{world}] prior_tiles_changed={changed_prior} != 0!")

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

        pins_path.write_text(
            json.dumps({"version": 1, "waiverBatch": WAIVER_BATCH_ID, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        sh_path.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"BAKED {world:15s} ({out_prefix:10s}): kits=+{len(new_kits)} | "
            f"tiles {count0}->{count} (+{count - count0}) | prior_changed={changed_prior} | sheet={out_sheet.size}"
        )


def retire_monolithic() -> None:
    rpath = ROOT / "src" / "assets" / "retiredObjects.json"
    data = json.loads(rpath.read_text(encoding="utf-8"))
    objs = data["objects"]
    added = 0
    for cfg in WORLD_CONFIGS:
        w = cfg["world"]
        ts = json.loads((ROOT / "src" / "assets" / f"{cfg['stem']}Tileset.json").read_text(encoding="utf-8"))
        existing = {k["id"] for k in ts.get("structureKits", []) if isinstance(k, dict)}
        wmap = objs.setdefault(w, {})
        for old_id, rep_id in cfg["retire"].items():
            if old_id not in existing:
                raise ValueError(f"[{w}] Cannot retire missing kit ID: {old_id}")
            if rep_id not in existing:
                raise ValueError(f"[{w}] Replacement kit ID not found in tileset: {rep_id}")
            if old_id in wmap:
                continue
            wmap[old_id] = {
                "reason": f"Wave 2C+2D 2-Layer 모듈러 노점 전환(기존 통짜 노점 퇴역) → {rep_id} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID}, 2026-12-14)",
                "replacedBy": rep_id,
            }
            added += 1
    rpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Retired {added} monolithic stalls across 16 worlds -> {rpath}")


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
