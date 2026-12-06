#!/usr/bin/env python3
"""Category 16 (`cat16_flatroof_workshops` — 평지붕 장인 공방·인쇄소·제조소 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular & Spatial Depth Laws (SD1~SD5):
  - SD1: Mandatory ±1~2 tile north/south baseline offsets across every multi-mass workshop
    with continuous vertical AO shadow seams (`lf_ao_wing_seam_1x3`, `rd_ao_seam_right_1x2`,
    `c12_ao_seam_left_1x3`).
  - SD2: Unified flat-roof & secondary-wing roof palettes and aligned horizontal/vertical
    window grids (`C_NO_OPENING_OVERLAP == 0`).
  - SD3: Authentic 3/4 orthographic volume on every skylight, drying frame, clockwork gear
    turbine, and stepped parapet mass.
  - SD4: Clean, uncrowded `#026`/`cat11`/`cat12`-lineage flat roofs paired with authentic
    artisan rooftop & yard fixtures across 10 dramatically diverse silhouettes:
      1. `c16_skylight_printing_press`   — 톱니천창 평지붕 인쇄소 (11x9, large)
      2. `c16_flat_brick_foundry`        — 평지붕 이중굴뚝 적벽돌 주조소 (12x9, large)
      3. `c16_clockwork_tinker_lab`      — 태엽·톱니 평지붕 발명가 공방 (10x10, large)
      4. `c16_riverside_dyeworks`        — 평지붕 염색·직물 건조 공방 (11x9, large)
      5. `c16_stepped_glassworks`        — 단차 평지붕 유리 세공소 (10x9, large)
      6. `c16_weaver_loom_mill`          — 평지붕 방직·베틀 작업장 (12x8, large)
      7. `c16_cooperage_barrel_yard`     — 평지붕 통장이·오크통 제작소 (10x8, large)
      8. `c16_stone_bullion_mint`        — 석조 평지붕 조폐국·금화 주조소 (12x9, large)
      9. `c16_wheelwright_carriage_shed` — 평지붕 수레·마차 목공소 (10x7, medium)
     10. `c16_lplan_bookbindery`         — L자 평지붕 제본·양피지 공방 (10x9, large)
  - SD5: True 2-layer separation (`pv=0`, `overlap=0`, `pixelDiff=0`) + 24x32 animated doors.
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat16_flatroof_workshops"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# LOCKED 91-COLOR BEODEUL CITY PALETTE TOKENS (`beodeul-city.json`, zero #000000)
# =============================================================================

# Iron / Slate / Basalt / Ashlar greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#5b6667")
I5 = pal_color("#777579")
I6 = pal_color("#797a84")
I7 = pal_color("#929391")
I8 = pal_color("#a8aaa7")
I9 = pal_color("#c4c6c3")
S_CREAM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster / Parchment / Limestone
P_SHD = pal_color("#867972")
P_MD0 = pal_color("#9a8c81")
P_MD1 = pal_color("#b1a094")
P_LT0 = pal_color("#c8b5a8")
P_LT1 = pal_color("#e5d4c3")
P_LT2 = pal_color("#ebd5c5")
P_LT3 = pal_color("#f4ddcc")

# Sky Glass / Indigo Dye
B_DK0 = pal_color("#071528")
B_DK1 = pal_color("#201e45")
B_SLATE = pal_color("#212d42")
B_IND0 = pal_color("#2e2b66")
B_IND1 = pal_color("#524cb1")
B_IND2 = pal_color("#5650b5")
B_GLS = pal_color("#cbc6e5")
B_GLS_HI = pal_color("#ccc7e6")

# Crimson / Madder Red Dye & Brick
R_DK0 = pal_color("#341826")
R_DK1 = pal_color("#502120")
R_BRG = pal_color("#6b2c2b")
R_MD0 = pal_color("#793130")
R_MD1 = pal_color("#8a3837")
R_HI0 = pal_color("#923b3a")
R_VIVID = pal_color("#a40100")
R_PINK = pal_color("#e0cbcb")
R_ROSE = pal_color("#e8d2d2")

# Oxidized Copper / Teal & Emerald Herb Dye
T_DK = pal_color("#374243")
T_HI = pal_color("#3fa2ae")
G_DK = pal_color("#3f723e")
G_MD0 = pal_color("#618c3b")
G_MD1 = pal_color("#729c44")
G_HI0 = pal_color("#84ab52")
G_HI1 = pal_color("#8bb14e")

# Seasoned Oak / Timber / Brass / Bullion Gold
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_AMB = pal_color("#c97a33")
W_HI = pal_color("#c69250")
GOLD = pal_color("#fbc10d")
GOLD_LT = pal_color("#f0df97")

COMMON_WORKSHOP_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "공방",
    "작업장",
    "장인",
    "제조소",
    "파라펫",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "workshop",
    "craft",
    "industry",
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
# PART A — AUTHOR 9 NEW INDUSTRIAL FLAT-ROOF PARTS (`c16_*`)
# =============================================================================


def _build_slab_foundry_iron_a() -> Image.Image:
    """`1x1` (`16x16`) Bolted cast-iron / basalt industrial foundry cooling-deck plate (opaque)."""
    cv = GridCanvas(1, 1)
    cv.rect(0, 0, 15, 15, I2)
    # Two bolted heavy iron deck plates (y=0..7, y=8..15) with staggered vertical joints
    for py, jx in ((0, 7), (8, 15)):
        cv.rect(0, py + 1, 15, py + 6, I3)
        cv.hline(0, 15, py, I6)        # sunlit top plate bevel
        cv.hline(0, 15, py + 7, I1)    # recessed cooling seam
        cv.vline(jx, py, py + 7, I1)
        cv.vline((jx + 1) % 16, py + 1, py + 6, I6)
    # Subtle cooling-channel rib & steel rivet heads
    cv.hline(1, 5, 4, I4)
    cv.hline(9, 13, 12, I4)
    for rx, ry in ((2, 2), (5, 2), (10, 2), (13, 2), (2, 10), (6, 10), (10, 10), (13, 10)):
        cv.px(rx, ry, I8)
        cv.px(rx, ry + 1, I1)
    return cv.to_opaque_image()


def _build_roof_sawtooth_2x1() -> Image.Image:
    """`2x1` (`32x16`) Industrial north-light sawtooth skylight row for flat workshop roofs."""
    cv = GridCanvas(2, 1)

    # Rooftop drop shadow along south & east edges (transparent 1-2px outer border preserved!)
    cv.hline(3, 29, 14, I0)
    cv.vline(29, 3, 14, I0)

    # Dressed limestone & lead flashing base curb (`x=2..28, y=2..13`)
    cv.rect(2, 2, 28, 13, I2)
    cv.hline(2, 28, 13, I9)
    cv.hline(2, 28, 12, I6)

    # Sloped standing-seam slate/metal sawtooth north hood (`x=2..28, y=1..5`)
    cv.hline(3, 27, 1, S_CREAM)  # gleaming metal ridge flash
    cv.hline(2, 28, 2, I8)
    cv.hline(2, 28, 3, I4)
    cv.hline(2, 28, 4, T_DK)
    cv.hline(2, 28, 5, I0)       # crisp eave lip over angled glass
    for sx in (3, 9, 15, 21, 27):
        cv.vline(sx, 2, 4, I7)
        cv.vline(sx + 1, 2, 4, B_SLATE)

    # Steep south-facing glazed clerestory face (`x=3..27, y=6..11`) — 4 industrial skylight bays
    cv.rect(3, 6, 27, 11, I0)
    cv.vline(2, 2, 12, I8)
    cv.vline(28, 2, 12, I1)
    cv.vline(15, 5, 12, I6)  # central cast-iron structural mullion post

    bays = [(4, 8), (10, 14), (17, 21), (23, 26)]
    for bi, (x0, x1) in enumerate(bays):
        cv.rect(x0, 6, x1, 11, B_IND0)
        cv.rect(x0, 6, x1, 8, B_IND1)
        # Diagonal sky-blue & crisp white specular glass reflection
        cv.px(x0, 6, S_WHT)
        cv.px(x0 + 1, 6, B_GLS_HI)
        cv.px(x0, 7, B_GLS)
        cv.px(x0 + 1, 8, B_IND2)
        cv.px(x0 + 2, 7, B_GLS)
        # Warm golden craft-bench lantern glow at bottom of panes
        cv.hline(x0 + 1, x1, 10, GOLD_LT if bi in (1, 2) else W_HI)
        cv.hline(x0, x1, 11, GOLD if bi in (1, 2) else W_AMB)

    return cv.to_overlay_image()


def _build_roof_dye_racks_2x2() -> Image.Image:
    """`2x2` (`32x32`) Colorful dyed fabric bolts hanging neatly on two 3/4 rooftop oak drying frames."""
    cv = GridCanvas(2, 2)

    def draw_bolt(x0: int, x1: int, y_bar: int, y_bot: int, c_hi: tuple, c_mid: tuple, c_shd: tuple, c_hem: tuple) -> None:
        # Fabric folded over top oak pole (`y_bar .. y_bar+1`)
        cv.hline(x0, x1, y_bar, c_hi)
        cv.hline(x0, x1, y_bar + 1, c_mid)
        # Hanging pleated cloth sheet (`y_bar+2 .. y_bot-1`)
        for y in range(y_bar + 2, y_bot):
            for x in range(x0, x1 + 1):
                pleat = (x - x0) % 3
                if x == x0:
                    col = c_hi
                elif x == x1:
                    col = c_shd
                elif pleat == 0:
                    col = c_hi if y < y_bar + 5 else c_mid
                elif pleat == 1:
                    col = c_mid
                else:
                    col = c_shd
                cv.px(x, y, col)
        # Crisp woven selvedge border & fringe hem at bottom
        cv.hline(x0, x1, y_bot - 1, c_hem)
        for fx in range(x0, x1 + 1, 2):
            cv.px(fx, y_bot, c_shd)

    # --- 1. Rear 3/4 Oak Drying Frame (`x=3..28, y=2..15`) ---
    cv.hline(3, 29, 15, I0)
    for px0 in (3, 27):
        cv.vline(px0, 2, 14, W_HI)
        cv.vline(px0 + 1, 2, 14, W3)
        cv.hline(px0 - 1, px0 + 1, 14, I6)  # stone foot shoe
    cv.hline(2, 29, 3, GOLD_LT)
    cv.hline(2, 29, 4, W6)
    # Rear Left Bolt: Royal Indigo (`x=6..14, y=3..13`)
    draw_bolt(6, 14, 3, 13, B_GLS_HI, B_IND2, B_IND0, S_CREAM)
    # Rear Right Bolt: Saffron Gold Silk (`x=17..25, y=3..13`)
    draw_bolt(17, 25, 3, 13, GOLD_LT, GOLD, W8, R_MD1)

    # --- 2. Front 3/4 Oak Drying Frame (`x=3..28, y=16..29`) ---
    cv.hline(3, 29, 29, I0)
    for px0 in (3, 27):
        cv.vline(px0, 16, 28, W_HI)
        cv.vline(px0 + 1, 16, 28, W3)
        cv.hline(px0 - 1, px0 + 1, 28, I6)
    cv.hline(2, 29, 17, GOLD_LT)
    cv.hline(2, 29, 18, W6)
    # Front Left Bolt: Madder Crimson Scarlet (`x=6..14, y=17..27`)
    draw_bolt(6, 14, 17, 27, R_ROSE, R_HI0, R_BRG, GOLD_LT)
    # Front Right Bolt: Emerald Herb-Dyed Linen (`x=17..25, y=17..27`)
    draw_bolt(17, 25, 17, 27, G_HI1, G_MD1, G_DK, P_LT2)

    return cv.to_overlay_image()


def _build_roof_gear_vent_2x2() -> Image.Image:
    """`2x2` (`32x32`) Brass clockwork exhaust turbine & meshing cogwheel cupola for tinker lab."""
    cv = GridCanvas(2, 2)

    # Rooftop drop shadow (`x=4..29, y=29`, `x=29, y=16..29`)
    cv.hline(4, 29, 29, I0)
    cv.vline(29, 16, 29, I0)

    # Molded ashlar & riveted iron roof curb (`x=4..27, y=23..28`)
    cv.rect(4, 23, 27, 28, P_LT0)
    cv.hline(4, 27, 23, S_WHT)
    cv.hline(4, 27, 24, P_LT2)
    cv.hline(4, 27, 28, I1)
    cv.vline(4, 23, 28, P_LT2)
    cv.vline(27, 23, 28, I1)

    # Oxidized copper-teal & iron exhaust monitor drum (`x=6..25, y=11..22`)
    cv.rect(6, 11, 25, 22, T_DK)
    cv.vline(6, 11, 22, T_HI)
    cv.vline(7, 11, 22, I4)
    cv.vline(24, 11, 22, I1)
    cv.vline(25, 11, 22, I0)
    cv.hline(6, 25, 11, I8)
    # Glowing amber steam/furnace louver vents visible on housing (`x=15..22, y=13..16`)
    for ly in (13, 15):
        cv.hline(16, 22, ly, GOLD)
        cv.hline(16, 22, ly + 1, W2)

    # Helper to draw a crisp toothed brass cogwheel
    def draw_cog(cx: float, cy: float, r_outer: float, r_rim: float, r_hub: float) -> None:
        x_min, x_max = int(cx - r_outer - 1), int(cx + r_outer + 1)
        y_min, y_max = int(cy - r_outer - 1), int(cy + r_outer + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx, dy = x - cx, y - cy
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                tooth = math.cos(ang * 8.0) > 0.25
                if r_rim < dist <= r_outer and tooth:
                    cv.px(x, y, GOLD_LT if (dx + dy) < 0 else W8)
                elif r_hub < dist <= r_rim:
                    if dist >= r_rim - 1.1:
                        cv.px(x, y, GOLD if (dx + dy) < 1 else W_AMB)
                    elif abs(dx) <= 0.8 or abs(dy) <= 0.8:
                        cv.px(x, y, W_HI)  # cross spokes
                    else:
                        cv.px(x, y, W1)    # dark recess between spokes
                elif dist <= r_hub:
                    cv.px(x, y, S_WHT if dist < 1.1 else GOLD)

    # Secondary meshing brass pinion gear on right (`cx=20.5, cy=18.5`)
    draw_cog(20.5, 18.5, 5.2, 3.8, 1.5)
    # Primary large brass master cogwheel on front-left (`cx=11.5, cy=16.0`)
    draw_cog(11.5, 16.0, 6.6, 5.0, 1.8)

    # Top horizontal copper-and-brass exhaust turbine dome & anemometer vanes (`x=7..24, y=2..10`)
    cv.hline(7, 24, 10, I0)
    cv.rect(8, 7, 23, 9, T_DK)
    cv.hline(8, 23, 7, T_HI)
    for vx in (9, 12, 15, 18, 21):
        cv.vline(vx, 7, 9, GOLD_LT if vx <= 15 else GOLD)
        cv.vline(vx + 1, 7, 9, I1)
    # Domed brass cap + lightning/wind finial (`x=10..21, y=2..6`)
    cv.hline(10, 21, 6, GOLD)
    cv.hline(12, 19, 5, GOLD_LT)
    cv.hline(14, 17, 4, S_WHT)
    cv.vline(15, 2, 4, GOLD_LT)
    cv.vline(16, 2, 4, W8)
    cv.hline(13, 18, 3, GOLD)

    return cv.to_overlay_image()


def _draw_sign_bracket(cv: GridCanvas, plaque_fill: tuple, border_hi: tuple, border_shd: tuple) -> None:
    """Shared crisp wrought-iron wall bracket & hanging shield/plaque (`1x1`, transparent margins)."""
    cv.vline(1, 1, 7, I1)
    cv.vline(2, 2, 6, I5)
    cv.hline(2, 13, 2, I1)
    cv.px(14, 1, GOLD)
    cv.px(14, 2, I3)
    cv.px(5, 3, I6)
    cv.px(5, 4, I1)
    cv.px(11, 3, I6)
    cv.px(11, 4, I1)
    # Drop shadow
    cv.vline(14, 6, 13, I0)
    cv.hline(4, 13, 14, I0)
    # Plaque (`x=3..13, y=5..13`)
    cv.rect(3, 5, 13, 13, plaque_fill)
    cv.hline(3, 13, 5, border_hi)
    cv.vline(3, 5, 13, border_hi)
    cv.vline(13, 5, 13, border_shd)
    cv.hline(3, 13, 13, border_shd)


def _build_sign_press_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging printing-press & illuminated parchment broadsheet sign."""
    cv = GridCanvas(1, 1)
    _draw_sign_bracket(cv, B_DK1, W_HI, W3)
    # Golden screw-press T-bar at top of plaque (`y=6..7`)
    cv.hline(5, 11, 6, GOLD_LT)
    cv.px(8, 7, GOLD)
    # Crisp white/ivory broadsheet page (`x=5..11, y=8..12`) with red rubric initial & ink lines
    cv.rect(5, 8, 11, 12, P_LT3)
    cv.hline(5, 11, 8, S_WHT)
    cv.rect(6, 9, 7, 10, R_VIVID)  # illuminated crimson drop-cap!
    cv.hline(9, 10, 9, I1)
    cv.hline(9, 10, 10, I2)
    cv.hline(6, 10, 11, I1)
    return cv.to_overlay_image()


def _build_sign_gear_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging gleaming brass cogwheel tinker sign."""
    cv = GridCanvas(1, 1)
    _draw_sign_bracket(cv, B_SLATE, I8, I2)
    # 8-tooth brass cogwheel centered at (8, 9)
    cv.rect(6, 7, 10, 11, GOLD)
    cv.hline(7, 9, 6, GOLD_LT)
    cv.hline(7, 9, 12, W8)
    cv.vline(5, 8, 10, GOLD_LT)
    cv.vline(11, 8, 10, W8)
    # Diagonal teeth
    for tx, ty, tc in ((6, 6, S_WHT), (10, 6, GOLD), (6, 12, GOLD), (10, 12, W6)):
        cv.px(tx, ty, tc)
    # Specular bevel & dark center axle bore
    cv.px(7, 7, S_WHT)
    cv.rect(7, 8, 9, 10, W8)
    cv.px(8, 9, B_DK1)
    return cv.to_overlay_image()


def _build_sign_mint_ingot_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging royal bullion mint sign with stacked gleaming gold ingots."""
    cv = GridCanvas(1, 1)
    _draw_sign_bracket(cv, R_DK1, GOLD, W6)
    # Bottom pair of trapezoidal gold bullion bars (`x=4..8` and `x=8..12`, `y=10..12`)
    cv.hline(5, 7, 10, GOLD_LT)
    cv.hline(4, 8, 11, GOLD)
    cv.hline(4, 8, 12, W8)
    cv.hline(9, 11, 10, GOLD_LT)
    cv.hline(8, 12, 11, GOLD)
    cv.hline(8, 12, 12, W6)
    # Top centered gleaming bullion bar (`x=6..10, y=7..9`) + white specular glint!
    cv.hline(7, 9, 7, S_WHT)
    cv.hline(6, 10, 8, GOLD_LT)
    cv.hline(6, 10, 9, GOLD)
    cv.px(10, 9, W8)
    return cv.to_overlay_image()


def _build_addon_wagon_wheel_2x1() -> Image.Image:
    """`2x1` (`32x16`) Iron-rimmed spoked wooden wagon wheels & oak wheelwright workbench."""
    cv = GridCanvas(2, 1)
    # Ground contact shadow
    cv.hline(2, 29, 15, I0)

    # Rear partial spare wooden wheel (`cx=14, cy=8, r=5.5`)
    for y in range(2, 15):
        for x in range(9, 20):
            dist = math.hypot(x - 14.0, y - 8.0)
            if 4.6 <= dist <= 5.8:
                cv.px(x, y, W4 if dist < 5.3 else I2)

    # Foreground crisp spoked wagon wheel (`cx=8.5, cy=8.0, r=6.5`)
    cx, cy = 8.5, 8.0
    for y in range(1, 15):
        for x in range(2, 16):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            if 5.6 <= dist <= 6.6:
                # Forged steel outer tire rim
                cv.px(x, y, I9 if (dx + dy) < -2 else (I6 if dy < 2 else I1))
            elif 4.4 <= dist < 5.6:
                # Seasoned oak felloe ring
                cv.px(x, y, W_HI if (dx + dy) < 0 else W6)
            elif dist <= 1.8:
                # Brass-shod wooden hub
                cv.px(x, y, GOLD_LT if dist < 0.9 else GOLD)
            elif 1.8 < dist < 4.4:
                # 8 crisp radial spokes (horizontal, vertical, diagonal)
                if abs(dx) <= 0.55 or abs(dy) <= 0.55 or abs( abs(dx) - abs(dy) ) <= 0.65:
                    cv.px(x, y, P_LT2 if dy < 0 else W_HI)

    # Right (`x=18..29, y=5..14`): Stout oak wheelwright workbench + spare hub & mallet
    cv.rect(18, 8, 29, 10, W6)
    cv.hline(18, 29, 8, W_HI)
    cv.hline(18, 29, 10, W2)
    cv.rect(19, 11, 20, 14, W4)
    cv.rect(27, 11, 28, 14, W3)
    cv.hline(19, 28, 13, W2)  # lower stretcher bar
    # Turned wooden wheel hub & steel hoop iron on bench (`x=20..24, y=5..7`)
    cv.rect(20, 5, 23, 7, W_HI)
    cv.hline(20, 23, 6, I7)
    cv.px(21, 5, GOLD_LT)
    # Wheelwright mallet (`x=25..28, y=6..7`)
    cv.rect(26, 6, 28, 7, W4)
    cv.px(25, 7, GOLD_LT)

    return cv.to_overlay_image()


def _build_addon_dye_vats_2x1() -> Image.Image:
    """`2x1` (`32x16`) Twin iron-hooped wooden dye vats brimming with indigo & crimson dye + cloth."""
    cv = GridCanvas(2, 1)
    cv.hline(2, 29, 15, I0)

    def draw_vat(x0: int, y_top: int, liq_dk: tuple, liq_mid: tuple, liq_hi: tuple, cloth_mid: tuple, cloth_hi: tuple) -> None:
        # Coopered oak stave body (`x0..x0+11, y_top+3..14`)
        for y in range(y_top + 3, 15):
            for x in range(x0, x0 + 12):
                dx = x - x0
                if y in (y_top + 5, 13):
                    # Forged iron barrel hoops
                    cv.px(x, y, I8 if dx < 4 else (I5 if dx < 9 else I1))
                elif dx in (0, 11):
                    cv.px(x, y, W2 if dx == 0 else W0)
                elif dx < 4:
                    cv.px(x, y, W_HI if dx % 2 == 1 else W7)
                elif dx < 8:
                    cv.px(x, y, W6 if dx % 2 == 0 else W5)
                else:
                    cv.px(x, y, W3)
        # Elliptical 3/4 rim & brimming dye bath (`x0..x0+11, y_top..y_top+3`)
        cv.hline(x0 + 1, x0 + 10, y_top, P_LT1)
        cv.hline(x0, x0 + 11, y_top + 1, W7)
        cv.hline(x0, x0 + 11, y_top + 3, W_HI)
        cv.rect(x0 + 1, y_top + 1, x0 + 10, y_top + 2, liq_mid)
        cv.hline(x0 + 2, x0 + 9, y_top + 1, liq_dk)
        cv.hline(x0 + 3, x0 + 6, y_top + 2, liq_hi)  # liquid surface ripple!
        # Freshly dyed cloth swatch draped over front staves (`x0+3..x0+6, y_top+3..11`)
        cv.rect(x0 + 3, y_top + 3, x0 + 6, 11, cloth_mid)
        cv.vline(x0 + 3, y_top + 3, 10, cloth_hi)
        cv.hline(x0 + 3, x0 + 6, 11, S_CREAM)

    # Wooden stirring paddle rising out of left indigo vat (`x=11..12, y=1..5`)
    cv.vline(11, 1, 5, GOLD_LT)
    cv.vline(12, 1, 5, W5)

    # Left Vat (`x=2..13`): Rich Royal Indigo Dye
    draw_vat(2, 3, B_DK1, B_IND2, B_GLS_HI, B_IND1, B_GLS)
    # Right Vat (`x=17..28`): Vivid Madder Crimson Dye
    draw_vat(17, 4, R_DK1, R_VIVID, R_ROSE, R_HI0, R_PINK)

    return cv.to_overlay_image()


def author_c16_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    return [
        save_verified_part(_build_slab_foundry_iron_a(), PARTS_DIR / "c16_slab_foundry_iron_a.png", check_dark0=True),
        save_verified_part(_build_roof_sawtooth_2x1(), PARTS_DIR / "c16_roof_sawtooth_2x1.png"),
        save_verified_part(_build_roof_dye_racks_2x2(), PARTS_DIR / "c16_roof_dye_racks_2x2.png"),
        save_verified_part(_build_roof_gear_vent_2x2(), PARTS_DIR / "c16_roof_gear_vent_2x2.png"),
        save_verified_part(_build_sign_press_1x1(), PARTS_DIR / "c16_sign_press_1x1.png"),
        save_verified_part(_build_sign_gear_1x1(), PARTS_DIR / "c16_sign_gear_1x1.png"),
        save_verified_part(_build_sign_mint_ingot_1x1(), PARTS_DIR / "c16_sign_mint_ingot_1x1.png"),
        save_verified_part(_build_addon_wagon_wheel_2x1(), PARTS_DIR / "c16_addon_wagon_wheel_2x1.png"),
        save_verified_part(_build_addon_dye_vats_2x1(), PARTS_DIR / "c16_addon_dye_vats_2x1.png"),
    ]


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE FLAT-ROOF WORKSHOPS (`cat: "town"`)
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y0: int,
    w: int,
    h: int,
    slab_variants: list[str] | tuple[str, ...],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a clean `w x h` stone-parapet flat roof (`y0` = north parapet, `y0+h-1` = south parapet)."""
    assert w >= 3 and h >= 3
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    n_var = len(slab_variants)
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y0},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y0} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y0},
        *[
            {"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy}
            for cy in range(y0 + 1, y1 + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
    for cy in range(y0 + 1, y1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y1})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y1})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y1})
    return stamps


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_flatroof_workshops() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    slate_tiles = ("c11_slab_slate_a", "c11_slab_slate_b")
    stone_tiles = ("c11_slab_stone_a", "c11_slab_stone_b")
    copper_tiles = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
    timber_tiles = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
    cobble_tiles = ("rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD")
    iron_tiles = ("c16_slab_foundry_iron_a", "c11_slab_slate_b")

    # =========================================================================
    # 1. `c16_skylight_printing_press` — 톱니천창 평지붕 인쇄소 (11x9, large)
    #    Left-Forward 7w Brick & Ashlar Press Hall (`x=0..6`, baseline `y=8`)
    #    crowned with TWIN `c16_roof_sawtooth_2x1` north-light skylights
    #    + Right-Recessed 4w Slate-Gable Editorial Office (`x=7..10`, baseline `y=7`).
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # Recessed Right 4w Editorial Office Wing (`x=7..10`, baseline `y=7`, 1 tile north!)
        {"part": "nr_gable_cap_slate_4w", "x": 7, "y": 0},
        {"part": "nr_gable_front_slate_4w", "x": 7, "y": 2},
        {
            "macro": "band_span",
            "x": 7, "y": 5, "w": 4,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 4,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 6},

        # Forward Left 7w Sawtooth-Skylight Brick Press Hall (`x=0..6`, baseline `y=8`)
        *_flat_parapet_deck(0, 2, 7, 4, slate_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 1},
        {"part": "c16_roof_sawtooth_2x1", "x": 1, "y": 3},
        {"part": "c16_roof_sawtooth_2x1", "x": 4, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 4},
        *_slate_eave_span(0, 6, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c16_sign_press_1x1", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c16_skylight_printing_press",
        "name": "톱니천창 평지붕 인쇄소",
        "enName": "Sawtooth-Skylight Flat-Roof Printing Press",
        "description": "돌출 이음 슬레이트 평지붕 위에 북향 채광을 위한 쌍둥이 톱니 유리 천창을 얹은 적벽돌 인쇄 본동과, 우측 뒤로 1칸 물러선 다듬돌 편집국 박공 별관이 맞물린 인쇄소.",
        "cat": "town",
        "interior": ["printer", "workshop", "shop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "인쇄소", "출판사", "신문사", "활판인쇄", "톱니천창", "채광창",
            "printing-press", "printer", "publisher", "sawtooth-skylight", "broadsheet",
        ],
        "width": 11,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c16_flat_brick_foundry` — 평지붕 이중굴뚝 적벽돌 주조소 (12x9, large)
    #    Tall 2-Story Forward Red-Brick & Dark-Slate Foundry (`x=0..7`, baseline `y=8`)
    #    with bolted iron cooling deck & DUAL industrial smokestacks + forge bay
    #    + Recessed Right Flat-Deck Casting Wing (`x=8..11`, baseline `y=7`) & outdoor anvil!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # Recessed Right Flat-Deck Casting & Quench Wing (`x=8..11`, baseline `y=7`, 1 tile north!)
        *_flat_parapet_deck(8, 3, 4, 3, iron_tiles, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 4},
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 8, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Forward Left 2-Story Brick-Guild Blast Foundry (`x=0..7`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 8, 3, iron_tiles),
        {"part": "cg_chimney_blast_furnace", "x": 1, "y": 0},
        {"part": "c04_chimney_smokestack_2x2", "x": 5, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "tc_arcade_forge_bay", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c04_sign_smithy_1x1", "x": 7, "y": 7},
        # Outdoor quench forge & horned steel anvil on recessed workyard (`x=9..10, y=6..7`)
        {"part": "c04_addon_anvil_forge_2x2", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c16_flat_brick_foundry",
        "name": "평지붕 이중굴뚝 적벽돌 주조소",
        "enName": "Dual-Stack Flat-Roof Brick Foundry",
        "description": "리벳 철판 냉각 평지붕 위로 쌍둥이 용광로 고로 굴뚝이 솟은 2층 적벽돌 주조 본동과, 1칸 뒤로 물러선 야외 모루·담금질 주물 작업장이 결합된 산업 주조소.",
        "cat": "town",
        "interior": ["forge", "smithy", "workshop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "주조소", "제련소", "대장간", "용광로", "이중굴뚝", "적벽돌", "철공소",
            "foundry", "smelter", "forge", "smithy", "smokestack", "blast-furnace",
        ],
        "width": 12,
        "height": 9,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c16_clockwork_tinker_lab` — 태엽·톱니 평지붕 발명가 공방 (10x10, large)
    #    Reverse-Stepped Pure 2-Tier Copper Flat-Roof Workshop:
    #    Left-Recessed Tall 2F Clockwork Lab (`x=0..4`, baseline `y=8`) crowned with
    #    `c16_roof_gear_vent_2x2` + Right-Forward Lower Copper Showroom (`x=4..9`, baseline `y=9`)!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},

        # Recessed Left 2-Story Copper-Roof Clockwork Tower-Lab (`x=0..4`, baseline `y=8`, 1 tile north!)
        *_flat_parapet_deck(0, 0, 5, 4, copper_tiles),
        {"part": "c16_roof_gear_vent_2x2", "x": 1, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_mB",
        },
        {"part": "c07_clockface_2x2", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},

        # Forward Right Lower Copper Flat-Roof Tinker Showroom (`x=4..9`, baseline `y=9`)
        *_flat_parapet_deck(4, 4, 6, 3, copper_tiles),
        {"part": "c16_roof_sawtooth_2x1", "x": 6, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 6,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c16_sign_gear_1x1", "x": 4, "y": 8},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
        {"part": "tc_win_oriel_bay_2w", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c16_clockwork_tinker_lab",
        "name": "태엽·톱니 평지붕 발명가 공방",
        "enName": "Stepped Copper-Roof Clockwork Tinker Lab",
        "description": "청록 동판 평지붕 위에 황동 맞물림 톱니바퀴·배기 터빈 큐폴라와 대형 시계판이 설치된 좌측 2층 연구탑과, 전방 우측으로 1칸 돌출된 톱니 간판 쇼룸이 맞물린 발명가 공방.",
        "cat": "town",
        "interior": ["workshop", "smithy"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "발명가공방", "태엽공방", "시계공방", "기계공방", "톱니바퀴", "연금공학", "동판지붕",
            "clockwork", "tinker", "inventor", "watchmaker", "gears", "automaton", "copper-roof",
        ],
        "width": 10,
        "height": 10,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c16_riverside_dyeworks` — 평지붕 염색·직물 건조 공방 (11x9, large)
    #    Sunny Warm-Plaster & Cobble `#026`-Lineage Flat Drying-Deck (`x=0..6`, baseline `y=8`)
    #    with colorful `c16_roof_dye_racks_2x2` + Recessed Right Boil-House (`x=6..10`, baseline `y=7`)
    #    + Outdoor Indigo & Crimson Dye Vats (`c16_addon_dye_vats_2x1`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Recessed Right 2F Terracotta-Gable Cauldron Boil-House (`x=6..10`, baseline `y=7`, 1 tile north!)
        {"part": "rd_gable_cap_4x2", "x": 6, "y": 0},
        {"part": "ci_chimney_hearth_2x2", "x": 8, "y": 0},
        {"part": "rd_penthouse_back_l_1x1", "x": 6, "y": 3},
        {"part": "rd_penthouse_back_r_1x1", "x": 9, "y": 3},
        {"part": "tc_gable_front_4w", "x": 6, "y": 2},
        {"part": "rd_penthouse_wall_4x1", "x": 6, "y": 4},
        {"part": "rd_wing_east_hip_1x4", "x": 10, "y": 2},
        {"part": "rd_l_valley_step_1x1", "x": 6, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 7, "y": 5},
        {"part": "rd_skirt_eave_mB", "x": 8, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 5,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "ci_win_green_1w", "x": 7, "y": 6},
        # Steaming indigo & crimson wooden dye vats against the recessed boil-house wall (`x=8..9, y=7`)
        {"part": "c16_addon_dye_vats_2x1", "x": 8, "y": 7},

        # Forward Left Flat Drying-Terrace Dye-Works (`x=0..6`, baseline `y=8`)
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},
        *_flat_parapet_deck(1, 2, 5, 4, cobble_tiles),
        {"part": "c16_roof_dye_racks_2x2", "x": 2, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 4},
        *[
            {"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 6}
            for cx in range(1, 6)
        ],
        {"part": "rd_skirt_eave_r", "x": 6, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c02_sign_tailor_1x1", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c16_riverside_dyeworks",
        "name": "평지붕 염색·직물 건조 공방",
        "enName": "Flat-Roof Textile Dye-Works & Drying Deck",
        "description": "햇볕 잘 드는 조약돌 평지붕 건조대 위에 쪽빛·진홍·황금·비취색 염색 원단이 가지런히 널려 있고, 후면 염색 가마 별채 앞에 쪽물·홍화 염색통이 놓인 직물 염색 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "염색공방", "염색소", "직물공방", "포목점", "건조대", "염색통", "의상실",
            "dyeworks", "dyer", "textile", "clothier", "drying-rack", "dye-vats",
        ],
        "width": 11,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c16_stepped_glassworks` — 단차 평지붕 유리 세공소 (10x9, large)
    #    3-Mass Stepped Glassblowing & Stained-Glass Studio:
    #    Left-Recessed Glowing Furnace Wing (`x=0..2`, baseline `y=7`)
    #    + Center-Forward 2F Flat-Roof Stained-Glass Studio (`x=3..7`, baseline `y=8`)
    #    + Right-Recessed Domed Beehive Kiln Annex (`x=8..9`, baseline `y=7`)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # Left-Recessed Glowing Melting-Furnace Wing (`x=0..2`, baseline `y=7`, 1 tile north!)
        *_flat_parapet_deck(0, 2, 4, 3, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "cg_chimney_alchemist_flue", "x": 0, "y": 1},
        *_slate_eave_span(0, 5, 3, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_mB",
        },
        {"part": "tc_win_amber_lit", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},

        # Right-Recessed Beehive Glass-Kiln Shed & Domed Kiln (`x=7..9`, baseline `y=7`, 1 tile north!)
        *_flat_parapet_deck(7, 3, 3, 3, slate_tiles, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 3,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c04_addon_pottery_kiln_2x2", "x": 8, "y": 6},

        # Center-Forward 2-Story Flat-Roof Stained-Glass Studio (`x=3..7`, baseline `y=8`)
        *_flat_parapet_deck(3, 1, 5, 3, slate_tiles),
        {"part": "c16_roof_sawtooth_2x1", "x": 4, "y": 2},
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "sl_win_lancet_stained", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c16_stepped_glassworks",
        "name": "단차 평지붕 유리 세공소",
        "enName": "Three-Mass Stepped Flat-Roof Glassworks",
        "description": "톱니 채광창과 스테인드글라스 창이 빛나는 중앙 적벽돌 평지붕 세공 본동 양옆으로, 연금 배기통 용해로 날개와 붉게 타오르는 벌집형 유리 가마 별채가 1칸씩 후퇴 배치된 유리 세공소.",
        "cat": "town",
        "interior": ["workshop", "smithy"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "유리세공소", "유리공방", "스테인드글라스", "유리가마", "용해로", "세공소",
            "glassworks", "glassblower", "stained-glass", "kiln", "furnace", "crystal",
        ],
        "width": 10,
        "height": 9,
        "stamps": b5_stamps,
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
    # 6. `c16_weaver_loom_mill` — 평지붕 방직·베틀 작업장 (12x8, large)
    #    Wide Horizontal Clean Stone-Slab Weaving Hall (`x=0..7`, baseline `y=7`)
    #    crowned with TRIPLE side-by-side `c16_roof_sawtooth_2x1` skylights
    #    + Recessed Right Timber-Gable Bale Storage Wing (`x=8..11`, baseline `y=6`)!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},

        # Recessed Right 4w Timber-Gable Wool Bale Storage Wing (`x=8..11`, baseline `y=6`, 1 tile north!)
        {"part": "nr_gable_cap_wood_4w", "x": 8, "y": 0},
        {"part": "nr_gable_front_wood_4w", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "c10_win_hayloft_door_2w", "x": 9, "y": 5},
        {"part": "c04_addon_grain_sacks_2x1", "x": 9, "y": 6},

        # Forward Left 8w Wide Stone Flat-Roof Weaving Mill (`x=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 8, 4, stone_tiles),
        {"part": "c16_roof_sawtooth_2x1", "x": 1, "y": 2},
        {"part": "c16_roof_sawtooth_2x1", "x": 3, "y": 2},
        {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 6, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "nr_win_mullion_3w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 4, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 6, "y": 6},
        {"part": "c02_sign_tailor_1x1", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c16_weaver_loom_mill",
        "name": "평지붕 방직·베틀 작업장",
        "enName": "Triple-Skylight Flat-Roof Weaver's Loom Mill",
        "description": "넓은 다듬돌 평지붕 위로 3연속 북향 톱니 채광 천창이 나란히 펼쳐진 방직·베틀 본관과, 우측 뒤로 1칸 물러선 목조 박공 양모 다락 창고가 조화를 이루는 직조 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "방직공장", "베틀작업장", "직조공방", "방적소", "양모", "재단사", "3연속천창",
            "weaver", "loom-mill", "textile-mill", "spinning", "wool", "tailor",
        ],
        "width": 12,
        "height": 8,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c16_cooperage_barrel_yard` — 평지붕 통장이·오크통 제작소 (10x8, large)
    #    Center-Forward 2F Weathered-Timber Flat-Plank Cooperage (`x=2..7`, baseline `y=7`)
    #    with rooftop cargo hoist + Left-Recessed Barrel Lean-To (`x=0..1`, baseline `y=6`)
    #    + Right-Recessed Stave Shed & Sawbuck Lumber Stack (`x=8..9`, baseline `y=6`)!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 5},

        # Left-Recessed Covered Barrel Lean-To (`x=0..1`, baseline `y=6`, 1 tile north!)
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 3,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 2},
        {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},

        # Right-Recessed Flat-Deck Stave Shed & Lumber Stack (`x=7..9`, baseline `y=6`, 1 tile north!)
        *_flat_parapet_deck(7, 2, 3, 3, timber_tiles, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 5, "w": 3,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "c04_addon_lumber_logs_2x1", "x": 8, "y": 6},

        # Center-Forward 2F Weathered-Clapboard & Cobble Cooperage (`x=2..7`, baseline `y=7`)
        {"part": "wt_chimney_stone_2x2", "x": 2, "y": 0},
        *_flat_parapet_deck(2, 1, 6, 3, timber_tiles),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 1},
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 3, "y": 4},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 4},
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c03_sign_wine_cask_1x1", "x": 5, "y": 6},
        {"part": "c03_addon_keg_rack_2x1", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c16_cooperage_barrel_yard",
        "name": "평지붕 통장이·오크통 제작소",
        "enName": "Flat-Deck Timber Cooperage & Barrel Yard",
        "description": "역청 참나무 널빤지 평지붕과 화물 도르래를 갖춘 비늘판자·강돌 통장이 본채 좌측에 오크통 가섭지붕을 달고, 우측에 통나무 톱틀 야적장을 둔 오크통 제작소.",
        "cat": "town",
        "interior": ["carpentry", "workshop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "통장이", "오크통제작소", "술통공방", "목공소", "제재소", "참나무통",
            "cooperage", "cooper", "barrel-maker", "cask", "carpentry", "timber-deck",
        ],
        "width": 10,
        "height": 8,
        "stamps": b7_stamps,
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
    # 8. `c16_stone_bullion_mint` — 석조 평지붕 조폐국·금화 주조소 (12x9, large)
    #    Symmetrical Fortified Ashlar & Granite Flat-Parapet Royal Mint:
    #    Center-Forward 2F Assay & Mint Hall (`x=3..8`, baseline `y=8`) flanked by
    #    Twin Recessed Security Vault Wings (`x=0..2` and `x=9..11`, baseline `y=7`)!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},

        # Left-Recessed Security Vault Wing (`x=0..2`, baseline `y=7`, 1 tile north!)
        *_flat_parapet_deck(0, 2, 4, 3, iron_tiles, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 4,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pmB",
        },
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},

        # Right-Recessed Security Vault Wing (`x=9..11`, baseline `y=7`, 1 tile north!)
        *_flat_parapet_deck(8, 2, 4, 3, iron_tiles, west_parapet=False, east_parapet=True),
        {
            "macro": "band_span",
            "x": 8, "y": 5, "w": 4,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "c09_win_prison_bars_1w", "x": 10, "y": 6},

        # Center-Forward 2-Story Fortified Royal Bullion Mint (`x=3..8`, baseline `y=8`)
        {"part": "c04_chimney_smokestack_2x2", "x": 3, "y": 0},
        *_flat_parapet_deck(3, 1, 6, 3, iron_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c09_win_prison_bars_2w", "x": 4, "y": 4},
        {"part": "c09_win_prison_bars_2w", "x": 6, "y": 4},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "tc2_banner_crest_alt_1x2", "x": 3, "y": 7},
        {"part": "c09_win_prison_bars_1w", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c09_win_prison_bars_1w", "x": 7, "y": 7},
        {"part": "c16_sign_mint_ingot_1x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c16_stone_bullion_mint",
        "name": "석조 평지붕 조폐국·금화 주조소",
        "enName": "Fortified Flat-Parapet Stone Bullion Mint",
        "description": "쇠창살 보안창과 철제 아치 금고문, 황금 주괴 간판과 제련 굴뚝을 갖춘 중앙 다듬돌 2층 주조 본관 좌우로 대칭 화강암 금고 익랑이 1칸 뒤로 물러선 왕립 조폐국.",
        "cat": "town",
        "interior": ["forge", "waiting_room"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "조폐국", "금화주조소", "왕립조폐창", "금괴제련소", "금고", "은행", "석조요새",
            "mint", "bullion", "gold-refinery", "coin-press", "treasury", "vault",
        ],
        "width": 12,
        "height": 9,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c16_wheelwright_carriage_shed` — 평지붕 수레·마차 목공소 (10x7, medium)
    #    Right-Forward Timber & Stone Workshop (`x=4..9`, baseline `y=6`)
    #    + Left-Recessed Flat-Roof Open Carpentry/Carriage Bay (`x=0..3`, baseline `y=5`)
    #    + Spoked Wooden Wagon Wheels & Wheelwright Bench (`c16_addon_wagon_wheel_2x1`)!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

        # Left-Recessed Flat-Roof Open Carpentry & Carriage Shed (`x=0..3`, baseline `y=5`, 1 tile north!)
        *_flat_parapet_deck(0, 0, 5, 3, timber_tiles, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span",
            "x": 0, "y": 3, "w": 5,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "lf_wall_plaster1f_l",
            "mids": ["lf_wall_plaster1f_mA", "lf_wall_plaster1f_mB"],
            "right": "lf_wall_plaster1f_mB",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 4},
        {"part": "nr_win_narrow_shop_1w", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 2},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
        {"part": "c16_addon_wagon_wheel_2x1", "x": 1, "y": 5},

        # Right-Forward Flat-Plank Timber Wheelwright Workshop (`x=4..9`, baseline `y=6`)
        {"part": "ci_chimney_hearth_2x2", "x": 7, "y": 0},
        *_flat_parapet_deck(4, 1, 6, 3, timber_tiles),
        {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 2},
        {
            "macro": "band_span",
            "x": 4, "y": 4, "w": 6,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        {"part": "cavity_double_2x2", "x": 5, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 7, "y": 5},
    ]
    buildings.append({
        "id": "c16_wheelwright_carriage_shed",
        "name": "평지붕 수레·마차 목공소",
        "enName": "Flat-Roof Wheelwright & Carriage Shed",
        "description": "전방 우측으로 돌출된 참나무 평지붕 바퀴 제작 본동과, 좌측 1칸 뒤로 물러선 개방형 마차 수리 작업대·수레바퀴 거치대가 비대칭 조화를 이루는 수레 목공소.",
        "cat": "town",
        "interior": ["carpentry", "workshop"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "수레목공소", "마차공방", "바퀴제작소", "목공소", "마차수리소", "수레바퀴",
            "wheelwright", "carriage-shed", "wainwright", "wagon-wheel", "carpentry",
        ],
        "width": 10,
        "height": 7,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c16_lplan_bookbindery` — L자 평지붕 제본·양피지 공방 (10x9, large)
    #     True L-Plan Mossy Stone & Cream Stucco Flat-Roof Bindery:
    #     Left-Projecting Parchment Wing (`x=0..3`, baseline `y=8`)
    #     + Right Deep-Recessed 2F Scriptorium & Bindery (`x=4..9`, baseline `y=6`,
    #       2-tile north offset!) framing a paved courtyard nook (`x=4..9, y=7..8`)!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Paved L-Courtyard Flagstone Nook (`x=4..9, y=7` + approach lane `x=5..7, y=8`)
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (7, 8)
            for cx in (range(4, 10) if cy == 7 else range(4, 8))
        ],
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 7},

        # Recessed Right 2-Story Mossy Stucco & Fieldstone Bindery Wing (`x=4..9`, baseline `y=6`, 2 tiles north!)
        *_flat_parapet_deck(4, 0, 6, 3, stone_tiles),
        {"part": "c16_roof_sawtooth_2x1", "x": 6, "y": 1},
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 7,
            "left": "mc_wall_stucco2f_mA",
            "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 5, "y": 3},
        {"part": "tc_win_leaded_tavern_2w", "x": 7, "y": 3},
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 7,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c02_sign_bookshop_1x1", "x": 5, "y": 5},
        {"part": "cavity_arch_2x2", "x": 6, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 5},

        # Forward Left Projecting Stone Flat-Roof Parchment Wing (`x=0..3`, baseline `y=8`)
        {"part": "mc_chimney_1x2", "x": 1, "y": 1},
        *_flat_parapet_deck(0, 2, 4, 4, stone_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *[
            {"part": "rd_skirt_eave_mA" if cx % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": 6}
            for cx in range(0, 3)
        ],
        {"part": "rd_skirt_eave_r", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 7},
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 7},
        {"part": "c16_sign_press_1x1", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c16_lplan_bookbindery",
        "name": "L자 평지붕 제본·양피지 공방",
        "enName": "L-Plan Stepped Flat-Roof Bookbindery",
        "description": "이끼 낀 자연석·회벽 평지붕 양피지 작업 익랑이 앞으로 2칸 돌출되고, 납유리 채광창과 고서 간판을 단 2층 제본실 본관이 포석 중정 안쪽으로 물러선 L자 제본 공방.",
        "cat": "town",
        "interior": ["workshop", "study"],
        "tags": [
            *COMMON_WORKSHOP_TAGS,
            "제본소", "제본공방", "양피지공방", "필사본", "고서수선", "L자건물", "중정",
            "bookbindery", "bookbinder", "parchment", "scriptorium", "l-plan", "courtyard",
        ],
        "width": 10,
        "height": 9,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c16_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_flatroof_workshops()
    pack_doc = emit_pack_outputs(
        "cat16_flatroof_workshops",
        "평지붕 장인 공방·인쇄소·제조소 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat16_flatroof_workshops] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
