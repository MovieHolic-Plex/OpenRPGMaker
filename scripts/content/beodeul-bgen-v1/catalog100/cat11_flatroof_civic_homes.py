#!/usr/bin/env python3
"""Category 11 (`cat11_flatroof_civic_homes` — 026 스타일 평지붕·단차 민가/공방/학술 5종) Builder.

Authors 10 clean architectural flat-roof modular parts (`c11_*`) locked to the 91-color
`beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles 5 genuinely
distinct #026-inspired stepped flat-roof civic, artisan, commercial & residential buildings:

1. `c11_flatroof_stone_villa`      — 평지붕 석조 단차 저택 (12x9)
2. `c11_flatroof_brick_atelier`    — 적벽돌 평지붕 장인 공방 (11x9)
3. `c11_flatroof_sunlit_bakery`    — 평지붕 단차 베이커리·카페 (12x9)
4. `c11_flatroof_apothecary_house` — 평지붕 천창 약초원 (10x9)
5. `c11_flatroof_town_archive`     — 평지붕 석조 문서관 (12x10, 2단 순수 평지붕)
"""
from __future__ import annotations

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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat11_flatroof_civic_homes"
PARTS_DIR = OUT_DIR / "parts"

# Locked 91-color Beodeul City palette tokens (verified via `pal_color`)
C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_BLUE_MD = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_GLASS_LT = pal_color("#cbc6e5")
C_WHITE = pal_color("#f7fdff")

C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_SLATE_0 = pal_color("#3c3e3c")
C_SLATE_1 = pal_color("#4b4b52")
C_SLATE_2 = pal_color("#5a5b62")
C_SLATE_3 = pal_color("#5b6667")
C_GREY_MD = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_ASHLAR_SHD = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_MD = pal_color("#a8aaa7")
C_STONE_WARM = pal_color("#b1a094")
C_PLASTER_SHD = pal_color("#bcaaa0")
C_PLASTER_MD = pal_color("#c8b5a8")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")
C_WARM_LT = pal_color("#e5d4c3")
C_IVORY = pal_color("#ebd5c5")

C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#653f23")
C_WOOD_4 = pal_color("#885a26")
C_WOOD_HI = pal_color("#c69250")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")
C_TERRA_DK = pal_color("#6b2c2b")
C_TERRA_MD = pal_color("#8a3837")
C_TERRA_HI = pal_color("#ba7033")

COMMON_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "파라펫",
    "옥상슬래브",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "parapet-roof",
]


class PixelCanvas:
    """Deterministic RGBA pixel helper on 16px modular grids."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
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

    def to_image(self, *, require_overlay_transparency: bool = False) -> Image.Image:
        if require_overlay_transparency:
            for ty in range(self.h // 16):
                for tx in range(self.w // 16):
                    sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                    assert not bool((sub == 255).all()), (
                        f"Cell ({tx},{ty}) is 100% opaque; overlay must retain transparent pixels"
                    )
        return Image.fromarray(self.arr, mode="RGBA")


def _make_slab_stone(variant: str) -> Image.Image:
    """Calm, rectilinear dressed-stone roof paving slabs (`1x1`, opaque lower base)."""
    cv = PixelCanvas(1, 1)
    if variant == "a":
        # Two calm 8px courses with subtle ashlar bevels and soft mortar joints
        cv.rect(0, 0, 15, 7, C_LIMESTONE)
        cv.rect(0, 8, 15, 15, C_ASHLAR_B)
        # Subtle warm stone variation on top-left slab
        cv.rect(0, 1, 7, 6, C_WARM_LT)
        cv.rect(9, 1, 15, 6, C_LIMESTONE)
        cv.rect(1, 9, 14, 14, C_CREAM)
        cv.rect(1, 12, 14, 14, C_LIMESTONE)
        # Soft horizontal & staggered vertical mortar lines (calm grey, zero harsh black)
        cv.hline(0, 15, 0, C_CREAM)
        cv.hline(0, 15, 7, C_STONE_MD)
        cv.hline(0, 15, 8, C_CREAM)
        cv.hline(0, 15, 15, C_STONE_MD)
        cv.vline(8, 0, 7, C_STONE_MD)
        cv.vline(9, 1, 6, C_CREAM)
        cv.vline(0, 8, 15, C_STONE_MD)
        cv.vline(1, 9, 14, C_WHITE)
        cv.px(8, 7, C_MORTAR)
        cv.px(0, 15, C_MORTAR)
    else:
        cv.rect(0, 0, 15, 7, C_CREAM)
        cv.rect(0, 8, 15, 15, C_LIMESTONE)
        cv.rect(0, 1, 10, 6, C_LIMESTONE)
        cv.rect(12, 1, 15, 6, C_ASHLAR_A)
        cv.rect(0, 9, 3, 14, C_WARM_LT)
        cv.rect(5, 9, 15, 14, C_WARM_LT)
        cv.rect(5, 13, 15, 14, C_PLASTER_MD)
        # Mortar & subtle bevel highlights
        cv.hline(0, 15, 0, C_WHITE)
        cv.hline(0, 15, 7, C_STONE_MD)
        cv.hline(0, 15, 8, C_CREAM)
        cv.hline(0, 15, 15, C_STONE_MD)
        cv.vline(11, 0, 7, C_STONE_MD)
        cv.vline(12, 1, 6, C_CREAM)
        cv.vline(4, 8, 15, C_STONE_MD)
        cv.vline(5, 9, 14, C_CREAM)
        cv.px(11, 7, C_MORTAR)
        cv.px(4, 15, C_MORTAR)
    return cv.to_image()


def _make_slab_slate(variant: str) -> Image.Image:
    """Clean dark-slate / lead standing-seam architectural flat roof tiles (`1x1`, opaque)."""
    cv = PixelCanvas(1, 1)
    # Calm lead-slate field
    cv.rect(0, 0, 15, 15, C_SLATE_2)
    # Subtle panel tonal gradation across the two 8px standing-seam bays (x=0..7, x=8..15)
    for bx in (0, 8):
        cv.rect(bx + 1, 0, bx + 2, 15, C_SLATE_3)
        cv.rect(bx + 3, 0, bx + 5, 15, C_SLATE_2)
        cv.rect(bx + 6, 0, bx + 6, 15, C_SLATE_1)
        # Raised standing-seam lock rib at bx+7 / bx+0
        cv.vline(bx + 7, 0, 15, C_SLATE_DK)
        cv.vline(bx, 0, 15, C_SLATE_LT)
    # Staggered horizontal cross-welt seam so large roofs read calm & architectural
    ly_left = 6 if variant == "a" else 11
    ly_right = 12 if variant == "a" else 4
    cv.hline(1, 6, ly_left, C_IRON_1)
    cv.hline(1, 6, ly_left + 1, C_SLATE_LT)
    cv.hline(9, 14, ly_right, C_IRON_1)
    cv.hline(9, 14, ly_right + 1, C_SLATE_LT)
    if variant == "b":
        cv.px(2, 2, C_SLATE_LT)
        cv.px(10, 9, C_SLATE_LT)
    else:
        cv.px(10, 3, C_SLATE_LT)
        cv.px(2, 13, C_SLATE_LT)
    return cv.to_image()


def _make_slate_eave(variant: str) -> Image.Image:
    """1-tile front blue-slate eave skirt (`1x1`) matching `rd_skirt_eave_*` row geometry."""
    cv = PixelCanvas(1, 1)
    # y=0..1: contact shadow directly beneath south stone parapet
    cv.hline(0, 15, 0, C_NAVY_1)
    cv.hline(0, 15, 1, C_SLATE_DK)

    # Three courses of crisp architectural blue-slate eave shingles: y=2..4, y=5..8, y=9..11
    # Course 1 (y=2..4)
    cv.hline(0, 15, 2, C_SLATE_2)
    cv.hline(0, 15, 3, C_SLATE_LT if variant != "mB" else C_SLATE_3)
    cv.hline(0, 15, 4, C_INDIGO)
    for sx in (0, 8):
        cv.vline(sx, 2, 4, C_SLATE_DK)
        if sx + 1 < 16:
            cv.px(sx + 1, 2, C_ASHLAR_SHD)

    # Course 2 (y=5..8, staggered by 4px)
    cv.hline(0, 15, 5, C_NAVY_1)
    cv.hline(0, 15, 6, C_SLATE_2)
    cv.hline(0, 15, 7, C_SLATE_3 if variant == "mA" else C_SLATE_LT)
    cv.hline(0, 15, 8, C_INDIGO)
    cv.vline(0, 5, 8, C_SLATE_DK)
    for sx in (4, 12):
        cv.vline(sx, 5, 8, C_SLATE_DK)
        cv.px(sx + 1, 6, C_SLATE_LT)
    if variant == "mA":
        cv.hline(5, 7, 7, C_BLUE_MD)
    else:
        cv.hline(9, 11, 7, C_BLUE_MD)

    # Course 3 (y=9..11)
    cv.hline(0, 15, 9, C_NAVY_1)
    cv.hline(0, 15, 10, C_SLATE_1)
    cv.hline(0, 15, 11, C_SLATE_LT)
    for sx in (0, 8):
        cv.vline(sx, 9, 11, C_NAVY_1)
        cv.px(sx + 1, 11, C_ASHLAR_A)

    # y=12: crisp dark slate drip edge
    cv.hline(0, 15, 12, C_IRON_0)

    # y=13..15: dressed limestone fascia + dentil soffit shadow (matching `rd_skirt_eave_*`)
    cv.hline(0, 15, 13, C_ASHLAR_A)
    cv.px(0, 13, C_SLATE_1)
    cv.hline(0, 15, 14, C_SLATE_LT)
    for dx in (0, 4, 8, 12):
        cv.px(dx, 14, C_IRON_1)
        cv.px(dx + 1, 14, C_IRON_1)
    cv.hline(0, 15, 15, C_SLATE_1)
    for dx in (0, 4, 8, 12):
        cv.px(dx, 15, C_IRON_1)

    if variant == "r":
        # Crisp right verge molding & dark edge matching `rd_skirt_eave_r`
        cv.vline(13, 0, 11, C_ASHLAR_SHD)
        cv.px(13, 3, C_ASHLAR_A)
        cv.px(13, 7, C_ASHLAR_A)
        cv.px(13, 11, C_CREAM)
        cv.vline(14, 0, 12, C_SLATE_1)
        cv.vline(15, 0, 12, C_IRON_0)
        cv.vline(14, 13, 15, C_SLATE_2)
        cv.vline(15, 13, 15, C_IRON_1)

    return cv.to_image()


def _make_roof_skylight_2x1() -> Image.Image:
    """Sleek wrought-iron & pitched glass rooftop skylight overlay (`2x1`, transparent margins)."""
    cv = PixelCanvas(2, 1)
    # 1px drop shadow on flat roof slab at y=14, x=3..29; right shadow at x=29, y=3..14
    cv.hline(3, 29, 14, C_IRON_0)
    cv.vline(29, 3, 14, C_IRON_0)

    # Stone/lead curb outer frame x=2..28, y=1..13
    cv.rect(2, 1, 28, 13, C_IRON_1)
    cv.hline(2, 28, 1, C_STONE_MD)
    cv.vline(2, 1, 13, C_STONE_MD)
    cv.hline(2, 28, 13, C_SLATE_1)
    cv.vline(28, 2, 13, C_SLATE_1)

    # Wrought-iron skylight frame interior x=3..27, y=2..12
    cv.rect(3, 2, 27, 12, C_IRON_0)
    # Raised central ridge bar at y=5
    cv.hline(3, 27, 5, C_ASHLAR_A)
    cv.hline(3, 27, 6, C_IRON_1)

    # Four glazed panes: (4..8), (10..14), (16..20), (22..26)
    pane_spans = [(4, 8), (10, 14), (16, 20), (22, 26)]
    for idx, (x0, x1) in enumerate(pane_spans):
        # North-facing upper glass slope (y=3..4): cool sky reflection
        cv.rect(x0, 3, x1, 4, C_BLUE_MD)
        cv.hline(x0, x0 + 2, 3, C_GLASS_LT)
        cv.px(x0, 3, C_WHITE)

        # South-facing main glass slope (y=7..11): deep indigo glass + crisp diagonal sky sheen
        cv.rect(x0, 7, x1, 11, C_NAVY_1)
        cv.rect(x0, 7, x1 - 1, 9, C_INDIGO)
        # Diagonal specular glass reflection
        cv.px(x0, 8, C_WHITE)
        cv.px(x0 + 1, 7, C_GLASS_LT)
        cv.px(x0 + 1, 9, C_GLASS_LT)
        cv.px(x0 + 2, 8, C_BLUE_HI)
        cv.px(x0 + 2, 10, C_BLUE_MD)
        # Subtle warm interior lantern glow through middle panes
        if idx in (1, 2):
            cv.px(x1 - 1, 10, C_WOOD_HI)
            cv.px(x1 - 1, 11, C_GOLD_SOFT)

    return cv.to_image(require_overlay_transparency=True)


def _make_roof_hatch_1x1() -> Image.Image:
    """Clean flat-roof seasoned-oak & verdigris-copper access/vent hatch (`1x1`, transparent margins)."""
    cv = PixelCanvas(1, 1)
    # Cast shadow at bottom/right
    cv.hline(3, 13, 13, C_IRON_0)
    cv.vline(13, 4, 13, C_IRON_0)

    # Dressed stone curb (x=2..12, y=2..12)
    cv.rect(2, 2, 12, 12, C_STONE_MD)
    cv.hline(2, 12, 2, C_CREAM)
    cv.vline(2, 2, 12, C_CREAM)
    cv.hline(2, 12, 12, C_SLATE_2)
    cv.vline(12, 3, 12, C_SLATE_2)

    # Timber & oxidized-copper hatch lid (x=3..11, y=3..11)
    cv.rect(3, 3, 11, 11, C_WOOD_2)
    cv.rect(4, 4, 10, 10, C_TEAL_DK)
    # Subtle copper-slate standing ribs & louver lines
    cv.hline(4, 10, 4, C_SLATE_3)
    cv.hline(5, 9, 6, C_TEAL_HI)
    cv.hline(5, 9, 8, C_SLATE_3)
    # Iron strap hinges on north edge + brass lift ring on south
    cv.vline(5, 3, 5, C_IRON_0)
    cv.vline(9, 3, 5, C_IRON_0)
    cv.px(7, 9, C_GOLD)
    cv.px(7, 10, C_WOOD_0)

    return cv.to_image(require_overlay_transparency=True)


def _make_roof_chimney_flat_1x2() -> Image.Image:
    """Crisp square dressed-ashlar chimney stack rising from a flat roof (`1x2`, transparent margins)."""
    cv = PixelCanvas(1, 2)
    # Base lead flashing skirt & shadow on roof/parapet (y=26..29, x=2..13)
    cv.hline(3, 13, 29, C_IRON_0)
    cv.rect(2, 26, 12, 28, C_SLATE_2)
    cv.hline(2, 12, 26, C_SLATE_LT)
    cv.hline(2, 12, 28, C_IRON_1)

    # 3/4 Ashlar shaft: sunlit front face x=3..9, shaded east side x=10..12, y=9..25
    cv.rect(2, 9, 12, 25, C_IRON_1)
    cv.rect(3, 9, 9, 25, C_ASHLAR_A)
    cv.rect(10, 9, 11, 25, C_SLATE_LT)
    cv.vline(3, 9, 25, C_CREAM)
    # Horizontal stone courses every 4px
    for cy in (12, 16, 20, 24):
        cv.hline(3, 9, cy, C_MORTAR)
        cv.hline(10, 11, cy, C_SLATE_2)
        if cy + 1 <= 25:
            cv.hline(3, 8, cy + 1, C_CREAM)
    # Staggered vertical stone joints
    cv.vline(6, 9, 12, C_MORTAR)
    cv.vline(5, 17, 20, C_MORTAR)
    cv.vline(7, 21, 24, C_MORTAR)

    # Corbelled limestone crown cap (x=2..13, y=5..8)
    cv.rect(2, 5, 12, 8, C_IRON_1)
    cv.hline(2, 11, 5, C_WHITE)
    cv.hline(2, 9, 6, C_CREAM)
    cv.hline(10, 11, 6, C_ASHLAR_SHD)
    cv.hline(3, 9, 7, C_STONE_MD)
    cv.hline(10, 11, 7, C_SLATE_2)
    cv.hline(3, 11, 8, C_IRON_1)

    # Twin terracotta chimney pots on top (x=4..6 and x=8..10, y=2..4)
    for px0 in (4, 8):
        cv.rect(px0, 2, px0 + 2, 4, C_TERRA_DK)
        cv.px(px0, 3, C_TERRA_HI)
        cv.px(px0, 4, C_TERRA_MD)
        cv.px(px0 + 1, 2, C_IRON_0)  # dark flue bore
        cv.px(px0, 2, C_TERRA_HI)
        cv.px(px0 + 2, 2, C_TERRA_DK)

    return cv.to_image(require_overlay_transparency=True)


def author_c11_parts() -> list[Path]:
    """Generate and strictly verify all 10 `c11_*` flat-roof modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = [
        ("c11_slab_stone_a.png", _make_slab_stone("a"), True),
        ("c11_slab_stone_b.png", _make_slab_stone("b"), True),
        ("c11_slab_slate_a.png", _make_slab_slate("a"), True),
        ("c11_slab_slate_b.png", _make_slab_slate("b"), True),
        ("c11_slate_eave_mA.png", _make_slate_eave("mA"), True),
        ("c11_slate_eave_mB.png", _make_slate_eave("mB"), True),
        ("c11_slate_eave_r.png", _make_slate_eave("r"), True),
        ("c11_roof_skylight_2x1.png", _make_roof_skylight_2x1(), False),
        ("c11_roof_hatch_1x1.png", _make_roof_hatch_1x1(), False),
        ("c11_roof_chimney_flat_1x2.png", _make_roof_chimney_flat_1x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


def _flat_parapet_deck(
    x0: int,
    y0: int,
    w: int,
    h: int,
    slab_pair: tuple[str, str],
) -> list[dict[str, Any]]:
    """Stamp a clean `w x h` stone-parapet flat roof (`y0` = north parapet, `y0+h-1` = south parapet)."""
    assert w >= 3 and h >= 3
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    stamps: list[dict[str, Any]] = [
        # North stone parapet (top 6px transparent sky, bottom 10px stone parapet)
        {"part": "rd_parapet_north_nw_1x1", "x": x0, "y": y0},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y0} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1", "x": x1, "y": y0},
        # Intact lower slab deck across y0+1 .. y1
        *[
            {"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in range(y0 + 1, y1 + 1)
            for cx in range(x0, x1 + 1)
        ],
        # West & East stone parapets
        *[{"part": "rd_parapet_west_1x1", "x": x0, "y": cy} for cy in range(y0 + 1, y1)],
        *[{"part": "rd_parapet_east_1x1", "x": x1, "y": cy} for cy in range(y0 + 1, y1)],
        # South stone parapet
        {"part": "rd_parapet_south_sw_1x1", "x": x0, "y": y1},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": y1} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_south_se_1x1", "x": x1, "y": y1},
    ]
    return stamps


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    """Stamp a 1-tile blue-slate eave skirt across `x0 .. x0+w-1`."""
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_5_flatroof_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c11_flatroof_stone_villa` — 평지붕 석조 단차 저택 (12x9, cat="town")
    # Forward Left Wing (x=0..7, baseline y=8) + Recessed Right Wing (x=8..11, baseline y=7)
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # --- Recessed Right Taller Slate-Gable Wing (x=8..11, y=0..7; tucked at x=7 for 0px seam) ---
        {"part": "sl_gable_valley_4w", "x": 8, "y": 0},
        {"part": "sl_gable_slope_4w", "x": 8, "y": 2},
        {"part": "sl_gable_front_4w", "x": 8, "y": 3},
        *_slate_eave_span(8, 5, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 7,
            "y": 6,
            "w": 5,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 6},

        # --- Forward Left Clean Stone-Slab Flat-Roof Wing (x=0..7, y=2..8; baseline y=8) ---
        *_flat_parapet_deck(0, 2, 8, 4, ("c11_slab_stone_a", "c11_slab_stone_b")),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 6, "y": 4},
        *_slate_eave_span(0, 6, 8, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 8,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 2, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c11_flatroof_stone_villa",
        "name": "평지붕 석조 단차 저택",
        "enName": "Stepped Flat-Roof Ashlar Villa",
        "description": "정갈한 다듬돌 슬래브와 석조 난간·철제 천창을 얹은 전면 평지붕 본채와 한 칸 뒤로 물러선 청회색 슬레이트 박공 별채가 뚜렷한 공간감을 이루는 석조 저택.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_TAGS,
            "석조저택",
            "단차저택",
            "평지붕민가",
            "천창저택",
            "stone-villa",
            "ashlar-house",
            "skylight-home",
        ],
        "width": 12,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 2,
                "y": 7,
                "w": 2,
                "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c11_flatroof_brick_atelier` — 적벽돌 평지붕 장인 공방 (11x9, cat="town")
    # Forward Left 7w Brick+Standing-Seam Slate Flat Studio (x=0..6, baseline y=8)
    # + Recessed Right 4w Stepped Flat-Roof Brick Annex (x=7..10, baseline y=7)
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 4w 2-Story Flat-Roof Brick Annex (x=7..10, y=0..7; tucked at x=6) ---
        *_flat_parapet_deck(7, 0, 4, 3, ("c11_slab_slate_a", "c11_slab_slate_b")),
        {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 0},
        # Solid stone backing behind 2px `bg_*` outer quoin margins so 0px edge gap
        {
            "macro": "wall_span",
            "x": 6,
            "y": 3,
            "w": 5,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 6,
            "y": 3,
            "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 6,
            "y": 5,
            "w": 5,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "band_span",
            "x": 6,
            "y": 5,
            "w": 5,
            "left": "bg_band_m",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 6,
            "y": 6,
            "w": 5,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {
            "macro": "wall_span",
            "x": 6,
            "y": 6,
            "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        # Continuous vertical AO seam across 2F + band + 1F (y=3..7)
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 6},

        # --- Forward Left 7w Standing-Seam Slate Flat-Roof Brick Studio (x=0..6, y=2..8; baseline y=8) ---
        *_flat_parapet_deck(0, 2, 7, 4, ("c11_slab_slate_a", "c11_slab_slate_b")),
        {"part": "bg_chimney_2x2", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 4},
        *_slate_eave_span(0, 6, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c11_flatroof_brick_atelier",
        "name": "적벽돌 평지붕 장인 공방",
        "enName": "Flat-Roof Brick Artisan Atelier",
        "description": "돌출 이음 납·슬레이트 평지붕과 유리 채광창·벽돌 굴뚝을 갖춘 전면 작업실 옆에 석조 파라펫 평지붕 2층 적벽돌 별채가 한 칸 뒤로 맞물린 장인 공방.",
        "cat": "town",
        "interior": ["shop", "workshop"],
        "tags": [
            *COMMON_TAGS,
            "장인공방",
            "적벽돌공방",
            "아틀리에",
            "작업실",
            "brick-atelier",
            "workshop",
            "standing-seam",
        ],
        "width": 11,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 3,
                "y": 7,
                "w": 2,
                "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c11_flatroof_sunlit_bakery` — 평지붕 단차 베이커리·카페 (12x9, cat="town")
    # Exact #026 stepped terracotta+parapet massing with clean stone flat roof & oven chimney!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 2F Cross-Gable Wing (x=7..11, y=0..7; ground baseline y=7) ---
        {"part": "rd_gable_cap_4x2", "x": 7, "y": 0},
        {"part": "rd_penthouse_back_l_1x1", "x": 7, "y": 3},
        {"part": "rd_penthouse_back_r_1x1", "x": 10, "y": 3},
        {"part": "tc_gable_front_4w", "x": 7, "y": 2},
        {"part": "rd_penthouse_wall_4x1", "x": 7, "y": 4},
        {"part": "rd_wing_east_hip_1x4", "x": 11, "y": 2},
        {"part": "rd_l_valley_step_1x1", "x": 7, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 8, "y": 5},
        {"part": "rd_skirt_eave_mB", "x": 9, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 10, "y": 5},
        # Recessed Right 1F Sunny Plaster Wall (tucked at x=7 BEFORE forward eave so 0px seam gap!)
        {
            "macro": "wall_span",
            "x": 7,
            "y": 6,
            "w": 5,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 9, "y": 6},

        # --- Forward Left Clean Stone-Slab Flat-Roof Bakery Volume (x=0..7, y=2..8; baseline y=8) ---
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},
        *_flat_parapet_deck(1, 2, 6, 4, ("c11_slab_stone_a", "c11_slab_stone_b")),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 4},
        # Front warm terracotta eave skirt under flat roof (x=1..7, y=6)
        *[
            {"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 6}
            for cx in range(1, 7)
        ],
        {"part": "rd_skirt_eave_r", "x": 7, "y": 6},
        # Forward Left 1F Bakery & Café Shopfront Wall (x=0..7, y=7..8; ground baseline y=8)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 8,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c11_flatroof_sunlit_bakery",
        "name": "평지붕 단차 베이커리·카페",
        "enName": "Sunlit Flat-Roof Bakery & Café",
        "description": "따뜻한 테라코타 처마와 정돈된 석조 평지붕·화덕 굴뚝·천창을 갖춘 전면 제과점 본채와 한 칸 뒤로 물러선 박공 다락 별채가 조화를 이루는 베이커리·카페.",
        "cat": "town",
        "interior": ["bakery_shop", "shop"],
        "tags": [
            *COMMON_TAGS,
            "베이커리",
            "빵집",
            "카페",
            "제과점",
            "화덕굴뚝",
            "bakery",
            "cafe",
            "patisserie",
        ],
        "width": 12,
        "height": 9,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 4,
                "y": 7,
                "w": 2,
                "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c11_flatroof_apothecary_house` — 평지붕 천창 약초원 (10x9, cat="town")
    # Forward Left 6w Mossy Flat-Roof Conservatory (x=0..5, baseline y=8)
    # + Recessed Right 4w Alchemist Herbal Wing (x=6..9, baseline y=7)
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 4w Herbal Alchemist Wing (x=6..9, y=0..7; tucked at x=5) ---
        {"part": "rd_gable_cap_4x2", "x": 6, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 7, "y": 0},
        {"part": "cg_gable_alchemist_4w", "x": 6, "y": 2},
        {"part": "rd_penthouse_wall_4x1", "x": 6, "y": 4},
        {"part": "rd_l_valley_step_1x1", "x": 6, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 7, "y": 5},
        {"part": "rd_skirt_eave_mB", "x": 8, "y": 5},
        {"part": "rd_skirt_eave_r", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "mc_win_ivy_lit_2w", "x": 7, "y": 6},

        # --- Forward Left 6w Clean Stone Flat-Roof Botanical Wing (x=0..5, y=2..8; baseline y=8) ---
        *_flat_parapet_deck(0, 2, 6, 4, ("c11_slab_stone_a", "c11_slab_stone_b")),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 4},
        *[
            {"part": "rd_skirt_eave_mA" if cx % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": 6}
            for cx in range(0, 5)
        ],
        {"part": "rd_skirt_eave_r", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "mc_win_arch_chapel_1w", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c11_flatroof_apothecary_house",
        "name": "평지붕 천창 약초원",
        "enName": "Skylit Flat-Roof Apothecary House",
        "description": "이끼 낀 자연석 벽체 위에 약초 건조용 유리 천창과 동판 환기구를 얹은 평지붕 본채와 증류 굴뚝이 솟은 후면 약제 별채가 단차를 이루는 약초원.",
        "cat": "town",
        "interior": ["apothecary", "pharmacy_shop"],
        "tags": [
            *COMMON_TAGS,
            "약초원",
            "약방",
            "연금술약국",
            "식물천창",
            "apothecary",
            "herbalist",
            "pharmacy",
        ],
        "width": 10,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3,
                "y": 7,
                "w": 1,
                "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c11_flatroof_town_archive` — 평지붕 석조 문서관 (12x10, cat="town")
    # PURE TWO-TIER STEPPED FLAT-ROOF ASHLAR ARCHIVE (ZERO pitched gables!):
    # Forward Left Lower Flat Roof (x=0..5, y=3..9; ground baseline y=9)
    # + Recessed Right Taller 2F Flat Roof (x=6..11, y=0..8; ground baseline y=8)
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # --- Recessed Right 2-Story Flat-Roof Reading Wing (x=6..11, y=0..8; tucked at x=5) ---
        *_flat_parapet_deck(6, 0, 6, 3, ("c11_slab_slate_a", "c11_slab_slate_b")),
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 10, "y": 1},
        *_slate_eave_span(6, 3, 6, right_cap=True),
        # 2F Reading Room Wall (y=4..5)
        {
            "macro": "wall_span",
            "x": 5,
            "y": 4,
            "w": 7,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 4},
        # Molded Ashlar Floor Stringcourse (y=6)
        {
            "macro": "band_span",
            "x": 5,
            "y": 6,
            "w": 7,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        # 1F Recessed Vault Wall (y=7..8; ground baseline y=8 = h-2!)
        {
            "macro": "wall_span",
            "x": 5,
            "y": 7,
            "w": 7,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        # Unbroken vertical AO seam across 2F + band + 1F (y=4..8)
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
        {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 7},
        {"part": "sl_win_lancet_pair_2w", "x": 9, "y": 7},

        # --- Forward Left Lower Flat-Roof Entrance Wing (x=0..5, y=3..9; ground baseline y=9) ---
        *_flat_parapet_deck(0, 3, 6, 4, ("c11_slab_slate_a", "c11_slab_slate_b")),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 4},
        *_slate_eave_span(0, 7, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c11_flatroof_town_archive",
        "name": "평지붕 석조 문서관",
        "enName": "Two-Tier Flat-Roof Stone Archive",
        "description": "박공 없이 낮고 높은 두 단의 석조 파라펫·납판 평지붕 매스가 앞뒤 1타일 단차와 수직 음영으로 맞물리고 쌍아치 납유리창과 채광 천창이 정연한 학술 문서관.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": [
            *COMMON_TAGS,
            "문서관",
            "기록원",
            "석조도서관",
            "학술원",
            "2단평지붕",
            "archive",
            "library",
            "two-tier-flatroof",
        ],
        "width": 12,
        "height": 10,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3,
                "y": 8,
                "w": 2,
                "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c11_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_5_flatroof_buildings()
    pack_doc = emit_pack_outputs(
        "cat11_flatroof_civic_homes",
        "026 스타일 평지붕·단차 민가/공방 5종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat11_flatroof_civic_homes] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
