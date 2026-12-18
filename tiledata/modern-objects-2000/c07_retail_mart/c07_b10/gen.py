#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c07_b10 (매장 창고·물류·세일 배너·소품 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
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


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hv = h.lstrip("#")
            rgb = (int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {h}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                assert c[3] == 255 and (c[0], c[1], c[2]) in ALLOWED_RGB, f"Invalid color {c}"
                self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int] | None]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(x0 + dx, y0 + dy, cmap[ch])


# ---------------------------------------------------------------------------
# 1. mo2k-c07-sale-banner-stand (1x3 = 16x48, Class C)
# Freestanding retail X-banner display sign in bright crimson and yellow reading bold 'SALE'
# ---------------------------------------------------------------------------
def gen_sale_banner_stand() -> Image.Image:
    c = Canvas(16, 48)
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground shadow under tripod legs
    c.hline(3, 13, 45, asph[1])
    c.hline(4, 12, 46, asph[0])

    # Rear stabilizing leg (tucked higher & darker for 3/4 Class C depth)
    c.vline(8, 37, 42, kr[1])
    c.set(8, 43, kr[0])
    c.set(9, 43, asph[0])

    # Central X-hub behind lower banner + front tripod legs spreading out
    c.rect(7, 36, 8, 38, kr[3])
    c.set(7, 37, st[5])  # gleaming pivot pin
    # Left front leg (metallic top highlight + dark carbon body)
    c.set(6, 39, st[4]); c.set(6, 40, kr[2])
    c.set(5, 40, st[4]); c.set(5, 41, kr[2])
    c.set(4, 41, st[3]); c.set(4, 42, kr[2])
    c.set(3, 42, st[4]); c.set(3, 43, kr[2])
    c.rect(2, 44, 3, 44, kr[1])  # rubber foot
    c.set(2, 43, st[5])          # metal foot cap
    # Right front leg
    c.set(9, 39, st[3]); c.set(9, 40, kr[1])
    c.set(10, 40, st[3]); c.set(10, 41, kr[1])
    c.set(11, 41, st[2]); c.set(11, 42, kr[1])
    c.set(12, 42, st[3]); c.set(12, 43, kr[1])
    c.rect(12, 44, 13, 44, kr[0])  # rubber foot

    # Top X-banner carbon rod tips & silver grommet clips at corners
    c.set(2, 2, kr[2])
    c.set(13, 2, kr[1])
    c.set(2, 3, st[5])
    c.set(13, 3, st[4])

    # Vinyl banner sheet (x=2..13, y=3..36) - slim taut sheet, colored material outline
    c.vline(2, 4, 35, mp[1])
    c.vline(13, 4, 35, mp[0])
    c.hline(3, 12, 3, yl[3])
    c.hline(3, 12, 36, mp[0])

    # Top golden-yellow header bar (y=4..6)
    c.rect(3, 4, 12, 5, yl[4])
    c.hline(3, 9, 4, yl[5])
    c.hline(3, 12, 6, yl[2])
    # Little red star accents in header
    c.set(4, 5, rd[2])
    c.set(11, 5, rd[2])

    # Main crimson body (y=7..31) with diagonal warm sheen from top-left
    for y in range(7, 32):
        for x in range(3, 13):
            d = (x - 3) + (y - 7) * 0.45
            if d < 5.5:
                col = rd[3]
            elif d < 11.0:
                col = rd[2]
            else:
                col = mp[2]
            c.set(x, y, col)
    # Left vertical sheen highlight inside vinyl edge
    c.vline(3, 7, 26, rd[4])

    # Bold vertical 'S A L E' pixel typography (each 6x5 with 1px dark drop shadow)
    glyphs = [
        # S (y=7..11)
        (7, [
            ".YYYYY",
            "YY...s",
            ".YYYYs",
            "s...YY",
            "YYYYYs",
        ]),
        # A (y=13..17)
        (13, [
            ".YYYY.",
            "YY..YY",
            "YYYYYY",
            "YYs.YY",
            "YYs.YY",
        ]),
        # L (y=19..23)
        (19, [
            "YY....",
            "YYs...",
            "YYs...",
            "YYs...",
            "YYYYYY",
        ]),
        # E (y=25..29)
        (25, [
            "YYYYYY",
            "YY..ss",
            "YYYYY.",
            "YY..ss",
            "YYYYYY",
        ]),
    ]
    cmap = {"Y": wh[6], "s": mp[0]}
    for gy, rows in glyphs:
        c.bitmap(5, gy, rows, cmap)
        # Warm yellow gradient on lower half of each letter for pop
        for dy in (3, 4):
            for dx, ch in enumerate(rows[dy]):
                if ch == "Y":
                    c.set(5 + dx, gy + dy, yl[5])

    # Bottom yellow promo ribbon (y=32..35) with bold red '!!' / '50%' accent bars
    c.hline(3, 12, 32, yl[5])
    c.rect(3, 33, 12, 34, yl[4])
    c.hline(3, 12, 35, yl[2])
    for x in (5, 7, 8, 10):
        c.set(x, 33, mp[2])
        c.set(x, 34, mp[1])

    # Corner grommets (top & bottom)
    c.set(3, 4, st[6])
    c.set(12, 4, st[4])
    c.set(2, 36, kr[2])
    c.set(13, 36, kr[1])
    c.set(3, 35, st[5])
    c.set(12, 35, st[4])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c07-stock-cart-boxes (2x2 = 32x32, Class C)
# Blue folding flat-bed retail stocking dolly piled high with taped brown cartons
# ---------------------------------------------------------------------------
def draw_carton(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    tape_col: tuple[int, int, int, int],
    tape_hi: tuple[int, int, int, int],
    stripe_col: tuple[int, int, int, int] | None = None,
    label_pos: tuple[int, int] | None = None,
) -> None:
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    ink = R["ink"]

    # Outer outline in dark warm wood[1] (no black)
    c.hline(x0 + 1, x1 - 1, y0, wd[2])
    c.hline(x0 + 1, x1 - 1, y1, wd[0])
    c.vline(x0, y0 + 1, y1 - 1, wd[1])
    c.vline(x1, y0 + 1, y1 - 1, wd[0])
    c.set(x0, y0, wd[2])
    c.set(x1, y0, wd[1])
    c.set(x0, y1, wd[1])
    c.set(x1, y1, wd[0])

    # Orthographic 3/4 top lid (y0+1 .. y0+top_h-1)
    ty1 = y0 + top_h - 1
    c.rect(x0 + 1, y0 + 1, x1 - 1, ty1, cd[4])
    c.hline(x0 + 1, x1 - 2, y0 + 1, cd[5])
    # Front crease edge highlight
    edge_y = y0 + top_h
    c.hline(x0 + 1, x1 - 1, edge_y, cd[6])

    # Front vertical face
    c.rect(x0 + 1, edge_y + 1, x1 - 1, y1 - 1, cd[3])
    c.vline(x0 + 1, edge_y + 1, y1 - 1, cd[4])  # left warm light
    c.vline(x1 - 1, edge_y + 1, y1 - 1, cd[2])  # right shade
    c.hline(x0 + 1, x1 - 1, y1 - 1, cd[2])

    # Optional printed brand stripe across front
    if stripe_col is not None and edge_y + 3 <= y1 - 2:
        sy = y1 - 3
        c.hline(x0 + 2, x1 - 2, sy, stripe_col)

    # Center packing tape across top lid & folding 2px down front face
    mx = (x0 + x1) // 2
    c.vline(mx, y0 + 1, ty1, tape_hi)
    if x1 - x0 >= 8:
        c.vline(mx + 1, y0 + 1, ty1, tape_col)
        c.set(mx, edge_y, tape_hi)
        c.set(mx + 1, edge_y, tape_col)
        c.rect(mx, edge_y + 1, mx + 1, min(y1 - 2, edge_y + 2), tape_col)
    else:
        c.set(mx, edge_y, tape_hi)
        c.vline(mx, edge_y + 1, min(y1 - 2, edge_y + 2), tape_col)

    # Shipping barcode label on front face
    if label_pos is not None:
        lx, ly = label_pos
        c.rect(lx, ly, lx + 3, ly + 2, wh[6])
        c.set(lx + 1, ly + 1, ink[1])
        c.set(lx + 2, ly + 1, R["red"][3])


def gen_stock_cart_boxes() -> Image.Image:
    c = Canvas(32, 32)
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    gn = R["green"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.hline(4, 29, 29, asph[1])
    c.hline(5, 28, 30, asph[0])

    # Rear-row caster wheels (tucked 1px higher & darker for 3/4 depth)
    for wx in (9, 23):
        c.rect(wx, 25, wx + 2, 27, kr[1])
        c.set(wx + 1, 25, st[2])

    # Front-row swivel casters (left swivel & right fixed)
    for wx in (6, 25):
        c.rect(wx, 25, wx + 2, 26, st[4])
        c.set(wx, 25, st[5])
        c.rect(wx, 27, wx + 2, 29, kr[2])
        c.set(wx, 27, kr[3])
        c.set(wx + 2, 29, kr[0])
        c.set(wx + 1, 28, st[5])  # axle hub dot

    # Chrome tubular push-handle on left (3/4 hollow U-loop: back post x=4, 1px gap x=3, front post x=2)
    c.vline(4, 4, 20, st[3])
    c.vline(5, 4, 20, st[1])
    # Top crossbar linking back post to front post
    c.hline(3, 5, 4, st[5])
    c.hline(2, 4, 5, st[6])
    # Middle safety crossbar across U-loop
    c.hline(2, 4, 13, st[5])
    c.hline(2, 4, 14, st[2])
    # Front upright tube (brighter chrome, clear 1px open gap at x=3!)
    c.vline(2, 6, 22, st[6])
    c.vline(1, 6, 22, st[2])
    # Black folding hinge brackets at deck
    c.rect(2, 20, 5, 21, kr[2])
    c.set(2, 20, kr[3])

    # Blue flat-bed dolly platform (x=2..29, y=20..25)
    # 3/4 top deck surface (y=20..22) visible at edges around boxes
    c.hline(4, 28, 20, nv[1])
    c.rect(3, 21, 28, 22, bl[4])
    c.hline(3, 27, 21, bl[5])
    # Anti-slip grip dots on exposed deck strip
    for gx in range(5, 28, 3):
        c.set(gx, 22, bl[3])
    # White/grey non-marking rubber perimeter bumper + front blue skirt (y=23..25)
    c.hline(2, 29, 23, wh[4])
    c.set(2, 23, wh[5])
    c.rect(2, 24, 29, 24, bl[3])
    c.hline(2, 29, 25, nv[1])
    c.vline(2, 22, 24, bl[4])
    c.vline(29, 21, 24, nv[1])

    # Stacked cardboard cartons (strictly orthographic 3/4 rectangles, zero isometric diagonals!)
    # 1) Back/bottom-left large heavy carton (x=6..17, y=11..21, top_h=4)
    draw_carton(
        c, 6, 11, 17, 21, top_h=4,
        tape_col=cr[4], tape_hi=cr[5],
        stripe_col=rd[3], label_pos=(8, 17),
    )
    # 2) Bottom-right medium beverage carton (x=17..28, y=13..21, top_h=3)
    draw_carton(
        c, 17, 13, 28, 21, top_h=3,
        tape_col=cr[4], tape_hi=cr[5],
        stripe_col=bl[3], label_pos=(23, 17),
    )
    # Cast 1px contact shadow of upper boxes onto lower box lids
    c.hline(8, 16, 12, R["wood"][2])
    c.hline(19, 26, 14, R["wood"][2])

    # 3) Upper-left medium parcel (x=7..16, y=3..12, top_h=4)
    draw_carton(
        c, 7, 3, 16, 12, top_h=4,
        tape_col=yl[3], tape_hi=yl[5],
        stripe_col=None, label_pos=(9, 9),
    )
    # Tiny red fragile badge on upper-left box
    c.rect(14, 9, 14, 10, rd[3])

    # 4) Upper-right small parcel (x=18..26, y=6..14, top_h=3)
    draw_carton(
        c, 18, 6, 26, 14, top_h=3,
        tape_col=gn[4], tape_hi=gn[5],
        stripe_col=None, label_pos=(20, 11),
    )

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c07-step-ladder-stock (1x3 = 16x48, Class C)
# Sturdy steel rolling retail stockroom ladder with yellow safety handrails
# ---------------------------------------------------------------------------
def gen_step_ladder_stock() -> Image.Image:
    c = Canvas(16, 48)
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    orng = R["orange"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.hline(2, 14, 45, asph[1])
    c.hline(3, 13, 46, asph[0])

    # Rear support frame legs & cross-bracing (darker inner rails x=4, x=11, y=19..42)
    c.vline(4, 19, 42, st[1])
    c.vline(11, 19, 42, st[1])
    # Rear horizontal & X-brace bars visible between front steps
    c.hline(5, 10, 22, st[1])
    c.hline(5, 10, 32, st[1])
    for i in range(6):
        c.set(5 + i, 26 + i, st[1])
        c.set(10 - i, 26 + i, st[1])
    # Rear caster wheels (tucked higher at y=41..43)
    c.rect(4, 41, 5, 43, kr[1])
    c.rect(10, 41, 11, 43, kr[1])

    # Yellow safety handrail loop at top (x=2..13, y=2..17)
    # Top rear safety bar (y=3..4) & mid waist guard bar (y=9..10)
    c.hline(3, 12, 2, orng[1])
    c.hline(3, 12, 3, yl[5])
    c.hline(3, 12, 4, yl[3])
    c.hline(3, 12, 9, yl[4])
    c.hline(3, 12, 10, yl[2])

    # Left & right vertical yellow handrail posts (x=2..3 and x=12..13, y=3..17)
    c.vline(2, 3, 17, orng[1])
    c.vline(3, 3, 17, yl[5])
    c.vline(12, 4, 17, yl[4])
    c.vline(13, 3, 17, orng[1])
    c.set(2, 3, yl[4])
    c.set(13, 3, yl[3])

    # Top standing platform deck (x=3..12, y=15..19 -> 4px 3/4 diamond-plate top + 1px front lip)
    c.hline(3, 12, 15, st[2])
    c.rect(3, 16, 12, 18, st[5])
    c.hline(3, 11, 16, st[6])
    for gx in range(4, 12, 2):
        c.set(gx, 17, st[3])
        c.set(gx + 1 if gx + 1 < 12 else gx, 18, st[4])
    c.hline(3, 12, 19, st[2])
    c.hline(3, 12, 20, st[0])  # under-platform shadow

    # Front vertical steel stringer rails (strictly parallel x=2..3 and x=12..13, y=18..43)
    c.vline(2, 18, 43, st[1])
    c.vline(3, 18, 43, st[5])
    c.vline(12, 18, 43, st[4])
    c.vline(13, 18, 43, st[0])

    # 4 crisp 3/4 steps descending toward viewer (y=23, 28, 33, 38)
    for sy in (23, 28, 33, 38):
        # 2px bright tread top + anti-slip grip dots + 1px front edge
        c.hline(3, 12, sy, st[6])
        c.hline(3, 12, sy + 1, st[4])
        for gx in range(4, 12, 2):
            c.set(gx, sy + 1, st[2])
        c.hline(3, 12, sy + 2, st[1])

    # Yellow spring-caster wheel guards & front rubber feet at bottom (y=42..45)
    c.rect(2, 42, 4, 43, yl[4])
    c.set(2, 42, yl[5])
    c.rect(2, 44, 4, 45, kr[2])
    c.set(4, 45, kr[0])

    c.rect(11, 42, 13, 43, yl[3])
    c.set(11, 42, yl[4])
    c.rect(11, 44, 13, 45, kr[1])
    c.set(13, 45, kr[0])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c07-price-sign-floor (1x2 = 16x32, Class C)
# Chrome telescopic retail sign holder framing a bright yellow-and-red '50% OFF' placard
# ---------------------------------------------------------------------------
def gen_price_sign_floor() -> Image.Image:
    c = Canvas(16, 32)
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground shadow
    c.hline(4, 12, 29, asph[1])
    c.hline(5, 11, 30, asph[0])

    # Weighted 3/4 rectangular chrome floor base (x=4..11, y=26..29)
    c.hline(5, 10, 26, st[5])
    c.rect(4, 27, 11, 28, st[4])
    c.hline(4, 9, 27, st[6])
    c.hline(4, 11, 29, st[1])
    c.set(3, 28, st[2])
    c.set(12, 28, st[1])

    # Telescopic chrome pole (x=7..8, y=17..27)
    c.vline(7, 17, 27, st[6])
    c.vline(8, 17, 27, st[3])
    # Telescopic adjustment collar ring at y=22
    c.set(6, 22, st[2])
    c.set(7, 22, st[5])
    c.set(8, 22, st[1])
    c.set(9, 22, st[0])

    # Slim chrome poster snap-frame (x=1..14, y=2..17) - Class C thin frame (1px bevel)
    c.hline(2, 13, 2, st[6])
    c.set(1, 2, st[4])
    c.set(14, 2, st[3])
    c.vline(1, 3, 16, st[5])
    c.vline(14, 3, 16, st[1])
    c.hline(1, 14, 17, st[1])
    c.hline(2, 13, 16, st[3])

    # Poster interior (x=2..13, y=3..15)
    # Upper crimson band (y=3..9) with bold '50%'
    c.rect(2, 3, 13, 9, rd[2])
    c.hline(2, 13, 3, rd[3])
    c.bitmap(2, 4, [
        "WWW.WWW.W.W.",
        "W...W.W...W.",
        "WWW.W.W..W..",
        "..W.W.W.W...",
        "WWW.WWW.W.W.",
    ], {"W": wh[6]})
    # Warm yellow highlight on '50' bottom row
    for x in (2, 3, 4, 6, 7, 8):
        c.set(x, 8, yl[5])

    # Lower bright yellow band (y=10..15) with bold crimson 'OFF'
    c.rect(2, 10, 13, 15, yl[4])
    c.hline(2, 13, 10, yl[5])
    c.bitmap(2, 11, [
        "RRR.RRR.RRR.",
        "R.R.R...R...",
        "R.R.RR..RR..",
        "R.R.R...R...",
        "RRR.R...R...",
    ], {"R": mp[1]})

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c07-locker-bag-mart (2x3 = 32x48, Class A)
# Clean blue-and-white 9-door supermarket entrance bag-check coin locker bank with brass keys
# ---------------------------------------------------------------------------
def gen_locker_bag_mart() -> Image.Image:
    c = Canvas(32, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["tile"]
    st = R["steel"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground shadow & right side contact shadow
    c.hline(3, 30, 45, asph[1])
    c.hline(4, 29, 46, asph[0])
    c.vline(29, 9, 45, asph[1])

    # Strictly vertical Class A outer cabinet silhouette (x=2..28, y=3..44)
    c.hline(3, 27, 3, tl[2])
    c.vline(2, 4, 44, tl[1])
    c.vline(28, 4, 44, nv[0])
    c.hline(2, 28, 44, nv[0])

    # Class A 6px Top Deck (y=4..8) + 1px crisp front edge (y=9) + 2px header fascia/eave (y=10..12)
    c.rect(3, 4, 27, 8, cw[4])
    c.hline(3, 26, 4, cw[5])
    c.hline(4, 22, 5, wh[6])  # top-left roof sheen
    # Subtle instruction plate strip resting near back of top deck
    c.hline(6, 24, 7, bl[3])
    # 1px crisp front roof edge
    c.hline(3, 27, 9, wh[6])
    # 2px cobalt-blue supermarket header fascia + 1px eave shadow beneath
    c.rect(3, 10, 27, 11, bl[3])
    c.hline(3, 18, 10, bl[4])
    # Tiny white 'LOCKER' / bag icon graphic on blue fascia
    c.rect(5, 10, 6, 11, wh[6])
    for tx in (9, 11, 13, 15, 17, 19):
        c.set(tx, 10, wh[6])
    c.hline(22, 25, 10, yl[4])
    c.hline(3, 27, 12, tl[2])  # eave shadow above locker doors

    # Front white steel cabinet frame (y=13..41)
    c.rect(3, 13, 27, 41, cw[4])
    c.vline(3, 13, 41, wh[6])   # left highlight bevel
    c.vline(27, 13, 41, cw[2])  # right inner bevel

    # 3x3 grid of 9 blue-and-white locker doors
    # Columns: (4..10), (12..18), (20..26) - each 7px wide, separated by white frame mullions x=11, 19
    # Rows: (14..21), (23..30), (32..39) - each 8px tall, separated by white rails y=22, 31
    col_xs = [4, 12, 20]
    row_ys = [14, 23, 32]
    occupied = {(0, 1), (1, 2)}  # 2 doors occupied (no dangling brass key, red LED/tag)

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            # Alternating clean supermarket palette: outer rows rich sky-blue, middle row crisp white-blue accent
            is_blue = (r_idx != 1)
            base = bl[4] if is_blue else cw[5]
            hi = bl[5] if is_blue else wh[6]
            sh = bl[2] if is_blue else cw[2]
            vent = bl[2] if is_blue else cw[2]

            c.rect(cx, ry, cx + 6, ry + 7, base)
            c.hline(cx, cx + 5, ry, hi)
            c.vline(cx, ry, ry + 6, hi)
            c.hline(cx, cx + 6, ry + 7, sh)
            c.vline(cx + 6, ry, ry + 7, sh)

            # Top-left number plate badge
            plate_col = wh[6] if is_blue else bl[3]
            c.rect(cx + 1, ry + 1, cx + 2, ry + 1, plate_col)

            # Bottom-left mini ventilation louvers
            c.hline(cx + 1, cx + 3, ry + 5, vent)
            c.hline(cx + 1, cx + 3, ry + 6, vent)

            # Right-side coin lock cylinder & recessed handle pocket
            c.rect(cx + 4, ry + 2, cx + 5, ry + 5, cw[3] if is_blue else cw[2])
            c.set(cx + 4, ry + 3, st[2])  # handle slot

            if (r_idx, c_idx) in occupied:
                # Occupied red indicator dot, key taken by shopper
                c.set(cx + 5, ry + 2, rd[3])
            else:
                # Tiny gleaming brass key & orange wristband fob hanging in lock!
                c.set(cx + 5, ry + 2, yl[5])  # brass key head
                c.set(cx + 5, ry + 3, yl[3])  # brass shaft
                c.set(cx + 5, ry + 4, orng[4])  # numbered key fob

    # Divider shadows
    for mx in (11, 19):
        c.vline(mx, 14, 40, cw[3])
    for my in (22, 31):
        c.hline(4, 26, my, cw[3])

    # Recessed dark navy/steel kickplate plinth (y=42..43)
    c.hline(3, 27, 41, cw[2])
    c.rect(3, 42, 27, 43, nv[1])
    c.hline(4, 26, 42, nv[0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c07-atm-cvs-compact (1x3 = 16x48, Class A)
# Compact blue-and-silver convenience-store indoor ATM terminal with glowing screen, keypad, cash slot
# ---------------------------------------------------------------------------
def gen_atm_cvs_compact() -> Image.Image:
    c = Canvas(16, 48)
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    gn = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground shadow & right side contact shadow
    c.hline(2, 14, 45, asph[1])
    c.hline(3, 13, 46, asph[0])
    c.vline(14, 9, 45, asph[1])

    # Strictly vertical Class A outer cabinet (x=2..13, y=3..44)
    c.hline(3, 12, 3, nv[1])
    c.vline(2, 4, 44, nv[1])
    c.vline(13, 4, 44, nv[0])
    c.hline(2, 13, 44, st[0])

    # Class A 5px Top Hood Surface (y=4..8) + 1px front highlight edge (y=9)
    c.rect(3, 4, 12, 8, bl[4])
    c.hline(3, 11, 4, bl[5])
    c.hline(4, 9, 5, bl[5])
    c.hline(3, 12, 9, wh[6])  # crisp front roof edge

    # Illuminated blue 'ATM' marquee header (y=10..13) + eave shadow (y=14)
    c.rect(3, 10, 12, 13, bl[2])
    # Crisp 3px-tall 'ATM' pixel typography across x=3..12, y=11..13
    c.bitmap(3, 11, [
        ".W.WWW.G.G",
        "WWW.W..GGG",
        "W.W.W..G.G",
    ], {"W": wh[6], "G": gn[5]})
    c.hline(3, 12, 14, nv[0])  # eave shadow into recessed monitor bay

    # Upper silver side cheeks & recessed glowing touchscreen (y=15..24)
    c.vline(3, 15, 25, st[5])
    c.vline(12, 15, 25, st[3])
    c.rect(4, 15, 11, 22, st[1])  # dark monitor bezel
    # Glowing cyan/blue LCD screen (x=5..10, y=16..21)
    c.rect(5, 16, 10, 21, gl[5])
    c.hline(5, 10, 16, bl[4])     # UI top bar
    c.set(5, 17, wh[6]); c.set(6, 17, gl[6]); c.set(5, 18, gl[6])  # glass reflection
    # Screen quick-cash buttons
    c.set(5, 19, wh[6]); c.set(5, 20, yl[5])
    c.set(10, 18, wh[6]); c.set(10, 20, wh[6])

    # Receipt printer (left) & glowing green card slot (right) at y=23..24
    c.rect(4, 23, 11, 24, st[3])
    c.hline(4, 6, 23, st[1])
    c.set(5, 24, wh[6])           # tiny white paper receipt tip
    c.rect(9, 23, 11, 24, gn[4])  # glowing green card reader bezel
    c.set(10, 23, st[0])          # card slot slit

    # Keypad shelf (y=25..28: 3px flat silver shelf + PIN keys + front lip + eave shadow)
    c.rect(3, 25, 12, 27, st[5])
    c.hline(3, 12, 25, st[6])
    # PIN pad grid + cancel/clear/enter colored dots
    c.rect(5, 25, 8, 26, st[2])
    c.set(10, 25, rd[3])
    c.set(10, 26, yl[4])
    c.set(10, 27, gn[4])
    c.hline(3, 12, 28, st[4])
    c.hline(3, 12, 29, st[1])  # under-shelf shadow

    # Lower silver-and-blue cash vault body (y=30..43)
    c.rect(3, 30, 12, 42, st[4])
    c.vline(3, 30, 42, bl[3])   # blue side trim stripe
    c.vline(12, 30, 42, bl[2])
    c.vline(4, 30, 42, st[5])   # brushed steel highlight

    # Cash dispenser shutter (x=5..10, y=31..33)
    c.rect(5, 31, 10, 33, st[1])
    c.hline(5, 10, 32, st[0])
    c.hline(5, 10, 33, st[5])

    # Lower vault service door seam & lock (y=35..41)
    c.hline(5, 10, 35, st[2])
    c.vline(5, 35, 41, st[2])
    c.vline(10, 35, 41, st[2])
    c.set(9, 38, st[1])

    # Dark recessed base kickplate (y=42..43)
    c.rect(3, 42, 12, 43, st[1])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c07-umbrella-bagger (1x2 = 16x32, Class A)
# Brushed stainless steel rainy-day mall entrance wet-umbrella sleeve wrapper with green bags
# ---------------------------------------------------------------------------
def gen_umbrella_bagger() -> Image.Image:
    c = Canvas(16, 32)
    st = R["steel"]
    kr = R["kuro"]
    gn = R["green"]
    tl = R["teal"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground shadow & right contact shadow
    c.hline(3, 13, 29, asph[1])
    c.hline(4, 12, 30, asph[0])
    c.vline(13, 10, 29, asph[1])

    # Strictly vertical Class A stainless housing (x=3..12, y=4..28)
    c.hline(4, 11, 4, st[2])
    c.vline(3, 5, 28, st[1])
    c.vline(12, 5, 28, st[0])
    c.hline(3, 12, 28, kr[0])

    # Class A 5px Top Deck (y=5..8) + U-shaped insertion slot + 1px front edge (y=9) + eave (y=10)
    c.rect(4, 5, 11, 8, st[5])
    c.hline(4, 10, 5, st[6])
    # Top U-shaped umbrella insertion chute filled with green bag cartridge top
    c.rect(6, 6, 9, 8, st[1])
    c.hline(6, 9, 7, gn[4])
    c.set(7, 7, gn[5])
    # Front chrome edge (with central V-notch opening for pulling wrapped umbrella forward!)
    c.hline(4, 11, 9, st[6])
    c.rect(7, 8, 8, 9, gn[3])  # front pull-out slot gap showing green bag
    c.hline(4, 11, 10, st[2])  # eave shadow

    # Brushed stainless front panel (y=11..26)
    for y in range(11, 27):
        c.set(4, y, st[6] if y < 22 else st[5])
        c.set(5, y, st[5])
        c.set(6, y, st[4])
        c.set(7, y, st[4])
        c.set(8, y, st[4])
        c.set(9, y, st[3])
        c.set(10, y, st[3])
        c.set(11, y, st[2])

    # Emerald instruction placard on upper front (x=5..10, y=12..14) with tiny white umbrella icon
    c.rect(5, 12, 10, 14, gn[3])
    c.hline(5, 9, 12, gn[4])
    c.hline(6, 9, 13, wh[6])
    c.set(7, 12, wh[6])
    c.set(8, 14, wh[6])

    # Front vertical dispenser window revealing green plastic sleeve stack (x=6..9, y=16..24)
    c.rect(5, 16, 10, 24, st[2])
    c.rect(6, 16, 9, 24, gn[4])
    c.vline(6, 16, 23, gn[5])
    c.vline(7, 17, 21, wh[6])   # glossy plastic bag highlight reflection
    c.vline(9, 16, 24, tl[2])   # recessed window inner shadow
    c.hline(6, 9, 24, gn[2])

    # Dark rubber base bumper plinth (y=27..28)
    c.rect(4, 27, 11, 27, kr[2])
    c.set(4, 27, kr[3])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c07-sanitizer-stand (1x2 = 16x32, Class C)
# Slim white metal entrance pedestal holding automatic hand-sanitizer dispenser & welcome card
# ---------------------------------------------------------------------------
def gen_sanitizer_stand() -> Image.Image:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    gn = R["green"]
    asph = R["asphalt"]

    # Ground shadow
    c.hline(4, 12, 29, asph[1])
    c.hline(5, 11, 30, asph[0])

    # Weighted flat white pedestal base (x=4..11, y=26..29)
    c.hline(5, 10, 26, cw[3])
    c.rect(4, 27, 11, 28, wh[5])
    c.hline(4, 9, 27, wh[6])
    c.hline(4, 11, 29, cw[1])
    c.set(3, 28, cw[2])
    c.set(12, 28, cw[1])

    # Slim white powder-coated pole (x=7..8, y=17..27)
    c.vline(7, 17, 27, wh[6])
    c.vline(8, 17, 27, cw[2])

    # Top teal-and-white 'WELCOME' sign card topper (x=5..10, y=2..6)
    c.hline(5, 10, 2, tl[2])
    c.rect(5, 3, 10, 4, tl[4])
    c.set(6, 3, wh[6]); c.set(8, 3, wh[6]); c.set(9, 3, wh[6])
    c.rect(5, 5, 10, 5, wh[6])
    c.hline(5, 10, 6, cw[2])  # crisp bottom edge of welcome card separating from dispenser below
    c.vline(4, 3, 6, cw[1])
    c.vline(11, 3, 6, cw[0])
    c.set(7, 5, tl[3]); c.set(8, 5, tl[4])

    # Automatic touchless dispenser unit (x=5..10, y=7..16)
    c.vline(4, 8, 16, cw[1])
    c.vline(11, 8, 16, cw[0])
    # Rounded 2px top cap
    c.hline(5, 10, 7, wh[6])
    c.hline(5, 10, 8, wh[5])
    # White ABS front body
    c.rect(5, 9, 10, 13, wh[6])
    c.vline(10, 9, 13, cw[3])
    # Translucent blue gel level window + green ready LED
    c.rect(7, 9, 8, 11, gl[5])
    c.set(7, 9, gl[6])
    c.set(7, 12, gn[5])

    # Dark recessed hand-sensor alcove & protruding drip catch tray (y=14..16)
    c.rect(5, 14, 10, 15, cw[1])
    c.set(7, 14, wh[5])  # nozzle tip
    c.hline(4, 11, 16, wh[5])
    c.hline(5, 10, 17, cw[1])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c07-store-mirror-sec (1x1 = 16x16, Class C)
# Circular convex acrylic retail security dome mirror mounted on slim angled bracket
# ---------------------------------------------------------------------------
def gen_store_mirror_sec() -> Image.Image:
    c = Canvas(16, 16)
    st = R["steel"]
    kr = R["kuro"]
    orng = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    asph = R["asphalt"]

    # Wall/ceiling mounting plate & slim angled arm at top-left (x=3..8, y=1..4)
    c.rect(4, 1, 7, 2, st[4])
    c.set(4, 1, st[6])
    c.set(7, 1, st[2])
    c.hline(4, 7, 3, st[1])
    c.set(6, 3, st[5])
    c.set(7, 4, kr[2])

    # Subtle drop shadow under/right of convex dome
    for sx, sy in [(13, 8), (13, 9), (13, 10), (12, 11), (12, 12), (11, 13), (8, 14), (9, 14), (10, 14)]:
        c.set(sx, sy, asph[1])

    # Circular 11x11 convex security mirror (center at 7.5, 8.5 -> x=2..12, y=3..13)
    cx, cy = 7.0, 8.0
    for y in range(3, 14):
        for x in range(2, 13):
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy
            if r2 <= 28.5:
                if r2 >= 18.5:
                    # Protective retail mirror hood rim: bright orange-red safety visor on upper arc, dark charcoal rim below
                    if dy < 0.5 and dx < 3.5:
                        col = orng[4] if (dx + dy < -2.0) else orng[3]
                        if r2 >= 24.0:
                            col = orng[1]
                    else:
                        col = kr[2] if dx < 0 else kr[1]
                        if r2 >= 24.0:
                            col = kr[0]
                    c.set(x, y, col)
                else:
                    # Convex wide-angle reflective acrylic dome interior
                    # Warped aisle reflection + lush spherical depth gradient
                    d_light = (dx + 1.8) ** 2 + (dy + 1.8) ** 2
                    if d_light < 2.3:
                        col = wh[6]
                    elif d_light < 5.5:
                        col = gl[6]
                    elif dy < -0.5:
                        col = gl[5]
                    elif abs(dy - 1.2) < 0.9 and -2.5 <= dx <= 2.5:
                        # Warped reflection of bright store aisle shelf band
                        col = gl[2] if dx > 0 else gl[3]
                    elif dy > 2.2 and dx > 0.5:
                        # Secondary rim bounce reflection on lower-right convex curve
                        col = gl[5]
                    else:
                        col = gl[3] if dx < 0.5 else gl[2]
                    c.set(x, y, col)

    # Extra crisp curved specular highlight crescent & reflected warm store ceiling light arc
    c.set(5, 5, wh[6])
    c.set(6, 5, wh[6])
    c.set(5, 6, wh[6])
    c.set(4, 7, gl[6])
    c.set(8, 6, cr[6])
    c.set(9, 7, cr[5])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c07-promo-balloon-arch (1x3 = 16x48, Class C)
# Festive retail grand-opening stacked column of glossy crimson, gold, and white helium balloons
# ---------------------------------------------------------------------------
def draw_balloon(c: Canvas, cx: int, cy: int, rx: int, ry: int, theme: str) -> None:
    if theme == "crimson":
        out, sh, mid, hi, spec = R["maple"][1], R["red"][1], R["red"][3], R["red"][4], R["white"][6]
    elif theme == "gold":
        out, sh, mid, hi, spec = R["yellow"][1], R["yellow"][2], R["yellow"][4], R["yellow"][5], R["white"][6]
    else:  # pearl white
        out, sh, mid, hi, spec = R["coolwhite"][1], R["coolwhite"][3], R["white"][5], R["white"][6], R["white"][6]

    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x - cx) / (rx + 0.35)
            ny = (y - cy) / (ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.70:
                    c.set(x, y, out)
                else:
                    l_dist = (nx + 0.38) ** 2 + (ny + 0.38) ** 2
                    if l_dist < 0.16:
                        c.set(x, y, spec)
                    elif l_dist < 0.45:
                        c.set(x, y, hi)
                    elif nx + ny < 0.35:
                        c.set(x, y, mid)
                    else:
                        c.set(x, y, sh)
    # Crisp 1px glossy specular dot in top-left quadrant
    c.set(cx - max(1, rx // 2), cy - max(1, ry // 2), spec)


def gen_promo_balloon_arch() -> Image.Image:
    c = Canvas(16, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    asph = R["asphalt"]

    # Ground shadow
    c.hline(3, 13, 45, asph[1])
    c.hline(4, 12, 46, asph[0])

    # Weighted white/steel floor stand plate (x=4..11, y=41..44)
    c.hline(5, 10, 41, cw[3])
    c.rect(4, 42, 11, 43, wh[5])
    c.hline(4, 9, 42, wh[6])
    c.hline(4, 11, 44, st[2])
    c.vline(7, 39, 42, st[4])
    c.vline(8, 39, 42, st[2])

    # Helical 6-tier stacked balloon column (drawn bottom-to-top / back-to-front for natural overlap!)
    # Each tier has left/right outer balloons slightly behind and a plump center-front balloon
    tiers = [
        # (y_center, left_theme, right_theme, front_x, front_theme)
        (38, "crimson", "white", 8, "gold"),
        (33, "white", "gold", 7, "crimson"),
        (28, "gold", "crimson", 8, "white"),
        (23, "crimson", "white", 7, "gold"),
        (18, "white", "gold", 8, "crimson"),
        (13, "gold", "crimson", 7, "white"),
    ]
    for ty, t_left, t_right, fx, t_front in tiers:
        draw_balloon(c, 5, ty, 3, 3, t_left)
        draw_balloon(c, 10, ty, 3, 3, t_right)
        draw_balloon(c, fx, ty + 1, 3, 3, t_front)

    # Festive grand-opening crimson/gold ribbon streamers curling at mid-top
    c.set(3, 15, yl[4]); c.set(2, 16, yl[5]); c.set(3, 17, yl[3])
    c.set(12, 15, rd[3]); c.set(13, 16, rd[4]); c.set(12, 17, mp[2])

    # Crowning jumbo metallic gold foil star / grand topper balloon at top (y=2..10)
    draw_balloon(c, 7, 6, 4, 4, "gold")
    # Foil star / crown tips & celebratory ribbon bow under topper
    c.set(7, 1, yl[3])
    c.set(7, 2, yl[5])
    c.set(3, 5, yl[4])
    c.set(12, 5, yl[3])
    c.set(6, 4, wh[6])
    c.set(5, 5, wh[6])
    # Bright crimson satin bow knot right under topper balloon (y=10..11)
    c.set(5, 10, rd[4]); c.set(6, 10, rd[3]); c.set(7, 10, yl[5]); c.set(8, 10, rd[3]); c.set(9, 10, rd[2])
    c.set(5, 11, mp[2]); c.set(9, 11, mp[1])

    return c.img


# ---------------------------------------------------------------------------
# Batch registry & 4x QA Preview Sheet generator
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c07-sale-banner-stand", 1, 3, "C", gen_sale_banner_stand),
    ("mo2k-c07-stock-cart-boxes", 2, 2, "C", gen_stock_cart_boxes),
    ("mo2k-c07-step-ladder-stock", 1, 3, "C", gen_step_ladder_stock),
    ("mo2k-c07-price-sign-floor", 1, 2, "C", gen_price_sign_floor),
    ("mo2k-c07-locker-bag-mart", 2, 3, "A", gen_locker_bag_mart),
    ("mo2k-c07-atm-cvs-compact", 1, 3, "A", gen_atm_cvs_compact),
    ("mo2k-c07-umbrella-bagger", 1, 2, "A", gen_umbrella_bagger),
    ("mo2k-c07-sanitizer-stand", 1, 2, "C", gen_sanitizer_stand),
    ("mo2k-c07-store-mirror-sec", 1, 1, "C", gen_store_mirror_sec),
    ("mo2k-c07-promo-balloon-arch", 1, 3, "C", gen_promo_balloon_arch),
]


def verify_piece_strict(name: str, img: Image.Image, w_tiles: int, h_tiles: int) -> None:
    assert img.size == (w_tiles * 16, h_tiles * 16), f"{name}: bad size {img.size}"
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette {(r,g,b)} at ({x},{y})"
                opaque += 1
    assert opaque > 0, f"{name}: empty sprite"


def render_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols, rows = 5, 2
    card_w, card_h = 220, 250
    pad = 16
    header_h = 36
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg = (28, 26, 44, 255)
    card_bg = (42, 38, 64, 255)
    card_border = (84, 76, 104, 255)
    chk_a = (48, 46, 70, 255)
    chk_b = (56, 54, 80, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 11),
        "Modern Objects 2000 - c07_b10 (Stockroom / Logistics / Promo Banners 10) | 4x QA Sheet | fable-city.json",
        fill=(230, 226, 208, 255),
        font=font,
    )

    for idx, (item_id, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * (card_w + pad)
        cy0 = header_h + pad + row * (card_h + pad)
        cx1 = cx0 + card_w - 1
        cy1 = cy0 + card_h - 1

        draw.rectangle([cx0, cy0, cx1, cy1], fill=card_bg, outline=card_border)

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ux = cx0 + (card_w - up.width) // 2
        uy = cy0 + (card_h - 28 - up.height) // 2

        # Checkerboard behind 4x sprite (16px = 4px grid)
        pad_c = 12
        gx0, gy0 = ux - pad_c, uy - pad_c
        gx1, gy1 = ux + up.width + pad_c, uy + up.height + pad_c
        step = 16
        for gy in range(gy0, gy1, step):
            for gx in range(gx0, gx1, step):
                cc = chk_a if ((gx - gx0) // step + (gy - gy0) // step) % 2 == 0 else chk_b
                draw.rectangle([gx, gy, min(gx + step - 1, gx1 - 1), min(gy + step - 1, gy1 - 1)], fill=cc)

        sheet.alpha_composite(up, (ux, uy))

        short_id = item_id.replace("mo2k-c07-", "")
        label = f"{short_id} [{wt}x{ht} Cls {fcls}]"
        draw.text((cx0 + 10, cy1 - 20), label, fill=(236, 208, 96, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        img = fn()
        verify_piece_strict(item_id, img, wt, ht)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, wt, ht, fcls, img))
    render_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
