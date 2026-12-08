#!/usr/bin/env python3
"""Carbon Medium orthographic 3/4 pixel-art generator for r03_jp_street_hero (7 objects).

Generates 7 strict orthographic 3/4 top-down Japanese street hero props for jp_city,
strictly locked to harness/object-gen-v2/palettes/fable-city.json with binary
alpha (0/255), zero pure black (#000000 == 0px), vertical side silhouettes
(side_face_visible = false), >=5px parallel rectangular top planes, and
4-5px double-curved elliptical cylinder caps.

Targets:
1. jp-ogv2-st-yatai-tako       (3x3 -> 48x48) : Takoyaki festival yatai stall
2. jp-ogv2-st-gacha            (1x2 -> 16x32) : 2-tier Gachapon capsule machine
3. jp-ogv2-st-menucase         (1x2 -> 16x32) : Restaurant food-sample showcase
4. jp-ogv2-st-signbox          (1x2 -> 16x32) : Illuminated alley standing signboard
5. jp-ogv2-st-swing-sm         (2x2 -> 32x32) : Neighborhood park A-frame single swing
6. jp-ogv2-prop-utility-pole   (2x5 -> 32x80) : Concrete utility pole w/ crossarms & transformer
7. jp-ogv2-prop-mirror2        (2x3 -> 32x48) : Dual orange hooded convex intersection mirror
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]


def _load_ramps() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    valid_rgb: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            valid_rgb.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        out[name] = cols
    return out, valid_rgb


R, VALID_RGB = _load_ramps()
CLEAR: RGBA = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def px_if_clear(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x] == CLEAR:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        opaque = 0
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in VALID_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        assert opaque > 0, f"Empty sprite: {path.name}"
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


def draw_ellipse_cap(
    c: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    fill_rows: int,
    outline: RGBA,
    top_hi: RGBA,
    top_mid: RGBA,
    front_lip: RGBA,
    rim_shadow: RGBA,
    clear_top_corners: bool = True,
) -> int:
    """Draw a true double-curved orthographic 3/4 elliptical cylinder top cap.

    Both the back/top contour and the front/bottom contour curve smoothly
    (e.g. fill widths 6->8->10->8->6 for w=12, 4->6->6->6->4 for w=8,
    2->4->4->2 for w=6), with a curved bright front lip and curved dark
    rim + shadow separating the ellipse cap from the vertical cylinder shaft.
    """
    w = x1 - x0 + 1
    if w >= 12:
        # 5-row ellipse fill widths: 6 -> 8 -> 10 -> 8 -> 6
        if clear_top_corners:
            for cx in (x0, x0 + 1, x0 + 2, x1 - 2, x1 - 1, x1):
                c.px(cx, y_top, CLEAR)
            c.px(x0, y_top + 1, CLEAR)
            c.px(x1, y_top + 1, CLEAR)
        # dy=0: back outline (6px)
        c.hline(x0 + 3, x1 - 3, y_top, outline)
        # dy=1: fill row 1 (6px)
        c.hline(x0 + 1, x0 + 2, y_top + 1, outline)
        c.hline(x1 - 2, x1 - 1, y_top + 1, outline)
        c.hline(x0 + 3, x1 - 3, y_top + 1, top_mid)
        # dy=2: fill row 2 (8px)
        c.hline(x0, x0 + 1, y_top + 2, outline)
        c.hline(x1 - 1, x1, y_top + 2, outline)
        c.hline(x0 + 2, x1 - 2, y_top + 2, top_hi)
        # dy=3: fill row 3 equator (10px)
        c.px(x0, y_top + 3, outline)
        c.px(x1, y_top + 3, outline)
        c.hline(x0 + 1, x1 - 1, y_top + 3, top_hi)
        if fill_rows >= 5:
            # dy=4: fill row 4 (8px)
            c.px(x0, y_top + 4, outline)
            c.px(x1, y_top + 4, outline)
            c.px(x0 + 1, y_top + 4, rim_shadow)
            c.px(x1 - 1, y_top + 4, rim_shadow)
            c.hline(x0 + 2, x1 - 2, y_top + 4, top_hi)
            # dy=5: fill row 5 curved front lip (6px)
            y_lip = y_top + 5
        else:
            y_lip = y_top + 4
        c.px(x0, y_lip, outline)
        c.px(x1, y_lip, outline)
        c.px(x0 + 2, y_lip, outline)
        c.px(x1 - 2, y_lip, outline)
        c.hline(x0 + 3, x1 - 3, y_lip, front_lip)
        # Curved front rim outline + under-rim shadow (6px)
        y_rim = y_lip + 1
        c.px(x0, y_rim, outline)
        c.px(x1, y_rim, outline)
        c.hline(x0 + 3, x1 - 3, y_rim, outline)
        c.hline(x0 + 3, x1 - 3, y_rim + 1, rim_shadow)
        return y_rim

    # w in 6..10: fill widths step in by 2px at top and bottom (e.g. 4->6->6->6->4 or 2->4->4->2)
    if clear_top_corners:
        c.px(x0, y_top, CLEAR)
        c.px(x0 + 1, y_top, CLEAR)
        c.px(x1 - 1, y_top, CLEAR)
        c.px(x1, y_top, CLEAR)
        c.px(x0, y_top + 1, CLEAR)
        c.px(x1, y_top + 1, CLEAR)
    # dy=0: back outline
    c.hline(x0 + 2, x1 - 2, y_top, outline)
    # dy=1: fill row 1 (narrow)
    c.px(x0 + 1, y_top + 1, outline)
    c.px(x1 - 1, y_top + 1, outline)
    c.hline(x0 + 2, x1 - 2, y_top + 1, top_mid)
    # Middle full-width rows
    mid_rows = max(2, fill_rows - 2)
    for i in range(mid_rows):
        yy = y_top + 2 + i
        c.px(x0, yy, outline)
        c.px(x1, yy, outline)
        c.hline(x0 + 1, x1 - 1, yy, top_hi)
    # Last fill row: curved narrow front lip
    y_lip = y_top + 2 + mid_rows
    c.px(x0, y_lip, outline)
    c.px(x1, y_lip, outline)
    c.px(x0 + 1, y_lip, outline)
    c.px(x1 - 1, y_lip, outline)
    c.hline(x0 + 2, x1 - 2, y_lip, front_lip)
    # Curved bottom rim + shadow
    y_rim = y_lip + 1
    c.px(x0, y_rim, outline)
    c.px(x1, y_rim, outline)
    c.hline(x0 + 2, x1 - 2, y_rim, outline)
    c.hline(x0 + 2, x1 - 2, y_rim + 1, rim_shadow)
    return y_rim


# ---------------------------------------------------------------------------
# 1. jp-ogv2-st-yatai-tako (3x3 -> 48x48)
#    Pure Orthographic 3/4 Takoyaki festival street stall (yatai):
#    - Strictly vertical left/right outer walls (ZERO isometric right side face!)
#    - 9px parallel rectangular pitched crimson tarp awning + 1px front lip +
#      2px striped valance + 1px dark eave shadow
#    - Split noren flaps, symmetric glowing red chochin lanterns
#    - 6px parallel rectangular wooden counter top + 1px bright front edge +
#      1px dark overhang shadow, topped with takoyaki griddle, boat & sauces
#    - Vertical cedar skirt body w/ octopus banner & 2 symmetric spoked wheels
# ---------------------------------------------------------------------------
def build_yatai_tako() -> Canvas:
    c = Canvas(48, 48)
    red = R["red"]
    aka = R["aka"]
    cream = R["cream"]
    white = R["white"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    orange = R["orange"]
    yellow = R["yellow"]
    foliage = R["foliage"]
    steel = R["steel"]
    asphalt = R["asphalt"]
    pave = R["pavement"]
    ink = R["ink"]

    # 1) Symmetric ground contact shadow directly beneath stall & wheels
    c.rect(6, 43, 41, 45, pave[0])
    c.rect(8, 43, 39, 44, asphalt[0])
    c.ellipse(13.0, 45.0, 5.2, 2.0, pave[0])
    c.ellipse(34.5, 45.0, 5.2, 2.0, pave[0])
    c.rect(10, 45, 16, 45, asphalt[0])
    c.rect(32, 45, 37, 45, asphalt[0])

    # 2) Dark interior backdrop between counter and awning (x=6..41, y=14..23)
    c.rect(6, 14, 41, 23, dwood[0])
    c.rect(9, 15, 38, 22, dwood[1])
    c.rect(9, 15, 38, 17, dwood[0])
    # Interior back prep shelf (3/4 shelf plane y=20..21)
    c.hline(9, 38, 20, wood[4])
    c.hline(9, 38, 21, wood[2])
    c.hline(9, 38, 22, dwood[0])
    # Prep bowls & wooden batter box on back shelf (each w/ crisp top highlight)
    c.rect(11, 18, 14, 19, white[4])
    c.hline(11, 14, 18, white[6])
    c.rect(17, 17, 21, 19, cedar[3])
    c.hline(17, 21, 17, cedar[5])
    c.rect(31, 18, 35, 19, cream[4])
    c.hline(31, 35, 18, cream[6])

    # 3) Strictly Vertical Corner Cedar Posts (left x=6..8, right x=39..41)
    for px0 in (6, 39):
        c.vline(px0, 14, 23, dwood[0])
        c.vline(px0 + 1, 14, 23, cedar[5])
        c.vline(px0 + 2, 14, 23, wood[2])
    c.vline(8, 14, 23, dwood[0])
    c.vline(39, 14, 23, dwood[0])

    # 4) Lower Wooden Cart Body (pure orthographic rectangle: x=6..41, y=31..42)
    # ZERO right-side oblique face — strictly vertical left x=6 & right x=41!
    c.box(6, 31, 41, 42, cedar[3], dwood[0])
    for x in range(7, 41):
        mod = (x - 7) % 4
        if mod == 0:
            c.vline(x, 32, 41, wood[2])
        elif mod == 1:
            c.vline(x, 32, 41, cedar[4])
        else:
            c.vline(x, 32, 41, cedar[3])
    # Horizontal timber framing rails + 1px dark counter overhang shadow at y=31
    c.hline(6, 41, 31, dwood[0])
    c.hline(7, 40, 32, wood[1])  # crisp eave shadow under counter slab
    c.hline(7, 40, 33, wood[4])
    c.hline(7, 40, 40, wood[2])
    c.hline(7, 40, 41, wood[1])

    # Festive shop banner mounted centered on front skirt (x=15..32, y=34..39)
    c.box(15, 34, 32, 39, cream[5], red[0])
    c.hline(16, 31, 35, cream[6])
    # Cute red octopus emblem on left of banner
    c.rect(17, 35, 19, 37, red[3])
    c.px(18, 35, red[5])
    c.px(16, 38, red[2])
    c.px(18, 38, red[2])
    c.px(20, 38, red[2])
    # Crisp dark calligraphy "たこ"
    c.hline(22, 24, 35, ink[0])
    c.vline(23, 35, 38, ink[0])
    c.px(24, 37, ink[1])
    c.hline(27, 29, 35, ink[0])
    c.hline(27, 29, 38, ink[0])
    c.px(27, 37, ink[1])

    # 5) Two Symmetric Spoked Yatai Wheels on front bottom (cx=13, 34, cy=42)
    for wx in (13, 34):
        c.ellipse(wx, 42.0, 4.2, 4.2, kuro[0])
        c.ellipse(wx, 42.0, 3.2, 3.2, kuro[2])
        c.ellipse(wx, 42.0, 2.3, 2.3, wood[2])
        c.hline(wx - 2, wx + 2, 42, cedar[4])
        c.vline(wx, 40, 44, cedar[4])
        c.px(wx, 42, steel[5])

    # 6) Wide Orthographic 3/4 Wooden Counter Top (x=4..43, y=23..30)
    # Pure parallel horizontal rectangle: 6px top surface (y=24..29) + 1px front face (y=30)
    c.hline(4, 43, 23, dwood[0])
    c.rect(5, 24, 42, 28, cedar[5])
    c.hline(5, 42, 24, cedar[4])
    c.hline(5, 42, 26, cedar[4])
    c.hline(5, 42, 29, cedar[6])       # 1px bright sunlit front counter edge!
    c.hline(5, 42, 30, wood[2])        # 1px counter slab front thickness
    c.vline(4, 23, 30, dwood[0])       # strictly vertical left edge
    c.vline(43, 23, 30, dwood[0])      # strictly vertical right edge

    # 7) Countertop Props: Orthographic Cast-Iron Takoyaki Griddle + Boat + Sauces
    # Griddle (x=9..25, y=23..28) — pure parallel rectangle on counter top
    c.box(9, 23, 25, 28, kuro[2], kuro[0])
    c.rect(10, 24, 24, 27, kuro[1])
    c.hline(10, 24, 27, kuro[3])       # front metallic lip of griddle
    for row_y in (24, 26):
        for col_x in (11, 14, 17, 20, 23):
            c.px(col_x, row_y, orange[4])
            c.px(col_x, row_y + 1, cedar[4])
            if col_x + 1 <= 24:
                c.px(col_x + 1, row_y, aka[2])
                c.px(col_x + 1, row_y + 1, cedar[5])
            if (col_x + row_y) % 2 == 0:
                c.px(col_x, row_y, foliage[5])

    # Wooden takeout boat dish of takoyaki (x=27..33, y=25..28)
    c.box(27, 25, 33, 28, cream[5], cedar[3])
    c.hline(28, 32, 28, wood[2])
    c.px(28, 26, orange[4])
    c.px(29, 26, aka[3])
    c.px(30, 26, cream[6])
    c.px(31, 26, orange[4])
    c.px(32, 26, foliage[5])

    # Red sauce squeeze bottle (x=35..36, y=22..27) & cream mayo bottle (x=39..40, y=22..27)
    c.rect(35, 23, 36, 27, red[3])
    c.hline(35, 36, 23, red[5])        # 3/4 bottle shoulder highlight
    c.px(35, 22, white[6])
    c.px(36, 27, red[1])

    c.rect(39, 23, 40, 27, cream[5])
    c.hline(39, 40, 23, cream[6])
    c.px(39, 22, red[3])
    c.px(40, 27, cream[2])

    # 8) Symmetric Red Chochin Paper Lanterns hanging under left & right eaves
    for lx in (1, 41):
        c.px(lx + 2, 14, kuro[1])
        c.hline(lx + 1, lx + 4, 15, kuro[2])  # 3/4 top iron cap highlight
        c.hline(lx + 1, lx + 4, 16, kuro[0])
        c.rect(lx + 1, 17, lx + 4, 21, red[3])
        c.vline(lx, 18, 20, red[1])
        c.vline(lx + 5, 18, 20, red[0])
        c.rect(lx + 1, 18, lx + 3, 20, orange[4])
        c.rect(lx + 2, 18, lx + 3, 19, yellow[5])
        c.hline(lx + 1, lx + 4, 22, kuro[0])
        c.px(lx + 2, 23, yellow[4])

    # 9) Split Noren Curtain Flaps under front eave (4 panels across x=9..38, y=15..19)
    flap_ranges = [(9, 15), (17, 23), (25, 31), (33, 38)]
    for idx, (fx0, fx1) in enumerate(flap_ranges):
        c.rect(fx0, 15, fx1, 19, aka[3])
        c.hline(fx0, fx1, 15, aka[0])  # crisp 1px dark eave overhang shadow!
        c.hline(fx0, fx1, 16, red[3])
        c.hline(fx0, fx1, 19, aka[1])
        mx = fx0 + 1
        if idx == 0:
            c.hline(mx, mx + 2, 17, cream[6])
            c.vline(mx + 1, 16, 18, cream[6])
            c.px(mx + 3, 18, cream[5])
        elif idx == 1:
            c.hline(mx + 1, mx + 3, 16, cream[6])
            c.hline(mx + 1, mx + 3, 18, cream[6])
        elif idx == 2:
            c.vline(mx + 1, 16, 18, cream[6])
            c.rect(mx + 3, 16, mx + 4, 17, cream[6])
        else:
            c.rect(mx + 1, 16, mx + 2, 18, cream[6])
            c.px(mx + 1, 17, red[3])

    # 10) Pure Orthographic 3/4 Pitched Red Tarp Roof (x=3..44, y=2..14)
    # Strictly vertical left edge x=3 & right edge x=44 — ZERO trapezoid/side gable!
    # 9px top surface (y=3 ridge + y=4..10 sloped tarp + y=11 bright front lip)
    c.hline(3, 44, 2, dwood[0])
    c.hline(4, 43, 3, cedar[5])        # wooden top ridge beam
    c.hline(6, 41, 3, cedar[6])
    c.hline(4, 43, 4, red[1])          # subtle ridge seam

    for y in range(5, 11):
        base_col = red[4] if y <= 7 else red[3]
        c.hline(4, 43, y, base_col)
        # Straight orthographic vertical bamboo rafter ribs every 6px
        for rx in (10, 16, 22, 28, 34, 39):
            c.px(rx, y, aka[2])
            c.px(rx + 1, y, red[5] if y <= 7 else red[4])

    # 1px bright front awning edge highlight line at y=11
    c.hline(4, 43, 11, red[5])

    # Festive red-and-cream striped vertical valance flap (y=12..13) + dark eave line (y=14)
    for x in range(4, 44):
        stripe = ((x - 4) // 4) % 2 == 0
        c.px(x, 12, cream[6] if stripe else red[3])
        c.px(x, 13, cream[4] if stripe else red[2])
    c.hline(3, 44, 14, red[0])
    c.vline(3, 2, 14, red[0])
    c.vline(44, 2, 14, red[0])
    c.px(3, 2, dwood[0])
    c.px(44, 2, dwood[0])
    c.px(3, 3, dwood[0])
    c.px(44, 3, dwood[0])

    return c


# ---------------------------------------------------------------------------
# 2. jp-ogv2-st-gacha (1x2 -> 16x32)
#    Pure Orthographic 3/4 2-tier Japanese Gachapon capsule machine:
#    - Strictly vertical left/right edges x=2..13 (ZERO right-side oblique face)
#    - 5px parallel rectangular red top surface (y=2..6) + 1px bright front
#      edge (y=7) + 1px front rim (y=8) + 1px dark eave shadow (y=9)
#    - Two clear acrylic capsule windows packed w/ colorful capsules + glare
#    - Chrome rotary crank dials, price tags & bottom prize chute
# ---------------------------------------------------------------------------
def build_gacha() -> Canvas:
    c = Canvas(16, 32)
    red = R["red"]
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    glass = R["glass"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    pink = R["pink"]
    blue = R["blue"]
    green = R["green"]
    orange = R["orange"]
    teal = R["teal"]
    asphalt = R["asphalt"]
    pave = R["pavement"]

    # 1) Ground contact shadow & caster feet
    c.rect(3, 29, 13, 30, pave[0])
    c.rect(4, 29, 12, 29, asphalt[0])
    c.rect(3, 28, 4, 29, kuro[0])
    c.rect(11, 28, 12, 29, kuro[0])

    # 2) Orthographic 3/4 Red Top Housing Cap (x=2..13, y=1..8)
    # 5 full rows of parallel rectangular top plane (y=2..6) + 1px front lip (y=7) + 1px rim (y=8)
    c.hline(2, 13, 1, red[0])
    c.rect(3, 2, 12, 6, red[4])
    # Recessed top coin/capsule refill hatch on the 5px top plane (x=5..10, y=3..5)
    c.box(5, 3, 10, 5, red[3], red[2])
    c.hline(6, 9, 4, red[4])
    c.px(7, 4, steel[5])               # chrome top lock cylinder
    c.hline(3, 12, 7, red[5])          # 1px bright sunlit front edge line!
    c.hline(3, 12, 8, red[2])          # 1px front cap overhang lip
    c.vline(2, 1, 8, red[0])
    c.vline(13, 1, 8, red[0])

    # 3) Main Vertical Rectangular Body (x=2..13, y=9..28) — strictly vertical edges!
    c.rect(2, 9, 13, 28, cw[5])
    c.vline(2, 9, 28, steel[0])
    c.vline(13, 9, 28, steel[0])
    c.hline(2, 13, 28, steel[0])
    c.hline(3, 12, 27, steel[2])

    # 4) Tier 1 Clear Acrylic Capsule Window (x=3..12, y=9..13)
    c.rect(3, 9, 12, 13, glass[1])
    c.hline(3, 12, 9, kuro[1])         # 1px crisp eave overhang shadow under red lid!
    capsules_t1 = [
        (3, 12, pink[4], pink[5]),
        (5, 12, yellow[4], yellow[5]),
        (7, 12, blue[4], blue[5]),
        (9, 12, green[4], green[5]),
        (11, 12, orange[4], orange[5]),
        (4, 10, orange[4], orange[5]),
        (6, 10, red[4], white[6]),
        (8, 10, teal[4], teal[5]),
        (10, 10, pink[4], pink[5]),
    ]
    for cx0, cy0, cm, ch in capsules_t1:
        c.px(cx0, cy0, ch)
        if cx0 + 1 <= 12:
            c.px(cx0 + 1, cy0, cm)
        if cy0 + 1 <= 13:
            c.px(cx0, cy0 + 1, cm)
    # Specular glass glare
    c.px(3, 11, white[6])
    c.px(4, 10, white[6])
    c.px(11, 12, glass[6])
    c.px(12, 11, white[6])

    # 5) Tier 1 Control Panel (x=3..12, y=14..17)
    c.rect(3, 14, 12, 17, cw[5])
    c.hline(3, 12, 14, cw[3])
    # Price sticker & upper dispenser flap
    c.rect(3, 14, 4, 15, red[3])
    c.px(3, 14, yellow[5])
    c.rect(3, 16, 5, 17, steel[2])
    c.hline(3, 5, 16, kuro[1])
    # Chrome rotary crank dial
    c.rect(7, 14, 9, 16, steel[4])
    c.px(7, 14, steel[6])
    c.hline(7, 9, 15, steel[2])
    c.px(8, 15, white[6])
    # Coin slot
    c.vline(11, 14, 15, kuro[1])

    # 6) Mid Red Separator Collar + Eave Shadow (y=18..19)
    c.hline(3, 12, 18, red[4])
    c.hline(3, 12, 19, red[2])
    c.px(2, 18, red[0])
    c.px(13, 18, red[0])
    c.px(2, 19, red[0])
    c.px(13, 19, red[0])

    # 7) Tier 2 Clear Acrylic Capsule Window (x=3..12, y=20..23)
    c.rect(3, 20, 12, 23, glass[1])
    c.hline(3, 12, 20, kuro[1])        # 1px eave shadow under mid collar!
    capsules_t2 = [
        (3, 22, blue[4], blue[5]),
        (5, 22, orange[4], orange[5]),
        (7, 22, pink[4], pink[5]),
        (9, 22, yellow[4], yellow[5]),
        (11, 22, teal[4], teal[5]),
        (4, 21, green[4], green[5]),
        (8, 21, red[4], white[6]),
    ]
    for cx0, cy0, cm, ch in capsules_t2:
        c.px(cx0, cy0, ch)
        if cx0 + 1 <= 12:
            c.px(cx0 + 1, cy0, cm)
        if cy0 + 1 <= 23:
            c.px(cx0, cy0 + 1, cm)
    c.px(3, 22, white[6])
    c.px(4, 21, white[6])
    c.px(12, 22, white[6])

    # 8) Tier 2 Control Panel & Dispenser Chute (x=3..12, y=24..27)
    c.rect(3, 24, 12, 26, cw[5])
    c.rect(3, 25, 5, 27, kuro[0])      # recessed capsule chute
    c.hline(3, 5, 25, steel[2])
    c.px(4, 26, pink[4])               # won capsule peeking out
    c.rect(7, 24, 9, 26, steel[4])
    c.px(7, 24, steel[6])
    c.hline(7, 9, 25, steel[2])
    c.px(8, 25, white[6])
    c.vline(11, 24, 25, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 3. jp-ogv2-st-menucase (1x2 -> 16x32)
#    Pure Orthographic 3/4 Japanese restaurant food-sample showcase:
#    - Strictly vertical left/right edges x=2..13 (ZERO right-side 2px exposure!)
#    - 5px parallel rectangular kawara tile roof top (y=2..6) + 1px bright
#      wood/brass front edge (y=7) + 1px dark eave shadow (y=8)
#    - Illuminated 2-shelf glass display w/ ramen, parfait, tonkatsu & rice
#    - 3px parallel rectangular wooden pedestal ledge top (y=19..21) + 1px
#      shadow (y=22) + carved cedar skirt w/ menu plaque
# ---------------------------------------------------------------------------
def build_menucase() -> Canvas:
    c = Canvas(16, 32)
    kawara = R["kawara"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    cream = R["cream"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    aka = R["aka"]
    yellow = R["yellow"]
    orange = R["orange"]
    pink = R["pink"]
    foliage = R["foliage"]
    ink = R["ink"]
    asphalt = R["asphalt"]
    pave = R["pavement"]

    # 1) Ground shadow & wooden feet
    c.rect(3, 29, 13, 30, pave[0])
    c.rect(4, 29, 12, 29, asphalt[0])
    c.rect(3, 28, 4, 29, dwood[0])
    c.rect(11, 28, 12, 29, dwood[0])

    # 2) Pure Orthographic 3/4 Kawara Mini-Roof Canopy (x=2..13, y=1..8)
    # 5 full rows of parallel rectangular roof top surface (y=2..6) + 1px front lip (y=7) + 1px eave shadow (y=8)
    c.hline(2, 13, 1, kawara[0])
    c.hline(3, 12, 2, kawara[5])       # top ridge bar (row 1 of top)
    for y in range(3, 7):              # rows 2..5 of sloped kawara roof top
        c.hline(3, 12, y, kawara[3] if y < 5 else kawara[4])
        for tx in (4, 7, 10):
            c.px(tx, y, kawara[5])
            c.px(tx + 1, y, kawara[2])
    c.hline(3, 12, 7, cedar[6])        # 1px bright sunlit wood/brass front eave edge!
    c.hline(5, 10, 7, yellow[4])
    c.hline(3, 12, 8, dwood[0])        # 1px dark eave overhang shadow!
    c.vline(2, 1, 8, kawara[0])
    c.vline(13, 1, 8, kawara[0])
    c.px(2, 7, dwood[0])
    c.px(13, 7, dwood[0])
    c.px(2, 8, dwood[0])
    c.px(13, 8, dwood[0])

    # 3) Illuminated Glass Showcase Cabinet (x=2..13, y=9..18) — strictly vertical mullions!
    c.rect(3, 9, 12, 18, wood[1])
    c.vline(2, 9, 18, dwood[0])
    c.vline(13, 9, 18, dwood[0])
    # Warm interior ceiling spotlight strip
    c.hline(3, 12, 9, yellow[5])

    # Upper glass shelf line (y=13)
    c.hline(3, 12, 13, glass[5])
    # Ramen bowl (left, x=3..7, y=10..12)
    c.hline(4, 7, 11, yellow[4])
    c.px(5, 10, white[6])
    c.px(6, 10, pink[5])
    c.hline(4, 7, 12, red[3])
    # Tall Strawberry Parfait (right, x=9..11, y=10..12)
    c.px(10, 10, red[4])
    c.hline(9, 11, 11, white[6])
    c.px(10, 11, pink[4])
    c.px(10, 12, glass[6])

    # Lower display deck (y=14..18)
    # Tonkatsu Teishoku tray (left, x=3..8, y=16..18)
    c.hline(3, 8, 18, dwood[2])
    c.hline(4, 7, 17, white[5])
    c.hline(5, 7, 16, orange[4])
    c.px(6, 16, cedar[4])
    c.px(4, 16, foliage[5])
    # Steamed rice & lacquer miso bowl (right, x=9..12, y=17..18)
    c.hline(9, 11, 17, white[6])
    c.hline(9, 11, 18, aka[2])

    # Crisp glass reflection pixels
    c.px(3, 11, white[6])
    c.px(4, 10, glass[6])
    c.px(11, 15, glass[6])
    c.px(12, 14, white[6])

    # 4) Orthographic 3/4 Cedar Pedestal Ledge & Base (x=2..13, y=19..28)
    # 3px visible wooden pedestal top plane (y=19..21) + 1px overhang shadow (y=22)
    c.hline(3, 12, 19, cedar[4])
    c.hline(3, 12, 20, cedar[5])
    c.hline(3, 12, 21, cedar[6])       # 1px bright front edge of lower counter ledge
    c.hline(3, 12, 22, dwood[0])       # 1px dark overhang shadow onto wooden skirt
    c.rect(3, 23, 12, 27, wood[3])
    c.box(4, 23, 11, 27, wood[2], wood[1])
    # Small cream menu plaque on front skirt
    c.rect(6, 24, 9, 26, cream[5])
    c.px(6, 24, cream[6])
    c.px(7, 25, ink[1])
    c.px(8, 25, red[3])
    c.vline(2, 19, 28, dwood[0])
    c.vline(13, 19, 28, dwood[0])
    c.hline(2, 13, 28, dwood[0])

    return c


# ---------------------------------------------------------------------------
# 4. jp-ogv2-st-signbox (1x2 -> 16x32)
#    Pure Orthographic 3/4 Illuminated Japanese alley standing signboard:
#    - Strictly vertical left/right edges x=3..12 on body, x=2..13 on base
#    - 5px parallel rectangular brushed aluminum top surface (y=2..6) +
#      1px bright front edge (y=7) + 1px dark eave shadow (y=8..9)
#    - Glowing cream acrylic face w/ red shop crest & vertical kanji
#    - 4px parallel rectangular steel base plate top (y=25..28) + rubber feet
# ---------------------------------------------------------------------------
def build_signbox() -> Canvas:
    c = Canvas(16, 32)
    steel = R["steel"]
    cream = R["cream"]
    yellow = R["yellow"]
    red = R["red"]
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    pave = R["pavement"]

    # 1) Compact symmetric ground shadow & rubber caster feet
    c.rect(3, 29, 13, 30, pave[0])
    c.rect(4, 29, 12, 30, asphalt[0])

    # 2) Orthographic 3/4 Brushed Stainless Top Housing Cap (x=3..12, y=1..8)
    # 5 full rows of parallel rectangular metal top (y=2..6) + 1px front lip (y=7) + 1px eave shadow (y=8)
    c.hline(3, 12, 1, steel[0])
    c.rect(4, 2, 11, 6, steel[4])
    c.hline(4, 11, 3, steel[5])
    c.hline(4, 11, 5, steel[5])
    c.px(5, 4, steel[3])               # top plate seam rivets
    c.px(10, 4, steel[3])
    c.hline(4, 11, 7, steel[6])        # 1px bright sunlit front edge line!
    c.hline(4, 11, 8, kuro[0])         # 1px dark metal eave overhang shadow!
    c.vline(3, 1, 8, steel[0])
    c.vline(12, 1, 8, steel[0])

    # 3) Illuminated Vertical Rectangular Lightbox Body (x=3..12, y=9..24)
    c.vline(3, 9, 24, steel[0])
    c.vline(12, 9, 24, steel[0])

    # Glowing cream acrylic panel (x=4..11, y=9..23)
    c.rect(4, 9, 11, 23, cream[5])
    c.rect(5, 13, 10, 22, cream[6])    # bright backlit core
    c.vline(4, 13, 22, yellow[5])      # warm inner tube edge glow

    # Crimson header crest (y=9..12, with 1px upper eave shadow tint at y=9)
    c.rect(4, 9, 11, 12, red[3])
    c.hline(4, 11, 9, red[1])          # subtle cast shadow under metal cap eave
    c.hline(5, 10, 10, red[4])
    c.rect(7, 10, 8, 11, cream[6])

    # Vertical dark-ink Japanese shop calligraphy (x=6..9, y=14..21)
    # Glyph 1 (y=14..16)
    c.hline(6, 9, 14, ink[0])
    c.vline(7, 14, 16, ink[0])
    c.px(6, 16, ink[1])
    c.px(9, 16, ink[1])
    # Glyph 2 (y=18..20)
    c.box(6, 18, 9, 20, cream[6], ink[0])
    # Red hanko seal stamp + bottom red trim
    c.rect(9, 21, 10, 22, red[3])
    c.hline(4, 11, 23, red[3])
    c.hline(3, 12, 24, steel[0])

    # 4) Orthographic 3/4 Heavy Steel Pedestal Base Plate (x=2..13, y=25..29)
    # 3px parallel rectangular steel base top (y=25..27) + 1px bright front edge (y=28) + 1px dark rim (y=29)
    c.rect(3, 25, 12, 27, steel[4])
    c.hline(4, 11, 25, steel[2])       # contact shadow directly under lightbox
    c.hline(3, 12, 27, steel[5])
    c.hline(3, 12, 28, steel[6])       # 1px bright front edge of base plate
    c.hline(2, 13, 29, steel[0])
    c.vline(2, 25, 29, steel[0])
    c.vline(13, 25, 29, steel[0])
    c.px(3, 29, kuro[0])
    c.px(12, 29, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 5. jp-ogv2-st-swing-sm (2x2 -> 32x32)
#    Pure Orthographic 3/4 Symmetric Neighborhood Park Single Swing:
#    - Top horizontal crossbar w/ unbroken 4px bright top plane (y=2..5) +
#      1px crisp front edge line (y=6) + 2px shaded front face (y=7..8) +
#      1px dark underside (y=9), flanked by 4px-top yellow bolted peak brackets
#    - Symmetric front & back tubular teal A-frame legs w/ 3/4 concrete
#      anchor pads (ZERO rightward oblique skew, clean 1px air gap beside seat)
#    - Suspended cedar plank seat w/ unbroken 5px bright parallel rectangular
#      top surface (y=16..20) + 1px bright front edge line (y=21) + 2px dark
#      vertical front thickness (y=22..23) matching view34-guide "OK seat: top 5"
# ---------------------------------------------------------------------------
def build_swing_sm() -> Canvas:
    c = Canvas(32, 32)
    teal = R["teal"]
    midori = R["midori"]
    yellow = R["yellow"]
    orange = R["orange"]
    steel = R["steel"]
    cedar = R["cedar"]
    cream = R["cream"]
    wood = R["wood"]
    conc = R["concrete"]
    asphalt = R["asphalt"]
    pave = R["pavement"]

    # 1) Individual Ground Contact Shadows (under pads + floating oval shadow under seat)
    # Back pad contact shadows
    c.rect(5, 24, 8, 25, pave[0])
    c.rect(24, 24, 27, 25, pave[0])
    # Front pad contact shadows (top-left light -> bottom-right offset)
    c.rect(2, 30, 6, 30, pave[0])
    c.px(6, 29, pave[0])
    c.rect(27, 30, 31, 30, pave[0])
    c.px(31, 29, pave[0])
    # Floating cast shadow on ground directly beneath suspended wooden seat
    c.rect(11, 28, 20, 29, pave[0])
    c.px(10, 28, pave[0])
    c.px(21, 28, pave[0])
    c.rect(13, 28, 18, 28, asphalt[0])

    # 2) Back A-Frame Concrete Anchor Pads (x=4..7 & x=24..27, y=21..24) & Back Legs
    for bx0 in (4, 24):
        c.hline(bx0, bx0 + 3, 21, conc[0])
        c.hline(bx0 + 1, bx0 + 2, 22, conc[5])   # 3/4 pad top
        c.hline(bx0 + 1, bx0 + 2, 23, conc[6])   # bright front edge of pad
        c.hline(bx0 + 1, bx0 + 2, 24, conc[2])   # front face
        c.hline(bx0, bx0 + 3, 24, conc[0])
        c.hline(bx0 + 1, bx0 + 2, 24, conc[2])
        c.vline(bx0, 21, 24, conc[0])
        c.vline(bx0 + 3, 21, 24, conc[0])

    # Back vertical support legs (shaded behind front legs, x=5..7 & x=24..26, y=9..21)
    for y in range(9, 22):
        c.px(5, y, teal[0])
        c.px(6, y, teal[3])
        c.px(7, y, teal[0])
        c.px(24, y, teal[0])
        c.px(25, y, teal[3])
        c.px(26, y, teal[0])

    # 3) 3/4 Side Cross-Brace Bars connecting front leg to back leg (y=16..18)
    c.hline(4, 6, 16, teal[5])
    c.hline(4, 6, 17, teal[2])
    c.hline(4, 6, 18, teal[0])
    c.hline(25, 27, 16, teal[5])
    c.hline(25, 27, 17, teal[2])
    c.hline(25, 27, 18, teal[0])

    # 4) Front A-Frame Concrete Anchor Pads (x=1..5 & x=26..30, y=25..30 -> 3px top + 1px front)
    for fx0 in (1, 26):
        c.hline(fx0, fx0 + 4, 25, conc[0])
        c.rect(fx0 + 1, 26, fx0 + 3, 27, conc[5])  # 2px top fill
        c.hline(fx0 + 1, fx0 + 3, 28, conc[6])     # 3rd top row: bright front edge
        c.hline(fx0 + 1, fx0 + 3, 29, conc[2])     # dark front thickness
        c.hline(fx0, fx0 + 4, 30, conc[0])
        c.vline(fx0, 25, 30, conc[0])
        c.vline(fx0 + 4, 25, 30, conc[0])

    # Symmetric Front Splayed Tubular Legs (100% mirrored around x=15.5, top-left lit)
    for y in range(9, 27):
        if y <= 13:
            lx = 3
        elif y <= 20:
            lx = 2
        else:
            lx = 1
        rx = 28 - lx  # exact mirror so [lx..lx+3] <-> [rx..rx+3] sums to 31
        for x0 in (lx, rx):
            c.px(x0, y, teal[0])
            c.px(x0 + 1, y, teal[5])
            c.px(x0 + 2, y, teal[3])
            c.px(x0 + 3, y, teal[0])
    # Clean seating collar on front concrete pad top
    c.hline(2, 3, 26, teal[2])
    c.hline(28, 29, 26, teal[2])

    # 5) Top Horizontal Crossbar Beam (x=3..28, y=1..9)
    #    Unbroken 4px bright top plane (y=2..5) + 1px crisp front edge (y=6) +
    #    2px dark front face (y=7..8) + 1px dark underside contour (y=9)!
    c.hline(3, 28, 1, teal[0])
    c.rect(4, 2, 27, 5, teal[4])       # 4 FULL ROWS of bright sunlit top surface!
    c.hline(4, 27, 6, teal[5])         # 1px crisp brightest front edge line!
    c.hline(9, 22, 6, midori[7])       # subtle center specular gleam along front edge
    c.hline(4, 27, 7, teal[2])         # front face shade row 1
    c.hline(4, 27, 8, teal[1])         # front face shade row 2 (2px front shade!)
    c.hline(3, 28, 9, teal[0])         # 1px dark underside contour
    c.vline(3, 1, 9, teal[0])          # strictly vertical left end
    c.vline(28, 1, 9, teal[0])         # strictly vertical right end

    # Bolted Yellow/Orange Peak Brackets sharing the EXACT 4px-top + 1px-edge + 2px-front profile
    for jx in (4, 24):
        c.hline(jx, jx + 3, 1, orange[0])
        c.rect(jx, 2, jx + 3, 5, yellow[4])      # 4px bright yellow top plane (y=2..5)
        c.px(jx + 1, 3, orange[3])               # subtle top bolt rivet
        c.hline(jx, jx + 3, 6, yellow[5])        # 1px brightest front edge line (y=6)
        c.hline(jx, jx + 3, 7, orange[2])        # front shade row 1 (y=7)
        c.hline(jx, jx + 3, 8, orange[1])        # front shade row 2 (y=8)
        c.hline(jx, jx + 3, 9, orange[0])        # dark underside (y=9)
    # Subtle 1px material seam separating yellow end brackets from teal center beam
    c.vline(8, 2, 5, teal[3])
    c.vline(23, 2, 5, teal[3])

    # 6) Galvanized Suspension Chains (hanging strictly BELOW y=9 so crossbar stays 100% unbroken!)
    for cx_ch in (10, 21):
        # Under-beam swivel eye at y=9..10
        c.px(cx_ch, 9, steel[2])
        for cy in range(10, 16):
            c.px(cx_ch, cy, steel[6] if cy % 2 == 0 else steel[3])
            if cx_ch == 10:
                c.px_if_clear(cx_ch + 1, cy, steel[0])
            else:
                c.px_if_clear(cx_ch - 1, cy, steel[0])

    # 7) Orthographic 3/4 Cedar Plank Swing Seat (x=9..22, y=15..24)
    #    Exact view34-guide "OK: seat top 5 + legs" structure:
    #    - y=15: 1px dark wood back outline
    #    - y=16..20: 5 FULL ROWS of bright parallel rectangular wooden top surface!
    #    - y=21: 1px crisp brightest front edge line!
    #    - y=22..23: 2px dark brown vertical front thickness!
    #    - y=24: 1px dark wood bottom outline
    c.hline(9, 22, 15, wood[0])
    c.rect(10, 16, 21, 20, cedar[5])   # 5px unbroken bright sunlit cedar top plane!
    # Subtle 1px wood-grain flecks (no horizontal stripe splitting the 5px plane)
    c.px(13, 17, cedar[4])
    c.px(18, 19, cedar[4])
    c.hline(10, 21, 21, cream[5])      # 1px crisp bright front edge line!
    c.px(10, 21, cedar[6])
    c.px(21, 21, cedar[6])
    c.hline(10, 21, 22, wood[3])       # dark vertical front face row 1
    c.hline(10, 21, 23, wood[2])       # dark vertical front face row 2 (2px front face!)
    c.hline(9, 22, 24, wood[0])
    c.vline(9, 15, 24, wood[0])        # strictly vertical left edge
    c.vline(22, 15, 24, wood[0])       # strictly vertical right edge

    # Chain links descend continuously over the back edge (y=15..16) into U-bolt anchors (y=17..18)
    for ax in (10, 21):
        c.px(ax, 15, steel[3])
        c.px(ax, 16, steel[5])
        c.px(ax, 17, steel[6])
        c.px(ax, 18, steel[2])

    return c


# ---------------------------------------------------------------------------
# 6. jp-ogv2-prop-utility-pole (2x5 -> 32x80)
#    Orthographic 3/4 Japanese Concrete Utility Pole:
#    - Double-curved 5px elliptical concrete pole top cap (y=2..8)
#    - 2-tier galvanized steel crossarms w/ 3px flat top surface (y=13..15,
#      y=24..26) + 1px front face + 1px dark underside + 4 insulators each
#    - Pole-mounted cylindrical grey transformer w/ double-curved 5px
#      elliptical top lid (y=31..38) & curved rim shadow + HV bushings
#    - Municipal plaque, yellow/kuro safety wrap & 4px elliptical concrete curb base
# ---------------------------------------------------------------------------
def build_utility_pole() -> Canvas:
    c = Canvas(32, 80)
    conc = R["concrete"]
    pave = R["pavement"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    brick = R["brick"]
    yellow = R["yellow"]
    blue = R["blue"]
    kuro = R["kuro"]
    ink = R["ink"]

    # 1) Ground Contact Shadow (y=73..78)
    c.ellipse(17.0, 76.0, 8.0, 2.5, pave[0])
    c.rect(10, 74, 24, 77, pave[0])
    c.rect(11, 75, 22, 76, asphalt[0])

    # 2) Cylindrical Concrete Pole Shaft (x=11..18 upper, x=10..19 lower)
    for y in range(6, 42):
        cols = [conc[0], conc[3], conc[5], conc[6], conc[5], conc[3], conc[2], conc[0]]
        for dx, col in enumerate(cols):
            c.px(11 + dx, y, col)
    for y in range(42, 72):
        cols = [conc[0], conc[2], conc[4], conc[6], conc[5], conc[4], conc[3], conc[2], conc[1], conc[0]]
        for dx, col in enumerate(cols):
            c.px(10 + dx, y, col)

    # Double-Curved 5px Elliptical Concrete Pole Top Cap (x=11..18, y=2..8)
    draw_ellipse_cap(
        c,
        x0=11,
        x1=18,
        y_top=2,
        fill_rows=5,
        outline=conc[0],
        top_hi=conc[6],
        top_mid=conc[5],
        front_lip=white[5],
        rim_shadow=conc[1],
    )
    # Subtle center spin-cast core depression on the 5px top ellipse
    c.hline(14, 15, 5, conc[4])

    # Spin-cast curved seam rings along pole shaft
    for ry in (30, 42, 54):
        x0, x1 = (12, 17) if ry < 42 else (11, 18)
        c.hline(x0, x1, ry, conc[2])
        c.hline(x0 + 1, x1 - 1, ry + 1, conc[5])

    # Steel climbing step bolts
    for idx, sy in enumerate((45, 49, 53, 57)):
        if idx % 2 == 0:
            c.hline(8, 9, sy, steel[5])
            c.hline(8, 9, sy + 1, steel[0])
        else:
            c.hline(20, 21, sy, steel[4])
            c.hline(20, 21, sy + 1, steel[0])

    # 3) Galvanized Steel V-Brace Struts (behind crossarms)
    for brace_y in (17, 28):
        c.line(7, brace_y, 11, brace_y + 4, steel[2])
        c.line(8, brace_y, 11, brace_y + 3, steel[4])
        c.line(22, brace_y, 18, brace_y + 4, steel[2])
        c.line(21, brace_y, 18, brace_y + 3, steel[1])
        c.hline(11, 18, brace_y + 4, steel[3])

    # 4) 2-Tier Galvanized Steel Crossarms w/ 3px Orthographic Top Plane! (x=2..29)
    for tier, ay in enumerate((12, 23)):
        c.hline(2, 29, ay, steel[0])
        c.hline(3, 28, ay + 1, steel[4])       # 3/4 top row 1
        c.hline(3, 28, ay + 2, steel[5])       # 3/4 top row 2
        c.hline(3, 28, ay + 3, steel[6])       # 3/4 top row 3 (bright front edge!)
        c.hline(3, 28, ay + 4, steel[2])       # 1px shaded vertical front face
        c.hline(2, 29, ay + 5, steel[0])       # 1px dark underside contour
        c.vline(2, ay, ay + 5, steel[0])
        c.vline(29, ay, ay + 5, steel[0])
        # Pole mounting U-bracket
        c.box(13, ay + 1, 16, ay + 4, steel[4], steel[1])
        c.hline(14, 15, ay + 2, white[6])

        # 4 Porcelain/Glass Pin Insulators perched on the 3px crossarm top surface
        ins_hi = white[6] if tier == 0 else glass[6]
        ins_mid = cw[4] if tier == 0 else glass[4]
        for ix in (4, 8, 21, 25):
            c.hline(ix, ix + 1, ay - 2, kuro[1])
            c.hline(ix, ix + 1, ay - 1, ins_hi)
            c.hline(ix, ix + 1, ay, ins_mid)
            c.hline(ix, ix + 1, ay + 1, steel[2])

    # Jumper wires connecting crossarms to transformer bushings
    c.line(5, 18, 5, 20, kuro[1])
    c.line(22, 18, 22, 20, kuro[1])
    c.line(26, 18, 26, 20, kuro[1])
    c.line(22, 29, 22, 31, kuro[1])
    c.line(26, 29, 27, 31, kuro[0])

    # 5) Pole-Mounted Cylindrical Transformer w/ 5px Double-Curved Elliptical Top Cap
    # Steel pole mounting straps
    for my in (37, 46):
        c.hline(11, 19, my, steel[4])
        c.hline(11, 19, my + 1, steel[1])

    # Transformer cylindrical body (x=19..30, width 12px, y=35..50)
    for y in range(36, 50):
        t_cols = [
            ibushi[0], ibushi[3], ibushi[5], ibushi[6], ibushi[5], ibushi[4],
            ibushi[4], ibushi[3], ibushi[2], ibushi[1], ibushi[1], ibushi[0],
        ]
        for dx, col in enumerate(t_cols):
            c.px(19 + dx, y, col)
    # Rounded elliptical bottom contour of transformer tank (y=49..51)
    c.hline(20, 29, 49, ibushi[1])
    c.px(19, 49, ibushi[0])
    c.px(30, 49, ibushi[0])
    c.hline(20, 29, 50, ibushi[0])
    c.hline(22, 27, 50, ibushi[1])
    c.hline(21, 28, 51, ibushi[0])

    # Double-Curved 5px Elliptical Transformer Lid (x=19..30, y=31..38)
    draw_ellipse_cap(
        c,
        x0=19,
        x1=30,
        y_top=31,
        fill_rows=5,
        outline=ibushi[0],
        top_hi=ibushi[6],
        top_mid=ibushi[5],
        front_lip=white[5],
        rim_shadow=ibushi[1],
    )
    # Center lifting lug + 2 compact brown porcelain bushings on back of ellipse lid
    c.hline(24, 25, 34, white[6])
    for bx in (22, 27):
        c.px(bx, 30, kuro[0])
        c.px(bx, 31, white[6])
        c.px(bx, 32, brick[3])
        c.px(bx, 33, brick[1])

    # Cooling ribs & white "50" kVA stencil on transformer cylinder front
    c.hline(20, 29, 42, ibushi[2])
    c.hline(20, 29, 46, ibushi[2])
    c.px(22, 43, white[5])
    c.px(23, 43, white[5])
    c.px(22, 44, white[5])
    c.px(25, 43, white[5])
    c.px(25, 44, white[5])

    # Drop conduit from transformer
    c.line(21, 51, 19, 53, kuro[0])
    c.vline(19, 53, 68, kuro[1])

    # 6) Municipal Address Plaque (x=13..16, y=47..53)
    c.rect(13, 47, 16, 53, white[5])
    c.hline(13, 16, 47, blue[3])
    c.px(14, 49, ink[1])
    c.px(15, 51, ink[1])

    # 7) Yellow-and-Dark Hazard Warning Wrap (y=58..68, strictly kuro[0..2], 0px #000000)
    y_cyl = [yellow[1], yellow[3], yellow[5], yellow[5], yellow[4], yellow[3], yellow[2], yellow[1]]
    k_cyl = [kuro[0], kuro[1], kuro[2], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]
    c.hline(11, 18, 57, kuro[0])
    for y in range(58, 69):
        c.px(10, y, kuro[0])
        c.px(19, y, kuro[0])
        for dx in range(8):
            x = 11 + dx
            is_yellow = ((x + y) // 2) % 2 == 0
            c.px(x, y, y_cyl[dx] if is_yellow else k_cyl[dx])

    # 8) Molded Cylindrical Concrete Base Collar w/ 4px Rounded Elliptical Top Ring (x=9..20, y=68..76)
    for y in range(71, 76):
        b_cols = [
            pave[0], pave[2], pave[4], pave[5], pave[6], pave[5],
            pave[4], pave[3], pave[2], pave[1], pave[1], pave[0],
        ]
        for dx, col in enumerate(b_cols):
            c.px(9 + dx, y, col)
    draw_ellipse_cap(
        c,
        x0=9,
        x1=20,
        y_top=68,
        fill_rows=4,
        outline=pave[0],
        top_hi=pave[5],
        top_mid=pave[4],
        front_lip=pave[6],
        rim_shadow=pave[1],
    )
    # Re-seat pole base cleanly into center of elliptical base collar top (y=68..70)
    for y in range(68, 71):
        for dx, col in enumerate([kuro[0], conc[3], conc[5], conc[6], conc[4], conc[3], conc[2], kuro[0]]):
            c.px(11 + dx, y, col)
    c.hline(12, 17, 71, pave[2])
    c.hline(10, 19, 75, pave[1])
    c.hline(11, 18, 76, pave[0])

    return c


# ---------------------------------------------------------------------------
# 7. jp-ogv2-prop-mirror2 (2x3 -> 32x48)
#    Orthographic 3/4 Japanese Dual Orange Hooded Convex Intersection Mirror:
#    - Both orange hoods tilted in 3/4 view showing 5px broad sunlit orange
#      top dome/visor surfaces (y=3..7) + 1px bright front visor brim (y=8) +
#      1px dark overhang shadow (y=9) above foreshortened convex lenses
#    - Central steel post topped with a 4px double-curved elliptical steel cap
#      (y=5..10) + 3px-top horizontal T-bracket arm
#    - Bottom cylindrical concrete curb base w/ 5px double-curved elliptical
#      top cap (y=36..42)
# ---------------------------------------------------------------------------
def build_mirror2() -> Canvas:
    c = Canvas(32, 48)
    orange = R["orange"]
    red = R["red"]
    yellow = R["yellow"]
    white = R["white"]
    steel = R["steel"]
    glass = R["glass"]
    foliage = R["foliage"]
    conc = R["concrete"]
    pave = R["pavement"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    ink = R["ink"]

    # 1) Ground Contact Shadow (y=43..46)
    c.ellipse(16.5, 44.5, 7.5, 2.2, pave[0])
    c.rect(11, 43, 22, 45, pave[0])
    c.rect(12, 44, 20, 45, asphalt[0])

    # 2) Cylindrical Concrete Curb Base w/ Double-Curved 5px Elliptical Top Cap (x=10..21, y=36..45)
    for y in range(40, 45):
        b_cols = [
            conc[0], conc[2], conc[4], conc[5], conc[6], conc[5],
            conc[4], conc[3], conc[2], conc[1], conc[1], conc[0],
        ]
        for dx, col in enumerate(b_cols):
            c.px(10 + dx, y, col)
    c.hline(11, 20, 44, conc[1])
    c.hline(11, 20, 45, conc[0])
    c.px(10, 44, CLEAR)
    c.px(21, 44, CLEAR)

    draw_ellipse_cap(
        c,
        x0=10,
        x1=21,
        y_top=36,
        fill_rows=5,
        outline=conc[0],
        top_hi=conc[6],
        top_mid=conc[5],
        front_lip=white[5],
        rim_shadow=conc[1],
    )

    # 3) Cylindrical Steel Post w/ White & Yellow Reflective Stripes (x=13..18, y=8..39)
    for y in range(8, 40):
        if y < 28:
            p_cols = [steel[0], steel[3], steel[6], steel[5], steel[2], steel[0]]
        else:
            stripe_yellow = ((y - 28) // 3) % 2 == 0
            if stripe_yellow:
                p_cols = [orange[0], yellow[3], yellow[5], yellow[4], yellow[2], orange[0]]
            else:
                p_cols = [steel[0], white[4], white[6], white[5], white[3], steel[0]]
        for dx, col in enumerate(p_cols):
            c.px(13 + dx, y, col)
    # Curved base ring where post seats into the 5px elliptical concrete base cap
    c.hline(14, 17, 39, conc[2])
    c.hline(13, 18, 38, steel[1])

    # Double-Curved 4px Elliptical Steel Cap at Pole Summit (x=13..18, y=5..10)
    draw_ellipse_cap(
        c,
        x0=13,
        x1=18,
        y_top=5,
        fill_rows=4,
        outline=steel[0],
        top_hi=steel[6],
        top_mid=steel[5],
        front_lip=white[6],
        rim_shadow=steel[1],
    )

    # Horizontal Steel T-Bracket Arm w/ 3px Orthographic Top Flange (x=10..21, y=12..16)
    c.hline(10, 21, 12, steel[0])
    c.hline(11, 20, 13, steel[4])
    c.hline(11, 20, 14, steel[6])      # bright 3/4 top front lip of bracket
    c.hline(11, 20, 15, steel[2])      # shaded front face
    c.hline(10, 21, 16, steel[0])
    # Center pole collar clamp
    c.box(13, 12, 18, 16, steel[4], steel[0])
    c.hline(14, 17, 13, steel[6])
    c.hline(14, 17, 15, steel[2])

    # Caution Plaque ("注意") mounted on center pole (x=13..18, y=20..26)
    # Give plaque a 2px top bevel + crisp front face
    c.hline(13, 18, 20, red[0])
    c.hline(13, 18, 21, red[4])
    c.box(13, 22, 18, 27, white[5], red[2])
    c.hline(14, 17, 23, ink[0])
    c.hline(14, 17, 25, red[3])

    # 4) Dual Orthographic 3/4 Orange Hooded Convex Mirrors
    # Left mirror: x=1..12 (width 12), Right mirror: x=19..30 (width 12)
    def draw_hooded_mirror_34(x0: int, x1: int) -> None:
        # --- Curved 5px Sunlit 3/4 Orange Top Dome / Visor Hood (y=2..8) ---
        # y=2: rounded back top outline
        c.hline(x0 + 3, x1 - 3, 2, orange[0])
        # y=3: top dome row 1 (fill 6px)
        c.hline(x0 + 1, x0 + 2, 3, orange[0])
        c.hline(x1 - 2, x1 - 1, 3, orange[0])
        c.hline(x0 + 3, x1 - 3, 3, orange[4])
        # y=4: top dome row 2 (fill 8px, sunlit apex)
        c.hline(x0, x0 + 1, 4, orange[0])
        c.hline(x1 - 1, x1, 4, orange[0])
        c.hline(x0 + 2, x1 - 2, 4, orange[5])
        # y=5: top dome row 3 (fill 10px, broad dome plane + specular highlight)
        c.px(x0, 5, orange[0])
        c.px(x1, 5, orange[0])
        c.hline(x0 + 1, x1 - 1, 5, orange[5])
        c.hline(x0 + 3, x1 - 3, 5, yellow[4])
        # y=6: top dome row 4 (fill 10px)
        c.px(x0, 6, orange[0])
        c.px(x1, 6, orange[0])
        c.hline(x0 + 1, x1 - 1, 6, orange[4])
        # y=7: top dome row 5 + arched center front visor brim!
        c.px(x0, 7, orange[0])
        c.px(x1, 7, orange[0])
        c.hline(x0 + 1, x0 + 2, 7, orange[4])
        c.hline(x1 - 2, x1 - 1, 7, orange[4])
        c.hline(x0 + 3, x1 - 3, 7, orange[5])

        # y=8: arched side visor brim + deep curved center overhang shadow!
        c.px(x0, 8, orange[0])
        c.px(x1, 8, orange[0])
        c.px(x0 + 1, 8, orange[3])
        c.px(x1 - 1, 8, orange[3])
        c.px(x0 + 2, 8, orange[5])
        c.px(x1 - 2, 8, orange[5])
        c.hline(x0 + 3, x1 - 3, 8, kuro[0])

        # y=9: curved side visor shadow + curved upper white mirror gasket!
        c.px(x0, 9, orange[0])
        c.px(x1, 9, orange[0])
        c.px(x0 + 1, 9, orange[3])
        c.px(x1 - 1, 9, orange[2])
        c.px(x0 + 2, 9, kuro[0])
        c.px(x1 - 2, 9, kuro[0])
        c.hline(x0 + 3, x1 - 3, 9, white[4])

        # --- Foreshortened 3/4 Elliptical Convex Mirror Lens (y=10..13, 8px wide x 4px tall) ---
        for y in range(10, 14):
            c.px(x0, y, orange[0])
            c.px(x1, y, orange[0])
            c.px(x0 + 1, y, white[5] if y < 13 else white[4])
            c.px(x1 - 1, y, white[3])
            for x in range(x0 + 2, x1 - 1):
                if y == 10:
                    c.px(x, y, glass[4])
                elif y == 11:
                    c.px(x, y, glass[5])
                elif y == 12:
                    c.px(x, y, foliage[3] if (x + y) % 2 == 0 else pave[3])
                else:
                    c.px(x, y, glass[2])

        # y=14: curved lower white gasket & side orange bezel (stepping in!)
        c.px(x0 + 1, 14, orange[0])
        c.px(x1 - 1, 14, orange[0])
        c.px(x0 + 2, 14, orange[2])
        c.px(x1 - 2, 14, red[1])
        c.hline(x0 + 3, x1 - 3, 14, white[4])

        # y=15..16: rounded bottom orange chin contour
        c.hline(x0 + 1, x0 + 2, 15, orange[0])
        c.hline(x1 - 2, x1 - 1, 15, orange[0])
        c.hline(x0 + 3, x1 - 3, 15, red[1])
        c.hline(x0 + 3, x1 - 3, 16, orange[0])

        # Crisp curved specular glare on foreshortened convex lens
        c.px(x0 + 2, 11, white[6])
        c.px(x0 + 3, 10, white[6])
        c.px(x0 + 2, 12, glass[6])
        c.px(x1 - 2, 13, glass[5])

    draw_hooded_mirror_34(1, 12)
    draw_hooded_mirror_34(19, 30)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("jp-ogv2-st-yatai-tako.png", build_yatai_tako),
        ("jp-ogv2-st-gacha.png", build_gacha),
        ("jp-ogv2-st-menucase.png", build_menucase),
        ("jp-ogv2-st-signbox.png", build_signbox),
        ("jp-ogv2-st-swing-sm.png", build_swing_sm),
        ("jp-ogv2-prop-utility-pole.png", build_utility_pole),
        ("jp-ogv2-prop-mirror2.png", build_mirror2),
    ]
    for fname, fn in targets:
        canvas = fn()
        out_path = OUT_DIR / fname
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
