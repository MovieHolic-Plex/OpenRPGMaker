#!/usr/bin/env python3
"""Category 12 (`cat12_flatroof_commerce_port` — 026 스타일 평지붕·단차 상업/항구/초소 5종).

Built to the `building-gen-v2` spatial-depth & flat-roof art direction:
1. Crisp Flat-Roof Parapet Volumes (standing-seam slate/copper, tarred maritime oak planks,
   warm stone slabs) with clean roofs or minimal purposeful architectural fixtures
   (clerestory lantern cupola, dockside cargo hoist, open oak shade pergola + planter trim).
2. Mandatory 3/4 Spatial Depth Offset: Forward wing (`y = h-1`) vs Recessed wing (`y = h-2`,
   1-tile north depth step!) with crisp vertical AO shadow seams where the masses join.
3. Unified Roof & Material Cohesion: Matching roof hues across flat decks & stepped wings,
   and disciplined horizontal/vertical window alignment with zero opening overlap.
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat12_flatroof_commerce_port"
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000, binary alpha)
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Cool Slate-Teal / Aged Copper-Patina ramp (matches `bg_roof_*` and `nr_gable_*_slate_4w`)
SL_DK0 = pal_color("#071528")
SL_DK1 = pal_color("#212d42")
PAT_DK = pal_color("#374243")
PAT_MD = pal_color("#5b6667")
PAT_GRN0 = pal_color("#3f723e")
PAT_GRN1 = pal_color("#618c3b")

# Weathered Maritime Oak / Timber ramp (matches `wt_*` and `nr_gable_*_wood_4w`)
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_HI = pal_color("#c69250")

# Warm Limestone / Ashlar / Plaster ramp (matches `rd_parapet_*` & `sl_*`)
S_SHD = pal_color("#867972")
S_MD0 = pal_color("#928484")
S_MD1 = pal_color("#ad9d94")
S_LT0 = pal_color("#c8b5a8")
S_LT1 = pal_color("#ebd5c5")
S_LT2 = pal_color("#f0d9c9")
S_CREAM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Clerestory Amber / Brass / Seal accents
G_DEEP = pal_color("#ba7033")
G_AMBER = pal_color("#c97a33")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")
R_SEAL = pal_color("#8a3837")
R_SEAL_DK = pal_color("#6b2c2b")

# Foliage / Boxwood / Vine greens
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#729c44")
F3 = pal_color("#84ab52")
F_HI = pal_color("#8bb14e")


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
        assert bool((self.arr[:, :, 3] == 255).all()), "Flat roof base tile must be 100% opaque"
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
# PART A — AUTHOR 9 NEW `c12_*` FLAT-ROOF & SPATIAL-DEPTH PARTS
# =============================================================================


def _build_roof_timber_flat(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Clean planked maritime flat timber deck roof with tarred pitch seams."""
    cv = GridCanvas(1, 1)
    joints = (3, 11, 6, 14) if not variant_b else (9, 1, 13, 5)
    for plank_idx in range(4):
        y0 = plank_idx * 4
        jx = joints[plank_idx]
        for x in range(16):
            grain = (x * 5 + plank_idx * 3 + (2 if variant_b else 0)) % 7
            c_top = W8 if grain in (0, 1, 4) else (W7 if grain in (2, 5) else W6)
            c_mid1 = W6 if grain in (0, 3, 5) else (W5 if grain in (1, 4) else W4)
            c_mid2 = W5 if grain in (2, 6) else (W4 if grain in (0, 3, 5) else W3)
            cv.px(x, y0, c_top)
            cv.px(x, y0 + 1, c_mid1)
            cv.px(x, y0 + 2, c_mid2)
            cv.px(x, y0 + 3, W2 if (x + plank_idx) % 4 != 0 else W1)
        cv.vline(jx, y0, y0 + 2, W2)
        cv.px((jx - 1) % 16, y0 + 1, I2)
        cv.px((jx + 1) % 16, y0 + 1, I3)
        cv.px((jx + 2) % 16, y0, W_HI)
    return cv.to_opaque_image()


def _build_roof_copper_flat(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Clean standing-seam slate-teal / weathered copper-patina flat metal roof."""
    cv = GridCanvas(1, 1)
    welt_y = 7 if not variant_b else 13
    for y in range(16):
        for x in range(16):
            dither = (x * 3 + y * 5 + (3 if variant_b else 0)) % 8
            if dither in (0, 1):
                c = PAT_MD
            elif dither in (2, 3):
                c = I3
            elif dither == 4:
                c = I5
            elif dither in (5, 6):
                c = PAT_DK
            else:
                c = I2
            if y == welt_y and ((not variant_b and 4 < x < 11) or (variant_b and (x < 3 or x > 12))):
                c = SL_DK1
            elif y == (welt_y + 1) % 16 and ((not variant_b and 4 < x < 11) or (variant_b and (x < 3 or x > 12))):
                c = I6 if x % 2 == 0 else PAT_MD
            cv.px(x, y, c)

    for rx in (3, 11):
        for y in range(16):
            is_clip = (y + (4 if (rx == 11) ^ variant_b else 0)) % 8 == 2
            cv.px(rx - 1, y, PAT_DK)
            cv.px(rx, y, PAT_GRN1 if is_clip else (I7 if y % 3 == 0 else I6))
            cv.px(rx + 1, y, SL_DK1 if y % 2 == 0 else I1)
    return cv.to_opaque_image()


def _build_roof_lantern_cupola_2x2() -> Image.Image:
    """`2x2` (`32x32`) Sleek rooftop clerestory lantern louver/vent cupola (transparent edges)."""
    cv = GridCanvas(2, 2)

    # Crisp rooftop cast shadow (`x=3..29, y=29` + east edge `x=29, y=14..29`)
    cv.hline(3, 29, 29, I0)
    cv.vline(29, 14, 29, I0)

    # Molded pale-ashlar roof curb & lead flashing skirt (`x=3..28, y=25..28`)
    cv.rect(3, 25, 28, 28, S_LT0)
    cv.hline(3, 28, 25, S_WHT)
    cv.hline(3, 28, 26, S_LT2)
    cv.hline(3, 28, 28, I2)

    # Clerestory monitor box (`x=4..27, y=14..24`) with bright limestone pilasters
    cv.rect(4, 14, 27, 24, S_LT1)
    cv.rect(4, 14, 5, 24, S_LT2)
    cv.vline(4, 14, 24, I2)
    cv.rect(15, 14, 16, 24, S_LT2)
    cv.vline(16, 14, 24, S_MD0)
    cv.rect(26, 14, 27, 24, S_MD0)
    cv.vline(27, 14, 24, I1)
    cv.hline(4, 27, 14, I0)  # deep eave soffit shadow under cupola roof

    # Twin warm-lit clerestory louver/glass bays (`x=6..14` and `x=17..25`, `y=15..23`)
    for wx0 in (6, 17):
        cv.rect(wx0, 15, wx0 + 8, 23, W1)
        for ly in range(16, 23):
            if ly == 19:
                cv.hline(wx0 + 1, wx0 + 7, ly, W3)  # horizontal transom louver bar
            else:
                for lx in range(wx0 + 1, wx0 + 8):
                    glow = G_PALE if (ly <= 18 and lx <= wx0 + 5) else (G_GOLD if ly <= 20 else G_AMBER)
                    cv.px(lx, ly, glow)
        cv.vline(wx0 + 4, 16, 22, W2)  # vertical center mullion
        cv.hline(wx0, wx0 + 8, 24, S_WHT)  # crisp projecting stone sill

    # Low 3/4 standing-seam slate/copper hipped cap (`x=2..29, y=4..13`)
    for y in range(4, 14):
        inset = max(0, (11 - y) * 3 // 2)
        xl, xr = 2 + inset, 29 - inset
        for x in range(xl, xr + 1):
            if y == 13:
                c = S_CREAM if x < 16 else I6  # crisp metal drip cornice
            elif x in (xl, xl + 1):
                c = I8 if x == xl else PAT_MD
            elif x in (xr, xr - 1):
                c = I0 if x == xr else SL_DK1
            elif (x - 3) % 5 == 0:
                c = I7 if x < 17 else I4
            elif (x - 3) % 5 == 1:
                c = SL_DK1
            else:
                c = PAT_MD if x < 16 else (PAT_DK if (x + y) % 2 == 0 else I3)
            cv.px(x, y, c)

    # Gleaming brass ridge crest & twin ventilation finials (`x=10..21, y=2..4`)
    cv.hline(10, 21, 4, G_GOLD)
    cv.hline(11, 20, 3, G_PALE)
    cv.px(11, 2, G_GOLD)
    cv.px(20, 2, G_AMBER)

    return cv.to_overlay_image()


def _build_roof_cargo_hoist_2x2() -> Image.Image:
    """`2x2` (`32x32`) High-contrast stone-curbed rooftop cargo hatch, gantry pulley & strapped crate."""
    cv = GridCanvas(2, 2)

    # 1. Fireproof dressed-stone & iron rooftop cargo hatch curb on left (`x=2..16, y=13..27`)
    #    Stone curb contrasts sharply against dark weathered oak deck planks!
    cv.hline(2, 17, 28, I0)
    cv.vline(17, 14, 28, I0)
    cv.rect(2, 13, 16, 27, S_MD0)
    cv.hline(2, 16, 13, S_LT2)
    cv.hline(3, 15, 14, S_LT0)
    cv.vline(2, 13, 27, S_LT1)
    cv.vline(3, 14, 26, S_LT0)
    cv.vline(16, 13, 27, I2)
    cv.hline(2, 16, 27, I1)

    # Recessed dark iron-bound cellar/loft hatch doors (`x=4..14, y=15..25`)
    cv.rect(4, 15, 14, 25, W1)
    for hy in range(16, 25):
        for hx in range(5, 14):
            if hx == 9:
                cv.px(hx, hy, I0)  # center leaf seam
            elif hy in (18, 22):
                cv.px(hx, hy, I6 if hx in (5, 6, 12, 13) else I3)  # forged iron strap hinges
            else:
                cv.px(hx, hy, W4 if hx < 9 else W3)
    cv.px(8, 20, G_GOLD)  # brass lift ring

    # 2. Bolted Iron-Shod Oak Gantry Mast & Cantilever Jib (`x=4..26, y=2..25`)
    # Dark silhouette outline + bright sunlit bevel so gantry pops cleanly over planks!
    cv.rect(5, 2, 8, 25, W1)
    cv.vline(6, 3, 24, W_HI)
    cv.vline(7, 3, 24, W6)
    # Diagonal knee brace (`x=8..14, y=5..11`)
    for step in range(6):
        cv.px(9 + step, 10 - step, W_HI)
        cv.px(9 + step, 11 - step, W2)
    # Horizontal cantilevered jib beam (`x=3..26, y=3..6`)
    cv.hline(3, 26, 3, I0)
    cv.hline(3, 26, 4, G_PALE)
    cv.hline(3, 26, 5, W7)
    cv.hline(3, 26, 6, I0)
    # Forged steel masthead collar & end-sheave bracket
    cv.rect(5, 3, 8, 6, I2)
    cv.px(6, 4, S_WHT)
    cv.rect(23, 3, 26, 6, I3)
    cv.px(24, 4, I8)

    # 3. Gleaming iron pulley wheel (`x=22..25, y=7..10`) + taut golden-hemp hoist cable
    cv.rect(22, 7, 25, 10, I1)
    cv.px(23, 7, S_WHT)
    cv.px(22, 8, I7)
    cv.px(24, 8, I6)
    cv.vline(23, 11, 15, G_PALE)
    cv.vline(24, 11, 15, W2)
    cv.hline(22, 25, 15, I7)  # forged cargo hook + sling ring

    # 4. Pale Pine & Canvas-Tarped Port Crate (`x=18..29, y=15..27`) — crisp high contrast!
    cv.hline(18, 30, 28, I0)
    cv.vline(30, 16, 28, I0)
    cv.rect(18, 15, 29, 27, I0)  # crisp 1px dark perimeter outline
    # Sunlit canvas/pine top lid (`x=19..28, y=16..19`)
    cv.rect(19, 16, 28, 19, S_LT1)
    cv.hline(19, 28, 16, S_WHT)
    cv.hline(19, 28, 19, S_LT0)
    # Light pine slatted crate front (`x=19..28, y=20..26`) with diagonal brace & crimson customs seal!
    cv.rect(19, 20, 28, 26, W_HI)
    cv.hline(19, 28, 20, W4)
    cv.vline(19, 20, 26, G_PALE)
    cv.vline(28, 20, 26, W5)
    for d in range(6):
        cv.px(21 + d, 21 + d, G_PALE)
        cv.px(21 + d, 26 - d, W6)
    # Red wax/stencil port customs mark (`x=25..26, y=17..18`) + iron corner plates
    cv.rect(25, 17, 26, 18, R_SEAL)
    cv.px(25, 17, R_SEAL_DK)
    for cx, cy in ((19, 20), (28, 20), (19, 26), (28, 26)):
        cv.px(cx, cy, I3)

    return cv.to_overlay_image()


def _build_roof_pergola_2x2() -> Image.Image:
    """`2x2` (`32x32`) Crisp orthogonal 3/4 open oak shade pergola with trailing vines."""
    cv = GridCanvas(2, 2)

    # 1. Rear & Front oak column pairs in strict 3/4 orthographic projection (`x=4..5` and `x=26..27`)
    #    Rear posts stand at `y=5..17`; Front posts stand at `y=13..28`!
    for px0 in (4, 26):
        # Rear post + stone shoe (`y=5..18`)
        cv.vline(px0, 5, 16, W7)
        cv.vline(px0 + 1, 5, 16, W1)
        cv.rect(px0, 17, px0 + 1, 18, I3)
        cv.px(px0 + 2, 18, I0)
        # Front post + carved limestone plinth (`y=13..28`)
        cv.vline(px0, 13, 26, W_HI)
        cv.vline(px0 + 1, 13, 26, W2)
        cv.rect(px0, 27, px0 + 1, 28, S_LT0)
        cv.px(px0, 27, S_WHT)
        cv.px(px0 + 2, 28, I0)

    # 2. Orthogonal north-south side tie-beams (`x=4..5` and `x=26..27`, `y=4..14`) + 4 open interior rafters!
    #    Open cobble floor shows cleanly between rafters (`x=7..8`, `11..13`, `16..18`, `21..23`)!
    for rx in (4, 9, 14, 19, 24, 26):
        cv.vline(rx, 3, 15, W_HI if rx in (4, 26) else W8)
        cv.vline(rx + 1, 3, 15, W2)

    # 3. Projecting North & South horizontal oak lintel beams (`x=2..29`, `y=4..5` and `y=13..15`)
    cv.hline(2, 29, 4, G_PALE)
    cv.hline(2, 29, 5, W5)
    cv.hline(2, 29, 6, W1)

    cv.hline(2, 29, 13, G_PALE)
    cv.hline(2, 29, 14, W6)
    cv.hline(2, 29, 15, W1)  # crisp lintel shadow

    # 4. Tasteful trailing vine garland along NW corner & front-left beam (airy & balanced!)
    vine_pts = [
        (4, 3, F2), (5, 3, F_HI), (6, 4, F1), (7, 4, F_HI), (8, 5, F2), (9, 5, F0),
        (6, 5, F0), (7, 6, F2), (8, 6, F3), (10, 4, F2), (11, 5, F_HI),
        (4, 12, F2), (5, 13, F_HI), (6, 13, F2), (7, 14, F_HI), (8, 14, F1),
        (5, 15, F0), (4, 16, F1), (5, 16, F2), (4, 17, F0),
        (24, 12, F2), (25, 13, F_HI), (26, 14, F1), (25, 15, F0),
    ]
    for vx, vy, vc in vine_pts:
        cv.px(vx, vy, vc)
    cv.px(7, 5, G_PALE)
    cv.px(6, 14, S_WHT)
    cv.px(25, 14, G_PALE)

    return cv.to_overlay_image()


def _build_roof_planter_trim_2x1() -> Image.Image:
    """`2x1` (`32x16`) Neat carved-stone parapet boxwood planter strip (transparent edges)."""
    cv = GridCanvas(2, 1)

    cv.hline(3, 29, 14, I0)
    cv.px(29, 13, I0)

    cv.rect(2, 8, 28, 13, S_LT0)
    cv.hline(2, 28, 8, S_WHT)
    cv.hline(2, 28, 9, S_MD0)
    cv.vline(2, 8, 13, S_LT2)
    cv.vline(28, 8, 13, S_SHD)
    cv.hline(2, 28, 13, I2)
    cv.vline(15, 9, 12, S_MD0)
    cv.vline(16, 10, 12, S_LT2)

    cv.hline(4, 26, 7, W1)
    for y in range(3, 8):
        inset = 1 if y == 3 else 0
        for x in range(3 + inset, 28 - inset):
            if y == 3 and x in (9, 15, 21):
                continue
            tex = (x * 3 + y * 5) % 6
            if y <= 4:
                c = F_HI if tex in (0, 1, 3) else F2
            elif y == 5:
                c = F2 if tex in (0, 2, 4) else F1
            else:
                c = F0 if tex in (0, 1, 3) else F1
            cv.px(x, y, c)

    return cv.to_overlay_image()


def _build_ao_seam_left_1x3() -> Image.Image:
    """`1x3` (`16x48`) Crisp vertical AO shadow seam along `x=13..15` for recessed LEFT wings."""
    cv = GridCanvas(1, 3)
    for y in range(48):
        cv.px(15, y, I0)
        cv.px(14, y, I1 if y % 2 == 0 else I2)
        if y % 2 == 0:
            cv.px(13, y, S_SHD)
    return cv.to_overlay_image()


def author_c12_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_build_roof_timber_flat(variant_b=False), PARTS_DIR / "c12_roof_timber_flat_a.png", check_dark0=True),
        save_verified_part(_build_roof_timber_flat(variant_b=True), PARTS_DIR / "c12_roof_timber_flat_b.png", check_dark0=True),
        save_verified_part(_build_roof_copper_flat(variant_b=False), PARTS_DIR / "c12_roof_copper_flat_a.png", check_dark0=True),
        save_verified_part(_build_roof_copper_flat(variant_b=True), PARTS_DIR / "c12_roof_copper_flat_b.png", check_dark0=True),
        save_verified_part(_build_roof_lantern_cupola_2x2(), PARTS_DIR / "c12_roof_lantern_cupola_2x2.png"),
        save_verified_part(_build_roof_cargo_hoist_2x2(), PARTS_DIR / "c12_roof_cargo_hoist_2x2.png"),
        save_verified_part(_build_roof_pergola_2x2(), PARTS_DIR / "c12_roof_pergola_2x2.png"),
        save_verified_part(_build_roof_planter_trim_2x1(), PARTS_DIR / "c12_roof_planter_trim_2x1.png"),
        save_verified_part(_build_ao_seam_left_1x3(), PARTS_DIR / "c12_ao_seam_left_1x3.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 5 DISTINCT 026-STYLE STEPPED FLAT-ROOF BUILDINGS
# =============================================================================

COMMON_FLATROOF_TAGS = [
    "평지붕",
    "단차",
    "옥상난간",
    "파라펫",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "parapet",
]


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


def build_5_flatroof_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    cobble_tiles = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 1. `c12_flatroof_harbour_customs` — 항구 평지붕 단차 세관 (12x9, cat: harbour)
    #    Forward Left Wing (`x=0..7`, baseline `y=8`) with clean standing-seam
    #    copper/slate flat roof + Recessed Taller Slate-Gable Office Wing
    #    (`x=8..11`, baseline `y=7` = 1 tile north!) + seamless AO step shadow.
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Right Taller 2F Slate-Gable Office Wing (`x=8..11`, baseline `y=7`, 1 tile north!)
        # Dark slate backing at `x=7, y=6..7` fills the 2px right-quoin inset of `sl_wall_plinth_r` with shadow!
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
        {"part": "nr_gable_cap_slate_4w", "x": 8, "y": 0},
        {"part": "nr_gable_front_slate_4w", "x": 8, "y": 2},
        {"macro": "band_span", "x": 8, "y": 5, "w": 4, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },

        # Forward Left Flat-Roof Ashlar Customs House (`x=0..7`, baseline `y=8`)
        *_flat_parapet_deck(0, 2, 8, 3, copper_tiles),
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },

        # Crisp vertical AO shadow seams along the `x=8` step-back junction
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Disciplined windows, iron customs arch entrance & maritime heraldry
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "tc2_banner_crest_alt_1x2", "x": 6, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c12_flatroof_harbour_customs",
        "name": "항구 평지붕 단차 세관",
        "enName": "Stepped Flat-Roof Harbour Customs House",
        "description": "청회색 거멀접기 동판·슬레이트 평지붕과 석조 파라펫으로 마감된 전방 다듬돌 세관 본관 뒤로, 1칸 북쪽에 단차를 둔 슬레이트 박공 감독관 집무동이 맞물린 항구 세관.",
        "cat": "harbour",
        "interior": ["waiting_room", "storeroom"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "항구", "세관", "관세청", "해운청", "다듬돌", "동판지붕",
            "harbour", "customs", "port-authority", "ashlar", "copper-roof",
        ],
        "width": 12,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c12_flatroof_guild_exchange` — 평지붕 상인 교역소 (13x10, cat: town)
    #    Grand 2-story Forward Brick-Guild + Ashlar Exchange (`x=0..7`, `y=1..9`,
    #    baseline `y=9`) crowned with copper/slate flat roof & central clerestory
    #    lantern cupola + Recessed Stepped Flat-Roof Ashlar Counting Wing
    #    (`x=8..12`, `y=3..8`, baseline `y=8` = 1 tile north!).
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Dark slate shadow backing at `x=7, y=5..8` so 2px quoin inset of forward wing casts dark AO!
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 7},

        # Recessed Right Ashlar Counting Wing (`x=8..12`, baseline `y=8`, 1 tile north!)
        *_flat_parapet_deck(8, 3, 5, 2, copper_tiles, west_parapet=False, east_parapet=True),
        {
            "macro": "band_span",
            "x": 8, "y": 6, "w": 5,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 5,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },

        # Forward 2F Brick-Guild + 1F Ashlar Main Exchange (`x=0..7`, baseline `y=9`)
        *_flat_parapet_deck(0, 1, 8, 3, copper_tiles),
        # Central architectural clerestory lantern cupola (`x=3..4, y=2..3`)
        {"part": "c12_roof_lantern_cupola_2x2", "x": 3, "y": 2},
        # 2F Brick Guild hall (`x=0..7, y=5..6`)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        # Cornice molding (`x=0..7, y=7`)
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 8,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 1F Ashlar Ground Base (`x=0..7, y=8..9`)
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 8,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },

        # Vertical AO shadow seams cast onto the recessed right counting wing (`x=8, y=4..8`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},

        # Symmetric 2F & 1F window alignment (`x=1`, `x=3..4`, `x=6`) + recessed wing (`x=9..10`)
        {"part": "bg_win_merchant_1w", "x": 1, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 3, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 5},

        {"part": "bg_win_merchant_1w", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 2, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 8},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 8},

        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c12_flatroof_guild_exchange",
        "name": "평지붕 상인 교역소",
        "enName": "Flat-Roof Merchant Guild Exchange",
        "description": "붉은 길드 벽돌 2층과 다듬돌 1층이 조화를 이루는 평지붕 본관 중앙에 고측창 채광 큐폴라가 솟아 있고, 우측 뒤로 한 단 물러난 평지붕 회계 별관이 이어진 상인 교역소.",
        "cat": "town",
        "interior": ["great_hall", "shop"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "교역소", "상인길드", "거래소", "상공회의소", "채광창", "큐폴라",
            "guild", "exchange", "merchant-hall", "commerce", "cupola",
        ],
        "width": 13,
        "height": 10,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c12_flatroof_maritime_warehouse` — 부두 평지붕 보세창고 (12x9, cat: harbour)
    #    Reverse-L stepped layout for silhouette variety:
    #    Recessed Left Timber Office Annex (`x=0..3`, baseline `y=7` = 1 tile north!)
    #    + Forward Right Flat-Plank-Roof Bonded Warehouse (`x=4..11`, baseline `y=8`)
    #    with low stone parapet, oak tie-beam band & dockside rooftop cargo hoist!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Dark shadow backing at `x=4, y=4..7` behind `wt_wall_*_l` 2px inset so step seam is 100% dark!
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # Recessed Left Timber Office Annex (`x=0..3`, baseline `y=7`, 1 tile north!)
        {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_wood_4w", "x": 0, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 4,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 6},
        # Crisp vertical AO shadow seam along `x=3` cast by forward right warehouse!
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Forward Right Flat-Roof Timber & Stone Bonded Warehouse (`x=4..11`, baseline `y=8`)
        *_flat_parapet_deck(4, 1, 8, 2, timber_tiles),
        # High-contrast stone-curbed rooftop hatch, gantry pulley & strapped crate (`x=8..9, y=1..2`)
        {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 1},
        # 2F Weathered Timber Loft (`x=4..11, y=4..5`)
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 8,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        # Heavy Harbor Timber Tie-Beam Band (`x=4..11, y=6`)
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 8,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Heavy Cobble Port Foundation (`x=4..11, y=7..8`)
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 8,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },

        # Disciplined cargo loft shutters & 1F port openings (`x=5..6`, `x=7..8`, `x=9..10`)
        {"part": "wt_win_net_shutter_2w", "x": 5, "y": 4},
        {"part": "wt_win_net_shutter_2w", "x": 9, "y": 4},

        {"part": "wt_win_porthole_1w", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "wt_win_porthole_1w", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c12_flatroof_maritime_warehouse",
        "name": "부두 평지붕 보세창고",
        "enName": "Flat-Roof Maritime Bonded Warehouse",
        "description": "역청 마감 참나무 널빤지 평지붕 위에 화물 도르래 인양기가 설치된 전방 석조·판자 보세창고와, 좌측 뒤로 1칸 물러선 목조 화물 감독 별관이 결합된 부두 창고.",
        "cat": "harbour",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "창고", "보세창고", "항구창고", "부두", "화물인양기", "목조창고",
            "warehouse", "harbour", "port-storage", "cargo-hoist", "maritime",
        ],
        "width": 12,
        "height": 9,
        "stamps": b3_stamps,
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
    # 4. `c12_flatroof_pergola_inn` — 평지붕 페르골라 여관 (12x9, cat: town)
    #    Echoes `#026`'s beloved stepped flat-roof + terracotta-gable silhouette
    #    with warm half-timber plaster & stone walls, clean cobblestone roof deck,
    #    airy oak shade pergola (`c12_roof_pergola_2x2`) + neat boxwood planter!
    #    (Featured animated GIF index = 3!)
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Dark shadow backing at `x=7, y=6..7` + Recessed Right 1F (`x=8..11, y=6..7`, baseline `y=7`!)
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },

        # Forward Left Flat-Roof Wing (`x=0..7`, baseline `y=8`)
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},
        *_flat_parapet_deck(1, 2, 6, 3, cobble_tiles),
        # Orthogonal airy rooftop shade pergola + boxwood planter trim (NOT crowded!)
        {"part": "c12_roof_pergola_2x2", "x": 2, "y": 3},
        {"part": "c12_roof_planter_trim_2x1", "x": 4, "y": 4},
        # Unified terracotta eave skirt under flat terrace (`x=1..7, y=6`)
        *[{"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 6} for cx in range(1, 7)],
        {"part": "rd_skirt_eave_r", "x": 7, "y": 6},

        # Right Elevated 2F Terracotta-Gable Lodge (`x=7..11, y=0..5`)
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

        # Forward Left 1F Warm Half-Timber Plaster & Stone Wall (`x=0..7, y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },

        # Vertical AO shadow seam on recessed right lodge (`x=8, y=6..7`)
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Disciplined warm hospitality windows, twin lamp & double entrance
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "ci_win_green_1w", "x": 6, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c12_flatroof_pergola_inn",
        "name": "평지붕 페르골라 여관",
        "enName": "Stepped Flat-Roof Pergola Inn",
        "description": "정갈한 조약돌 평지붕 위에 개방형 참나무 그늘 페르골라와 회양목 화단만 단정하게 놓이고, 우측 뒤로 1칸 물러선 테라코타 박공 2층 숙소동이 조화를 이루는 여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "여관", "주점", "숙소", "페르골라", "옥상정원", "루프탑여관",
            "inn", "tavern", "lodge", "pergola", "rooftop-terrace",
        ],
        "width": 12,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c12_flatroof_watch_bastion` — 평지붕 성곽 경비초소 (11x9, cat: castle)
    #    Crisp flat-roof stone guardhouse (`x=0..7`, baseline `y=8`) overlapping
    #    cleanly in front of a Recessed Taller Crenellated Corner Watch-Wing
    #    (`x=7..10`, baseline `y=7` = 1 tile north!) with vertical AO shadow seam,
    #    arrow slits & heraldic banner!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Taller Right Crenellated Granite Watch-Wing (`x=7..10, y=0..7`, baseline `y=7`!)
        # Shaft spans `x=7 col 8 .. x=10 col 7`, tucking 8px behind Forward Guardhouse (`x=0..7`) with 0px gap!
        {"part": "cf_tower_granite_top_4w", "x": 7, "y": 0},
        {"part": "cf_tower_granite_shaft_4w", "x": 7, "y": 4},
        {"part": "cf_tower_granite_base_4w", "x": 7, "y": 6},

        # Forward Left Flat-Roof Fortified Granite Guardhouse (`x=0..7`, baseline `y=8`)
        *_flat_parapet_deck(0, 3, 8, 2, cobble_tiles),
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },

        # Crisp vertical AO shadow seams along `x=8` where forward guardhouse projects south of watch-wing!
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Symmetric arrow slits (`x=1`, `x=6`), heraldic crest banner, watch lantern & arched bastion gate
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
        {"part": "tc2_banner_crest_alt_1x2", "x": 2, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c12_flatroof_watch_bastion",
        "name": "평지붕 성곽 경비초소",
        "enName": "Stepped Flat-Roof Watch Bastion",
        "description": "석조 파라펫 평지붕으로 덮인 전방 화강암 경비 본채 뒤로, 총안과 성가퀴 평지붕을 갖춘 후방 모서리 감시탑 날개가 1칸 북쪽에 물러서서 입체 공간감을 이루는 성곽 초소.",
        "cat": "castle",
        "interior": ["barracks", "guard_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "경비초소", "초소", "성곽", "망루", "병영", "검문소", "화강암",
            "bastion", "guardhouse", "watchtower", "castle", "barracks", "outpost",
        ],
        "width": 11,
        "height": 9,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c12_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_5_flatroof_buildings()
    pack_doc = emit_pack_outputs(
        "cat12_flatroof_commerce_port",
        "026 스타일 평지붕·단차 상업/항구/초소 5종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=3,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat12_flatroof_commerce_port] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
