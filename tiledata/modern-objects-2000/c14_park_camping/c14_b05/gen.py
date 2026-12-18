#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b05 (캠핑 불멍 화로대·바비큐·장작·장비 10종)
Blank-slate 1-Pass object-gen-v2 pixel art generator.

Craft & QA rules enforced:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Strict binary alpha 0 or 255 (av=0)
- Zero #000000 pure-black pixels (0px); material-colored ramp[0] contours
- Form-Class A/C 3/4 orthographic physical depth with warm firelight glow,
  seasoned cast-iron sheen, and split silver-birch / oak wood textures.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
CATEGORY_DIR = BATCH_DIR.parent
REPO_ROOT = CATEGORY_DIR.parents[2]

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = CATEGORY_DIR / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def _hex_to_rgba(hx: str) -> RGBA:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


def load_palette() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [_hex_to_rgba(c) for c in cols] for name, cols in raw["ramps"].items()}


PAL = load_palette()


class Canvas:
    """Strict integer pixel canvas with zero anti-aliasing and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c14-camp-firepit-log (2x2 = 32x32, Form-Class C)
#    Black cast-iron tripod camping firepit blazing with bright orange-gold
#    flames, glowing embers, and stacked firewood
# ---------------------------------------------------------------------------
def gen_camp_firepit_log() -> Image.Image:
    cv = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    wh = PAL["white"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    rt = PAL["rooftile"]

    # Ground contact shadow + warm firelight amber reflection flecks on dark ground
    cv.ellipse_fill(16.0, 27.5, 11.5, 2.5, pv[0])
    cv.p(11, 27, rt[2])
    cv.p(14, 28, or_r[2])
    cv.p(17, 27, rd[2])

    # Back tripod leg (higher y=22..25, darker for 3/4 depth)
    cv.vline(15, 22, 25, kr[1])
    cv.vline(16, 22, 25, kr[0])

    # Pair of staggered split firewood logs resting beside right tripod foot (x=18..27, y=25..29)
    # Bottom oak split log (x=18..26, y=27..29)
    cv.rect(19, 27, 26, 29, wd[3])
    cv.hline(19, 26, 27, cd[4])
    cv.hline(19, 26, 29, dw[1])
    cv.rect(18, 27, 19, 28, cd[5])   # golden cut end-grain
    cv.p(18, 27, cr[5])
    # Top angled silver-birch split log (x=20..27, y=25..27)
    cv.rect(21, 25, 27, 26, wh[5])
    cv.hline(21, 27, 26, cr[3])
    cv.p(23, 25, kr[2])              # birch bark lenticel
    cv.p(25, 26, kr[2])
    cv.rect(20, 25, 21, 26, cr[5])   # birch cut end-grain
    cv.p(20, 26, cd[4])

    # Cast-Iron 3/4 Round Fire Bowl (x=4..27, y=13..24)
    # Lower curved bowl belly (y=16..24)
    cv.ellipse_fill(15.5, 19.2, 11.2, 5.0, kr[2])
    cv.ellipse_fill(16.2, 19.8, 10.5, 4.4, kr[1])
    # Outer dark cast-iron bottom contour
    for x in range(7, 25):
        yb = 24 if 10 <= x <= 21 else (23 if 8 <= x <= 23 else 22)
        cv.p(x, yb, kr[0])
    cv.vline(4, 16, 19, kr[1])
    cv.vline(27, 16, 19, kr[0])
    # Cast-iron side ring handles (left x=2..3, right x=28..29 at y=17..19)
    cv.rect(2, 17, 3, 19, kr[3])
    cv.p(3, 18, pv[0])
    cv.rect(28, 17, 29, 19, kr[2])
    cv.p(28, 18, kr[0])

    # Decorative diamond air-draft cutouts on front steel bowl wall glowing red-hot!
    for vx in (9, 13, 18, 22):
        cv.p(vx, 21, or_r[4] if vx in (13, 18) else rd[3])
        cv.p(vx + 1, 21, yl[4] if vx == 13 else or_r[3])
        cv.p(vx, 22, rd[2])

    # 3/4 Open Top Oval Rim of Fire Bowl (x=4..27, y=13..19 -> 7px deep ellipse!)
    cv.ellipse_fill(15.5, 16.2, 11.5, 3.2, kr[3])
    cv.ellipse_fill(15.5, 16.4, 10.0, 2.3, dw[1])  # deep firebed interior
    # Warm firelight reflection on back-inner steel lip (y=14..15)
    cv.hline(9, 22, 14, or_r[2])
    cv.hline(11, 20, 14, or_r[3])
    # Front metallic cast-iron rolled rim highlight (y=19..20)
    for x in range(6, 26):
        ry = 19 if 9 <= x <= 22 else 18
        cv.p(x, ry, kr[5] if x < 16 else kr[4])
        cv.p(x, ry + 1, kr[1])

    # Front two angled cast-iron tripod legs (front-left x=6..9, front-right x=22..25, y=21..29)
    # Front-left leg (sunlit & fire-lit)
    cv.line(9, 22, 6, 29, kr[3])
    cv.line(10, 22, 7, 29, kr[1])
    cv.p(8, 24, or_r[2])
    cv.p(6, 29, kr[4])
    # Front-right leg
    cv.line(22, 22, 25, 29, kr[2])
    cv.line(23, 22, 26, 29, kr[0])
    cv.p(23, 24, rd[2])

    # Glowing Ember & Coal Bed inside Bowl (x=7..24, y=15..18)
    cv.hline(7, 24, 17, rd[2])
    cv.hline(8, 23, 16, rd[3])
    for ex, ey, col in [
        (9, 17, or_r[4]), (11, 17, yl[4]), (14, 18, or_r[5]),
        (17, 17, yl[4]), (20, 17, or_r[4]), (22, 16, rd[4]),
        (12, 16, yl[5]), (19, 18, or_r[3]),
    ]:
        cv.p(ex, ey, col)

    # Stacked Split Birch & Charred Oak Logs Crossed in Teepee Formation (y=11..18)
    # Left angled split birch log (x=7..15, y=12..17)
    cv.line(7, 16, 14, 12, wh[5])
    cv.line(8, 17, 15, 13, cr[4])
    cv.line(8, 18, 15, 14, dw[2])
    cv.p(9, 15, kr[2])  # birch bark mark
    cv.p(11, 14, kr[1])
    cv.p(7, 16, cd[5])  # cut log end
    # Right angled charred oak log with glowing ember cracks (x=16..24, y=12..17)
    cv.line(24, 16, 17, 12, cd[4])
    cv.line(23, 17, 16, 13, wd[2])
    cv.line(23, 18, 16, 14, dw[1])
    cv.p(24, 16, cd[5])
    cv.p(20, 15, or_r[4])  # glowing ember crack
    cv.p(18, 14, yl[4])

    # Blazing Multi-Tongue Campfire Flames (x=9..22, y=2..16)
    # Subtle warm smoke wisps at very top
    cv.p(13, 1, pv[3])
    cv.p(18, 2, pv[2])
    # Outer crimson-red & deep orange flame silhouette
    flame_outer = [
        (15, 3), (14, 4), (15, 4), (16, 5),
        (11, 6), (14, 5), (15, 5), (19, 6),
        (10, 7), (11, 7), (13, 6), (16, 6), (19, 7), (20, 8),
        (10, 8), (12, 7), (17, 7), (18, 8), (21, 9),
    ]
    for fx, fy in flame_outer:
        cv.p(fx, fy, rd[3] if fy < 6 else or_r[2])
    cv.rect(10, 9, 21, 14, or_r[3])
    cv.rect(9, 11, 22, 14, rd[3])
    # Carve lively flame notches on upper sides so it's organic tongues, never boxy
    cv.p(12, 6, (0, 0, 0, 0))
    cv.p(18, 6, (0, 0, 0, 0))
    cv.p(10, 9, rd[3])
    cv.p(21, 9, (0, 0, 0, 0))
    cv.p(21, 10, rd[3])
    cv.p(22, 11, (0, 0, 0, 0))
    cv.p(9, 11, (0, 0, 0, 0))

    # Bright orange-amber middle flame tongues
    cv.rect(11, 10, 20, 14, or_r[4])
    for fx, fy in [
        (15, 5), (14, 6), (15, 6), (11, 8), (13, 7), (14, 7), (15, 7), (16, 7), (19, 8),
        (11, 9), (12, 8), (13, 8), (14, 8), (15, 8), (16, 8), (17, 9), (19, 9), (20, 10),
    ]:
        cv.p(fx, fy, or_r[4] if fy < 8 else or_r[5])

    # Radiant golden-yellow inner flame tongues
    cv.rect(12, 11, 19, 14, yl[4])
    for fx, fy in [
        (15, 7), (14, 8), (15, 8), (13, 9), (14, 9), (15, 9), (16, 9), (19, 10),
        (12, 10), (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10),
    ]:
        cv.p(fx, fy, yl[4])

    # White-hot blazing core at heart of fire (y=11..15)
    for fx, fy in [
        (15, 9), (14, 10), (15, 10),
        (13, 11), (14, 11), (15, 11), (16, 11), (17, 12),
        (13, 12), (14, 12), (15, 12), (16, 12),
        (14, 13), (15, 13), (16, 13), (15, 14),
    ]:
        cv.p(fx, fy, wh[6] if (14 <= fx <= 15 and 11 <= fy <= 13) else yl[5])

    # Floating glowing sparks
    cv.p(9, 4, or_r[4])
    cv.p(17, 3, yl[5])
    cv.p(22, 6, or_r[5])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c14-camp-bbq-weber (2x2 = 32x32, Form-Class C)
#    Classic glossy-black kettle charcoal BBQ grill with open lid revealing
#    sizzling steaks, sausages, corn, and smoke
# ---------------------------------------------------------------------------
def gen_camp_bbq_weber() -> Image.Image:
    cv = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    br = PAL["brick"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    fl = PAL["foliage"]

    # Ground contact shadow
    cv.ellipse_fill(15.5, 28.0, 10.5, 2.3, pv[0])

    # Lower tripod legs, wire triangle rack & silver ash catcher pan (y=21..30)
    # Rear leg (x=14..15, y=21..26, higher for 3/4 depth)
    cv.vline(14, 21, 26, st[3])
    cv.vline(15, 21, 26, st[1])
    # Wire triangle lower brace (y=26)
    cv.line(8, 27, 14, 25, st[3])
    cv.line(21, 27, 15, 25, st[2])
    cv.hline(8, 21, 27, st[4])
    # Silver circular ash catcher dish (x=11..18, y=25..27)
    cv.rect(11, 25, 18, 26, st[4])
    cv.hline(12, 17, 25, st[6])
    cv.hline(12, 17, 27, st[2])
    # Warm ash fleck on dish
    cv.p(14, 25, or_r[3])

    # Front-left chrome leg (x=7..10, y=21..29) + wheel
    cv.line(10, 21, 7, 28, st[5])
    cv.line(11, 21, 8, 28, st[2])
    # Wheel on front-left
    cv.rect(5, 27, 7, 30, kr[1])
    cv.p(5, 27, kr[3])
    cv.p(6, 28, wh[5])  # white wheel hubcap
    cv.p(6, 29, st[4])

    # Front-right chrome leg (x=19..23, y=21..29) + wheel
    cv.line(19, 21, 22, 28, st[4])
    cv.line(20, 21, 23, 28, st[1])
    # Wheel on front-right
    cv.rect(22, 27, 24, 30, kr[0])
    cv.p(22, 27, kr[2])
    cv.p(23, 28, wh[5])
    cv.p(23, 29, st[3])

    # Open Glossy-Black Kettle Dome Lid hooked at back-right (x=12..29, y=2..12)
    cv.ellipse_fill(21.0, 7.5, 8.0, 5.0, kr[2])
    cv.ellipse_fill(21.5, 8.0, 7.2, 4.3, kr[1])
    # Dome outer contour
    for x in range(15, 28):
        yt = 2 if 18 <= x <= 24 else (3 if 16 <= x <= 26 else 4)
        cv.p(x, yt, kr[1])
    cv.vline(29, 6, 9, kr[0])
    # Crisp glossy porcelain-black specular reflection arc on upper-left of dome lid!
    cv.hline(16, 21, 4, kr[5])
    cv.hline(15, 18, 5, kr[6])
    cv.p(17, 4, wh[5])
    # Aluminum rotary 4-hole damper vent disc on lid (x=23..25, y=4..5)
    cv.rect(23, 4, 25, 5, st[5])
    cv.p(24, 4, wh[6])
    cv.p(24, 5, kr[1])
    # Lid top heat-shield handle (x=19..23, y=1..2) & steel rim hook connecting lid to bowl
    cv.hline(19, 22, 1, st[5])
    cv.p(19, 2, st[3])
    cv.p(22, 2, st[3])
    cv.hline(15, 27, 11, st[3])    # open lid lower steel lip
    cv.rect(23, 11, 25, 13, st[4]) # hinge bracket hooked onto kettle rim

    # Main 3/4 Kettle Grill Lower Hemisphere Bowl (x=4..25, y=11..22)
    cv.ellipse_fill(14.5, 16.5, 10.5, 5.8, kr[1])
    # Bottom bowl contour
    for x in range(7, 23):
        yb = 22 if 10 <= x <= 19 else 21
        cv.p(x, yb, kr[0])
    cv.vline(4, 13, 17, kr[1])
    cv.vline(25, 13, 17, kr[0])
    # Glossy black enamel specular sheen on front-left curve of kettle bowl (x=6..11, y=17..20)
    cv.line(6, 17, 9, 20, kr[5])
    cv.line(7, 18, 11, 20, kr[4])
    cv.p(7, 18, wh[5])
    cv.hline(12, 18, 21, kr[2])

    # Front grey/silver kettle bowl handle (x=12..17, y=18..19)
    cv.hline(12, 17, 18, st[5])
    cv.hline(13, 16, 19, kr[3])

    # Hanging stainless BBQ tongs on left rim hook (x=2..4, y=14..22)
    cv.p(3, 14, st[5])
    cv.vline(2, 15, 21, st[4])
    cv.vline(3, 15, 17, kr[2])  # red/dark grip
    cv.vline(4, 18, 21, st[3])
    cv.p(2, 22, st[5])
    cv.p(4, 22, st[4])

    # 3/4 Oval Open Cooking Grate & Glowing Charcoal Bed (x=4..25, y=10..17 -> 8px tall ellipse!)
    cv.ellipse_fill(14.5, 13.5, 10.2, 3.6, st[4])  # outer steel rim
    cv.ellipse_fill(14.5, 13.6, 9.2, 2.9, dw[0])   # dark charcoal interior
    # Glowing red-orange coals peeking from beneath grill bars
    for cx, cy, cc in [
        (8, 14, rd[3]), (10, 13, or_r[4]), (12, 15, rd[4]), (14, 14, yl[4]),
        (16, 13, or_r[4]), (18, 15, or_r[3]), (20, 14, rd[3]), (15, 12, rd[3]),
    ]:
        cv.p(cx, cy, cc)
    # Chrome grill grate bars across the 3/4 oval
    for gy in (11, 13, 15):
        x_span = 7 if gy in (11, 15) else 9
        cv.hline(15 - x_span, 14 + x_span, gy, st[4])

    # Mouth-watering Food Sizzling on the 3/4 Grate!
    # 1) Juicy seared T-bone / Ribeye Steak on left (x=6..12, y=12..14)
    cv.rect(7, 12, 12, 14, br[3])
    cv.hline(7, 11, 12, br[5])
    cv.p(6, 13, cr[5])   # creamy fat cap edge
    cv.p(8, 13, dw[1])   # char grill sear mark 1
    cv.p(10, 13, dw[1])  # char grill sear mark 2
    cv.p(11, 14, br[2])

    # 2) Twin plump sizzling sausages on right (x=15..22, y=11..14)
    cv.hline(15, 20, 11, rd[4])
    cv.hline(15, 20, 12, rd[3])
    cv.p(16, 11, or_r[5])  # juicy highlight
    cv.p(18, 12, dw[1])    # grill mark
    cv.hline(16, 22, 13, rd[4])
    cv.hline(16, 22, 14, br[2])
    cv.p(18, 13, or_r[5])
    cv.p(20, 13, dw[1])

    # 3) Golden roasted sweet corn-on-the-cob at front-center (x=9..16, y=15..16)
    cv.hline(10, 15, 15, yl[4])
    cv.hline(10, 15, 16, or_r[4])
    cv.p(11, 15, yl[5])
    cv.p(13, 15, or_r[3])  # charred kernel
    cv.p(15, 15, yl[5])
    cv.p(9, 15, fl[4])     # green husk tip
    cv.p(9, 16, fl[3])

    # Front chrome bowl rim highlight (y=17)
    cv.hline(8, 21, 17, st[6])
    cv.p(6, 16, st[5])
    cv.p(7, 16, st[5])
    cv.p(22, 16, st[4])
    cv.p(23, 16, st[4])

    # Savory white BBQ smoke curls rising above steak & sausages (y=4..9)
    for sx, sy, sc in [
        (8, 9, cw[4]), (8, 8, cw[5]), (9, 7, cw[4]), (9, 6, cw[3]),
        (12, 8, cw[4]), (12, 7, cw[5]), (11, 6, cw[4]), (11, 5, cw[3]),
    ]:
        cv.p(sx, sy, sc)

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c14-camp-kitchen-tbl (3x2 = 48x32, Form-Class A)
#    Folding outdoor camping kitchen unit with dual-burner gas stove,
#    cast-iron skillet, hanging ladle rack, and wash basin
# ---------------------------------------------------------------------------
def gen_camp_kitchen_tbl() -> Image.Image:
    cv = Canvas(48, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    cr = PAL["cream"]
    sw = PAL["straw"]
    ms = PAL["moss"]
    tl = PAL["teal"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    wh = PAL["white"]

    # Ground contact shadow across full 3-tile width (shifted bottom-right)
    cv.rect(4, 28, 45, 30, pv[0])
    cv.hline(5, 44, 27, pv[1])

    # Rear Elevated Utensil & Lantern Hanging Gantry Frame (x=6..25, y=1..9)
    cv.vline(6, 2, 9, kr[2])
    cv.vline(25, 2, 9, kr[1])
    cv.hline(6, 25, 1, kr[3])
    cv.hline(7, 24, 2, kr[1])
    # Hanging stainless ladle (x=8..9, y=2..6)
    cv.vline(8, 2, 4, st[5])
    cv.rect(8, 5, 9, 6, st[6])
    # Hanging slotted spatula (x=11..12, y=2..6)
    cv.vline(11, 2, 4, st[4])
    cv.rect(11, 5, 12, 6, st[5])
    # Hanging red enamel camp mug / sierra cup (x=14..16, y=3..5 -> clear air gap above pot!)
    cv.p(15, 2, st[4])
    cv.rect(14, 3, 16, 5, rd[4])
    cv.hline(14, 16, 3, wh[5])
    # Hanging mini teal kitchen towel on right hook (x=23..24, y=3..6)
    cv.rect(23, 3, 24, 6, tl[4])
    cv.hline(23, 24, 3, wh[6])

    # =========================================================================
    # CLASS A TOP PLANE (y=8..15 -> 8px deep strict parallel rectangular top!)
    # Left Bay (x=3..27): Slatted Birch/Bamboo Worktop + Dual-Burner Gas Stove
    # Right Bay (x=28..44): Aluminum Frame + Blue Collapsible Wash Basin
    # =========================================================================
    # Left Bay Birch-Wood Tabletop (x=3..27, y=8..15)
    cv.rect(3, 8, 27, 15, cd[5])
    cv.hline(3, 27, 8, wd[2])     # rear edge contour
    cv.vline(3, 8, 28, wd[1])     # strict vertical left outer edge!
    # Slatted birch plank seams across top plane
    for py in (10, 12, 14):
        cv.hline(4, 27, py, cd[4])
    cv.hline(4, 26, 9, cr[5])     # sunlit birch top highlight

    # Right Bay Brushed-Aluminum Tabletop & Inset Wash Basin (x=28..44, y=9..15)
    cv.rect(28, 9, 44, 15, st[5])
    cv.hline(28, 44, 9, st[2])    # rear rail
    cv.vline(44, 9, 29, st[1])    # strict vertical right outer edge!
    # Inset collapsible cobalt-blue camp sink basin (x=30..39, y=10..14)
    cv.box(30, 10, 39, 14, gl[5], bl[3])
    cv.hline(31, 38, 11, bl[4])
    cv.p(32, 12, wh[6])           # sparkling water highlight
    cv.p(35, 13, gl[6])
    cv.p(37, 11, wh[5])           # soap suds bubble
    # Mini wood prep board + red tomato on far-right of sink counter (x=40..43, y=10..14)
    cv.rect(40, 10, 43, 14, cd[5])
    cv.rect(41, 11, 42, 12, rd[4])
    cv.p(41, 11, rd[5])

    # Dual-Burner Camp Gas Stove sitting atop Left Worktop (x=5..24, y=6..14)
    # Fold-up mint-teal steel windshields on back & sides (y=6..12)
    cv.hline(6, 23, 6, tl[2])
    cv.rect(6, 7, 23, 8, tl[3])
    cv.vline(5, 7, 13, tl[2])
    cv.vline(24, 7, 13, tl[1])
    # Stainless steel burner drip deck (x=6..23, y=8..12)
    cv.rect(6, 8, 23, 12, st[5])
    cv.hline(6, 23, 8, st[6])
    # Front mint-teal stove control fascia (x=5..24, y=13..14) with rotary knobs!
    cv.rect(5, 13, 24, 14, tl[3])
    cv.hline(6, 23, 13, tl[4])
    cv.p(9, 14, kr[1])   # left burner knob
    cv.p(10, 14, rd[4])  # piezo igniter button
    cv.p(15, 14, wh[6])  # brand badge
    cv.p(20, 14, kr[1])  # right burner knob

    # Left Burner: Seasoned Black Cast-Iron Skillet with Sizzling Egg & Bacon (x=7..14, y=7..12)
    cv.ellipse_fill(10.5, 9.8, 3.6, 2.3, kr[2])
    cv.ellipse_fill(10.5, 9.8, 2.7, 1.6, kr[1])
    cv.hline(8, 12, 12, kr[4])     # skillet front rim sheen
    cv.line(6, 12, 4, 13, kr[2])   # skillet handle pointing front-left
    # Sunny-side-up fried egg + bacon strip inside skillet!
    cv.rect(9, 9, 11, 10, wh[6])
    cv.p(10, 9, yl[4])             # golden egg yolk
    cv.hline(11, 12, 10, rd[4])    # sizzling bacon strip

    # Right Burner: Blue Gas Flame Ring + Gleaming Stainless Camp Pot (x=16..22, y=6..12)
    cv.hline(17, 21, 11, gl[6])    # glowing blue gas burner ring
    cv.p(16, 11, bl[4])
    cv.p(22, 11, bl[4])
    # Stainless camp pot with lid (x=17..22, y=6..10)
    cv.rect(17, 7, 21, 10, st[4])
    cv.vline(18, 7, 10, st[6])     # bright cylindrical highlight
    cv.vline(21, 7, 10, st[2])
    cv.hline(17, 21, 6, st[5])     # pot lid
    cv.p(19, 5, kr[2])             # black lid knob
    cv.p(22, 8, kr[2])             # side handle

    # Crisp 1px Front Tabletop Edge (y=15) + 1px Eave Shadow (y=16)
    cv.hline(4, 27, 15, cr[5])
    cv.hline(28, 43, 15, st[6])
    cv.hline(4, 27, 16, wd[0])
    cv.hline(28, 43, 16, kr[0])

    # =========================================================================
    # FRONT VERTICAL FACE (y=17..28) — Strict Vertical Parallel Edges!
    # =========================================================================
    # Left Pantry Zippered Olive/Khaki Fabric Storage Cabinet (x=3..27, y=17..28)
    cv.rect(4, 17, 26, 27, ms[2])
    cv.vline(27, 8, 28, kr[1])     # vertical divider column
    cv.hline(3, 27, 28, kr[1])
    # Tan piping trim around twin zippered mesh pantry doors (x=5..14 and x=16..25, y=18..26)
    for dx0, dx1 in ((5, 14), (16, 25)):
        cv.box(dx0, 18, dx1, 26, kr[1], sw[4])
        # Subtle mesh dot grid + stored supplies visible inside dark mesh window
        for my in range(19, 26, 2):
            for mx in range(dx0 + 1, dx1, 2):
                cv.p(mx, my, kr[2])
    # Stored items glimpsed inside left/right pantry shelves
    cv.rect(7, 22, 9, 25, yl[4])    # yellow butane gas canister pack
    cv.p(8, 21, rd[4])
    cv.rect(11, 23, 13, 25, wh[5])  # stacked white plates
    cv.rect(18, 22, 21, 25, cd[4])  # wooden snack box
    cv.rect(22, 21, 24, 25, tl[3])  # teal Bottle
    # Cabinet stub feet (y=28..29)
    cv.rect(4, 28, 5, 29, kr[1])
    cv.rect(25, 28, 26, 29, kr[1])

    # Right Open Aluminum Leg Frame & Lower Wire Gear Shelf (x=28..44, y=17..29)
    # Rear legs (inset & darker for 3/4 depth)
    cv.vline(30, 17, 27, st[2])
    cv.vline(41, 17, 27, st[2])
    # Lower slatted aluminum storage shelf (x=29..43, y=23..25)
    cv.hline(29, 43, 23, st[4])
    cv.hline(29, 43, 24, st[5])
    cv.hline(29, 43, 25, st[2])
    # Gear on lower shelf: twin red/gold gas canisters + olive folding crate (y=19..23)
    cv.rect(31, 20, 32, 23, or_r[4])
    cv.p(31, 19, rd[4])
    cv.rect(33, 20, 34, 23, or_r[3])
    cv.p(33, 19, rd[4])
    cv.box(36, 19, 41, 23, sw[3], ms[1])
    cv.hline(37, 40, 19, sw[4])

    # Front bright aluminum vertical legs & crossed side brace
    cv.vline(28, 16, 29, st[5])
    cv.vline(29, 16, 29, st[2])
    cv.vline(43, 16, 29, st[5])
    cv.vline(44, 16, 29, st[1])
    cv.p(28, 29, kr[1])
    cv.p(43, 29, kr[1])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c14-camp-cooler-ice (2x2 = 32x32, Form-Class A)
#    Rugged tan heavy-duty rotomolded camp cooler chest paired with a
#    classic stainless-and-teal insulated water jug
# ---------------------------------------------------------------------------
def gen_camp_cooler_ice() -> Image.Image:
    cv = Canvas(32, 32)
    cr = PAL["cream"]
    sw = PAL["straw"]
    sl = PAL["soil"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    tl = PAL["teal"]
    rd = PAL["red"]
    wh = PAL["white"]
    gl = PAL["glass"]
    pv = PAL["pavement"]

    # Ground contact shadow under cooler & water jug stand
    cv.rect(3, 27, 30, 29, pv[0])
    cv.hline(4, 29, 30, pv[0])

    # =========================================================================
    # RIGHT / SLIGHTLY SET-BACK: Insulated Teal & Stainless Camp Water Jug
    # on a compact wooden stand (x=19..30, y=4..28) — Class A Cylinder Ellipse Cap!
    # =========================================================================
    # Low crossed birch-wood jug stand legs (x=20..29, y=23..28)
    cv.rect(20, 23, 29, 24, cd[4])
    cv.vline(21, 24, 28, cd[5])
    cv.vline(22, 24, 28, wd[2])
    cv.vline(27, 24, 28, cd[4])
    cv.vline(28, 24, 28, wd[1])

    # Cylindrical Water Jug Body (x=20..29, y=8..23)
    # Upper teal insulated jacket (y=9..17) with smooth left-to-right cylindrical shading
    for y in range(9, 18):
        cv.p(20, y, tl[1])
        cv.p(21, y, tl[4])
        cv.p(22, y, tl[5])  # bright cylindrical specular column
        cv.p(23, y, tl[4])
        cv.p(24, y, tl[3])
        cv.p(25, y, tl[3])
        cv.p(26, y, tl[2])
        cv.p(27, y, tl[2])
        cv.p(28, y, tl[1])
        cv.p(29, y, tl[0])

    # Lower brushed stainless-steel band (y=18..22)
    for y in range(18, 23):
        cv.p(20, y, st[1])
        cv.p(21, y, st[5])
        cv.p(22, y, st[6])
        cv.p(23, y, st[5])
        cv.p(24, y, st[4])
        cv.p(25, y, st[4])
        cv.p(26, y, st[3])
        cv.p(27, y, st[2])
        cv.p(28, y, st[1])
        cv.p(29, y, kr[0])
    cv.hline(21, 28, 23, kr[1])

    # Vintage white diamond mountain badge on teal upper body (x=23..26, y=12..14)
    cv.hline(24, 25, 12, wh[6])
    cv.hline(23, 26, 13, wh[5])
    cv.hline(24, 25, 14, wh[4])
    cv.p(24, 13, tl[2])

    # Push-button spigot dispenser at front-bottom of jug (x=24..26, y=20..23)
    cv.rect(24, 20, 25, 22, wh[5])
    cv.p(24, 19, rd[4])   # red push button
    cv.p(25, 23, gl[6])   # tiny cold water droplet!

    # Class A 3/4 Oval Heavy Clamped Jug Lid Cap (x=20..29, y=5..9 -> 5px tall ellipse!)
    cv.ellipse_fill(24.5, 7.2, 4.8, 2.2, kr[2])
    cv.hline(22, 27, 5, kr[4])
    cv.rect(22, 6, 27, 8, tl[3])
    cv.hline(22, 26, 6, tl[5])
    cv.hline(21, 28, 9, kr[1])
    cv.p(25, 6, wh[5])    # white air-vent button on lid
    # Folding top carry bail handle (x=22..27, y=3..5)
    cv.hline(23, 26, 3, kr[3])
    cv.p(22, 4, kr[2])
    cv.p(27, 4, kr[1])

    # =========================================================================
    # LEFT FOREGROUND: Rugged Desert-Tan Rotomolded Camp Cooler Chest
    # (x=2..21, y=11..28 — strict vertical parallel edges x=2 and x=21!)
    # =========================================================================
    # Class A Top Lid Plane (x=2..21, y=11..17 -> 7px deep parallel rectangle!)
    cv.rect(2, 11, 21, 17, cr[4])
    cv.hline(2, 21, 11, sl[1])     # top rear contour
    cv.vline(2, 11, 28, sl[1])     # strict vertical left wall contour!
    cv.vline(21, 11, 28, sl[0])    # strict vertical right wall contour!
    # Sunlit top bevel & molded recessed lid panel (x=4..19, y=12..16)
    cv.hline(3, 20, 12, cr[6])
    cv.rect(4, 13, 19, 15, cr[5])
    cv.hline(5, 18, 13, cr[3])     # recessed molded groove
    cv.p(5, 15, cr[3])             # molded cup-holder ring left
    cv.p(6, 15, cr[6])

    # Ice-cold crimson soda can & ice cubes resting on right half of cooler lid (x=14..17, y=8..14)
    cv.rect(15, 9, 17, 13, rd[3])
    cv.vline(15, 9, 13, rd[4])
    cv.p(16, 11, wh[6])            # white stripe on cola can
    cv.hline(15, 17, 8, st[6])     # aluminum pull-tab top

    # Crisp 1px Front Lid Edge (y=17) + 1px Under-Lid Seam Shadow (y=18)
    cv.hline(3, 20, 17, cr[6])
    cv.hline(2, 21, 18, sl[1])

    # Front Vertical Rotomolded Cooler Chest Body (x=3..20, y=19..27)
    cv.rect(3, 19, 20, 27, cr[3])
    # Top-left sunlight shading across front chest wall
    cv.rect(3, 19, 15, 25, cr[4])
    cv.vline(3, 19, 26, cr[5])
    cv.vline(20, 19, 27, cr[1])
    cv.hline(3, 20, 27, sl[2])
    cv.hline(2, 21, 28, kr[1])     # heavy non-slip black rubber base feet
    cv.hline(8, 15, 28, pv[0])     # gap between left & right rubber skid feet

    # Twin Heavy-Duty Black Rubber T-Latches (x=6..7 and x=16..17, y=17..22)
    for lx in (6, 16):
        cv.rect(lx, 17, lx + 1, 21, kr[1])
        cv.p(lx, 17, kr[3])
        cv.hline(lx - 1, lx + 2, 21, kr[0])  # T-handle bar
        cv.p(lx, 22, cr[2])

    # Recessed center brand plaque ("ICE" / mountain badge x=9..14, y=21..23)
    cv.box(9, 21, 14, 23, kr[2], cr[2])
    cv.hline(10, 13, 22, wh[5])
    cv.p(11, 22, gl[5])

    # Side rope handle cord loops peeking at x=1..2 and x=21..22 (y=20..23)
    cv.vline(1, 20, 22, kr[2])
    cv.p(2, 20, kr[3])
    cv.p(19, 26, kr[2])            # right-corner drain plug cap

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c14-camp-wood-stack (2x2 = 32x32, Form-Class A)
#    Neat steel rack stacked high with split birch & oak firewood logs
#    beside a chopping stump with embedded hatchet
# ---------------------------------------------------------------------------
def gen_camp_wood_stack() -> Image.Image:
    cv = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    cr = PAL["cream"]
    wh = PAL["white"]
    rd = PAL["red"]

    # Ground contact shadow + scattered golden wood chips
    cv.rect(3, 27, 30, 29, pv[0])
    cv.hline(20, 29, 30, pv[0])

    # =========================================================================
    # LEFT-CENTER: Black Tubular-Steel Firewood Storage Rack (x=2..20, y=5..28)
    # Strict Class A vertical parallel posts & 7px 3/4 top log surface (y=5..11)!
    # =========================================================================
    # Rear steel rack posts (x=4, x=19 at y=5..9)
    cv.vline(4, 5, 10, kr[2])
    cv.vline(19, 5, 10, kr[1])
    cv.hline(4, 19, 5, kr[2])

    # Class A Top Plane (x=3..19, y=6..11 -> 6px deep parallel 3/4 top row of logs!)
    # Draw 4 receding split logs side-by-side along the top plane (birch & oak bark!)
    top_logs = [
        (4, 7, True),    # silver birch log (white bark + dark lenticels)
        (8, 11, False),  # warm oak log (brown furrowed bark)
        (12, 15, True),  # silver birch log
        (16, 18, False), # oak log
    ]
    for lx0, lx1, is_birch in top_logs:
        if is_birch:
            cv.rect(lx0, 6, lx1, 10, wh[5])
            cv.hline(lx0, lx1, 6, wh[3])
            cv.vline(lx0, 6, 10, wh[6])
            cv.vline(lx1, 6, 10, cr[3])
            cv.p(lx0 + 1, 8, kr[2])   # iconic dark birch bark dash!
            cv.p(lx0 + 2, 9, kr[3])
        else:
            cv.rect(lx0, 6, lx1, 10, wd[4])
            cv.hline(lx0, lx1, 6, wd[2])
            cv.vline(lx0, 6, 10, cd[4])
            cv.vline(lx1, 6, 10, wd[1])
            cv.p(lx0 + 1, 8, wd[2])

    # Front mosaic of stacked split-log cut end-grains (x=4..18, y=11..25)
    cv.rect(4, 11, 18, 25, dw[1])  # dark shadow crevices between stacked logs

    # Helper to draw crisp split-log end-grain faces (3x3 or 4x3)
    log_ends = [
        # Row 1 (y=11..13, directly under top logs -> crisp 3/4 front cut faces!)
        (4, 11, 3, 3, "birch"), (8, 11, 3, 3, "oak"), (12, 11, 3, 3, "birch"), (16, 11, 3, 3, "oak"),
        # Row 2 (y=15..17, staggered brick-like log packing)
        (4, 15, 2, 3, "oak"), (7, 15, 3, 3, "birch"), (11, 15, 3, 3, "oak"), (15, 15, 4, 3, "birch"),
        # Row 3 (y=19..21)
        (4, 19, 3, 3, "birch"), (8, 19, 4, 3, "oak"), (13, 19, 2, 3, "oak"), (16, 19, 3, 3, "birch"),
        # Row 4 (y=23..25)
        (4, 23, 3, 3, "oak"), (8, 23, 3, 3, "birch"), (12, 23, 3, 3, "oak"), (16, 23, 3, 3, "oak"),
    ]
    for lx, ly, lw, lh, kind in log_ends:
        bark = wh[5] if kind == "birch" else wd[1]
        ring = cr[5] if kind == "birch" else cd[5]
        core = cd[4] if kind == "birch" else fw[3]
        cv.rect(lx, ly, lx + lw - 1, ly + lh - 1, ring)
        cv.hline(lx, lx + lw - 1, ly, bark)          # top bark rind
        cv.p(lx + lw // 2, ly + 1, core)             # heartwood center ring
        cv.hline(lx, lx + lw - 1, ly + lh - 1, cd[3])

    # Front Black Tubular-Steel U-Frame Posts & Base Rail (x=2..3, x=19..20, y=7..28)
    # Strict vertical parallel left & right rack posts!
    cv.vline(2, 7, 28, kr[4])
    cv.vline(3, 7, 28, kr[1])
    cv.p(2, 6, kr[5])  # top post cap
    cv.p(3, 6, kr[2])

    cv.vline(19, 7, 28, kr[3])
    cv.vline(20, 7, 28, kr[0])
    cv.p(19, 6, kr[4])
    cv.p(20, 6, kr[1])

    # Elevated steel bottom rail keeping firewood dry off the ground (y=26..27)
    cv.hline(2, 20, 26, kr[4])
    cv.hline(2, 20, 27, kr[1])
    cv.rect(2, 27, 3, 28, kr[1])
    cv.rect(19, 27, 20, 28, kr[0])

    # =========================================================================
    # RIGHT FOREGROUND: Thick Oak Chopping Stump + Embedded Camp Hatchet
    # (x=20..30, y=7..29) — Class A 5px Oval Stump Top Cap!
    # =========================================================================
    # Furrowed dark oak bark cylinder body (x=20..29, y=19..29)
    for y in range(19, 29):
        cv.p(20, y, wd[1])
        cv.p(21, y, wd[4] if y % 3 != 0 else wd[3])
        cv.p(22, y, cd[3])
        cv.p(23, y, wd[3])
        cv.p(24, y, wd[2] if y % 4 != 0 else dw[2])
        cv.p(25, y, wd[3])
        cv.p(26, y, wd[2])
        cv.p(27, y, wd[1])
        cv.p(28, y, dw[1])
        cv.p(29, y, dw[0])
    # Flared root toes at base of stump (y=28..29)
    cv.p(19, 28, wd[2])
    cv.p(19, 29, dw[1])
    cv.p(30, 28, dw[1])
    cv.p(30, 29, dw[0])
    cv.hline(20, 29, 29, dw[0])

    # 5px tall 3/4 Oval Cut Golden Heartwood Stump Cap (x=20..29, y=16..20)
    cv.ellipse_fill(24.5, 18.0, 4.8, 2.3, cr[5])
    cv.hline(22, 27, 16, wd[2])    # back bark rim
    cv.hline(21, 28, 20, wd[2])    # front bark lip
    cv.hline(22, 26, 17, cr[6])    # sunlit cut wood top
    cv.hline(23, 26, 18, cd[5])    # annual growth ring
    cv.p(24, 18, fw[3])            # pith center

    # Embedded Forged-Iron Camp Hatchet bitten into Stump Top (x=22..30, y=7..18)!
    # Forged dark-steel axe head + gleaming silver bevel edge embedded at (22..26, 13..18)
    cv.rect(23, 14, 26, 17, kr[2])
    cv.hline(23, 26, 14, kr[4])    # top spine of axe head
    cv.vline(22, 15, 18, st[6])    # gleaming sharpened silver blade bit buried in wood!
    cv.vline(23, 15, 18, st[4])
    cv.p(21, 18, cd[3])            # split notch mark in stump top

    # Curved warm hickory + red-collar hatchet handle rising diagonally up-right (x=25..30, y=7..14)
    cv.p(25, 13, rd[4])            # classic red protective neck collar!
    cv.p(26, 13, rd[3])
    cv.line(26, 12, 29, 8, cd[5])
    cv.line(27, 12, 30, 8, fw[3])
    cv.p(29, 7, cd[6])             # handle pommel swell
    cv.p(30, 7, wd[2])

    # Fresh wood chips scattered around stump base (x=17..19, 30)
    cv.p(17, 29, cr[5])
    cv.p(18, 29, cd[5])
    cv.p(22, 30, cr[4])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c14-camp-wagon-cart (2x2 = 32x32, Form-Class C)
#    All-terrain khaki-and-black folding camping utility wagon piled high
#    with rolled sleeping bags, lantern, and cooler
# ---------------------------------------------------------------------------
def gen_camp_wagon_cart() -> Image.Image:
    cv = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    sw = PAL["straw"]
    er = PAL["earth"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    wh = PAL["white"]

    # Ground contact shadow
    cv.rect(4, 27, 27, 29, pv[0])
    cv.hline(6, 25, 30, pv[0])

    # Rear All-Terrain Wheels (shifted 2px higher & darker for Class C 3/4 depth: y=21..26)
    for wx in (7, 21):
        cv.rect(wx, 21, wx + 3, 26, kr[1])
        cv.p(wx + 1, 23, kr[3])

    # Black Folding Steel Undercarriage Axle Struts (y=22..25)
    cv.hline(7, 23, 23, kr[1])
    cv.line(8, 22, 14, 25, kr[2])
    cv.line(21, 22, 15, 25, kr[2])

    # Packed Camp Gear Rising out of the 3/4 Open Wagon Tub (x=5..24, y=4..15)
    # 1) Rolled Teal Foam Sleeping Mat on left (x=5..10, y=7..14)
    cv.rect(5, 8, 10, 14, tl[3])
    cv.hline(6, 9, 7, tl[5])       # 3/4 spiral roll top
    cv.p(7, 8, tl[1])              # spiral center dot
    cv.vline(6, 8, 14, tl[4])
    cv.hline(5, 10, 11, kr[1])     # black compression strap

    # 2) Red & White Hard Mini Picnic Cooler in center-back (x=10..17, y=6..14)
    cv.rect(10, 6, 17, 8, wh[6])   # 3px white 3/4 cooler lid!
    cv.hline(10, 17, 6, st[3])
    cv.hline(10, 17, 8, wh[4])
    cv.rect(10, 9, 17, 14, rd[4])  # bright red cooler body
    cv.vline(11, 9, 13, rd[5])
    cv.vline(17, 9, 13, rd[2])
    cv.hline(12, 15, 7, rd[3])     # top carry handle

    # 3) Rolled Mustard-Orange Down Sleeping Bag on right (x=18..23, y=8..14)
    cv.rect(18, 9, 23, 14, or_r[4])
    cv.hline(19, 22, 8, or_r[5])
    cv.vline(19, 9, 13, yl[4])
    cv.hline(18, 23, 11, kr[2])    # cinch strap

    # 4) Glowing Brass/Red Mini Camp Lantern nestled in front-center (x=14..17, y=9..14)
    cv.hline(15, 16, 9, rd[3])
    cv.rect(15, 10, 16, 12, yl[5]) # warm lantern glow!
    cv.p(15, 11, wh[6])
    cv.hline(15, 16, 13, rd[4])

    # 3/4 Wagon Top Rim & Rear Tub Rail (x=3..25, y=10..15)
    cv.hline(4, 24, 10, kr[2])     # rear steel rim behind gear (only visible at gaps)
    cv.p(4, 10, kr[3])
    cv.p(24, 10, kr[2])
    # Side rim bars connecting back to front (x=3..4 and x=24..25, y=11..14)
    cv.vline(3, 11, 14, kr[3])
    cv.vline(4, 11, 14, sw[3])
    cv.vline(24, 11, 14, sw[2])
    cv.vline(25, 11, 14, kr[1])

    # Front Khaki/Tan Heavy-Canvas Folding Wagon Sidewall (x=3..25, y=14..22)
    cv.hline(3, 25, 14, kr[3])     # black fabric binding along front top lip
    cv.hline(4, 20, 14, kr[4])
    cv.rect(4, 15, 24, 21, sw[3])
    # Pleated folding-accordion canvas vertical panels (3 bays)
    for bx0, bx1 in ((5, 9), (11, 17), (19, 23)):
        cv.rect(bx0, 15, bx1, 21, sw[4] if bx0 < 18 else sw[3])
        cv.vline(bx0, 15, 21, cr[4])
        cv.vline(bx1, 15, 21, er[1])
    # Vertical folding frame crease lines
    cv.vline(10, 15, 21, er[0])
    cv.vline(18, 15, 21, er[0])

    # Heavy black nylon corner reinforcement sleeves (x=3..4 and x=24..25, y=14..22)
    cv.rect(3, 14, 4, 22, kr[2])
    cv.vline(3, 15, 21, kr[4])
    cv.rect(24, 14, 25, 22, kr[1])
    cv.vline(25, 15, 21, kr[0])
    cv.hline(3, 25, 22, kr[1])     # steel lower tub frame rail

    # Crisp woven outdoor brand patch on center canvas bay (x=12..16, y=17..19)
    cv.box(12, 17, 16, 19, kr[1], cr[4])
    cv.hline(13, 15, 18, or_r[4])

    # Front Chunky All-Terrain Knobby Wheels (x=5..9 and x=19..23, y=23..29)
    for wx in (5, 19):
        cv.rect(wx, 23, wx + 4, 29, kr[1])
        # Round wheel corners
        cv.p(wx, 23, (0, 0, 0, 0))
        cv.p(wx + 4, 23, (0, 0, 0, 0))
        cv.p(wx, 29, (0, 0, 0, 0))
        cv.p(wx + 4, 29, (0, 0, 0, 0))
        # Knobby tire tread highlights
        cv.hline(wx + 1, wx + 3, 23, kr[4])
        cv.vline(wx, 24, 28, kr[3])
        cv.vline(wx + 4, 24, 28, kr[0])
        cv.hline(wx + 1, wx + 3, 29, kr[0])
        # Sporty yellow/steel off-road wheel rim hub (2x3 center)
        cv.rect(wx + 1, 25, wx + 3, 27, yl[4])
        cv.p(wx + 2, 26, kr[1])

    # Telescoping Black Pull-Handle rising at front-right (x=25..30, y=7..24)
    cv.rect(25, 22, 26, 24, kr[2])  # front pivot bracket
    cv.line(26, 22, 28, 9, kr[3])
    cv.line(27, 22, 29, 9, kr[1])
    # Ergonomic D-ring pull grip at top-right (x=26..30, y=6..9)
    cv.box(26, 6, 30, 8, pv[0], kr[2])
    cv.hline(27, 29, 6, kr[5])
    cv.p(28, 7, (0, 0, 0, 0))      # open D-grip hole!

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c14-camp-lantern-std (1x3 = 16x48, Form-Class C)
#    Slender tripod camp lantern hanger suspending a warm glowing
#    brass-and-glass vintage camping lantern
# ---------------------------------------------------------------------------
def gen_camp_lantern_std() -> Image.Image:
    cv = Canvas(16, 48)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    yl = PAL["yellow"]
    or_r = PAL["orange"]
    rd = PAL["red"]
    gr = PAL["green"]
    wh = PAL["white"]
    wd = PAL["wood"]
    cd = PAL["cedar"]

    # Ground contact shadow + subtle warm lantern light pool on ground
    cv.rect(3, 44, 13, 46, pv[0])
    cv.hline(8, 12, 45, yl[0])

    # Tripod Stand Base Legs (y=34..45) with Class C 3/4 front/back depth offset!
    # Rear center leg (ends higher at y=42, darker tone)
    cv.vline(7, 34, 42, kr[1])
    # Front-left angled leg (x=6 -> x=2, y=34..45, sunlit outer edge)
    cv.line(6, 34, 2, 45, kr[4])
    cv.line(6, 35, 3, 45, kr[1])
    cv.p(2, 45, kr[2])
    # Front-right angled leg (x=7 -> x=11, y=34..45)
    cv.line(7, 34, 11, 45, kr[3])
    cv.line(7, 35, 10, 45, kr[0])
    cv.p(11, 45, kr[1])
    # Tripod hub collar (x=5..8, y=33..35)
    cv.rect(5, 33, 8, 34, kr[3])
    cv.p(5, 33, kr[5])

    # Slender Anodized Black Aluminum Vertical Pole (x=6..7, y=5..33)
    for y in range(5, 33):
        # Warm golden glow reflected on right side of pole near lantern (y=11..21)
        left_c = kr[4]
        right_c = or_r[3] if 12 <= y <= 19 else kr[1]
        cv.p(6, y, left_c)
        cv.p(7, y, right_c)

    # Brass twist-lock height collars on pole (y=19 and y=28)
    for cy in (19, 28):
        cv.p(6, cy, yl[4])
        cv.p(7, cy, yl[2])

    # Leather pole strap + secondary side gear hook holding a tiny titanium sierra cup (x=2..5, y=23..27)
    cv.hline(5, 7, 23, cd[4])      # tan leather strap collar
    cv.p(4, 23, st[4])             # wire S-hook
    cv.rect(2, 24, 4, 26, st[5])   # hanging titanium sierra cup
    cv.p(2, 24, st[6])
    cv.p(4, 26, st[2])
    cv.p(1, 25, st[3])             # tiny wire cup handle

    # Graceful Forged Shepherd's-Crook Top Hanger Arm (x=6..12, y=2..7)
    cv.p(6, 4, kr[4])
    cv.p(7, 3, kr[4])
    cv.hline(8, 11, 2, kr[5])
    cv.hline(8, 11, 3, kr[2])
    cv.p(12, 3, kr[4])
    cv.p(12, 4, kr[3])
    cv.p(12, 5, kr[2])
    cv.p(11, 6, st[5])             # hook tip catching lantern bail

    # =========================================================================
    # Suspended Vintage Brass & Forest-Green Pressurized Gas Lantern
    # (x=8..14, y=7..22) — Warm Radiant Incandescent Glow!
    # =========================================================================
    # Wire bail handle (x=9..13, y=7..9)
    cv.p(11, 7, st[5])
    cv.p(9, 8, st[4])
    cv.p(13, 8, st[3])

    # Stepped Vintage Brass Ventilator Hood Cap (x=8..14, y=9..12)
    cv.hline(10, 12, 9, yl[4])
    cv.p(11, 8, yl[5])             # brass top nut
    cv.hline(9, 13, 10, yl[5])
    cv.hline(8, 14, 11, yl[4])
    cv.hline(8, 14, 12, or_r[3])   # warm under-brim glow!
    cv.p(8, 11, yl[5])
    cv.p(14, 11, yl[2])

    # Glowing Glass Globe & White-Hot Gas Mantle (x=9..13, y=13..17)
    cv.rect(9, 13, 13, 17, or_r[4])
    cv.rect(10, 13, 12, 17, yl[4])
    # Incandescent white-gold mantle core at center!
    cv.rect(10, 14, 12, 16, yl[5])
    cv.p(11, 14, wh[6])
    cv.p(11, 15, wh[6])
    cv.p(10, 15, wh[5])
    # Thin brass globe cage wires on left/right edges
    cv.vline(9, 13, 17, yl[3])
    cv.vline(13, 13, 17, or_r[3])

    # Pressurized Forest-Green & Brass Fuel Fount Base Tank (x=8..14, y=18..22)
    cv.hline(9, 13, 18, yl[4])     # brass collar ring
    cv.rect(8, 19, 14, 21, gr[2])
    cv.vline(9, 19, 21, gr[4])     # cylindrical sheen on green tank
    cv.vline(8, 19, 21, gr[1])
    cv.vline(14, 19, 21, gr[0])
    cv.p(11, 20, rd[4])            # red fuel valve wheel!
    cv.p(13, 20, yl[4])            # brass pump plunger cap
    cv.hline(8, 14, 22, kr[1])     # bottom rim contour

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c14-camp-dutch-oven (2x2 = 32x32, Form-Class C)
#    Black iron camping tripod suspending a steaming cast-iron Dutch oven
#    pot over glowing wood coals
# ---------------------------------------------------------------------------
def gen_camp_dutch_oven() -> Image.Image:
    cv = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    sn = PAL["stone"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    # Ground contact shadow under stone fire-ring & tripod feet
    cv.ellipse_fill(15.5, 27.0, 12.0, 2.8, pv[0])

    # 3/4 Campfire Stone Ring & Glowing Wood-Coal Bed on Ground (x=6..25, y=22..29)
    # Rear stones of fire ring (y=22..24, warm fire-lit inner faces!)
    for sx in (8, 12, 16, 20):
        cv.rect(sx, 22, sx + 3, 24, sn[2])
        cv.hline(sx, sx + 2, 22, sn[3])
        cv.hline(sx, sx + 2, 24, or_r[2])

    # Bed of charred oak logs & glowing crimson/gold wood coals (x=8..23, y=23..27)
    cv.ellipse_fill(15.5, 25.5, 7.5, 2.0, dw[1])
    cv.hline(9, 22, 25, rd[2])
    cv.hline(10, 21, 26, rd[3])
    # Charred crossed log ends
    cv.line(8, 26, 13, 24, dw[2])
    cv.line(23, 26, 18, 24, wd[2])
    # Bright glowing coals & licking flame tongues kissing bottom of Dutch oven (y=21..26)
    for cx, cy, cc in [
        (11, 25, or_r[4]), (13, 25, yl[4]), (15, 26, or_r[5]), (17, 25, yl[4]), (19, 25, or_r[4]),
        (14, 24, yl[5]), (16, 24, yl[5]), (12, 23, or_r[4]), (15, 23, yl[5]), (18, 23, or_r[4]),
        (13, 22, or_r[5]), (16, 22, yl[4]),
    ]:
        cv.p(cx, cy, cc)

    # Front river stones of 3/4 oval fire ring (y=26..29)
    front_stones = [(6, 25), (9, 27), (14, 27), (19, 27), (22, 25)]
    for sx, sy in front_stones:
        cv.rect(sx, sy, sx + 3, sy + 1, sn[4])
        cv.hline(sx, sx + 2, sy, or_r[3] if sy == 27 else sn[5])  # inner rim lit by coals
        cv.hline(sx, sx + 3, sy + 2, sn[1])

    # Rear Forged-Iron Tripod Leg (x=15..16, y=4..22 — ends higher behind fire for 3/4 depth!)
    cv.vline(15, 4, 11, kr[2])
    cv.vline(16, 4, 11, kr[0])

    # Silver Steel Suspension Chain & Hook (x=15..16, y=5..11)
    for cy in range(5, 11):
        cv.p(15, cy, st[6] if cy % 2 == 0 else kr[2])
        cv.p(16, cy, kr[2] if cy % 2 == 0 else st[4])

    # Savory White Steam Curl Rising Cleanly Above Dutch Oven Lid (x=12..13, y=6..11)
    for wx, wy, wc in [
        (12, 11, cw[5]), (12, 10, wh[5]), (13, 9, cw[4]), (13, 8, cw[3]),
        (19, 11, cw[5]), (19, 10, cw[4]),
    ]:
        cv.p(wx, wy, wc)

    # =========================================================================
    # Heavy Seasoned Cast-Iron Dutch Oven Pot (x=9..22, y=11..22)
    # =========================================================================
    # Wire bail handle arcing from left pot ear (x=9,y=14) to chain hook (x=15,y=10) to right ear (x=22,y=14)
    cv.line(9, 14, 14, 10, st[4])
    cv.line(22, 14, 17, 10, st[3])

    # Heavy Cast-Iron Pot Belly (x=9..22, y=15..22)
    cv.rect(10, 15, 21, 21, kr[1])
    cv.vline(9, 15, 20, kr[2])
    cv.vline(22, 15, 20, kr[0])
    cv.hline(11, 20, 22, kr[0])
    # Cast-iron side bail ears
    cv.p(8, 16, kr[4])
    cv.p(23, 16, kr[2])
    # Rich matte cast-iron sheen on upper-left belly + warm orange firelight glow along bottom curve!
    cv.vline(10, 16, 19, kr[4])
    cv.vline(11, 16, 20, kr[3])
    cv.hline(11, 20, 21, rd[3])    # warm under-belly firelight reflection!
    cv.hline(13, 18, 21, or_r[4])
    cv.p(10, 20, rd[2])
    cv.p(21, 20, rd[2])

    # 3/4 Oval Flanged Cast-Iron Dutch Oven Lid (x=9..22, y=12..16 -> 5px tall ellipse!)
    cv.ellipse_fill(15.5, 14.0, 6.6, 2.2, kr[2])
    # Raised outer flange rim (classic camp Dutch oven coal-retaining lip!)
    cv.hline(11, 20, 12, kr[4])
    cv.hline(10, 21, 16, kr[5])
    cv.p(9, 14, kr[4])
    cv.p(22, 14, kr[2])
    # Glowing orange coals placed atop the flanged lid for traditional top-heat baking!
    cv.p(12, 13, or_r[4])
    cv.p(13, 14, yl[4])
    cv.p(18, 13, rd[4])
    cv.p(19, 14, or_r[4])
    # Cast-iron center lid loop handle (x=15..16, y=12..13)
    cv.hline(15, 16, 12, st[5])

    # =========================================================================
    # Forged Black-Iron Tripod Front Legs & Top Shackle Finial (y=1..29)
    # Wide clean stance framing OUTSIDE the Dutch oven pot silhouette!
    # =========================================================================
    # Top iron ring & forged finial (x=14..17, y=1..4)
    cv.hline(15, 16, 1, kr[4])
    cv.rect(14, 2, 17, 3, kr[2])
    cv.p(14, 2, kr[5])
    cv.p(15, 3, st[5])

    # Front-left forged iron tripod leg (x=13,y=3 -> x=2,y=29, clearing pot left ear!)
    cv.line(13, 3, 2, 29, kr[4])
    cv.line(14, 3, 3, 29, kr[1])
    cv.p(6, 21, or_r[2])           # warm fire glint on inner iron leg

    # Front-right forged iron tripod leg (x=18,y=3 -> x=29,y=29, clearing pot right ear!)
    cv.line(18, 3, 29, 29, kr[3])
    cv.line(17, 3, 28, 29, kr[0])
    cv.p(25, 21, rd[2])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c14-camp-gear-shelf (2x2 = 32x32, Form-Class C)
#    Folding wooden X-frame camp rack neatly displaying stacked titanium
#    mugs, kettle, spice jars, and camp speaker
# ---------------------------------------------------------------------------
def gen_camp_gear_shelf() -> Image.Image:
    cv = Canvas(32, 32)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    cr = PAL["cream"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    tl = PAL["teal"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl = PAL["yellow"]
    ms = PAL["moss"]
    fl = PAL["foliage"]
    gl = PAL["glass"]
    wh = PAL["white"]

    # Ground contact shadow
    cv.rect(4, 27, 29, 29, pv[0])
    cv.hline(5, 28, 30, pv[0])

    # Rear X-Frame Wooden Struts (inset & darker tone for Class C 3/4 open rack depth!)
    cv.line(5, 5, 8, 27, wd[2])
    cv.line(8, 5, 5, 27, wd[3])
    cv.line(23, 5, 26, 27, wd[1])
    cv.line(26, 5, 23, 27, wd[2])

    # Helper for 3 Slatted Birch-Wood Shelves (3px 3/4 top plane + 1px front slat lip!)
    # Shelf Y positions: Top y=7..10, Middle y=15..18, Bottom y=23..26
    for sy in (7, 15, 23):
        cv.rect(4, sy, 27, sy + 2, cd[5])
        cv.hline(4, 27, sy, cd[3])       # rear shelf edge
        cv.hline(5, 26, sy + 1, cr[5])   # sunlit birch slat top
        # Plank slat gaps across 3/4 shelf top
        for gx in (9, 14, 19, 24):
            cv.p(gx, sy + 1, cd[4])
        cv.hline(3, 28, sy + 3, wd[3])   # 1px front thickness edge
        cv.hline(4, 16, sy + 3, cd[4])

    # =========================================================================
    # SHELF 1 PROPS (Top Shelf, sitting at y=2..8):
    # Stainless Gooseneck Pour-Over Coffee Kettle + Stacked Teal & Red Mugs
    # =========================================================================
    # Gooseneck camp coffee kettle (x=7..13, y=2..8)
    cv.rect(8, 4, 12, 8, st[4])
    cv.vline(9, 4, 8, st[6])       # bright brushed steel highlight
    cv.vline(12, 4, 8, st[2])
    cv.hline(9, 11, 3, st[5])      # kettle lid
    cv.p(10, 2, cd[4])             # wooden lid knob
    cv.vline(7, 5, 7, kr[2])       # black rear handle
    # Slender curved gooseneck pour spout on right of kettle (x=13..14, y=4..7)
    cv.p(13, 7, st[4])
    cv.p(13, 6, st[5])
    cv.p(14, 5, st[6])
    # Stacked Camp Mugs (Teal mug x=16..19 + Coral-Red mug x=20..23, y=4..8)
    cv.rect(16, 5, 19, 8, tl[3])
    cv.hline(16, 19, 4, st[5])     # stainless rim
    cv.vline(17, 5, 8, tl[5])
    cv.p(15, 6, tl[2])             # mug handle
    cv.rect(20, 4, 23, 8, rd[4])
    cv.hline(20, 23, 4, wh[5])     # white enamel rim
    cv.vline(21, 5, 8, rd[5])
    cv.p(24, 6, rd[2])

    # =========================================================================
    # SHELF 2 PROPS (Middle Shelf, sitting at y=11..16):
    # Retro Olive & Brass Bluetooth Camp Speaker + 3 Glass Spice Jars
    # =========================================================================
    # Retro olive/brass camp speaker (x=7..14, y=11..16)
    cv.box(7, 11, 14, 16, kr[2], ms[2])
    cv.hline(7, 14, 11, ms[4])     # 3/4 olive top plane
    cv.hline(9, 12, 10, cd[4])     # leather carry strap on top
    # Woven dark speaker grille + brass volume knob & warm LED
    cv.p(8, 13, yl[5])             # warm power indicator LED
    cv.p(13, 13, yl[4])            # brass rotary knob
    cv.hline(9, 12, 14, kr[4])

    # Row of 3 Glass Camp Spice Jars (Paprika red, Curry gold, Herb green: x=16..23, y=12..16)
    jars = [(16, rd[4], cd[4]), (19, yl[4], kr[2]), (22, fl[4], cd[4])]
    for jx, spice_col, cap_col in jars:
        cv.hline(jx, jx + 1, 12, cap_col)       # cork/screw cap
        cv.hline(jx, jx + 1, 13, gl[6])         # clear glass shoulder glint
        cv.rect(jx, 14, jx + 1, 16, spice_col)  # colorful spice fill

    # =========================================================================
    # SHELF 3 PROPS (Bottom Shelf, sitting at y=19..24):
    # Hard-Anodized Cookset Pot + Tan Canvas Utensil Basket
    # =========================================================================
    # Dark charcoal hard-anodized camp cookset pot with orange silicone grip (x=7..14, y=19..24)
    cv.rect(7, 20, 14, 24, kr[2])
    cv.vline(8, 20, 24, kr[4])
    cv.hline(7, 14, 19, kr[5])     # lid rim
    cv.hline(10, 11, 19, or_r[4])  # bright orange silicone lid tab!
    cv.vline(14, 21, 23, or_r[4])  # folded orange handle

    # Tan canvas camp organizer bin with leather label patch (x=16..24, y=19..24)
    cv.rect(16, 19, 24, 24, cr[4])
    cv.hline(16, 24, 19, cr[6])
    cv.hline(17, 23, 20, wd[2])    # open inner rim shadow
    cv.vline(24, 19, 24, cr[2])
    cv.rect(19, 21, 21, 23, fw[3]) # brown leather patch

    # =========================================================================
    # FRONT WOODEN X-FRAME SIDE UPRIGHTS (x=3..6 left, x=25..28 right, y=5..29)
    # Drawn in foreground with brass pivot rivets at y=17!
    # =========================================================================
    # Left front X-struts
    cv.line(3, 5, 6, 29, cd[6])
    cv.line(4, 5, 7, 29, cd[4])
    cv.line(6, 5, 3, 29, cd[5])
    cv.p(5, 17, yl[5])             # gleaming brass X-pivot rivet!

    # Right front X-struts
    cv.line(25, 5, 28, 29, cd[5])
    cv.line(26, 5, 29, 29, wd[3])
    cv.line(28, 5, 25, 29, cd[4])
    cv.p(27, 17, yl[4])            # brass X-pivot rivet!

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c14-camp-site-sign (1x2 = 16x32, Form-Class C)
#     Rustic wooden campsite pitch marker 'SITE A-04' paired with a
#     weatherproof green campground electrical outlet post
# ---------------------------------------------------------------------------
def gen_camp_site_sign() -> Image.Image:
    cv = Canvas(16, 32)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    or_r = PAL["orange"]
    gr = PAL["green"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    sn = PAL["stone"]
    pv = PAL["pavement"]
    wh = PAL["white"]

    # Ground contact shadow + neat gravel/stone base collar (zero grass halo!)
    cv.rect(2, 27, 15, 29, pv[0])
    cv.hline(3, 10, 30, pv[0])

    # =========================================================================
    # RIGHT / SET-BACK: Weatherproof Forest-Green Campground Electrical
    # Hookup Pedestal (x=9..15, y=10..27 — Class C 3/4 depth offset!)
    # =========================================================================
    # Green powder-coated steel pedestal post (x=11..13, y=19..27)
    for y in range(19, 28):
        cv.p(11, y, gr[3])
        cv.p(12, y, gr[2])
        cv.p(13, y, gr[0])

    # Weatherproof Hooded Electrical Outlet Box (x=9..15, y=10..19)
    # 3px sloped 3/4 rain-hood top plane (y=10..12)
    cv.hline(10, 14, 10, gr[1])
    cv.rect(9, 11, 15, 12, gr[3])
    cv.hline(10, 14, 11, gr[4])    # sunlit hood top
    cv.hline(9, 15, 13, gr[0])     # under-hood overhang shadow

    # Front electrical box enclosure (x=9..15, y=14..19)
    cv.rect(9, 14, 15, 19, gr[2])
    cv.vline(9, 11, 19, gr[1])
    cv.vline(15, 11, 19, gr[0])
    cv.hline(9, 15, 19, gr[0])
    # Weatherproof grey 220V flip-cover outlet + glowing green power LED + yellow bolt badge!
    cv.p(10, 14, gr[5])            # bright green live-power indicator LED
    cv.p(13, 14, yl[5])            # high-voltage warning badge top
    cv.p(13, 15, yl[4])
    cv.rect(10, 16, 13, 18, st[4]) # grey flip-cover socket
    cv.hline(10, 13, 16, st[6])
    cv.p(11, 17, kr[1])

    # Black heavy-duty rubber camp extension cord plugged in & looping down (x=12..15, y=18..27)
    cv.p(12, 18, kr[2])
    cv.vline(14, 19, 25, kr[1])
    cv.p(15, 26, kr[2])

    # =========================================================================
    # LEFT FOREGROUND: Rustic Carved Cedar Campsite Marker 'SITE A-04'
    # (x=1..9, y=3..29)
    # =========================================================================
    # Chamfered thick cedar timber post (x=3..6, y=3..29)
    # 3px 3/4 bevel-cut timber top cap (y=3..5)
    cv.hline(4, 5, 3, wd[2])
    cv.rect(3, 4, 6, 5, cd[5])
    cv.hline(3, 5, 4, cr[5])       # sunlit wood end-grain top
    cv.hline(3, 6, 6, wd[2])
    # Vertical post shaft below plaque (y=17..29)
    for y in range(17, 29):
        cv.p(3, y, wd[2])
        cv.p(4, y, cd[5] if y % 5 != 0 else cd[4])
        cv.p(5, y, cd[3])
        cv.p(6, y, wd[1])

    # Dressed river-stone collar anchoring base of timber post (x=2..8, y=27..29)
    cv.rect(2, 27, 4, 29, sn[4])
    cv.p(2, 27, sn[5])
    cv.rect(5, 28, 7, 29, sn[3])
    cv.hline(2, 7, 29, sn[1])

    # Mounted Carved Wooden 'SITE A-04' Plaque (x=1..9, y=7..17)
    # 2px 3/4 top wood ledge of plaque (y=7..8)
    cv.hline(1, 9, 7, wd[2])
    cv.hline(1, 9, 8, cd[6])
    # Framed dark-stained signboard face (x=1..9, y=9..17)
    cv.box(1, 9, 9, 17, dw[2], cd[4])
    cv.hline(1, 9, 17, wd[0])
    cv.vline(9, 8, 17, wd[0])

    # Crisp 1x-readable Campground Pitch Marking inside dark plaque (x=2..8, y=10..15):
    # Top row (y=10..11): tiny orange camp tent icon (x=2..4) + cream bar (x=6..7)
    cv.p(3, 10, or_r[5])           # tent peak
    cv.hline(2, 4, 11, or_r[4])    # tent base
    cv.hline(6, 7, 11, cr[5])      # site label bar
    # Bottom row (y=13..15): bold golden-cream pixel glyph "A4" (A at x=2..4, 4 at x=6..8)
    # 'A' (3x3 crisp pixel glyph at x=2..4, y=13..15)
    cv.p(3, 13, wh[6])
    cv.p(2, 14, yl[5])
    cv.p(3, 14, yl[4])
    cv.p(4, 14, yl[5])
    cv.p(2, 15, yl[5])
    cv.p(4, 15, yl[5])
    # '4' (3x3 crisp pixel glyph at x=6..8, y=13..15)
    cv.p(6, 13, yl[5])
    cv.p(8, 13, wh[6])
    cv.hline(6, 8, 14, yl[5])
    cv.p(8, 15, yl[5])

    return cv.im


# ---------------------------------------------------------------------------
# Registry & 4x Labeled QA Preview Contact Sheet Builder
# ---------------------------------------------------------------------------
GENERATORS = [
    ("mo2k-c14-camp-firepit-log", (32, 32), "C", "불멍 스틸 화로대 & 활활 타는 장작", gen_camp_firepit_log),
    ("mo2k-c14-camp-bbq-weber", (32, 32), "C", "원형 숯불 바비큐 그릴(고기·소시지)", gen_camp_bbq_weber),
    ("mo2k-c14-camp-kitchen-tbl", (48, 32), "A", "캠핑 투버너 키친테이블 & 조리도구", gen_camp_kitchen_tbl),
    ("mo2k-c14-camp-cooler-ice", (32, 32), "A", "캠핑 대용량 하드 아이스박스 & 워터저그", gen_camp_cooler_ice),
    ("mo2k-c14-camp-wood-stack", (32, 32), "A", "캠핑장 장작 보관 랙 & 손도끼", gen_camp_wood_stack),
    ("mo2k-c14-camp-wagon-cart", (32, 32), "C", "캠핑 접이식 만능 웨건 카트", gen_camp_wagon_cart),
    ("mo2k-c14-camp-lantern-std", (16, 48), "C", "감성 캠핑 랜턴 스탠드 & 가스랜턴", gen_camp_lantern_std),
    ("mo2k-c14-camp-dutch-oven", (32, 32), "C", "삼각대 모닥불 더치오븐 솥 요리", gen_camp_dutch_oven),
    ("mo2k-c14-camp-gear-shelf", (32, 32), "C", "캠핑 우드 3단 선반(코펠·버너·머그)", gen_camp_gear_shelf),
    ("mo2k-c14-camp-site-sign", (16, 32), "C", "캠핑장 사이트 번호판 & 배전함", gen_camp_site_sign),
]


def build_preview_4x(rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 264
    header_h = 44
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "Modern Objects 2000 - c14_b05 (Campfire Pit, BBQ, Kitchen, Cooler, Logs & Gear) @ 4x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, (ew, eh), fcls, _name_ko, im) in enumerate(rendered):
        c, r = idx % cols, idx // cols
        cx0 = c * cell_w
        cy0 = header_h + r * cell_h

        draw.rectangle(
            [cx0 + 8, cy0 + 8, cx0 + cell_w - 8, cy0 + cell_h - 8],
            fill=(36, 42, 54, 255),
            outline=(68, 78, 98, 255),
        )

        scale = 4
        sw, sh = ew * scale, eh * scale
        px0 = cx0 + (cell_w - sw) // 2
        py0 = cy0 + 46 + ((cell_h - 60) - sh) // 2

        for ty in range(eh // 16):
            for tx in range(ew // 16):
                gx0 = px0 + tx * 64
                gy0 = py0 + ty * 64
                bg = (46, 54, 68, 255) if (tx + ty) % 2 == 0 else (40, 47, 60, 255)
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=bg)
        draw.rectangle([px0 - 1, py0 - 1, px0 + sw, py0 + sh], outline=(88, 102, 126, 255))

        up = im.resize((sw, sh), Image.NEAREST)
        sheet.alpha_composite(up, (px0, py0))

        short_id = sid.replace("mo2k-c14-", "")
        draw.text((cx0 + 16, cy0 + 14), f"{idx + 1}. {short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 16, cy0 + 28),
            f"{ew // 16}x{eh // 16} ({ew}x{eh}px) Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    expected = {
        it["id"]: (it["w"] * 16, it["h"] * 16, it["formClass"])
        for it in cat["batches"]["c14_b05"]["items"]
    }
    assert len(GENERATORS) == len(expected), "Generator count mismatch against catalog.json"

    allowed_rgb = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}

    rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]] = []
    for sid, dims, fcls, name_ko, fn in GENERATORS:
        exp_w, exp_h, exp_cls = expected[sid]
        assert (exp_w, exp_h) == dims, f"Dim mismatch {sid}: {dims} vs {(exp_w, exp_h)}"
        assert exp_cls == fcls, f"FormClass mismatch {sid}: {fcls} vs {exp_cls}"

        im = fn()
        assert im.size == dims, f"Image size mismatch {sid}: {im.size} vs {dims}"

        px = im.load()
        opaque = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"Alpha violation {sid} ({x},{y}): {a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black pixel {sid} ({x},{y})"
                    assert (r, g, b) in allowed_rgb, f"Palette violation {sid} ({x},{y}): {(r, g, b)}"

        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, dims, fcls, name_ko, im))
        print(f"[c14_b05] wrote {out_path.name} ({dims[0]}x{dims[1]}, Class {fcls}, opaque={opaque}px)")

    build_preview_4x(rendered)
    print(f"[c14_b05] wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
