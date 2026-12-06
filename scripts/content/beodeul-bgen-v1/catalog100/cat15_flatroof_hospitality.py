#!/usr/bin/env python3
"""Category 15 (`cat15_flatroof_hospitality` — 평지붕 여관·카페·온천·사교관 10종) Builder.

Built strictly to `building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`) and the #026
clean flat-roof & stepped-mass aesthetic:
- Authors 8 verified `c15_*` hospitality flat-roof parts locked to the 91-color
  `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`):
    1. `c15_bath_steam_dome_4x2`      — Low ribbed copper/marble thermal bathhouse oculus dome + gentle steam
    2. `c15_roof_steam_vent_1x2`      — Brass/stone thermal chimney vent emitting light steam wisps
    3. `c15_sign_bath_wave_1x1`       — Hanging bathhouse sign with blue/teal/gold water-wave emblem
    4. `c15_sign_teacup_1x1`          — Hanging teahouse lantern sign with porcelain cup & tea leaf
    5. `c15_sign_music_note_1x1`      — Hanging bard/salon golden lyre & note shield sign
    6. `c15_addon_bistro_awning_2x1`  — Warm burgundy & cream striped cafe/bistro wall canopy trim
    7. `c15_addon_lantern_string_2x1` — Subtle warm overhead festival lantern garland along eave/parapet
    8. `c15_slab_marble_1x1`          — Palatial coffered ivory-marble flat-roof paving slab (opaque lower)

- Assembles 10 dramatically diverse flat-roof hospitality & social silhouettes (`cat: "town"`):
    1. `c15_sunlit_wine_bistro`     (11x9)  — 2단 평지붕 와인 비스트로
    2. `c15_marble_grand_bathhouse` (14x10) — 백대리석 평지붕 대온천·공중목욕탕 (Featured GIF)
    3. `c15_canal_timber_teahouse`  (9x8)   — 운하변 목조 평지붕 찻집
    4. `c15_hplan_travelers_hostel` (14x10) — H자 평지붕 여행자 숙소
    5. `c15_narrow_3f_brick_pub`    (6x11)  — 협소 3층 적벽돌 평지붕 선술집
    6. `c15_pergola_rooftop_cafe`   (11x9)  — 평지붕 페르골라 전망 카페
    7. `c15_marble_opera_salon`     (14x10) — 평지붕 백대리석 사교·연주회관
    8. `c15_lplan_bards_tavern`     (12x9)  — L자 단차 평지붕 음유시인 주점
    9. `c15_alpine_hearth_lodge`    (10x8)  — 산장풍 평지붕 벽난로 여관
   10. `c15_twin_wing_carriage_inn` (15x10) — 쌍날개 평지붕 마차 대여관
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat15_flatroof_hospitality"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_BLUE_MD = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_STEAM_BL = pal_color("#cbc6e5")
C_STEAM_LT = pal_color("#ccc7e6")
C_WHITE = pal_color("#f7fdff")

C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_IRON_2 = pal_color("#4b4b52")
C_SLATE_2 = pal_color("#5a5b62")
C_PAT_MD = pal_color("#5b6667")
C_GREY_MD = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_ASHLAR_SHD = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_MD = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")

C_PLASTER_SHD = pal_color("#867972")
C_PLASTER_DK = pal_color("#9a8c81")
C_PLASTER_MD = pal_color("#c8b5a8")
C_WARM_LT = pal_color("#e5d4c3")
C_IVORY = pal_color("#ebd5c5")
C_PEARL = pal_color("#f4ddcc")

C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_GRN_0 = pal_color("#3f723e")
C_GRN_1 = pal_color("#618c3b")
C_GRN_2 = pal_color("#729c44")
C_GRN_HI = pal_color("#8bb14e")

C_RED_0 = pal_color("#341826")
C_RED_1 = pal_color("#502120")
C_RED_2 = pal_color("#6b2c2b")
C_RED_3 = pal_color("#793130")
C_RED_4 = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#573921")
C_WOOD_4 = pal_color("#653f23")
C_WOOD_5 = pal_color("#744c2a")
C_WOOD_6 = pal_color("#885a26")
C_WOOD_7 = pal_color("#ae6930")
C_AMBER = pal_color("#c97a33")
C_WOOD_HI = pal_color("#c69250")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")

COMMON_HOSPITALITY_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "파라펫",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "hospitality",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.arr = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.arr[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Flat roof slab tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent edges for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 NEW HOSPITALITY FLAT-ROOF PARTS (`c15_*`)
# =============================================================================


def _build_slab_marble_1x1() -> Image.Image:
    """`c15_slab_marble_1x1`: Coffered royal ivory & pearl marble flat-roof paving slab (`1x1`, opaque)."""
    cv = GridCanvas(1, 1)
    cv.rect(0, 0, 15, 15, C_CREAM)
    # Subtle warm ivory & pearl marble ashlar blocks (top course y=0..7, bottom course y=8..15)
    cv.rect(1, 1, 9, 6, C_IVORY)
    cv.rect(11, 1, 15, 6, C_PEARL)
    cv.rect(0, 9, 4, 14, C_PEARL)
    cv.rect(6, 9, 14, 14, C_CREAM)
    # Delicate diagonal pale marble veining
    for vx, vy in ((3, 2), (4, 3), (5, 3), (12, 4), (13, 5), (8, 11), (9, 12), (10, 12)):
        cv.px(vx, vy, C_ASHLAR_B)
    for vx, vy in ((2, 2), (3, 1), (7, 10), (8, 10), (1, 10)):
        cv.px(vx, vy, C_WHITE)
    # Crisp sunlit bevels & fine limestone mortar seams
    cv.hline(0, 15, 0, C_WHITE)
    cv.hline(0, 15, 7, C_STONE_MD)
    cv.hline(0, 15, 8, C_WHITE)
    cv.hline(0, 15, 15, C_STONE_MD)
    cv.vline(10, 0, 7, C_STONE_MD)
    cv.vline(11, 1, 6, C_WHITE)
    cv.vline(5, 8, 15, C_STONE_MD)
    cv.vline(6, 9, 14, C_WHITE)
    cv.px(10, 7, C_MORTAR)
    cv.px(5, 15, C_MORTAR)
    return cv.to_opaque_image()


def _build_bath_steam_dome_4x2() -> Image.Image:
    """`c15_bath_steam_dome_4x2`: Low ribbed copper & marble thermal bathhouse oculus dome + steam (`4x2`)."""
    cv = GridCanvas(4, 2)  # 64x32

    cx = 31.5
    # 1. Elliptical rooftop contact shadow & molded white-marble drum base (x=4..60, y=21..30)
    for y in range(21, 31):
        ry_frac = (y - 21) / 9.0
        half_w = 25.5 + 1.5 * math.sin(ry_frac * math.pi * 0.6)
        xl = max(3, int(round(cx - half_w)))
        xr = min(60, int(round(cx + half_w)))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1.0, float(xr - xl))
            if y == 30:
                if xl + 2 <= x <= xr:
                    cv.px(x, y, C_IRON_0)
            elif y == 29:
                cv.px(x, y, C_IRON_1 if u > 0.72 else C_STONE_MD)
            elif y in (21, 27):
                # Molded marble drum upper & lower cornices
                c = C_WHITE if u < 0.35 else (C_CREAM if u < 0.72 else C_STONE_MD)
                cv.px(x, y, c)
            elif y == 28:
                c = C_IVORY if u < 0.45 else (C_ASHLAR_A if u < 0.78 else C_SLATE_LT)
                cv.px(x, y, c)
            else:
                # Drum wall (y=22..26) with rhythmic thermal clerestory slit windows
                rel_x = x - 8
                in_win = (23 <= y <= 25) and (0 <= rel_x < 48) and (rel_x % 8 in (2, 3, 4))
                if x in (xl, xr):
                    c = C_STONE_MD if x == xl else C_IRON_1
                elif in_win:
                    c = C_TEAL_HI if y == 23 else (C_GOLD_SOFT if y == 24 else C_GOLD)
                elif rel_x % 8 == 0:
                    c = C_WHITE if u < 0.5 else C_ASHLAR_B
                else:
                    c = C_PEARL if u < 0.32 else (C_CREAM if u < 0.68 else C_ASHLAR_SHD)
                cv.px(x, y, c)

    # 2. Low 3/4 Roman thermal dome shell in verdigris-copper & gilded bronze ribs (y=8..20)
    rib_angles = (-0.72, -0.36, 0.0, 0.36, 0.72)
    for y in range(8, 21):
        t = (y - 8) / 12.0  # 0 at oculus rim (y=8), 1 at drum cornice (y=20)
        # True 3/4 broad elliptical dome curve (broad horizontal crown, never a pointy triangle!)
        half_w = 9.5 + 16.0 * math.pow(t, 0.68)
        xl = max(5, int(round(cx - half_w)))
        xr = min(58, int(round(cx + half_w)))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, half_w)  # -1..+1
            is_rib = any(abs(nx - ra) < 0.055 for ra in rib_angles)
            if y == 20:
                c = C_GOLD_SOFT if nx < -0.15 else (C_GOLD if nx < 0.45 else C_WOOD_6)
            elif x == xl:
                c = C_CREAM if y < 15 else C_PAT_MD
            elif x == xr:
                c = C_IRON_0
            elif is_rib:
                c = C_GOLD_SOFT if nx < 0.1 else (C_GOLD if nx < 0.55 else C_WOOD_6)
            else:
                # Sunlit verdigris-teal & slate-copper dome plating
                if nx < -0.35:
                    c = C_TEAL_HI if (x + y) % 3 != 0 else C_PAT_MD
                elif nx < 0.15:
                    c = C_PAT_MD if (x + y) % 2 == 0 else C_GRN_1
                elif nx < 0.58:
                    c = C_TEAL_DK if (x + y) % 2 == 0 else C_SLATE_2
                else:
                    c = C_SLATE_DK if y > 13 else C_TEAL_DK
            cv.px(x, y, c)

    # 3. Raised gilded-stone central oculus ring & steaming turquoise thermal aperture (x=22..41, y=6..11)
    oc_cy = 8.5
    for y in range(6, 12):
        for x in range(21, 43):
            dx = (x - cx) / 9.8
            dy = (y - oc_cy) / 2.6
            d = math.hypot(dx, dy)
            if d <= 1.08:
                if d >= 0.76:
                    # Gilded marble oculus collar
                    c = C_GOLD_SOFT if dy < 0 else (C_GOLD if dx < 0.3 else C_WOOD_7)
                else:
                    # Shimmering aqua/steam-lit thermal bath glow inside oculus
                    c = C_WHITE if (dx < -0.1 and dy < 0.1) else (C_TEAL_HI if dy > 0 else C_STEAM_BL)
                cv.px(x, y, c)

    # 4. Gentle rising white & pale-lilac thermal steam wisps curling above oculus (y=0..7)
    steam_wisps = [
        # Left plume
        (25, 6, C_WHITE), (26, 6, C_STEAM_LT), (24, 5, C_WHITE), (25, 5, C_CREAM),
        (23, 4, C_STEAM_BL), (24, 4, C_WHITE), (24, 3, C_STEAM_LT), (25, 2, C_WHITE), (26, 1, C_STEAM_BL),
        # Center main plume
        (30, 6, C_WHITE), (31, 6, C_WHITE), (32, 6, C_STEAM_LT),
        (29, 5, C_STEAM_LT), (30, 5, C_WHITE), (31, 5, C_WHITE), (33, 5, C_STEAM_BL),
        (30, 4, C_WHITE), (31, 4, C_CREAM), (32, 4, C_WHITE),
        (31, 3, C_WHITE), (32, 3, C_STEAM_LT), (33, 2, C_WHITE), (32, 1, C_STEAM_BL), (31, 0, C_WHITE),
        # Right plume
        (36, 6, C_WHITE), (37, 6, C_STEAM_BL), (37, 5, C_WHITE), (38, 5, C_STEAM_LT),
        (38, 4, C_WHITE), (39, 3, C_STEAM_BL), (38, 2, C_STEAM_LT),
    ]
    for sx, sy, sc in steam_wisps:
        cv.px(sx, sy, sc)

    return cv.to_overlay_image()


def _build_roof_steam_vent_1x2() -> Image.Image:
    """`c15_roof_steam_vent_1x2`: Brass & dressed-stone thermal chimney vent emitting light steam (`1x2`)."""
    cv = GridCanvas(1, 2)  # 16x32

    # Rooftop shadow & dressed limestone curb (x=3..13, y=25..29)
    cv.hline(4, 13, 29, C_IRON_0)
    cv.vline(13, 26, 29, C_IRON_0)
    cv.rect(3, 25, 12, 28, C_ASHLAR_A)
    cv.hline(3, 12, 25, C_WHITE)
    cv.vline(3, 25, 28, C_CREAM)
    cv.hline(3, 12, 28, C_SLATE_2)
    cv.vline(12, 26, 28, C_SLATE_2)

    # Cylindrical riveted brass/copper thermal flue pipe (x=5..10, y=14..24)
    for y in range(14, 25):
        cv.px(5, y, C_IRON_1)
        cv.px(6, y, C_GOLD_SOFT if y != 19 else C_WOOD_6)
        cv.px(7, y, C_GOLD if y != 19 else C_WOOD_5)
        cv.px(8, y, C_AMBER if y != 19 else C_WOOD_4)
        cv.px(9, y, C_WOOD_5)
        cv.px(10, y, C_IRON_0)

    # Open louver gap (y=12..13) + conical brass rain-cap hood (x=3..12, y=9..11)
    cv.rect(6, 12, 9, 13, C_IRON_1)
    cv.px(7, 12, C_STEAM_LT)
    cv.px(8, 13, C_TEAL_HI)

    cv.hline(6, 9, 9, C_GOLD_SOFT)
    cv.hline(4, 11, 10, C_GOLD)
    cv.px(4, 10, C_WHITE)
    cv.hline(3, 12, 11, C_WOOD_6)
    cv.px(3, 11, C_GOLD_SOFT)
    cv.px(12, 11, C_IRON_0)

    # Gentle rising thermal steam puffs (y=1..8)
    wisps = [
        (5, 8, C_WHITE), (6, 8, C_STEAM_LT), (10, 8, C_STEAM_BL),
        (6, 7, C_WHITE), (7, 7, C_CREAM), (9, 7, C_WHITE),
        (7, 6, C_STEAM_LT), (8, 6, C_WHITE),
        (6, 5, C_WHITE), (7, 5, C_STEAM_BL),
        (7, 4, C_WHITE), (8, 4, C_STEAM_LT),
        (8, 3, C_WHITE), (9, 2, C_STEAM_BL), (8, 1, C_WHITE),
    ]
    for sx, sy, sc in wisps:
        cv.px(sx, sy, sc)

    return cv.to_overlay_image()


def _paint_sign_bracket(cv: GridCanvas) -> None:
    """Crisp wrought-iron & brass hanging tavern/salon bracket across top of `1x1` cell."""
    cv.hline(1, 14, 1, C_IRON_0)
    cv.hline(2, 13, 2, C_IRON_2)
    cv.px(1, 0, C_IRON_0)
    cv.px(1, 2, C_IRON_0)
    cv.px(14, 1, C_GOLD)
    cv.px(4, 3, C_GOLD_SOFT)
    cv.px(11, 3, C_GOLD_SOFT)
    # Wall drop shadow for 3x4..13x13 plaque
    cv.hline(3, 14, 14, C_IRON_0)
    cv.vline(14, 5, 14, C_IRON_0)


def _build_sign_bath_wave_1x1() -> Image.Image:
    """`c15_sign_bath_wave_1x1`: Hanging bathhouse sign with blue/teal/gold water-wave & steam emblem (`1x1`)."""
    cv = GridCanvas(1, 1)
    _paint_sign_bracket(cv)

    # Gilded marble-bordered plaque (x=2..13, y=4..13)
    cv.rect(2, 4, 13, 13, C_NAVY_1)
    cv.hline(2, 13, 4, C_GOLD_SOFT)
    cv.hline(2, 13, 13, C_WOOD_6)
    cv.vline(2, 4, 13, C_GOLD)
    cv.vline(13, 4, 13, C_WOOD_5)

    # Rising white steam curls in upper field (y=5..8)
    for sx, sy, sc in (
        (5, 6, C_WHITE), (5, 7, C_STEAM_LT), (6, 5, C_STEAM_BL),
        (8, 6, C_WHITE), (8, 7, C_WHITE), (9, 5, C_STEAM_LT),
        (11, 6, C_STEAM_BL), (10, 7, C_WHITE),
    ):
        cv.px(sx, sy, sc)

    # Shimmering azure & turquoise cresting bath waves (x=3..12, y=9..12)
    cv.hline(3, 12, 10, C_TEAL_HI)
    cv.hline(3, 12, 11, C_BLUE_HI)
    cv.hline(3, 12, 12, C_BLUE_MD)
    # White wave crests & golden basin accent
    for wx in (4, 5, 8, 9, 11):
        cv.px(wx, 9, C_WHITE if wx in (4, 8) else C_STEAM_LT)
    cv.hline(4, 11, 12, C_GOLD)

    return cv.to_overlay_image()


def _build_sign_teacup_1x1() -> Image.Image:
    """`c15_sign_teacup_1x1`: Hanging teahouse lantern sign with ivory teacup & green tea leaf (`1x1`)."""
    cv = GridCanvas(1, 1)
    _paint_sign_bracket(cv)

    # Warm seasoned-oak & deep-crimson lacquer teahouse board (x=2..13, y=4..13)
    cv.rect(2, 4, 13, 13, C_RED_0)
    cv.rect(3, 5, 12, 12, C_RED_1)
    cv.hline(2, 13, 4, C_WOOD_HI)
    cv.hline(2, 13, 13, C_WOOD_2)
    cv.vline(2, 4, 13, C_WOOD_7)
    cv.vline(13, 4, 13, C_WOOD_2)

    # Delicate tea steam wisp (y=5..7)
    cv.px(7, 5, C_STEAM_LT)
    cv.px(6, 6, C_WHITE)
    cv.px(8, 6, C_CREAM)

    # Ivory porcelain teacup bowl (x=5..9, y=8..10) + handle (x=10, y=8..9) + saucer (x=4..10, y=11)
    cv.rect(5, 8, 9, 10, C_WHITE)
    cv.vline(9, 8, 10, C_CREAM)
    cv.hline(6, 8, 10, C_CREAM)
    cv.px(10, 8, C_WHITE)
    cv.px(10, 9, C_ASHLAR_B)
    cv.hline(4, 10, 11, C_GOLD_SOFT)
    # Emerald tea leaf accent at top-right (x=10..11, y=5..6)
    cv.px(10, 6, C_GRN_HI)
    cv.px(11, 5, C_GRN_2)
    cv.px(11, 6, C_GRN_1)

    return cv.to_overlay_image()


def _build_sign_music_note_1x1() -> Image.Image:
    """`c15_sign_music_note_1x1`: Hanging bard/salon shield sign with golden lyre & music note (`1x1`)."""
    cv = GridCanvas(1, 1)
    _paint_sign_bracket(cv)

    # Royal midnight-indigo shield plaque with gilded frame (x=2..13, y=4..13)
    cv.rect(2, 4, 13, 12, C_NAVY_0)
    cv.hline(3, 12, 13, C_NAVY_0)
    cv.rect(3, 5, 12, 11, C_INDIGO)
    cv.hline(2, 13, 4, C_GOLD_SOFT)
    cv.vline(2, 5, 11, C_GOLD)
    cv.vline(13, 5, 11, C_WOOD_6)
    cv.px(3, 12, C_GOLD)
    cv.px(12, 12, C_WOOD_6)
    cv.hline(4, 11, 13, C_WOOD_6)

    # Gleaming golden classical lyre emblem (x=5..10, y=6..11)
    # Curved horns
    cv.vline(5, 6, 9, C_GOLD_SOFT)
    cv.vline(10, 6, 9, C_GOLD)
    cv.px(4, 6, C_WHITE)
    cv.px(11, 6, C_GOLD_SOFT)
    # Crossbar & golden strings
    cv.hline(5, 10, 6, C_GOLD)
    cv.vline(7, 7, 10, C_WHITE)
    cv.vline(8, 7, 10, C_GOLD_SOFT)
    # Soundbox base
    cv.hline(6, 9, 10, C_GOLD)
    cv.hline(6, 9, 11, C_AMBER)

    return cv.to_overlay_image()


def _build_addon_bistro_awning_2x1() -> Image.Image:
    """`c15_addon_bistro_awning_2x1`: Warm burgundy & sunlit-cream striped 3/4 cafe canopy (`2x1`)."""
    cv = GridCanvas(2, 1)  # 32x16

    # Forged iron & brass wall-mounting bar (x=1..30, y=1..2)
    cv.hline(1, 30, 1, C_IRON_1)
    cv.hline(2, 29, 2, C_GOLD)

    # Sloped 3/4 striped canvas canopy (x=1..30, y=3..10) — alternating 4px burgundy & cream stripes!
    for y in range(3, 11):
        for x in range(1, 31):
            stripe = ((x - 1) // 4) % 2
            if x in (1, 30):
                c = C_WOOD_2 if x == 30 else C_RED_3
            elif stripe == 0:
                c = C_RED_HI if y <= 6 else (C_RED_4 if y <= 8 else C_RED_2)
            else:
                c = C_WHITE if y <= 5 else (C_PEARL if y <= 8 else C_WARM_LT)
            cv.px(x, y, c)

    # Scalloped front valance trim (y=11..12) + crisp cast shadow on wall below (y=13..14)
    cv.hline(1, 30, 11, C_GOLD_SOFT)
    for x in range(1, 31):
        stripe = ((x - 1) // 4) % 2
        in_scallop = (x - 1) % 4 in (1, 2)
        if in_scallop:
            cv.px(x, 12, C_RED_3 if stripe == 0 else C_IVORY)
            cv.px(x, 13, C_IRON_0)
            cv.px(x, 14, C_IRON_1)
        else:
            cv.px(x, 12, C_IRON_0)
            cv.px(x, 13, C_IRON_1)

    return cv.to_overlay_image()


def _build_addon_lantern_string_2x1() -> Image.Image:
    """`c15_addon_lantern_string_2x1`: Subtle warm festival lantern garland swagged along eave (`2x1`)."""
    cv = GridCanvas(2, 1)  # 32x16

    # Gentle catenary wrought-iron wire across x=0..31, y=2..5
    for x in range(32):
        sag = int(round(2.6 * math.sin((x / 31.0) * math.pi)))
        wy = 2 + sag
        cv.px(x, wy, C_IRON_0)
        if x in (0, 31):
            cv.px(x, wy - 1, C_GOLD)

    # 4 warm glowing paper/glass festival lanterns suspended from the cord
    lantern_xs = (4, 11, 19, 26)
    for lx in lantern_xs:
        sag = int(round(2.6 * math.sin(((lx + 1) / 31.0) * math.pi)))
        top_y = 3 + sag
        # Top crimson/iron cap
        cv.hline(lx, lx + 2, top_y, C_RED_3)
        # Warm glowing amber/gold lantern body (3x4)
        cv.rect(lx, top_y + 1, lx + 2, top_y + 3, C_GOLD)
        cv.px(lx + 1, top_y + 1, C_WHITE)
        cv.px(lx + 1, top_y + 2, C_GOLD_SOFT)
        cv.px(lx + 2, top_y + 3, C_AMBER)
        # Bottom brass tassel & subtle wall shadow pixel
        cv.hline(lx, lx + 2, top_y + 4, C_RED_2)
        cv.px(lx + 1, top_y + 5, C_GOLD)
        cv.px(lx + 3, top_y + 3, C_IRON_0)

    return cv.to_overlay_image()


def author_c15_parts() -> list[Path]:
    """Author and strictly validate all 8 `c15_*` hospitality flat-roof parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_build_slab_marble_1x1(), PARTS_DIR / "c15_slab_marble_1x1.png", check_dark0=True),
        save_verified_part(_build_bath_steam_dome_4x2(), PARTS_DIR / "c15_bath_steam_dome_4x2.png"),
        save_verified_part(_build_roof_steam_vent_1x2(), PARTS_DIR / "c15_roof_steam_vent_1x2.png"),
        save_verified_part(_build_sign_bath_wave_1x1(), PARTS_DIR / "c15_sign_bath_wave_1x1.png"),
        save_verified_part(_build_sign_teacup_1x1(), PARTS_DIR / "c15_sign_teacup_1x1.png"),
        save_verified_part(_build_sign_music_note_1x1(), PARTS_DIR / "c15_sign_music_note_1x1.png"),
        save_verified_part(_build_addon_bistro_awning_2x1(), PARTS_DIR / "c15_addon_bistro_awning_2x1.png"),
        save_verified_part(_build_addon_lantern_string_2x1(), PARTS_DIR / "c15_addon_lantern_string_2x1.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE FLAT-ROOF HOSPITALITY & SOCIAL BUILDINGS
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crisp stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})

    return stamps


def build_10_hospitality_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    marble_tiles = ["c15_slab_marble_1x1"]

    # =========================================================================
    # 1. `c15_sunlit_wine_bistro` — 2단 평지붕 와인 비스트로 (11x9, large)
    #    Pure 2-tier dressed-stone flat-roof bistro:
    #    Recessed Taller Left 2F Cellar/Sommelier Loft (`x=0..3`, baseline `y=7`)
    #    + Forward Lower Right 1F Dining Hall (`x=4..10`, baseline `y=8`)
    # =========================================================================
    b01_stamps: list[dict[str, Any]] = [
        # Recessed Taller Left 2F Wine-Loft Block (`x=0..4` backing, visible `x=0..3`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 5, 2, stone_tiles, east_parapet=True),
        {"part": "c11_roof_hatch_1x1", "x": 2, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_mA",
        },
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Forward Right 1F Flat-Roof Dining Wing (`x=4..10`, baseline `y=8`, +1 tile south!)
        *_flat_parapet_deck(4, 3, 7, 2, stone_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 5, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 8, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c03_sign_wine_cask_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c15_sunlit_wine_bistro",
        "name": "2단 평지붕 와인 비스트로",
        "enName": "Two-Tier Flat-Roof Wine Bistro",
        "description": "박공 없이 낮고 높은 두 단의 다듬돌 평지붕 매스가 전후 단차로 맞물리고, 버건디 줄무늬 차양과 오크 와인통 간판·채광 천창이 어우러진 와인 비스트로.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "주점", "카페", "비스트로", "와인바", "레스토랑", "2단평지붕",
            "bistro", "wine-bar", "tavern", "cafe", "restaurant",
        ],
        "width": 11,
        "height": 9,
        "stamps": b01_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c15_marble_grand_bathhouse` — 백대리석 평지붕 대온천·공중목욕탕 (14x10)
    #    Featured GIF index = 1!
    #    Palatial Roman/medieval royal marble flat-roof bathhouse (`x=0..13`,
    #    recessed thermal wings at `y=8`) crowned by `c15_bath_steam_dome_4x2`
    #    rising proudly above the flat parapet horizon (`y=0..1`) + flanking
    #    brass steam vents + forward-projecting (+1 tile south to `y=9`)
    #    6w classical marble portico + twin bathhouse wave signs!
    # =========================================================================
    b02_stamps: list[dict[str, Any]] = [
        # Main 14w Palatial White-Marble Flat-Roof Thermal Hall (`x=0..13, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 14, 2, marble_tiles),
        # Central Roman thermal oculus dome + flanking brass thermal steam vents breaking the sky horizon!
        {"part": "c15_bath_steam_dome_4x2", "x": 5, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 2, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 11, "y": 0},

        # 2F Royal Ivory Marble Hall (`x=0..13, y=4..5`) with thermal rose-oculus windows
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 14,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 11, "y": 4},

        # Gold-trimmed marble dentil cornice (`x=0..13, y=6`)
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 14,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },

        # 1F Rusticated Marble Plinth (`x=0..13, y=7..8`, baseline `y=8` = 1 tile north!)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 14,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 11, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 13, "y": 7},

        # Vertical AO shadow seams cast by projecting 6w central portico onto recessed side wings
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},

        # Forward-Projecting (+1 tile south to `y=9`) 6w Stepped Marble Thermal Portico (`x=4..9, y=3..9`)
        *_flat_parapet_deck(4, 3, 6, 1, marble_tiles),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 4},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tc2_banner_crest_alt_1x2", "x": 4, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
        {"part": "tc2_banner_crest_alt_1x2", "x": 9, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 6,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 7},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 8, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
        {"part": "c15_sign_bath_wave_1x1", "x": 4, "y": 8},
        {"part": "c15_sign_bath_wave_1x1", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c15_marble_grand_bathhouse",
        "name": "백대리석 평지붕 대온천·공중목욕탕",
        "enName": "Palatial Marble Flat-Roof Grand Bathhouse",
        "description": "하얀 수증기가 피어오르는 청동 리브 온천 오쿨루스 돔과 황동 증기 환기구를 이고, 전방 돌출 열주 포티코와 양익 백대리석 평지붕이 위엄을 갖춘 대온천·공중목욕탕.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "온천", "목욕탕", "공중목욕탕", "대온천", "스파", "테르마이", "백대리석", "돔",
            "bathhouse", "spa", "thermae", "hot-spring", "public-bath", "marble-dome",
        ],
        "width": 14,
        "height": 10,
        "stamps": b02_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c15_canal_timber_teahouse` — 운하변 목조 평지붕 찻집 (9x8, large/medium)
    #    Cozy weathered-timber + warm cream-plaster stepped canal teahouse:
    #    Forward Left 6w Plank-Roof Tea Room (`x=0..5`, baseline `y=7`) +
    #    Recessed Right 3w 2F Kettle-Loft (`x=6..8`, baseline `y=6` = 1 tile north!)
    # =========================================================================
    b03_stamps: list[dict[str, Any]] = [
        # Recessed Right 2F Timber Kettle-Loft (`x=5..8` backing, visible `x=6..8`, baseline `y=6`)
        *_flat_parapet_deck(5, 0, 4, 1, timber_tiles, west_parapet=False),
        {"part": "c15_roof_steam_vent_1x2", "x": 7, "y": 0},
        {
            "macro": "wall_span",
            "x": 5, "y": 2, "w": 4,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 6, "y": 2},
        {
            "macro": "band_span",
            "x": 5, "y": 4, "w": 4,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 4,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "wt_win_timber_lit_2w", "x": 6, "y": 5},

        # Forward Left 6w Canal-Deck Flat-Plank Tea Room (`x=0..5`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 6, 2, timber_tiles),
        {"part": "c12_roof_planter_trim_2x1", "x": 1, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 5},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 6},
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 6},
        {"part": "c15_sign_teacup_1x1", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c15_canal_timber_teahouse",
        "name": "운하변 목조 평지붕 찻집",
        "enName": "Canal-Side Flat-Roof Timber Teahouse",
        "description": "역청 마감 참나무 널판 평지붕과 따뜻한 회벽·고재 목구조, 주전자 수증기 굴뚝과 찻잔 간판·연등 줄이 어우러진 운하변 단차 찻집.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "찻집", "다원", "카페", "운하찻집", "주점", "목조찻집",
            "teahouse", "tea-room", "cafe", "canal-teahouse", "timber-flatroof",
        ],
        "width": 9,
        "height": 8,
        "stamps": b03_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c15_hplan_travelers_hostel` — H자 평지붕 여행자 숙소 (14x10)
    #    True H-plan silhouette: Deep Twin 4w North-South Flat-Roof Dormitory
    #    Wings (`x=0..3` & `x=10..13`, `y=0..9`, baseline `y=9`) flanking a
    #    Recessed Central Crossbar Hall (`x=4..9`, `y=2..7`, baseline `y=7` =
    #    2 tiles north!) + walkable paved entry court (`y=8..9`).
    # =========================================================================
    b04_stamps: list[dict[str, Any]] = [
        # Recessed Central Crossbar Reception & Corridor (`x=3..10` backing, visible `x=4..9`, `y=2..7`)
        *_flat_parapet_deck(3, 2, 8, 1, slate_tiles, west_parapet=False, east_parapet=False),
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 8,
            "left": "tc_wall_timber2f_mA",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_mB",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 6, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 7, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 8,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
        {"part": "c15_addon_lantern_string_2x1", "x": 6, "y": 5},
        {"part": "c03_sign_inn_bed_1x1", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},

        # Walkable Paved Central Forecourt (`x=4..9, y=8..9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(4, 10)
        ],
        {"part": "c03_addon_lantern_post_1x2", "x": 4, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 9, "y": 8},

        # West Deep 4w Flat-Roof Dormitory Wing (`x=0..3, y=0..9`, baseline `y=9`)
        *_flat_parapet_deck(0, 0, 4, 4, slate_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 2, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 8},

        # East Deep 4w Flat-Roof Dormitory Wing (`x=10..13, y=0..9`, baseline `y=9`)
        *_flat_parapet_deck(10, 0, 4, 4, slate_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 12, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},
        {
            "macro": "wall_span",
            "x": 10, "y": 5, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 11, "y": 5},
        {
            "macro": "band_span",
            "x": 10, "y": 7, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c15_hplan_travelers_hostel",
        "name": "H자 평지붕 여행자 숙소",
        "enName": "H-Plan Flat-Roof Travelers' Hostel",
        "description": "남북으로 깊게 뻗은 좌우 대칭 슬레이트 평지붕 기숙익과 중앙에 오목하게 들어간 현관 연결동이 뚜렷한 H자 평면을 이루는 여행자 합숙 여관.",
        "cat": "town",
        "interior": ["tavern", "inn_room"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "여관", "숙소", "호스텔", "여행자숙소", "합숙소", "H자건물",
            "hostel", "inn", "travelers-lodge", "h-plan", "dormitory",
        ],
        "width": 14,
        "height": 10,
        "stamps": b04_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c15_narrow_3f_brick_pub` — 협소 3층 적벽돌 평지붕 선술집 (6x11, medium)
    #    Tall narrow urban 3-story brick alley pub (`x=0..4`, baseline `y=10`) +
    #    1-tile Recessed East Keg-Cellar Bay (`x=5`, baseline `y=9` = 1 tile north!)
    # =========================================================================
    b05_stamps: list[dict[str, Any]] = [
        # Recessed Right 2-Story Brick Keg/Stair Bay (`x=3..5` backing, visible `x=5`, baseline `y=9`)
        *_flat_parapet_deck(3, 2, 3, 2, slate_tiles, west_parapet=False),
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 3,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {
            "macro": "band_span",
            "x": 3, "y": 7, "w": 3,
            "left": "bg_band_m",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 3,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},

        # Forward Tall 5w 3-Story Red-Brick Alley Pub (`x=0..4, y=0..10`, baseline `y=10`)
        *_flat_parapet_deck(0, 0, 5, 2, slate_tiles),
        {"part": "bg_chimney_2x2", "x": 0, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 3, "y": 1},
        # 3F Brick (`y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 1, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
        # Upper Stringcourse (`y=5`)
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 2F Brick (`y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 6},
        # Lower Stringcourse + Lantern Garland (`y=8`)
        {
            "macro": "band_span",
            "x": 0, "y": 8, "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 8},
        # 1F Dark-Slate & Brick Taproom (`y=9..10`)
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c03_sign_mug_1x1", "x": 0, "y": 9},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 9},
        {"part": "cavity_single_1x2", "x": 3, "y": 9},
        {"part": "addon_lantern_lit", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c15_narrow_3f_brick_pub",
        "name": "협소 3층 적벽돌 평지붕 선술집",
        "enName": "Narrow 3-Story Flat-Roof Brick Alley Pub",
        "description": "좁고 높은 3층 적벽돌 도심 매스 위에 진회색 슬레이트 평지붕과 벽돌 굴뚝을 얹고, 납유리창·거품 맥주잔 간판·연등 줄이 골목을 밝히는 협소 선술집.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "선술집", "주점", "맥주집", "펍", "골목술집", "3층건물", "적벽돌",
            "pub", "tavern", "alehouse", "narrow-pub", "3-story", "brick-pub",
        ],
        "width": 6,
        "height": 11,
        "stamps": b05_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 9, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c15_pergola_rooftop_cafe` — 평지붕 페르골라 전망 카페 (11x9, large)
    #    Sunlit cream-plaster & terracotta stepped cafe:
    #    Recessed Left 4w Terracotta Pitched Bake-Wing (`x=0..3`, baseline `y=7`)
    #    + Forward Right 7w Stone Flat-Roof Cafe (`x=4..10`, baseline `y=8`)
    #    with minimal airy oak pergola, skylight & striped cafe awnings!
    # =========================================================================
    b06_stamps: list[dict[str, Any]] = [
        # Backing behind forward `x=4` left inset
        {"part": "ci_wall_plaster1f_mA", "x": 4, "y": 6},

        # Recessed Left 4w Terracotta Bake-Wing (`x=0..3, y=0..7`, baseline `y=7` = 1 tile north!)
        {"part": "nr_gable_cap_terra_4w", "x": 0, "y": 0},
        {"part": "ci_chimney_hearth_2x2", "x": 0, "y": 0},
        {"part": "nr_gable_front_terra_4w", "x": 0, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "c02_win_bakery_display_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Forward Right 7w Sunlit Plaster Flat-Roof Cafe (`x=4..10, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 2, 7, 3, stone_tiles),
        {"part": "c12_roof_pergola_2x2", "x": 5, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 3},
        # Cohesive warm terracotta eave skirt matching left bake-wing (`SD2`)
        *[
            {"part": "rd_skirt_eave_mA" if (cx - 4) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": 6}
            for cx in range(4, 10)
        ],
        {"part": "rd_skirt_eave_r", "x": 10, "y": 6},
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 7,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c03_addon_menu_board_1x1", "x": 4, "y": 7},
        {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c15_sign_teacup_1x1", "x": 9, "y": 7},
        {"part": "addon_lantern_lit", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c15_pergola_rooftop_cafe",
        "name": "평지붕 페르골라 전망 카페",
        "enName": "Stepped Flat-Roof Pergola Cafe",
        "description": "따사로운 크림색 회벽과 테라코타 처마 위 석조 평지붕에 미니멀 참나무 페르골라와 유리 천창만 정갈하게 배치하고, 좌측 후면에 화덕 로스터리 박공동이 맞물린 전망 카페.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "카페", "전망카페", "루프탑카페", "페르골라", "디저트카페", "주점",
            "cafe", "coffeehouse", "pergola-cafe", "rooftop-cafe", "terracotta",
        ],
        "width": 11,
        "height": 9,
        "stamps": b06_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c15_marble_opera_salon` — 평지붕 백대리석 사교·연주회관 (14x10)
    #    Grand Palladian White-Marble Concert & Ballroom Salon:
    #    Elevated 8w Central Flat-Roof Ballroom (`x=3..10`, baseline `y=8`)
    #    with central `c12_roof_lantern_cupola_2x2`, rooftop marble balustrades,
    #    triple French balconies & twin golden lyre signs, framed by Twin
    #    Forward-Projecting (+1 tile south to `y=9`) 3w Marble Wing Pavilions!
    # =========================================================================
    b07_stamps: list[dict[str, Any]] = [
        # Central 8w Grand Marble Ballroom (`x=2..11` backing, visible `x=3..10`, `y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(2, 0, 10, 3, marble_tiles, west_parapet=False, east_parapet=False),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 1},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 3},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 10,
            "left": "rm_wall_marble2f_mA",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_mA",
        },
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 4},
        {"part": "addon_lantern_lit", "x": 5, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 4},
        {"part": "addon_lantern_lit", "x": 8, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 2, "y": 6, "w": 10,
            "left": "rm_band_m",
            "mids": ["rm_band_m"],
            "right": "rm_band_m",
        },
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},
        {
            "macro": "wall_span",
            "x": 2, "y": 7, "w": 10,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_mA",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 7},
        {"part": "c15_sign_music_note_1x1", "x": 5, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 7},
        {"part": "c15_sign_music_note_1x1", "x": 8, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},

        # Paved Marble Parterre (`x=3..10, y=9`) with outer balustrades & clear central approach
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(3, 11)
        ],
        {"part": "c08_addon_marble_balustrade_2x1", "x": 3, "y": 9},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 9},

        # West Forward-Projecting (+1 tile south to `y=9`) 3w Marble Wing Pavilion (`x=0..2, y=2..9`)
        *_flat_parapet_deck(0, 2, 3, 2, marble_tiles),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 3,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 3,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 3,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 8},

        # East Forward-Projecting (+1 tile south to `y=9`) 3w Marble Wing Pavilion (`x=11..13, y=2..9`)
        *_flat_parapet_deck(11, 2, 3, 2, marble_tiles),
        {
            "macro": "wall_span",
            "x": 11, "y": 5, "w": 3,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 5},
        {
            "macro": "band_span",
            "x": 11, "y": 7, "w": 3,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 11, "y": 8, "w": 3,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c15_marble_opera_salon",
        "name": "평지붕 백대리석 사교·연주회관",
        "enName": "Flat-Roof Royal Marble Opera & Ballroom Salon",
        "description": "대리석 난간 평지붕과 중앙 채광 큐폴라, 3연속 프렌치 발코니와 황금 리라 현판이 빛나는 본관 양옆으로 대칭 돌출 파빌리온이 전정을 감싸는 사교·연주회관.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "사교관", "연주회관", "오페라하우스", "무도회장", "살롱", "연회장", "카페",
            "opera-salon", "ballroom", "music-hall", "social-club", "marble-flatroof",
        ],
        "width": 14,
        "height": 10,
        "stamps": b07_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c15_lplan_bards_tavern` — L자 단차 평지붕 음유시인 주점 (12x9, large)
    #    Reverse-L Stepped Tavern:
    #    Left Recessed 5w Slate-Gable Tavern Hall (`x=0..4`, baseline `y=7`) +
    #    Right Forward-Projecting (+1 tile south to `y=8`) 7w Verdigris-Copper
    #    Flat-Roof Bard's Wing (`x=5..11`, baseline `y=8`) with lantern garlands!
    # =========================================================================
    b08_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing behind `x=5` 2px quoin inset
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # Left Recessed 5w Slate-Gable Tavern Hall (`x=0..4, y=0..7`, baseline `y=7` = 1 tile north!)
        {"part": "nr_gable_cap_slate_5w", "x": 0, "y": 0},
        {"part": "nr_chimney_twinpot_2x2", "x": 0, "y": 0},
        {"part": "nr_gable_front_slate_5w", "x": 0, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_mA",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 6},
        {"part": "c03_sign_mug_1x1", "x": 3, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Right Forward (+1 tile south) 7w Copper Flat-Roof Stage Wing (`x=5..11, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(5, 1, 7, 2, copper_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 10, "y": 2},
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 7,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 6, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 5, "y": 6, "w": 7,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 6, "y": 6},
        {"part": "c15_addon_lantern_string_2x1", "x": 9, "y": 6},
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c15_sign_music_note_1x1", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 7},
        {"part": "addon_lantern_lit", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c15_lplan_bards_tavern",
        "name": "L자 단차 평지붕 음유시인 주점",
        "enName": "L-Plan Copper Flat-Roof Bards' Tavern",
        "description": "전방으로 한 칸 돌출한 우측 청동 거멀접기 평지붕 공연익에 오리엘 돌출창과 리라 간판·축제 연등이 걸리고, 좌측 후면에 슬레이트 박공 대홀이 맞물린 음유시인 주점.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "주점", "여관", "음유시인주점", "음악주점", "선술집", "L자건물", "동판지붕",
            "tavern", "bards-tavern", "minstrel-inn", "l-plan", "copper-flatroof",
        ],
        "width": 12,
        "height": 9,
        "stamps": b08_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c15_alpine_hearth_lodge` — 산장풍 평지붕 벽난로 여관 (10x8, large)
    #    Sturdy fieldstone + log timber highland lodge:
    #    Forward Left 7w Heavy Timber-Slab Flat-Roof Lodge (`x=0..6`, baseline `y=7`)
    #    with Twin Stone Hearth Chimneys + Recessed Right 3w Fieldstone Annex (`x=7..9`, baseline `y=6`)
    # =========================================================================
    b09_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Fieldstone Boiler/Woodshed Annex (`x=6..9` backing, visible `x=7..9`, baseline `y=6`)
        *_flat_parapet_deck(6, 2, 4, 2, timber_tiles, west_parapet=False),
        {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "tg_win_cottage_shutter_2w", "x": 7, "y": 5},

        # Forward Left 7w Heavy Timber-Slab Flat-Roof Hearth Lodge (`x=0..6, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 7, 1, timber_tiles),
        {"part": "wt_chimney_stone_2x2", "x": 0, "y": 0},
        {"part": "wt_chimney_stone_2x2", "x": 5, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 7,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 3},
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 2, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "c01_addon_firewood_2x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c15_alpine_hearth_lodge",
        "name": "산장풍 평지붕 벽난로 여관",
        "enName": "Alpine Flat-Slab Hearth Lodge",
        "description": "묵직한 통나무·판자 슬래브 평지붕 양끝에 쌍둥이 자연석 벽난로 굴뚝이 솟고, 1층 야석 벽체와 장작더미·따뜻한 화롯불 창문이 반기는 산장풍 여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "여관", "산장", "벽난로여관", "통나무산장", "주점", "숙소",
            "alpine-lodge", "hearth-inn", "mountain-lodge", "timber-slab", "tavern",
        ],
        "width": 10,
        "height": 8,
        "stamps": b09_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c15_twin_wing_carriage_inn` — 쌍날개 평지붕 마차 대여관 (15x10, xlarge)
    #     Grand Carriage-Canopy Central Entry (`x=5..9`, elevated roof `y=0..2`,
    #     `tc_portal_carriage_canopy` at `(5, 6)` + cobblestone carriage apron `y=9`)
    #     flanked by Two Forward-Projecting (+1 tile south to `y=9`) Clean
    #     Dressed-Stone Flat-Roof Guest Wings (`x=0..4` & `x=10..14`) + Twin Doors!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Central 5w Elevated Flat-Roof Carriage Hall (`x=4..10` backing, visible `x=5..9`, `y=0..8`)
        *_flat_parapet_deck(4, 0, 7, 2, stone_tiles, west_parapet=False, east_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 7, "y": 1},
        *[
            {"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 3}
            for cx in range(4, 11)
        ],
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 7,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_mB",
        },
        {"part": "tg_win_mullion_3x2_lit", "x": 6, "y": 4},
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 7,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        # Grand 5x3 Carriage-Canopy Portal spanning `x=5..9, y=6..8` + cobblestone apron at `y=9`
        {"part": "tc_portal_carriage_canopy", "x": 5, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(5, 10)
        ],

        # West 5w Clean Stone Flat-Roof Guest Wing (`x=0..4, y=2..9`, baseline `y=9`) + Door #1
        *_flat_parapet_deck(0, 2, 5, 2, stone_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 5,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 5,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 8},
        {"part": "cavity_double_2x2", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "c07_sign_post_horn_1x1", "x": 4, "y": 8},

        # East 5w Clean Stone Flat-Roof Guest Wing (`x=10..14, y=2..9`, baseline `y=9`) + Door #2
        *_flat_parapet_deck(10, 2, 5, 2, stone_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 13, "y": 1},
        {
            "macro": "wall_span",
            "x": 10, "y": 5, "w": 5,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 12, "y": 5},
        {
            "macro": "band_span",
            "x": 10, "y": 7, "w": 5,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 5,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c03_sign_mug_1x1", "x": 10, "y": 8},
        {"part": "addon_lantern_lit", "x": 11, "y": 8},
        {"part": "cavity_double_2x2", "x": 12, "y": 8},
        {"part": "door_tavern_double_f0", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c15_twin_wing_carriage_inn",
        "name": "쌍날개 평지붕 마차 대여관",
        "enName": "Twin-Wing Flat-Roof Grand Carriage Inn",
        "description": "우뚝 솟은 중앙 마차 캐노피 대문과 포석 진입로 양옆으로 정갈한 다듬돌 평지붕 쌍날개 객실동과 복수 양개 출입문이 대칭을 이루는 역참 대여관.",
        "cat": "town",
        "interior": ["tavern", "inn_room"],
        "tags": [
            *COMMON_HOSPITALITY_TAGS,
            "여관", "대여관", "마차여관", "역참", "숙소", "주점", "쌍날개",
            "carriage-inn", "coaching-inn", "grand-inn", "twin-wing", "tavern",
        ],
        "width": 15,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c15_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_hospitality_buildings()
    pack_doc = emit_pack_outputs(
        "cat15_flatroof_hospitality",
        "평지붕 여관·카페·온천·사교관 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat15_flatroof_hospitality] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
