#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Rural Objects — J02 (j02_inaka_road_bus), Batch j02_b07
(시골 전봇대·가로등·방범등·철도신호기 10종, Form-Class C)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_shadow(self, cx: int, cy: int, rx: int, ry: int, color: tuple[int, int, int, int]) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.05:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, color)


def draw_ground_shadow(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Grounded opaque 2-tone bottom-right drop shadow (no semi-transparency)."""
    outer = PAL["pavement"][0]
    inner = PAL["asphalt"][0]
    cx = x0 + w // 2
    cy = y0 + h // 2
    rx = max(2, w // 2)
    ry = max(1, h // 2)
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            dx = (x - cx + 0.2) / (rx + 0.4)
            dy = (y - cy + 0.1) / (ry + 0.4)
            d = dx * dx + dy * dy
            if d <= 1.0:
                col = inner if d <= 0.55 else outer
                if c.get(x, y)[3] == 0:
                    c.set(x, y, col)


def draw_ceramic_insulator(c: Canvas, x: int, y: int) -> None:
    """2x3 white porcelain pin insulator sitting on a crossarm (top at y, base pin at y+2)."""
    c.set(x, y, PAL["white"][6])
    c.set(x + 1, y, PAL["coolwhite"][4])
    c.set(x, y + 1, PAL["coolwhite"][5])
    c.set(x + 1, y + 1, PAL["coolwhite"][2])
    c.set(x, y + 2, PAL["steel"][3])
    c.set(x + 1, y + 2, PAL["steel"][1])


# ==============================================================================
# 1. jp-j02-pole-wood-retro (32x64, 2x4, Form-Class C)
# Nostalgic dark creosote-brown wooden Japanese rural utility pole with double
# wooden crossarms, white ceramic insulators, and steel climbing spikes.
# ==============================================================================
def gen_pole_wood_retro() -> Image.Image:
    c = Canvas(32, 64)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    kr = PAL["kuro"]

    # Ground shadow projecting bottom-right
    draw_ground_shadow(c, 12, 58, 15, 5)

    # Main wooden creosote pole shaft (x=13..18, base slightly wider x=12..19 at y=50..60)
    for y in range(4, 60):
        if y >= 50:
            # Dark creosote tarred lower trunk (x=12..19)
            cols = [dw[0], dw[2], dw[3], dw[2], dw[1], kr[1], dw[0], kr[0]]
            for dx, col in enumerate(cols):
                c.set(12 + dx, y, col)
            # Subtle wood bark vertical纹理
            if y % 4 in (0, 1):
                c.set(14, y, wd[2])
            if y % 5 == 2:
                c.set(16, y, dw[0])
        else:
            # Upper/mid creosote wood shaft (x=13..18)
            cols = [dw[0], wd[3], wd[4], dw[4], dw[2], dw[0]]
            for dx, col in enumerate(cols):
                c.set(13 + dx, y, col)
            # Organic wood grain lines & knots
            if y in (16, 17, 29, 30, 37, 38, 45):
                c.set(14, y, cd[3])
            if y in (18, 32, 43):
                c.set(16, y, dw[1])
            if y == 34:
                # Wood knot
                c.set(15, y, dw[1])
                c.set(15, y + 1, wd[2])

    # Base rounded bottom contour (y=60)
    c.hline(13, 18, 60, dw[0])
    c.hline(14, 17, 59, dw[2])
    # Galvanized metal base band at y=50
    c.hline(12, 19, 50, st[2])
    c.set(13, 50, st[5])
    c.set(14, 50, st[4])

    # 3/4 Conical / Rounded ellipse wood & zinc top cap (y=2..5)
    c.hline(14, 17, 2, st[3])
    c.hline(14, 17, 3, st[5])
    c.set(13, 3, st[2])
    c.set(18, 3, st[1])
    c.hline(13, 18, 4, wd[5])
    c.set(13, 4, dw[1])
    c.set(18, 4, dw[0])
    c.hline(14, 17, 5, dw[2])

    # Diagonal steel V-braces (アームタイ) BEHIND/BELOW crossarms
    # Upper V-brace (y=13..18)
    c.line(8, 13, 13, 18, st[3])
    c.line(9, 13, 13, 17, st[5])
    c.line(23, 13, 18, 18, st[2])
    c.set(15, 18, st[5])
    c.set(16, 18, st[2])

    # Lower V-brace (y=24..29)
    c.line(9, 24, 13, 29, st[3])
    c.line(10, 24, 13, 28, st[5])
    c.line(22, 24, 18, 29, st[2])
    c.set(15, 29, st[5])
    c.set(16, 29, st[2])

    # Double wooden crossarms (腕木) with 3/4 top face + front face
    def draw_wood_crossarm(x0: int, x1: int, y_top: int) -> None:
        # Outline left/right caps
        c.vline(x0, y_top, y_top + 3, dw[0])
        c.vline(x1, y_top, y_top + 3, dw[0])
        # 2px 3/4 top face
        c.hline(x0 + 1, x1 - 1, y_top, wd[3])
        c.hline(x0 + 1, x1 - 1, y_top + 1, cd[4])
        # Highlight along front-top edge
        for x in range(x0 + 2, x1 - 2, 3):
            c.set(x, y_top + 1, cd[5])
        # 2px front vertical face
        c.hline(x0 + 1, x1 - 1, y_top + 2, wd[2])
        c.hline(x0 + 1, x1 - 1, y_top + 3, dw[0])
        # Center steel U-bolt clamp onto pole
        c.rect(14, y_top + 1, 17, y_top + 2, st[4])
        c.set(14, y_top + 1, st[6])
        c.set(17, y_top + 2, st[1])

    draw_wood_crossarm(3, 28, 10)
    draw_wood_crossarm(4, 27, 21)

    # White ceramic pin insulators sitting on top of crossarms
    for ix in (5, 9, 21, 25):
        draw_ceramic_insulator(c, ix, 8)
    for ix in (6, 10, 20, 24):
        draw_ceramic_insulator(c, ix, 19)

    # Subtle jumper wire loop connecting upper & lower outer insulators
    c.set(4, 10, kr[2])
    c.set(3, 14, kr[2])
    c.set(3, 15, kr[2])
    c.set(4, 16, kr[2])
    c.set(5, 18, kr[2])
    c.set(27, 14, kr[1])
    c.set(27, 15, kr[1])
    c.set(26, 17, kr[1])

    # Alternating steel climbing spikes (足場釘)
    left_ys = [31, 39, 47]
    right_ys = [35, 43, 51]
    for sy in left_ys:
        c.set(10, sy - 1, st[5])
        c.set(10, sy, st[4])
        c.set(11, sy, st[4])
        c.set(12, sy, st[2])
        c.set(11, sy + 1, st[1])
    for sy in right_ys:
        c.set(19, sy, st[3])
        c.set(20, sy, st[4])
        c.set(21, sy, st[2])
        c.set(21, sy - 1, st[5])
        c.set(20, sy + 1, st[1])

    # Small nostalgic yellow/white enamel number plate nailed at y=40..44
    c.rect(14, 40, 17, 44, PAL["yellow"][4])
    c.set(14, 40, PAL["yellow"][5])
    c.set(15, 41, kr[1])
    c.set(16, 43, kr[1])

    return c.img


# ==============================================================================
# 2. jp-j02-pole-conc-trans (32x64, 2x4, Form-Class C)
# Classic grey concrete Japanese street utility pole loaded with cylindrical
# pole-mounted transformer, wire brackets, and yellow-black bumper wrap.
# ==============================================================================
def gen_pole_conc_trans() -> Image.Image:
    c = Canvas(32, 64)
    cn = PAL["concrete"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    draw_ground_shadow(c, 12, 58, 16, 5)

    # Concrete pole shaft (x=12..18, 7px sturdy street utility pole)
    for y in range(4, 60):
        cols = [cn[0], cn[4], cn[5], cn[4], cn[3], cn[2], cn[0]]
        for dx, col in enumerate(cols):
            c.set(12 + dx, y, col)
        # Mold seam / concrete joint ring every 16px
        if y in (16, 33):
            c.hline(13, 17, y, cn[2])
            c.set(13, y, cn[3])

    # Concrete pole base collar (y=56..60)
    for y in range(57, 60):
        c.set(11, y, cn[1])
        c.set(12, y, cn[4])
        c.set(18, y, cn[1])
        c.set(19, y, cn[0])
    c.hline(12, 18, 60, cn[0])

    # 3/4 Oval concrete top cap (y=2..4)
    c.hline(13, 17, 2, cn[2])
    c.hline(13, 17, 3, cn[6])
    c.set(12, 3, cn[2])
    c.set(18, 3, cn[1])
    c.hline(13, 17, 4, cn[5])
    c.set(16, 4, cn[3])
    c.set(17, 4, cn[2])

    # Upper galvanized steel crossarm (x=3..28, y=7..9) + diagonal brace
    c.line(7, 10, 12, 14, st[3])
    c.line(23, 10, 18, 14, st[2])
    c.rect(3, 7, 28, 9, st[1])
    c.hline(4, 27, 7, st[6])
    c.hline(4, 27, 8, st[4])
    c.rect(13, 7, 17, 9, st[5])
    c.set(17, 8, st[2])

    # 4 High-voltage ceramic insulators on upper crossarm
    for ix in (5, 9, 21, 25):
        draw_ceramic_insulator(c, ix, 5)

    # High-voltage cutout switch box on left bracket (区分開閉器, x=6..10, y=17..23)
    c.hline(10, 12, 19, st[3])
    c.hline(10, 12, 22, st[2])
    c.rect(6, 17, 9, 23, kr[1])
    c.hline(6, 9, 17, kr[4])
    c.vline(7, 18, 22, kr[3])
    c.set(7, 16, wh[5])  # porcelain terminal
    c.set(8, 24, wh[4])

    # Steel mounting straps around pole for transformer (y=20, y=28)
    for sy in (20, 28):
        c.hline(12, 19, sy, st[2])
        c.set(13, sy, st[5])
        c.set(14, sy, st[4])

    # Cylindrical Pole-Mounted Transformer (柱上変圧器) at x=18..28, y=16..31 (11px wide x 16px tall)
    # Must have crisp 4px 3/4 ellipse top lid (y=16..19) per view34-guide.png!
    # Cylinder body (y=18..30)
    for y in range(18, 30):
        body_cols = [st[1], st[4], cw[4], cw[3], st[4], st[4], st[3], st[2], st[2], st[1], st[0]]
        for dx, col in enumerate(body_cols):
            c.set(18 + dx, y, col)
        # Cooling fin vertical ribs on side
        if 21 <= y <= 28:
            c.set(21, y, cw[5])
            c.set(23, y, st[3])
            c.set(25, y, st[3])
            c.set(27, y, st[1])

    # Rounded cylinder bottom rim (y=30..31)
    c.hline(19, 27, 30, st[2])
    c.set(20, 30, st[3])
    c.set(21, 30, st[4])
    c.hline(20, 26, 31, st[0])

    # Crisp 4px 3/4 Ellipse Top Lid on Transformer (y=16..19)
    c.hline(20, 26, 15, st[1])
    c.hline(19, 27, 16, cw[5])
    c.set(18, 17, st[2])
    c.hline(19, 27, 17, cw[4])
    c.set(28, 17, st[1])
    c.hline(19, 27, 18, st[5])
    c.hline(20, 26, 19, st[2])  # crisp front rim lip separating top lid from drum body

    # Two porcelain bushings sticking out of top lid (x=20..21 and x=25..26, y=13..16)
    for bx in (20, 25):
        c.set(bx, 13, wh[6])
        c.set(bx + 1, 13, cw[3])
        c.set(bx, 14, PAL["brick"][3])
        c.set(bx + 1, 14, PAL["brick"][1])
        c.set(bx, 15, PAL["brick"][4])
        c.set(bx + 1, 15, PAL["brick"][2])

    # Lead wires from upper crossarm insulators down into transformer bushings & cutout
    c.line(21, 10, 20, 12, kr[2])
    c.line(25, 10, 25, 12, kr[2])
    c.line(9, 10, 7, 15, kr[2])

    # Low-voltage secondary rack on left (x=9..11, y=32..38)
    c.vline(11, 32, 38, st[3])
    for ry in (33, 35, 37):
        c.set(9, ry, wh[6])
        c.set(10, ry, cw[3])

    # Yellow-and-black diagonal warning bumper wrap (電柱幕, x=12..18, y=42..55)
    for y in range(42, 56):
        for dx in range(7):
            x = 12 + dx
            if dx == 0:
                c.set(x, y, kr[0])
            elif dx == 6:
                c.set(x, y, kr[0])
            else:
                stripe = (dx + y) % 4
                if stripe in (0, 1):
                    col = yl[5] if dx in (1, 2) else (yl[4] if dx in (3, 4) else yl[3])
                else:
                    col = kr[2] if dx in (1, 2) else kr[1]
                c.set(x, y, col)
    # Top/bottom silver strap bands holding the reflector wrap
    c.hline(12, 18, 42, st[4])
    c.hline(12, 18, 55, st[3])

    # Climbing bolts between transformer and bumper wrap
    c.set(10, 40, st[4])
    c.set(11, 40, st[2])
    c.set(19, 36, st[4])
    c.set(20, 36, st[2])

    return c.img


# ==============================================================================
# 3. jp-j02-pole-overgrown (32x64, 2x4, Form-Class C)
# Weathered leaning countryside concrete utility pole heavily wrapped from base
# to crossarm in lush climbing green kudzu ivy vines and snapping dangling wires.
# ==============================================================================
def gen_pole_overgrown() -> Image.Image:
    c = Canvas(32, 64)
    cn = PAL["concrete"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    fl = PAL["foliage"]
    lw = PAL["lawn"]
    ms = PAL["moss"]
    rt = PAL["rooftile"]

    draw_ground_shadow(c, 10, 58, 17, 5)

    # Slight lean to the right as it rises: base x_left=11 -> top x_left=14
    def pole_x(y: int) -> int:
        # Smooth stepped lean from y=59 (x=11) to y=4 (x=14)
        if y >= 44:
            return 11
        if y >= 28:
            return 12
        if y >= 14:
            return 13
        return 14

    # Draw weathered leaning concrete shaft (width 6px)
    for y in range(4, 60):
        xl = pole_x(y)
        cols = [cn[0], cn[4], cn[5], cn[3], cn[2], cn[0]]
        for dx, col in enumerate(cols):
            c.set(xl + dx, y, col)
        # Weathered moss & stain patches on concrete
        if (y * 7) % 11 == 0:
            c.set(xl + 2, y, ms[3])
            c.set(xl + 3, y, ms[2])
        elif (y * 5) % 9 == 0:
            c.set(xl + 1, y, cn[3])

    # 3/4 Oval weathered top cap at x=14..19, y=3..5
    c.hline(15, 18, 2, cn[2])
    c.hline(14, 19, 3, cn[5])
    c.set(14, 3, cn[2])
    c.set(19, 3, cn[1])
    c.hline(15, 18, 4, ms[4])

    # Tilted rusted steel crossarm (y=9..12, sloping 1px down to the right)
    for x in range(4, 29):
        ay = 9 if x < 17 else 10
        c.set(x, ay, st[5] if x % 3 != 0 else rt[4])
        c.set(x, ay + 1, st[3] if x % 4 != 0 else rt[2])
        c.set(x, ay + 2, st[0])
    # Rusted V-brace
    c.line(9, 12, 13, 16, rt[2])
    c.line(23, 13, 19, 17, st[1])

    # Insulators (one intact, one askew, two on right)
    draw_ceramic_insulator(c, 6, 7)
    draw_ceramic_insulator(c, 11, 7)
    draw_ceramic_insulator(c, 22, 8)
    # Chipped/tilted outer right insulator
    c.set(26, 8, PAL["white"][6])
    c.set(27, 9, PAL["coolwhite"][3])

    # Snapping dangling wires! (Catenary curves + frayed copper ends)
    # Left snapped wire hanging down to y=35
    left_wire = [
        (5, 11), (4, 13), (4, 14), (3, 16), (3, 17), (3, 18), (3, 19),
        (4, 21), (4, 22), (4, 23), (5, 25), (5, 26), (5, 27), (4, 29),
        (4, 30), (3, 32), (3, 33), (4, 34),
    ]
    for wx, wy in left_wire:
        c.set(wx, wy, kr[1])
    for wy in range(12, 34):
        # Connect continuous 1px line segments cleanly
        pass
    c.line(5, 10, 3, 16, kr[1])
    c.line(3, 16, 5, 25, kr[2])
    c.line(5, 25, 3, 32, kr[1])
    c.set(3, 33, PAL["orange"][4])  # frayed copper spark/wire tip
    c.set(4, 33, rt[4])

    # Secondary shorter snapped loop near middle-left
    c.line(10, 11, 8, 17, kr[2])
    c.line(8, 17, 9, 21, kr[1])

    # Right snapped wire dangling & curling down to y=41
    c.line(27, 11, 29, 19, kr[1])
    c.line(29, 19, 27, 29, kr[2])
    c.line(27, 29, 28, 37, kr[1])
    c.set(27, 38, kr[1])
    c.set(26, 39, rt[4])
    c.set(28, 38, PAL["orange"][4])  # frayed copper strand

    # Woody kudzu vine main stems & continuous creeping leafy wrap coiling around shaft
    c.line(10, 58, 17, 45, PAL["wood"][2])
    c.line(17, 45, 11, 31, PAL["wood"][3])
    c.line(11, 31, 18, 18, PAL["wood"][2])
    c.line(18, 18, 13, 11, PAL["wood"][3])

    # Continuous spiral ivy wrap band hugging the concrete pole so clusters connect organically
    for wy in range(13, 57):
        xl = pole_x(wy)
        # Sinusoidal-like stepped spiral across the 6px pole width
        phase = (wy // 3) % 4
        if phase == 0:
            vx0, vx1 = xl, xl + 3
        elif phase == 1:
            vx0, vx1 = xl + 1, xl + 5
        elif phase == 2:
            vx0, vx1 = xl + 2, xl + 5
        else:
            vx0, vx1 = xl, xl + 4
        for vx in range(vx0, vx1 + 1):
            if vx == vx0:
                c.set(vx, wy, fl[4] if wy % 2 == 0 else lw[4])
            elif vx == vx1:
                c.set(vx, wy, fl[1])
            else:
                c.set(vx, wy, fl[3] if (vx + wy) % 2 == 0 else fl[2])

    # Lush layered kudzu ivy leaf clusters (2~4px organic heart/lobed leaf pockets)
    def leaf_cluster(cx: int, cy: int, r: int, bright: bool = True) -> None:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                # Asymmetrical organic leaf-lobe shape rather than uniform round ball
                lobe = (dx * dx) * 0.9 + (dy * dy) * 1.05 + (0.4 if (dx > 0 and dy < 0) else 0.0)
                if lobe <= r * r + 0.3:
                    if dx + dy <= -r * 0.5:
                        col = fl[5] if bright else lw[4]
                    elif dx + dy <= r * 0.25:
                        col = fl[4] if bright else fl[3]
                    elif lobe >= r * r - 0.9:
                        col = fl[0]
                    else:
                        col = fl[2] if bright else fl[1]
                    c.set(cx + dx, cy + dy, col)
        c.set(cx - 1, cy - max(1, r - 1), fl[6] if bright else fl[5])

    # Base lush kudzu bush wrapping bottom of pole (y=50..60)
    leaf_cluster(10, 57, 3, False)
    leaf_cluster(18, 57, 3, False)
    leaf_cluster(13, 55, 3, True)
    leaf_cluster(15, 51, 2, True)
    leaf_cluster(11, 49, 2, False)

    # Coiling vine leaf lobes climbing up trunk (y=11..46)
    leaf_cluster(16, 45, 2, True)
    leaf_cluster(14, 42, 2, False)
    leaf_cluster(11, 39, 2, True)
    leaf_cluster(15, 35, 2, True)
    leaf_cluster(12, 31, 2, False)
    leaf_cluster(13, 28, 2, True)
    leaf_cluster(17, 24, 2, True)
    leaf_cluster(14, 20, 2, False)
    leaf_cluster(16, 16, 2, True)
    # Vine spilling over left & right of crossarm!
    leaf_cluster(12, 11, 2, True)
    leaf_cluster(19, 11, 2, False)

    # Trailing hanging ivy tendrils from crossarm
    c.vline(11, 13, 16, fl[3])
    c.set(11, 17, fl[5])
    c.vline(20, 13, 17, fl[2])
    c.set(20, 18, fl[4])

    # Two tiny purple-pink kudzu blossoms tucked into foliage
    c.set(11, 37, PAL["pink"][4])
    c.set(11, 38, PAL["pink"][2])
    c.set(17, 22, PAL["pink"][4])
    c.set(17, 23, PAL["pink"][2])

    # Ground base outline
    c.hline(8, 20, 60, fl[0])

    return c.img


# ==============================================================================
# 4. jp-j02-pole-cat-flyer (32x64, 2x4, Form-Class C)
# Charming Japanese neighborhood concrete utility pole taped with a hand-drawn
# lost-cat flyer, blue address plate, and small pedestrian safety mirror.
# ==============================================================================
def gen_pole_cat_flyer() -> Image.Image:
    c = Canvas(32, 64)
    cn = PAL["concrete"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    bl = PAL["blue"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    or_ = PAL["orange"]
    gl = PAL["glass"]

    draw_ground_shadow(c, 12, 58, 15, 5)

    # Wider neighborhood concrete pole shaft (x=13..20, 8px wide so flyer & plaque read clearly!)
    for y in range(4, 60):
        cols = [cn[0], cn[4], cn[5], cn[5], cn[4], cn[3], cn[2], cn[0]]
        for dx, col in enumerate(cols):
            c.set(13 + dx, y, col)
        if y in (15, 49):
            c.hline(14, 19, y, cn[3])

    # Base concrete collar (y=56..60)
    for y in range(57, 60):
        c.set(12, y, cn[1])
        c.set(21, y, cn[0])
    c.hline(13, 20, 60, cn[0])

    # 3/4 Oval concrete top cap (x=13..20, y=2..4)
    c.hline(14, 19, 2, cn[2])
    c.hline(14, 19, 3, cn[6])
    c.set(13, 3, cn[2])
    c.set(20, 3, cn[1])
    c.hline(14, 19, 4, cn[4])

    # Top compact neighborhood steel wire crossarm (x=5..28, y=7..9)
    c.line(9, 10, 13, 13, st[3])
    c.line(24, 10, 20, 13, st[2])
    c.rect(5, 7, 28, 9, st[1])
    c.hline(6, 27, 7, st[6])
    c.hline(6, 27, 8, st[4])
    for ix in (7, 11, 22, 26):
        draw_ceramic_insulator(c, ix, 5)

    # Climbing bolts on right side
    for sy in (16, 22, 28):
        c.set(21, sy, st[4])
        c.set(22, sy, st[2])
        c.set(22, sy - 1, st[5])

    # Blue Japanese vertical town-block address plate (街区表示板) at x=15..18, y=16..28
    c.rect(15, 16, 18, 28, bl[1])
    c.rect(15, 16, 17, 27, bl[3])
    c.vline(15, 16, 27, bl[4])
    # Crisp white pixel kanji/numbers inside blue address plate
    c.hline(16, 17, 18, wh[6])
    c.set(16, 20, wh[6])
    c.set(17, 21, cw[5])
    c.hline(16, 17, 23, wh[6])
    c.set(16, 25, wh[6])
    c.set(17, 25, wh[6])
    c.set(16, 27, cw[4])

    # Small Pedestrian Safety Convex Mirror (カーブミラー) mounted on left bracket (x=2..13, y=20..31)
    # Steel mounting clamp around pole at y=25, y=29
    c.hline(13, 20, 25, st[3])
    c.set(14, 25, st[5])
    c.hline(13, 20, 29, st[3])
    c.set(14, 29, st[5])
    # Sturdy steel L-bracket arm connecting mirror backplate to pole (x=10..13, y=25..29)
    c.hline(10, 13, 25, st[5])
    c.hline(10, 13, 26, st[2])
    c.hline(10, 13, 28, st[4])
    c.hline(10, 13, 29, st[1])
    c.vline(10, 24, 29, st[1])

    # Circular bright-orange convex mirror hood + reflective glass lens (center ~ (6, 25), 9x10 px)
    # Outer orange hood frame (x=2..10, y=20..29)
    for dy in range(-5, 5):
        for dx in range(-4, 5):
            dist = dx * dx * 1.1 + dy * dy * 0.9
            if dist <= 20:
                px_x, px_y = 6 + dx, 25 + dy
                if dist >= 12.5:
                    # Orange safety hood & rim
                    if dy < -1 and dx < 2:
                        col = or_[5]
                    elif dy < 2:
                        col = or_[4]
                    else:
                        col = PAL["red"][2]
                    c.set(px_x, px_y, col)
                else:
                    # Convex blue-sky glass mirror face
                    if dx + dy in (-2, -1):
                        col = wh[6]  # crisp diagonal specular streak
                    elif dx + dy == 0:
                        col = gl[6]
                    elif dx < 0 and dy < 1:
                        col = gl[5]
                    elif dy > 1:
                        col = gl[2]
                    else:
                        col = gl[3]
                    c.set(px_x, px_y, col)
    # Outline back/bottom of mirror for crisp separation
    c.hline(4, 8, 19, or_[2])
    c.hline(4, 8, 30, PAL["red"][0])

    # Hand-drawn Lost-Cat Flyer (迷い猫チラシ) taped onto front of pole (x=13..20, y=34..46)
    # White flyer sheet (x=13..19, y=35..45)
    c.rect(13, 35, 19, 45, wh[6])
    c.vline(19, 35, 45, cw[3])
    c.hline(13, 19, 45, cw[2])
    # Yellow masking tape strips at top & bottom corners
    c.hline(13, 14, 34, PAL["yellow"][4])
    c.hline(18, 19, 34, PAL["yellow"][4])
    c.hline(13, 14, 46, PAL["yellow"][3])
    c.hline(18, 19, 46, PAL["yellow"][3])
    # Red "迷い猫" header bar at y=36
    c.hline(14, 18, 36, PAL["red"][3])
    # Cute hand-drawn pixel cat head inside flyer (x=14..18, y=38..42)!
    c.set(14, 38, or_[4])  # left cat ear
    c.set(18, 38, or_[3])  # right cat ear
    c.rect(14, 39, 18, 41, PAL["cream"][5])  # cat face
    c.set(14, 39, or_[4])  # calico orange patch
    c.set(18, 39, PAL["wood"][3])  # calico brown patch
    c.set(15, 40, kr[1])  # left eye
    c.set(17, 40, kr[1])  # right eye
    c.set(16, 41, PAL["pink"][3])  # tiny pink nose
    # Text / phone tear-off tabs at bottom (y=43..44)
    c.set(14, 43, kr[2])
    c.set(16, 43, kr[2])
    c.set(18, 43, kr[2])
    c.hline(14, 18, 44, cw[4])

    return c.img


# ==============================================================================
# 5. jp-j02-lamp-showa-cap (16x64, 1x4, Form-Class C)
# Beloved Showa-era curved pipe rural streetlamp with vintage fluted enamel dome
# shade glowing a soft warm filament light.
# ==============================================================================
def gen_lamp_showa_cap() -> Image.Image:
    c = Canvas(16, 64)
    st = PAL["steel"]
    kr = PAL["kuro"]
    md = PAL["midori"]
    yl = PAL["yellow"]
    or_ = PAL["orange"]
    wh = PAL["white"]
    rt = PAL["rooftile"]

    # Ground shadow projecting right inside 16px width (x=3..14, y=59..62)
    draw_ground_shadow(c, 3, 59, 12, 4)

    # Slender vintage iron/steel pole on left-center (x=3..6, y=10..59)
    for y in range(10, 59):
        c.set(3, y, st[0])
        c.set(4, y, st[4])
        c.set(5, y, st[3])
        c.set(6, y, st[1])
        # Subtle warm filament light bounce on upper right side of pole (y=13..28)
        if 13 <= y <= 26:
            c.set(6, y, PAL["cream"][3])
        # Joint collars
        if y in (24, 46):
            c.hline(3, 6, y, st[5])
            c.set(6, y, st[2])

    # Cast-iron stepped vintage base plinth (x=2..7, y=52..60)
    c.hline(2, 7, 52, st[5])
    for y in range(53, 60):
        c.set(2, y, kr[0])
        c.set(3, y, st[4])
        c.set(4, y, st[3])
        c.set(5, y, st[2])
        c.set(6, y, st[1])
        c.set(7, y, kr[0])
    c.hline(2, 7, 60, kr[0])

    # Vintage small cast-iron fuse/switch box on pole (x=2..6, y=36..42)
    c.rect(2, 36, 6, 42, st[1])
    c.hline(2, 6, 36, st[5])
    c.rect(3, 37, 5, 41, st[3])
    c.set(3, 38, rt[3])  # tiny rust spot

    # Small ceramic insulator & overhead feed wire attachment at y=16..18
    c.set(1, 16, wh[6])
    c.set(2, 16, PAL["coolwhite"][3])
    c.set(2, 17, st[2])

    # Showa Gooseneck Curved Pipe (白鳥首, x=4..11, y=2..10)
    # Rises from pole top (x=4..5, y=10) -> arches over (x=6..10, y=2..3) -> drops to socket (x=10..11, y=7)
    neck_bright = [(4, 9), (4, 8), (4, 6), (5, 4), (6, 3), (7, 2), (8, 2), (9, 2), (10, 3), (11, 5), (11, 6)]
    neck_shadow = [(5, 9), (5, 8), (5, 7), (5, 5), (6, 4), (7, 3), (8, 3), (9, 3), (10, 4), (10, 5), (10, 6)]
    for nx, ny in neck_shadow:
        c.set(nx, ny, st[1])
    for nx, ny in neck_bright:
        c.set(nx, ny, st[5])
    c.set(4, 7, st[4])
    c.set(11, 4, st[3])
    # Brass/iron lamp socket collar (x=9..12, y=7..8)
    c.hline(9, 12, 7, st[4])
    c.hline(9, 12, 8, rt[2])
    c.set(10, 7, st[6])

    # Vintage Fluted Enamel Dome Shade (笠付き街灯, x=6..15, y=9..13, 10px wide!)
    # Nostalgic deep Showa enamel green top + warm white/amber glowing porcelain underside
    c.hline(8, 13, 9, md[4])
    c.set(8, 9, md[5])
    c.set(13, 9, md[1])

    c.hline(7, 14, 10, md[3])
    c.set(7, 10, md[5])
    c.set(8, 10, md[4])
    c.set(13, 10, md[2])
    c.set(14, 10, md[0])

    c.hline(6, 15, 11, md[2])
    c.set(6, 11, md[4])
    c.set(7, 11, md[4])
    c.set(14, 11, md[1])
    c.set(15, 11, md[0])

    # Scalloped / fluted wavy rim (y=12..13) showing warm lit white-amber enamel underside!
    flute_y12 = [md[1], or_[4], md[3], or_[5], md[2], or_[5], md[2], or_[4], md[1], md[0]]
    for dx, col in enumerate(flute_y12):
        c.set(6 + dx, 12, col)
    # Inner glowing underside rim & warm teardrop filament bulb (x=9..12, y=13..16)
    c.set(7, 13, or_[3])
    c.set(8, 13, yl[4])
    c.set(13, 13, or_[3])
    c.set(14, 13, rt[3])

    # Glowing warm teardrop filament bulb protruding below shade (x=9..12, y=13..16)
    c.rect(9, 13, 12, 15, yl[5])
    c.set(10, 13, wh[6])
    c.set(11, 13, wh[6])
    c.set(10, 14, wh[6])
    c.set(12, 14, or_[4])
    c.set(9, 15, or_[4])
    c.set(12, 15, or_[4])
    c.set(10, 16, yl[4])
    c.set(11, 16, or_[4])

    # Tiny warm radiant light sparkles beneath bulb (crisp 1px accents, binary alpha)
    c.set(8, 15, or_[3])
    c.set(13, 15, or_[3])
    c.set(10, 18, or_[4])

    return c.img


# ==============================================================================
# 6. jp-j02-lamp-moth-night (32x64, 2x4, Form-Class C)
# Atmospheric summer-night Japanese countryside fluorescent streetlamp radiating
# a bright pale glow halo dotted with tiny fluttering summer moths!
# ==============================================================================
def gen_lamp_moth_night() -> Image.Image:
    c = Canvas(32, 64)
    cn = PAL["concrete"]
    st = PAL["steel"]
    tl = PAL["tile"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    kr = PAL["kuro"]

    # Night-lit ground shadow + cool pale lamplight pool on ground
    draw_ground_shadow(c, 8, 58, 16, 5)
    # Cool lamplight ground reflection dots adjacent to base
    c.hline(14, 19, 59, tl[2])
    c.hline(15, 18, 60, tl[1])

    # Concrete utility pole positioned at x=7..12 (6px wide, y=4..60)
    # Shaded in cool night concrete tones with bright cyan-white bounce light on right face (x=11..12)!
    for y in range(4, 60):
        right_lit = gl[6] if 11 <= y <= 24 else (cw[4] if 25 <= y <= 38 else tl[4])
        mid_lit = cw[4] if 11 <= y <= 26 else tl[3]
        cols = [tl[0], tl[2], tl[3], mid_lit, right_lit, tl[1]]
        for dx, col in enumerate(cols):
            c.set(7 + dx, y, col)
        if y in (18, 36):
            c.hline(8, 11, y, tl[2])

    # 3/4 Oval concrete top cap (x=7..12, y=2..4)
    c.hline(8, 11, 2, tl[2])
    c.hline(7, 12, 3, cw[4])
    c.set(7, 3, tl[1])
    c.set(12, 3, tl[3])
    c.hline(8, 11, 4, tl[4])
    c.hline(7, 12, 60, tl[0])

    # Top ceramic pin insulators & bracket on pole (y=7..9)
    draw_ceramic_insulator(c, 5, 7)
    c.set(6, 9, st[3])
    draw_ceramic_insulator(c, 13, 7)

    # Small dusk-sensor photoelectric switch box & banding on pole
    c.hline(7, 12, 13, st[4])
    c.hline(7, 12, 20, st[4])
    c.rect(8, 28, 11, 33, st[2])
    c.vline(11, 28, 33, cw[4])

    # Pale Glow Halo radiating outward & downward from the angled fluorescent tube (center ~(20, 16))
    # Keeps upper metal reflector hood razor-sharp while bathing the air below/around in pale glow!
    halo_cx, halo_cy = 20, 16
    for y in range(8, 26):
        for x in range(13, 29):
            hood_line_y = 11 + (x - 14) // 3
            if y <= hood_line_y:
                # Subtle outer upper rim glow pixels only above the metal hood
                if y == hood_line_y - 1 and 16 <= x <= 24 and (x % 2 == 0):
                    c.set(x, y, tl[4])
                continue
            ux = (x - halo_cx) * 0.82 + (y - halo_cy) * 0.30
            uy = -(x - halo_cx) * 0.30 + (y - halo_cy) * 1.10
            d2 = ux * ux + uy * uy
            if d2 <= 10.5:
                c.set(x, y, gl[6])
            elif d2 <= 21.0:
                if (x + y) % 2 == 0:
                    c.set(x, y, gl[5])
                else:
                    c.set(x, y, tl[4])
            elif d2 <= 32.0:
                if (x + y) % 2 == 0:
                    c.set(x, y, tl[3])

    # Angled Japanese Rural Fluorescent Streetlamp Fixture (防犯灯, x=12..25, y=10..18)
    # Mounting bracket struts from pole (x=12..16, y=12..19)
    c.line(12, 19, 16, 15, st[3])
    c.line(12, 13, 15, 11, st[5])
    # Crisp 3/4 Dark-Steel Reflector Hood ABOVE glowing fluorescent tube
    hood_pts = [
        (14, 10), (15, 10), (16, 11), (17, 11), (18, 11), (19, 12),
        (20, 12), (21, 12), (22, 13), (23, 13), (24, 13), (25, 14),
    ]
    for idx_h, (hx, hy) in enumerate(hood_pts):
        c.set(hx, hy, tl[0])          # dark top outline of metal hood
        c.set(hx, hy + 1, st[5] if idx_h < 9 else st[4])  # 3/4 lit metal top face
        c.set(hx, hy + 2, tl[2])      # crisp front visor lip of reflector
    # End caps of lamp fixture
    c.vline(14, 11, 13, st[2])
    c.vline(25, 15, 17, tl[1])
    # Blazing pure-white glowing fluorescent tube tucked directly under reflector visor!
    for hx, hy in hood_pts[1:-1]:
        c.set(hx, hy + 3, wh[6])
        c.set(hx, hy + 4, cw[5])

    # Tiny Fluttering Summer Moths (夏の蛾) orbiting the glowing fluorescent lamp!
    # Each moth is a crisp 3x2 or 4x3 winged silhouette with bright lit wings & dark body dot
    def draw_moth(mx: int, my: int, pose: int) -> None:
        if pose == 0:
            # Wings spread up-left & up-right
            c.set(mx - 1, my - 1, PAL["cream"][6])
            c.set(mx - 1, my, PAL["cream"][4])
            c.set(mx, my, PAL["wood"][2])  # body
            c.set(mx + 1, my - 1, PAL["yellow"][5])
            c.set(mx + 1, my, PAL["cream"][5])
        elif pose == 1:
            # Diagonal fluttering moth
            c.set(mx, my - 1, PAL["yellow"][5])
            c.set(mx + 1, my - 1, PAL["cream"][6])
            c.set(mx, my, PAL["wood"][1])  # body
            c.set(mx - 1, my, PAL["cream"][5])
            c.set(mx, my + 1, PAL["straw"][4])
        else:
            # Tiny moth side-flutter
            c.set(mx - 1, my, PAL["yellow"][5])
            c.set(mx, my, PAL["wood"][2])
            c.set(mx + 1, my - 1, PAL["cream"][6])

    draw_moth(28, 9, 0)
    draw_moth(29, 18, 1)
    draw_moth(23, 24, 0)
    draw_moth(16, 6, 2)
    draw_moth(16, 23, 1)

    return c.img


# ==============================================================================
# 7. jp-j02-lamp-rusty-alley (16x64, 1x4, Form-Class C)
# Weathered rusted narrow-alleyway Japanese security lamp pole with yellowed
# plastic cover and faded blue crime-prevention sticker.
# ==============================================================================
def gen_lamp_rusty_alley() -> Image.Image:
    c = Canvas(16, 64)
    st = PAL["steel"]
    rt = PAL["rooftile"]
    br = PAL["brick"]
    wd = PAL["wood"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    sw = PAL["straw"]
    tl = PAL["tile"]
    bl = PAL["blue"]
    kr = PAL["kuro"]

    draw_ground_shadow(c, 4, 59, 11, 4)

    # Narrow weathered rusted tubular steel pole (x=4..7, y=5..59)
    for y in range(5, 60):
        c.set(4, y, wd[1] if y % 5 == 0 else st[0])
        c.set(5, y, st[4])
        c.set(6, y, st[3])
        c.set(7, y, st[1])
        # Heavy rust streaks & oxidation patches
        if y in (7, 8, 15, 16, 23, 24, 25, 30, 47, 48, 53, 54, 55):
            c.set(5, y, rt[4] if y % 2 == 0 else br[3])
            c.set(6, y, rt[2] if y % 2 == 0 else wd[3])
        elif y in (19, 28, 50):
            c.set(6, y, rt[3])

    # 3/4 Rounded steel cap at top of pole (x=4..7, y=3..5)
    c.hline(4, 7, 3, rt[3])
    c.set(5, 3, st[5])
    c.hline(4, 7, 4, st[4])
    c.set(7, 4, wd[2])

    # Rusted base flange & bolts (x=3..8, y=56..60)
    c.hline(3, 8, 56, rt[3])
    for y in range(57, 60):
        c.set(3, y, wd[1])
        c.set(4, y, rt[3])
        c.set(5, y, st[3])
        c.set(6, y, rt[2])
        c.set(7, y, wd[2])
        c.set(8, y, kr[0])
    c.hline(3, 8, 60, kr[0])

    # Rusted bracket straps holding alley security lamp (y=9, y=18)
    c.hline(4, 9, 9, rt[2])
    c.set(5, 9, rt[4])
    c.hline(4, 9, 18, rt[2])

    # Weathered Alley Security Lamp with Yellowed Plastic Diffuser Cover (x=8..14, y=7..20)
    # Rusted metal upper canopy (x=8..14, y=7..10)
    c.hline(9, 13, 7, rt[3])
    c.hline(8, 14, 8, st[4])
    c.set(9, 8, st[5])
    c.set(13, 8, rt[3])
    c.set(14, 8, wd[1])
    c.hline(8, 14, 9, rt[2])
    c.set(10, 9, st[3])
    c.hline(8, 14, 10, wd[2])

    # Sun-yellowed aged acrylic diffuser cover (x=9..14, y=11..19)
    for y in range(11, 19):
        c.set(8, y, sw[1])  # left mounting frame
        c.set(9, y, cr[4])
        c.set(10, y, yl[4])
        c.set(11, y, yl[5])
        c.set(12, y, cr[5])
        c.set(13, y, sw[3])
        c.set(14, y, sw[1])
    # Dim warm inner filament/tube hotspot inside yellowed cover (y=13..16)
    c.vline(11, 13, 16, PAL["white"][6])
    c.vline(10, 13, 16, yl[5])
    # Aged grime & bug sediment at bottom rounded cup of plastic cover (y=18..20)
    c.hline(9, 13, 18, sw[2])
    c.set(11, 18, yl[3])
    c.hline(9, 13, 19, sw[1])
    c.hline(10, 12, 20, wd[1])

    # Loose black power wire drooping down from lamp to switch box
    c.set(8, 20, kr[1])
    c.set(8, 21, kr[1])
    c.set(9, 22, kr[1])
    c.set(9, 23, kr[1])
    c.set(8, 24, kr[1])
    c.set(8, 25, kr[1])
    c.hline(4, 8, 26, rt[2])  # rusty wire clamp

    # Faded Blue Crime-Prevention Sticker (防犯協会 / 防犯灯) wrapped at x=4..7, y=33..44
    for y in range(33, 45):
        c.set(4, y, bl[1])
        c.set(5, y, tl[4] if y % 3 != 0 else bl[4])
        c.set(6, y, tl[3] if y % 2 == 0 else bl[3])
        c.set(7, y, bl[1])
    # Peeling white top-left corner & faded vertical white kanji dots
    c.set(4, 33, PAL["white"][5])
    c.set(5, 33, PAL["coolwhite"][5])
    for ky in (35, 37, 39, 41, 43):
        c.set(5, ky, PAL["coolwhite"][5])
    c.set(6, 37, PAL["coolwhite"][4])
    c.set(6, 41, PAL["coolwhite"][4])

    return c.img


# ==============================================================================
# 8. jp-j02-lamp-sodium-or (32x64, 2x4, Form-Class C)
# Tall curved-arm Japanese highway/tunnel sodium-vapor streetlight glowing
# intense warm amber-orange light.
# ==============================================================================
def gen_lamp_sodium_or() -> Image.Image:
    c = Canvas(32, 64)
    st = PAL["steel"]
    cn = PAL["concrete"]
    kr = PAL["kuro"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    rt = PAL["rooftile"]
    wh = PAL["white"]

    draw_ground_shadow(c, 4, 58, 17, 5)
    # Warm amber ground bounce highlight on base concrete/shadow edge
    c.hline(11, 16, 59, or_[0])

    # Sturdy highway galvanized steel column on left (x=5..9, y=13..54)
    for y in range(13, 55):
        # Warm amber rim highlight along right edge of pole facing the sodium lamp!
        right_rim = or_[4] if 14 <= y <= 34 else (or_[3] if y <= 46 else st[2])
        c.set(5, y, st[0])
        c.set(6, y, st[5])
        c.set(7, y, st[4])
        c.set(8, y, st[3])
        c.set(9, y, right_rim)

    # Service electrical hatch door on lower column (x=6..8, y=42..48)
    c.rect(6, 42, 8, 48, st[2])
    c.vline(6, 42, 48, st[4])
    c.set(8, 45, kr[1])
    # Orange highway roadside reflector band at y=37..39
    c.rect(5, 37, 9, 39, or_[3])
    c.set(6, 37, or_[5])
    c.set(7, 38, yl[5])

    # Flanged steel anchor plate & 3/4 concrete highway pedestal (x=3..11, y=53..60)
    c.hline(4, 10, 53, st[5])
    c.hline(4, 10, 54, st[2])
    c.set(5, 53, st[6])  # anchor bolt
    c.set(9, 53, st[6])  # anchor bolt
    # Concrete 3/4 base block (y=55..60)
    c.hline(3, 11, 55, cn[5])
    c.hline(3, 11, 56, cn[6])
    for y in range(57, 60):
        c.hline(3, 11, y, cn[3])
        c.set(3, y, cn[1])
        c.set(4, y, cn[4])
        c.set(10, y, cn[2])
        c.set(11, y, cn[0])
    c.hline(3, 11, 60, cn[0])

    # Tall Sweeping Curved Highway Mast Arm (x=6..21, y=3..15)
    arm_top = [
        (6, 13), (6, 11), (7, 9), (8, 7), (9, 6), (10, 5), (11, 4),
        (12, 4), (13, 3), (14, 3), (15, 3), (16, 3), (17, 4), (18, 4), (19, 5), (20, 5),
    ]
    for ax, ay in arm_top:
        c.set(ax, ay, st[6])
        c.set(ax, ay + 1, st[4])
        # Underside of curved arm catches warm amber sodium glow!
        under_col = or_[4] if ax >= 13 else st[1]
        c.set(ax, ay + 2, under_col)
    c.set(5, 12, st[1])
    c.set(5, 11, st[1])

    # Secondary reinforcing gusset brace strut (x=9..15, y=8..16)
    c.line(9, 16, 15, 6, st[3])
    c.line(9, 17, 15, 7, or_[3])

    # Warm Amber-Orange Sodium-Vapor Glow Halo beneath Cobra-Head Luminaire (center ~(25, 11))
    glow_cx, glow_cy = 24, 11
    for y in range(6, 20):
        for x in range(17, 31):
            dx = (x - glow_cx) * 0.85
            dy = (y - glow_cy) * 1.05
            d2 = dx * dx + dy * dy
            if y >= 8:
                if d2 <= 10.0:
                    c.set(x, y, or_[5])
                elif d2 <= 20.0:
                    if (x + y) % 2 == 0:
                        c.set(x, y, or_[4])
                    else:
                        c.set(x, y, or_[3])
                elif d2 <= 32.0:
                    if (x + y) % 2 == 0:
                        c.set(x, y, rt[4])

    # Aerodynamic Cobra-Head Highway Luminaire Housing (x=19..30, y=5..10)
    # 3/4 Top sculpted aluminum shell
    c.hline(20, 28, 5, st[2])
    c.hline(19, 29, 6, st[6])
    c.set(19, 6, st[4])
    c.set(29, 6, st[3])
    c.hline(19, 30, 7, st[4])
    c.set(20, 7, st[5])
    c.set(30, 7, st[1])
    c.hline(19, 30, 8, st[2])
    c.set(30, 8, st[0])

    # Intense Sodium-Vapor Glowing Recessed Lens (x=21..29, y=9..11)
    c.hline(21, 29, 9, or_[4])
    c.hline(22, 28, 9, yl[5])
    c.hline(21, 28, 10, or_[5])
    c.hline(23, 26, 9, wh[6])   # blazing white-gold sodium arc tube core!
    c.hline(23, 26, 10, yl[5])
    c.hline(22, 27, 11, or_[4])

    return c.img


# ==============================================================================
# 9. jp-j02-fire-hydrant-sign (16x48, 1x3, Form-Class C)
# Iconic Japanese bright-red roadside '消火栓' (fire hydrant) circular sign pole
# paired with a yellow local ad panel below.
# ==============================================================================
def gen_fire_hydrant_sign() -> Image.Image:
    c = Canvas(16, 48)
    rd = PAL["red"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    yl = PAL["yellow"]
    or_ = PAL["orange"]
    st = PAL["steel"]
    kr = PAL["kuro"]

    # Ground shadow projecting bottom-right (y=43..46 within 16x48 canvas)
    draw_ground_shadow(c, 5, 43, 10, 4)

    # Bright-red painted steel sign pole (x=6..9, y=14..44)
    for y in range(14, 45):
        if 37 <= y <= 40:
            # Classic white safety stripe band near lower pole
            c.set(6, y, cw[2])
            c.set(7, y, wh[6])
            c.set(8, y, cw[4])
            c.set(9, y, cw[1])
        else:
            c.set(6, y, rd[1])
            c.set(7, y, rd[4])
            c.set(8, y, rd[3])
            c.set(9, y, rd[0])

    # Concrete/steel base collar at y=43..45
    c.hline(5, 10, 43, st[4])
    c.hline(5, 10, 44, st[2])
    c.hline(6, 9, 45, kr[0])

    # Iconic Circular Bright-Red '消火栓' Sign at top (x=2..13, y=2..13, 12x12 crisp circle)
    # 3/4 metal disc edge thickness on right/bottom (1px dark red rim)
    cx, cy = 7.5, 7.5
    for y in range(1, 15):
        for x in range(1, 15):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= 38.0:
                if d2 >= 27.5:
                    # Outer crimson rim + 3/4 right-bottom bevel edge
                    if dx > 1.5 or dy > 1.5:
                        c.set(x, y, rd[0])
                    else:
                        c.set(x, y, rd[2])
                elif 18.5 <= d2 < 27.5:
                    # Crisp white reflective inner ring!
                    col = wh[6] if (dx + dy) <= 1.0 else cw[4]
                    c.set(x, y, col)
                else:
                    # Vibrant red interior disc
                    col = rd[4] if (dx + dy) < -1.0 else rd[3]
                    c.set(x, y, col)

    # Crisp white '消 火 栓' pixel kanji across center of red sign (x=4..11, y=6..9)
    # 3 distinct character blocks across x=4..5, x=7..8, x=10..11
    c.set(4, 6, wh[6])
    c.set(5, 6, wh[6])
    c.set(4, 8, wh[6])
    c.set(5, 7, cw[5])
    c.set(5, 9, wh[6])

    c.set(7, 6, wh[6])
    c.set(8, 7, wh[6])
    c.set(7, 8, wh[6])
    c.set(8, 9, cw[5])

    c.set(10, 6, wh[6])
    c.set(11, 7, wh[6])
    c.set(10, 8, cw[5])
    c.set(11, 9, wh[6])

    # Yellow Local Ad Panel clamped below circular sign (x=2..13, y=17..25, 12x9 px)
    c.rect(2, 17, 13, 25, or_[1])
    c.hline(2, 13, 17, yl[5])  # top highlight edge
    c.rect(3, 18, 12, 24, yl[4])
    c.hline(3, 12, 18, yl[5])
    # Sponsor shop/clinic pixel lettering inside yellow ad plate (red + dark ink)
    c.hline(4, 6, 20, rd[2])
    c.set(8, 20, kr[1])
    c.set(10, 20, kr[1])
    c.set(11, 20, kr[1])
    c.hline(4, 11, 22, kr[1])
    c.set(6, 22, yl[4])
    c.set(9, 22, yl[4])

    # Tiny red hydrant indicator arrow plaque at y=28..31
    c.rect(5, 28, 10, 30, wh[5])
    c.hline(6, 9, 29, rd[3])
    c.hline(7, 8, 30, rd[3])

    return c.img


# ==============================================================================
# 10. jp-j02-rail-signal-3 (32x64, 2x4, Form-Class C)
# Classic Japanese local-line steel 3-aspect railway signal mast glowing crisp
# emerald-green aspect beside a tiny white kilometer distance post.
# ==============================================================================
def gen_rail_signal_3() -> Image.Image:
    c = Canvas(32, 64)
    st = PAL["steel"]
    cn = PAL["concrete"]
    kr = PAL["kuro"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    gr = PAL["green"]
    tl = PAL["teal"]
    rd = PAL["red"]
    yl = PAL["yellow"]

    # Ground shadows for both the signal mast foundation and the white kilometer post
    draw_ground_shadow(c, 8, 58, 13, 5)
    draw_ground_shadow(c, 22, 58, 8, 4)

    # Steel maintenance ladder climbing up left side of signal mast (x=6..9, y=13..53)
    c.vline(6, 13, 53, kr[2])
    c.vline(9, 13, 53, kr[1])
    for ry in range(15, 53, 4):
        c.hline(6, 9, ry, st[3])
    # Top curved ladder safety hoop connecting to mast
    c.hline(7, 10, 12, kr[3])

    # Main Railway Signal Steel Mast (x=10..14, y=22..53)
    for y in range(22, 54):
        c.set(10, y, st[0])
        c.set(11, y, st[5])
        c.set(12, y, st[4])
        c.set(13, y, st[2])
        c.set(14, y, st[0])
    # Black cabling conduit running down right side of mast
    c.vline(15, 24, 52, kr[1])

    # Small steel maintenance platform grating & handrail under signal head (x=7..17, y=25..28)
    c.hline(7, 17, 25, st[5])
    c.vline(7, 25, 28, st[3])
    c.vline(17, 25, 28, st[2])
    c.hline(7, 17, 28, st[4])
    c.hline(8, 16, 29, kr[1])

    # Trackside grey relay/junction cabinet mounted on lower mast (器具箱, x=9..16, y=38..47)
    # 3/4 Top face (3px) + Front door face
    c.rect(9, 38, 16, 47, st[0])
    c.hline(10, 15, 38, cw[4])
    c.hline(10, 15, 39, st[5])
    c.hline(10, 15, 40, st[2])  # eave edge
    c.rect(10, 41, 15, 46, st[4])
    c.vline(15, 41, 46, st[3])
    c.set(14, 44, yl[4])  # tiny brass padlock

    # 3/4 Square Concrete Foundation Pedestal (x=8..16, y=52..60)
    c.rect(8, 52, 16, 60, cn[0])
    c.hline(9, 15, 52, cn[6])
    c.hline(9, 15, 53, cn[5])
    c.hline(9, 15, 54, cn[4])
    c.rect(9, 55, 15, 59, cn[3])
    c.vline(9, 55, 59, cn[4])
    c.vline(15, 55, 59, cn[2])

    # 3-Aspect Stadium-Shaped Black Signal Target Head (3灯式色灯信号機, x=7..17, y=2..23)
    # Rounded stadium plate silhouette with subtle white/silver outer safety rim highlight
    for y in range(2, 24):
        for x in range(7, 18):
            if y in (2, 23) and x in (7, 8, 16, 17):
                continue
            if y in (3, 22) and x in (7, 17):
                continue
            is_edge = (
                x in (7, 17)
                or y in (2, 23)
                or (y in (3, 22) and x in (8, 16))
            )
            c.set(x, y, kr[3] if is_edge else kr[1])

    # Subtle emerald glow halo around the active TOP green aspect (center ~(12, 7))
    for gy, gx_list in [
        (3, [10, 11, 12, 13, 14]),
        (4, [9, 15]),
        (7, [6, 18]),
        (8, [6, 18]),
    ]:
        for gx in gx_list:
            c.set(gx, gy, tl[3])

    # Three hooded signal aspects (Japanese JR standard top-to-bottom: Green -> Yellow -> Red)
    # 1) TOP ASPECT — CRISP EMERALD-GREEN LIT! (y=4..9, x=10..14)
    c.hline(10, 14, 4, kr[0])  # protruding 3/4 hood visor top
    c.set(9, 5, kr[0])
    c.set(15, 5, kr[0])
    c.hline(10, 14, 5, tl[4])  # emerald reflection under visor
    c.rect(10, 6, 14, 8, gr[4])
    c.set(10, 6, gr[5])
    c.set(11, 6, wh[6])  # crisp brilliant specular hot core!
    c.set(12, 6, gr[5])
    c.set(11, 7, gr[5])
    c.set(12, 7, wh[6])
    c.set(13, 7, gr[4])
    c.set(14, 8, tl[3])
    c.hline(11, 13, 9, gr[3])

    # 2) MIDDLE ASPECT — UNLIT AMBER/YELLOW (y=10..15, x=10..14)
    c.hline(10, 14, 10, kr[0])  # hood visor
    c.set(9, 11, kr[0])
    c.set(15, 11, kr[0])
    c.rect(10, 11, 14, 14, kr[0])
    c.rect(11, 12, 13, 14, yl[0])
    c.set(11, 12, yl[1])  # subtle glass lens reflection

    # 3) BOTTOM ASPECT — UNLIT RED (y=16..21, x=10..14)
    c.hline(10, 14, 16, kr[0])  # hood visor
    c.set(9, 17, kr[0])
    c.set(15, 17, kr[0])
    c.rect(10, 17, 14, 20, kr[0])
    c.rect(11, 18, 13, 20, rd[0])
    c.set(11, 18, rd[1])  # subtle dark ruby lens glint

    # Tiny White Kilometer Distance Post (距離標 / キロポスト) beside mast at x=22..26, y=42..59
    # Iconic pitched black-cap white square post with vertical black digits + ballast stones
    # Ballast stones around post base (y=57..60)
    c.rect(21, 58, 27, 60, PAL["stone"][2])
    c.set(21, 58, PAL["stone"][4])
    c.set(23, 59, PAL["stone"][5])
    c.set(26, 58, PAL["stone"][3])
    c.hline(21, 27, 60, PAL["stone"][0])

    # White square post body (x=22..26, y=45..58)
    for y in range(45, 59):
        c.set(22, y, cw[1])
        c.set(23, y, wh[6])
        c.set(24, y, wh[6])
        c.set(25, y, cw[4])
        c.set(26, y, cw[0])

    # Pitched 3/4 black cap at top of kilometer post (y=42..45)
    c.hline(23, 25, 42, kr[2])
    c.hline(22, 26, 43, kr[3])
    c.set(23, 43, kr[4])
    c.hline(22, 26, 44, kr[1])

    # Crisp black vertical kilometer digits on white post face
    # Top digit '8' / '2' block (y=47..50)
    c.hline(23, 24, 47, kr[1])
    c.set(24, 48, kr[1])
    c.hline(23, 24, 49, kr[1])
    c.set(23, 50, kr[1])
    # Bottom digit '5' / '0' block (y=52..55)
    c.hline(23, 24, 52, kr[1])
    c.set(23, 53, kr[1])
    c.set(24, 54, kr[1])
    c.hline(23, 24, 55, kr[1])

    return c.img


SPRITES: list[tuple[str, str, callable]] = [
    ("jp-j02-pole-wood-retro", "2x4 (32x64)", gen_pole_wood_retro),
    ("jp-j02-pole-conc-trans", "2x4 (32x64)", gen_pole_conc_trans),
    ("jp-j02-pole-overgrown", "2x4 (32x64)", gen_pole_overgrown),
    ("jp-j02-pole-cat-flyer", "2x4 (32x64)", gen_pole_cat_flyer),
    ("jp-j02-lamp-showa-cap", "1x4 (16x64)", gen_lamp_showa_cap),
    ("jp-j02-lamp-moth-night", "2x4 (32x64)", gen_lamp_moth_night),
    ("jp-j02-lamp-rusty-alley", "1x4 (16x64)", gen_lamp_rusty_alley),
    ("jp-j02-lamp-sodium-or", "2x4 (32x64)", gen_lamp_sodium_or),
    ("jp-j02-fire-hydrant-sign", "1x3 (16x48)", gen_fire_hydrant_sign),
    ("jp-j02-rail-signal-3", "2x4 (32x64)", gen_rail_signal_3),
]


def build_preview_4x(generated: list[tuple[str, str, Image.Image]]) -> None:
    """Render labeled 4x nearest-neighbor QA contact sheet (2 rows x 5 cols)."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 210
    cell_h = 340
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02_B07 - Japanese Rural Utility Poles, Streetlamps & Rail Signal (4x Nearest-Neighbor QA)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, dim_label, img) in enumerate(generated):
        r = idx // cols
        col_i = idx % cols
        cx0 = pad + col_i * cell_w
        cy0 = header_h + pad + r * cell_h

        # Card box
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(38, 38, 52, 255),
            outline=(76, 78, 98, 255),
            width=1,
        )

        # Scaled sprite stage with 16px*4 (=64px) tile grid checkerboard
        sw, sh = img.width * scale, img.height * scale
        sx = cx0 + (cell_w - sw) // 2
        sy = cy0 + 20 + (264 - sh) // 2

        for ty in range(0, sh, 16 * scale):
            for tx in range(0, sw, 16 * scale):
                even = ((tx // (16 * scale)) + (ty // (16 * scale))) % 2 == 0
                bg = (58, 62, 76, 255) if even else (50, 54, 68, 255)
                draw.rectangle(
                    [sx + tx, sy + ty, sx + min(tx + 16 * scale, sw) - 1, sy + min(ty + 16 * scale, sh) - 1],
                    fill=bg,
                )

        # Frame around exact pixel bounding grid
        draw.rectangle([sx - 1, sy - 1, sx + sw, sy + sh], outline=(110, 120, 145, 255), width=1)

        up = img.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

        # Labels
        short_name = name.replace("jp-j02-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 44), f"{idx + 1}. {short_name}", fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 26), f"{dim_label} | Class C", fill=(164, 172, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, Image.Image]] = []
    for name, dim_label, fn in SPRITES:
        img = fn()
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        generated.append((name, dim_label, img))
        print(f"Saved {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(generated)
    print(f"Saved 4x QA preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
