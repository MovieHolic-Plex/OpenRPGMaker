#!/usr/bin/env python3
"""Category 01 (`cat01_village_homes` — 서민 민가·오두막 10종) Builder.

Authors 10 signature `c01_*` residential cottage 16px modular parts (firewood stack,
stone wildflower bed, laundry clothesline, mailbox porch bench, smoking brick cottage
chimney, lace-curtain casement window, round attic window, rainwater downspout barrel,
harvest wreath, and narrow 5w golden-thatch vertical gable) strictly locked to
`beodeul-city.json` (pv=0, av=0, #000000=0px), and compiles 10 genuinely distinct
2-layer RPG Maker village homes (`cat: "town"`, `interior: ["house"]`).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = BGEN_ROOT / "catalog100" / "cat01_village_homes"
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# =============================================================================
# Locked Beodeul 91-Color Palette Swatches (NO #000000, binary alpha only)
# =============================================================================
CAV0 = pal_color("#130d06")
CAV1 = pal_color("#1e150a")
SHD = pal_color("#22150c")

# Wood / Golden Straw / Terracotta Ramps
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#ba7033")
W8 = pal_color("#c69250")
GLD0 = pal_color("#fbc10d")
GLD1 = pal_color("#f0df97")

# Brick & Red Blooms
BRK0 = pal_color("#502120")
BRK1 = pal_color("#6b2c2b")
BRK2 = pal_color("#7f3433")
BRK3 = pal_color("#923b3a")
RED_HI = pal_color("#a40100")
TER0 = pal_color("#9b5d2b")
TER1 = pal_color("#c87937")

# Stone / Mortar / Smoke Grey Ramp
S0 = pal_color("#262729")
S1 = pal_color("#37383c")
S2 = pal_color("#4b4b52")
S3 = pal_color("#595b58")
S4 = pal_color("#777579")
S5 = pal_color("#929391")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c5c7c4")
S8 = pal_color("#dee0dd")

# Cream Plaster / Lace / Linen Ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#bcaaa0")
P4 = pal_color("#c8b5a8")
P5 = pal_color("#e5d4c3")
P6 = pal_color("#ebd5c5")
P7 = pal_color("#f4ddcc")

# Foliage / Moss / Herb Ramp
F0 = pal_color("#3f723e")
F1 = pal_color("#618c3b")
F2 = pal_color("#7aa34b")
F3 = pal_color("#8bb14e")

# Muted Glass / Rainwater / Lavender Cloth
G0 = pal_color("#071528")
G1 = pal_color("#201e45")
G2 = pal_color("#212d42")
G3 = pal_color("#374243")
G4 = pal_color("#5b6667")
B0 = pal_color("#524cb1")
B1 = pal_color("#cbc6e5")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel buffer."""

    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# =============================================================================
# Part A — Author 10 Signature Category-01 Cottage Parts (`c01_*`)
# =============================================================================


def make_c01_addon_firewood_2x1() -> Image.Image:
    """`2x1` (32x16): Neatly stacked oak firewood log pile under tiny cedar shed eaves."""
    cv = GridCanvas(2, 1)
    # Mini sloped cedar shingle hood (y=2..5, x=2..28) so rain stays off the logs
    cv.hline(3, 27, 2, W2)
    cv.hline(2, 28, 3, W6)
    for x in range(2, 29):
        cv.px(x, 4, W8 if (x % 4 != 0) else W5)
        cv.px(x, 5, W3 if (x % 4 != 0) else W1)
    # Side rack posts (x=3, x=27, y=5..14)
    cv.vline(3, 5, 14, W2)
    cv.vline(4, 6, 14, W4)
    cv.vline(27, 5, 14, W1)
    cv.vline(26, 6, 14, W3)
    # Dark interior recess behind stacked logs
    cv.rect(5, 6, 25, 13, W1)

    # Stacked horizontal logs showing golden heartwood end-grain circles on front!
    # Row 1 (bottom, y=11..13), Row 2 (mid, y=8..10), Row 3 (top, y=6..7)
    def draw_log_end(cx: int, cy: int, bright: bool = True) -> None:
        ring = W8 if bright else W6
        core = GLD1 if bright else W8
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, W4)
        cv.px(cx - 1, cy, ring)
        cv.px(cx + 1, cy, ring)
        cv.px(cx, cy - 1, ring)
        cv.px(cx, cy + 1, W5)
        cv.px(cx, cy, core)

    for lx in (7, 11, 15, 19, 23):
        draw_log_end(lx, 12, bright=(lx % 2 == 1))
    for lx in (9, 13, 17, 21, 24):
        draw_log_end(lx, 9, bright=(lx != 17))
    for lx in (8, 12, 16, 20):
        cv.rect(lx - 1, 6, lx + 1, 7, W5)
        cv.px(lx, 6, GLD1)
        cv.px(lx, 7, W7)

    # Bottom timber sill & 1px 3/4 ground drop shadow (x=3..29, y=14..15)
    cv.hline(3, 27, 14, W2)
    cv.hline(4, 29, 15, SHD)
    cv.vline(28, 6, 15, SHD)
    return cv.to_image()


def make_c01_addon_flowerbed_2x1() -> Image.Image:
    """`2x1` (32x16): Low cottage fieldstone-bordered wildflower bed (y=7..15 so window sills stay clear!)."""
    cv = GridCanvas(2, 1)
    # Lush low foliage cushion hugging the base plinth (x=3..28, y=7..11)
    for y in range(8, 12):
        for x in range(3, 28):
            if y == 8 and (x in (3, 4, 15, 26, 27)):
                continue
            tone = F2 if ((x + y) % 3 == 0) else (F1 if (y < 10) else F0)
            cv.px(x, y, tone)
    # Sun-kissed top leaf tips (y=7..8)
    for hx, hy in ((5, 7), (6, 7), (10, 7), (11, 7), (18, 7), (19, 7), (23, 7), (24, 7), (8, 8), (21, 8)):
        cv.px(hx, hy, F3)

    # Wildflower clusters: scarlet geraniums, golden buttercups, lavender bells (y=8..10)
    for bx, by in ((6, 8), (7, 9), (5, 9), (20, 8), (21, 9), (19, 9)):
        cv.px(bx, by, BRK3)
    cv.px(6, 9, RED_HI)
    cv.px(20, 9, RED_HI)
    for gx, gy in ((11, 8), (12, 9), (10, 9), (24, 9), (25, 10)):
        cv.px(gx, gy, GLD0)
    cv.px(11, 9, GLD1)
    cv.px(24, 8, GLD1)
    for vx, vy in ((15, 8), (16, 9), (14, 10), (8, 10)):
        cv.px(vx, vy, B0)
    cv.px(15, 9, B1)
    cv.px(9, 10, B1)

    # Rich dark garden soil peek (y=11)
    cv.hline(4, 27, 11, W1)

    # Rustic mossy cobble curb stones (y=12..14, x=2..28)
    cv.rect(2, 12, 28, 14, S2)
    stone_spans = [(3, 7), (9, 13), (15, 20), (22, 27)]
    for xa, xb in stone_spans:
        cv.hline(xa, xb, 12, S7)
        cv.hline(xa, xb, 13, S5)
        cv.hline(xa, xb, 14, S4)
        cv.px(xa, 12, S8)
    for mx in (8, 14, 21):
        cv.px(mx, 12, F1)
        cv.px(mx, 13, F0)
    # Crisp ground shadow
    cv.hline(3, 29, 15, SHD)
    cv.vline(29, 12, 15, SHD)
    return cv.to_image()


def make_c01_addon_clothesline_2x2() -> Image.Image:
    """`2x2` (32x32): Rustic wooden T-posts & fluttering cottage laundry line."""
    cv = GridCanvas(2, 2)
    # Left & Right wooden posts (x=3..4 and x=26..27, y=5..28)
    for px0 in (3, 26):
        cv.vline(px0, 5, 28, W5)
        cv.vline(px0 + 1, 5, 28, W2)
        # Top wooden cap & cross-peg
        cv.hline(px0 - 1, px0 + 2, 4, W7)
        cv.hline(px0 - 1, px0 + 2, 5, W3)
        # Base stone wedge & 3/4 east ground shadow
        cv.rect(px0 - 1, 27, px0 + 2, 28, S3)
        cv.px(px0, 27, S6)
        cv.hline(px0, px0 + 3, 29, SHD)

    # Gently sagging hemp clothesline (y=7 at ends, y=8..9 in middle)
    for x in range(5, 26):
        ry = 7 if (x < 8 or x > 22) else (8 if (x < 12 or x > 18) else 9)
        cv.px(x, ry, P3)
        cv.px(x, ry + 1, W2)

    # Garment 1 (x=6..12, y=8..19): Crisp cream linen shirt with sleeves & wooden pegs
    cv.rect(7, 9, 11, 18, P6)
    cv.vline(6, 9, 13, P7)   # left sleeve
    cv.vline(12, 9, 13, P4)  # right sleeve shaded
    cv.hline(7, 11, 9, P7)
    cv.vline(7, 10, 18, P7)
    cv.vline(11, 10, 18, P3)
    cv.hline(7, 11, 18, P2)
    cv.px(9, 9, W2)          # collar v-neck
    cv.px(7, 7, W7)          # wooden clothespin left
    cv.px(11, 8, W7)         # wooden clothespin right

    # Garment 2 (x=14..18, y=9..21): Warm terracotta/ochre cottage vest/towel
    cv.rect(14, 10, 18, 20, TER1)
    cv.vline(14, 10, 20, W8)
    cv.vline(18, 10, 20, TER0)
    cv.hline(14, 18, 19, GLD1)  # woven hem stripe
    cv.hline(14, 18, 20, BRK2)
    cv.px(14, 8, W7)
    cv.px(18, 8, W7)

    # Garment 3 (x=20..24, y=8..17): Periwinkle-blue cottage apron
    cv.rect(20, 9, 24, 16, B1)
    cv.vline(24, 9, 16, B0)
    cv.hline(20, 24, 15, B0)
    cv.hline(20, 24, 16, G2)
    cv.px(20, 8, W7)
    cv.px(24, 7, W7)

    # Subtle cast ground shadow droplets under hanging laundry (y=28)
    cv.hline(7, 11, 28, SHD)
    cv.hline(14, 18, 28, SHD)
    cv.hline(20, 23, 28, SHD)
    return cv.to_image()


def make_c01_addon_mailbox_bench_1x2() -> Image.Image:
    """`1x2` (16x32): Rustic wooden cottage letter post & cozy porch bench."""
    cv = GridCanvas(1, 2)
    # Tall oak mailbox post on left side (x=3..4, y=5..28)
    cv.vline(3, 8, 28, W5)
    cv.vline(4, 8, 28, W2)
    # Miniature pitched-roof cottage mailbox (x=2..7, y=3..9)
    cv.hline(3, 6, 3, BRK3)
    cv.hline(2, 7, 4, RED_HI)
    cv.hline(2, 7, 5, BRK1)
    cv.rect(2, 6, 7, 9, W6)
    cv.vline(7, 6, 9, W2)
    cv.hline(2, 7, 9, W1)
    # Tiny white letter envelope tucked into mail slot!
    cv.hline(3, 5, 7, P7)
    cv.px(6, 7, RED_HI)  # little red mail flag

    # Cozy slatted wooden porch bench beside post (x=5..12, y=18..29)
    # Backrest slats (y=18..22)
    cv.rect(5, 18, 12, 22, W3)
    cv.hline(5, 12, 18, W7)
    cv.hline(5, 12, 20, W6)
    cv.vline(5, 18, 28, W4)
    cv.vline(12, 18, 28, W2)
    # Bench seat planks (y=23..25)
    cv.hline(4, 13, 23, W8)
    cv.hline(4, 13, 24, W6)
    cv.hline(4, 13, 25, W2)
    # Bench legs & stretcher + 1px shadow (y=26..29)
    cv.vline(5, 26, 28, W3)
    cv.vline(12, 26, 28, W1)
    cv.hline(6, 11, 27, W2)
    cv.hline(3, 13, 29, SHD)
    return cv.to_image()


def make_c01_chimney_brick_cottage_1x2() -> Image.Image:
    """`1x2` (16x32): Cozy smoking red-brick cottage chimney (3/4 top-down)."""
    cv = GridCanvas(1, 2)
    # Rising puffs of warm hearth smoke in upper half (y=1..9, x=5..13) — binary alpha!
    for sx, sy, col in (
        (9, 1, P7), (10, 1, S8),
        (8, 2, P7), (9, 2, S8), (10, 2, S7), (11, 2, S6),
        (9, 3, S7), (10, 3, S6),
        (7, 5, P7), (8, 5, S8), (9, 5, S7),
        (6, 6, P7), (7, 6, S8), (8, 6, S6), (9, 6, S5),
        (7, 7, S6), (8, 7, S5),
        (6, 9, S7), (7, 9, S6),
    ):
        cv.px(sx, sy, col)

    # Terracotta clay chimney pot (x=5..9, y=10..12) with warm dark flue (NO #000000!)
    cv.rect(5, 10, 9, 12, TER1)
    cv.vline(9, 10, 12, TER0)
    cv.hline(6, 8, 10, CAV0)
    cv.hline(6, 8, 11, CAV1)

    # Stepped limestone chimney cap (x=3..11, y=13..15)
    cv.hline(3, 11, 13, S8)
    cv.hline(3, 11, 14, S6)
    cv.px(11, 13, S5)
    cv.px(11, 14, S3)
    cv.hline(3, 11, 15, S2)

    # Coursed red/terracotta brick shaft (x=4..10, y=16..27) + East 3/4 side face (x=11)
    cv.rect(4, 16, 10, 27, BRK2)
    cv.vline(4, 16, 27, BRK3)
    cv.vline(10, 16, 27, BRK1)
    cv.vline(11, 16, 27, BRK0)
    # Brick mortar courses & warm terracotta brick variation
    for by in range(17, 27, 3):
        cv.hline(4, 10, by, P2)
        cv.px(11, by, S3)
    for bx, by in ((5, 16), (8, 18), (6, 21), (9, 22), (5, 24), (7, 25)):
        cv.px(bx, by, TER1)
    for bx, by in ((7, 16), (5, 19), (8, 24)):
        cv.px(bx, by, BRK3)

    # Warm mortar/timber roof flashing collar & 3/4 cast shadow onto roof tiles (y=27..29)
    cv.hline(3, 11, 27, P2)
    cv.hline(3, 12, 28, W2)
    cv.hline(4, 13, 29, SHD)
    cv.vline(12, 18, 28, SHD)
    return cv.to_image()


def make_c01_win_curtain_cottage_2w() -> Image.Image:
    """`2x2` (32x32): Warm lace-curtain cottage casement window (y=3..23 so flowerbeds sit cleanly below!)."""
    cv = GridCanvas(2, 2)
    # Heavy carved oak lintel (x=3..28, y=3..5)
    cv.hline(3, 28, 3, W7)
    cv.hline(3, 28, 4, W5)
    cv.hline(3, 28, 5, W1)
    cv.px(3, 3, W8)
    cv.px(28, 4, W2)

    # Outer oak casement jambs (x=4..27, y=6..20)
    cv.rect(4, 6, 27, 20, W3)
    cv.vline(4, 6, 20, W5)
    cv.vline(27, 6, 20, W1)

    # Twin glass panes: left (x=6..14, y=7..19), right (x=17..25, y=7..19), center oak mullion (x=15..16)
    cv.vline(15, 6, 20, W5)
    cv.vline(16, 6, 20, W2)

    for px0 in (6, 17):
        cv.rect(px0, 7, px0 + 8, 9, G1)
        cv.rect(px0, 10, px0 + 8, 19, W7)
        cv.rect(px0 + 2, 11, px0 + 6, 18, GLD0)
        cv.rect(px0 + 3, 14, px0 + 5, 18, GLD1)

        # Parted scalloped cream lace curtains draped from top rod & tied at outer sides!
        cv.hline(px0, px0 + 8, 7, P7)
        cv.hline(px0, px0 + 8, 8, P5)
        cv.vline(px0, 8, 19, P7)
        cv.vline(px0 + 1, 8, 16, P6)
        cv.vline(px0 + 2, 8, 12, P4)
        cv.px(px0 + 1, 14, GLD0)
        cv.vline(px0 + 8, 8, 19, P5)
        cv.vline(px0 + 7, 8, 16, P6)
        cv.vline(px0 + 6, 8, 12, P4)
        cv.px(px0 + 7, 14, GLD0)
        cv.hline(px0, px0 + 8, 13, W2)

    # Projecting stone/oak sill + tiny terracotta flowerpots + 1px wall shadow (y=21..23)
    cv.hline(3, 28, 21, P6)
    cv.hline(3, 28, 22, P2)
    for fx in (9, 21):
        cv.rect(fx, 19, fx + 2, 20, TER1)
        cv.px(fx + 1, 18, F2)
        cv.px(fx, 18, RED_HI)

    cv.vline(28, 6, 22, SHD)
    cv.hline(4, 28, 23, SHD)
    return cv.to_image()


def make_c01_win_round_attic_1w() -> Image.Image:
    """`1x2` (16x32): Small round attic dormer/gable oculus window (transparent edges!)."""
    cv = GridCanvas(1, 2)
    cx, cy = 7.5, 14.5
    for y in range(7, 23):
        for x in range(2, 14):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= 30.5:
                if d2 >= 18.0:
                    # Carved oak & limestone circular frame
                    col = P6 if (dx + dy < 0) else (W5 if (dy < 2) else W2)
                    cv.px(x, y, col)
                else:
                    # Warm glowing attic lantern interior
                    if d2 <= 5.5:
                        cv.px(x, y, GLD1)
                    elif d2 <= 11.5:
                        cv.px(x, y, GLD0)
                    else:
                        cv.px(x, y, W7)

    # Crisp cross-mullion bars inside the round glass
    cv.vline(7, 10, 19, W2)
    cv.hline(3, 12, 14, W2)
    cv.px(8, 15, GLD1)

    # Keystone at top (y=7..8) & sill corbel at bottom (y=22) + 1px 3/4 drop shadow
    cv.hline(7, 8, 7, P7)
    cv.hline(6, 9, 22, P3)
    cv.hline(6, 10, 23, SHD)
    for sy in range(11, 21):
        for sx in range(13, 15):
            if cv.buf[sy, sx, 3] == 0 and cv.buf[sy, sx - 1, 3] == 255:
                cv.px(sx, sy, SHD)
    return cv.to_image()


def make_c01_addon_water_barrel_1x2() -> Image.Image:
    """`1x2` (16x32): Cottage iron rainwater downspout pipe & open-top coopered oak barrel."""
    cv = GridCanvas(1, 2)
    # Iron downspout pipe descending along wall (x=6..8, y=2..16)
    cv.vline(6, 2, 16, S6)
    cv.vline(7, 2, 16, S3)
    cv.vline(8, 2, 16, S1)
    # Iron wall brackets (y=5, y=12) + curved spout mouth (y=16..17)
    cv.hline(5, 9, 5, S2)
    cv.px(6, 5, S7)
    cv.hline(5, 9, 12, S2)
    cv.px(6, 12, S7)
    cv.hline(6, 9, 17, S2)
    cv.px(8, 18, B1)  # glistening water droplet!

    # 3/4 Top-down coopered oak rainwater barrel (x=3..12, y=17..29)
    # Elliptical open rim & shimmering slate-blue water surface (y=17..20)
    cv.hline(4, 11, 17, W7)
    cv.hline(3, 12, 18, W6)
    cv.hline(4, 11, 18, G2)
    cv.hline(4, 11, 19, B0)
    cv.hline(6, 9, 18, B1)   # water highlight
    cv.hline(3, 12, 20, W8)  # front wooden rim highlight

    # Vertical oak barrel staves (y=21..28, x=3..12)
    for y in range(21, 29):
        for x in range(3, 13):
            if y == 28 and x in (3, 12):
                continue
            if x in (3, 4):
                col = W6
            elif x in (5, 6, 7):
                col = W7 if (x != 6) else W8
            elif x in (8, 9):
                col = W5
            else:
                col = W3 if x == 10 else W2
            cv.px(x, y, col)
    # Stave seams
    cv.vline(6, 21, 28, W4)
    cv.vline(9, 21, 28, W2)
    # Two riveted dark-iron barrel hoops (y=22 and y=26)
    for hy in (22, 26):
        cv.hline(3, 12, hy, S2)
        cv.hline(5, 8, hy, S5)
        cv.px(11, hy, S0)

    # 1px ground & east cast shadow
    cv.hline(4, 13, 29, SHD)
    cv.vline(13, 20, 29, SHD)
    return cv.to_image()


def make_c01_sign_home_wreath_1x1() -> Image.Image:
    """`1x1` (16x16): Welcoming cottage herb, evergreen & berry door wreath."""
    cv = GridCanvas(1, 1)
    cx, cy = 7.5, 7.5
    for y in range(2, 14):
        for x in range(2, 14):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if 4.2 <= d2 <= 21.0:
                col = F3 if (dx + dy < -1.5) else (F2 if (dy < 1.5) else (F1 if dx < 2 else F0))
                cv.px(x, y, col)

    # Scarlet holly berries around the wreath
    for bx, by in ((5, 5), (10, 5), (4, 8), (11, 8), (6, 11), (9, 11)):
        cv.px(bx, by, RED_HI)

    # Warm golden wheat ribbon bow at top-center (x=6..9, y=2..4)
    cv.px(6, 3, GLD0)
    cv.px(9, 3, GLD0)
    cv.hline(7, 8, 3, GLD1)
    cv.px(6, 4, W7)
    cv.px(9, 4, W7)

    # 1px bottom-right wall shadow
    for y in range(4, 14):
        for x in range(4, 14):
            if cv.buf[y, x, 3] == 0 and (cv.buf[y - 1, x, 3] == 255 or cv.buf[y, x - 1, 3] == 255):
                if x >= 7 or y >= 10:
                    cv.px(x, y, SHD)
    return cv.to_image()


def make_c01_gable_thatch_5w() -> Image.Image:
    """`5x4` (80x64): Narrow 5w steep 3/4 front-facing golden-straw thatch gable.

    True 3/4 pitched silhouette: upper-left & upper-right sky/grass triangles stay
    transparent while the receding golden-straw roof slopes outward from the north
    ridge (`y=2`) to full eave width (`y=30`), crowned by front overhanging thatch
    bargeboards (`y=16..52`) and warm timber-framed plaster tympanum (`x=2..77`).
    """
    cv = GridCanvas(5, 4)
    mid_x = 39.5  # exact center of 80px width!

    # 1. True 3/4 Receding North-to-South Golden Straw Roof Slope (y=2..50)
    # North ridge apex spans x=36..43 at y=2, flaring diagonally to x=0..79 at y=30!
    for y in range(2, 51):
        roof_half = min(39.5, 3.5 + (y - 2) * (36.0 / 28.0))
        xa = max(0, int(round(mid_x - roof_half)))
        xb = min(79, int(round(mid_x + roof_half)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            straw_mod = (x * 3 + y * 5) % 7
            tier_row = ((y + int(dist // 6)) % 7 == 0)
            if dist <= 1.5:
                # Woven straw ridge spine running north-to-south!
                col = GLD1 if (y % 2 == 0) else W8
            elif tier_row:
                col = W4 if is_left else W2
            elif is_left:
                col = GLD1 if straw_mod == 0 else (GLD0 if straw_mod == 1 else (W8 if straw_mod < 5 else W7))
            else:
                col = W8 if straw_mod == 0 else (W6 if straw_mod < 4 else (W5 if straw_mod < 6 else W3))
            cv.px(x, y, col)
        # Crisp dark straw outline on outer diagonal eaves
        cv.px(xa, y, W2)
        cv.px(xb, y, W1)
        if xa + 1 < xb:
            cv.px(xa + 1, y, GLD1 if y < 32 else W8)
            cv.px(xb - 1, y, W5)

    # 2. Steep Front-Facing Triangular Gable Tympanum & Overhanging Thatch Bargeboards (y=16..63)
    for y in range(16, 64):
        half_span = min(39.5, 2.0 + (y - 16) * (37.5 / 35.0))
        lx = int(round(mid_x - half_span))
        rx = int(round(mid_x + half_span))

        barge_w = 6 if y < 52 else 4
        for x in range(max(0, lx), min(80, rx + 1)):
            d_edge = min(x - lx, rx - x)
            if y <= 52 and d_edge < barge_w:
                if d_edge == 0:
                    cv.px(x, y, W1)
                elif d_edge in (1, 2):
                    cv.px(x, y, GLD1 if (x < mid_x and d_edge == 1) else W8)
                elif d_edge == 3:
                    cv.px(x, y, W6 if x < mid_x else W5)
                elif d_edge == 4:
                    cv.px(x, y, W3)
                else:
                    cv.px(x, y, SHD)
            else:
                if x < 2 or x > 77:
                    continue
                if x in (2, 77):
                    cv.px(x, y, W1)
                elif x in (3, 4):
                    cv.px(x, y, W4 if x == 3 else W2)
                elif x in (75, 76):
                    cv.px(x, y, W3 if x == 75 else W2)
                else:
                    if y in (30, 31):
                        cv.px(x, y, W4 if y == 30 else W2)
                    elif y == 32:
                        cv.px(x, y, P3)
                    elif y in (62, 63):
                        cv.px(x, y, W5 if y == 62 else W2)
                    elif x in (22, 23, 56, 57) and y >= 32:
                        cv.px(x, y, W4 if x in (22, 56) else W2)
                    elif x in (39, 40) and y < 30:
                        cv.px(x, y, W4 if x == 39 else W2)
                    else:
                        grain = (x * 7 + y * 11) % 13
                        col = P7 if grain < 4 else (P6 if grain < 9 else P5)
                        if y < 25:
                            col = P4
                        cv.px(x, y, col)

    # Carved wooden finial peg at front gable apex (x=39..40, y=13..17)
    cv.rect(39, 13, 40, 17, W6)
    cv.px(39, 13, GLD1)
    cv.px(40, 14, W2)
    return cv.to_image()


def _terracotta_shingle_px(x: int, y: int, *, is_left: bool) -> tuple[int, int, int, int]:
    """Authentic Beodeul scalloped terracotta roof tile texture matching `dw_roof_mid_a`."""
    row_idx = y // 4
    ry = y % 4
    tx = (x + (row_idx % 2) * 3) % 6
    if ry == 0:
        # Scalloped bottom overlap shadow line
        return BRK1 if (is_left and tx in (1, 2, 3, 4)) else BRK0
    if ry == 1:
        if tx in (0, 5):
            return BRK2 if is_left else BRK1
        return W8 if (is_left and tx in (2, 3)) else (TER1 if is_left else BRK3)
    if ry == 2:
        if tx == 0:
            return BRK1 if is_left else BRK0
        return TER1 if (is_left and tx in (1, 2, 3)) else (W7 if is_left else BRK2)
    # ry == 3
    if tx in (0, 5):
        return BRK1 if is_left else BRK0
    return TER0 if is_left else BRK1


def make_c01_gable_timber_terra_7w() -> Image.Image:
    """`7x3` (112x48): Steep 3/4 terracotta gable roof with rich half-timbered tympanum."""
    cv = GridCanvas(7, 3)
    mid_x = 55.5

    # 1. Receding 3/4 Scalloped Terracotta Shingle Roof Slopes (y=1..36)
    for y in range(1, 37):
        roof_half = min(55.5, 3.5 + (y - 1) * (52.0 / 21.0))
        xa = max(0, int(round(mid_x - roof_half)))
        xb = min(111, int(round(mid_x + roof_half)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            if dist <= 1.5:
                col = GLD1 if (y % 4 == 1) else (W8 if (y % 2 == 0) else TER1)
            else:
                col = _terracotta_shingle_px(x, y, is_left=is_left)
            cv.px(x, y, col)
        cv.px(xa, y, W1)
        cv.px(xb, y, W0)
        if xa + 1 < xb:
            cv.px(xa + 1, y, W8 if y < 24 else TER1)
            cv.px(xb - 1, y, BRK0)

    # 2. Front Overhanging Bargeboards + Rich Half-Timbered Gable Tympanum (y=11..47)
    for y in range(11, 48):
        half_span = min(55.5, 2.0 + (y - 11) * (53.5 / 26.0))
        lx = max(0, int(round(mid_x - half_span)))
        rx = min(111, int(round(mid_x + half_span)))
        barge_w = 5 if y <= 38 else 3
        for x in range(lx, rx + 1):
            d_edge = min(x - lx, rx - x)
            if y <= 39 and d_edge < barge_w:
                if d_edge == 0:
                    cv.px(x, y, W1)
                elif d_edge == 1:
                    cv.px(x, y, W8 if x < mid_x else W6)
                elif d_edge == 2:
                    cv.px(x, y, W5 if x < mid_x else W4)
                elif d_edge == 3:
                    cv.px(x, y, W2)
                else:
                    cv.px(x, y, SHD)
            else:
                if x < 2 or x > 109:
                    continue
                if x in (2, 109):
                    cv.px(x, y, W1)
                elif x in (3, 4):
                    cv.px(x, y, W5 if x == 3 else W3)
                elif x in (107, 108):
                    cv.px(x, y, W4 if x == 107 else W2)
                elif y in (26, 27):
                    cv.px(x, y, W5 if y == 26 else W2)
                elif y == 28:
                    cv.px(x, y, P2)
                elif y in (45, 46, 47):
                    cv.px(x, y, W6 if y == 45 else (W4 if y == 46 else W1))
                elif x in (16, 17, 32, 33, 47, 48, 63, 64, 78, 79, 94, 95):
                    is_hi = x in (16, 32, 47, 63, 78, 94)
                    cv.px(x, y, W5 if is_hi else W2)
                elif x in (55, 56) and y < 26:
                    cv.px(x, y, W5 if x == 55 else W2)
                else:
                    brace = False
                    if 18 <= x <= 31 and 29 <= y <= 44 and abs((x - 18) - (44 - y)) <= 1:
                        brace = True
                    elif 80 <= x <= 93 and 29 <= y <= 44 and abs((x - 80) - (y - 29)) <= 1:
                        brace = True
                    elif 5 <= x <= 15 and 34 <= y <= 44 and abs((x - 5) - (44 - y)) <= 1:
                        brace = True
                    elif 96 <= x <= 106 and 34 <= y <= 44 and abs((x - 96) - (y - 34)) <= 1:
                        brace = True
                    elif 34 <= x <= 46 and 29 <= y <= 44 and abs((x - 34) - (y - 29)) <= 1:
                        brace = True
                    elif 65 <= x <= 77 and 29 <= y <= 44 and abs((x - 65) - (44 - y)) <= 1:
                        brace = True
                    if brace:
                        cv.px(x, y, W4)
                    else:
                        grain = (x * 7 + y * 11) % 11
                        col = P7 if grain < 3 else (P6 if grain < 7 else P5)
                        if y < 20:
                            col = P4
                        cv.px(x, y, col)

    cv.rect(55, 8, 56, 12, W6)
    cv.px(55, 8, GLD1)
    cv.px(56, 9, W2)
    return cv.to_image()


def make_c01_vestibule_gable_3d_4w() -> Image.Image:
    """`4x2` (64x32): Forward-projecting 3/4 terracotta gabled vestibule roof (`x=1..4, y=5..6`)."""
    cv = GridCanvas(4, 2)
    mid_x = 31.5

    # 1. 3/4 Receding North-to-South Scalloped Terracotta Vestibule Roof Plane (y=1..28)
    for y in range(1, 28):
        half_w = min(30.5, 1.5 + (y - 1) * (29.0 / 16.0))
        xa = max(1, int(round(mid_x - half_w)))
        xb = min(62, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            if dist <= 1.0:
                col = GLD1 if (y % 3 == 1) else TER1
            else:
                col = _terracotta_shingle_px(x, y, is_left=is_left)
            cv.px(x, y, col)
        if y <= 17:
            cv.px(xa, y, S6 if xa < mid_x else S4)
            cv.px(xb, y, S3)
        else:
            cv.px(xa, y, W1)
            cv.px(xb, y, W0)

    # 2. Front Overhanging Oak Bargeboards & Half-Timbered Mini-Tympanum (y=11..31)
    for y in range(11, 32):
        if y <= 27:
            half_span = min(31.5, 1.5 + (y - 11) * (30.0 / 16.0))
            lx = max(0, int(round(mid_x - half_span)))
            rx = min(63, int(round(mid_x + half_span)))
            for x in range(lx, rx + 1):
                d_edge = min(x - lx, rx - x)
                if d_edge == 0:
                    cv.px(x, y, W1)
                elif d_edge == 1:
                    cv.px(x, y, W8 if x < mid_x else W6)
                elif d_edge == 2:
                    cv.px(x, y, W4 if x < mid_x else W3)
                elif d_edge == 3:
                    cv.px(x, y, SHD)
                elif 2 <= x <= 61:
                    if x in (2, 61):
                        cv.px(x, y, W1)
                    elif x in (3, 60):
                        cv.px(x, y, W4)
                    elif x in (31, 32):
                        cv.px(x, y, W5 if x == 31 else W2)
                    elif x in (18, 19, 44, 45) and y >= 19:
                        cv.px(x, y, W4 if x in (18, 44) else W2)
                    else:
                        cv.px(x, y, P6 if ((x + y) % 3 != 0) else P5)
        else:
            for x in range(2, 64):
                if x >= 62:
                    # 2px east shadow seamlessly bridging to col 5 AO shadow!
                    cv.px(x, y, CAV1 if x == 62 else SHD)
                elif x in (2, 61):
                    cv.px(x, y, W1)
                elif y == 28:
                    cv.px(x, y, W7)
                elif y == 29:
                    cv.px(x, y, W5 if (x % 8 != 0) else W2)
                elif y == 30:
                    cv.px(x, y, W3)
                else:
                    cv.px(x, y, SHD)

    cv.rect(29, 20, 34, 24, W3)
    cv.rect(30, 21, 33, 23, GLD0)
    cv.hline(31, 32, 21, GLD1)
    return cv.to_image()


def make_c01_ao_vestibule_r_2x2() -> Image.Image:
    """`2x2` (32x32): Airtight 3/4 east return shadow at `(x=4..5, y=6..7)` strictly below vestibule eave!

    Covers the 2px gap (`x=14..15` of col 4 on row 7) AND casts a crisp 3px east shadow onto
    `x=0..2` of col 5 strictly from `y=11..31` (under the vestibule right eave, never above it!).
    """
    cv = GridCanvas(2, 2)
    # Col 4 (`x=0..15`), Row 7 (`y=16..31`): fill `x=14..15` right beside `tc_wall_stone1f_r` (`x=0..13`)
    for y in range(16, 32):
        cv.px(14, y, CAV1)
        cv.px(15, y, CAV1)
    # Col 5 (`x=16..31`), starting strictly under the vestibule eave (`y=11..31`)
    for y in range(11, 32):
        cv.px(16, y, CAV1)
        cv.px(17, y, SHD)
        if y >= 15:
            cv.px(18, y, SHD)
    return cv.to_image()


def make_c01_dormer_timber_3w() -> Image.Image:
    """`3x2` (48x32): Eave-breaking 3/4 scalloped terracotta gable dormer with half-timbered face."""
    cv = GridCanvas(3, 2)
    mid_x = 23.5

    # 1. Receding 3/4 Scalloped Terracotta Dormer Roof Slopes (y=2..25)
    for y in range(2, 25):
        half_w = min(23.5, 1.5 + (y - 2) * (22.0 / 15.0))
        xa = max(0, int(round(mid_x - half_w)))
        xb = min(47, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            if dist <= 1.0:
                col = GLD1 if (y % 3 == 1) else TER1
            else:
                col = _terracotta_shingle_px(x, y, is_left=is_left)
            cv.px(x, y, col)
        cv.px(xa, y, W1)
        cv.px(xb, y, W0)

    # 2. Overhanging Oak Bargeboards & Half-Timbered Dormer Wall (y=9..31)
    for y in range(9, 32):
        half_span = min(23.5, 1.5 + (y - 9) * (22.0 / 15.0))
        lx = max(0, int(round(mid_x - half_span)))
        rx = min(47, int(round(mid_x + half_span)))
        for x in range(lx, rx + 1):
            d_edge = min(x - lx, rx - x)
            if y <= 25 and d_edge < 4:
                if d_edge == 0:
                    cv.px(x, y, W1)
                elif d_edge == 1:
                    cv.px(x, y, W8 if x < mid_x else W6)
                elif d_edge == 2:
                    cv.px(x, y, W4)
                else:
                    cv.px(x, y, SHD)
            else:
                if x < 2 or x > 45:
                    continue
                if x in (2, 45):
                    cv.px(x, y, W1)
                elif x in (3, 44):
                    cv.px(x, y, W5 if x == 3 else W3)
                elif x in (14, 15, 32, 33):
                    cv.px(x, y, W5 if x in (14, 32) else W2)
                elif y in (17, 18):
                    cv.px(x, y, W5 if y == 17 else W2)
                elif 4 <= x <= 13 and y >= 22 and abs((x - 4) - (31 - y)) <= 1:
                    cv.px(x, y, W4)
                elif 34 <= x <= 43 and y >= 22 and abs((x - 34) - (y - 22)) <= 1:
                    cv.px(x, y, W4)
                else:
                    grain = (x * 5 + y * 9) % 9
                    cv.px(x, y, P7 if grain < 3 else (P6 if grain < 6 else P5))
    return cv.to_image()


def make_c01_frieze_dormer_3w() -> Image.Image:
    """`3x1` (48x16): Half-timbered dormer base frieze matching `c01_dormer_timber_3w` studs (`x=2..45`)."""
    cv = GridCanvas(3, 1)
    for y in range(16):
        for x in range(48):
            if y in (0, 1) and (x < 2 or x > 45):
                cv.px(x, y, SHD if y == 0 else W2)
            elif y in (13, 14, 15):
                cv.px(x, y, W6 if y == 13 else (W4 if y == 14 else W1))
            elif x in (2, 45):
                cv.px(x, y, W2)
            elif x in (3, 44):
                cv.px(x, y, W5 if x == 3 else W3)
            elif x in (14, 15, 32, 33):
                cv.px(x, y, W5 if x in (14, 32) else W2)
            elif 4 <= x <= 13 and 2 <= y <= 12 and abs((x - 4) - (y - 2)) <= 1:
                cv.px(x, y, W4)
            elif 34 <= x <= 43 and 2 <= y <= 12 and abs((x - 34) - (12 - y)) <= 1:
                cv.px(x, y, W4)
            else:
                grain = (x * 7 + y * 5) % 9
                cv.px(x, y, P6 if grain < 5 else P5)
    return cv.to_image()


def _paint_longhouse_frieze_tile(xa: int, xb: int, *, under_eave: bool = True) -> Image.Image:
    """`1x1` (16x16): Half-timbered eave frieze aligned strictly to `ci_wall_plaster1f` margins."""
    cv = GridCanvas(1, 1)
    for y in range(16):
        for x in range(xa, xb + 1):
            if (xa == 2 and x == 2) or (xb == 13 and x == 13):
                cv.px(x, y, W1)
                continue
            if under_eave and y in (0, 1):
                cv.px(x, y, SHD if y == 0 else W2)
            elif under_eave and y == 2:
                cv.px(x, y, P2)
            elif y in (13, 14, 15):
                cv.px(x, y, W6 if y == 13 else (W4 if y == 14 else W1))
            elif x in (xa + 1, xa + 2) and xa == 2:
                cv.px(x, y, W5 if x == xa + 1 else W3)
            elif x in (xb - 2, xb - 1) and xb == 13:
                cv.px(x, y, W4 if x == xb - 2 else W2)
            elif x in (0, 15):
                cv.px(x, y, W5 if x == 0 else W2)
            elif x in (7, 8):
                cv.px(x, y, W4 if x == 7 else W2)
            else:
                grain = (x * 7 + y * 5) % 9
                cv.px(x, y, P6 if grain < 5 else P5)
    return cv.to_image()


def author_all_c01_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c01_addon_firewood_2x1", make_c01_addon_firewood_2x1(), True),
        ("c01_addon_flowerbed_2x1", make_c01_addon_flowerbed_2x1(), True),
        ("c01_addon_clothesline_2x2", make_c01_addon_clothesline_2x2(), True),
        ("c01_addon_mailbox_bench_1x2", make_c01_addon_mailbox_bench_1x2(), True),
        ("c01_chimney_brick_cottage_1x2", make_c01_chimney_brick_cottage_1x2(), True),
        ("c01_win_curtain_cottage_2w", make_c01_win_curtain_cottage_2w(), True),
        ("c01_win_round_attic_1w", make_c01_win_round_attic_1w(), True),
        ("c01_addon_water_barrel_1x2", make_c01_addon_water_barrel_1x2(), True),
        ("c01_sign_home_wreath_1x1", make_c01_sign_home_wreath_1x1(), True),
        ("c01_gable_thatch_5w", make_c01_gable_thatch_5w(), True),
        ("c01_gable_timber_terra_7w", make_c01_gable_timber_terra_7w(), True),
        ("c01_vestibule_gable_3d_4w", make_c01_vestibule_gable_3d_4w(), True),
        ("c01_ao_vestibule_r_2x2", make_c01_ao_vestibule_r_2x2(), False),
        ("c01_dormer_timber_3w", make_c01_dormer_timber_3w(), True),
        ("c01_frieze_dormer_3w", make_c01_frieze_dormer_3w(), True),
        ("c01_frieze_longhouse_l", _paint_longhouse_frieze_tile(2, 15, under_eave=True), True),
        ("c01_frieze_longhouse_m", _paint_longhouse_frieze_tile(0, 15, under_eave=True), True),
        ("c01_frieze_longhouse_r", _paint_longhouse_frieze_tile(0, 13, under_eave=True), True),
    ]
    structural_prefixes = ("c01_gable_", "c01_vestibule_", "c01_dormer_", "c01_frieze_")
    saved: list[Path] = []
    for name, im, chk_dark in specs:
        out_p = PARTS_DIR / f"{name}.png"
        save_verified_part(im, out_p, check_dark0=chk_dark)
        # Ensure all overlay-intended parts have ZERO 100%-opaque 16x16 cells so lower wall/roof stays intact!
        if not name.startswith(structural_prefixes):
            arr = np.asarray(im)
            for ty in range(im.height // 16):
                for tx in range(im.width // 16):
                    sub = arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                    assert not bool((sub == 255).all()), f"{name} cell ({tx},{ty}) is 100% opaque; must have transparent margin!"
        saved.append(out_p)
    return saved


# =============================================================================
# Part B — Assemble 10 Distinct Village Home Types (`cat: "town"`, `interior: ["house"]`)
# =============================================================================


def single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def build_10_village_homes() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 01. c01_thatch_cottage_1f — 초가 1층 오두막 (7x5, small, area=35)
    # Cozy 1F horizontal golden-thatch cottage with brick chimney, lace-curtain window,
    # stone wildflower bed, stacked oak firewood, and welcoming wreath!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_thatch_cottage_1f",
        "name": "초가 1층 오두막",
        "enName": "Golden Thatch 1F Cottage",
        "description": "따뜻한 황금빛 초가지붕과 장작더미, 야생화 화단이 어우러진 아담한 서민 1층 오두막. 농촌·변방 마을의 기본 민가로 배치하기 좋다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "오두막", "집", "초가", "초가집", "1층집", "농가", "장작", "화단",
            "cottage", "thatch", "house", "home", "village", "residential", "hut", "1f",
        ],
        "width": 7,
        "height": 5,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 7,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA"],
                "right": "tg_roof_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 3},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c01_win_curtain_cottage_2w", "x": 2, "y": 3},
            {"part": "c01_addon_flowerbed_2x1", "x": 2, "y": 4},
            {"part": "c01_addon_firewood_2x1", "x": 5, "y": 4},
        ],
        "doorEvents": [single_oak_door(1, 3)],
    })

    # -------------------------------------------------------------------------
    # 02. c01_thatch_ext_stair_2f — 외벽계단 초가 2층 민가 (8x8, medium, area=64)
    # Featured GIF index = 1! Thatch 2F home with left exterior wooden stairs & loft door,
    # thatch dormer, overhanging wood entry hood, lace-curtain 2F window & arched door!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_thatch_ext_stair_2f",
        "name": "외벽계단 초가 2층 민가",
        "enName": "Exterior-Stair Thatch 2F Home",
        "description": "좌측 외벽 나무 계단으로 2층 다락방에 오르는 2층 황금 초가 민가. 처마 현관 캐노피와 다락 도머창이 살아 있는 복층 주택이다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "초가", "2층집", "외벽계단", "다락방", "집", "오두막", "주택",
            "thatch", "stairs", "2f", "loft", "cottage", "house", "village", "residential",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 2, "y": 0, "w": 6,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB"],
                "right": "tg_roof_r",
            },
            {"part": "tg_dormer_thatch_2w", "x": 4, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 6, "y": 0},
            {
                "macro": "wall_span",
                "x": 2, "y": 3, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_casement_lit_1w", "x": 3, "y": 3},
            {"part": "c01_win_curtain_cottage_2w", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 2, "y": 5, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 2, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "tg_ext_stair_left_3x5", "x": 0, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 3, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "tg_entry_hood_4x3", "x": 4, "y": 5},
        ],
        "doorEvents": [arch_iron_door(5, 6)],
    })

    # -------------------------------------------------------------------------
    # 03. c01_narrow_thatch_gable — 세로 좁은 초가 민가 (5x7, small, area=35)
    # Tall narrow 5w vertical front-gable golden thatch cottage with round attic window,
    # shuttered window, mailbox porch bench, and rainwater barrel!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_narrow_thatch_gable",
        "name": "세로 좁은 초가 민가",
        "enName": "Narrow Vertical-Gable Thatch House",
        "description": "좁은 골목이나 다닥다닥 붙은 마을 필지에 쏙 들어가는 5타일 폭 세로 앞박공 초가 민가. 원형 다락창과 우편함 벤치가 정겹다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "초가", "좁은집", "세로박공", "박공집", "골목집", "오두막", "집",
            "narrow", "gable", "thatch", "cottage", "house", "alley", "small", "residential",
        ],
        "width": 5,
        "height": 7,
        "stamps": [
            {"part": "c01_gable_thatch_5w", "x": 0, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            {"part": "c01_win_round_attic_1w", "x": 2, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c01_addon_mailbox_bench_1x2", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "tg_win_cottage_shutter_2w", "x": 2, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 4, "y": 5},
        ],
        "doorEvents": [single_oak_door(1, 5)],
    })

    # -------------------------------------------------------------------------
    # 04. c01_lshape_farmhouse — L자 회반죽 농가 (10x9, 2 doors -> area=45 -> medium!)
    # L-shaped warm cream-plaster farmhouse with steep 6w front gable + recessed 4w
    # right wing & sunny courtyard nook featuring fluttering laundry clothesline!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_lshape_farmhouse",
        "name": "L자 회반죽 농가",
        "enName": "L-Shaped Plaster Farmhouse",
        "description": "앞박공 본채와 우측 단층 날개채가 ㄱ자 마당을 품은 회반죽 농가. 마당 구석 빨랫줄과 본채·부엌 두 개의 출입구를 갖춘 넉넉한 살림집이다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "농가", "회반죽", "L자집", "별채", "빨랫줄", "마당집", "집", "주택",
            "farmhouse", "l-shape", "plaster", "courtyard", "clothesline", "house", "residential",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed 4w Right Wing (`x=6..9, y=2..7`) creating front-right courtyard nook at `y=7..8`
            {"part": "lf_annex_roof_join_l", "x": 6, "y": 2},
            {"part": "lf_roof_shingle_r", "x": 8, "y": 2},
            {"part": "lf_wall_frieze_mA", "x": 6, "y": 5},
            {"part": "lf_wall_frieze_mB", "x": 7, "y": 5},
            {"part": "lf_wall_frieze_mA", "x": 8, "y": 5},
            {"part": "lf_wall_frieze_r", "x": 9, "y": 5},
            {"part": "lf_wall_plaster1f_mA", "x": 6, "y": 6},
            {"part": "lf_wall_plaster1f_mB", "x": 7, "y": 6},
            {"part": "lf_wall_plaster1f_mA", "x": 8, "y": 6},
            {"part": "lf_wall_plaster1f_r", "x": 9, "y": 6},
            {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 5},
            # Main 6w Steep Front-Gable Block (`x=0..5, y=0..8`)
            {"part": "lf_gable_ridge_6w", "x": 0, "y": 0},
            {"part": "lf_chimney_stone_2x2", "x": 1, "y": 0},
            {"part": "lf_gable_tympanum_6w", "x": 0, "y": 3},
            {"part": "lf_gable_junc_r_1x1", "x": 5, "y": 5},
            {"part": "lf_win_attic_oculus_2w", "x": 2, "y": 3},
            {"part": "lf_wall_frieze_l", "x": 0, "y": 6},
            {"part": "lf_wall_frieze_mA", "x": 1, "y": 6},
            {"part": "lf_wall_frieze_mB", "x": 2, "y": 6},
            {"part": "lf_wall_frieze_mA", "x": 3, "y": 6},
            {"part": "lf_wall_frieze_mB", "x": 4, "y": 6},
            {"part": "lf_wall_junc_frieze_r", "x": 5, "y": 6},
            {"part": "lf_wall_plaster1f_l", "x": 0, "y": 7},
            {"part": "lf_wall_plaster1f_mB", "x": 1, "y": 7},
            {"part": "lf_wall_plaster1f_mA", "x": 2, "y": 7},
            {"part": "lf_wall_plaster1f_mB", "x": 3, "y": 7},
            {"part": "lf_wall_plaster1f_mA", "x": 4, "y": 7},
            {"part": "lf_wall_step_plaster1f_r", "x": 5, "y": 7},
            # Windows, 2 non-overlapping doors, and courtyard laundry line!
            {"part": "lf_win_hood_flower_2w", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "lf_win_hood_flower_2w", "x": 4, "y": 6},
            {"part": "cavity_single_1x2", "x": 7, "y": 6},
            {"part": "lf_win_hood_flower_2w", "x": 8, "y": 5},
            {"part": "c01_addon_clothesline_2x2", "x": 8, "y": 7},
        ],
        "doorEvents": [
            arch_iron_door(2, 7),
            single_oak_door(7, 6),
        ],
    })

    # -------------------------------------------------------------------------
    # 05. c01_leanto_barrel_home — 측면 처마 오크통 민가 (9x6, medium, area=54)
    # Weathered timber & cobblestone cottage with left open 2-post lean-to barrel shed,
    # iron rainwater downspout barrel, stacked firewood, and shuttered cottage window!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_leanto_barrel_home",
        "name": "측면 처마 오크통 민가",
        "enName": "Side Lean-To Barrel Cottage",
        "description": "비바람에 그을린 목조 지붕 옆으로 개방형 오크통 처마 창고와 빗물받이 통을 덧댄 실용적인 작업 겸용 서민 민가.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "오두막", "처마창고", "오크통", "통나무", "목조주택", "집", "어촌민가",
            "leanto", "barrel", "shed", "timber", "cottage", "house", "village", "residential",
        ],
        "width": 9,
        "height": 6,
        "stamps": [
            # Main 7w weathered-timber & cobble body (`x=2..8, y=0..5`), flush join at `x=2`!
            {
                "macro": "ridge_span",
                "x": 2, "y": 0, "w": 7,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "wt_chimney_stone_2x2", "x": 7, "y": 0},
            {"part": "wt_band_m", "x": 2, "y": 3},
            {"part": "wt_band_m", "x": 3, "y": 3},
            {"part": "wt_band_m", "x": 4, "y": 3},
            {"part": "wt_band_m", "x": 5, "y": 3},
            {"part": "wt_band_m", "x": 6, "y": 3},
            {"part": "wt_band_m", "x": 7, "y": 3},
            {"part": "wt_band_r", "x": 8, "y": 3},
            {"part": "wt_wall_cobble1f_mA", "x": 2, "y": 4},
            {"part": "wt_wall_cobble1f_mB", "x": 3, "y": 4},
            {"part": "wt_wall_cobble1f_mA", "x": 4, "y": 4},
            {"part": "wt_wall_cobble1f_mB", "x": 5, "y": 4},
            {"part": "wt_wall_cobble1f_mA", "x": 6, "y": 4},
            {"part": "wt_wall_cobble1f_mB", "x": 7, "y": 4},
            {"part": "wt_wall_cobble1f_r", "x": 8, "y": 4},
            # Left 2w Open Timber-Post Barrel Lean-To Shed (`x=0..1, y=1..5`)
            {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 1},
            {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 4},
            # Facade openings & rustic workyard props (zero overlap!)
            {"part": "addon_lantern_lit", "x": 2, "y": 4},
            {"part": "cavity_single_1x2", "x": 3, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 4, "y": 4},
            {"part": "c01_addon_firewood_2x1", "x": 6, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 8, "y": 4},
        ],
        "doorEvents": [single_oak_door(3, 4)],
    })

    # -------------------------------------------------------------------------
    # 06. c01_veranda_gable_home — 전면 베란다 박공 주택 (6x10, medium, area=60)
    # Steep 6w front-gable plaster house with full-width columned wooden front veranda,
    # attic oculus, mailbox bench on the veranda deck, and arched front door!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_veranda_gable_home",
        "name": "전면 베란다 박공 주택",
        "enName": "Front-Veranda Gable House",
        "description": "가파른 앞박공 지붕 아래 기둥 달린 전면 나무 베란다 포치가 넓게 펼쳐진 아늑한 전원 주택. 포치 벤치와 원형 다락창이 돋보인다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "베란다", "포치", "박공주택", "전원주택", "집", "회반죽", "마루",
            "veranda", "porch", "gable", "house", "cottage", "village", "residential",
        ],
        "width": 6,
        "height": 10,
        "stamps": [
            {"part": "lf_gable_ridge_6w", "x": 0, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 4, "y": 0},
            {"part": "lf_gable_tympanum_6w", "x": 0, "y": 3},
            {"part": "lf_win_attic_oculus_2w", "x": 2, "y": 3},
            {"part": "lf_wall_frieze_l", "x": 0, "y": 6},
            {"part": "lf_wall_frieze_mA", "x": 1, "y": 6},
            {"part": "lf_wall_frieze_mB", "x": 2, "y": 6},
            {"part": "lf_wall_frieze_mA", "x": 3, "y": 6},
            {"part": "lf_wall_frieze_mB", "x": 4, "y": 6},
            {"part": "lf_wall_frieze_r", "x": 5, "y": 6},
            {"part": "lf_wall_plaster1f_l", "x": 0, "y": 7},
            {"part": "lf_wall_plaster1f_mB", "x": 1, "y": 7},
            {"part": "lf_wall_plaster1f_mA", "x": 2, "y": 7},
            {"part": "lf_wall_plaster1f_mB", "x": 3, "y": 7},
            {"part": "lf_wall_plaster1f_mA", "x": 4, "y": 7},
            {"part": "lf_wall_plaster1f_r", "x": 5, "y": 7},
            # Walkable timber veranda deck floor along y=8..9 (`tc2_deck_floor_*` is 1x2)
            {"part": "tc2_deck_floor_l", "x": 0, "y": 8},
            {"part": "tc2_deck_floor_m", "x": 1, "y": 8},
            {"part": "tc2_deck_floor_m", "x": 2, "y": 8},
            {"part": "tc2_deck_floor_m", "x": 3, "y": 8},
            {"part": "tc2_deck_floor_m", "x": 4, "y": 8},
            {"part": "tc2_deck_floor_r", "x": 5, "y": 8},
            # Sheltered 1F openings
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "tc_win_casement_lit_1w", "x": 4, "y": 7},
            # Full-width 6w wooden veranda roof (`y=6..7`) + corner posts (`y=7..9`) + bench!
            {"part": "lf_veranda_roof_l", "x": 0, "y": 6},
            {"part": "lf_veranda_roof_mA", "x": 1, "y": 6},
            {"part": "lf_veranda_roof_mB", "x": 2, "y": 6},
            {"part": "lf_veranda_roof_mA", "x": 3, "y": 6},
            {"part": "lf_veranda_roof_mB", "x": 4, "y": 6},
            {"part": "lf_veranda_roof_r", "x": 5, "y": 6},
            {"part": "lf_veranda_post_l", "x": 0, "y": 7},
            {"part": "lf_veranda_post_r", "x": 5, "y": 7},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 1, "y": 8},
        ],
        "doorEvents": [arch_iron_door(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 07. c01_timber_2f_townhouse — 반목조 2층 마을 주택 (8x8, medium, area=64)
    # Classic Beodeul cut-stone 1F + half-timber 2F townhouse using `tc_win_twin_post_*`
    # so every 2F vertical oak timber post remains cleanly visible!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_timber_2f_townhouse",
        "name": "반목조 2층 마을 주택",
        "enName": "Half-Timber 2F Village Townhouse",
        "description": "1층 석조 기단과 2층 전통 반목조(하프팀버) 기둥이 단정하게 드러난 버들항 표준 2층 마을 주택. 도심과 마을 중심가 어디에나 잘 어울린다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "반목조", "하프팀버", "2층집", "타운하우스", "마을주택", "석조기단", "집",
            "half-timber", "townhouse", "2f", "house", "beodeul", "village", "residential",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 8,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "tc_addon_chimney_pair", "x": 1, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 8,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            # Preserve all 2F timber posts via split-post twin windows!
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 3},
            {"part": "tc_win_twin_post_day_2w", "x": 3, "y": 3},
            {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 8,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 4, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 8,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "c01_win_curtain_cottage_2w", "x": 5, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 7},
            {"part": "c01_addon_water_barrel_1x2", "x": 7, "y": 6},
        ],
        "doorEvents": [arch_iron_door(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 08. c01_asym_vestibule_home — 비대칭 전실 주택 (7x9, medium, area=63)
    # Steep half-timbered 7w terracotta gable cottage (x=0..6, y=0..7) + asymmetric
    # 1:4:2 forward-stepping 4w gabled entry vestibule (x=1..4, y=5..8) with 3D valley!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_asym_vestibule_home",
        "name": "비대칭 전실 주택",
        "enName": "Asymmetric Front-Vestibule Cottage",
        "description": "높은 본채 박공 앞에 좌측으로 단차 진 현관 전실(베스티뷸)이 돌출된 비대칭 살림집. 입체적인 그림자와 전실 옆 화단이 매력적이다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "전실주택", "현관돌출", "비대칭", "박공집", "회반죽", "집", "주택",
            "vestibule", "asymmetric", "stepped", "gable", "cottage", "house", "residential",
        ],
        "width": 7,
        "height": 9,
        "stamps": [
            # Main 7w Half-Timbered Terracotta Steep Gable (`x=0..6, y=0..2`) + Chimney (`x=5, y=0`)
            {"part": "c01_gable_timber_terra_7w", "x": 0, "y": 0},
            {"part": "dw_chimney_limestone_1x2", "x": 5, "y": 0},
            {"part": "c01_win_round_attic_1w", "x": 3, "y": 1},
            # Main 2F Half-Timbered Wall (`x=0..6, y=3..4`) + Aligned Flowerbox, Wreath & Shutters!
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB", "tc_wall_timber2f_mA", "tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 3, "y": 3},
            {"part": "ci_win_green_shutter_2w", "x": 4, "y": 3},
            # Inter-story Oak Jetty Band (`x=0..6, y=5`) + Recessed 1F Cut-Stone Wall (`x=0..6, y=6..7`, ground=row 7!)
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 7,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB", "tc_wall_stone1f_mA", "tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_r",
            },
            # Recessed left (`x=0`) & right (`x=5..6`) 1F nook details!
            {"part": "c01_addon_water_barrel_1x2", "x": 0, "y": 6},
            {"part": "c01_win_curtain_cottage_2w", "x": 5, "y": 6},
            {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 7},
            # Asymmetric 1:4:2 Forward-Stepping 4w Entry Vestibule (`x=1..4, y=5..8`, +1 tile south to row 8!)
            {"part": "c01_vestibule_gable_3d_4w", "x": 1, "y": 5},
            {
                "macro": "wall_span",
                "x": 1, "y": 7, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c01_ao_vestibule_r_2x2", "x": 4, "y": 6},
            {"part": "c01_addon_mailbox_bench_1x2", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [arch_iron_door(2, 7)],
    })

    # -------------------------------------------------------------------------
    # 09. c01_twin_dormer_longhouse — 쌍도머 롱하우스 민가 (13x6, large, area=78)
    # Wide 13w half-timbered residential longhouse with symmetric twin eave-breaking
    # timber dormers, 2 smoking brick chimneys, balanced flowerbox/curtain bays & porch hood!
    # -------------------------------------------------------------------------
    st_long: list[dict[str, Any]] = [
        {"part": "dw_roof_verge_l", "x": 0, "y": 0},
    ]
    for rx in range(1, 12):
        st_long.append({"part": "dw_roof_mid_a" if rx % 2 == 1 else "dw_roof_mid_b", "x": rx, "y": 0})
    st_long.extend([
        {"part": "dw_roof_verge_r", "x": 12, "y": 0},
        # Twin smoking brick cottage chimneys (`x=1`, `x=11`) + Symmetric 3w timber dormers (`x=2..4`, `x=8..10`)!
        {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
        {"part": "c01_chimney_brick_cottage_1x2", "x": 11, "y": 0},
        {"part": "c01_dormer_timber_3w", "x": 2, "y": 1},
        {"part": "c01_dormer_timber_3w", "x": 8, "y": 1},
        # Half-timbered frieze row (`y=3`) strictly aligned to `ci_wall_plaster1f` margins (`x=[2..15]` / `x=[0..13]`)
        {"part": "c01_frieze_longhouse_l", "x": 0, "y": 3},
        {"part": "c01_frieze_longhouse_m", "x": 1, "y": 3},
        {"part": "c01_frieze_dormer_3w", "x": 2, "y": 3},
        {"part": "c01_frieze_longhouse_m", "x": 5, "y": 3},
        {"part": "c01_frieze_longhouse_m", "x": 6, "y": 3},
        {"part": "c01_frieze_longhouse_m", "x": 7, "y": 3},
        {"part": "c01_frieze_dormer_3w", "x": 8, "y": 3},
        {"part": "c01_frieze_longhouse_m", "x": 11, "y": 3},
        {"part": "c01_frieze_longhouse_r", "x": 12, "y": 3},
        # Grounded half-timber + stone-plinth 1F (`y=4..5`) across all 13 bays!
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 13,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        # Dormer windows, overhanging entry hood, balanced flowerboxes, wildflower beds & grounded props!
        {"part": "dw_win_dormer_arch_lit_1w", "x": 3, "y": 2},
        {"part": "dw_win_dormer_arch_lit_1w", "x": 9, "y": 2},
        {"part": "c01_addon_mailbox_bench_1x2", "x": 0, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "c01_win_curtain_cottage_2w", "x": 3, "y": 4},
        {"part": "c01_addon_flowerbed_2x1", "x": 3, "y": 5},
        {"part": "nr_hood_terra_2w", "x": 5, "y": 3},
        {"part": "cavity_arch_2x2", "x": 5, "y": 4},
        {"part": "ci_addon_twin_lamp_1w", "x": 7, "y": 4},
        {"part": "c01_win_curtain_cottage_2w", "x": 8, "y": 4},
        {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 4},
        {"part": "c01_addon_water_barrel_1x2", "x": 12, "y": 4},
    ])
    buildings.append({
        "id": "c01_twin_dormer_longhouse",
        "name": "쌍도머 롱하우스 민가",
        "enName": "Twin-Dormer Village Longhouse",
        "description": "처마를 뚫고 솟은 쌍둥이 벽체 도머와 양쪽 벽돌 굴뚝 두 개를 갖춘 대형 롱하우스 민가. 대가족 가옥이나 촌장댁·공동 거처로 적합하다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "롱하우스", "대가족집", "쌍도머", "큰집", "촌장집", "굴뚝", "장작", "집",
            "longhouse", "dormer", "large", "chimney", "house", "village", "residential",
        ],
        "width": 13,
        "height": 6,
        "stamps": st_long,
        "doorEvents": [arch_iron_door(5, 4)],
    })

    # -------------------------------------------------------------------------
    # 10. c01_mossy_stone_cottage — 이끼 석조 1층 민가 (6x6, small, area=36)
    # Sturdy mossy fieldstone 1F cottage with moss-dappled roof, rooftop fern,
    # climbing wall ivy, ivy-framed lit window, flowerbed, and water barrel!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c01_mossy_stone_cottage",
        "name": "이끼 석조 1층 민가",
        "enName": "Mossy Fieldstone 1F Cottage",
        "description": "세월의 이끼가 내려앉은 자연석 담벽과 담쟁이덩굴, 야생화 화단이 어우러진 튼튼한 1층 석조 오두막. 숲길·고원·오래된 마을에 잘 어울린다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            "민가", "석조오두막", "돌집", "이끼", "담쟁이", "오두막", "숲속집", "1층집", "집",
            "stone", "mossy", "ivy", "fieldstone", "cottage", "house", "village", "residential",
        ],
        "width": 6,
        "height": 6,
        "stamps": [
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 6,
                "left": "mc_roof_l",
                "mids": ["mc_roof_mA", "mc_roof_mB"],
                "right": "mc_roof_r",
            },
            {"part": "tc2_roof_fern_2w", "x": 3, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB", "mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "mc_win_ivy_lit_2w", "x": 3, "y": 4},
            {"part": "c01_addon_flowerbed_2x1", "x": 3, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 5, "y": 4},
        ],
        "doorEvents": [single_oak_door(1, 4)],
    })

    return buildings


def main() -> None:
    new_parts = author_all_c01_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_village_homes()
    pack_doc = emit_pack_outputs(
        "cat01_village_homes",
        "서민 민가·오두막 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    print(
        f"[cat01_village_homes] OK: newParts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )
    for b in pack_doc["buildings"]:
        print(f"  - {b['id']:28s} {b['width']:2d}x{b['height']:<2d} tier={b['tier']:6s} dual={b['dualCells']:2d} diff={b['pixelDiff']}")


if __name__ == "__main__":
    main()
