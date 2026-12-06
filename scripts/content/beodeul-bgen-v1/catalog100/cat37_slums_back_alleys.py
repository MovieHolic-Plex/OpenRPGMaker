#!/usr/bin/env python3
"""Category 37 (`cat37_slums_back_alleys` — 뒷골목 판자촌·전당포·빈민 연립·도적 은신처 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`):
- Part A: Authors 9 brand-new gritty back-alley signature parts (`c37_*`) on the 16px grid,
  strictly locked to `beodeul-city.json` (`pv=0`, `av=0`, `#000000=0px`):
    1–2. `c37_slab_patched_plank_a/b` (`1x1` opaque patched timber-plank shanty roof slabs)
    3.   `c37_chimney_stovepipe_1x2` (`1x2` crooked sheet-tin stove-pipe chimney & coal smoke wisp)
    4.   `c37_sign_pawn_balls_1x1` (`1x1` pawnbroker's three golden balls hanging bracket sign)
    5.   `c37_win_mismatched_shutter_2w` (`2x2` crooked shutter + boarded-up slum casement window)
    6.   `c37_addon_alley_crates_2x1` (`2x1` nailed salvage crate, burlap sack, barrel & crowbar)
    7.   `c37_roof_pigeon_wire_2x1` (`2x1` rooftop patched-laundry line with perched alley pigeons)
    8.   `c37_addon_cellar_hatch_2x1` (`2x1` slanted iron-barred bulkhead cellar hatch & brass padlock)
    9.   `c37_addon_tattered_canopy_3x2` (`3x2` tattered patched canvas lean-to canopy & grinder bench)
- Part B: Assembles 10 distinct back-alley & lower-ward buildings (`cat: "town"`, `5×6` to `11×8`)
  with crisp `±1` tile depth stepping (`SD1`), vertical AO seams, cohesive roof palettes (`SD2`),
  true 3/4 volume (`SD3`–`SD4`), and `C_NO_OPENING_OVERLAP == 0` / `pixelDiff == 0` (`SD5`).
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat37_slums_back_alleys"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================

# Deep Iron / Soot / Slate / Ashlar Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")
S_TAUPE = pal_color("#8d8c84")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Weathered Plaster / Burlap / Driftwood Neutrals
P_DK0 = pal_color("#867972")
P_DK1 = pal_color("#9a8c81")
P_MD0 = pal_color("#ad9d94")
P_SHD = pal_color("#bcaaa0")
P_BASE = pal_color("#c8b5a8")
P_LT0 = pal_color("#e5d4c3")
P_LT1 = pal_color("#ebd5c5")
P_SUN = pal_color("#f4ddcc")

# Seasoned Timber / Shanty Plank / Oak Barrel Ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
T_MD0 = pal_color("#9b5d2b")
T_CLAY = pal_color("#b85530")
T_OCHRE = pal_color("#ae6930")
T_HI0 = pal_color("#ba7033")
T_HI1 = pal_color("#c87937")
T_SUN = pal_color("#c69250")

# Rust / Brick / Tattered Canvas Crimson
R_SHADOW = pal_color("#582840")
R_DK = pal_color("#6b2c2b")
R_BRICK0 = pal_color("#793130")
R_BRICK1 = pal_color("#8a3837")
R_CRIMSON = pal_color("#a40100")

# Brass / Pawnbroker Gold / Candlelight
G_GOLD = pal_color("#fbc10d")
G_SOFT = pal_color("#f0df97")

# Peeling Teal Shutter / Night Glass / Pigeon Plumage
TL_DK = pal_color("#374243")
TL_SLATE = pal_color("#5b6667")
TL_HI = pal_color("#3fa2ae")
B_NIGHT = pal_color("#071528")
B_DEEP = pal_color("#201e45")
B_SLATE = pal_color("#212d42")
B_PERI = pal_color("#524cb1")
B_MIST = pal_color("#cbc6e5")

# Alley Moss Accents
M0 = pal_color("#3f723e")
M1 = pal_color("#618c3b")
M2 = pal_color("#729c44")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with opaque/overlay assertions."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Base slab part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW BACK-ALLEY & SLUM SIGNATURE PARTS (`c37_*`)
# =============================================================================


def _make_slab_patched_plank(variant: str) -> Image.Image:
    """`1x1` (`16x16`) Patched weathered timber-plank shanty flat-roof slab (`a` / `b`)."""
    cv = GridCanvas(1, 1)

    # Four horizontal 4px rough-sawn roof planks (`y=0..3, 4..7, 8..11, 12..15`)
    for py_idx, y0 in enumerate((0, 4, 8, 12)):
        top_c = T_OCHRE if (py_idx + (0 if variant == "a" else 1)) % 2 == 0 else W6
        mid_c = W5 if py_idx % 2 == 0 else W4
        cv.hline(0, 15, y0, top_c)
        cv.hline(0, 15, y0 + 1, mid_c)
        cv.hline(0, 15, y0 + 2, W4 if mid_c == W5 else W3)
        cv.hline(0, 15, y0 + 3, W2)  # dark weathered plank seam

    if variant == "a":
        # Staggered vertical plank butt-joints + nail pairs
        for jx, jy in ((5, 0), (13, 4), (3, 8), (11, 12)):
            cv.vline(jx, jy, jy + 3, W2)
            cv.px(jx - 1, jy + 1, I1)
            cv.px(jx + 1, jy + 2, T_SUN)

        # Riveted oxidized sheet-tin roof patch nailed across middle split (`x=7..13, y=3..9`)
        cv.rect(7, 3, 13, 9, I5)
        cv.hline(7, 13, 3, I8)
        cv.vline(7, 3, 9, I7)
        cv.hline(7, 13, 9, I2)
        cv.vline(13, 3, 9, I2)
        cv.rect(8, 4, 12, 8, I4)
        cv.px(9, 5, T_MD0)   # subtle warm rust spot on tin patch
        cv.px(10, 6, W5)
        for rx, ry in ((8, 4), (12, 4), (8, 8), (12, 8)):
            cv.px(rx, ry, S_CREAM)

        # Pale driftwood repair batten nailed near bottom-left (`x=1..6, y=12..14`)
        cv.rect(1, 12, 6, 14, P_BASE)
        cv.hline(1, 6, 12, S_LIME)
        cv.hline(1, 6, 14, W3)
        cv.px(2, 13, I1)
        cv.px(5, 13, I1)
    else:
        for jx, jy in ((10, 0), (4, 4), (12, 8), (6, 12)):
            cv.vline(jx, jy, jy + 3, W2)
            cv.px(jx - 1, jy + 1, I1)
            cv.px(jx + 1, jy + 1, T_SUN)

        # Sun-bleached replacement pine plank strip (`x=8..14, y=0..2`)
        cv.rect(8, 0, 14, 2, T_SUN)
        cv.hline(8, 14, 0, P_LT0)
        cv.hline(8, 14, 2, T_OCHRE)
        cv.px(9, 1, I2)
        cv.px(13, 1, I2)

        # Tarred dark-slate shingle repair patch (`x=2..7, y=7..13`) + tiny corner moss speck
        cv.rect(2, 7, 7, 13, I2)
        cv.hline(2, 7, 7, I5)
        cv.vline(2, 7, 13, I4)
        cv.hline(2, 7, 13, I1)
        cv.vline(7, 7, 13, I1)
        cv.rect(3, 8, 6, 12, I3)
        cv.px(3, 8, I6)
        cv.px(6, 12, I1)
        cv.px(1, 14, M0)
        cv.px(2, 14, M1)

    return cv.to_opaque_image()


def _make_chimney_stovepipe_1x2() -> Image.Image:
    """`1x2` (`16x32`) Crooked riveted sheet-tin stove-pipe chimney with elbow jog & coal smoke."""
    cv = GridCanvas(1, 2)

    # 1. Square galvanized roof flashing collar (`x=3..10, y=23..28`) + 3/4 rooftop cast shadow
    cv.hline(4, 13, 29, I0)
    cv.hline(9, 14, 28, I0)
    cv.rect(3, 23, 10, 28, I4)
    cv.hline(3, 10, 23, I8)
    cv.vline(3, 23, 28, I7)
    cv.hline(3, 10, 28, I1)
    cv.vline(10, 23, 28, I1)
    cv.px(4, 24, S_CREAM)
    cv.px(9, 24, I2)
    cv.px(4, 27, I2)
    cv.px(9, 27, I0)

    # 2. Lower vertical tin pipe (`x=5..8, y=16..24`)
    for y in range(16, 25):
        cv.px(5, y, I8 if y != 20 else S_WHITE)
        cv.px(6, y, I5 if y != 20 else I7)
        cv.px(7, y, I2 if y != 20 else I3)
        cv.px(8, y, I0)

    # 3. Crooked 45-degree sheet-metal elbow jog shifting +2px right (`y=12..15`)
    jog_rows = [
        (15, 5, 9),
        (14, 6, 9),
        (13, 6, 10),
        (12, 7, 10),
    ]
    for y, xl, xr in jog_rows:
        cv.px(xl, y, I8)
        for xm in range(xl + 1, xr):
            cv.px(xm, y, I4 if y % 2 == 0 else R_BRICK0)  # subtle heat-rust ring at elbow!
        cv.px(xr, y, I1)

    # Diagonal iron stay-wire bracing the crooked pipe to the roof (`x=2..6, y=15..24`)
    for step in range(5):
        cv.px(6 - step, 16 + step * 2, I3)

    # 4. Upper soot-stained pipe (`x=7..10, y=7..11`)
    for y in range(7, 12):
        cv.px(7, y, I7)
        cv.px(8, y, I4)
        cv.px(9, y, I2)
        cv.px(10, y, I0)

    # 5. Conical tin rain-cap hood (`x=5..12, y=4..6`) + support struts (`y=6`)
    cv.px(7, 6, I2)
    cv.px(10, 6, I0)
    cv.hline(5, 12, 6, I1)
    cv.hline(5, 12, 5, I5)
    cv.hline(5, 8, 5, I8)
    cv.hline(7, 10, 4, S_CREAM)
    cv.px(10, 4, I5)

    # 6. Gentle coal-smoke wisp curling up-right (`y=1..3`)
    for sx, sy, sc in (
        (9, 3, I6),
        (10, 2, I8),
        (11, 2, S_CREAM),
        (11, 1, S_WHITE),
        (12, 1, I7),
    ):
        cv.px(sx, sy, sc)

    return cv.to_overlay_image()


def _make_sign_pawn_balls_1x1() -> Image.Image:
    """`1x1` (`16x16`) Classic Pawnbroker's Three Golden Balls hanging sign on iron scroll bracket."""
    cv = GridCanvas(1, 1)

    # Wrought-iron wall bracket (`x=1..13, y=1..5`)
    cv.vline(1, 1, 6, I1)
    cv.vline(2, 2, 5, I4)
    cv.hline(2, 13, 2, I6)
    cv.hline(2, 12, 3, I1)
    cv.px(13, 3, I4)  # forged scroll tip
    cv.px(12, 4, I2)
    cv.px(4, 4, I2)   # diagonal iron brace

    # Fine iron suspension chains (`I3`)
    cv.px(7, 4, I3)
    cv.px(8, 4, I2)
    cv.px(4, 4, I3)
    cv.vline(4, 5, 8, I3)
    cv.vline(11, 4, 8, I3)

    # Helper to paint a crisp 4x4 gleaming 3D golden brass sphere + 1px drop shadow
    def _gold_ball(bx: int, by: int) -> None:
        # 1px cast shadow on wall behind/below ball
        cv.hline(bx + 1, bx + 3, by + 4, I0)
        cv.px(bx + 4, by + 2, I0)
        cv.px(bx + 4, by + 3, I0)
        # 4x4 rounded golden sphere
        cv.hline(bx + 1, bx + 2, by, G_SOFT)
        cv.hline(bx, bx + 3, by + 1, G_GOLD)
        cv.hline(bx, bx + 3, by + 2, G_GOLD)
        cv.hline(bx + 1, bx + 2, by + 3, T_OCHRE)
        # Specular highlight top-left & warm bronze bottom-right
        cv.px(bx + 1, by + 1, S_WHITE)
        cv.px(bx + 2, by + 1, G_SOFT)
        cv.px(bx, by + 1, G_SOFT)
        cv.px(bx + 3, by + 2, W6)
        cv.px(bx + 2, by + 2, T_HI0)
        cv.px(bx + 2, by + 3, W4)

    # Classic 1-over-2 pawnbroker triangle (`top` + `bottom-left` + `bottom-right`)
    _gold_ball(6, 5)
    _gold_ball(2, 9)
    _gold_ball(9, 9)

    return cv.to_overlay_image()


def _make_win_mismatched_shutter_2w() -> Image.Image:
    """`2x2` (`32x32`) Gritty slum window: crooked teal shutter + candlelit pane & boarded cracked pane."""
    cv = GridCanvas(2, 2)

    # Heavy weathered timber lintel (`x=4..27, y=4..6`) & sill (`x=4..27, y=25..27`)
    cv.rect(4, 4, 27, 6, W3)
    cv.hline(4, 27, 4, W6)
    cv.hline(4, 27, 6, W1)

    cv.rect(4, 25, 27, 27, S_TAUPE)
    cv.hline(4, 27, 25, S_LIME)
    cv.hline(4, 27, 27, I2)
    cv.hline(5, 28, 28, I0)  # 1px sill drop shadow

    # Outer timber window casing (`x=6..25, y=7..24`) + center mullion (`x=15..16`)
    cv.rect(6, 7, 25, 24, W2)
    cv.vline(6, 7, 24, W5)
    cv.vline(25, 7, 24, I0)
    cv.vline(15, 7, 24, W5)
    cv.vline(16, 7, 24, W1)

    # --- Left Casement (`x=7..14, y=8..23`): Dim warm amber candle glow ---
    cv.rect(7, 8, 14, 14, T_MD0)
    cv.rect(7, 15, 14, 23, T_HI1)
    cv.rect(8, 17, 13, 22, G_GOLD)
    cv.rect(9, 19, 12, 21, G_SOFT)
    cv.px(10, 20, S_WHITE)  # tiny candle flame heart
    # Leaded window muntins across left pane
    cv.vline(10, 8, 23, W2)
    cv.hline(7, 14, 15, W2)

    # --- Crooked Peeling Teal-Slate Wooden Shutter on Left (`x=2..6, y=8..25`, sagging 1px!) ---
    cv.rect(2, 8, 5, 24, TL_SLATE)
    cv.rect(2, 9, 3, 25, TL_SLATE)  # outer half sags 1px lower!
    cv.vline(2, 9, 25, TL_HI)
    cv.vline(5, 8, 24, TL_DK)
    cv.hline(2, 5, 25, I0)
    # Peeling paint patches revealing weathered wood + iron strap hinges
    cv.rect(3, 12, 4, 14, W5)
    cv.rect(2, 20, 3, 22, W6)
    cv.hline(4, 6, 10, I2)
    cv.hline(4, 6, 21, I2)

    # --- Right Casement (`x=17..24, y=8..23`): Broken dark glass + 2 diagonal nailed boards ---
    cv.rect(17, 8, 24, 23, B_NIGHT)
    cv.rect(18, 9, 23, 15, B_DEEP)
    # Jagged glass fracture glint
    for gx, gy in ((18, 10), (19, 11), (20, 11), (21, 12), (22, 14), (20, 13)):
        cv.px(gx, gy, I5 if gy % 2 == 0 else B_SLATE)

    # Upper slanted pine board nailed across right window (`x=15..27, y=9..13`)
    for x in range(15, 28):
        dy = (x - 15) // 6  # gentle +2px downward tilt
        y_top = 9 + dy
        cv.px(x, y_top, P_LT0)
        cv.px(x, y_top + 1, T_SUN)
        cv.px(x, y_top + 2, T_OCHRE)
        cv.px(x, y_top + 3, W2)
    cv.px(16, 10, I1)
    cv.px(26, 12, I1)

    # Lower slanted pine board tilting opposite way (`x=15..27, y=17..21`)
    for x in range(15, 28):
        dy = (27 - x) // 6
        y_top = 17 + dy
        cv.px(x, y_top, P_LT0)
        cv.px(x, y_top + 1, T_OCHRE)
        cv.px(x, y_top + 2, W5)
        cv.px(x, y_top + 3, W1)
    cv.px(16, 20, I1)
    cv.px(26, 18, I1)

    return cv.to_overlay_image()


def _make_addon_alley_crates_2x1() -> Image.Image:
    """`2x1` (`32x16`) Weathered salvage crate with burlap sack, hooped barrel & iron crowbar."""
    cv = GridCanvas(2, 1)

    # Crisp ground contact shadow (`y=13`, nestled flush against recessed wall above `y=0`!)
    cv.hline(2, 29, 13, I0)

    # 1. Left (`x=2..14, y=0..12`): Nailed wooden contraband crate + draped burlap sack
    cv.rect(2, 3, 13, 12, W4)
    cv.hline(2, 13, 2, T_SUN)     # 3/4 crate top lid front bevel
    cv.hline(3, 13, 1, P_LT0)     # crate top surface touching wall base
    cv.vline(2, 3, 12, T_OCHRE)
    cv.vline(13, 2, 12, W1)
    cv.hline(2, 13, 12, W1)
    cv.hline(3, 12, 6, W2)        # horizontal plank seam
    cv.hline(3, 12, 9, W2)
    # Diagonal crate cleat
    for d in range(6):
        cv.px(4 + d, 4 + d, T_SUN)
        cv.px(5 + d, 4 + d, W2)
    # Draped burlap rag sack over top-left (`x=2..7, y=0..5`)
    cv.rect(3, 0, 7, 4, P_BASE)
    cv.hline(3, 6, 0, P_SUN)
    cv.vline(3, 1, 4, P_LT1)
    cv.vline(7, 1, 4, P_DK0)
    cv.hline(4, 7, 5, W2)

    # 2. Right-Center (`x=16..24, y=0..12`): Weathered iron-hooped salvage/rain barrel
    cv.hline(17, 23, 0, T_SUN)
    cv.rect(17, 1, 23, 2, B_NIGHT)  # dark rainwater/tar interior
    cv.hline(18, 21, 1, B_SLATE)
    cv.hline(16, 24, 2, P_LT0)
    staves = [W4, T_SUN, T_OCHRE, W6, W5, T_MD0, W4, W2, W1]
    for idx, sx in enumerate(range(16, 25)):
        cv.vline(sx, 3, 12, staves[idx])
    for hy in (4, 9):
        cv.hline(16, 24, hy, I4)
        cv.hline(16, 24, hy + 1, I1)
        cv.px(18, hy, I8)
        cv.px(21, hy, R_BRICK0)  # touch of rust on hoop
    cv.hline(17, 23, 12, W0)

    # 3. Far-Right (`x=25..29, y=2..12`): Forged steel gooseneck crowbar leaning on barrel
    cv.hline(26, 28, 2, S_WHITE)
    cv.px(25, 3, I7)
    for step in range(9):
        cx = 26 + (step // 3)
        cy = 3 + step
        cv.px(cx, cy, I6 if step < 4 else I4)
        cv.px(cx + 1, cy, I1)

    return cv.to_overlay_image()


def _make_roof_pigeon_wire_2x1() -> Image.Image:
    """`2x1` (`32x16`) Rooftop patched-laundry drying wire with two perched alley pigeons."""
    cv = GridCanvas(2, 1)

    # 1. Left & Right weathered timber posts on weighted stone blocks (`x=3` and `x=27`, `y=2..14`)
    for px0 in (3, 27):
        cv.rect(px0 - 1, 12, px0 + 1, 13, I5)
        cv.px(px0 - 1, 12, I8)
        cv.hline(px0 - 1, px0 + 2, 14, I0)
        cv.vline(px0, 2, 11, T_OCHRE)
        cv.vline(px0 + 1, 2, 11, W2)
        cv.hline(px0 - 1, px0 + 2, 2, T_SUN)
        cv.hline(px0 - 1, px0 + 2, 3, W3)

    # 2. Sagging iron/hemp wire across `x=5..26, y=4..5`
    for x in range(5, 27):
        wy = 4 if (x < 9 or x > 22) else 5
        cv.px(x, wy, I7)
        cv.px(x, wy + 1, I1)

    # 3. Perched Alley Pigeon #1 on left post/wire (`x=5..8, y=0..4`)
    cv.px(6, 1, I8)       # head highlight
    cv.px(7, 1, I5)
    cv.px(8, 1, G_GOLD)   # tiny beak facing right
    cv.rect(5, 2, 7, 3, I5)
    cv.px(6, 2, B_MIST)   # iridescent neck sheen
    cv.px(5, 3, I2)       # wing bar
    cv.px(4, 3, I1)       # tail tip

    # 4. Patched Slum Shirt (`x=9..14, y=5..12`) & Faded Rag Trousers (`x=16..20, y=5..12`)
    # Patched cream tunic with rust elbow patch
    cv.rect(10, 6, 13, 11, P_LT0)
    cv.vline(9, 6, 9, P_SUN)
    cv.vline(14, 6, 9, P_MD0)
    cv.rect(11, 8, 12, 9, T_CLAY)  # sewn cloth patch!
    cv.hline(10, 13, 11, P_DK0)
    cv.px(10, 4, T_SUN)
    cv.px(13, 4, T_SUN)
    cv.hline(10, 13, 14, I1)

    # Faded slate-blue work trousers (`two legs` at `x=16..17` and `x=19..20`)
    cv.rect(16, 6, 20, 8, TL_SLATE)
    cv.rect(16, 9, 17, 12, TL_SLATE)
    cv.rect(19, 9, 20, 12, TL_DK)
    cv.vline(16, 6, 12, I6)
    cv.px(17, 10, P_BASE)  # knee patch!
    cv.px(16, 4, T_SUN)
    cv.px(20, 4, T_SUN)
    cv.hline(16, 20, 14, I1)

    # 5. Perched Alley Pigeon #2 near right wire (`x=22..25, y=1..4`) facing left!
    cv.px(22, 2, G_GOLD)  # tiny beak facing left
    cv.px(23, 1, S_CREAM)
    cv.px(24, 1, I5)
    cv.rect(23, 2, 25, 3, I5)
    cv.px(24, 2, I7)
    cv.px(25, 3, I2)
    cv.px(26, 3, I1)      # tail tip

    return cv.to_overlay_image()


def _make_addon_cellar_hatch_2x1() -> Image.Image:
    """`2x1` (`32x16`) Slanted stone-curbed iron-barred bulkhead cellar hatch with brass padlock."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`x=3..29, y=13`, flush against foundation wall at `y=0`!)
    cv.hline(3, 29, 13, I0)
    cv.vline(29, 3, 13, I0)

    # Low sloped stone bulkhead curb (`x=3..28, y=0..12`, zero gap against wall above)
    cv.rect(3, 0, 28, 2, I6)
    cv.hline(3, 28, 0, S_CREAM)
    cv.rect(3, 2, 5, 12, I5)
    cv.vline(3, 1, 12, I8)
    cv.rect(26, 2, 28, 12, I2)
    cv.hline(3, 28, 12, I1)

    # Twin slanted heavy oak cellar doors (`x=6..15` left leaf, `x=16..25` right leaf, `y=2..11`)
    for lx0, lx1 in ((6, 15), (16, 25)):
        for y in range(2, 12):
            row_col = W5 if y < 5 else (W4 if y < 9 else W3)
            cv.hline(lx0, lx1, y, row_col)
        cv.vline(lx0, 2, 11, T_OCHRE)
        cv.vline(lx1, 2, 11, W1)
        cv.hline(lx0, lx1, 2, T_SUN)
        cv.hline(lx0, lx1, 11, W0)

    # Heavy riveted black-iron strap hinges across both leaves (`y=3` and `y=9`)
    for hy in (3, 9):
        cv.hline(5, 14, hy, I2)
        cv.hline(17, 26, hy, I2)
        for rx in (7, 12, 19, 24):
            cv.px(rx, hy, I7)

    # Recessed iron-barred cellar ventilation grille on left leaf (`x=8..13, y=4..7`)
    cv.rect(8, 4, 13, 7, B_NIGHT)
    cv.vline(9, 4, 7, I6)
    cv.vline(11, 4, 7, I6)
    cv.hline(8, 13, 4, I3)
    cv.hline(8, 13, 7, I3)

    # Center iron hasp & gleaming brass padlock (`x=14..17, y=5..7`)
    cv.hline(14, 17, 5, I6)
    cv.rect(15, 6, 16, 7, G_GOLD)
    cv.px(15, 6, S_WHITE)
    cv.px(16, 7, T_OCHRE)

    return cv.to_overlay_image()


def _make_addon_tattered_canopy_3x2() -> Image.Image:
    """`3x2` (`48x32`) Tattered patched canvas lean-to canopy sheltering a grinder whetstone & bench."""
    cv = GridCanvas(3, 2)

    # 1. Wall ledger beam (`x=2..45, y=2..3`)
    cv.hline(2, 45, 2, W5)
    cv.hline(2, 45, 3, W1)

    # 2. Sloping 3/4 tattered & patched canvas roof (`x=2..45, y=4..14`)
    for y in range(4, 15):
        inset = (14 - y) // 4  # subtle 3/4 trapezoid flare toward front
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            stripe = ((x - xl) // 5) % 2
            if stripe == 0:
                col = P_LT1 if y < 8 else (P_BASE if y < 12 else P_MD0)
            else:
                col = T_HI1 if y < 8 else (T_CLAY if y < 12 else R_BRICK1)
            cv.px(x, y, col)
        cv.px(xl, y, P_SUN)
        cv.px(xr, y, W2)

    # Sewn slate-blue sailcloth patch (`x=27..36, y=6..11`) with pale whip-stitching
    cv.rect(27, 6, 36, 11, TL_SLATE)
    cv.hline(27, 36, 6, I7)
    cv.hline(27, 36, 11, TL_DK)
    for sx in (27, 30, 33, 36):
        cv.px(sx, 6, P_SUN)
        cv.px(sx, 11, P_LT0)

    # Ragged scalloped front valance (`y=14..16`) with realistic notched tears
    tears = {11, 12, 23, 38, 39}
    for x in range(2, 46):
        if x in tears:
            cv.px(x, 14, W1)  # notched rip exposing dark soffit shadow!
            continue
        cv.px(x, 15, P_LT0 if (x // 5) % 2 == 0 else R_BRICK0)
        if x % 3 != 1:
            cv.px(x, 16, W2)

    # 3. Left & Right seasoned timber support poles (`x=3..4` and `x=43..44`, `y=15..29`)
    for px0 in (3, 43):
        cv.vline(px0, 15, 29, T_SUN)
        cv.vline(px0 + 1, 15, 29, W2)
        cv.rect(px0 - 1, 29, px0 + 2, 30, I4)
        cv.px(px0 - 1, 29, I8)
        cv.hline(px0 - 1, px0 + 2, 30, I0)

    # 4. Knife-Grinder's Treadle Sandstone Wheel (`x=8..16, y=18..29`)
    cv.hline(8, 17, 30, I0)
    # Circular sandstone wheel (`x=9..15, y=18..24`)
    cv.rect(10, 18, 14, 24, S_LIME)
    cv.rect(9, 19, 15, 23, S_LIME)
    cv.hline(10, 14, 18, S_WHITE)
    cv.vline(9, 19, 22, S_CREAM)
    cv.vline(15, 20, 23, I5)
    cv.hline(10, 14, 24, I4)
    cv.rect(11, 20, 13, 22, I6)
    cv.px(12, 21, I1)  # iron axle hub
    # Timber wheel trough & A-frame legs (`x=8..16, y=23..29`)
    cv.hline(8, 16, 23, T_SUN)
    cv.hline(8, 16, 24, W3)
    cv.vline(9, 25, 29, T_OCHRE)
    cv.vline(10, 25, 29, W2)
    cv.vline(14, 25, 29, T_OCHRE)
    cv.vline(15, 25, 29, W2)
    cv.hline(9, 15, 27, W4)

    # 5. Cobbler's Wooden Workbench (`x=19..30, y=20..29`) with Iron Shoe-Last & Blade
    cv.hline(19, 31, 30, I0)
    cv.hline(19, 30, 23, P_LT0)
    cv.hline(19, 30, 24, T_OCHRE)
    cv.hline(19, 30, 25, W3)
    cv.vline(20, 26, 29, W5)
    cv.vline(21, 26, 29, W2)
    cv.vline(28, 26, 29, W5)
    cv.vline(29, 26, 29, W2)
    cv.hline(20, 29, 28, W3)
    # Cast-iron cobbler's shoe last (`x=20..22, y=21..22`) + dyed leather & steel knife (`x=24..29`)
    cv.rect(20, 21, 22, 22, I5)
    cv.px(20, 21, S_WHITE)
    cv.rect(24, 21, 26, 22, R_BRICK1)
    cv.px(24, 21, T_HI1)
    cv.hline(27, 29, 22, S_WHITE)  # gleaming cobbler/grinder blade!

    return cv.to_overlay_image()


def author_c37_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c37_*` back-alley & slum signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored: list[tuple[str, Image.Image, bool]] = [
        ("c37_slab_patched_plank_a.png", _make_slab_patched_plank("a"), True),
        ("c37_slab_patched_plank_b.png", _make_slab_patched_plank("b"), True),
        ("c37_chimney_stovepipe_1x2.png", _make_chimney_stovepipe_1x2(), False),
        ("c37_sign_pawn_balls_1x1.png", _make_sign_pawn_balls_1x1(), False),
        ("c37_win_mismatched_shutter_2w.png", _make_win_mismatched_shutter_2w(), False),
        ("c37_addon_alley_crates_2x1.png", _make_addon_alley_crates_2x1(), False),
        ("c37_roof_pigeon_wire_2x1.png", _make_roof_pigeon_wire_2x1(), False),
        ("c37_addon_cellar_hatch_2x1.png", _make_addon_cellar_hatch_2x1(), False),
        ("c37_addon_tattered_canopy_3x2.png", _make_addon_tattered_canopy_3x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE BACK-ALLEY TENEMENTS, PAWNSHOPS & SHANTIES
# =============================================================================

COMMON_SLUM_TAGS = [
    "버들항",
    "뒷골목",
    "빈민가",
    "판자촌",
    "하층구",
    "골목",
    "단차",
    "평지붕",
    "slum",
    "back-alley",
    "shanty",
    "tenement",
    "lower-ward",
    "gritty",
]


def _slum_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_SLUM_TAGS, *extra]))


def _single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _weathered_arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_weathered_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str] | tuple[str, ...],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
    roof_props: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a stone/terracotta parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    # Place rooftop props BEFORE south parapet so front coping naturally frames their bases!
    if roof_props:
        stamps.extend(roof_props)

    if south_parapet:
        for cx in range(x0, x1 + 1):
            if cx in skip_s:
                continue
            if cx == x0 and west_parapet:
                sp = "rd_parapet_south_sw_1x1"
            elif cx == x1 and east_parapet:
                sp = "rd_parapet_south_se_1x1"
            else:
                sp = s_mid
            stamps.append({"part": sp, "x": cx, "y": y_south})

    return stamps


def _timber_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_slum_back_alley_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    plank_slabs = ("c37_slab_patched_plank_a", "c37_slab_patched_plank_b")
    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    stone_slabs = ("c11_slab_stone_a", "c11_slab_stone_b")
    mixed_ruin_plank = (
        "c22_slab_cracked_ruin_a",
        "c37_slab_patched_plank_a",
        "c22_slab_cracked_ruin_b",
        "c37_slab_patched_plank_b",
    )

    # =========================================================================
    # 01. `c37_tiny_plank_shanty_hut` — 판자촌 땜질 오두막 (5x6, small)
    # Compact 5x6 single-room weathered timber shack with patched plank roof,
    # crooked tin stovepipe, mismatched boarded/lit window & rainwater barrel.
    # =========================================================================
    buildings.append({
        "id": "c37_tiny_plank_shanty_hut",
        "name": "판자촌 땜질 오두막",
        "enName": "Tiny Plank Shanty Hut",
        "description": "양철 조각과 유목 덧대기로 기운 판자 평지붕 위로 비뚤어진 함석 연통이 솟아 있는 5×6 단칸 판자집. 반쯤 판자로 못질된 덧창 사이로 희미한 촛불이 새어 나온다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "판자집", "오두막", "단칸방", "함석굴뚝", "빈민오두막",
            "shack", "hut", "plank-hut", "shanty-hut", "small-house",
        ),
        "width": 5,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, plank_slabs),
            {"part": "c37_chimney_stovepipe_1x2", "x": 3, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
            *_timber_eave_span(0, 3, 5),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c37_win_mismatched_shutter_2w", "x": 2, "y": 4},
            {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. `c37_narrow_stacked_tenement` — 협소 3층 적층 빈민 연립 (4x10, medium)
    # Cramped tall 4x10 3-story timber-and-plaster slum flat crowned with
    # patched plank roof, rooftop pigeon/laundry wire & crooked stovepipe.
    # =========================================================================
    buildings.append({
        "id": "c37_narrow_stacked_tenement",
        "name": "협소 3층 적층 빈민 연립",
        "enName": "Narrow 4x10 Stacked Slum Tenement",
        "description": "좁은 뒷골목 대지에 3층으로 아슬아슬하게 증축한 목조·회반죽 빈민 연립주택. 옥상에는 기운 옷가지가 걸린 빨랫줄과 비둘기가 앉아 있고 층마다 창문이 빽빽하다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "협소주택", "3층연립", "빈민연립", "쪽방촌", "옥상빨래",
            "stacked-tenement", "narrow-tenement", "slum-flat", "3f", "laundry",
        ),
        "width": 4,
        "height": 10,
        "stamps": [
            *_flat_parapet_deck(
                0, 0, 4, 1, plank_slabs,
                roof_props=[
                    {"part": "c37_chimney_stovepipe_1x2", "x": 0, "y": 0},
                    {"part": "c37_roof_pigeon_wire_2x1", "x": 1, "y": 1},
                ],
            ),
            # 3F Weathered Plank Attic Flat (`y=2..3`)
            {
                "macro": "wall_span",
                "x": 0, "y": 2, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 4,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            # 2F Cramped Half-Timber & Plaster Flat (`y=5..6`)
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 5},
            {
                "macro": "band_span",
                "x": 0, "y": 7, "w": 4,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            # 1F Damp Alley Stone Base (`y=8..9`)
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "ruin_win_cracked_1w", "x": 2, "y": 8},
        ],
        "doorEvents": [_single_oak_door(1, 8)],
    })

    # =========================================================================
    # 03. `c37_back_alley_pawnshop_fence` — 뒷골목 세 구슬 전당포·장물상 (8x8, medium)
    # Stepped storefront: Forward Left 5w brick/slate pawnshop with 3-ball sign &
    # barred display window + Recessed Right 3w plaster vault & alley crates.
    # =========================================================================
    buildings.append({
        "id": "c37_back_alley_pawnshop_fence",
        "name": "뒷골목 세 구슬 전당포·장물상",
        "enName": "Back-Alley Pawnshop & Fence",
        "description": "황금 구슬 세 개가 매달린 전당포 간판과 쇠창살 진열창을 단 2층 적벽돌 점포 옆에 한 칸 뒤로 물러선 회반죽 장물 창고와 나무 상자 더미가 맞물린 뒷골목 전당포.",
        "cat": "town",
        "interior": ["shop", "storeroom"],
        "tags": _slum_tags(
            "전당포", "장물상", "암시장", "고물상점", "쇠창살", "상점",
            "pawnshop", "pawnbroker", "fence", "black-market", "shop",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # Seam backing behind forward wing right edge (`x=4, y=3..6`)
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

            # Recessed Right 3w Plaster Vault Annex (`x=5..7, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(5, 2, 3, 1, slate_slabs, west_parapet=False, east_parapet=True),
            *_slate_eave_span(5, 4, 3, right_cap=True),
            {
                "macro": "wall_span",
                "x": 5, "y": 5, "w": 3,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 6, "y": 5},
            {"part": "c37_addon_alley_crates_2x1", "x": 5, "y": 7},

            # Forward Left 5w 2-Story Brick & Dark-Slate Pawnshop (`x=0..4, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 2, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c37_sign_pawn_balls_1x1", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "c09_win_prison_bars_2w", "x": 2, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 04. `c37_rag_and_bone_scrapyard_shed` — 넝마주이 고물상 가건물 (9x7, medium)
    # Forward Left 4w patched-plank shed with tattered canvas lean-to canopy +
    # Recessed Right 5w weathered timber sorting house (`baseline y=5`) & salvage crates.
    # =========================================================================
    buildings.append({
        "id": "c37_rag_and_bone_scrapyard_shed",
        "name": "넝마주이 고물상 가건물",
        "enName": "Rag-and-Bone Scrapyard Shed",
        "description": "기운 천막 차양 아래 작업대와 숫돌을 갖춘 전방 고물 작업동과 한 칸 뒤로 물러선 낡은 목조 분류 창고, 도르래와 잡동사니 상자가 어우러진 넝마주이 작업장.",
        "cat": "town",
        "interior": ["storeroom", "warehouse"],
        "tags": _slum_tags(
            "넝마주이", "고물상", "폐품창고", "가건물", "헛간", "창고",
            "scrapyard", "rag-and-bone", "salvage", "shed", "storeroom",
        ),
        "width": 9,
        "height": 7,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 3, "y": 3},
            {"part": "wt_wall_cobble1f_mA", "x": 3, "y": 4},

            # Recessed Right 5w Weathered Timber Sorting House (`x=4..8, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(
                4, 1, 5, 1, plank_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c37_chimney_stovepipe_1x2", "x": 7, "y": 0},
                ],
            ),
            *_timber_eave_span(4, 3, 5),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 5,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "cavity_double_2x2", "x": 5, "y": 4},
            {"part": "wt_win_porthole_1w", "x": 7, "y": 4},
            {"part": "c37_addon_alley_crates_2x1", "x": 7, "y": 6},

            # Forward Left 4w Salvage Shed + Tattered Lean-To Canopy (`x=0..3, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(
                0, 1, 4, 2, plank_slabs,
                roof_props=[
                    {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 0},
                ],
            ),
            *_timber_eave_span(0, 4, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c37_addon_tattered_canopy_3x2", "x": 0, "y": 5},
            {"part": "addon_lantern_lit", "x": 3, "y": 5},
        ],
        "doorEvents": [_double_oak_door(5, 4)],
    })

    # =========================================================================
    # 05. `c37_under_ward_dive_tavern` — 하층구 선술집 〈깨진 술통〉 (9x8, large)
    # Featured GIF index = 4! Dim shuttered 2-story timber pub ("The Broken Barrel")
    # + recessed taproom annex with slanted iron-barred basement cellar hatch & lantern!
    # =========================================================================
    buildings.append({
        "id": "c37_under_ward_dive_tavern",
        "name": "하층구 선술집 〈깨진 술통〉",
        "enName": "Under-Ward Dive Tavern (The Broken Barrel)",
        "description": "어둑한 납유리창과 삐딱한 덧창 너머로 등불이 흔들리는 2층 목조 선술집 본채 옆에 밀주 지하실로 통하는 쇠창살 해치 별채가 붙은 하층구 주점 〈깨진 술통〉.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _slum_tags(
            "선술집", "주점", "깨진술통", "밀주창고", "지하실해치", "뒷골목주점",
            "dive-tavern", "tavern", "pub", "broken-barrel", "cellar-hatch",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 5, "y": 3},
            {"part": "wt_wall_cobble1f_mA", "x": 5, "y": 5},

            # Recessed Right 3w Cellar Taproom Annex (`x=6..8, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 2, 3, 1, plank_slabs, west_parapet=False, east_parapet=True),
            {"part": "c37_chimney_stovepipe_1x2", "x": 7, "y": 1},
            *_timber_eave_span(6, 4, 3),
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 3,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 5},
            {"part": "c37_addon_cellar_hatch_2x1", "x": 6, "y": 7},

            # Forward Left 6w 2-Story Shuttered Timber Pub (`x=0..5, y=0..7`, baseline `y=7`)
            {"part": "wt_roof_l", "x": 0, "y": 0},
            {"part": "wt_roof_mA", "x": 2, "y": 0},
            {"part": "wt_roof_mB", "x": 3, "y": 0},
            {"part": "wt_roof_r", "x": 4, "y": 0},
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c03_sign_wine_cask_1x1", "x": 0, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
        ],
        "doorEvents": [_double_oak_door(3, 6)],
    })

    # =========================================================================
    # 06. `c37_double_door_slum_tenement` — 쌍문 다세대 판자 빈민가 블록 (11x8, medium, 2 doors)
    # Multi-unit 11x8 twin-door crowded row-tenement with stepped units, patched
    # plank roofs, twin crooked stove pipes, pigeon laundry wire & wash tubs.
    # =========================================================================
    buildings.append({
        "id": "c37_double_door_slum_tenement",
        "name": "쌍문 다세대 판자 빈민가 블록",
        "enName": "Double-Door Slum Tenement Block",
        "description": "전후 단차를 둔 두 채의 2층 판자·목골 연립이 맞붙어 두 개의 독립 출입구를 이룬 11×8 과밀 다세대 블록. 기운 판자 지붕 위로 함석 연통 두 개와 비둘기 빨랫줄이 어우러진다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _slum_tags(
            "다세대", "연립주택", "쌍문연립", "빈민블록", "투도어", "공동주택",
            "tenement-block", "double-door", "row-tenement", "slum-block", "two-door",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "nr_wall_stone1f_mA", "x": 5, "y": 2},
            {"part": "nr_wall_stone1f_mA", "x": 5, "y": 4},
            {"part": "nr_wall_stone1f_mA", "x": 5, "y": 5},

            # Recessed Right 5w 2F Plank Unit B (`x=6..10, y=0..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(
                6, 0, 5, 1, plank_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "c13_roof_water_tank_1x2", "x": 7, "y": 0},
                    {"part": "c37_chimney_stovepipe_1x2", "x": 9, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 6, "y": 2, "w": 5,
                "left": "nr_wall_plank2f_mA",
                "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "win_boarded_2w", "x": 7, "y": 2},
            {"part": "win_single_broken", "x": 9, "y": 2},
            {
                "macro": "band_span",
                "x": 6, "y": 4, "w": 5,
                "left": "nr_band_oak_m",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 5,
                "left": "nr_wall_stone1f_mA",
                "mids": ["nr_wall_stone1f_mB", "nr_wall_stone1f_mA"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 1},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "cavity_single_1x2", "x": 7, "y": 5},
            {"part": "c37_win_mismatched_shutter_2w", "x": 8, "y": 5},
            {"part": "c30_addon_wash_tubs_2x1", "x": 9, "y": 7},

            # Forward Left 6w 2F Half-Timber Unit A (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, plank_slabs),
            {"part": "c37_chimney_stovepipe_1x2", "x": 1, "y": 0},
            {"part": "c37_roof_pigeon_wire_2x1", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA", "nr_wall_timber2f_mB"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "nr_wall_stone1f_l",
                "mids": ["nr_wall_stone1f_mA", "nr_wall_stone1f_mB"],
                "right": "nr_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "tc_win_casement_lit_2w", "x": 3, "y": 6},
        ],
        "doorEvents": [
            _single_oak_door(1, 6),
            _single_oak_door(7, 5),
        ],
    })

    # =========================================================================
    # 07. `c37_cobbler_knife_grinder_alcove` — 구두수선·칼갈이 골목 공방 (6x7, medium)
    # Compact 6x7 cramped craft stall: Left 3w recessed alcove under tattered
    # canvas awning & whetstone workbench + Right 3w forward 2-story shop stall!
    # =========================================================================
    buildings.append({
        "id": "c37_cobbler_knife_grinder_alcove",
        "name": "구두수선·칼갈이 골목 공방",
        "enName": "Cobbler & Knife-Grinder's Alcove",
        "description": "우측으로 한 칸 내민 비좁은 2층 회반죽 점포 옆 오목한 골목 감실에 기운 천막 차양을 치고 숫돌 수레와 구두 골 작업대를 차린 영세 수선·칼갈이 공방.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _slum_tags(
            "구두수선", "칼갈이", "수선집", "골목공방", "영세공방", "천막차양",
            "cobbler", "knife-grinder", "tinker", "workshop", "alcove", "stall",
        ),
        "width": 6,
        "height": 7,
        "stamps": [
            {"part": "nr_wall_stone1f_mA", "x": 3, "y": 2},
            {"part": "nr_wall_stone1f_mA", "x": 3, "y": 4},

            # Recessed Left 3w Grinder's Work Alcove (`x=0..2, y=1..5`, baseline `y=5` — 1 tile north!)
            *_flat_parapet_deck(0, 1, 3, 1, plank_slabs, west_parapet=True, east_parapet=False),
            *_timber_eave_span(0, 3, 3),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 3,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_mB",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 3},
            {"part": "c37_addon_tattered_canopy_3x2", "x": 0, "y": 4},

            # Forward Right 3w 2-Story Cobbler Stall (`x=3..5, y=0..6`, baseline `y=6` — +1 tile south!)
            *_flat_parapet_deck(
                3, 0, 3, 1, plank_slabs,
                terracotta_parapet=True,
                roof_props=[
                    {"part": "c37_chimney_stovepipe_1x2", "x": 4, "y": 0},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 3, "y": 2, "w": 3,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_1w", "x": 4, "y": 2},
            {
                "macro": "band_span",
                "x": 3, "y": 4, "w": 3,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 5, "w": 3,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c14_sign_shield_sword_1x1", "x": 3, "y": 5},
            {"part": "cavity_single_1x2", "x": 4, "y": 5},
            {"part": "addon_lantern_lit", "x": 5, "y": 5},
        ],
        "doorEvents": [_single_oak_door(4, 5)],
    })

    # =========================================================================
    # 08. `c37_smuggler_back_alley_safehouse` — 밀수단 뒷골목 은신처 (8x9, large)
    # Forward Left 4w innocent quiet stone facade + Recessed Right 4w secret
    # brick annex with roof escape hatch, escape ladder, dagger mark & cellar hatch!
    # =========================================================================
    buildings.append({
        "id": "c37_smuggler_back_alley_safehouse",
        "name": "밀수단 뒷골목 은신처",
        "enName": "Smuggler's Back-Alley Safe House",
        "description": "겉보기엔 덧창을 굳게 닫은 평범한 4타일 석조 주택이지만, 한 칸 뒤로 숨겨진 적벽돌 별채 옥상에 비상 탈출 해치와 사다리, 단검 암표와 지하 철창 해치를 갖춘 도적·밀수단 은신처.",
        "cat": "town",
        "interior": ["house", "warehouse"],
        "tags": _slum_tags(
            "밀수단", "은신처", "도적길드", "아지트", "비밀가옥", "옥상해치",
            "safehouse", "smuggler", "thieves-den", "hideout", "secret-house",
        ),
        "width": 8,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},

            # Recessed Right 4w Secret Brick Annex (`x=4..7, y=1..7`, baseline `y=7` — 1 tile north!)
            *_flat_parapet_deck(
                4, 1, 4, 2, slate_slabs,
                west_parapet=False, east_parapet=True,
                roof_props=[
                    {"part": "tc2_roof_hatch_2w", "x": 5, "y": 2},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c09_win_prison_bars_2w", "x": 5, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 4,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c28_sign_dagger_hood_1x1", "x": 4, "y": 6},
            {"part": "win_boarded_2w", "x": 5, "y": 6},
            {"part": "ci_addon_roof_ladder_1x4", "x": 7, "y": 3},
            {"part": "c37_addon_cellar_hatch_2x1", "x": 5, "y": 8},

            # Forward Left 4w Innocent Quiet Stone Facade (`x=0..3, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(0, 0, 4, 2, stone_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
            *_slate_eave_span(0, 3, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "win_shutter_closed", "x": 1, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 4,
                "left": "sl_band_cornice_l",
                "mids": ["sl_band_cornice_m"],
                "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "addon_lantern_off", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "tc_win_casement_day_1w", "x": 2, "y": 7},
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 09. `c37_dock_workers_flophouse` — 부두 노동자 과밀 합숙소 (10x9, large)
    # Stepped 10x9 weathered timber boarding house: Recessed Left 4w bunkhouse +
    # Forward Right 6w main boarding house with mismatched shutters & laundry roof.
    # =========================================================================
    buildings.append({
        "id": "c37_dock_workers_flophouse",
        "name": "부두 노동자 과밀 합숙소",
        "enName": "Overcrowded Dock-Workers' Flophouse",
        "description": "부두 인부와 뜨내기 선원들이 묵어가는 10×9 목조 합숙 여인숙. 기운 판자 옥상에 물탱크와 빨랫줄 두 줄이 걸려 있고 삐걱이는 짝짝이 덧창들이 다닥다닥 열려 있다.",
        "cat": "town",
        "interior": ["inn"],
        "tags": _slum_tags(
            "합숙소", "여인숙", "하숙집", "부두숙소", "선원숙소", "쪽방여관",
            "flophouse", "boarding-house", "bunkhouse", "cheap-inn", "inn",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "wt_wall_cobble1f_mA", "x": 4, "y": 3},
            {"part": "wt_wall_cobble1f_mA", "x": 4, "y": 6},

            # Recessed Left 4w Weathered Clapboard Bunkhouse (`x=0..3, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(
                0, 1, 4, 1, plank_slabs,
                west_parapet=True, east_parapet=False,
                roof_props=[
                    {"part": "c13_roof_water_tank_1x2", "x": 1, "y": 1},
                ],
            ),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_mA",
            },
            {"part": "c37_win_mismatched_shutter_2w", "x": 1, "y": 3},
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
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "wt_win_net_shutter_2w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 2},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c37_addon_alley_crates_2x1", "x": 1, "y": 8},

            # Forward Right 6w Main Timber Boarding House (`x=4..9, y=0..8`, baseline `y=8`)
            *_flat_parapet_deck(4, 0, 6, 3, plank_slabs),
            {"part": "c37_roof_pigeon_wire_2x1", "x": 5, "y": 1},
            {"part": "c13_roof_laundry_2x1", "x": 6, "y": 2},
            {"part": "c37_chimney_stovepipe_1x2", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 6,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 4},
            {"part": "c37_win_mismatched_shutter_2w", "x": 7, "y": 4},
            {
                "macro": "band_span",
                "x": 4, "y": 6, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 4, "y": 7, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "wt_win_timber_lit_2w", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 9, "y": 7},
        ],
        "doorEvents": [_weathered_arch_door(5, 7)],
    })

    # =========================================================================
    # 10. `c37_squatted_corner_mill` — 폐방앗간 불법 점거 아지트 (10x8, large)
    # Partially patched flat-roof ruin mill (`c22_slab_cracked_ruin` + `c37_slab_patched_plank`)
    # with crumbled parapet, boarded windows, tin smoke pipe, makeshift porch & old waterwheel!
    # =========================================================================
    buildings.append({
        "id": "c37_squatted_corner_mill",
        "name": "폐방앗간 불법 점거 아지트",
        "enName": "Abandoned & Squatted Corner Mill",
        "description": "무너진 석조 난간과 갈라진 슬래브를 널빤지로 얼기설기 기운 옛 방앗간 폐허에 부랑자와 기술자들이 임시 나무 현관과 함석 연통을 달아 눌러앉은 모퉁이 점거 건물.",
        "cat": "town",
        "interior": ["workshop", "house"],
        "tags": _slum_tags(
            "폐방앗간", "점거건물", "폐허집", "방앗간유적", "부랑자거처", "물레방아",
            "squatted-mill", "abandoned-mill", "ruin-house", "corner-mill", "squat",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "mc_wall_field1f_mA", "x": 5, "y": 3},
            {"part": "mc_wall_field1f_mA", "x": 5, "y": 5},

            # Recessed Right 4w Squatted Wheelhouse Annex (`x=6..9, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(6, 2, 4, 1, plank_slabs, west_parapet=False, east_parapet=True),
            *[{"part": "c22_turf_eave_log_m", "x": cx, "y": 4} for cx in range(6, 10)],
            {
                "macro": "wall_span",
                "x": 6, "y": 5, "w": 4,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "ruin_win_cracked_1w", "x": 7, "y": 5},
            {"part": "c04_waterwheel_side_2x3", "x": 8, "y": 4},
            {"part": "c10_addon_rubble_pile_2x1", "x": 6, "y": 7},

            # Forward Left 6w Patched Ruin Mill (`x=0..5, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 6, 2, mixed_ruin_plank, skip_south_cols={2, 3}),
            {"part": "c22_roof_parapet_gap_2x1", "x": 2, "y": 2},
            {"part": "c37_chimney_stovepipe_1x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 6,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 3},
            {"part": "ruin_win_boarded_2w", "x": 1, "y": 3},
            {"part": "c37_win_mismatched_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "wt_porch_roof_4w", "x": 2, "y": 6},
        ],
        "doorEvents": [_double_oak_door(3, 6)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c37_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_slum_back_alley_buildings()
    doc = emit_pack_outputs(
        "cat37_slums_back_alleys",
        "뒷골목 판자촌·전당포·빈민 연립·도적 은신처 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=4,
    )
    print(
        f"[cat37_slums_back_alleys] Authored {len(saved_parts)} parts, "
        f"compiled {doc['typesCount']} buildings -> {doc['unique2LayerTiles']} unique 2-layer tiles "
        f"(pv={doc['pvErrors']}, overlap={doc['overlapErrors']})."
    )


if __name__ == "__main__":
    main()
