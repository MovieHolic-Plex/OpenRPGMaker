#!/usr/bin/env python3
"""Pin-safe, TRUE 2-Layer building-gen-v2 + Curved Galleon Hull deduplicating baker.

Bakes:
1. Curved 3/4 RPG Pirate Galleon Hull (`galleon-hull-v2`, 6 parts -> `pirate_isles`)
   with exact per-cell walkable lower interior deck vs blocked upper curved rail/hull/prow/wake.
2. TRUE 2-Layer `026` Flat-Roof Pirate Stern Cabin (`ship-cabin-v2`, 14 parts + 3 2-Layer compounds -> `pirate_isles`)
   with ZERO diagonal roof slant (`32/32px` vertical outer parapet edges).
3. TRUE 2-Layer Rooftop Penthouse (`rooftop-penthouse-v2`, 13 parts + 3 2-Layer compounds -> `modern_campus` & `modern_city`).
4. TRUE 2-Layer Vertical-Eave Korean Pojangmacha (`pojangmacha-v2`, 12 parts + 3 2-Layer compounds -> `modern_city`)
   with ZERO diagonal roof slant.

Retires superseded monolithic AND v1 diagonal-roof / boxy-hull kits via `ai.supersededBy = "building-gen-v2"`
while preserving every existing tile ID (`pin_diffs == 0`).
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

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-874abd25-f950ca6b15508245")
TILE_SIZE = 16
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}
WAIVER_ID = "owner-bgen-v2-galleon-2layer-2026-12-07"

sys.path.insert(0, str(REPO / "src" / "harnesses" / "_core"))
import object_gate as OG  # type: ignore


GALLEON_DIR = REPO / "tiledata" / "pirate-isles" / "galleon-hull-v2"
QUARTERDECK_DIR = REPO / "tiledata" / "pirate-isles" / "galleon-quarterdeck-v2"
SAIL_EAST_DIR = REPO / "tiledata" / "pirate-isles" / "galleon-sail-east-v2"
SCAB2_DIR = REPO / "tiledata" / "pirate-isles" / "ship-cabin-v2"
RFP2_DIR = REPO / "tiledata" / "modern-campus" / "rooftop-penthouse-v2"
POJ2_DIR = REPO / "tiledata" / "modern-campus" / "pojangmacha-v2"

DECK_TERRAIN_IMG = REPO / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces" / "pi-ship-deck-terrain.png"
DECK_RGB: set[tuple[int, int, int]] = set(
    map(tuple, np.asarray(Image.open(DECK_TERRAIN_IMG).convert("RGBA"))[:, :, :3].reshape(-1, 3).tolist())
)

# Walkable 3/4 carved oak forecastle companionway stair & landing cells inside pi-gal-bow-prow (10x4)
BOW_PROW_EXTRA_WALKABLE: set[tuple[int, int]] = {(0, 1), (1, 0), (1, 1), (2, 0), (2, 1)}

GALLEON_PARTS: list[dict[str, Any]] = [
    {"id": "pi-gal-stern-nw", "file": "parts/pi-gal-stern-nw.png", "name": "갤리온 계단형 고물 북서 선루·랜턴(4×4)", "tags": ["ship", "galleon", "hull", "stern"]},
    {"id": "pi-gal-stern-mid", "file": "parts/pi-gal-stern-mid.png", "name": "갤리온 계단형 고물 중앙 난간·대랜턴(4×5)", "tags": ["ship", "galleon", "hull", "stern"]},
    {"id": "pi-gal-stern-sw", "file": "parts/pi-gal-stern-sw.png", "name": "갤리온 계단형 고물 남서 갤러리·키·항적(4×6)", "tags": ["ship", "galleon", "hull", "stern", "gallery"]},
    {"id": "pi-gal-qd-rail-n", "file": "parts/pi-gal-qd-rail-n.png", "name": "갤리온 고물 쿼터덱 상층 북측 난간(2×2)", "tags": ["ship", "galleon", "quarterdeck", "bulwark"]},
    {"id": "pi-gal-qd-hull-s", "file": "parts/pi-gal-qd-hull-s.png", "name": "갤리온 고물 선장실 갤러리 남측 선체·창(2×6)", "tags": ["ship", "galleon", "quarterdeck", "hull", "gallery"]},
    {"id": "pi-gal-bow-north", "file": "parts/pi-gal-bow-north.png", "name": "갤리온 선수루 북측 곡선 난간·활대끝(10×4)", "tags": ["ship", "galleon", "hull", "bow"]},
    {"id": "pi-gal-bow-prow", "file": "parts/pi-gal-bow-prow.png", "name": "갤리온 선수루 계단·황금 선수상·활대(10×4)", "tags": ["ship", "galleon", "hull", "bow", "prow"]},
    {"id": "pi-gal-bow-south", "file": "parts/pi-gal-bow-south.png", "name": "갤리온 예리한 함수 선체·닻·물보라(8×5)", "tags": ["ship", "galleon", "hull", "bow"]},
]

# East-facing stepped quarterdeck bulkhead, diagonal stairs, integrated tall-ship masts & south broadside cannons
GALLEON_SUPER_PARTS: list[dict[str, Any]] = [
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-bulk-n", "file": "parts/pi-qd-bulk-n.png", "name": "동향 쿼터덱 2단 단차 북측 스크롤 치크(2×3)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "quarterdeck", "bulkhead"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-bulk-stairs", "file": "parts/pi-qd-bulk-stairs.png", "name": "동향 쿼터덱 북측 3/4 대각선 오르막 계단(2×2)", "layer": "perCell", "walkable": "stair_n", "tags": ["ship", "galleon", "quarterdeck", "stairs"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-bulk-door", "file": "parts/pi-qd-bulk-door.png", "name": "동향 선장실 격벽 아치 쌍여닫이문·발광창(2×3)", "layer": "upper", "walkable": "none", "door": {"dx": 1, "dy": 1, "w": 1, "h": 1}, "tags": ["ship", "galleon", "quarterdeck", "door", "entrance"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-bulk-stairs-s", "file": "parts/pi-qd-bulk-stairs-s.png", "name": "동향 쿼터덱 남측 3/4 대각선 오르막 계단(2×2)", "layer": "perCell", "walkable": "stair_s", "tags": ["ship", "galleon", "quarterdeck", "stairs"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-bulk-s", "file": "parts/pi-qd-bulk-s.png", "name": "동향 쿼터덱 남측 갤러리 단차 선체(2×5)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "quarterdeck", "bulkhead", "gallery"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-helm-east", "file": "parts/pi-qd-helm-east.png", "name": "동향 황동 조타륜·나침반대(2×2)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "quarterdeck", "helm"]},
    {"dir": QUARTERDECK_DIR, "id": "pi-qd-skylight", "file": "parts/pi-qd-skylight.png", "name": "선미 쿼터덱 황동 채광창(2×1)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "quarterdeck", "skylight"]},
    {"dir": SAIL_EAST_DIR, "id": "pi-gal-mast-east", "file": "parts/pi-gal-mast-east.png", "name": "일체형 북현측 슈라우드·해골 주마스트(6×9)", "layer": "upper", "walkable": "integrated_mast", "gunwale_rows": [3, 4], "base_cols": [2, 3], "tags": ["ship", "galleon", "mast", "sail", "shroud"]},
    {"dir": SAIL_EAST_DIR, "id": "pi-gal-foremast-east", "file": "parts/pi-gal-foremast-east.png", "name": "일체형 북현측 슈라우드·축범 앞마스트(4×8)", "layer": "upper", "walkable": "integrated_mast", "gunwale_rows": [2, 3], "base_cols": [1, 2], "tags": ["ship", "galleon", "mast", "sail", "shroud"]},
    {"dir": SAIL_EAST_DIR, "id": "pi-gal-hull-cannon-s", "file": "parts/pi-gal-hull-cannon-s.png", "name": "남향 현측 포문 관통 함포·선체(2×4)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "cannon", "hull"]},
    {"dir": SAIL_EAST_DIR, "id": "pi-gal-hull-chain-s", "file": "parts/pi-gal-hull-chain-s.png", "name": "남측 현측 체인플레이트 데드아이 선체(2×3)", "layer": "upper", "walkable": "none", "tags": ["ship", "galleon", "rigging", "hull"]},
]

SCAB2_PARTS: list[dict[str, Any]] = [
    # Lower intact base parts (building-gen-v2 026 flat roof — ZERO diagonal edges!)
    {"id": "pi-scab2-roof-l", "file": "parts/pi-scab2-roof-l.png", "name": "선장실 평지붕 좌측(2L 하층)", "role": "roof_left", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "flatroof"]},
    {"id": "pi-scab2-roof-mA", "file": "parts/pi-scab2-roof-mA.png", "name": "선장실 평지붕 중앙 A(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "flatroof"]},
    {"id": "pi-scab2-roof-mB", "file": "parts/pi-scab2-roof-mB.png", "name": "선장실 평지붕 중앙 B(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "flatroof"]},
    {"id": "pi-scab2-roof-r", "file": "parts/pi-scab2-roof-r.png", "name": "선장실 평지붕 우측(2L 하층)", "role": "roof_right", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "flatroof"]},
    {"id": "pi-scab2-wall-l", "file": "parts/pi-scab2-wall-l.png", "name": "선장실 외벽 좌측 기둥(2L 하층)", "role": "wall_left", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab2-wall-mA", "file": "parts/pi-scab2-wall-mA.png", "name": "선장실 외벽 중앙 A(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab2-wall-mB", "file": "parts/pi-scab2-wall-mB.png", "name": "선장실 외벽 중앙 B(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab2-wall-r", "file": "parts/pi-scab2-wall-r.png", "name": "선장실 외벽 우측 기둥(2L 하층)", "role": "wall_right", "layer": "lower", "solid": True, "tags": ["ship", "cabin", "wall"]},
    # Upper transparent overlays
    {"id": "pi-scab2-ov-window", "file": "parts/pi-scab2-ov-window.png", "name": "선장실 격자 창문 오버레이(2L 상층)", "role": "window", "layer": "upper", "solid": False, "tags": ["ship", "cabin", "window", "overlay"]},
    {"id": "pi-scab2-ov-door", "file": "parts/pi-scab2-ov-door.png", "name": "선장실 아치 문·나침반 오버레이(2L 상층)", "role": "door", "layer": "upper", "solid": False, "door": {"dx": 0, "dy": 2, "w": 1, "h": 1}, "tags": ["ship", "cabin", "door", "overlay"]},
    {"id": "pi-scab2-ov-porthole", "file": "parts/pi-scab2-ov-porthole.png", "name": "선장실 황동 현창 오버레이(2L 상층)", "role": "window", "layer": "upper", "solid": False, "tags": ["ship", "cabin", "porthole", "overlay"]},
    {"id": "pi-scab2-ov-skylight", "file": "parts/pi-scab2-ov-skylight.png", "name": "선장실 평지붕 채광창 오버레이(2L 상층)", "role": "roof_addon", "layer": "upper", "solid": False, "tags": ["ship", "cabin", "skylight", "overlay"]},
    {"id": "pi-scab2-ov-strap", "file": "parts/pi-scab2-ov-strap.png", "name": "선장실 철대·고리 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["ship", "cabin", "overlay"]},
    {"id": "pi-scab2-ov-helm", "file": "parts/pi-scab2-ov-helm.png", "name": "선미 평지붕 조타륜·나침반 오버레이(2L 상층)", "role": "roof_addon", "layer": "upper", "solid": False, "tags": ["ship", "cabin", "helm", "overlay"]},
]

SCAB2_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "pi-scab2-compact-5x6", "dir": "assembled/compact-5x6", "name": "해적선 2-Layer 평지붕 소형 선장실(5×6)", "desc": "building-gen-v2 026 평지붕 2-Layer 조립식 5×6 슬루프 선장실", "door": {"dx": 2, "dy": 5, "w": 1, "h": 1}, "tier": "small"},
    {"id": "pi-scab2-standard-7x6", "dir": "assembled/standard-7x6", "name": "해적선 2-Layer 평지붕 표준 선장실(7×6)", "desc": "building-gen-v2 026 평지붕 2-Layer 조립식 7×6 브리건틴 선장실", "door": {"dx": 3, "dy": 5, "w": 1, "h": 1}, "tier": "medium"},
    {"id": "pi-scab2-galleon-9x6", "dir": "assembled/galleon-9x6", "name": "해적선 2-Layer 평지붕 갤리온 선장실(9×6)", "desc": "building-gen-v2 026 평지붕 2-Layer 조립식 9×6 갤리온 선장실(옥상 조타륜)", "door": {"dx": 4, "dy": 5, "w": 1, "h": 1}, "tier": "large"},
]

RFP2_PARTS: list[dict[str, Any]] = [
    {"id": "mc-rfp2-roof-l", "file": "parts/mc-rfp2-roof-l.png", "name": "옥상 계단실 평지붕 좌측(2L 하층)", "role": "roof_left", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "flatroof"]},
    {"id": "mc-rfp2-roof-mA", "file": "parts/mc-rfp2-roof-mA.png", "name": "옥상 계단실 평지붕 중앙 A(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "flatroof"]},
    {"id": "mc-rfp2-roof-mB", "file": "parts/mc-rfp2-roof-mB.png", "name": "옥상 계단실 평지붕 중앙 B(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "flatroof"]},
    {"id": "mc-rfp2-roof-r", "file": "parts/mc-rfp2-roof-r.png", "name": "옥상 계단실 평지붕 우측(2L 하층)", "role": "roof_right", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "flatroof"]},
    {"id": "mc-rfp2-wall-l", "file": "parts/mc-rfp2-wall-l.png", "name": "옥상 계단실 콘크리트 외벽 좌측(2L 하층)", "role": "wall_left", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp2-wall-mA", "file": "parts/mc-rfp2-wall-mA.png", "name": "옥상 계단실 콘크리트 외벽 중앙 A(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp2-wall-mB", "file": "parts/mc-rfp2-wall-mB.png", "name": "옥상 계단실 콘크리트 외벽 중앙 B(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp2-wall-r", "file": "parts/mc-rfp2-wall-r.png", "name": "옥상 계단실 콘크리트 외벽 우측(2L 하층)", "role": "wall_right", "layer": "lower", "solid": True, "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp2-ov-turbine", "file": "parts/mc-rfp2-ov-turbine.png", "name": "옥상 환기팬·벤트 오버레이(2L 상층)", "role": "roof_addon", "layer": "upper", "solid": False, "tags": ["rooftop", "penthouse", "vent", "overlay"]},
    {"id": "mc-rfp2-ov-louver", "file": "parts/mc-rfp2-ov-louver.png", "name": "옥상 환기 루버 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["rooftop", "penthouse", "louver", "overlay"]},
    {"id": "mc-rfp2-ov-door", "file": "parts/mc-rfp2-ov-door.png", "name": "옥상 철제 방화문 오버레이(2L 상층)", "role": "door", "layer": "upper", "solid": False, "door": {"dx": 0, "dy": 1, "w": 1, "h": 1}, "tags": ["rooftop", "penthouse", "door", "overlay"]},
    {"id": "mc-rfp2-ov-window", "file": "parts/mc-rfp2-ov-window.png", "name": "옥상 망입유리 창문 오버레이(2L 상층)", "role": "window", "layer": "upper", "solid": False, "tags": ["rooftop", "penthouse", "window", "overlay"]},
    {"id": "mc-rfp2-ov-ladder", "file": "parts/mc-rfp2-ov-ladder.png", "name": "옥상 점검 사다리 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["rooftop", "penthouse", "ladder", "overlay"]},
]

RFP2_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "mc-rfp2-compact-4x4", "dir": "assembled/compact-4x4", "name": "옥상 2-Layer 소형 계단실 옥탑(4×4)", "desc": "building-gen-v2 2-Layer 4×4 옥상 출입구 옥탑", "door": {"dx": 1, "dy": 3, "w": 1, "h": 1}, "tier": "small"},
    {"id": "mc-rfp2-standard-5x4", "dir": "assembled/standard-5x4", "name": "옥상 2-Layer 표준 계단실 옥탑(5×4)", "desc": "building-gen-v2 2-Layer 5×4 학교 옥상 계단실 옥탑", "door": {"dx": 2, "dy": 3, "w": 1, "h": 1}, "tier": "small"},
    {"id": "mc-rfp2-utility-7x4", "dir": "assembled/utility-7x4", "name": "옥상 2-Layer 대형 기계실 옥탑(7×4)", "desc": "building-gen-v2 2-Layer 7×4 옥상 기계실 겸 계단실 옥탑", "door": {"dx": 2, "dy": 3, "w": 1, "h": 1}, "tier": "medium"},
]

POJ2_PARTS: list[dict[str, Any]] = [
    {"id": "mc-poj2-roof-l", "file": "parts/mc-poj2-roof-l.png", "name": "포장마차 수직처마 천막 좌측(2L 하층)", "role": "roof_left", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj2-roof-mA", "file": "parts/mc-poj2-roof-mA.png", "name": "포장마차 천막 중앙 A(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj2-roof-mB", "file": "parts/mc-poj2-roof-mB.png", "name": "포장마차 천막 중앙 B(2L 하층)", "role": "roof_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj2-roof-r", "file": "parts/mc-poj2-roof-r.png", "name": "포장마차 수직처마 천막 우측(2L 하층)", "role": "roof_right", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj2-bay-l", "file": "parts/mc-poj2-bay-l.png", "name": "포장마차 본체 좌측(2L 하층)", "role": "wall_left", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "wall"]},
    {"id": "mc-poj2-bay-mA", "file": "parts/mc-poj2-bay-mA.png", "name": "포장마차 매대 본체 중앙 A(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "counter"]},
    {"id": "mc-poj2-bay-mB", "file": "parts/mc-poj2-bay-mB.png", "name": "포장마차 매대 본체 중앙 B(2L 하층)", "role": "wall_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "counter"]},
    {"id": "mc-poj2-bay-r", "file": "parts/mc-poj2-bay-r.png", "name": "포장마차 본체 우측(2L 하층)", "role": "wall_right", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "stall", "wall"]},
    {"id": "mc-poj2-ov-odeng", "file": "parts/mc-poj2-ov-odeng.png", "name": "포장마차 어묵·떡볶이·전구 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "overlay"]},
    {"id": "mc-poj2-ov-grill", "file": "parts/mc-poj2-ov-grill.png", "name": "포장마차 철판·소주병 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "overlay"]},
    {"id": "mc-poj2-ov-curtain", "file": "parts/mc-poj2-ov-curtain.png", "name": "포장마차 투명 비닐창·메뉴판 오버레이(2L 상층)", "role": "window", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "overlay"]},
    {"id": "mc-poj2-ov-crate", "file": "parts/mc-poj2-ov-crate.png", "name": "포장마차 음료박스·천막끝 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "overlay"]},
]

POJ2_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "mc-poj2-cart-3x3", "dir": "assembled/cart-3x3", "name": "한국 2-Layer 소형 포장마차(3×3)", "desc": "building-gen-v2 수직처마 2-Layer 3×3 골목 포장마차", "door": {"dx": 1, "dy": 2, "w": 1, "h": 1}, "tier": "small"},
    {"id": "mc-poj2-stall-4x3", "dir": "assembled/stall-4x3", "name": "한국 2-Layer 표준 포장마차(4×3)", "desc": "building-gen-v2 수직처마 2-Layer 4×3 서울 밤거리 포장마차", "door": {"dx": 1, "dy": 2, "w": 2, "h": 1}, "tier": "small"},
    {"id": "mc-poj2-row-6x3", "dir": "assembled/row-6x3", "name": "한국 2-Layer 대형 야시장 포장마차(6×3)", "desc": "building-gen-v2 수직처마 2-Layer 6×3 연립 포장마차", "door": {"dx": 2, "dy": 2, "w": 2, "h": 1}, "tier": "medium"},
]


def write_waiver() -> None:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add_im(path: Path, world: str, label: str) -> None:
        im = Image.open(path).convert("RGBA")
        sha = OG.pixel_sha256(im)
        if sha in seen:
            return
        seen.add(sha)
        items.append({
            "pixelSha256": sha,
            "kind": "structure",
            "label": f"{world}/{label}",
            "width": im.width,
            "height": im.height,
        })

    for p in GALLEON_PARTS:
        add_im(GALLEON_DIR / p["file"], "pirate_isles", p["id"])
    for p in GALLEON_SUPER_PARTS:
        add_im(p["dir"] / p["file"], "pirate_isles", p["id"])
    for base, parts, comps, world in (
        (SCAB2_DIR, SCAB2_PARTS, SCAB2_COMPOUNDS, "pirate_isles"),
        (RFP2_DIR, RFP2_PARTS, RFP2_COMPOUNDS, "modern_campus"),
        (POJ2_DIR, POJ2_PARTS, POJ2_COMPOUNDS, "modern_city"),
    ):
        for p in parts:
            add_im(base / p["file"], world, p["id"])
        for c in comps:
            for layer_fn in ("lower.png", "upper.png", "flat.png"):
                add_im(base / c["dir"] / layer_fn, world, f"{c['id']}:{layer_fn}")

    wpath = REPO / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
    wpath.parent.mkdir(parents=True, exist_ok=True)
    wpath.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "곡선 갤리온 선체 + building-gen-v2 2-Layer 평지붕/수직처마 조립식 건축 (2026-12-07)",
                "decidedAt": "2026-12-07",
                "recordedBy": "Antigravity — 사용자 직접 지시 (2026-12-07)",
                "contexts": ["bundle", "shared"],
                "note": "Carbon Medium 곡선 갤리온 선체 6파츠 + building-gen-v2 2-Layer 026 평지붕 선장실(14파츠)·옥상 계단실(13파츠)·포장마차(12파츠) 및 9종 2-Layer 조합본 (pv=0/av=0/black=0/pixelDiff=0/대각선 지붕 0px) (3/4 관문 미통과 — 오너 면제)",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    if hasattr(OG, "_WAIVER_CACHE"):
        OG._WAIVER_CACHE = None
    print(f"[waiver] wrote {len(items)} hashes -> {wpath.relative_to(REPO)}")


def bake_world(
    *,
    stem: str,
    slug: str,
    pfx: str,
    themes_ko: list[str],
    galleon_parts: list[dict[str, Any]],
    galleon_super_parts: list[dict[str, Any]],
    layered_batches: list[tuple[Path, list[dict[str, Any]], list[dict[str, Any]]]],
    retire_ids: set[str],
) -> dict[str, Any]:
    png_path = REPO / "public" / "assets" / slug / f"{slug}-chipset.png"
    ts_path = REPO / "src" / "assets" / f"{stem}Tileset.json"
    sh_path = REPO / "src" / "assets" / f"{stem}Sheet.json"
    pins_path = REPO / "tiledata" / slug / "bgen-v2-r14-pins.json"
    pins_path.parent.mkdir(parents=True, exist_ok=True)

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
    count = max([count0] + [t + 1 for t in own_cells.values()])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}
    raw_cells = 0

    def alloc_dedup(
        cell_im: Image.Image,
        is_pass: bool,
        layer_str: str,
        meta: dict[str, Any],
        unique_door_key: str | None = None,
    ) -> int:
        nonlocal count, raw_cells
        raw_cells += 1
        csha = hashlib.sha256(np.asarray(cell_im).tobytes()).hexdigest()[:24]
        if unique_door_key:
            key = f"{pfx}:v2r14:door:{unique_door_key}:{csha}"
        else:
            key = f"{pfx}:v2r14:cell:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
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

    new_kits: list[dict[str, Any]] = []
    new_kit_ids: set[str] = set()

    # 1) Curved Galleon Hull Parts (exact per-cell lower walkable deck vs upper solid hull/rail/prow)
    for gp in galleon_parts:
        im = Image.open(GALLEON_DIR / gp["file"]).convert("RGBA")
        why = OG.refusal(im, kind="structure", context="bundle")
        if why is not None:
            raise RuntimeError(f"ObjectGate refused {slug}/{gp['id']}: {why}")
        arr = np.asarray(im)
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        krows: list[dict[str, list[int]]] = []
        tags = list(dict.fromkeys([pfx, "building-gen-v2", "layered-2l", "modular-part", *gp["tags"]]))
        has_lo = False
        has_up = False
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell_arr = arr[ry*TILE_SIZE:(ry+1)*TILE_SIZE, rx*TILE_SIZE:(rx+1)*TILE_SIZE]
                a = cell_arr[:, :, 3]
                if (a == 0).all():
                    continue
                cell_im = Image.fromarray(cell_arr, "RGBA")
                full_opaque = bool((a == 255).all())
                is_pure_deck = full_opaque and set(map(tuple, cell_arr[:, :, :3].reshape(-1, 3).tolist())).issubset(DECK_RGB)
                is_walkable_deck = is_pure_deck or (gp["id"] == "pi-gal-bow-prow" and (ry, rx) in BOW_PROW_EXTRA_WALKABLE)
                if is_walkable_deck:
                    meta = {
                        "label": f"{gp['name']} 갑판({rx+1},{ry+1})",
                        "description": f"{gp['name']} 보행 가능 곡선 갑판 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "ground",
                        "passage": "passable",
                        "defaultLayer": "lower",
                        "tags": [*tags, "deck"],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    los[rx] = alloc_dedup(cell_im, True, "lower", meta)
                    has_lo = True
                else:
                    meta = {
                        "label": f"{gp['name']} 선체({rx+1},{ry+1})",
                        "description": f"{gp['name']} 곡선 선체·난간·선수상 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "building",
                        "passage": "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [*tags, gp["name"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    ups[rx] = alloc_dedup(cell_im, False, "upper", meta)
                    has_up = True
            krows.append({"tiles": los, "upperTiles": ups})
        new_kits.append({
            "id": gp["id"],
            "kind": "section",
            "name": gp["name"],
            "width": w,
            "height": h,
            "tileSize": TILE_SIZE,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{gp['name']} — 곡선 갤리온 선체 모듈 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID}).",
                "placementRules": "깊은 바다 위에 곡선 선체 모듈을 이어 갤리온 외곽을 조립한다. 내부 갑판 칸은 보행 가능(lower), 외곽 선체·난간·선수상은 막힘(upper)이다.",
                "tags": tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper"),
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })
        new_kit_ids.add(gp["id"])

    # 1b) East-facing Quarterdeck Bulkhead + East-billowing Sails
    for sp in galleon_super_parts:
        im = Image.open(sp["dir"] / sp["file"]).convert("RGBA")
        why = OG.refusal(im, kind="structure", context="bundle")
        if why is not None:
            raise RuntimeError(f"ObjectGate refused {slug}/{sp['id']}: {why}")
        w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
        layer_str = sp["layer"]
        walk_mode = sp["walkable"]
        tags = list(dict.fromkeys([pfx, "building-gen-v2", "layered-2l", "modular-part", *sp["tags"]]))
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx*TILE_SIZE, ry*TILE_SIZE, (rx+1)*TILE_SIZE, (ry+1)*TILE_SIZE))
                if not cell.getbbox():
                    continue
                cell_layer = layer_str
                if walk_mode == "all":
                    is_pass = True
                    cell_layer = "lower" if layer_str != "upper" else "upper"
                elif walk_mode == "none":
                    is_pass = False
                    cell_layer = "upper" if layer_str == "perCell" else layer_str
                elif walk_mode == "stair_n":
                    if rx == 1 and ry == 0:
                        is_pass = False
                        cell_layer = "upper"
                    else:
                        is_pass = True
                        cell_layer = "lower"
                elif walk_mode == "stair_s":
                    if rx == 0 and ry == 1:
                        is_pass = False
                        cell_layer = "upper"
                    else:
                        is_pass = True
                        cell_layer = "lower"
                elif walk_mode == "integrated_mast":
                    g_rows = set(sp.get("gunwale_rows", [3, 4]))
                    b_cols = set(sp.get("base_cols", [2, 3]))
                    if ry < min(g_rows):
                        # Over ocean above north gunwale
                        is_pass = False
                    elif ry in g_rows:
                        # Solid North Gunwale + Deadeyes
                        is_pass = False
                    elif ry < h - 1:
                        # Overhead billowing sail canopy above walkable deck!
                        is_pass = True
                    else:
                        # Waist centerline mast step + fife rail
                        is_pass = rx not in b_cols
                    cell_layer = "upper"
                elif walk_mode == "mast_base":
                    is_pass = not (ry == h - 1 and rx in sp.get("base_cols", [1]))
                elif walk_mode == "top_rows":
                    is_pass = ry < h - 1
                else:
                    is_pass = False
                is_door_cell = bool(
                    sp.get("door")
                    and sp["door"]["dx"] <= rx < sp["door"]["dx"] + sp["door"]["w"]
                    and sp["door"]["dy"] <= ry < sp["door"]["dy"] + sp["door"]["h"]
                )
                meta: dict[str, Any] = {
                    "label": f"{sp['name']} ({rx+1},{ry+1})",
                    "description": f"{sp['name']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "ground" if cell_layer == "lower" and is_pass else "building",
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": cell_layer,
                    "tags": [*tags, sp["name"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                }
                if cell_layer == "upper":
                    meta["layerBacking"] = "none"
                tid = alloc_dedup(
                    cell, is_pass, cell_layer, meta,
                    unique_door_key=f"{sp['id']}:{rx},{ry}" if is_door_cell else None,
                )
                if cell_layer == "lower":
                    los[rx] = tid
                else:
                    ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})
        parts_list = [{"id": "door", "kind": "entrance", **sp["door"], "note": "선장실 출입구"}] if sp.get("door") else []
        new_kits.append({
            "id": sp["id"],
            "kind": "section",
            "name": sp["name"],
            "width": w,
            "height": h,
            "tileSize": TILE_SIZE,
            "rows": krows,
            **({"parts": parts_list} if parts_list else {}),
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{sp['name']} — 동향 갤리온 전용 조립식 모듈 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID}).",
                "placementRules": "오른쪽(동쪽)을 바라보는 곡선 갤리온 갑판의 선미 쿼터덱 격벽·계단·동향 돛을 조립한다.",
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
        new_kit_ids.add(sp["id"])

    # 2) TRUE 2-Layer building-gen-v2 Modular Parts & Compounds
    for base_dir, parts, comps in layered_batches:
        # 2a) Individual 2-Layer Parts (`lower` intact bases + `upper` transparent overlays)
        for p in parts:
            im = Image.open(base_dir / p["file"]).convert("RGBA")
            why = OG.refusal(im, kind="structure", context="bundle")
            if why is not None:
                raise RuntimeError(f"ObjectGate refused {slug}/{p['id']}: {why}")
            w, h = im.width // TILE_SIZE, im.height // TILE_SIZE
            layer_str = p["layer"]
            is_pass = not p["solid"]
            tags = list(dict.fromkeys([
                pfx, "building-gen", "building-gen-v2", "layered-2l", "modular-part", "building", p["role"], *p["tags"]
            ]))
            krows: list[dict[str, list[int]]] = []
            for ry in range(h):
                los = [-1] * w
                ups = [-1] * w
                for rx in range(w):
                    cell = im.crop((rx*TILE_SIZE, ry*TILE_SIZE, (rx+1)*TILE_SIZE, (ry+1)*TILE_SIZE))
                    if not cell.getbbox():
                        continue
                    cell_full_opaque = bool((np.asarray(cell)[:, :, 3] == 255).all())
                    eff_layer = "upper" if (layer_str == "lower" and not cell_full_opaque) else layer_str
                    meta: dict[str, Any] = {
                        "label": f"{p['name']} ({rx+1},{ry+1})",
                        "description": f"building-gen-v2 2-Layer 모듈 파츠({eff_layer}) (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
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
                        los[rx] = tid
                    else:
                        ups[rx] = tid
                krows.append({"tiles": los, "upperTiles": ups})
            parts_list = (
                [{"id": "door", "kind": "entrance", **p["door"], "note": "출입구"}]
                if p.get("door") else []
            )
            new_kits.append({
                "id": p["id"],
                "kind": "section",
                "name": p["name"],
                "width": w,
                "height": h,
                "tileSize": TILE_SIZE,
                "rows": krows,
                **({"parts": parts_list} if parts_list else {}),
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"building-gen-v2 2-Layer 조립식 파츠({layer_str}): {p['name']} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                    "placementRules": "lower 본체 파츠(평지붕·외벽) 위에 upper 투명 오버레이 파츠(창·문·천창·사다리·설비)를 겹쳐 임의 폭 건물을 2-Layer로 조립한다.",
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
            new_kit_ids.add(p["id"])

        # 2b) TRUE 2-Layer Assembled Compounds (`lower.png` -> tiles, `upper.png` -> upperTiles, 100% tile-dedup!)
        for c in comps:
            lo_im = Image.open(base_dir / c["dir"] / "lower.png").convert("RGBA")
            up_im = Image.open(base_dir / c["dir"] / "upper.png").convert("RGBA")
            fl_im = Image.open(base_dir / c["dir"] / "flat.png").convert("RGBA")
            why = OG.refusal(fl_im, kind="structure", context="bundle")
            if why is not None:
                raise RuntimeError(f"ObjectGate refused {slug}/{c['id']}: {why}")
            assert lo_im.size == up_im.size == fl_im.size
            comp_check = Image.alpha_composite(lo_im, up_im)
            assert np.array_equal(np.asarray(comp_check), np.asarray(fl_im)), f"{c['id']}: pixelDiff != 0!"
            w, h = fl_im.width // TILE_SIZE, fl_im.height // TILE_SIZE
            door = c["door"]
            tags = list(dict.fromkeys([
                pfx, "building-gen", "building-gen-v2", "layered-2l", "modular-compound", "building", f"tier:{c['tier']}", c["tier"],
            ]))
            krows = []
            for ry in range(h):
                los = [-1] * w
                ups = [-1] * w
                for rx in range(w):
                    lcell = lo_im.crop((rx*TILE_SIZE, ry*TILE_SIZE, (rx+1)*TILE_SIZE, (ry+1)*TILE_SIZE))
                    ucell = up_im.crop((rx*TILE_SIZE, ry*TILE_SIZE, (rx+1)*TILE_SIZE, (ry+1)*TILE_SIZE))
                    is_door = bool(door["dx"] <= rx < door["dx"] + door["w"] and door["dy"] <= ry < door["dy"] + door["h"])
                    lhas = bool(lcell.getbbox())
                    uhas = bool(ucell.getbbox())
                    l_opaque = lhas and bool((np.asarray(lcell)[:, :, 3] == 255).all())
                    if lhas and l_opaque:
                        # True 2-Layer RPG Maker cell: 100% opaque base on lower, transparent overlay on upper!
                        lmeta = {
                            "label": f"{c['name']} 하층({rx+1},{ry+1})",
                            "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": [*tags, c["name"]],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        los[rx] = alloc_dedup(lcell, False, "lower", lmeta, unique_door_key=f"{c['id']}:L:{rx},{ry}" if is_door else None)
                        if uhas:
                            umeta = {
                                "label": f"{c['name']} 상층({rx+1},{ry+1})",
                                "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                                "role": "building",
                                "passage": "passable",
                                "defaultLayer": "upper",
                                "layerBacking": "none",
                                "tags": [*tags, c["name"]],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                            }
                            ups[rx] = alloc_dedup(ucell, True, "upper", umeta)
                    elif lhas or uhas:
                        # Exterior silhouette cell with transparent margin -> composite onto upper so ground peeks through cleanly!
                        merged = Image.alpha_composite(lcell, ucell) if (lhas and uhas) else (lcell if lhas else ucell)
                        is_top_overhang = (ry == 0 and not is_door)
                        umeta = {
                            "label": f"{c['name']} 외곽({rx+1},{ry+1})",
                            "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building",
                            "passage": "passable" if is_top_overhang else "solid",
                            "defaultLayer": "upper",
                            "layerBacking": "none",
                            "tags": [*tags, c["name"]],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        ups[rx] = alloc_dedup(
                            merged, is_top_overhang, "upper", umeta,
                            unique_door_key=f"{c['id']}:U:{rx},{ry}" if is_door else None,
                        )
                krows.append({"tiles": los, "upperTiles": ups})
            new_kits.append({
                "id": c["id"],
                "kind": "section",
                "name": c["name"],
                "width": w,
                "height": h,
                "tileSize": TILE_SIZE,
                "rows": krows,
                "parts": [{"id": "door", "kind": "entrance", **door, "note": "출입구"}],
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{c['desc']} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                    "placementRules": "building-gen-v2 진정한 2-Layer 조립식 건물이다. 남향 출입구 아래 접근칸을 보행 바닥에 연결한다.",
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
            new_kit_ids.add(c["id"])

    # Paint pin-safe atlas
    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, max(sheet0.height, rows_n * TILE_SIZE)), (0, 0, 0, 0))
    out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (slot_tid % cols) * TILE_SIZE, (slot_tid // cols) * TILE_SIZE
        out_sheet.paste(Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    all_own_tids = set(own_cells.values())
    pin_diffs = 0
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        cx, cy = (tid_chk % cols) * TILE_SIZE, (tid_chk // cols) * TILE_SIZE
        if cy + TILE_SIZE <= before_arr.shape[0]:
            if not np.array_equal(
                before_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
                after_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
            ):
                pin_diffs += 1
    assert pin_diffs == 0, f"{slug}: pin_diffs={pin_diffs} != 0"

    for key_name, default_val in (("passability", PASS), ("priority", "lower"), ("terrain", 0), ("tileMeta", None)):
        arr_list = list(ts[key_name])
        while len(arr_list) < count:
            arr_list.append(dict(default_val) if isinstance(default_val, dict) else default_val)
        ts[key_name] = arr_list

    for slot_tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][slot_tid] = pobj
        ts["priority"][slot_tid] = prio
        ts["terrain"][slot_tid] = 0
        ts["tileMeta"][slot_tid] = mobj

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count

    kept_kits: list[dict[str, Any]] = []
    retired: list[str] = []
    for k in ts.get("structureKits", []):
        kid = str(k.get("id", ""))
        if kid in new_kit_ids:
            continue
        if kid in retire_ids:
            k_copy = dict(k)
            ai_copy = dict(k_copy.get("ai") or {})
            ai_copy["supersededBy"] = "building-gen-v2"
            k_copy["ai"] = ai_copy
            kept_kits.append(k_copy)
            retired.append(kid)
        else:
            kept_kits.append(k)
    ts["structureKits"] = kept_kits + new_kits

    old_ts_text = ts_path.read_text(encoding="utf-8") if ts_path.is_file() else ""
    new_ts_text = json.dumps(ts, ensure_ascii=False, indent=2) + "\n"
    sheet_changed = not np.array_equal(before_arr, after_arr)
    if sheet_changed or new_ts_text != old_ts_text:
        out_sheet.save(png_path, optimize=True)
        ts_path.write_text(new_ts_text, encoding="utf-8")
        if sh_path.is_file():
            sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
        pins_path.write_text(json.dumps({"version": 1, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    unique_n = len(mine)
    saving_pct = (1.0 - unique_n / max(1, raw_cells)) * 100.0
    print(
        f"[bake-v2] {slug}: count {count0} -> {count} (+{count - count0} tiles), "
        f"kits +{len(new_kits)}, raw_cells={raw_cells}, unique={unique_n} (dedup -{saving_pct:.1f}%), "
        f"retired={len(retired)}, pin_diffs={pin_diffs}, wrote={sheet_changed or new_ts_text != old_ts_text}"
    )
    return {"slug": slug, "count0": count0, "count": count, "kits": len(new_kits), "raw": raw_cells, "unique": unique_n, "savingPct": round(saving_pct, 1), "retired": len(retired)}


def main() -> None:
    write_waiver()
    old_scab_v1 = {
        "pi-ship-stern-cabin", "pi-ship-hull-corner-sw", "pi-ship-hull-corner-se",
        "pi-ship-bulwark-w", "pi-ship-bulwark-e", "pi-ship-bow-prow",
        "pi-ship-mainmast-sail", "pi-ship-rigging-shroud",
        "pi-qd-bulk-mA", "pi-qd-bulk-window", "pi-gal-shroud-n",
        "pi-scab-roof-l", "pi-scab-roof-mA", "pi-scab-roof-mB", "pi-scab-roof-r",
        "pi-scab-wall-l", "pi-scab-wall-mA", "pi-scab-wall-mB", "pi-scab-wall-r",
        "pi-scab-bay-window", "pi-scab-bay-door", "pi-scab-bay-porthole",
        "pi-scab-compact-5x6", "pi-scab-standard-7x6", "pi-scab-galleon-9x6",
    }
    old_rfp_v1 = {
        "mc-roof-stairwell-penthouse",
        "mc-rfp-roof-l", "mc-rfp-roof-mA", "mc-rfp-roof-mB", "mc-rfp-roof-r",
        "mc-rfp-wall-l", "mc-rfp-wall-mA", "mc-rfp-wall-mB", "mc-rfp-wall-r",
        "mc-rfp-bay-door", "mc-rfp-bay-window", "mc-rfp-ladder-overlay",
        "mc-rfp-compact-4x4", "mc-rfp-standard-5x4", "mc-rfp-utility-7x4",
    }
    old_poj_v1 = {
        "mc-kr-pojangmacha-stall",
        "mc-poj-roof-l", "mc-poj-roof-mA", "mc-poj-roof-mB", "mc-poj-roof-r",
        "mc-poj-bay-l", "mc-poj-bay-odeng", "mc-poj-bay-grill", "mc-poj-bay-curtain", "mc-poj-bay-r",
        "mc-poj-cart-3x3", "mc-poj-stall-4x3", "mc-poj-row-6x3",
    }
    reports = [
        bake_world(
            stem="pirateIsles",
            slug="pirate-isles",
            pfx="pi",
            themes_ko=["해적", "열대 섬", "항구", "선상", "갤리온"],
            galleon_parts=GALLEON_PARTS,
            galleon_super_parts=GALLEON_SUPER_PARTS,
            layered_batches=[(SCAB2_DIR, SCAB2_PARTS, SCAB2_COMPOUNDS)],
            retire_ids=old_scab_v1,
        ),
        bake_world(
            stem="modernCampus",
            slug="modern-campus",
            pfx="mc",
            themes_ko=["현대 학교", "캠퍼스", "옥상"],
            galleon_parts=[],
            galleon_super_parts=[],
            layered_batches=[(RFP2_DIR, RFP2_PARTS, RFP2_COMPOUNDS)],
            retire_ids=old_rfp_v1,
        ),
        bake_world(
            stem="modernCity",
            slug="modern-city",
            pfx="mc",
            themes_ko=["현대 도시", "서울", "밤거리", "옥상"],
            galleon_parts=[],
            galleon_super_parts=[],
            layered_batches=[
                (RFP2_DIR, RFP2_PARTS, RFP2_COMPOUNDS),
                (POJ2_DIR, POJ2_PARTS, POJ2_COMPOUNDS),
            ],
            retire_ids=old_rfp_v1 | old_poj_v1,
        ),
    ]
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
