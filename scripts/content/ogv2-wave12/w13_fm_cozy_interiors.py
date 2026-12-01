#!/usr/bin/env python3
"""Worker W13 — Farm-Valley Cozy Farmhouse & Barn Interiors (12 pieces).

Authors 12 strict 3/4 top-down 16px-grid indoor walls & furniture sprites locked to
`harness/object-gen-v2/palettes/fable-city.json`, verifies via `verify_and_publish`,
and writes a 3x QA contact sheet to `/tmp/preview_w13.png`.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


def wood_plank_h(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "cedar",
    base_i: int = 4,
    plank_h: int = 4,
    seed: int = 0,
) -> None:
    """Horizontal warm wood planks with subtle grain & staggered board joints."""
    for y in range(y0, y1):
        ry = (y - y0) % plank_h
        row = (y - y0) // plank_h
        joint_off = (row * 13 + seed * 7) % 19
        for x in range(x0, x1):
            if ry == plank_h - 1:
                col = c(ramp, max(1, base_i - 2))
            elif (x - x0 + joint_off) % 22 == 0 and x0 + 2 < x < x1 - 2:
                col = c(ramp, max(1, base_i - 2))
            elif ry == 0 and ((x + row * 5) % 7 != 0):
                col = c(ramp, min(6, base_i + 1))
            else:
                grain = -1 if ((x * 3 + row * 11 + seed) % 13 == 0) else 0
                col = c(ramp, max(1, base_i + grain))
            cv.px(x, y, col)


def wood_plank_v(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "aka",
    base_i: int = 3,
    plank_w: int = 6,
    seed: int = 0,
) -> None:
    """Vertical board-and-batten timber planks with subtle woodgrain."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            rx = (x - x0) % plank_w
            col_idx = (x - x0) // plank_w
            if rx == plank_w - 1:
                col = c(ramp, max(1, base_i - 2))
            elif rx == 0:
                col = c(ramp, min(6, base_i + 1))
            else:
                v = base_i + (1 if (col_idx + seed) % 3 == 0 and y < (y0 + y1) // 2 else 0)
                if (y * 5 + col_idx * 7 + seed) % 17 == 0:
                    v -= 1
                col = c(ramp, max(1, min(6, v)))
            cv.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. fm-in-wall-cottage (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_wall_cottage() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # 3/4 Top cut-wall timber header beam (y=0..7)
    cv.hline(0, 64, 0, c("wood", 1))
    wood_plank_h(cv, 0, 1, 64, 5, ramp="cedar", base_i=4, plank_h=4, seed=2)
    cv.hline(0, 64, 1, c("cedar", 6))
    # Wooden joinery pegs on top plane
    for px_x in (6, 20, 43, 57):
        cv.rect(px_x, 2, px_x + 2, 4, c("wood", 2))
    # Front crown molding (y=5..8)
    cv.hline(0, 64, 5, c("wood", 3))
    cv.hline(0, 64, 6, c("wood", 2))
    cv.hline(0, 64, 7, c("wood", 1))

    # Cream lime-plaster upper wall (y=8..31)
    for y in range(8, 31):
        for x in range(0, 64):
            base = 6 if (x + y < 44 and y < 18) else 5
            if y == 8:
                base = 3  # soft crown shadow
            elif (x * 7 + y * 13) % 29 == 0:
                base = 4
            cv.px(x, y, c("cream", base))

    # Left & right vertical corner timber studs (x=0..3, x=61..64)
    for sx0, sx1 in ((0, 3), (61, 64)):
        cv.rect(sx0, 5, sx1, 46, c("wood", 3))
        cv.vline(sx0, 5, 46, c("wood", 1))
        cv.vline(sx0 + 1, 6, 45, c("cedar", 4))
        cv.vline(sx1 - 1, 5, 46, c("wood", 1))

    # Left wall mini botanical frame (x=5..12, y=14..23)
    cv.outline_box(5, 14, 12, 23, c("cream", 6), c("wood", 2))
    cv.rect(7, 16, 10, 21, c("cream", 5))
    cv.px(8, 17, c("foliage", 4))
    cv.px(7, 18, c("foliage", 3))
    cv.px(9, 18, c("foliage", 5))
    cv.px(8, 19, c("foliage", 2))
    cv.px(8, 20, c("wood", 3))

    # Right wall painted ceramic country plate (x=52..59, y=14..21)
    cv.ellipse_fill(55.5, 17.5, 3.3, 3.3, c("blue", 3))
    cv.ellipse_fill(55.5, 17.5, 2.3, 2.3, c("white", 6))
    cv.px(55, 17, c("blue", 4))
    cv.px(56, 18, c("blue", 3))
    cv.px(54, 16, c("white", 6))

    # Recessed Cottage Lattice Window (x=17..47, y=10..28)
    cv.outline_box(17, 10, 47, 28, c("wood", 2), c("wood", 1))
    cv.outline_box(18, 11, 46, 27, c("cedar", 4), c("wood", 2))
    # Morning sky & sunlit distant meadow inside window (x=20..44, y=12..26)
    for y in range(12, 26):
        for x in range(20, 44):
            if y < 17:
                col = c("glass", 6 if (x + y) % 7 == 0 else 5)
            elif y < 22:
                col = c("glass", 4)
            else:
                col = c("foliage", 5 if y == 22 else 4)
            cv.px(x, y, col)
    # Diagonal glass sunlight glints
    for d in range(5):
        cv.px(22 + d, 13 + d, c("white", 6))
        cv.px(34 + d, 13 + d, c("white", 6))
    # Crisp white/cream wooden lattice mullions (3x2 panes)
    for mx in (28, 36):
        cv.vline(mx, 12, 26, c("cream", 6))
        cv.vline(mx + 1, 12, 26, c("cream", 3))
    cv.hline(20, 44, 19, c("cream", 6))
    cv.hline(20, 44, 20, c("cream", 3))

    # Wooden Curtain Rod + Brass Finials (y=9..10, x=12..52)
    cv.hline(13, 51, 9, c("wood", 4))
    cv.hline(13, 51, 10, c("wood", 1))
    cv.rect(11, 8, 13, 11, c("yellow", 4))
    cv.px(11, 8, c("yellow", 5))
    cv.rect(51, 8, 53, 11, c("yellow", 4))
    cv.px(51, 8, c("yellow", 5))

    # Floral Chintz Curtains draped & tied back on left (x=13..22) and right (x=42..51)
    for side, cx0, cx1 in (("L", 13, 22), ("R", 42, 51)):
        for y in range(10, 30):
            dy = y - 10
            # Curve inward toward tie-back at y=21, then flare slightly
            if y < 21:
                inward = dy // 4
            else:
                inward = 2 - (y - 21) // 4
            xa = cx0 + (0 if side == "L" else inward)
            xb = cx1 - (inward if side == "L" else 0)
            for x in range(xa, xb):
                fold = (x - xa) % 3
                if x == xa or x == xb - 1:
                    col = c("kinari", 2)
                elif fold == 0:
                    col = c("kinari", 5)
                elif fold == 1:
                    col = c("cream", 6)
                else:
                    col = c("kinari", 3)
                cv.px(x, y, col)
        # Tiny floral rosebud prints on curtains
        buds = [(15, 13), (18, 16), (15, 24), (17, 27)] if side == "L" else [(47, 13), (45, 16), (48, 24), (46, 27)]
        for bx, by in buds:
            cv.px(bx, by, c("red", 3))
            cv.px(bx + 1, by, c("pink", 4))
            cv.px(bx, by + 1, c("foliage", 4))
        # Red ribbon tie-back at y=21
        tx0 = 13 if side == "L" else 44
        tx1 = 20 if side == "L" else 51
        cv.hline(tx0, tx1, 21, c("red", 3))
        cv.px((tx0 + tx1) // 2, 21, c("red", 5))
        cv.px((tx0 + tx1) // 2, 22, c("red", 2))

    # Protruding 3/4 Windowsill + Flowerpots (x=16..48, y=27..30)
    cv.hline(16, 48, 27, c("cedar", 6))
    cv.hline(16, 48, 28, c("cedar", 4))
    cv.hline(16, 48, 29, c("wood", 2))
    cv.hline(17, 47, 30, c("cream", 2))
    # Two mini flowerpots on sill (x=24..28, x=36..40)
    for fx, fl_col in ((24, c("yellow", 5)), (36, c("pink", 4))):
        cv.rect(fx, 25, fx + 4, 28, c("brick", 4))
        cv.hline(fx - 1, fx + 5, 25, c("brick", 5))
        cv.vline(fx + 3, 25, 28, c("brick", 2))
        cv.rect(fx, 23, fx + 4, 25, c("foliage", 4))
        cv.px(fx + 1, 22, fl_col)
        cv.px(fx + 2, 23, fl_col)
        cv.px(fx, 24, c("foliage", 5))

    # Warm Oak Wainscotting (원목 허리판, y=31..46)
    cv.hline(3, 61, 31, c("cedar", 6))
    cv.hline(3, 61, 32, c("cedar", 4))
    cv.hline(3, 61, 33, c("wood", 2))
    cv.rect(3, 34, 61, 44, c("cedar", 3))
    # 4 Recessed Shaker wainscoting panels
    for px0 in (5, 19, 33, 47):
        px1 = px0 + 12
        cv.outline_box(px0, 35, px1, 43, c("cedar", 4), c("wood", 2), hi=c("cedar", 5), sh=c("cedar", 2))
        # Subtle vertical beadboard lines inside panel
        for vx in range(px0 + 3, px1 - 2, 3):
            cv.vline(vx, 36, 42, c("cedar", 3))
    # Baseboard plinth (y=44..46) + contact shadow (y=46..48)
    cv.hline(0, 64, 44, c("wood", 3))
    cv.hline(0, 64, 45, c("wood", 1))
    cv.rect(0, 46, 64, 48, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. fm-in-wall-barn (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_wall_barn() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Heavy 3/4 Barn Header Beam (y=0..7)
    cv.hline(0, 64, 0, c("wood", 1))
    wood_plank_h(cv, 0, 1, 64, 5, ramp="cedar", base_i=3, plank_h=4, seed=5)
    cv.hline(0, 64, 1, c("cedar", 5))
    cv.hline(0, 64, 5, c("wood", 2))
    cv.hline(0, 64, 6, c("wood", 1))

    # Red-cedar board-and-batten barn interior wall (y=7..39)
    wood_plank_v(cv, 0, 7, 64, 39, ramp="aka", base_i=3, plank_w=5, seed=3)
    # Top shadow under beam
    for x in range(64):
        cv.px(x, 7, c("aka", 1))

    # Heavy Red-Cedar Structural Posts (left x=0..5, center x=29..35, right x=59..64)
    for px0, px1 in ((0, 5), (29, 35), (59, 64)):
        cv.rect(px0, 5, px1, 45, c("brick", 2))
        cv.vline(px0, 5, 45, c("brick", 0))
        cv.vline(px0 + 1, 6, 44, c("brick", 4))
        cv.vline(px0 + 2, 6, 44, c("aka", 4))
        cv.vline(px1 - 1, 5, 45, c("brick", 1))
        # Iron reinforcement plates + wooden pegs at top
        cv.rect(px0 + 1, 7, px1 - 1, 10, c("steel", 2))
        cv.px(px0 + 2, 8, c("steel", 5))

    # Diagonal cedar knee-braces near top corners
    for d in range(8):
        cv.rect(5 + d, 14 - d, 7 + d, 16 - d, c("cedar", 4))
        cv.px(5 + d, 16 - d, c("wood", 1))
        cv.rect(21 + d, 7 + d, 23 + d, 9 + d, c("cedar", 3))
        cv.px(21 + d, 9 + d, c("wood", 1))
        cv.rect(35 + d, 14 - d, 37 + d, 16 - d, c("cedar", 4))
        cv.px(35 + d, 16 - d, c("wood", 1))
        cv.rect(51 + d, 7 + d, 53 + d, 9 + d, c("cedar", 3))
        cv.px(51 + d, 9 + d, c("wood", 1))

    # Center Post: Lucky Forged-Iron Horseshoe on Cedar Plaque (x=27..37, y=13..24)
    cv.outline_box(27, 13, 37, 24, c("cedar", 4), c("wood", 1), hi=c("cedar", 5))
    # U-shaped lucky horseshoe (ends up!)
    hs_pts = [
        (29, 15), (30, 15), (34, 15), (35, 15),
        (29, 16), (30, 16), (34, 16), (35, 16),
        (29, 17), (30, 17), (34, 17), (35, 17),
        (29, 18), (30, 18), (34, 18), (35, 18),
        (29, 19), (30, 19), (34, 19), (35, 19),
        (30, 20), (31, 20), (33, 20), (34, 20),
        (31, 21), (32, 21), (33, 21),
    ]
    for hx, hy in hs_pts:
        cv.px(hx, hy + 1, c("wood", 1))
    for hx, hy in hs_pts:
        cv.px(hx, hy, c("steel", 5 if (hx + hy) % 3 == 0 else 3))
    cv.px(29, 15, c("steel", 6))
    cv.px(34, 15, c("steel", 6))

    # Left Bay: Coiled Hemp Rope on Wooden Peg + Leather Bridle (x=8..25, y=15..32)
    # Shadow behind rope
    cv.ellipse_fill(16, 24, 6.2, 6.8, c("aka", 1))
    # Outer & inner braided rope coils
    for r_out, r_in, si in ((5.8, 3.2, 4), (4.8, 2.8, 5)):
        for y in range(17, 32):
            for x in range(9, 23):
                dist2 = ((x - 15.5) / r_out) ** 2 + ((y - 23.5) / (r_out * 1.1)) ** 2
                in2 = ((x - 15.5) / r_in) ** 2 + ((y - 23.5) / (r_in * 1.1)) ** 2
                if in2 >= 1.0 >= dist2:
                    twist = (x + y) % 3
                    shade = si + (1 if twist == 0 and y < 24 else (-1 if twist == 2 else 0))
                    cv.px(x, y, c("straw", max(1, min(5, shade))))
    # Wooden wall peg at top of coil + hanging rope tail
    cv.rect(14, 15, 17, 18, c("wood", 2))
    cv.px(15, 15, c("cedar", 5))
    cv.vline(19, 27, 34, c("straw", 3))
    cv.vline(20, 28, 34, c("straw", 1))
    cv.px(19, 34, c("straw", 5))

    # Right Bay: Shuttered Hayloft Vent Window (x=39..51, y=13..25) + Warm Barn Lantern (x=52..58, y=18..29)
    cv.outline_box(39, 13, 51, 25, c("wood", 1), c("wood", 0))
    cv.outline_box(40, 14, 50, 24, c("wood", 2), c("cedar", 3))
    # Golden hay peeking through slats
    for sy in range(15, 23, 2):
        cv.hline(41, 49, sy, c("straw", 4 if sy < 19 else 3))
        cv.hline(41, 49, sy + 1, c("wood", 1))
    cv.px(43, 15, c("straw", 5))
    cv.px(46, 17, c("yellow", 4))
    cv.hline(38, 52, 25, c("cedar", 4))
    cv.hline(38, 52, 26, c("wood", 1))

    # Hanging Warm Brass/Iron Barn Lantern (x=52..58, y=17..29)
    cv.hline(54, 59, 17, c("steel", 2))  # iron bracket
    cv.vline(55, 17, 20, c("steel", 3))
    cv.rect(53, 20, 58, 22, c("steel", 2))
    cv.rect(53, 22, 58, 27, c("orange", 4))
    cv.rect(54, 23, 57, 26, c("yellow", 5))
    cv.px(55, 24, c("cream", 6))
    cv.rect(53, 27, 58, 29, c("steel", 1))

    # Heavy Fieldstone & Timber Kickboard Foundation (y=38..46)
    cv.hline(0, 64, 38, c("cedar", 4))
    cv.hline(0, 64, 39, c("wood", 1))
    cv.brick_course(0, 40, 64, 46, ramp="stone", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=8)
    cv.hline(0, 64, 45, c("stone", 0))
    cv.rect(0, 46, 64, 48, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. fm-in-hearth-kitchen (tall_furniture, 5x3 = 80x48)
# ---------------------------------------------------------------------------
def build_hearth_kitchen() -> Canvas:
    cv = Canvas(5, 3)  # 80x48

    # Contact shadow at base (x=3..79, y=45..48)
    cv.rect(3, 45, 79, 48, c("asphalt", 0))

    # --- Upper Backsplash & Shelf (x=3..50, y=3..20) + Brick Heat Shield (x=50..77, y=3..20) ---
    # Wooden spice shelf crown (x=3..50, y=3..6)
    cv.outline_box(3, 3, 50, 6, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    # Spice jars & olive oil bottle on top shelf (y=0..4)
    cv.rect(6, 0, 9, 4, c("green", 3))  # herb oil bottle
    cv.px(7, 0, c("cedar", 5))
    cv.px(7, 2, c("green", 5))
    for jx, jcol in ((12, c("red", 4)), (17, c("yellow", 4)), (22, c("cream", 6))):
        cv.rect(jx, 1, jx + 4, 4, jcol)
        cv.hline(jx, jx + 4, 0, c("wood", 3))
        cv.px(jx + 1, 2, c("white", 6))
    # Small blue ceramic bowl on shelf
    cv.rect(41, 1, 47, 4, c("blue", 4))
    cv.hline(41, 47, 1, c("white", 6))

    # Cream subway-tile backsplash (x=4..50, y=6..20)
    cv.brick_course(4, 6, 50, 20, ramp="cream", base_i=5, mortar_i=3, hi_i=6, row_h=4, brick_w=7)
    cv.vline(3, 5, 21, c("wood", 1))

    # Hanging Iron Pot Rail + Gleaming Copper Pots & Skillet (x=6..48, y=7..19)
    cv.hline(6, 48, 7, c("steel", 2))
    cv.hline(6, 48, 8, c("steel", 4))
    # Copper skillet 1 (x=9..17, y=9..18)
    cv.vline(13, 8, 12, c("steel", 2))
    cv.ellipse_fill(13, 15, 4.0, 3.8, c("orange", 1))
    cv.ellipse_fill(13, 14.5, 3.5, 3.2, c("orange", 4))
    cv.ellipse_fill(12, 13.5, 1.8, 1.5, c("yellow", 5))
    # Copper saucepan 2 (x=21..29, y=9..17)
    cv.vline(25, 8, 11, c("steel", 2))
    cv.outline_box(21, 11, 29, 17, c("orange", 3), c("orange", 1), hi=c("yellow", 5))
    cv.vline(23, 12, 16, c("orange", 5))
    # Copper mini pot 3 (x=32..38, y=9..16) + Wooden ladle (x=41..45)
    cv.vline(35, 8, 11, c("steel", 2))
    cv.outline_box(32, 11, 38, 16, c("orange", 4), c("orange", 1), hi=c("yellow", 5))
    cv.vline(43, 8, 16, c("cedar", 4))
    cv.ellipse_fill(43, 17, 2.0, 1.6, c("cedar", 5))

    # Brick heat-shield behind cast-iron stove + stovepipe (x=50..77, y=0..20)
    cv.brick_course(50, 4, 77, 20, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=8)
    cv.hline(50, 77, 3, c("stone", 4))
    cv.vline(77, 3, 45, c("brick", 0))
    # Heavy black iron stovepipe (x=61..68, y=0..20)
    for y in range(0, 20):
        cv.px(61, y, c("kuro", 0))
        cv.px(62, y, c("kuro", 3))
        cv.px(63, y, c("kuro", 4))
        cv.px(64, y, c("kuro", 2))
        cv.px(65, y, c("kuro", 2))
        cv.px(66, y, c("kuro", 1))
        cv.px(67, y, c("kuro", 0))
    # Brass/steel pipe collar ring at y=6 and y=14
    cv.hline(60, 69, 6, c("steel", 4))
    cv.hline(60, 69, 14, c("steel", 3))

    # --- 3/4 Butcher-Block Countertop (x=2..51, y=20..31) ---
    cv.outline_box(2, 20, 51, 30, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
    wood_plank_h(cv, 3, 21, 50, 29, ramp="cedar", base_i=5, plank_h=3, seed=9)
    # Front bullnose counter lip (y=29..31)
    cv.hline(2, 51, 29, c("cedar", 3))
    cv.hline(2, 51, 30, c("wood", 2))
    cv.hline(3, 50, 31, c("wood", 1))

    # Prop 1 on counter: Wooden Cutting Board + Fresh Tomatoes, Greens & Chef Knife (x=5..21, y=21..28)
    cv.outline_box(6, 21, 20, 28, c("cream", 4), c("wood", 2), hi=c("cream", 5))
    cv.rect(4, 24, 6, 26, c("cream", 4))  # board handle
    # Chopped red tomatoes & green herbs
    cv.rect(8, 23, 11, 26, c("red", 4))
    cv.px(8, 23, c("red", 5))
    cv.px(11, 24, c("red", 3))
    cv.rect(13, 22, 16, 25, c("foliage", 4))
    cv.px(14, 23, c("foliage", 6))
    # Chef knife resting diagonally
    cv.hline(10, 16, 26, c("steel", 5))
    cv.hline(16, 19, 26, c("wood", 1))

    # Prop 2 on counter: Freshly Baked Golden Lattice Pie (x=24..39, y=20..29)
    # Ceramic ruffled pie dish
    cv.ellipse_fill(31.5, 25.0, 7.0, 4.2, c("wood", 2))  # dish shadow
    cv.ellipse_fill(31.5, 24.3, 6.8, 4.0, c("white", 5))
    cv.ellipse_fill(31.5, 24.2, 5.6, 3.1, c("red", 3))  # berry filling
    # Golden lattice pastry crust crisscross
    for lx in range(27, 37, 2):
        for ly in range(22, 27):
            if ((lx - 31.5) / 5.5) ** 2 + ((ly - 24.2) / 3.0) ** 2 <= 1.0:
                cv.px(lx, ly, c("yellow", 4 if (lx + ly) % 2 == 0 else 3))
    for ly in (23, 25):
        for lx in range(27, 36):
            if ((lx - 31.5) / 5.5) ** 2 + ((ly - 24.2) / 3.0) ** 2 <= 1.0:
                cv.px(lx, ly, c("orange", 4))
    cv.px(30, 22, c("yellow", 5))
    # Subtle warm aroma wisps rising above pie (y=15..19)
    cv.px(29, 18, c("white", 6))
    cv.px(30, 16, c("white", 5))
    cv.px(33, 17, c("white", 6))

    # Prop 3 on counter: Ceramic Flour Canister (x=42..49, y=19..28)
    cv.outline_box(42, 20, 49, 28, c("cream", 6), c("cream", 1))
    cv.hline(43, 48, 23, c("blue", 4))
    cv.hline(43, 48, 24, c("blue", 3))
    cv.rect(43, 19, 48, 21, c("cedar", 4))
    cv.px(45, 18, c("cedar", 5))

    # --- 3/4 Cast-Iron Stove Cooktop (x=51..78, y=19..31) ---
    cv.outline_box(51, 19, 78, 30, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.hline(51, 78, 30, c("kuro", 1))
    # Front left iron burner ring with subtle orange ember rim
    cv.ellipse_fill(58, 25, 4.2, 2.5, c("kuro", 0))
    cv.ellipse_fill(58, 25, 3.2, 1.8, c("kuro", 2))
    cv.px(55, 25, c("orange", 4))
    cv.px(61, 25, c("orange", 3))
    # Copper tea kettle simmering on right burner (x=66..75, y=18..27)
    cv.ellipse_fill(70.5, 24.0, 4.2, 3.0, c("orange", 2))
    cv.ellipse_fill(70.5, 23.3, 3.8, 2.6, c("orange", 4))
    cv.ellipse_fill(69.5, 22.5, 1.8, 1.3, c("yellow", 5))
    cv.hline(68, 73, 19, c("kuro", 1))  # arched kettle handle
    cv.vline(68, 19, 22, c("kuro", 1))
    cv.vline(73, 19, 22, c("kuro", 1))
    cv.px(66, 23, c("orange", 5))  # spout
    cv.px(65, 22, c("white", 6))  # steam puff

    # --- Front Counter Cabinets (x=3..51, y=31..46) ---
    cv.outline_box(3, 31, 51, 46, c("cedar", 3), c("wood", 1))
    # Left double cabinet doors (x=5..27) + Gingham dish towel
    cv.outline_box(5, 32, 16, 44, c("cedar", 4), c("wood", 2), hi=c("cedar", 5))
    cv.outline_box(16, 32, 27, 44, c("cedar", 4), c("wood", 2), hi=c("cedar", 5))
    cv.px(14, 37, c("yellow", 4))
    cv.px(18, 37, c("yellow", 4))
    # Checkered red-white dish towel hanging at x=8..14, y=32..41
    for ty in range(32, 41):
        for tx in range(8, 13):
            chk = ((tx - 8) // 2 + (ty - 32) // 2) % 2
            cv.px(tx, ty, c("red", 4 if ty < 38 else 3) if chk == 0 else c("white", 6 if ty < 38 else 4))
    cv.vline(13, 33, 41, c("wood", 1))

    # Center 3 wooden drawers (x=28..49, y=32..44)
    for dy0 in (32, 36, 40):
        cv.outline_box(28, dy0, 49, dy0 + 4, c("cedar", 4), c("wood", 2), hi=c("cedar", 5))
        cv.hline(37, 40, dy0 + 2, c("steel", 4))

    # --- Cast-Iron Wood Oven Front Face (x=51..77, y=30..46) ---
    cv.outline_box(51, 30, 77, 45, c("kuro", 1), c("kuro", 0))
    # Heavy oven door with glowing fire window (x=54..74, y=32..41)
    cv.outline_box(54, 32, 74, 41, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
    cv.outline_box(58, 34, 70, 39, c("orange", 3), c("kuro", 0))
    cv.rect(59, 35, 69, 38, c("orange", 4))
    cv.rect(61, 36, 67, 38, c("yellow", 5))
    cv.px(63, 36, c("cream", 6))
    # Brass oven latch & thermometer dial
    cv.rect(55, 35, 57, 38, c("yellow", 4))
    cv.rect(71, 35, 73, 37, c("cream", 6))
    # Lower ash drawer & iron cabriole legs
    cv.outline_box(55, 41, 73, 44, c("kuro", 2), c("kuro", 0))
    cv.rect(51, 44, 55, 47, c("kuro", 1))
    cv.rect(73, 44, 77, 47, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 4. fm-in-harvest-dining-table (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_harvest_dining_table() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Floor contact shadow under table & legs (x=5..60, y=42..47)
    cv.rect(7, 42, 58, 46, c("asphalt", 0))
    cv.rect(5, 44, 11, 47, c("asphalt", 0))
    cv.rect(53, 44, 59, 47, c("asphalt", 0))

    # Rear legs & stretcher rail peeking underneath (y=35..43)
    cv.rect(13, 35, 17, 43, c("wood", 1))
    cv.vline(14, 36, 42, c("wood", 2))
    cv.rect(47, 35, 51, 43, c("wood", 1))
    cv.vline(48, 36, 42, c("wood", 2))
    cv.hline(16, 48, 40, c("wood", 1))
    cv.hline(16, 48, 41, c("wood", 0))

    # Front sturdy turned oak legs (x=6..11, x=53..58, y=33..46)
    for lx in (6, 53):
        cv.rect(lx, 33, lx + 5, 46, c("wood", 2))
        cv.vline(lx, 33, 46, c("wood", 0))
        cv.vline(lx + 1, 34, 45, c("cedar", 4))
        cv.vline(lx + 2, 34, 45, c("cedar", 3))
        cv.vline(lx + 4, 33, 46, c("wood", 1))
        # Turned ring detail
        cv.hline(lx + 1, lx + 4, 38, c("cedar", 5))
        cv.hline(lx + 1, lx + 4, 39, c("wood", 1))
        cv.hline(lx + 1, lx + 4, 45, c("wood", 0))

    # Oak Table Apron (x=8..56, y=32..36)
    cv.outline_box(8, 32, 56, 36, c("wood", 3), c("wood", 1), hi=c("cedar", 4))

    # 3/4 Oiled Oak Tabletop (x=4..60, y=9..33)
    cv.outline_box(4, 9, 60, 32, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    wood_plank_h(cv, 5, 10, 59, 31, ramp="cedar", base_i=4, plank_h=4, seed=4)
    # Rounded table corners
    for cx, cy in ((4, 9), (59, 9), (4, 31), (59, 31)):
        cv.px(cx, cy, TRANSPARENT)
    cv.px(5, 9, c("wood", 1))
    cv.px(58, 9, c("wood", 1))
    # Front tabletop bullnose edge (y=31..33)
    cv.hline(5, 59, 31, c("cedar", 3))
    cv.hline(5, 59, 32, c("wood", 1))

    # Red-and-Cream Gingham Checkered Tablecloth covering center (x=12..52, y=9..38)
    for y in range(9, 38):
        is_drop = y >= 31
        for x in range(12, 52):
            gx = ((x - 12) // 3) % 2
            gy = ((y - 9) // 3) % 2
            if x in (12, 51) or y == 37:
                col = c("red", 1 if is_drop else 2)
            elif gx == 0 and gy == 0:
                col = c("cream", 4 if is_drop else 6)
            elif gx == 1 and gy == 1:
                col = c("red", 2 if is_drop else 4)
            else:
                col = c("pink", 3 if is_drop else 4)
            cv.px(x, y, col)
    # Crisp crease highlight at front edge of cloth (y=30)
    for x in range(13, 51):
        if ((x - 12) // 3) % 2 == 0:
            cv.px(x, 30, c("white", 6))
    # Shadow of cloth overhang onto oak apron
    cv.hline(12, 52, 38, c("wood", 1))

    # --- Feast Props on Tabletop ---
    # 1. Center Bubbling Harvest Stew Dutch Oven (x=24..39, y=11..25)
    cv.ellipse_fill(31.5, 20.5, 7.2, 4.8, c("red", 1))  # shadow on cloth
    cv.ellipse_fill(31.5, 19.2, 6.8, 4.6, c("brick", 3))  # terracotta/enameled pot body
    cv.ellipse_fill(30.5, 19.5, 5.5, 3.8, c("brick", 4))
    # Side handles
    cv.rect(23, 17, 25, 20, c("wood", 1))
    cv.rect(38, 17, 40, 20, c("wood", 1))
    # Pot rim & golden harvest vegetable stew inside
    cv.ellipse_fill(31.5, 16.5, 6.4, 3.6, c("cream", 5))
    cv.ellipse_fill(31.5, 16.5, 5.4, 2.8, c("orange", 4))
    # Carrot, potato, herb chunks & wooden ladle
    cv.rect(28, 16, 30, 18, c("yellow", 5))
    cv.rect(32, 15, 34, 17, c("red", 4))
    cv.px(30, 15, c("foliage", 4))
    cv.px(33, 17, c("foliage", 5))
    # Wooden ladle handle sticking out top-right
    for d in range(5):
        cv.px(34 + d, 15 - d, c("cedar", 5))
        cv.px(35 + d, 15 - d, c("wood", 2))
    # Subtle steam pixels
    cv.px(29, 10, c("white", 6))
    cv.px(32, 9, c("white", 5))

    # 2. Left Woven Bread Basket with Golden Loaves (x=7..21, y=14..26)
    cv.ellipse_fill(14.0, 21.5, 6.5, 4.2, c("wood", 2))  # shadow
    cv.ellipse_fill(14.0, 20.5, 6.2, 3.8, c("straw", 2))
    # Wicker weave texture on basket front
    for bx in range(9, 20):
        for by in range(20, 24):
            if ((bx - 14.0) / 6.0) ** 2 + ((by - 20.5) / 3.6) ** 2 <= 1.0:
                cv.px(bx, by, c("straw", 4 if (bx + by) % 2 == 0 else 2))
    # White linen napkin peeking out + 2 crusty golden bread loaves
    cv.hline(9, 19, 19, c("white", 6))
    cv.ellipse_fill(12.5, 17.5, 3.2, 2.2, c("cedar", 5))
    cv.ellipse_fill(16.0, 18.0, 3.0, 2.0, c("orange", 4))
    cv.px(12, 16, c("yellow", 5))  # flour-scored slash
    cv.px(16, 17, c("yellow", 5))

    # 3. Right Ceramic Milk Pitcher + Two Soup Bowls (x=42..57, y=10..28)
    # Tall White Milk Pitcher (x=43..51, y=10..21)
    cv.ellipse_fill(47.0, 19.5, 3.8, 2.2, c("red", 1))
    cv.outline_box(44, 12, 50, 20, c("white", 5), c("coolwhite", 1))
    cv.vline(45, 12, 19, c("white", 6))
    cv.vline(48, 12, 19, c("coolwhite", 3))
    cv.rect(45, 10, 49, 12, c("white", 6))  # spout & milk rim
    cv.px(44, 10, c("white", 6))
    # Pitcher C-shaped handle on right (preserves cloth/tabletop inside loop)
    cv.hline(50, 52, 13, c("white", 5))
    cv.vline(51, 13, 18, c("coolwhite", 2))
    cv.hline(50, 52, 17, c("coolwhite", 2))

    # Two warm soup bowls (front-left x=18..24, y=24..29 and front-right x=43..50, y=23..28)
    for bwx, bwy in ((18, 24), (43, 23)):
        cv.ellipse_fill(bwx + 3, bwy + 2.5, 3.2, 2.2, c("white", 5))
        cv.ellipse_fill(bwx + 3, bwy + 2.2, 2.2, 1.3, c("orange", 4))
        cv.px(bwx + 3, bwy + 2, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 5. fm-in-quilt-bed (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_quilt_bed() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Floor contact shadow (x=4..45, y=43..47)
    cv.rect(5, 43, 44, 47, c("asphalt", 0))

    # --- Carved Arched Oak Headboard (x=5..43, y=2..17) ---
    # Corner bedposts + turned wooden finials (x=5..9, x=39..43)
    for px0 in (5, 39):
        cv.outline_box(px0, 3, px0 + 4, 18, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
        cv.rect(px0 + 1, 1, px0 + 3, 3, c("cedar", 5))
        cv.px(px0 + 1, 1, c("yellow", 5))

    # Arched headboard panel (x=9..39, y=3..16)
    for y in range(3, 16):
        for x in range(9, 39):
            arch_top = 3 + ((x - 23.5) ** 2) / 75.0
            if y >= int(arch_top):
                if y == int(arch_top):
                    col = c("cedar", 6)
                elif y == int(arch_top) + 1:
                    col = c("wood", 2)
                elif (x - 9) % 4 == 0:
                    col = c("wood", 2)
                else:
                    col = c("cedar", 4 if y < 10 else 3)
                cv.px(x, y, col)

    # --- Mattress Frame & Fluffy Pillows (x=6..42, y=12..22) ---
    cv.outline_box(6, 14, 42, 40, c("cream", 5), c("wood", 1))
    # Two plump country pillows (left x=9..23, right x=25..39, y=11..19)
    for px0 in (9, 25):
        cv.outline_box(px0, 11, px0 + 14, 19, c("white", 5), c("kinari", 1), hi=c("white", 6), sh=c("kinari", 3))
        # Cozy pillow puff highlight + subtle red cross-stitch corner trim
        cv.rect(px0 + 3, 13, px0 + 11, 16, c("white", 6))
        cv.px(px0 + 2, 14, c("red", 3))
        cv.px(px0 + 11, 14, c("red", 3))

    # Crisp folded cream sheet turnover (x=7..41, y=19..22)
    cv.rect(7, 19, 41, 22, c("cream", 6))
    cv.hline(7, 41, 21, c("cream", 3))

    # --- Colorful Patchwork Country Quilt (x=6..42, y=22..40) ---
    # 6 cols x 3 rows of 6x5 patchwork blocks on top + draped front skirt (y=36..40)
    patch_grid = [
        [("red", 4), ("cream", 5), ("moss", 4), ("yellow", 4), ("blue", 4), ("orange", 4)],
        [("yellow", 4), ("blue", 4), ("red", 4), ("cream", 5), ("orange", 4), ("moss", 4)],
        [("moss", 4), ("orange", 4), ("cream", 5), ("red", 4), ("yellow", 4), ("blue", 4)],
    ]
    for r_i, row_cols in enumerate(patch_grid):
        py0 = 22 + r_i * 5
        py1 = py0 + 5
        for c_i, (r_name, r_idx) in enumerate(row_cols):
            px0 = 6 + c_i * 6
            px1 = px0 + 6
            cv.rect(px0, py0, px1, py1, c(r_name, r_idx))
            # Quilted seam border & tiny 2x2 contrasting star/diamond center
            cv.vline(px1 - 1, py0, py1, c(r_name, max(1, r_idx - 1)))
            cv.hline(px0, px1, py1 - 1, c(r_name, max(1, r_idx - 1)))
            cv.px(px0 + 1, py0 + 1, c(r_name, min(5, r_idx + 1)))
            # Contrasting center quilt stitch motif
            star_col = c("cream", 6) if r_name != "cream" else c("red", 4)
            cv.px(px0 + 2, py0 + 2, star_col)
            cv.px(px0 + 3, py0 + 2, star_col)

    # Quilt front overhang drape (y=37..40, 1 step darker for 3/4 depth)
    for c_i, (r_name, r_idx) in enumerate(patch_grid[-1]):
        px0 = 6 + c_i * 6
        cv.rect(px0, 37, px0 + 6, 40, c(r_name, max(1, r_idx - 2)))
    cv.vline(5, 22, 40, c("wood", 1))
    cv.vline(42, 22, 40, c("wood", 1))

    # --- Low Oak Footboard & Bedpost Feet (x=5..43, y=36..45) ---
    # Corner footboard posts
    for px0 in (5, 39):
        cv.outline_box(px0, 35, px0 + 4, 45, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
        cv.px(px0 + 1, 34, c("cedar", 5))
    # Horizontal footboard rail (x=9..39, y=38..43)
    cv.outline_box(9, 38, 39, 43, c("cedar", 3), c("wood", 1), hi=c("cedar", 5))
    for vx in range(13, 37, 6):
        cv.vline(vx, 39, 42, c("wood", 2))
    return cv


# ---------------------------------------------------------------------------
# 6. fm-in-brick-fireplace (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_brick_fireplace() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Floor contact shadow (x=2..62, y=45..48)
    cv.rect(3, 45, 61, 48, c("asphalt", 0))

    # --- Upper Brick Chimney Breast (x=14..50, y=0..17) ---
    # 3/4 top brick ledge (y=0..3)
    cv.outline_box(14, 0, 50, 3, c("brick", 5), c("brick", 1), hi=c("brick", 6))
    cv.brick_course(14, 3, 50, 17, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=4, brick_w=8)
    cv.vline(14, 0, 17, c("brick", 1))
    cv.vline(49, 0, 17, c("brick", 1))

    # --- Thick Hewn Oak Mantel Shelf (x=7..57, y=16..21) ---
    cv.outline_box(7, 16, 57, 19, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
    cv.outline_box(8, 18, 56, 21, c("wood", 3), c("wood", 1))
    # Wooden corbel brackets under mantel (x=11..15, x=49..53)
    cv.rect(11, 21, 15, 24, c("wood", 2))
    cv.rect(49, 21, 53, 24, c("wood", 2))

    # --- Props on Mantel Shelf ---
    # 1. Center Antique Wooden Mantel Clock (x=27..37, y=6..17)
    cv.outline_box(27, 8, 37, 17, c("wood", 3), c("wood", 0), hi=c("cedar", 5))
    cv.rect(29, 6, 35, 8, c("wood", 3))
    cv.hline(30, 34, 6, c("yellow", 4))  # brass crown trim
    # White clock dial + hands
    cv.ellipse_fill(31.5, 11.5, 2.6, 2.6, c("white", 6))
    cv.px(31, 10, c("kuro", 1))  # 12-o'clock hand
    cv.px(31, 11, c("kuro", 1))
    cv.px(32, 11, c("kuro", 1))  # 3-o'clock hand
    cv.px(31, 14, c("yellow", 5))  # brass pendulum peep

    # 2. Left Potted Fern/Ivy with Cascading Vine (x=10..21, y=7..22)
    cv.outline_box(13, 12, 19, 17, c("brick", 4), c("brick", 1), hi=c("orange", 5))
    cv.foliage_mound(16, 10, 4, 3, ramp="foliage", seed=3)
    # Trailing green vine cascading over left mantel corner
    for vx, vy in ((12, 14), (11, 16), (10, 18), (11, 20), (10, 22)):
        cv.rect(vx, vy, vx + 2, vy + 2, c("foliage", 4 if vy % 4 == 0 else 3))
    cv.px(11, 15, c("foliage", 5))

    # 3. Right Brass Candlestick + Delft Jar (x=42..53, y=7..17)
    cv.vline(44, 13, 17, c("yellow", 4))
    cv.hline(43, 46, 16, c("yellow", 5))
    cv.vline(44, 9, 13, c("cream", 6))
    cv.px(44, 7, c("yellow", 5))
    cv.px(44, 8, c("orange", 4))
    # Small blue floral jar (x=48..53, y=11..17)
    cv.outline_box(48, 12, 53, 17, c("blue", 4), c("blue", 1), hi=c("white", 6))
    cv.rect(49, 11, 52, 12, c("blue", 5))

    # --- Main Brick Hearth Body (x=9..55, y=21..42) ---
    cv.brick_course(9, 21, 55, 42, ramp="brick", base_i=3, mortar_i=1, hi_i=5, row_h=4, brick_w=8)
    cv.vline(9, 21, 42, c("brick", 0))
    cv.vline(54, 21, 42, c("brick", 0))
    cv.hline(15, 49, 21, c("brick", 1))  # shadow directly under mantel

    # --- Arched Firebox & Crackling Log Fire (x=20..44, y=25..42) ---
    # Brick arch lintel (y=23..27)
    for x in range(19, 45):
        arch_y = 24 + int(((x - 31.5) ** 2) / 48.0)
        cv.px(x, arch_y - 1, c("brick", 5 if x % 2 == 0 else 2))
        for y in range(arch_y, 42):
            cv.px(x, y, c("ink", 0) if y < 39 else c("brick", 1))
    cv.vline(19, 26, 42, c("brick", 1))
    cv.vline(44, 26, 42, c("brick", 1))

    # Iron grate / andirons + Split Oak Logs (x=23..41, y=36..41)
    cv.rect(24, 37, 40, 40, c("wood", 2))
    cv.hline(25, 39, 37, c("orange", 3))  # glowing ember bark
    cv.vline(23, 35, 41, c("kuro", 2))
    cv.px(23, 35, c("yellow", 4))
    cv.vline(40, 35, 41, c("kuro", 2))
    cv.px(40, 35, c("yellow", 4))

    # Multi-layered Crackling Flames (red -> orange -> bright yellow -> cream core)
    flame_cols = [
        (31.5, 33.5, 6.5, 4.5, c("red", 3)),
        (31.5, 34.0, 5.2, 3.8, c("orange", 4)),
        (31.5, 35.0, 3.8, 2.8, c("yellow", 5)),
        (31.5, 36.0, 2.0, 1.6, c("cream", 6)),
    ]
    for fcx, fcy, frx, fry, fcol in flame_cols:
        cv.ellipse_fill(fcx, fcy, frx, fry, fcol)
    # Dancing flame tongues at top
    for fx, fy, fc in (
        (27, 29, c("red", 4)), (28, 30, c("orange", 5)),
        (31, 27, c("orange", 4)), (31, 29, c("yellow", 5)), (32, 28, c("red", 4)),
        (35, 29, c("red", 4)), (35, 31, c("orange", 5)), (34, 32, c("yellow", 5)),
    ):
        cv.px(fx, fy, fc)

    # Left Stacked Firewood Holder (x=2..9, y=33..44)
    cv.rect(2, 36, 9, 44, c("kuro", 0))
    cv.vline(2, 33, 44, c("kuro", 2))
    for lx, ly in ((3, 34), (6, 35), (4, 37), (3, 40), (6, 40)):
        cv.outline_box(lx, ly, lx + 3, ly + 3, c("cedar", 5), c("wood", 1))
        cv.px(lx + 1, ly + 1, c("cedar", 6))

    # Right Iron Fireplace Tool Stand (Poker & Shovel, x=56..62, y=28..44)
    cv.hline(56, 62, 43, c("kuro", 1))
    cv.vline(59, 28, 44, c("steel", 2))
    cv.hline(57, 62, 29, c("steel", 3))
    cv.px(59, 27, c("yellow", 5))  # brass finial
    cv.vline(57, 30, 42, c("steel", 3))
    cv.vline(61, 30, 42, c("steel", 4))

    # --- Raised Flagstone Hearth Apron (x=6..58, y=41..46) ---
    cv.outline_box(6, 41, 58, 46, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    for sx in range(14, 54, 8):
        cv.vline(sx, 42, 45, c("stone", 2))
    # Warm firelight reflection on center flagstones!
    cv.hline(25, 39, 42, c("cream", 4))
    cv.hline(28, 36, 43, c("orange", 5))
    return cv


# ---------------------------------------------------------------------------
# 7. fm-in-seed-apron-cupboard (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def build_seed_apron_cupboard() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Floor contact shadow (x=5..44, y=44..47)
    cv.rect(6, 44, 43, 47, c("asphalt", 0))

    # --- Cupboard Main Cabinet Body (x=5..37, y=8..45) ---
    # Sage-green & warm cedar country apothecary frame
    cv.outline_box(5, 8, 37, 13, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))  # 3/4 top plane
    cv.outline_box(6, 13, 36, 44, c("midori", 3), c("midori", 0))
    cv.vline(7, 13, 43, c("midori", 5))
    # Wooden legs (y=43..46)
    cv.rect(7, 43, 11, 46, c("wood", 2))
    cv.rect(31, 43, 35, 46, c("wood", 2))

    # --- Props on 3/4 Cupboard Top: Tin Watering Can + Clay Pots (y=1..11) ---
    # Teal/Steel Watering Can (x=9..23, y=2..11)
    cv.outline_box(12, 4, 20, 11, c("teal", 4), c("teal", 1), hi=c("teal", 5))
    cv.vline(14, 5, 10, c("white", 6))  # specular highlight
    # Curved top handle (x=14..22, y=2..8)
    cv.hline(14, 21, 2, c("steel", 4))
    cv.vline(21, 3, 9, c("steel", 3))
    # Diagonal spout + brass rose sprinkler head (x=7..12, y=4..9)
    for d in range(5):
        cv.px(12 - d, 8 - d, c("teal", 4))
        cv.px(12 - d, 9 - d, c("teal", 2))
    cv.rect(7, 3, 9, 6, c("yellow", 4))
    cv.px(7, 3, c("yellow", 5))

    # Stacked terracotta nursery pots + green sprout (x=25..34, y=3..11)
    cv.outline_box(25, 6, 33, 11, c("brick", 4), c("brick", 1), hi=c("orange", 5))
    cv.px(28, 4, c("foliage", 5))
    cv.px(29, 5, c("foliage", 4))
    cv.px(30, 4, c("foliage", 6))

    # --- Upper Open Cubbies with Seasonal Seed Packets (x=8..34, y=14..27) ---
    cv.outline_box(8, 14, 34, 27, c("wood", 2), c("wood", 1))
    cv.hline(8, 34, 20, c("cedar", 4))  # middle shelf
    seed_rows = [
        [("pink", 4), ("foliage", 5), ("yellow", 4), ("orange", 4)],  # Spring/Summer
        [("red", 4), ("blue", 4), ("yellow", 5), ("moss", 4)],        # Summer/Autumn
    ]
    for r_i, srow in enumerate(seed_rows):
        sy0 = 15 + r_i * 6
        for c_i, (sc_name, sc_idx) in enumerate(srow):
            sx0 = 9 + c_i * 6
            cv.vline(sx0 + 5, sy0 - 1, sy0 + 5, c("cedar", 3))
            # Crisp cream seed envelope with bright botanical icon
            cv.rect(sx0, sy0, sx0 + 5, sy0 + 5, c("cream", 6))
            cv.hline(sx0, sx0 + 5, sy0, c(sc_name, sc_idx))
            cv.rect(sx0 + 1, sy0 + 2, sx0 + 4, sy0 + 4, c(sc_name, sc_idx))
            cv.px(sx0 + 2, sy0 + 2, c(sc_name, min(5, sc_idx + 1)))

    # --- Lower Seed Apothecary Drawers (3 cols x 2 rows, x=8..34, y=28..42) ---
    for r_i in range(2):
        dy0 = 28 + r_i * 7
        for c_i in range(3):
            dx0 = 8 + c_i * 8 + (1 if c_i > 0 else 0)
            dx1 = dx0 + 8
            cv.outline_box(dx0, dy0, dx1, dy0 + 6, c("cedar", 4), c("wood", 1), hi=c("cedar", 5))
            # White catalog label + brass pull
            cv.rect(dx0 + 2, dy0 + 2, dx0 + 6, dy0 + 4, c("white", 6))
            cv.px(dx0 + 3, dy0 + 4, c("yellow", 5))

    # --- Side Hook: Hanging Straw Sunhat & Gardening Apron (x=33..46, y=13..42) ---
    # Canvas gardening apron hanging beneath hat (x=35..44, y=23..41)
    cv.vline(39, 14, 24, c("cream", 4))  # neck strap
    for y in range(23, 41):
        w_half = 3 + (y - 23) // 6
        for x in range(39 - w_half, min(46, 40 + w_half)):
            if x == 39 - w_half or x == min(46, 40 + w_half) - 1 or y == 40:
                col = c("moss", 1)
            elif (x - 36) % 3 == 0:
                col = c("moss", 4)
            else:
                col = c("moss", 3)
            cv.px(x, y, col)
    # Apron front pocket + small hand trowel peeking out
    cv.outline_box(37, 31, 43, 36, c("cream", 4), c("moss", 1))
    cv.vline(40, 28, 32, c("red", 4))  # red wooden trowel handle
    cv.px(40, 28, c("yellow", 5))

    # Golden Straw Sunhat hanging on wooden peg (x=33..46, y=13..25)
    cv.ellipse_fill(39.5, 19.5, 6.2, 5.5, c("straw", 1))
    cv.ellipse_fill(39.5, 19.0, 5.6, 5.0, c("straw", 4))
    cv.ellipse_fill(39.0, 18.5, 5.0, 4.2, c("straw", 5))
    # Red hat ribbon band + crown dome
    cv.ellipse_fill(39.5, 18.8, 3.4, 2.8, c("red", 3))
    cv.ellipse_fill(39.5, 18.5, 2.5, 2.0, c("straw", 5))
    cv.px(39, 17, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 8. fm-in-farm-ledger-desk (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------
def build_farm_ledger_desk() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Floor contact shadow (x=4..45, y=28..31)
    cv.rect(4, 29, 45, 32, c("asphalt", 0))

    # --- Low Back Gallery Rail (x=4..44, y=5..10) ---
    cv.outline_box(4, 6, 44, 11, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))

    # --- 3/4 Oiled Oak Desktop (x=3..45, y=10..21) ---
    cv.outline_box(3, 10, 45, 20, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
    wood_plank_h(cv, 4, 11, 44, 19, ramp="cedar", base_i=5, plank_h=4, seed=6)
    # Front bevel lip (y=19..21)
    cv.hline(3, 45, 19, c("cedar", 3))
    cv.hline(3, 45, 20, c("wood", 1))

    # --- Desk Apron, Kneehole & Right Drawer Pedestal (y=21..30) ---
    # Left turned leg (x=4..8, y=21..30) + rear leg (x=9..12, y=21..28)
    cv.outline_box(4, 21, 8, 30, c("cedar", 3), c("wood", 1))
    cv.vline(5, 21, 29, c("cedar", 5))
    cv.rect(9, 24, 12, 28, c("wood", 1))
    # Center shallow pencil drawer (x=8..28, y=21..25) + kneehole shadow
    cv.outline_box(8, 21, 28, 25, c("cedar", 4), c("wood", 1), hi=c("cedar", 5))
    cv.px(17, 22, c("yellow", 5))
    cv.px(18, 22, c("yellow", 4))
    cv.rect(12, 25, 28, 29, c("wood", 0))
    # Right ledger drawer pedestal (x=28..44, y=21..30)
    cv.outline_box(28, 21, 44, 30, c("cedar", 3), c("wood", 1))
    cv.outline_box(29, 21, 43, 25, c("cedar", 4), c("wood", 2), hi=c("cedar", 5))
    cv.outline_box(29, 25, 43, 29, c("cedar", 4), c("wood", 2), hi=c("cedar", 5))
    cv.rect(35, 22, 38, 24, c("white", 6))
    cv.rect(35, 26, 38, 28, c("white", 6))

    # --- Props on Desk ---
    # 1. Left Propped Seasonal Calendar (x=6..16, y=2..12)
    cv.outline_box(6, 2, 16, 12, c("white", 6), c("wood", 2))
    cv.rect(7, 3, 15, 5, c("red", 4))  # header strip
    cv.px(9, 2, c("steel", 4))  # spiral rings
    cv.px(12, 2, c("steel", 4))
    # 4 seasonal day dots + circled harvest date
    for cy in (6, 8, 10):
        for cx in (8, 10, 12, 14):
            cv.px(cx, cy, c("red", 4) if (cx == 12 and cy == 8) else c("stone", 3))

    # 2. Center Open Farm Shipping Ledger Book (x=16..32, y=10..18)
    cv.outline_box(16, 10, 32, 18, c("cha", 2), c("wood", 0))
    # Left & right open pages
    cv.rect(17, 11, 24, 17, c("cream", 6))
    cv.rect(24, 11, 31, 17, c("white", 6))
    cv.vline(24, 11, 17, c("cream", 2))  # center spine crease
    # Ruled shipping lines + red tally margin
    for ly in (12, 14, 16):
        cv.hline(18, 23, ly, c("stone", 3))
        cv.hline(25, 30, ly, c("stone", 3))
    cv.vline(29, 11, 17, c("red", 3))
    cv.vline(22, 14, 19, c("red", 4))  # red ribbon bookmark hanging over edge!

    # 3. Inkwell + White Feather Quill (x=31..37, y=6..14)
    cv.rect(32, 11, 35, 14, c("navy", 1))
    cv.px(33, 11, c("glass", 5))
    # Angled white feather quill rising up-right
    for d in range(6):
        cv.px(33 + (d // 2), 11 - d, c("white", 6))
        if d >= 2:
            cv.px(34 + (d // 2), 11 - d, c("coolwhite", 4))

    # 4. Right Warm Brass & Emerald/Amber Desk Lamp (x=36..44, y=2..15)
    # Warm sunlit pool on desktop beneath lamp
    cv.ellipse_fill(39.5, 14.5, 4.0, 2.2, c("cream", 6))
    # Brass base & stem
    cv.rect(38, 13, 42, 15, c("yellow", 4))
    cv.px(39, 13, c("yellow", 5))
    cv.vline(40, 7, 13, c("yellow", 3))
    # Classic emerald-green banker shade + glowing warm bulb underneath
    cv.outline_box(36, 3, 44, 8, c("green", 3), c("green", 0), hi=c("green", 5))
    cv.hline(37, 43, 8, c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 9. fm-in-herb-drying-beam (wall_mounted, 4x2 = 64x32, hang=True)
# ---------------------------------------------------------------------------
def build_herb_drying_beam() -> Canvas:
    cv = Canvas(4, 2)  # 64x32 (hang=True -> NO ground contact shadow!)

    # Forged-iron ceiling/wall mounting straps (x=9..13, x=51..55, y=0..10)
    for ix in (9, 51):
        cv.outline_box(ix, 0, ix + 4, 10, c("steel", 2), c("kuro", 0))
        cv.vline(ix + 1, 0, 9, c("steel", 4))

    # 3/4 Hand-Hewn Cedar Drying Beam (x=2..62, y=3..10)
    cv.outline_box(2, 3, 62, 7, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
    wood_plank_h(cv, 3, 4, 61, 7, ramp="cedar", base_i=5, plank_h=3, seed=1)
    cv.outline_box(2, 6, 62, 10, c("wood", 3), c("wood", 1))
    # Re-draw iron strap front clasps over beam
    for ix in (9, 51):
        cv.rect(ix, 3, ix + 4, 10, c("steel", 2))
        cv.px(ix + 1, 5, c("steel", 5))
        cv.px(ix + 1, 8, c("steel", 5))

    # Iron S-hooks along underside of beam
    for hx in (10, 21, 32, 43, 54):
        cv.vline(hx, 9, 12, c("steel", 3))
        cv.px(hx + 1, 11, c("steel", 1))

    # --- Bundle 1: Fragrant Purple Lavender (x=5..15, y=11..28) ---
    cv.rect(9, 11, 12, 14, c("straw", 4))  # twine tie
    cv.hline(8, 13, 13, c("straw", 5))
    # Green stems fanning downward (y=14..18)
    for sx in range(7, 14):
        cv.vline(sx, 14, 19, c("moss", 3 if sx % 2 == 0 else 2))
    # Upside-down lavender flower spikes (y=18..28)
    lav_spikes = [(6, 25), (8, 27), (10, 28), (12, 27), (14, 25)]
    for lx, ly_end in lav_spikes:
        for y in range(18, ly_end):
            col = c("navy", 5) if (lx + y) % 3 == 0 else (c("pink", 3) if (lx + y) % 3 == 1 else c("navy", 3))
            cv.px(lx, y, col)
            if y < ly_end - 2:
                cv.px(lx + 1, y, c("concrete", 1))

    # --- Bundle 2: Rosemary & Velvety Sage (x=17..26, y=11..26) ---
    cv.rect(20, 11, 23, 14, c("straw", 4))
    cv.hline(19, 24, 13, c("red", 4))  # country red string bow
    for sx, send in ((18, 24), (20, 26), (21, 27), (23, 25), (24, 23)):
        for y in range(14, send):
            cv.px(sx, y, c("midori", 5 if (sx + y) % 3 == 0 else (3 if y % 2 == 0 else 2)))
            if y % 2 == 1 and 18 < sx < 24:
                cv.px(sx - 1, y, c("moss", 4))

    # --- Bundle 3: Braided White Garlic Plait (x=28..37, y=11..30) ---
    # Golden braided straw plait core
    cv.rect(31, 11, 34, 28, c("straw", 3))
    cv.vline(32, 11, 27, c("straw", 5))
    # 5 plump overlapping ivory garlic bulbs alternating left/right
    bulbs = [(30.5, 16.0), (34.0, 18.5), (30.5, 21.5), (34.0, 24.0), (32.0, 27.0)]
    for gx, gy in bulbs:
        cv.ellipse_fill(gx, gy + 0.5, 2.7, 2.2, c("kinari", 1))
        cv.ellipse_fill(gx, gy, 2.4, 1.9, c("cream", 6))
        cv.px(int(gx) - 1, int(gy) - 1, c("white", 6))
        cv.px(int(gx), int(gy) + 2, c("kinari", 3))  # root wisp

    # --- Bundle 4: Ristra of Glossy Red Chili Peppers (x=39..48, y=11..29) ---
    cv.vline(43, 11, 26, c("straw", 3))
    chilies = [(41, 14), (44, 15), (40, 18), (45, 19), (41, 22), (44, 23), (42, 25)]
    for cx, cy in chilies:
        cv.px(cx + 1, cy, c("foliage", 3))  # green chili cap
        cv.rect(cx, cy + 1, cx + 3, cy + 4, c("red", 4))
        cv.vline(cx + 2, cy + 1, cy + 4, c("red", 2))
        cv.px(cx, cy + 1, c("orange", 5))  # glossy highlight
        cv.px(cx + 1, cy + 4, c("red", 3))

    # --- Bundle 5: Golden Chamomile & Thyme Bouquet (x=50..60, y=11..25) ---
    cv.rect(53, 11, 56, 14, c("straw", 4))
    cv.hline(52, 57, 13, c("blue", 4))  # cornflower ribbon tie
    for sx in range(51, 59):
        cv.vline(sx, 14, 21, c("moss", 3 if sx % 2 == 0 else 2))
    # Cluster of tiny golden-and-white dried chamomile blossoms at bottom (y=19..25)
    cv.ellipse_fill(54.5, 22.0, 4.5, 3.0, c("moss", 2))
    for bx, by in ((51, 21), (53, 20), (56, 20), (58, 22), (52, 23), (55, 23), (54, 24)):
        cv.px(bx, by, c("yellow", 5))
        cv.px(bx + 1, by, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 10. fm-in-braided-hearth-rug (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def build_braided_hearth_rug() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    cx, cy = 31.5, 15.5
    rx_max, ry_max = 29.0, 13.0

    # Plush 1px lower fabric thickness shadow along bottom rim
    cv.ellipse_fill(cx, cy + 1.0, rx_max, ry_max, c("cha", 1))

    # Concentric hand-braided rag rug bands (outer -> inner)
    bands = [
        (1.00, "brick", 2),   # russet/walnut outer border
        (0.89, "cream", 4),   # warm oatmeal braid
        (0.77, "red", 3),     # barn-red country rag braid
        (0.64, "moss", 3),    # sage-heather green braid
        (0.51, "straw", 4),   # golden harvest wheat braid
        (0.37, "tile", 4),    # country denim-blue braid
        (0.22, "aka", 4),     # warm terracotta hearth core
    ]

    for y in range(1, 31):
        for x in range(2, 62):
            nd = (((x - cx) / rx_max) ** 2 + ((y - cy) / ry_max) ** 2) ** 0.5
            if nd > 1.0:
                continue
            # Pick concentric braided band
            chosen = bands[0]
            for thresh, r_name, r_idx in bands:
                if nd <= thresh:
                    chosen = (thresh, r_name, r_idx)
            _, r_name, r_idx = chosen

            # Subtle diagonal plait stitch texture (only +-1 step so rug stays cozy & walkable-looking!)
            plait = ((x + y * 2) % 4 == 0)
            top_left_lit = (x < cx and y < cy)
            if nd > 0.94:
                shade = max(1, r_idx - 1)
            elif plait and top_left_lit:
                shade = r_idx + 1
            elif ((x - y) % 5 == 0) and not top_left_lit:
                shade = max(1, r_idx - 1)
            else:
                shade = r_idx
            cv.px(x, y, c(r_name, shade))

    # Tiny woven loop fringe accents at left & right oval ends (x=2, x=61)
    for fy in range(13, 19, 2):
        cv.px(2, fy, c("cream", 4))
        cv.px(61, fy, c("cream", 3))
    return cv


# ---------------------------------------------------------------------------
# 11. fm-in-barn-stall-partition (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def build_barn_stall_partition() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Floor contact shadow (x=2..62, y=45..48)
    cv.rect(2, 45, 62, 48, c("asphalt", 0))

    # --- Recessed 3/4 Stall Enclosure Back/Side Rail & Golden Hay Floor ---
    # Rear stall low tie-beam & dark recessed stall interior top (x=5..59, y=8..20)
    cv.outline_box(5, 8, 59, 12, c("wood", 3), c("wood", 1), hi=c("cedar", 4))
    cv.rect(5, 12, 59, 22, c("soil", 1))
    for vx in range(9, 57, 6):
        cv.vline(vx, 12, 22, c("soil", 0))

    # Deep golden straw & hay bedding across the stall floor (x=5..59, y=19..44)
    cv.rect(5, 19, 59, 44, c("straw", 2))
    hay_mounds = [
        (16, 25, 10, 5, 4), (35, 25, 11, 5, 4), (49, 26, 9, 5, 3),
        (18, 32, 11, 6, 5), (38, 33, 12, 6, 4), (49, 36, 9, 6, 5),
        (36, 39, 10, 5, 5),
    ]
    for hcx, hcy, hrx, hry, hi in hay_mounds:
        cv.ellipse_fill(hcx, hcy, hrx, hry, c("straw", hi))
    # Sunlit golden hay stalks & wisps (2-4px crisp clusters)
    for sx, sy in (
        (10, 24), (17, 26), (34, 24), (41, 26), (48, 25),
        (35, 32), (44, 33), (37, 39), (47, 39),
    ):
        cv.hline(sx, sx + 4, sy, c("yellow", 4))
        cv.px(sx + 1, sy, c("yellow", 5))
        cv.px(sx + 2, sy + 1, c("straw", 3))

    # Left Inner Wooden Hay Manger Rack overflowing with bright golden hay (x=7..26, y=9..22)
    cv.outline_box(7, 10, 26, 21, c("wood", 2), c("wood", 0), hi=c("cedar", 4))
    cv.ellipse_fill(16.5, 13.5, 8.0, 4.2, c("straw", 5))
    cv.ellipse_fill(16.0, 12.5, 6.2, 3.0, c("yellow", 4))
    cv.hline(12, 20, 10, c("yellow", 5))
    for mx in range(9, 25, 3):
        cv.vline(mx, 11, 20, c("wood", 3))
        cv.px(mx + 1, 19, c("wood", 1))

    # Right Inner Galvanized Water Trough (x=41..56, y=12..22)
    cv.outline_box(41, 12, 56, 22, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.rect(43, 13, 54, 18, c("glass", 4))
    cv.hline(44, 52, 14, c("glass", 6))
    cv.hline(45, 50, 16, c("glass", 5))
    cv.hline(42, 55, 19, c("steel", 4))

    # --- Front Wooden Stall Partition & Hinged Half-Gate ---
    # 3 Heavy Squared Oak/Cedar Posts (left x=2..7, center x=27..32, right x=57..62)
    for px0 in (2, 27, 57):
        cv.outline_box(px0, 5, px0 + 5, 9, c("cedar", 5), c("wood", 0), hi=c("cedar", 6))
        cv.outline_box(px0, 8, px0 + 5, 46, c("wood", 3), c("wood", 0))
        cv.vline(px0 + 1, 9, 45, c("cedar", 4))
        cv.rect(px0, 43, px0 + 5, 46, c("steel", 1))

    # Left Solid-and-Bar Stall Wall Section (x=7..27, y=18..45)
    cv.outline_box(7, 18, 27, 22, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    for bx in range(9, 26, 3):
        cv.vline(bx, 22, 29, c("wood", 1))
        cv.vline(bx + 1, 22, 29, c("cedar", 3))
    wood_plank_h(cv, 7, 29, 27, 44, ramp="wood", base_i=4, plank_h=4, seed=8)
    cv.hline(7, 27, 29, c("wood", 0))
    cv.hline(7, 27, 44, c("wood", 0))
    for d in range(14):
        cv.px(9 + d, 30 + (d * 12) // 14, c("cedar", 4))
        cv.px(10 + d, 30 + (d * 12) // 14, c("wood", 1))

    # Right Hinged Livestock Half-Gate (x=32..57, y=21..44 — rich oak rails contrasting cleanly against bright golden hay!)
    for ry0 in (21, 28, 35, 41):
        rh = 4 if ry0 < 41 else 3
        # Cast 1px shadow onto hay below rail
        if ry0 + rh < 44:
            cv.hline(32, 57, ry0 + rh, c("straw", 1))
        cv.outline_box(32, ry0, 57, ry0 + rh, c("wood", 4), c("wood", 0), hi=c("cedar", 5))
    # Diagonal gate timber brace
    for dx in range(21):
        gx = 34 + dx
        gy = 24 + (dx * 16) // 21
        cv.rect(gx, gy, gx + 2, gy + 2, c("wood", 4))
        cv.px(gx, gy, c("cedar", 5))
        cv.px(gx + 2, gy + 1, c("wood", 0))
    # Forged-iron strap hinges & sliding bolt latch
    for hy in (22, 36):
        cv.rect(53, hy, 58, hy + 2, c("steel", 2))
        cv.px(54, hy, c("steel", 5))
    cv.rect(30, 22, 36, 25, c("steel", 2))
    cv.hline(31, 35, 23, c("steel", 5))

    # Golden hay wisps spilling slightly forward under the gate & left wall (y=43..46)
    for hx in (12, 16, 35, 40, 46, 51):
        cv.hline(hx, hx + 3, 44, c("yellow", 4))
        cv.px(hx + 1, 45, c("straw", 4))
    return cv


# ---------------------------------------------------------------------------
# 12. fm-in-rocking-chair-yarn (low_furniture, 2x2 = 32x32)
# ---------------------------------------------------------------------------
def build_rocking_chair_yarn() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Floor contact shadow under rockers & basket (y=28..31)
    cv.rect(3, 28, 30, 31, c("asphalt", 0))

    # --- 3/4 Carved Oak Rocking Chair (x=2..20, y=2..30) ---
    # Curved top crest rail (x=4..18, y=2..6)
    cv.outline_box(4, 3, 18, 6, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    cv.rect(6, 2, 16, 4, c("cedar", 5))
    cv.hline(6, 16, 2, c("wood", 1))

    # Side backrest stiles (x=4..6, x=16..18, y=5..16) + vertical wooden spindles
    cv.outline_box(4, 5, 6, 17, c("cedar", 4), c("wood", 1))
    cv.outline_box(16, 5, 18, 17, c("cedar", 4), c("wood", 1))
    for sx in (7, 9, 11, 13, 15):
        cv.vline(sx, 6, 15, c("cedar", 4 if sx % 4 == 3 else 3))

    # Cozy red-and-cream knitted shawl draped over top-right corner of backrest (x=12..18, y=3..11)
    cv.rect(12, 3, 18, 10, c("red", 4))
    cv.vline(17, 4, 10, c("red", 2))
    cv.hline(12, 17, 4, c("red", 5))
    cv.hline(12, 17, 8, c("cream", 6))
    cv.px(13, 10, c("cream", 5))
    cv.px(15, 10, c("cream", 5))

    # Plump Quilted Seat Cushion (x=5..18, y=14..20)
    cv.outline_box(5, 14, 18, 20, c("cream", 5), c("wood", 2), hi=c("cream", 6))
    cv.px(9, 16, c("moss", 4))
    cv.px(13, 16, c("red", 4))
    cv.hline(5, 18, 20, c("cedar", 4))  # wooden seat front edge

    # Curved 3/4 Oak Armrests (left x=2..6, right x=16..20, y=11..18)
    for ax in (2, 16):
        cv.outline_box(ax, 12, ax + 4, 15, c("cedar", 5), c("wood", 1), hi=c("cedar", 6))
        cv.vline(ax + 1, 15, 21, c("cedar", 3))
        cv.vline(ax + 2, 15, 21, c("wood", 1))

    # Chair legs (y=20..27) + Two Graceful Curved Rocker Runners (x=2..20, y=25..30)
    for lx in (4, 15):
        cv.rect(lx, 20, lx + 3, 27, c("cedar", 3))
        cv.vline(lx, 20, 27, c("wood", 1))
    cv.hline(6, 15, 23, c("wood", 2))  # front stretcher rung

    # Curved wooden rockers (left runner x=2..9, right runner x=13..20, sweeping arc!)
    for rx0 in (2, 12):
        for dx in range(9):
            ry = 26 + (1 if 2 <= dx <= 6 else 0) + (1 if 3 <= dx <= 5 else 0)
            cv.px(rx0 + dx, ry - 1, c("cedar", 5))
            cv.px(rx0 + dx, ry, c("wood", 2))
            cv.px(rx0 + dx, ry + 1, c("wood", 0))

    # --- Wicker Knitting Yarn Basket Beside Chair (x=19..30, y=13..29) ---
    # Crossed knitting needles sticking up diagonally (x=22..30, y=13..20)
    for d in range(6):
        cv.px(23 + d, 19 - d, c("cream", 6))
        cv.px(28 - d, 19 - d, c("coolwhite", 5))
    cv.px(29, 13, c("red", 4))   # red bead tip
    cv.px(22, 13, c("blue", 4))  # blue bead tip

    # Three plump balls of colorful wool yarn (rose-red, sky-blue, sunny gold)
    cv.ellipse_fill(22.5, 19.5, 2.6, 2.3, c("red", 4))
    cv.px(22, 18, c("pink", 5))
    cv.px(23, 19, c("red", 2))
    cv.ellipse_fill(26.8, 19.5, 2.6, 2.3, c("blue", 4))
    cv.px(26, 18, c("blue", 5))
    cv.ellipse_fill(24.8, 17.8, 2.3, 2.0, c("yellow", 4))
    cv.px(24, 17, c("yellow", 5))

    # Round woven wicker basket body (x=19..30, y=20..29)
    cv.outline_box(19, 20, 30, 23, c("straw", 4), c("wood", 1), hi=c("straw", 5))  # braided rim
    for y in range(23, 29):
        inset = (y - 23) // 3
        for x in range(20 + inset, 30 - inset):
            if x == 20 + inset or x == 29 - inset or y == 28:
                col = c("wood", 1)
            else:
                col = c("straw", 4 if (x + y) % 2 == 0 else 2)
            cv.px(x, y, col)

    # Trailing strand of red yarn curling onto floor (x=17..22, y=27..30)
    for yx, yy in ((21, 23), (20, 25), (19, 27), (18, 29), (19, 30), (20, 30)):
        cv.px(yx, yy, c("red", 4))
    return cv


def render_preview_3x(items: list[dict], out_path: Path) -> None:
    """Render a crisp 3x NEAREST contact sheet on neutral slate checkerboard to `/tmp/preview_w13.png`."""
    scale = 3
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 88 * scale, 64 * scale
    pad = 8 * scale
    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = rows * cell_h + (rows + 1) * pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (42, 40, 52, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        gx = idx % cols
        gy = idx // cols
        x0 = pad + gx * (cell_w + pad)
        y0 = pad + gy * (cell_h + pad)

        # Subtle checkerboard behind sprite to inspect silhouette & binary alpha
        for cy in range(y0, y0 + cell_h - 14 * scale, 8 * scale):
            for cx in range(x0, x0 + cell_w, 8 * scale):
                chk = ((cx - x0) // (8 * scale) + (cy - y0) // (8 * scale)) % 2
                bg = (58, 56, 70, 255) if chk == 0 else (50, 48, 62, 255)
                draw.rectangle([cx, cy, min(x0 + cell_w - 1, cx + 8 * scale - 1), min(y0 + cell_h - 14 * scale - 1, cy + 8 * scale - 1)], fill=bg)

        im: Image.Image = it["canvas"].im
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + (cell_h - 14 * scale - up.height) // 2
        sheet.alpha_composite(up, (px, py))

        label = f"{it['id']} ({it['w']}x{it['h']})"
        draw.text((x0 + 4, y0 + cell_h - 12 * scale), label, fill=(235, 230, 215, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w13] Saved 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "fm-in-wall-cottage",
            "name": "농가 실내 크림 회벽 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["farm-valley", "indoor", "wall", "cottage", "window", "wainscoting"],
            "description": "크림색 회벽과 격자 창문·꽃무늬 커튼·원목 허리판 농가 실내 벽체",
            "canvas": build_wall_cottage(),
        },
        {
            "id": "fm-in-wall-barn",
            "name": "외양간 실내 삼나무 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["farm-valley", "indoor", "wall", "barn", "cedar", "horseshoe"],
            "description": "붉은 삼나무 기둥과 밧줄·말편자가 걸린 외양간 실내 벽체",
            "canvas": build_wall_barn(),
        },
        {
            "id": "fm-in-hearth-kitchen",
            "name": "시골 주방 무쇠 오븐 조리대",
            "type": "tall_furniture",
            "w": 5,
            "h": 3,
            "tags": ["farm-valley", "indoor", "kitchen", "oven", "counter", "pie"],
            "description": "무쇠 오븐·구리 냄비 걸이·도마·갓 구운 파이가 놓인 시골 주방 조리대",
            "canvas": build_hearth_kitchen(),
        },
        {
            "id": "fm-in-harvest-dining-table",
            "name": "수확 스튜 체크무늬 원목 식탁",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["farm-valley", "indoor", "table", "dining", "stew", "gingham"],
            "description": "체크무늬 식탁보 위 수확 스튜·빵 바구니·우유 주전자가 놓인 원목 식탁",
            "canvas": build_harvest_dining_table(),
        },
        {
            "id": "fm-in-quilt-bed",
            "name": "패치워크 퀼트 원목 침대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["farm-valley", "indoor", "bed", "quilt", "bedroom", "cozy"],
            "description": "알록달록 패치워크 퀼트 이불과 베개가 놓인 아늑한 원목 침대",
            "canvas": build_quilt_bed(),
        },
        {
            "id": "fm-in-brick-fireplace",
            "name": "붉은 벽돌 장작불 벽난로",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["farm-valley", "indoor", "fireplace", "brick", "hearth", "clock"],
            "description": "장작불이 타오르고 선반 위 시계·화분이 놓인 붉은 벽돌 벽난로",
            "canvas": build_brick_fireplace(),
        },
        {
            "id": "fm-in-seed-apron-cupboard",
            "name": "씨앗 봉투 원예 찬장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["farm-valley", "indoor", "cupboard", "seeds", "gardening", "straw-hat"],
            "description": "계절별 씨앗 봉투 서랍과 물뿌리개·밀짚모자가 걸린 원예 찬장",
            "canvas": build_seed_apron_cupboard(),
        },
        {
            "id": "fm-in-farm-ledger-desk",
            "name": "농장 출하 장부 책상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "indoor", "desk", "ledger", "calendar", "lamp"],
            "description": "계절 달력·농장 출하 장부·깃펜·탁상 램프가 놓인 책상",
            "canvas": build_farm_ledger_desk(),
        },
        {
            "id": "fm-in-herb-drying-beam",
            "name": "허브·마늘 건조 들보 걸이",
            "type": "wall_mounted",
            "w": 4,
            "h": 2,
            "hang": True,
            "tags": ["farm-valley", "indoor", "hanging", "herbs", "lavender", "garlic"],
            "description": "라벤더·로즈마리·마늘·고추 다발이 매달린 건조 들보 걸이",
            "canvas": build_herb_drying_beam(),
        },
        {
            "id": "fm-in-braided-hearth-rug",
            "name": "타원형 컨트리 패브릭 러그",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["farm-valley", "indoor", "rug", "braided", "cozy", "hearth"],
            "description": "타원형으로 엮은 따뜻한 다색 컨트리 패브릭 러그",
            "canvas": build_braided_hearth_rug(),
        },
        {
            "id": "fm-in-barn-stall-partition",
            "name": "외양간 건초 목재 칸막이 우리",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["farm-valley", "indoor", "barn", "stall", "hay", "partition"],
            "description": "황금 건초가 깔린 외양간 소/양 목재 칸막이 우리",
            "canvas": build_barn_stall_partition(),
        },
        {
            "id": "fm-in-rocking-chair-yarn",
            "name": "털실 바구니 원목 흔들의자",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": ["farm-valley", "indoor", "chair", "rocking-chair", "yarn", "knitting"],
            "description": "뜨개질 털실 바구니가 옆에 놓인 원목 흔들의자",
            "canvas": build_rocking_chair_yarn(),
        },
    ]

    verify_and_publish("w13", "farm-valley", items)
    render_preview_3x(items, Path("/tmp/preview_w13.png"))


if __name__ == "__main__":
    main()
