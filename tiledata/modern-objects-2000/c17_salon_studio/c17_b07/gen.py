#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b07
도예공방·목공방·가죽·금속공예 작업실 10종 (Artisan Craft & Makerspace Studios)
1-Pass Blank-Slate Pixel Art Generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    r = int(hx[0:2], 16)
    g = int(hx[2:4], 16)
    b = int(hx[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


R: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PAL_DATA["ramps"].items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in R.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.pix = self.img.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def wood_top(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        base_idx: int = 4,
        hi_idx: int = 5,
        grain_idx: int = 3,
    ) -> None:
        """Draw textured horizontal 3/4 wood plank top surface."""
        for y in range(y0, y1 + 1):
            row_col = ramp[hi_idx] if (y - y0) % 3 == 0 else ramp[base_idx]
            for x in range(x0, x1 + 1):
                c = row_col
                if ((x * 7 + y * 13) % 11 == 0) and x0 + 1 < x < x1 - 1:
                    c = ramp[grain_idx]
                elif ((x * 5 + y * 3) % 17 == 0) and (y - y0) < 2:
                    c = ramp[min(hi_idx + 1, len(ramp) - 1)]
                self.px(x, y, c)

    def validate(self, item_id: str) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.pix[x, y]
                assert a in (0, 255), f"{item_id}: alpha violation {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{item_id}: #000000 at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{item_id}: off-palette {(r,g,b)} at ({x},{y})"


# ==============================================================================
# 1. mo2k-c17-pottery-wheel (2x2 = 32x32, Form-Class C)
#    도예공방 전동 물레 & 흙 반죽 그릇
# ==============================================================================
def gen_pottery_wheel() -> Image.Image:
    c = Canvas(2, 2)
    sh = R["pavement"][0]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    tl = R["tile"]
    cd = R["cedar"]
    wd = R["wood"]
    br = R["brick"]
    ak = R["aka"]
    yl = R["yellow"]
    cr = R["cream"]

    # Ground contact shadows (offset down-right for 3/4 lighting)
    c.ellipse(11.5, 27.0, 9.5, 2.6, sh)
    c.ellipse(25.0, 28.0, 5.2, 2.2, sh)

    # Rear wheel leg (higher & darker for Class C 3/4 depth)
    c.rect(10, 20, 12, 24, st[1])
    c.vline(10, 20, 24, st[2])
    c.hline(10, 12, 24, kr[1])

    # Lower electric motor chassis beneath splash pan
    c.box(5, 17, 16, 23, tl[2], tl[0])
    c.hline(6, 15, 18, tl[3])
    c.hline(7, 11, 20, tl[0])
    c.hline(7, 11, 21, tl[1])
    c.px(14, 20, R["green"][4])  # active motor power LED
    c.px(14, 21, kr[1])

    # Front two angled tubular steel legs (lower & brighter)
    for lx, shade in ((3, st[4]), (16, st[3])):
        c.rect(lx, 18, lx + 2, 27, st[2])
        c.vline(lx, 18, 26, shade)
        c.vline(lx + 2, 18, 26, st[0])
        c.hline(lx, lx + 2, 27, kr[1])

    # Foot speed-control pedal on floor (x=14..19, y=25..28) + cord
    c.px(15, 23, kr[1])
    c.px(15, 24, kr[1])
    c.box(14, 25, 19, 28, kr[2], kr[0])
    c.hline(15, 18, 26, st[3])
    c.px(16, 27, kr[4])

    # Integrated side tool tray on right side of wheel body (x=16..21, y=8..14)
    c.box(16, 8, 21, 14, cw[2], cw[0])
    c.hline(17, 20, 9, cw[4])
    # Water bowl in tray
    c.rect(17, 11, 19, 13, tl[2])
    c.hline(17, 18, 11, R["glass"][5])
    c.px(18, 12, R["glass"][4])
    # Bright yellow potter's sponge on tray rim
    c.rect(18, 7, 20, 9, yl[3])
    c.hline(18, 20, 7, yl[5])
    c.px(19, 8, yl[4])

    # Circular 3/4 splash pan outer skirt (front thickness 3~4px)
    c.ellipse(10.5, 13.8, 9.2, 5.2, cw[0])
    c.ellipse(10.5, 13.3, 8.5, 4.6, cw[2])
    c.ellipse(10.5, 12.6, 8.4, 4.3, cw[3])
    # Highlight on front-left curved splash pan wall
    for x in range(4, 12):
        c.px(x, 16, cw[4])
    # Recessed splash pan top ellipse
    c.ellipse(10.5, 10.6, 8.5, 4.6, cw[0])
    c.ellipse(10.5, 10.6, 7.8, 3.9, cw[5])
    c.ellipse(10.5, 11.0, 7.1, 3.3, R["stone"][2])
    # Wet terracotta slip swirls inside pan
    for sx, sy in ((5, 11), (6, 12), (14, 12), (15, 11), (7, 13), (13, 13)):
        c.px(sx, sy, R["soil"][3])
    c.px(6, 10, ak[5])
    c.px(15, 15, ak[5])  # drip on outer pan lip

    # Metal spinning wheel-head disc inside splash pan
    c.ellipse(10.5, 11.5, 4.8, 2.2, st[2])
    c.ellipse(10.5, 11.3, 4.2, 1.8, st[5])
    c.hline(8, 12, 11, st[6])

    # Freshly thrown wet terracotta clay vase centered on wheel head (x=7..13, y=3..12)
    # Vase foot with wet clay slurry ring
    c.hline(8, 12, 12, br[2])
    c.hline(9, 11, 12, ak[4])
    # Rounded amphora belly (y=7..11)
    belly_rows = [
        (7, 8, 12),
        (8, 7, 13),
        (9, 7, 13),
        (10, 7, 13),
        (11, 8, 12),
    ]
    for y, x0, x1 in belly_rows:
        c.px(x0, y, br[1])
        c.px(x1, y, br[0])
        for x in range(x0 + 1, x1):
            if x <= x0 + 2:
                col = ak[6] if y % 2 == 0 else ak[5]
            elif x == x1 - 1:
                col = br[2]
            else:
                col = br[4] if y % 2 == 0 else ak[4]
            c.px(x, y, col)
    # Neck & flared elliptical top rim (y=3..6)
    c.hline(8, 12, 6, br[1])
    c.hline(9, 11, 6, ak[5])
    # Flared mouth ellipse at y=3..5
    c.hline(8, 12, 3, ak[6])
    c.hline(7, 13, 4, ak[5])
    c.px(7, 4, br[2])
    c.px(13, 4, br[1])
    c.hline(9, 11, 4, br[0])  # dark hollow interior of wet vase mouth
    c.hline(8, 12, 5, ak[6])
    c.px(12, 5, br[3])
    # Wet clay specular shine (tells the story of wet spinning clay!)
    c.px(9, 7, cr[6])
    c.px(9, 8, ak[7])
    c.px(9, 9, cr[5])

    # Artisan round wooden potter's stool on foreground-right (x=20..30, y=13..29)
    # Rear leg (offset up & dark)
    c.rect(24, 18, 25, 25, wd[1])
    # Wooden H/box stretcher rung
    c.hline(22, 28, 23, wd[2])
    c.hline(22, 28, 24, wd[1])
    # Front-left and front-right splayed legs
    c.rect(21, 18, 22, 29, cd[3])
    c.vline(21, 18, 28, cd[4])
    c.vline(22, 18, 28, wd[1])
    c.px(21, 29, wd[0])

    c.rect(28, 18, 29, 29, cd[2])
    c.vline(28, 18, 28, cd[3])
    c.vline(29, 18, 28, wd[0])
    c.px(28, 29, wd[0])

    # Stool 3/4 round pine top (4px top ellipse + 2px front rim)
    c.ellipse(25.5, 16.5, 4.6, 2.3, wd[0])
    c.ellipse(25.5, 16.0, 4.2, 2.0, cd[2])
    c.ellipse(25.5, 14.8, 4.2, 2.1, cd[5])
    c.hline(23, 28, 14, cd[6])
    c.hline(22, 28, 15, cd[4])
    # Subtle terracotta thumbprint smudge on potter's stool edge
    c.px(23, 16, ak[5])
    c.px(24, 16, ak[4])

    c.validate("mo2k-c17-pottery-wheel")
    return c.img


# ==============================================================================
# 2. mo2k-c17-ceramic-kiln (2x3 = 32x48, Form-Class A)
#    도예공방 대형 전기 도자기 가마(킬른)
# ==============================================================================
def gen_ceramic_kiln() -> Image.Image:
    c = Canvas(2, 3)
    sh = R["pavement"][0]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    cr = R["cream"]
    kn = R["kinari"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]

    # Ground contact shadow
    c.rect(3, 44, 29, 46, sh)
    c.hline(4, 28, 43, sh)
    c.hline(5, 27, 47, sh)

    # Heavy steel kiln floor stand (x=4..22, y=40..45)
    c.rect(4, 40, 22, 42, kr[2])
    c.hline(4, 22, 40, kr[0])
    c.hline(5, 21, 41, kr[3])
    # 4 corner metal stand feet
    for fx in (4, 20):
        c.rect(fx, 42, fx + 2, 45, kr[1])
        c.vline(fx, 42, 44, kr[3])
    c.rect(9, 42, 10, 44, kr[1])
    c.rect(16, 42, 17, 44, kr[1])

    # Main Octagonal Brushed-Steel Kiln Body (x=3..23, y=13..40)
    # Strict vertical outer edges (x=3 and x=23) — zero trapezoid!
    # Three visible vertical facets: Left (4..7), Center (8..18), Right (19..22)
    for y in range(13, 40):
        c.px(3, y, st[0])
        c.px(23, y, kr[0])
        # Left facet (angled toward upper-left light)
        for x in range(4, 8):
            col = st[5] if (y + x) % 5 == 0 else st[4]
            c.px(x, y, col)
        c.px(8, y, st[2])  # facet crease
        # Center front facet (bright brushed stainless sheen)
        for x in range(9, 18):
            if y % 4 == 0 and 10 <= x <= 15:
                col = cw[5]
            elif (x + y * 2) % 6 == 0:
                col = st[6]
            else:
                col = st[5]
            c.px(x, y, col)
        c.px(18, y, st[2])  # right facet crease
        # Right shaded facet
        for x in range(19, 23):
            col = st[3] if y % 4 == 1 else st[2]
            c.px(x, y, col)

    # Bottom octagonal front skirt edge at y=39..40
    c.hline(4, 7, 39, st[2])
    c.hline(8, 18, 40, st[1])
    c.hline(19, 22, 39, st[1])

    # Three stainless steel barrel cinch straps + worm-gear clasps
    for sy in (18, 27, 35):
        c.hline(4, 22, sy, st[1])
        c.hline(4, 7, sy + 1, st[3])
        c.hline(9, 17, sy + 1, st[4])
        c.hline(19, 22, sy + 1, st[2])
        # Buckle clasp on center-right
        c.rect(15, sy, 17, sy + 1, cw[5])
        c.px(16, sy, st[2])

    # Peepholes / Spyholes on center facet:
    # Upper spyhole glowing warm orange-amber (active biscuit/glaze firing!)
    c.rect(11, 22, 13, 24, kr[1])
    c.px(12, 23, yl[5])
    c.px(11, 23, og[4])
    c.px(12, 22, og[3])
    # Lower spyhole with terracotta ceramic bung plug
    c.rect(11, 31, 13, 33, kr[1])
    c.px(12, 32, br[5])
    c.px(11, 32, br[3])

    # Heavy rear hinge mechanism at top back (x=9..17, y=2..4)
    c.box(9, 2, 17, 4, kr[3], kr[0])
    c.hline(10, 16, 2, st[4])

    # CLASS A Octagonal Hinged Lid (y=3..15: 10px deep 3/4 octagonal top plane + 3px rim!)
    oct_spans = [
        (3, 8, 18),
        (4, 6, 20),
        (5, 5, 21),
        (6, 3, 23),
        (7, 3, 23),
        (8, 3, 23),
        (9, 3, 23),
        (10, 5, 21),
        (11, 6, 20),
        (12, 8, 18),
    ]
    for y, x0, x1 in oct_spans:
        for x in range(x0, x1 + 1):
            is_rim = (
                y in (3, 12)
                or x in (x0, x0 + 1, x1 - 1, x1)
                or (y in (4, 11) and (x <= x0 + 2 or x >= x1 - 2))
            )
            if x == x0 or x == x1 or y == 3:
                c.px(x, y, st[1])
            elif is_rim:
                c.px(x, y, st[6] if (x + y) < 22 else st[4])
            else:
                # Pale cream insulating firebrick core with brick mortar joints!
                if y in (6, 9) or (y < 9 and x in (10, 15)) or (y >= 9 and x in (12, 17)):
                    c.px(x, y, cr[2])
                else:
                    c.px(x, y, cr[6] if x < 14 and y < 8 else cr[5])

    # Front 3px steel lid collar thickness (y=11..15) following octagonal step + shadow under lid
    c.px(4, 11, st[1])
    c.hline(5, 7, 11, st[4])
    c.hline(4, 7, 12, st[3])
    c.hline(4, 7, 13, kr[0])
    c.hline(8, 18, 12, cw[5])  # crisp 1px bright front lid arris
    c.hline(8, 18, 13, st[4])
    c.hline(8, 18, 14, st[3])
    c.hline(8, 18, 15, kr[0])  # lid overhang shadow
    c.hline(19, 21, 11, st[3])
    c.px(22, 11, kr[0])
    c.hline(19, 22, 12, st[2])
    c.hline(19, 22, 13, kr[0])

    # Insulated front lid handle + latch at x=11..15, y=14..16
    c.rect(11, 14, 15, 16, kr[1])
    c.hline(12, 14, 15, rd[3])
    c.px(13, 14, st[5])

    # Side-mounted Digital Temperature Controller Box (x=23..29, y=16..31)
    # Armored thermocouple conduit from box into kiln body
    c.vline(24, 31, 35, st[2])
    c.vline(25, 31, 35, st[4])
    c.hline(22, 25, 35, st[2])
    # Controller box with 3px 3/4 top bevel (y=16..18) + angled dark faceplate (y=19..30)
    c.box(23, 16, 29, 30, kr[2], kr[0])
    c.rect(24, 17, 28, 18, kr[4])  # 3/4 top face of controller
    c.hline(24, 28, 19, kr[5])     # front top edge highlight
    # Glowing 7-segment digital pyrometer display ("1080C")
    c.rect(24, 20, 28, 23, rd[0])
    c.px(25, 21, yl[5])
    c.px(26, 21, og[4])
    c.px(27, 21, yl[5])
    c.px(25, 22, og[4])
    c.px(27, 22, og[5])
    # Control keypad buttons & status LEDs
    c.px(25, 25, R["green"][4])
    c.px(27, 25, R["blue"][4])
    c.px(25, 27, cw[4])
    c.px(27, 27, cw[4])
    c.px(25, 28, rd[3])

    # Stacked cordierite kiln shelves & terracotta kiln posts leaning at lower-right (x=23..30, y=35..45)
    c.box(23, 35, 28, 45, cr[4], cr[1])
    c.vline(24, 36, 44, cr[6])
    c.box(25, 36, 30, 45, kn[3], cr[0])
    c.vline(26, 37, 44, cr[5])
    # Tiny terracotta firing stilts/cones in front
    c.rect(28, 42, 30, 45, br[4])
    c.px(29, 42, br[6])

    c.validate("mo2k-c17-ceramic-kiln")
    return c.img


# ==============================================================================
# 3. mo2k-c17-pottery-dry-rack (3x3 = 48x48, Form-Class A)
#    도예공방 초벌 도자기 건조 원목 선반
# ==============================================================================
def gen_pottery_dry_rack() -> Image.Image:
    c = Canvas(3, 3)
    sh = R["pavement"][0]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]
    md = R["midori"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    br = R["brick"]
    ak = R["aka"]
    og = R["orange"]
    sn = R["stone"]

    # Ground contact shadow
    c.rect(3, 45, 46, 47, sh)

    # Outer rectangular pine shelf frame — strict straight vertical uprights (x=2..45, y=2..46)
    # matches view34-pairs.png Bookshelf RIGHT!
    c.box(2, 2, 45, 44, dw[1], wd[0])

    # CLASS A Deep 7px 3/4 Top Plank Surface (x=3..44, y=3..9)
    c.wood_top(3, 3, 44, 8, cd, base_idx=4, hi_idx=5, grain_idx=3)
    c.hline(3, 44, 9, cr[5])    # crisp 1px bright front arris
    c.hline(3, 44, 10, cd[3])   # 2px front top-rail thickness
    c.hline(3, 44, 11, wd[2])
    c.hline(5, 42, 12, dw[0])   # 1px under-eave shadow

    # Small wooden ware-board with 3 tiny drying pinch-cups on right of top board
    # (keeps 75%+ of the 7px 3/4 top plank clean & readable!)
    c.rect(29, 4, 42, 7, wd[3])
    c.hline(29, 42, 4, cd[5])
    for cx_cup in (31, 35, 39):
        c.rect(cx_cup, 3, cx_cup + 2, 6, kn[4])
        c.px(cx_cup, 3, cr[6])
        c.px(cx_cup + 1, 3, wd[2])
        c.px(cx_cup + 2, 5, kn[2])

    # Left & Right full-height solid pine front posts (x=2..4 and x=43..45)
    for px0 in (2, 43):
        c.vline(px0, 2, 46, wd[0])
        c.vline(px0 + 1, 3, 45, cd[5])
        c.vline(px0 + 2, 3, 45, cd[3])
        c.vline(px0 + 3 if px0 == 2 else px0, 10, 45, wd[1])
    c.vline(45, 2, 46, wd[0])

    # Rear/center structural post visible inside cavities + middle leg foot
    for y in range(12, 44):
        c.px(23, y, wd[1])
        c.px(24, y, dw[2])

    # Bottom feet (y=44..46)
    for fx in (2, 22, 42):
        c.box(fx, 44, fx + 3, 46, cd[3], wd[0])
        c.vline(fx + 1, 44, 45, cd[5])

    # Three interior shelf bays:
    # Bay 1: y=12..21 (shelf plank at y=20..22)
    # Bay 2: y=23..32 (shelf plank at y=31..33)
    # Bay 3: y=34..43 (shelf plank at y=42..44)
    bay_defs = [
        (12, 19, 20),
        (23, 30, 31),
        (34, 41, 42),
    ]
    for y_top, y_back_end, y_floor in bay_defs:
        # Shaded recessed cabinet/rack back + slatted pine drying shelf floor
        c.rect(5, y_top, 42, y_back_end - 2, dw[1])
        c.rect(5, y_back_end - 1, 42, y_back_end, wd[1])
        # Visible 2px 3/4 pine shelf floor inside bay
        c.hline(5, 42, y_floor - 1, cd[3])
        c.hline(5, 42, y_floor, cd[4])
        # Front edge of pine shelf plank (2px)
        c.hline(4, 43, y_floor + 1, cd[5])
        c.hline(4, 43, y_floor + 2, wd[2])
        if y_floor + 3 < 44:
            c.hline(5, 42, y_floor + 3, dw[0])

    # --- SHELF 1 (y=13..20): Unfired Bisque Vases, Moon Jar & Raw Greenware Mugs ---
    # 1a. Tall cream bisque bottle-neck vase (x=6..10, y=13..20)
    c.hline(7, 9, 13, cr[6])
    c.px(8, 13, kn[1])
    c.rect(7, 14, 9, 15, cr[4])
    c.rect(6, 16, 10, 20, cr[5])
    c.vline(6, 16, 20, cr[6])
    c.vline(10, 16, 20, cr[2])

    # 1b. Plump pale-pinkish kinari Korean moon-jar (x=12..17, y=14..20)
    c.hline(13, 16, 14, kn[5])
    c.rect(12, 15, 17, 19, kn[4])
    c.vline(12, 16, 18, kn[5])
    c.px(13, 16, cr[6])
    c.vline(17, 15, 19, kn[1])
    c.hline(13, 16, 20, kn[2])

    # 1c. Pair of raw grey-clay unfired greenware mugs with handles (x=19..29, y=16..20)
    for mx in (19, 25):
        c.rect(mx, 16, mx + 3, 20, sn[3])
        c.vline(mx, 16, 20, sn[5])
        c.vline(mx + 3, 16, 20, sn[1])
        c.px(mx + 1, 16, sn[1])
        c.px(mx + 4, 17, sn[4])  # mug ear handle
        c.px(mx + 4, 19, sn[2])

    # 1d. Ribbed amphora bisque vase (x=31..35, y=13..20)
    c.hline(32, 34, 13, cr[6])
    c.rect(31, 14, 35, 20, cr[4])
    for ry in (15, 17, 19):
        c.hline(31, 34, ry, cr[6])
    c.vline(35, 14, 20, cr[2])

    # 1e. Stack of unfired bisque plates/bowls (x=37..41, y=16..20)
    for py_plate in range(16, 21):
        c.hline(37, 41, py_plate, kn[5] if py_plate % 2 == 0 else kn[2])

    # --- SHELF 2 (y=24..31): Jade Celadon Pitchers, Cobalt Porcelain & Ochre Mugs ---
    # 2a. Tall Goryeo-style jade celadon pitcher with handle & spout (x=6..12, y=24..31)
    c.hline(7, 10, 24, md[6])
    c.px(6, 24, md[7])  # pouring spout lip
    c.rect(7, 25, 10, 26, md[4])
    c.rect(6, 27, 11, 31, md[5])
    c.vline(6, 27, 30, md[6])
    c.px(7, 27, wh[6])  # glossy celadon glaze highlight!
    c.vline(11, 27, 31, md[2])
    c.px(12, 26, md[5])  # curved pitcher handle
    c.px(12, 27, md[4])
    c.px(12, 28, md[3])

    # 2b. Nested jade celadon tea bowls (x=14..18, y=27..31)
    c.hline(14, 18, 27, md[6])
    c.rect(14, 28, 18, 31, md[4])
    c.px(15, 28, wh[6])
    c.hline(15, 17, 31, md[2])

    # 2c. Blue-and-white cobalt porcelain ginger jar (x=20..25, y=25..31)
    c.hline(21, 24, 25, wh[6])
    c.rect(20, 26, 25, 31, wh[5])
    c.vline(20, 26, 30, wh[6])
    c.vline(25, 26, 31, wh[2])
    # Cobalt floral motif band
    c.hline(20, 24, 27, bl[3])
    c.px(21, 28, bl[4])
    c.px(23, 28, bl[3])
    c.px(22, 29, bl[4])

    # 2d. Warm honey-ochre glazed stoneware pitcher & mug (x=27..34, y=25..31)
    c.hline(28, 31, 25, og[5])
    c.rect(27, 26, 31, 31, og[3])
    c.vline(27, 26, 30, og[4])
    c.px(28, 27, yl_hi := R["yellow"][5])
    c.vline(31, 26, 31, wd[2])
    c.rect(32, 28, 34, 31, R["floorwood"][4])
    c.px(32, 28, yl_hi)

    # 2e. Speckled oatmeal stoneware bowls (x=36..41, y=26..31)
    c.hline(36, 41, 26, cr[6])
    c.rect(36, 27, 41, 28, cr[4])
    c.px(38, 27, wd[2])
    c.hline(36, 41, 29, cr[5])
    c.rect(37, 30, 40, 31, cr[3])
    c.px(39, 30, wd[2])

    # --- SHELF 3 (y=35..42): Terracotta Bowls, Bagged Clay Blocks & Glaze Buckets ---
    # 3a. Stack of warm terracotta bowls + wide terracotta pot (x=6..19, y=36..42)
    for ty in (36, 38, 40):
        c.hline(6, 11, ty, ak[6])
        c.hline(6, 11, ty + 1, br[3])
    c.hline(7, 10, 42, br[2])

    c.hline(13, 19, 36, ak[6])
    c.hline(14, 18, 36, br[1])
    c.rect(13, 37, 19, 42, br[4])
    c.vline(13, 37, 41, ak[5])
    c.vline(19, 37, 42, br[1])

    # 3b. Two plastic-bagged pugged white stoneware clay loaves (x=21..29, y=36..42)
    for bx in (21, 26):
        c.px(bx + 1, 35, cw[4])  # tied bag knot
        c.box(bx, 36, bx + 3, 42, cw[3], cw[0])
        c.vline(bx + 1, 37, 41, cw[5])

    # 3c. Two studio dipping-glaze buckets with lids & color swatch labels (x=31..42, y=35..42)
    for gx, swatch in ((31, R["teal"][4]), (37, rd_sw := R["red"][4])):
        c.hline(gx, gx + 4, 35, wh[6])  # bucket lid rim
        c.rect(gx, 36, gx + 4, 42, wh[4])
        c.vline(gx, 36, 42, wh[5])
        c.vline(gx + 4, 36, 42, wh[1])
        c.rect(gx + 1, 38, gx + 3, 40, swatch)  # glaze test label

    c.validate("mo2k-c17-pottery-dry-rack")
    return c.img


# ==============================================================================
# 4. mo2k-c17-woodwork-bench (4x2 = 64x32, Form-Class A)
#    목공방 원목 바이스 작업대 & 대패·끌 세트
# ==============================================================================
def gen_woodwork_bench() -> Image.Image:
    c = Canvas(4, 2)
    sh = R["pavement"][0]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    wh = R["white"]

    # Ground contact shadow
    c.rect(4, 27, 61, 30, sh)
    c.hline(6, 59, 26, sh)

    # Rear trestle legs (darker & offset inward/upward)
    for rx in (9, 50):
        c.rect(rx, 18, rx + 2, 26, wd[1])

    # Lower heavy timber storage shelf between legs (x=9..54, y=22..26)
    c.wood_top(9, 22, 54, 24, cd, base_idx=2, hi_idx=3, grain_idx=1)
    c.hline(9, 54, 25, wd[2])
    c.hline(9, 54, 26, wd[0])

    # Items stored on lower shelf:
    # Stacked hardwood offcuts (x=13..25, y=20..24)
    c.box(13, 21, 24, 24, fw[3], wd[0])
    c.hline(14, 23, 21, fw[5])
    c.box(15, 19, 23, 21, dw[3], dw[0])
    c.hline(16, 22, 19, dw[4])
    # PVA wood glue bottle with orange cap (x=29..32, y=19..24)
    c.box(29, 20, 32, 24, wh[5], wh[1])
    c.hline(30, 31, 19, og[4])
    c.px(30, 22, og[3])
    # Red steel carpenter's tool box (x=36..47, y=20..24)
    c.box(36, 20, 47, 24, rd[3], rd[0])
    c.hline(37, 46, 20, rd[4])
    c.rect(41, 21, 42, 22, st[5])

    # Heavy square solid-beech front legs (x=5..9 and x=53..57, y=18..29)
    for lx in (5, 53):
        c.box(lx, 18, lx + 4, 29, cd[3], wd[0])
        c.vline(lx + 1, 18, 28, cd[5])
        c.vline(lx + 2, 18, 28, cd[4])

    # CLASS A Solid-Beech Laminated Workbench Slab (x=3..59, y=4..17)
    # 11px deep parallel rectangular 3/4 top surface (y=4..14) + 3px front slab apron (y=15..17)
    c.box(3, 4, 59, 17, cd[4], wd[0])
    c.wood_top(4, 5, 58, 13, cd, base_idx=4, hi_idx=5, grain_idx=3)
    # Bright 1px top-front bevel edge + 3px thick beech front skirt + 1px under-shadow
    c.hline(4, 58, 14, cr[5])
    c.hline(4, 58, 15, cd[4])
    c.hline(4, 58, 16, cd[3])
    c.hline(4, 58, 17, wd[2])
    c.hline(5, 57, 18, dw[0])
    # Dovetail finger-joint end-grain accents on slab corners
    for cy in (15, 16):
        c.px(4, cy, fw[3])
        c.px(5, cy, cd[2])
        c.px(57, cy, fw[3])
        c.px(58, cy, cd[2])

    # Recessed rear tool well along back of benchtop (x=6..55, y=5..6)
    c.rect(6, 5, 55, 6, wd[2])
    c.hline(6, 55, 5, wd[1])
    # Brass-backed tenon backsaw resting in tool well (x=8..20, y=4..6)
    c.hline(11, 20, 4, yl[4])    # brass spine
    c.hline(11, 20, 5, st[5])    # saw blade
    c.rect(8, 4, 10, 6, fw[4])   # wooden saw pistol grip
    c.px(9, 5, wd[1])

    # Square bench-dog holes along front & mid bench
    for dx in (7, 19, 32, 45, 55):
        c.px(dx, 13, dw[1])

    # Right-end Tail Vise screw & wooden handle (x=59..62, y=11..16)
    c.box(59, 11, 60, 15, st[3], st[0])
    c.vline(61, 10, 16, cd[4])
    c.px(61, 10, cr[5])
    c.px(61, 16, wd[2])

    # Front-Left Woodworker's Twin-Screw Face Vise clamping a dark walnut board (x=8..19, y=13..21)
    # Clamped walnut workpiece peeking above jaw
    c.rect(10, 13, 17, 14, dw[4])
    c.hline(10, 17, 13, dw[5])
    # Protruding solid beech vise jaw (3/4 top at y=15..16, front face y=17..19)
    c.box(8, 15, 19, 19, cd[3], wd[0])
    c.hline(9, 18, 15, cr[5])
    c.hline(9, 18, 16, cd[5])
    # Steel vise guide rods & center screw hub + wooden tommy bar handle
    c.px(10, 18, st[5])
    c.px(17, 18, st[5])
    c.rect(13, 17, 14, 19, st[4])
    c.hline(11, 16, 20, cr[5])
    c.hline(11, 16, 21, cd[3])

    # --- Artisan Tools & Curled Golden Shavings on Benchtop ---
    # 1. Cast-iron No.5 Jack Hand Plane (x=22..32, y=8..12)
    c.box(22, 9, 32, 12, kr[2], kr[0])
    c.hline(23, 31, 9, st[4])     # machined side cheek highlight
    c.rect(23, 7, 25, 10, mp[3])  # rosewood rear tote handle
    c.px(24, 7, mp[4])
    c.rect(30, 8, 31, 10, mp[3])  # rosewood front knob
    c.px(30, 8, mp[4])
    c.px(26, 8, yl[4])            # brass depth-adjust wheel
    c.vline(27, 7, 10, st[5])     # angled plane iron blade

    # Curled golden wood shavings curling out of plane throat & scattered on floor!
    shaving_bench = [
        (28, 7, yl[5]), (29, 6, cr[6]), (29, 7, yl[4]),
        (32, 11, yl[5]), (33, 10, cr[6]), (34, 11, yl[4]), (33, 12, og[4]),
        (26, 12, cr[6]), (27, 13, yl[5]),
    ]
    for sx, sy, scol in shaving_bench:
        c.px(sx, sy, scol)
    for fx, fy, fcol in (
        (23, 28, yl[5]), (24, 29, cr[5]), (27, 29, yl[4]),
        (28, 28, cr[6]), (31, 29, yl[5]), (34, 28, yl[4]),
    ):
        c.px(fx, fy, fcol)

    # 2. Set of 3 Bevel-Edge Chisels (x=36..44, y=7..13) with crisp side shadows
    for cx_ch in (36, 39, 42):
        # Turned boxwood handle + shadow
        c.vline(cx_ch, 7, 9, fw[5])
        c.vline(cx_ch + 1, 7, 9, wd[2])
        c.px(cx_ch, 10, yl[5])  # brass ferrule
        c.px(cx_ch + 1, 10, wd[1])
        # Gleaming steel blade + shadow
        c.vline(cx_ch, 11, 13, st[6])
        c.vline(cx_ch + 1, 11, 13, st[2])

    # 3. Joiner's Heavy Beech/Walnut Mallet (x=46..52, y=8..12)
    c.box(46, 8, 50, 11, wd[3], wd[0])
    c.hline(47, 49, 8, wd[5])
    c.hline(48, 52, 10, cd[5])  # mallet handle
    c.hline(48, 52, 11, cd[3])

    # 4. Brass & Blued-Steel Try Square (x=53..57, y=7..12)
    c.rect(53, 7, 54, 12, yl[4])  # brass stock
    c.px(53, 7, yl[5])
    c.hline(54, 57, 7, st[5])     # steel blade
    c.hline(54, 57, 8, st[3])

    c.validate("mo2k-c17-woodwork-bench")
    return c.img


# ==============================================================================
# 5. mo2k-c17-table-saw-wood (3x2 = 48x32, Form-Class A)
#    목공방 테이블쏘(원형톱 기계) & 집진 호스
# ==============================================================================
def gen_table_saw_wood() -> Image.Image:
    c = Canvas(3, 2)
    sh = R["pavement"][0]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    md = R["midori"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]

    # Ground contact shadow + golden sawdust pile near exhaust hose
    c.rect(4, 27, 45, 30, sh)
    c.px(36, 28, cr[5])
    c.px(37, 29, yl[4])
    c.px(38, 28, cr[4])
    c.px(35, 29, yl[5])

    # Heavy Industrial Cast-Iron / Green-Enamel Cabinet Base (x=8..33, y=16..29)
    c.box(8, 16, 33, 28, md[2], md[0])
    c.vline(9, 17, 27, md[4])
    # Recessed cabinet access door panel
    c.box(12, 18, 29, 25, md[3], md[1])
    # Heavy black steel base plinth
    c.rect(7, 27, 34, 29, kr[1])
    c.hline(8, 33, 27, kr[3])

    # Blade-height chrome handwheel on front cabinet (x=18..23, y=19..24)
    c.ellipse(20.5, 21.5, 2.6, 2.6, kr[0])
    c.ellipse(20.5, 21.5, 2.0, 2.0, st[5])
    c.px(20, 21, kr[2])
    c.px(21, 22, kr[2])
    c.px(23, 23, kr[1])  # spinner knob

    # Industrial Magnetic Safety Switch Box on front-left (x=7..10, y=17..22)
    c.box(7, 17, 10, 22, kr[2], kr[0])
    c.px(8, 18, R["green"][4])    # recessed START button
    c.rect(8, 20, 9, 21, rd[3])   # large red emergency STOP knee-paddle
    c.px(8, 20, rd[4])

    # Side dust port & flexible ribbed sawdust exhaust hose (x=33..45, y=19..29)
    c.box(33, 21, 36, 26, st[2], kr[0])
    c.hline(34, 35, 22, st[4])
    hose_pts = [
        (36, 23), (37, 23), (38, 24), (39, 24), (40, 25),
        (41, 26), (42, 26), (43, 27), (44, 27), (45, 27),
    ]
    for idx, (hx, hy) in enumerate(hose_pts):
        rib_hi = kr[4] if idx % 2 == 0 else kr[2]
        c.px(hx, hy - 1, kr[0])
        c.px(hx, hy, rib_hi)
        c.px(hx, hy + 1, kr[1])
        c.px(hx, hy + 2, kr[0])

    # CLASS A Precision-Ground Cast-Iron Table Top (x=2..40, y=5..16)
    # 10px deep parallel rectangular 3/4 top surface (y=5..14) + 2px front fence rail (y=15..16)
    c.box(2, 5, 40, 15, st[4], st[0])
    for y in range(6, 14):
        for x in range(3, 39):
            if (x + y * 2) % 7 == 0 and x < 26:
                c.px(x, y, st[6])
            elif x > 32:
                c.px(x, y, st[3])
            else:
                c.px(x, y, st[5] if y < 10 else st[4])
    # Cast-iron extension wing grid ribs on far left/right
    c.vline(6, 6, 13, st[3])
    c.vline(35, 6, 13, st[2])
    # Twin vertical Miter-Gauge T-Slots
    c.vline(11, 6, 13, st[2])
    c.vline(24, 6, 13, st[2])

    # Front black-and-chrome calibrated rip-fence guide rail (x=2..41, y=15..16)
    c.hline(2, 41, 14, cw[5])  # bright table front bevel
    c.hline(2, 41, 15, kr[2])
    c.hline(2, 41, 16, kr[0])
    # Yellow/white measurement tape strip on rail
    for rx in range(4, 39, 2):
        c.px(rx, 15, yl[4] if rx < 12 else cw[4])

    # Red anodized throat insert plate (x=16..19, y=7..13)
    c.rect(16, 7, 19, 13, rd[2])
    c.vline(16, 7, 13, rd[3])

    # Oak plank being ripped against the fence + bright yellow safety push-stick
    c.box(19, 8, 26, 14, fw[4], R["wood"][1])
    c.hline(20, 25, 9, fw[5])
    c.hline(20, 25, 11, fw[3])
    # Yellow push-stick resting on left of blade (x=7..10, y=9..12)
    c.hline(7, 10, 10, yl[4])
    c.px(7, 9, yl[5])
    c.px(10, 11, yl[3])

    # Gleaming Carbide Circular Saw Blade & Translucent-Orange Safety Guard (x=16..20, y=2..11)
    # Circular saw blade arc
    for by, bx in ((6, 17), (7, 17), (8, 17), (9, 17), (10, 17), (11, 17)):
        c.px(bx, by, wh[6] if by % 2 == 0 else st[5])
        c.px(bx + 1, by, st[4])
    # Riving-knife overhead orange safety guard hood (y=2..7)
    c.hline(16, 20, 2, og[5])
    c.hline(15, 21, 3, og[4])
    c.hline(15, 21, 4, og[3])
    c.px(16, 3, yl[5])
    c.px(18, 4, wh[6])  # blade glint visible through guard slot
    c.px(20, 5, og[2])

    # Extruded Aluminum T-Square Rip Fence locked across table (x=27..29, y=4..17)
    c.box(27, 4, 29, 15, cw[4], st[1])
    c.vline(28, 5, 14, cw[5])
    # Front T-lock head & black cam lever overhanging guide rail
    c.box(26, 14, 30, 17, kr[2], kr[0])
    c.hline(27, 29, 14, st[5])
    c.px(28, 17, rd[3])

    c.validate("mo2k-c17-table-saw-wood")
    return c.img


# ==============================================================================
# 6. mo2k-c17-lumber-rack-wall (3x3 = 48x48, Form-Class A)
#    목공방 각재·합판 원목 자재 적재 랙
# ==============================================================================
def gen_lumber_rack_wall() -> Image.Image:
    c = Canvas(3, 3)
    sh = R["pavement"][0]
    kr = R["kuro"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    wh = R["white"]
    tl = R["tile"]

    # Ground contact shadow
    c.rect(3, 45, 46, 47, sh)

    # Dark cavity backdrop between structural rack uprights (strict vertical rectangle x=3..44)
    c.rect(4, 12, 43, 44, kr[0])

    # Three heavy-duty steel I-beam upright columns (x=4..6, x=23..25, x=41..43) + base skids
    for ux in (4, 23, 41):
        c.rect(ux, 3, ux + 2, 46, kr[2])
        c.vline(ux, 3, 46, kr[3])
        c.vline(ux + 2, 3, 46, kr[0])
        for hy in range(14, 44, 3):
            c.px(ux + 1, hy, kr[0])  # punched rack adjustment slots
        # Floor base skid feet (y=44..46)
        c.box(ux - 1, 44, ux + 3, 46, kr[3], kr[0])
        c.hline(ux, ux + 2, 44, kr[4])

    # CLASS A Top Deck: Full-width stack of Baltic Birch Plywood Sheets (x=3..44, y=3..12)
    # 7px deep 3/4 horizontal plywood top face (y=3..9) + 3px multi-ply laminated edge (y=10..12)
    c.box(3, 3, 44, 12, cr[4], wd[0])
    c.wood_top(4, 4, 43, 8, cr, base_idx=5, hi_idx=6, grain_idx=4)
    c.hline(4, 43, 9, cr[6])     # crisp 1px front arris
    c.hline(4, 43, 10, cd[4])    # ply layer 1
    c.hline(4, 43, 11, cr[4])    # ply layer 2
    c.hline(4, 43, 12, wd[3])    # ply layer 3
    # Blue steel strapping bands wrapping top plywood bundle
    for bx in (13, 34):
        c.vline(bx, 3, 12, tl[2])
        c.px(bx, 4, tl[4])
    # Top industrial orange steel cantilever support beam at y=13
    c.hline(4, 43, 13, og[3])
    for ux in (4, 23, 41):
        c.hline(ux, ux + 2, 13, og[4])

    # --- TIER 1 (y=15..23): Dark American Walnut (Left) & Reddish Cherry Hardwood (Right) ---
    # Left bundle: Dark American Walnut planks (x=6..22, y=15..22)
    # 4px 3/4 top plank faces (y=15..18) + 4px stacked front end-grain layers (y=19..22)
    c.wood_top(6, 15, 22, 18, dw, base_idx=4, hi_idx=5, grain_idx=3)
    c.vline(11, 15, 18, dw[2])  # plank seam along 3/4 top!
    c.vline(17, 15, 18, dw[2])
    c.hline(6, 22, 19, wd[4])
    c.hline(6, 22, 20, dw[2])
    c.hline(6, 22, 21, dw[4])
    c.hline(6, 22, 22, dw[1])
    for sx in (11, 17):
        c.vline(sx, 19, 22, dw[1])
    c.rect(19, 20, 20, 21, wh[5])  # white lumber mill grade tag!

    # Right bundle: Warm Cherry / Mahogany boards (x=26..41, y=15..22)
    c.wood_top(26, 15, 41, 18, ch, base_idx=5, hi_idx=6, grain_idx=4)
    c.vline(31, 15, 18, ch[3])
    c.vline(36, 15, 18, ch[3])
    c.hline(26, 41, 19, ch[6])
    c.hline(26, 41, 20, ch[3])
    c.hline(26, 41, 21, ch[5])
    c.hline(26, 41, 22, ch[2])
    for sx in (31, 36):
        c.vline(sx, 19, 22, ch[2])

    # Orange cantilever arms under Tier 1 (y=23)
    c.hline(5, 42, 23, kr[1])
    for ux in (4, 23, 41):
        c.rect(ux, 23, ux + 2, 24, og[4])
        c.px(ux, 23, og[5])

    # --- TIER 2 (y=25..33): Honey White-Oak (Left) & Warm Cedar/Pine (Right) ---
    # Left bundle: White-oak boards stacked with air-drying sticker spacers (x=6..22, y=25..32)
    c.wood_top(6, 25, 22, 28, fw, base_idx=4, hi_idx=5, grain_idx=3)
    c.vline(10, 25, 28, fw[2])
    c.vline(15, 25, 28, fw[2])
    c.vline(19, 25, 28, fw[2])
    c.hline(6, 22, 29, fw[5])
    c.hline(6, 22, 30, wd[2])
    # Pale drying stickers visible between board layers
    for stx in (8, 14, 20):
        c.px(stx, 30, cr[5])
    c.hline(6, 22, 31, fw[4])
    c.hline(6, 22, 32, fw[2])

    # Right bundle: Natural Cedar / Red-Pine planks (x=26..41, y=25..32)
    c.wood_top(26, 25, 41, 28, cd, base_idx=5, hi_idx=6, grain_idx=4)
    c.vline(33, 25, 28, cd[3])
    c.hline(26, 41, 29, cr[5])
    c.hline(26, 41, 30, cd[3])
    c.hline(26, 41, 31, cd[5])
    c.hline(26, 41, 32, wd[2])
    c.vline(33, 29, 32, wd[1])
    c.rect(28, 30, 29, 31, wh[5])  # grade tag

    # Orange cantilever arms under Tier 2 (y=33)
    c.hline(5, 42, 33, kr[1])
    for ux in (4, 23, 41):
        c.rect(ux, 33, ux + 2, 34, og[4])
        c.px(ux, 33, og[5])

    # --- TIER 3 (y=35..43): Thick 4x4 Timber Turning Blanks (Left) & Pale Hard-Maple (Right) ---
    # Left bundle: 4 heavy square 4x4 timber posts showing 3/4 tops + square end-grain growth rings!
    c.wood_top(6, 35, 21, 38, cd, base_idx=4, hi_idx=5, grain_idx=3)
    for bx in (6, 10, 14, 18):
        c.vline(bx, 35, 43, wd[1])
        c.box(bx, 39, bx + 3, 43, cd[4], wd[1])
        c.px(bx + 1, 40, cr[5])   # concentric end-grain ring highlight
        c.px(bx + 2, 41, wd[3])   # heartwood pith

    # Right bundle: Pale Birch / Hard-Maple boards (x=26..41, y=35..43)
    c.wood_top(26, 35, 41, 38, kn, base_idx=4, hi_idx=5, grain_idx=3)
    c.vline(31, 35, 38, kn[2])
    c.vline(37, 35, 38, kn[2])
    c.hline(26, 41, 39, cr[6])
    c.hline(26, 41, 40, kn[3])
    c.hline(26, 41, 41, kn[5])
    c.hline(26, 41, 42, kn[2])
    c.hline(26, 41, 43, cr[4])
    for sx in (31, 37):
        c.vline(sx, 39, 43, kn[1])

    # Lower steel rack beam at y=44
    c.hline(6, 41, 44, kr[2])

    c.validate("mo2k-c17-lumber-rack-wall")
    return c.img


# ==============================================================================
# 7. mo2k-c17-leather-craft-tb (3x2 = 48x32, Form-Class A)
#    가죽공방 가죽 재단대 & 치즐·염료 작업 테이블
# ==============================================================================
def gen_leather_craft_tb() -> Image.Image:
    c = Canvas(3, 2)
    sh = R["pavement"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    mp = R["maple"]
    md = R["midori"]
    gr = R["green"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    cr = R["cream"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]

    # Ground contact shadow
    c.rect(3, 27, 46, 30, sh)

    # Rear legs & lower hide-storage shelf (x=6..41, y=23..27)
    c.rect(7, 18, 8, 26, wd[1])
    c.rect(39, 18, 40, 26, wd[1])
    c.rect(6, 24, 41, 27, wd[2])
    c.hline(6, 41, 24, wd[3])
    c.hline(6, 41, 27, wd[0])
    # Rolled oxblood, espresso & saddle hides stored on lower shelf
    for hx, hramp in ((9, mp), (18, dw), (27, fw), (34, ch)):
        c.box(hx, 22, hx + 6, 25, hramp[3], wd[0])
        c.hline(hx + 1, hx + 5, 22, hramp[4])
        c.px(hx + 5, 24, hramp[1])  # spiral roll end

    # Front walnut legs & twin tool drawers (y=17..29)
    for lx in (3, 41):
        c.box(lx, 17, lx + 3, 29, wd[3], wd[0])
        c.vline(lx + 1, 17, 28, wd[4])
    # Drawer apron housing (x=6..41, y=17..22)
    c.box(6, 17, 41, 22, wd[2], wd[0])
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.box(dx0, 18, dx1, 21, wd[3], wd[1])
        c.hline(dx0 + 1, dx1 - 1, 18, wd[4])
        mid = (dx0 + dx1) // 2
        c.hline(mid - 1, mid + 1, 19, yl[4])  # brass cup pull
        c.px(mid, 19, yl[5])

    # CLASS A Deep 11px 3/4 Hardwood Workbench Top (x=2..45, y=5..17)
    c.box(2, 5, 45, 16, cd[4], wd[0])
    c.wood_top(3, 6, 44, 14, cd, base_idx=4, hi_idx=5, grain_idx=3)
    c.hline(3, 44, 15, cr[5])  # bright front edge bevel
    c.hline(3, 44, 16, wd[3])  # slab thickness
    c.hline(4, 43, 17, dw[0])  # under-top shadow

    # Low wooden dye-bottle & pricking-iron rack along back edge (x=12..32, y=2..6)
    c.box(12, 4, 32, 6, wd[3], wd[0])
    c.hline(13, 31, 4, cd[5])
    # Tiny glass bottles of Fiebing's leather dye (amber, oxblood, cordovan, navy)
    for bx, bcol, bcol_hi in (
        (14, og[3], og[5]),
        (17, rd[3], rd[4]),
        (20, ch[3], ch[5]),
        (23, bl[3], bl[5]),
    ):
        c.rect(bx, 3, bx + 1, 5, bcol)
        c.px(bx, 3, bcol_hi)
        c.px(bx, 2, kr[1])  # dropper cap
    # Row of steel diamond pricking chisels / punches in rack (x=26..31, y=2..5)
    for px_t in (26, 28, 30):
        c.vline(px_t, 2, 5, st[5])
        c.px(px_t, 2, wd[4])

    # LEFT: Rolled Vegetable-Tanned Saddle Hides lying front-to-back on bench (x=3..10, y=5..14)
    # Roll 1 (natural veg-tan)
    c.box(3, 5, 6, 14, cr[4], wd[1])
    c.vline(4, 6, 12, cr[6])
    c.hline(4, 5, 9, ch[3])  # leather tie strap
    c.rect(4, 13, 5, 14, cd[2])  # spiral end
    # Roll 2 (warm cognac saddle leather)
    c.box(6, 6, 10, 14, fw[4], wd[1])
    c.vline(7, 7, 12, fw[5])
    c.hline(7, 9, 10, dw[2])
    c.rect(7, 13, 9, 14, wd[2])
    c.px(8, 13, fw[5])  # spiral core

    # CENTER: Self-Healing A2 Green Cutting Mat (x=11..32, y=7..14)
    c.box(11, 7, 32, 14, gr[2], gr[0])
    c.rect(12, 8, 31, 13, md[4])
    # Crisp fine measurement grid dots on mat
    for gx in range(13, 31, 3):
        for gy in (8, 10, 12):
            c.px(gx, gy, md[6])
    # Saddle-tan cut bifold wallet pattern on cutting mat (x=13..20, y=9..13)
    c.box(13, 9, 20, 13, fw[4], wd[2])
    c.hline(14, 19, 9, cr[5])  # pale wax-thread saddle stitching!
    c.vline(16, 9, 13, wd[2])  # center wallet fold
    # Half-moon round leather head knife + steel ruler (x=22..26, y=8..13)
    c.hline(21, 26, 8, st[5])  # steel straightedge
    c.rect(22, 10, 24, 12, st[6])  # gleaming crescent blade
    c.px(24, 10, st[4])
    c.rect(24, 12, 25, 13, wd[4])  # wooden knife handle
    # Small tray of gleaming brass rivets & belt buckles (x=27..31, y=9..13)
    c.box(27, 9, 31, 13, dw[2], wd[0])
    c.px(28, 10, yl[5])
    c.px(30, 10, yl[4])
    c.px(29, 11, yl[5])
    c.px(28, 12, yl[4])
    c.px(30, 12, yl[5])

    # RIGHT: Clamped Beechwood Stitching Pony & Nylon Maul (x=34..43, y=2..14)
    # Stitching pony clamped base & twin curved upright jaws (x=34..39, y=2..13)
    c.box(34, 11, 39, 13, cd[3], wd[1])
    c.vline(34, 3, 11, wd[1])
    c.vline(35, 3, 11, cd[5])
    c.vline(36, 3, 11, wd[2])
    c.vline(38, 3, 11, cd[5])
    c.vline(39, 3, 11, wd[1])
    c.px(37, 7, yl[4])   # brass clamping wing-nut screw!
    c.px(39, 7, yl[5])
    # Cognac leather strap clamped in pony jaws at top (y=2..4)
    c.rect(36, 2, 38, 4, ch[4])
    c.px(37, 2, cr[6])   # needle/thread glint
    # Leatherworker's white poly maul hammer on right corner (x=40..43, y=8..13)
    c.box(40, 8, 43, 11, cr[6], wd[1])
    c.hline(41, 42, 10, cr[4])
    c.px(41, 8, yl[5])   # brass cap nut
    c.vline(41, 12, 13, wd[3])
    c.vline(42, 12, 13, wd[1])

    c.validate("mo2k-c17-leather-craft-tb")
    return c.img


# ==============================================================================
# 8. mo2k-c17-jewelry-bench (3x2 = 48x32, Form-Class A)
#    금속·반지공방 귀금속 세공대 & 토치·집진판
# ==============================================================================
def gen_jewelry_bench() -> Image.Image:
    c = Canvas(3, 2)
    sh = R["pavement"][0]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    sl = R["soil"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    bl = R["blue"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]

    # Ground contact shadow
    c.rect(3, 27, 46, 30, sh)

    # Dark kneehole backdrop between left & right drawer pedestals
    c.rect(14, 15, 33, 26, dw[0])

    # Left & Right Goldsmith Pedestal Drawer Stacks (x=3..14 and x=33..44, y=16..29)
    for px0 in (3, 33):
        c.box(px0, 16, px0 + 11, 28, wd[3], wd[0])
        for dy in (17, 21, 25):
            c.box(px0 + 1, dy, px0 + 10, dy + 2, cd[3], wd[1])
            c.hline(px0 + 2, px0 + 9, dy, cd[4])
            c.px(px0 + 5, dy + 1, yl[4])  # tiny brass drawer knob
        # Sturdy feet at y=28..29
        c.rect(px0, 28, px0 + 2, 29, wd[2])
        c.rect(px0 + 9, 28, px0 + 11, 29, wd[2])

    # Slung Suede/Leather Catch Tray ("Bench Skin") hanging in central kneehole (x=14..33, y=16..24)
    skin_spans = [
        (16, 14, 33),
        (17, 14, 33),
        (18, 15, 32),
        (19, 15, 32),
        (20, 16, 31),
        (21, 17, 30),
        (22, 18, 29),
        (23, 20, 27),
    ]
    for y, x0, x1 in skin_spans:
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 23:
                c.px(x, y, wd[0])
            elif y <= 17:
                c.px(x, y, sl[1])
            elif x < 22:
                c.px(x, y, ch[4] if y > 19 else sl[3])
            else:
                c.px(x, y, sl[2])
    # Tiny gold & sterling silver filings sparkling inside catch skin!
    c.px(22, 21, yl[5])
    c.px(24, 21, wh[6])
    c.px(25, 20, yl[4])

    # CLASS A Deep 12px 3/4 Jeweler's Benchtop with Semicircular Front Cutout (x=2..45, y=3..16)
    # Full rectangle first, then carve the authentic curved goldsmith's cutout bay in front-center
    c.box(2, 4, 45, 15, cd[4], wd[0])
    c.wood_top(3, 5, 44, 14, cd, base_idx=4, hi_idx=5, grain_idx=3)
    # Raised 2px 3/4 wooden gallery rim along back & left/right edges (y=3..4)
    c.box(2, 3, 45, 4, cd[5], wd[0])
    c.hline(3, 44, 3, cr[5])
    c.vline(3, 4, 14, cd[5])
    c.vline(44, 4, 14, cd[3])

    # Front slab edge on left & right wings (x=2..15 and x=32..45, y=15..16)
    for wx0, wx1 in ((2, 15), (32, 45)):
        c.hline(wx0 + 1, wx1 - 1, 14, cr[5])
        c.hline(wx0, wx1, 15, cd[3])
        c.hline(wx0, wx1, 16, wd[1])

    # Carve semicircular front cutout bay (x=15..32, y=10..16) revealing catch tray below
    cutout_rows = [
        (10, 19, 28),
        (11, 17, 30),
        (12, 16, 31),
        (13, 15, 32),
        (14, 15, 32),
        (15, 15, 32),
        (16, 15, 32),
    ]
    for cy, cx0, cx1 in cutout_rows:
        for cx in range(cx0, cx1 + 1):
            if cy == 10 or cx in (cx0, cx1):
                c.px(cx, cy, cr[5] if cy == 10 else wd[2])
            elif cy == 11 and (cx <= cx0 + 1 or cx >= cx1 - 1):
                c.px(cx, cy, wd[2])
            else:
                c.px(cx, cy, sl[1] if cy >= 14 else dw[0])
    # Curved benchtop thickness inside the semicircular arch
    c.hline(19, 28, 11, cd[3])
    c.hline(19, 28, 12, wd[0])

    # Central V-slot wooden Bench Pin & Dust-Extraction Suction Grille (x=21..26, y=5..14)
    # Compact desktop dust collector hood behind bench pin
    c.box(21, 5, 26, 8, kr[2], kr[0])
    c.hline(22, 25, 6, kr[4])
    c.hline(22, 25, 7, kr[1])
    # Wooden V-slot bench pin jutting forward into the cutout arch!
    c.rect(22, 9, 25, 11, st[2])   # steel mounting tang
    c.rect(22, 11, 25, 14, cd[5])  # hardwood bench pin
    c.px(23, 14, dw[0])            # V-notch for ring sawing!
    c.px(24, 14, dw[0])
    c.px(23, 12, yl[5])            # gold ring held on bench pin

    # --- LEFT WING TOOLS: Mini Gas Torch, Honeycomb Soldering Block & Loupe ---
    # White ceramic honeycomb soldering block (x=9..14, y=8..12) with glowing gold ring
    c.box(9, 8, 14, 12, cr[6], cr[2])
    c.px(10, 9, cr[3])
    c.px(13, 11, cr[3])
    c.rect(11, 9, 12, 10, yl[5])   # gold band being soldered
    c.px(11, 10, og[4])            # red-hot solder glow

    # Miniature blue butane gas torch (x=4..8, y=6..12) + crisp blue flame jet!
    c.box(4, 7, 6, 12, bl[3], bl[0])
    c.vline(4, 8, 11, bl[5])
    c.px(5, 6, yl[4])              # brass valve knob
    c.hline(6, 7, 8, st[5])        # angled torch nozzle
    c.px(8, 8, wh[6])              # intense white flame core
    c.px(9, 8, gl[6])              # cyan-blue pilot flame tip!
    c.px(10, 9, gl[5])

    # Jeweler's 10x triplet loupe resting near front-left (x=7..9, y=13)
    c.px(7, 13, kr[1])
    c.px(8, 13, gl[5])
    c.px(9, 13, st[5])

    # --- RIGHT WING TOOLS: Tapered Ring Mandrel, Silver/Copper Wire Spools & Pliers ---
    # Tapered steel ring mandrel with gold & silver bands (x=32..40, y=6..8)
    c.hline(32, 40, 7, st[5])
    c.hline(35, 40, 8, st[3])
    c.px(41, 7, kr[2])             # grooved mandrel handle
    c.vline(35, 6, 8, yl[5])       # gold ring on mandrel
    c.vline(37, 6, 8, wh[6])       # silver ring on mandrel

    # Silver & rose-copper wire spools on right rear (x=39..43, y=9..13)
    c.box(39, 9, 41, 11, cw[5], st[2])   # sterling silver wire spool
    c.px(40, 9, wh[6])
    c.box(41, 11, 43, 13, og[4], wd[2])  # copper wire spool
    c.px(42, 11, yl[5])

    # Red-handled ring pliers / jeweler's snips (x=33..37, y=10..13)
    c.hline(34, 37, 11, rd[3])
    c.hline(34, 37, 12, rd[4])
    c.px(33, 11, st[5])
    c.px(33, 12, st[4])

    c.validate("mo2k-c17-jewelry-bench")
    return c.img


# ==============================================================================
# 9. mo2k-c17-glass-lampwork (3x2 = 48x32, Form-Class A)
#    유리·스테인드글라스 공방 색유리 랙 & 인두대
# ==============================================================================
def gen_glass_lampwork() -> Image.Image:
    c = Canvas(3, 2)
    sh = R["pavement"][0]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    bl = R["blue"]
    gr = R["green"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    gl = R["glass"]
    og = R["orange"]
    wh = R["white"]

    # Ground contact shadow
    c.rect(3, 27, 46, 30, sh)

    # Rear legs & lower shelf storing lead-came bundles & offcut glass bin (y=18..29)
    c.rect(7, 18, 8, 26, wd[1])
    c.rect(39, 18, 40, 26, wd[1])
    c.rect(6, 23, 41, 26, cd[2])
    c.hline(6, 41, 23, cd[3])
    c.hline(6, 41, 26, wd[0])
    # Bundled lead-came H-channels on left of lower shelf (x=9..23, y=21..24)
    c.box(9, 22, 23, 24, st[3], st[0])
    c.hline(10, 22, 22, st[5])
    c.vline(13, 22, 24, yl[4])  # binding tape
    c.vline(19, 22, 24, yl[4])
    # Wooden offcut crate bursting with jewel glass shards (x=27..38, y=20..24)
    c.box(27, 21, 38, 25, cd[3], wd[0])
    c.rect(29, 20, 30, 21, rd[4])
    c.rect(31, 19, 32, 21, bl[4])
    c.rect(33, 20, 34, 21, yl[5])
    c.rect(35, 19, 36, 21, tl[4])

    # Front birchwood legs & front apron (y=17..29)
    for lx in (3, 41):
        c.box(lx, 17, lx + 3, 29, cd[3], wd[0])
        c.vline(lx + 1, 17, 28, cd[5])
    c.box(6, 17, 41, 19, cd[3], wd[0])
    c.hline(7, 40, 17, cd[4])

    # CLASS A Deep 10px 3/4 Birch Workbench Top (x=2..45, y=6..17)
    c.box(2, 6, 45, 16, cr[4], wd[0])
    c.wood_top(3, 7, 44, 14, cr, base_idx=4, hi_idx=5, grain_idx=3)
    c.hline(3, 44, 15, cr[6])  # crisp front arris
    c.hline(3, 44, 16, cd[4])  # front slab lip
    c.hline(4, 43, 17, dw[0])

    # LEFT: Vertical Wooden Slot Rack packed with Jewel-Toned Stained-Glass Sheets (x=4..18, y=2..13)
    # Wooden rack base & side walls
    c.box(4, 5, 18, 13, cd[3], wd[0])
    c.rect(5, 6, 17, 12, dw[1])
    # Six upright cathedral colored-glass sheets standing in 3/4 slots (y=2..12)
    glass_sheets = [
        (5, rd[3], rd[5], pk[5]),    # Ruby crimson
        (7, bl[3], bl[5], gl[6]),    # Cobalt sapphire
        (9, yl[3], yl[5], cr[6]),    # Amber gold
        (11, gr[3], gr[5], wh[6]),   # Emerald green
        (13, tl[3], tl[5], gl[6]),   # Turquoise aqua
        (15, pk[2], pk[4], pk[5]),   # Amethyst rose
    ]
    for gx, g_base, g_mid, g_glint in glass_sheets:
        # Each sheet angled 3/4 front-to-back (top edge y=2..4, front vertical edge y=4..12)
        c.px(gx + 1, 2, g_mid)
        c.px(gx, 3, g_glint)
        c.px(gx + 1, 3, g_base)
        c.vline(gx, 4, 11, g_mid)
        c.vline(gx + 1, 4, 11, g_base)
        c.px(gx, 5, g_glint)
        c.px(gx, 8, g_glint)
    # Front wooden slot keeper bar across rack bottom
    c.hline(4, 18, 12, cd[5])
    c.hline(4, 18, 13, wd[1])

    # CENTER: White Waffle Cutting Grid & Half-Soldered Stained-Glass Rose Panel (x=19..35, y=7..14)
    c.box(19, 7, 35, 14, cw[4], cw[1])
    for wx in range(20, 35):
        for wy in range(8, 14):
            if (wx + wy) % 2 == 0:
                c.px(wx, wy, cw[5])
    # Jewel-toned stained-glass art panel lying flat on grid (x=21..33, y=8..13)
    c.box(21, 8, 33, 13, kr[2], kr[1])
    # Left half soldered in bright silver-tin seams; right half wrapped in warm copper foil!
    c.rect(22, 9, 25, 10, rd[4])    # ruby pane
    c.px(22, 9, pk[5])
    c.rect(22, 11, 25, 12, bl[4])   # sapphire pane
    c.px(23, 11, gl[6])
    c.rect(26, 9, 28, 12, yl[4])    # central amber diamond/sun
    c.rect(27, 10, 27, 11, yl[5])
    c.rect(29, 9, 32, 10, tl[4])    # turquoise pane
    c.px(30, 9, gl[6])
    c.rect(29, 11, 32, 12, gr[4])   # emerald pane
    # Soldered silver bead lines on left + copper foil lines on right
    c.vline(25, 8, 13, st[6])
    c.hline(22, 26, 10, st[5])
    c.vline(29, 8, 13, og[4])
    c.hline(29, 32, 10, og[4])
    c.hline(28, 33, 8, og[4])
    c.hline(28, 33, 13, og[3])

    # RIGHT: Copper Foil Dispenser Roll, Flux Bottle & Soldering Iron on Stand (x=36..44, y=7..14)
    # Metallic copper-foil dispenser reel (x=36..39, y=7..10)
    c.box(36, 7, 39, 10, og[3], wd[1])
    c.px(37, 8, og[5])
    c.px(38, 8, yl[5])  # copper specular glint
    # Small liquid flux jar + brush (x=36..38, y=11..14)
    c.box(36, 12, 38, 14, yl[3], wd[1])
    c.px(37, 11, kr[1])
    # Electric soldering iron resting in coiled holder stand (x=40..43, y=7..14)
    c.box(40, 11, 43, 14, kr[2], kr[0])  # heavy iron stand base
    c.px(41, 12, yl[4])                   # damp brass cleaning sponge in base!
    c.px(42, 12, yl[5])
    c.vline(42, 7, 9, bl[4])              # blue insulated soldering iron handle
    c.px(41, 9, st[5])                    # hot stainless barrel
    c.px(40, 10, wh[6])                   # hot tinned soldering tip!
    c.px(43, 7, kr[1])                    # power cord curl

    c.validate("mo2k-c17-glass-lampwork")
    return c.img


# ==============================================================================
# 10. mo2k-c17-3d-print-farm (3x2 = 48x32, Form-Class A)
#     메이커스페이스 3D 프린터 2대 & 필라멘트 선반
# ==============================================================================
def gen_3d_print_farm() -> Image.Image:
    c = Canvas(3, 2)
    sh = R["pavement"][0]
    kr = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    tl = R["teal"]
    gr = R["green"]
    rd = R["red"]
    yl = R["yellow"]
    bl = R["blue"]
    pk = R["pink"]
    cr = R["cream"]
    wh = R["white"]

    # Ground contact shadow
    c.rect(3, 27, 46, 30, sh)

    # Matte-black powder-coated steel makerspace bench legs & lower dry-box shelf (y=19..29)
    for rx in (6, 40):
        c.rect(rx, 20, rx + 1, 26, kr[1])
    c.rect(5, 24, 42, 27, kr[2])
    c.hline(5, 42, 24, kr[3])
    c.hline(5, 42, 27, kr[0])

    # Clear filament dry-storage boxes on lower shelf holding extra colorful PLA spools!
    for bx, sp1, sp2 in ((8, yl, pk), (25, bl, gr)):
        c.box(bx, 20, bx + 13, 25, gl[1], cw[1])
        c.hline(bx + 1, bx + 12, 20, cw[4])
        # Spool 1 inside dry-box
        c.rect(bx + 2, 21, bx + 5, 24, sp1[4])
        c.vline(bx + 2, 21, 24, kr[1])
        c.vline(bx + 5, 21, 24, kr[1])
        # Spool 2 inside dry-box
        c.rect(bx + 8, 21, bx + 11, 24, sp2[4])
        c.vline(bx + 8, 21, 24, kr[1])
        c.vline(bx + 11, 21, 24, kr[1])

    # Front black steel square tube legs (x=3..5 and x=42..44, y=19..29)
    for lx in (3, 42):
        c.box(lx, 19, lx + 2, 29, kr[2], kr[0])
        c.vline(lx + 1, 19, 28, kr[3])

    # Butcher-Block Makerspace Benchtop supporting the twin 3D printers (x=2..45, y=13..19)
    c.box(2, 13, 45, 19, cd[4], wd[0])
    c.wood_top(3, 14, 44, 17, cd, base_idx=4, hi_idx=5, grain_idx=3)
    c.hline(3, 44, 18, cr[5])  # crisp front benchtop arris
    c.hline(3, 44, 19, cd[3])
    c.hline(5, 42, 20, kr[0])

    # --- TWIN ENCLOSED GLASS-FRONT COREXY 3D PRINTERS (Class A enclosures!) ---
    # Printer 1: x=4..22, y=5..17  |  Printer 2: x=25..43, y=5..17
    printers = [
        (4, og, tl, og),   # P1: orange + cyan overhead spools, active orange print
        (25, gr, rd, tl),  # P2: lime + crimson overhead spools, active teal print
    ]
    for px0, sp_left, sp_right, model_ramp in printers:
        px1 = px0 + 18

        # Overhead dual PLA filament spool holders mounted on printer roof (y=1..5)
        for sx, sramp in ((px0 + 3, sp_left), (px0 + 10, sp_right)):
            # Dark spool flanges + bright wound filament cylinder
            c.vline(sx, 1, 5, kr[2])
            c.vline(sx + 4, 1, 5, kr[1])
            c.rect(sx + 1, 1, sx + 3, 5, sramp[4])
            c.hline(sx + 1, sx + 3, 1, sramp[5])
            c.hline(sx + 1, sx + 3, 4, sramp[2])
            c.px(sx + 2, 3, kr[3])  # center hub axle
        # White PTFE Bowden filament guide tube curving down into top lid
        c.px(px0 + 8, 3, cw[5])
        c.px(px0 + 9, 4, cw[5])
        c.px(px0 + 9, 5, cw[4])

        # CLASS A 5px Deep 3/4 Top Lid of Enclosed 3D Printer (y=5..9) — strict parallel box!
        c.box(px0, 5, px1, 17, cw[3], kr[0])
        c.rect(px0 + 1, 6, px1 - 1, 8, cw[4])
        # Tinted glass top chamber skylight inset into 3/4 roof (y=6..8)
        c.rect(px0 + 3, 6, px0 + 13, 8, gl[1])
        c.hline(px0 + 4, px0 + 8, 6, gl[3])
        # Crisp 1px front bevel of top lid at y=9
        c.hline(px0 + 1, px1 - 1, 9, cw[5])

        # Front vertical printer housing (y=10..17)
        c.rect(px0 + 1, 10, px1 - 1, 16, kr[2])
        c.vline(px0 + 1, 10, 16, cw[3])  # anodized silver-grey left pillar
        c.vline(px1 - 1, 10, 16, cw[2])

        # Right control bezel column: glowing mini color LCD touchscreen & status LED
        c.rect(px1 - 3, 11, px1 - 2, 13, bl[4])
        c.px(px1 - 3, 11, wh[6])
        c.px(px1 - 2, 12, gl[6])
        c.px(px1 - 2, 15, gr[4])  # green printing-ok LED

        # Illuminated Glass Front Door Chamber (x=px0+2 .. px1-4, y=10..16)
        gx0, gx1 = px0 + 2, px1 - 4
        c.rect(gx0, 10, gx1, 16, gl[0])
        # Warm white chamber LED strip along top of interior
        c.hline(gx0 + 1, gx1 - 1, 10, cr[6])
        # Subtle glass door diagonal reflection on far left
        c.px(gx0 + 1, 12, gl[3])
        c.px(gx0 + 2, 11, gl[4])
        c.px(gx1 - 1, 13, cw[3])  # door handle tab

        # CoreXY carbon gantry bar + printhead + brass nozzle inside chamber (y=11..12)
        c.hline(gx0 + 1, gx1 - 1, 11, st[3])
        hx = (gx0 + gx1) // 2
        c.rect(hx - 1, 11, hx + 1, 12, kr[4])
        c.px(hx, 11, sp_left[4])  # extruder indicator accent
        c.px(hx, 13, yl[5])       # hot brass nozzle tip!

        # Heated golden PEI spring-steel build plate at bottom of chamber (y=15..16)
        c.hline(gx0 + 1, gx1 - 1, 16, yl[3])
        c.hline(gx0 + 2, gx1 - 2, 15, kr[3])

        # Active colorful 3D-printed model taking shape on build plate!
        c.rect(hx - 2, 14, hx + 2, 15, model_ramp[3])
        c.hline(hx - 1, hx + 1, 13, model_ramp[5])
        c.px(hx - 2, 14, model_ramp[4])

    c.validate("mo2k-c17-3d-print-farm")
    return c.img


ITEMS = [
    ("mo2k-c17-pottery-wheel", 2, 2, "C", gen_pottery_wheel),
    ("mo2k-c17-ceramic-kiln", 2, 3, "A", gen_ceramic_kiln),
    ("mo2k-c17-pottery-dry-rack", 3, 3, "A", gen_pottery_dry_rack),
    ("mo2k-c17-woodwork-bench", 4, 2, "A", gen_woodwork_bench),
    ("mo2k-c17-table-saw-wood", 3, 2, "A", gen_table_saw_wood),
    ("mo2k-c17-lumber-rack-wall", 3, 3, "A", gen_lumber_rack_wall),
    ("mo2k-c17-leather-craft-tb", 3, 2, "A", gen_leather_craft_tb),
    ("mo2k-c17-jewelry-bench", 3, 2, "A", gen_jewelry_bench),
    ("mo2k-c17-glass-lampwork", 3, 2, "A", gen_glass_lampwork),
    ("mo2k-c17-3d-print-farm", 3, 2, "A", gen_3d_print_farm),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c17_b07 (4x QA Sheet | Ceramics, Woodwork, Leather, Jewelry, Glass & FabLab | fable-city)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(40, 38, 56, 255),
            outline=(84, 76, 104, 255),
            width=1,
        )

        up_w, up_h = img.width * scale, img.height * scale
        ox = cx0 + (cell_w - up_w) // 2
        oy = cy0 + 18 + (cell_h - 56 - up_h) // 2

        # Subtle checkerboard + 16px tile grid behind 4x sprite
        for ty in range(ht):
            for tx in range(wt):
                gx0 = ox + tx * 16 * scale
                gy0 = oy + ty * 16 * scale
                bg = (52, 50, 70, 255) if (tx + ty) % 2 == 0 else (46, 44, 62, 255)
                draw.rectangle(
                    [gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1],
                    fill=bg,
                    outline=(72, 70, 92, 255),
                )

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (ox, oy))

        short_id = item_id.replace("mo2k-c17-", "")
        label1 = f"{idx + 1}. {short_id}"
        label2 = f"{wt}x{ht} ({img.width}x{img.height}px) | Class {fcls}"
        draw.text((cx0 + 12, cy0 + cell_h - 36), label1, fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 20), label2, fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        img = fn()
        assert img.size == (wt * 16, ht * 16), f"{item_id}: wrong size {img.size}"
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, wt, ht, fcls, img))
        print(f"Generated {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
