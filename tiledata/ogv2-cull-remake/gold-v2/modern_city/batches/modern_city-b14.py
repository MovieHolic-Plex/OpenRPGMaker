#!/usr/bin/env python3
"""Bespoke object-gen-v2 generator for micro-batch modern_city-b14 (10 items, 32x32).

All colors strictly come from harness/object-gen-v2/palettes/hunter-gate.json.
Zero generic box templates; each sprite has bespoke 3/4 top-down pixel geometry,
material-specific outlines, upper-left lighting, and grounded contact shadows.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b14_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int = 32, h: int = 32) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


def _draw_ring_arc(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    deg_start: int,
    deg_end: int,
    lit_col: tuple[int, int, int, int],
    mid_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    rim_dy: int,
) -> None:
    pts: list[tuple[int, int]] = []
    for deg in range(deg_start, deg_end + 1, 2):
        rad = math.radians(deg)
        px = round(cx + rx * math.cos(rad))
        py = round(cy + ry * math.sin(rad))
        if not pts or pts[-1] != (px, py):
            pts.append((px, py))
    for px, py in pts:
        c.set(px, py + rim_dy, rim_col)
    for px, py in pts:
        c.set(px, py, lit_col if px <= cx + 2 else mid_col)


# ---------------------------------------------------------------------------
# 1. mc-in-r10-dept-rack-pastel — 원형 행거(파스텔)
# ---------------------------------------------------------------------------
def draw_dept_rack_pastel() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    white = R["white"]
    cool = R["coolwhite"]
    pink = R["pink"]
    teal = R["teal"]
    navy = R["navy"]
    cream = R["cream"]

    # Grounded elliptical contact shadow
    c.ellipse_fill(16.0, 29.4, 8.6, 1.9, asphalt[0])
    c.hline(9, 23, 30, ink[0])

    # Weighted circular chrome pedestal base (3/4 ellipse)
    c.ellipse_fill(15.5, 28.4, 7.2, 2.1, steel[1])
    c.ellipse_fill(15.5, 27.9, 6.6, 1.6, steel[4])
    c.ellipse_fill(15.0, 27.6, 4.8, 1.1, steel[5])
    c.hline(11, 17, 27, steel[6])
    for cx in (9, 15, 22):
        c.set(cx, 30, steel[0])
        c.set(cx, 29, steel[2])

    # Lower central chrome column
    c.vline(14, 23, 28, steel[2])
    c.vline(15, 23, 28, steel[6])
    c.vline(16, 23, 28, steel[4])
    c.vline(17, 23, 28, steel[1])

    # Back-row pastel garments hanging BELOW the back arc of the circular ring (y=6..12)
    c.fill(7, 6, 11, 11, navy[3])
    c.hline(8, 10, 6, cool[4])
    c.fill(12, 6, 18, 10, pink[3])
    c.hline(13, 17, 6, pink[4])
    c.fill(19, 6, 24, 11, teal[3])
    c.hline(20, 23, 6, teal[4])

    # Clean 3/4 elliptical chrome ring (back half: 180..360 deg) + radial crossbars
    c.line(8, 7, 23, 8, steel[3])
    c.line(15, 5, 16, 10, steel[3])
    _draw_ring_arc(c, 15.5, 7.5, 9.2, 2.8, 180, 360, steel[6], steel[4], steel[1], -1)

    # Center hub + upper pole + boutique promo sign card ("PASTEL / NEW")
    c.fill(15, 4, 16, 8, steel[5])
    c.fill(13, 1, 18, 4, steel[2])
    c.fill(14, 2, 17, 3, white[6])
    c.set(15, 2, pink[4])
    c.set(16, 2, teal[4])

    # Far-left side-draped cream/blush dress wrapping left curve
    for y in range(8, 21):
        w_off = 1 if y > 14 else 0
        c.hline(5 - w_off, 7, y, cream[5] if y < 13 else cream[4])
        c.set(4 - w_off, y, cream[1])
    c.vline(5, 8, 18, white[6])
    c.hline(4, 6, 21, cream[1])

    # Far-right side-draped pastel mint dress wrapping right curve
    for y in range(8, 21):
        w_off = 1 if y > 14 else 0
        c.hline(24, 26 + w_off, y, teal[3] if y < 14 else teal[2])
        c.set(27 + w_off, y, teal[0])
    c.vline(25, 8, 17, teal[4])
    c.hline(25, 27, 21, teal[0])

    # Clean front arc of chrome ring (0..180 deg)
    _draw_ring_arc(c, 15.5, 7.5, 9.2, 2.8, 0, 180, white[6], steel[5], steel[2], 1)

    # Front-Left Dress: Pastel Pink pleated one-piece (x=5..12, y=9..24)
    c.set(9, 8, white[6])  # chrome hanger hook over front rail
    c.set(9, 9, steel[5])
    c.fill(6, 10, 11, 14, pink[4])
    c.vline(6, 10, 14, pink[5])
    c.vline(5, 10, 14, pink[1])
    c.vline(12, 10, 14, pink[2])
    c.hline(7, 10, 10, white[6])  # lace collar
    c.hline(6, 11, 14, pink[2])   # waist ribbon
    c.set(8, 14, pink[5])
    for y in range(15, 24):
        spread = 1 if y >= 18 else 0
        x0, x1 = 5 - spread, 11
        c.hline(x0, x1, y, pink[4])
        c.set(x0, y, pink[1])
        c.set(x0 + 1, y, pink[5])
        c.set(8, y, pink[3])
        c.set(10, y, pink[5] if y < 21 else pink[4])
        c.set(x1, y, pink[2])
    c.hline(4, 11, 24, pink[1])

    # Front-Right Dress: Pastel Lavender A-line one-piece (x=19..26, y=9..24)
    c.set(22, 8, white[6])  # chrome hanger hook over front rail
    c.set(22, 9, steel[4])
    c.fill(19, 10, 24, 14, navy[5])
    c.vline(19, 10, 14, cool[4])
    c.vline(25, 10, 14, navy[1])
    c.hline(20, 23, 10, cool[5])  # collar
    c.hline(19, 24, 14, navy[3])  # waist sash
    for y in range(15, 24):
        spread = 1 if y >= 18 else 0
        x0, x1 = 19, 25 + spread
        c.hline(x0, x1, y, navy[5])
        c.set(x0, y, navy[2])
        c.set(x0 + 1, y, cool[4])
        c.set(22, y, navy[4])
        c.set(24, y, navy[3])
        c.set(x1, y, navy[1])
    c.hline(19, 26, 24, navy[1])

    # Front-Center Dress (closest in 3/4 depth): Pastel Mint one-piece (x=11..19, y=10..25)
    c.set(15, 9, white[6])  # front center hanger hook
    c.set(15, 10, steel[5])
    c.fill(12, 11, 18, 15, teal[4])
    c.vline(12, 11, 15, teal[5])
    c.vline(11, 12, 15, teal[1])
    c.vline(19, 12, 15, teal[1])
    c.hline(13, 17, 11, white[6])
    c.set(14, 12, white[5])
    c.set(16, 12, white[5])
    c.set(15, 13, white[6])
    c.hline(12, 18, 15, teal[2])
    for y in range(16, 25):
        spread = 1 if y >= 19 else 0
        x0, x1 = 11 - spread, 19 + spread
        c.hline(x0, x1, y, teal[4])
        c.set(x0, y, teal[1])
        c.set(x0 + 1, y, teal[5])
        c.set(13, y, teal[5] if y < 22 else teal[4])
        c.set(15, y, teal[3])
        c.set(17, y, teal[5] if y < 21 else teal[4])
        c.set(x1 - 1, y, teal[2])
        c.set(x1, y, teal[0])
    for x in range(11, 20):
        c.set(x, 25, white[5] if x % 2 == 0 else teal[1])

    c.save("mc-in-r10-dept-rack-pastel")


# ---------------------------------------------------------------------------
# 2. mc-in-r10-dept-rack-warm — 원형 행거(빨강·주황)
# ---------------------------------------------------------------------------
def draw_dept_rack_warm() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    orange = R["orange"]
    maple = R["maple"]
    cream = R["cream"]

    # Grounded circular shadow
    c.ellipse_fill(16.0, 29.4, 8.8, 1.9, asphalt[0])
    c.hline(9, 23, 30, ink[0])

    # Round stepped walnut & brass boutique disc base
    c.ellipse_fill(15.5, 28.4, 7.5, 2.2, cha[0])
    c.ellipse_fill(15.5, 27.9, 7.0, 1.8, cha[3])
    c.ellipse_fill(15.5, 27.5, 5.6, 1.3, cha[5])
    c.hline(11, 17, 27, cha[7])
    c.hline(12, 19, 29, orange[4])

    # Central dark-wood & brass column
    c.vline(14, 22, 27, cha[2])
    c.vline(15, 22, 27, orange[5])
    c.vline(16, 22, 27, cha[5])
    c.vline(17, 22, 27, cha[1])

    # Back-row warm coats tucked cleanly under the back brass ring (y=6..11)
    c.fill(7, 6, 11, 11, aka[4])
    c.hline(8, 10, 6, aka[6])
    c.fill(12, 6, 18, 10, maple[3])
    c.hline(13, 17, 6, orange[3])
    c.fill(19, 6, 24, 11, red[2])
    c.hline(20, 23, 6, red[3])

    # Clean 3/4 elliptical antique-brass circular rail (back arc + radial spokes)
    c.line(7, 7, 24, 8, cha[5])
    c.line(15, 5, 16, 10, cha[5])
    _draw_ring_arc(c, 15.5, 7.5, 9.6, 2.8, 180, 360, orange[5], cha[6], cha[1], -1)

    # Turned brass finial knob at top center
    c.fill(15, 2, 16, 7, cha[5])
    c.fill(14, 2, 17, 3, orange[4])
    c.set(15, 2, orange[5])
    c.set(14, 1, cha[1])
    c.set(15, 1, cha[7])
    c.set(16, 1, orange[5])
    c.set(17, 1, cha[1])

    # Far-left warm camel knit coat wrapping left side (x=3..7, y=8..21)
    for y in range(8, 21):
        c.hline(4, 7, y, aka[6] if y < 14 else aka[5])
        c.set(3, y, cha[1])
        c.set(4, y, aka[7])
    c.hline(3, 6, 21, cha[1])

    # Far-right deep terracotta wool blazer wrapping right side (x=23..28, y=8..22)
    for y in range(8, 23):
        x1 = 28 if y <= 16 else 29
        c.hline(23, x1 - 1, y, maple[4] if y < 14 else maple[3])
        c.set(x1, y, maple[0])
        c.set(24, y, maple[5])
    c.vline(23, 10, 15, aka[7])   # draped warm cream scarf
    c.vline(24, 10, 14, cream[5])
    c.hline(23, 28, 23, maple[0])

    # Clean front arc of brass circular rail (0..180 deg)
    _draw_ring_arc(c, 15.5, 7.5, 9.6, 2.8, 0, 180, cha[7], orange[5], cha[1], 1)

    # Front-Left Garment: Crimson belted trench coat (longer silhouette, x=5..14, y=9..25)
    c.set(10, 9, cha[7])  # brass hanger hook
    c.set(10, 10, orange[5])
    c.fill(6, 11, 13, 15, red[3])
    c.vline(5, 11, 24, red[0])
    c.vline(6, 11, 24, red[4])
    c.vline(7, 11, 15, red[5])
    c.set(8, 11, red[4])
    c.set(9, 11, aka[7])  # warm knit inner collar
    c.set(10, 11, red[2])
    c.hline(6, 13, 16, red[1])  # belt
    c.set(9, 16, orange[5])     # gold buckle
    c.set(10, 16, cha[7])
    for y in range(17, 25):
        x0 = 5 if y < 21 else 4
        c.hline(x0 + 1, 13, y, red[3])
        c.set(x0, y, red[0])
        c.set(x0 + 1, y, red[4])
        c.set(9, y, red[2])
        c.set(12, y, red[2])
        c.set(13, y, red[1])
    c.hline(5, 13, 25, red[0])

    # Front-Center-Right Garment: Cropped Burnt-Orange Cardigan Jacket (x=14..23, y=10..23)
    c.set(18, 9, cha[7])  # brass hanger hook
    c.set(18, 10, orange[5])
    for y in range(11, 23):
        x0 = 14
        x1 = 23 if y > 14 else 22
        c.hline(x0, x1, y, orange[4])
        c.set(x0, y, red[1])
        c.set(x0 + 1, y, orange[5])
        c.set(x0 + 2, y, orange[5] if y < 17 else orange[4])
        c.set(18, y, orange[2])
        if y in (13, 16, 19):
            c.set(18, y, cha[0])  # dark toggle buttons
        c.set(21, y, orange[3])
        c.set(x1, y, orange[0])
    c.hline(16, 20, 11, aka[7])
    c.hline(15, 22, 22, orange[2])
    c.hline(14, 23, 23, orange[0])

    c.save("mc-in-r10-dept-rack-warm")


# ---------------------------------------------------------------------------
# 3. mc-in-r10-dept-tie-case — 넥타이·커프스 쇼케이스
# ---------------------------------------------------------------------------
def draw_dept_tie_case() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    glass = R["glass"]
    white = R["white"]
    red = R["red"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    orange = R["orange"]
    pink = R["pink"]
    maple = R["maple"]

    # Grounded shadow with open gap between corner bracket legs
    c.fill(3, 29, 29, 30, asphalt[0])
    c.hline(4, 28, 30, ink[0])

    # Corner legs
    c.fill(3, 27, 6, 29, cha[0])
    c.fill(4, 27, 5, 28, cha[3])
    c.fill(25, 27, 28, 29, cha[0])
    c.fill(26, 27, 27, 28, cha[2])
    c.hline(7, 24, 28, ink[0])

    # Main mahogany/walnut frame outline (y=5..27)
    c.fill(2, 5, 29, 27, cha[0])

    # 3/4 Glass Top Plane (y=5..16, 12px deep!)
    c.hline(3, 28, 5, cha[5])
    c.vline(3, 6, 15, cha[5])
    c.vline(28, 6, 15, cha[3])
    c.hline(3, 28, 15, cha[4])
    c.hline(3, 28, 16, cha[7])  # crisp 1px front bevel highlight

    # Interior of glass top (x=4..27, y=6..14)
    c.fill(4, 6, 27, 14, cha[1])

    # Left-center 4x2 wooden cubby grid for rolled silk neckties (x=4..20, y=6..14)
    for gx in (4, 8, 12, 16, 20):
        c.vline(gx, 6, 14, cha[3])
    for gy in (6, 10, 14):
        c.hline(4, 20, gy, cha[3])
    # Subtle glass top inner rim gleam along top/left edges of glass sheet
    c.hline(4, 27, 6, glass[4])
    c.vline(4, 6, 14, glass[4])

    # 8 Rolled Silk Neckties inside the 3x3 cubbies (unobstructed spiral silk coils!)
    tie_palettes = [
        (5, 7, [red[2], red[4], red[5]]),
        (9, 7, [blue[2], blue[4], blue[5]]),
        (13, 7, [teal[2], teal[4], teal[5]]),
        (17, 7, [orange[2], orange[4], orange[5]]),
        (5, 11, [navy[2], navy[4], white[5]]),
        (9, 11, [maple[2], maple[4], aka[6]]),
        (13, 11, [pink[2], pink[4], pink[5]]),
        (17, 11, [glass[3], glass[5], white[6]]),
    ]
    for tx, ty, cols in tie_palettes:
        c.fill(tx, ty, tx + 2, ty + 2, cols[0])
        c.set(tx, ty, cols[1])
        c.set(tx + 1, ty, cols[2])
        c.set(tx, ty + 1, cols[2])
        c.set(tx + 1, ty + 1, cols[1])
        c.set(tx + 2, ty + 1, cols[1])

    # Right section (x=21..27, y=7..14): Midnight velvet cufflink pad
    c.fill(21, 7, 27, 13, navy[0])
    c.hline(21, 27, 7, navy[1])
    # 3 pairs of gleaming cufflinks
    c.set(22, 8, orange[5])
    c.set(24, 8, orange[5])
    c.set(22, 9, cha[5])
    c.set(24, 9, cha[5])
    c.set(23, 10, white[6])
    c.set(25, 10, white[6])
    c.set(22, 12, teal[5])
    c.set(24, 12, teal[5])

    # Delicate corner glass specular glints (placed on divider margins so ties stay 100% crisp)
    c.set(4, 6, glass[6])
    c.set(5, 6, glass[6])
    c.set(4, 7, glass[6])
    c.line(20, 7, 21, 8, glass[6])
    c.line(25, 13, 27, 11, glass[5])

    # Boutique collar & silk tie display stand perched on back-right corner (x=23..27, y=1..6)
    c.vline(25, 4, 6, orange[5])
    c.hline(24, 26, 6, orange[4])
    c.fill(24, 2, 26, 4, white[5])
    c.set(24, 1, cha[1])
    c.set(25, 1, white[6])
    c.set(26, 1, cha[1])
    c.vline(25, 2, 4, red[4])
    c.set(25, 2, red[5])

    # Front Face: Upper Glass Vitrine (y=17..21) + Lower Walnut Cabinet (y=22..27)
    c.hline(3, 28, 17, cha[2])
    c.vline(3, 18, 21, cha[4])
    c.vline(28, 18, 21, cha[2])
    c.fill(4, 18, 27, 21, glass[1])
    c.hline(4, 27, 18, glass[0])
    for hx, hcol in ((6, red[4]), (10, blue[4]), (14, teal[4]), (18, orange[4])):
        c.vline(hx, 19, 20, hcol)
        c.set(hx + 1, 19, hcol)
    c.hline(21, 26, 20, cha[5])
    c.line(7, 21, 9, 19, glass[5])
    c.line(23, 21, 25, 19, glass[5])

    # Waist molding & lower panelled walnut cabinet (y=22..27)
    c.hline(3, 28, 22, cha[5])
    c.fill(3, 23, 28, 26, cha[3])
    c.vline(3, 23, 26, cha[4])
    c.fill(5, 24, 14, 25, cha[2])
    c.hline(5, 14, 24, cha[1])
    c.set(9, 25, orange[5])
    c.set(10, 25, cha[7])

    c.fill(17, 24, 26, 25, cha[2])
    c.hline(17, 26, 24, cha[1])
    c.set(21, 25, orange[5])
    c.set(22, 25, cha[7])

    c.save("mc-in-r10-dept-tie-case")


# ---------------------------------------------------------------------------
# 4. mc-in-r10-dept-watch-case — 시계 쇼케이스
# ---------------------------------------------------------------------------
def draw_dept_watch_case() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    cha = R["cha"]
    orange = R["orange"]
    cream = R["cream"]
    white = R["white"]
    glass = R["glass"]
    steel = R["steel"]
    blue = R["blue"]
    teal = R["teal"]
    navy = R["navy"]
    darkwood = R["darkwood"]

    # Grounded shadow
    c.fill(4, 29, 28, 30, asphalt[0])
    c.hline(5, 27, 30, ink[0])

    # Flared brass-trimmed plinth feet at base (y=28..29)
    c.fill(4, 28, 7, 29, kuro[0])
    c.hline(4, 6, 28, orange[4])
    c.fill(24, 28, 27, 29, kuro[0])
    c.hline(25, 27, 28, cha[5])
    c.hline(8, 23, 28, kuro[0])

    # Narrower black-lacquer pedestal waist (x=4..27, y=21..27) under wider vitrine (x=3..28)
    c.fill(4, 21, 27, 27, kuro[0])
    c.hline(4, 27, 21, orange[4])
    c.hline(5, 16, 21, orange[5])
    c.fill(5, 22, 26, 26, kuro[1])
    c.vline(6, 22, 26, kuro[3])  # glossy black lacquer highlight
    c.vline(7, 22, 26, kuro[2])
    c.hline(9, 22, 23, cha[5])
    c.hline(9, 22, 26, cha[4])
    c.vline(9, 23, 26, cha[5])
    c.vline(22, 23, 26, cha[3])
    c.set(15, 24, orange[5])
    c.set(16, 24, cha[7])
    c.set(15, 25, orange[3])

    # Upper Vitrine Box (x=3..28, y=5..20) with chamfered top corners
    c.fill(3, 6, 28, 20, cha[1])
    c.hline(4, 27, 5, cha[1])

    # Brass top frame (3/4 top plane y=5..16, 12px deep!)
    c.hline(4, 27, 5, orange[5])
    c.vline(3, 6, 15, orange[5])
    c.vline(28, 6, 15, orange[3])
    for bx, by in ((4, 6), (27, 6), (4, 15), (27, 15)):
        c.set(bx, by, cha[7])
    c.hline(4, 27, 15, orange[4])
    c.hline(3, 28, 16, cha[7])
    c.hline(16, 27, 16, orange[5])

    # Deep black velvet watch tray inside glass top (x=5..26, y=6..14)
    c.fill(5, 6, 26, 14, kuro[0])
    c.hline(5, 26, 6, glass[2])
    c.vline(5, 6, 14, glass[2])

    # 4 Plush Ivory Cushions + High-Contrast Watch Straps & Gleaming Dials!
    watches = [
        # (x0, strap_col, case_col, dial_col)
        (6, cha[2], orange[5], white[6]),       # dark brown alligator strap + gold dress watch
        (11, navy[1], steel[6], blue[5]),       # midnight strap + steel blue chronograph
        (17, darkwood[1], orange[4], white[6]), # black leather strap + rose-gold dial
        (22, orange[3], cha[7], teal[5]),       # gold bracelet + emerald dial
    ]
    for wx, strap, case_c, dial_c in watches:
        # 4x5 ivory velvet pillow (high contrast against dark strap & black tray)
        c.fill(wx, 8, wx + 3, 12, cream[4])
        c.hline(wx, wx + 3, 8, cream[6])
        c.vline(wx, 8, 11, cream[5])
        c.hline(wx, wx + 3, 13, kuro[1])
        # Slim centered watch band wrapping vertically around pillow (x = wx+1..wx+2)
        c.vline(wx + 1, 7, 12, strap)
        c.vline(wx + 2, 7, 12, strap)
        # Crisp gleaming 2x2 watch bezel + bright dial face
        c.set(wx + 1, 9, white[6])
        c.set(wx + 2, 9, case_c)
        c.set(wx + 1, 10, case_c)
        c.set(wx + 2, 10, dial_c)

    # Glass specular highlights kept on the velvet margins so all 4 watches stay razor-sharp
    c.line(5, 8, 7, 6, glass[6])
    c.line(15, 7, 16, 8, glass[5])
    c.line(24, 14, 26, 12, glass[5])

    # Standing luxury brand crest plaque on back-center rim (x=13..18, y=1..5)
    c.fill(13, 2, 18, 4, orange[4])
    c.fill(14, 2, 17, 3, kuro[0])
    c.hline(13, 18, 1, cha[1])
    c.hline(14, 17, 1, orange[5])
    c.set(15, 2, orange[5])
    c.set(16, 2, cha[7])

    # Front glass window strip (y=17..20)
    c.vline(3, 17, 20, orange[4])
    c.vline(4, 17, 20, cha[2])
    c.vline(27, 17, 20, cha[2])
    c.vline(28, 17, 20, orange[3])
    c.fill(5, 17, 26, 20, glass[1])
    c.hline(5, 26, 17, glass[0])
    for wx in (6, 11, 17, 22):
        c.hline(wx, wx + 3, 19, cream[4])
        c.set(wx + 1, 18, orange[5])
        c.set(wx + 2, 18, white[6])
    c.line(9, 20, 10, 19, glass[6])
    c.line(20, 20, 21, 19, glass[5])

    c.save("mc-in-r10-dept-watch-case")


# ---------------------------------------------------------------------------
# 5. mc-in-r10-home-dining-set — 차려진 식탁(2×2)
# ---------------------------------------------------------------------------
def draw_home_dining_set() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    white = R["white"]
    cool = R["coolwhite"]
    blue = R["blue"]
    orange = R["orange"]
    green = R["green"]
    red = R["red"]
    maple = R["maple"]
    teal = R["teal"]
    darkwood = R["darkwood"]
    kuro = R["kuro"]

    # Grounded floor shadow beneath table & 4 tucked chairs
    c.fill(2, 26, 29, 29, asphalt[0])
    c.hline(5, 26, 30, ink[0])

    # Back 2 wooden dining chair backrests peeking above north edge (y=2..6)
    for cx in (7, 19):
        c.fill(cx, 2, cx + 5, 5, cha[1])
        c.hline(cx + 1, cx + 4, 2, cha[6])
        c.hline(cx + 1, cx + 4, 3, cha[4])
        c.vline(cx + 1, 2, 5, cha[5])
        c.vline(cx + 4, 2, 5, cha[3])
        c.hline(cx + 2, cx + 3, 4, asphalt[1])

    # Left tucked dining chair (x=1..4, y=9..27)
    c.fill(1, 9, 2, 26, cha[1])
    c.vline(1, 10, 25, cha[5])
    c.set(1, 9, cha[6])
    c.fill(2, 15, 4, 18, teal[3])
    c.hline(2, 4, 15, teal[4])
    c.hline(2, 4, 19, cha[3])
    c.vline(3, 20, 25, cha[2])

    # Right tucked dining chair (x=27..30, y=9..27)
    c.fill(29, 9, 30, 26, cha[0])
    c.vline(29, 10, 25, cha[4])
    c.set(29, 9, cha[5])
    c.fill(27, 15, 29, 18, teal[2])
    c.hline(27, 28, 15, teal[4])
    c.hline(27, 29, 19, cha[2])
    c.vline(28, 20, 25, cha[1])

    # Back table legs (darker & shorter for 3/4 depth)
    c.fill(8, 21, 9, 26, cha[1])
    c.fill(22, 21, 23, 26, cha[1])

    # Front table legs (y=21..29)
    c.fill(5, 21, 7, 29, cha[0])
    c.vline(5, 21, 28, cha[5])
    c.vline(6, 21, 28, cha[3])
    c.fill(24, 21, 26, 29, cha[0])
    c.vline(24, 21, 28, cha[4])
    c.vline(25, 21, 28, cha[2])

    # Warm Oak 3/4 Tabletop (x=4..27, y=5..20 -> 14px top plane + front bevel + apron)
    c.fill(4, 6, 27, 20, cha[1])
    c.hline(5, 26, 5, cha[1])
    c.fill(5, 6, 26, 18, cha[5])
    c.hline(5, 25, 6, cha[6])
    c.vline(5, 6, 17, cha[6])
    for gy in (8, 11, 14, 17):
        c.hline(6, 25, gy, cha[6] if gy < 12 else cha[4])
    c.hline(5, 26, 19, cha[7])  # crisp 1px front bevel
    c.hline(5, 26, 20, cha[3])  # front table apron
    c.hline(5, 26, 21, cha[1])

    # --- Family Meal on Tabletop ---
    # 1) Center Main Platter: Whole grilled fish dish (가운데 구이 접시, x=11..19, y=10..14)
    c.fill(11, 10, 19, 14, cool[1])
    c.fill(11, 10, 19, 13, white[5])
    c.hline(12, 18, 10, white[6])
    # Golden grilled fish with head, sear marks & tail fin
    c.hline(12, 17, 11, orange[4])
    c.hline(13, 16, 12, orange[3])
    c.set(12, 11, kuro[1])     # fish eye/head accent
    c.set(14, 11, orange[5])
    c.set(15, 11, cha[2])      # grill sear stripe
    c.set(18, 11, cha[3])      # tail fin upper
    c.set(18, 12, green[4])    # garnish leaf
    c.set(14, 12, aka[7])

    # 2) Four Rice Bowls (밥공기 넷: 4 corners)
    for rx, ry in ((6, 7), (19, 7), (6, 15), (19, 15)):
        c.fill(rx, ry, rx + 2, ry + 2, blue[2])
        c.hline(rx, rx + 2, ry, white[6])
        c.set(rx + 1, ry - 1 if ry == 15 else ry, white[6])
        c.set(rx + 1, ry + 1, white[5])

    # 3) Four Miso Soup Bowls (된장국: beside each rice bowl)
    for sx, sy in ((10, 7), (23, 7), (10, 15), (15, 15)):
        c.fill(sx, sy, sx + 2, sy + 2, maple[1])
        c.set(sx, sy, maple[3])
        c.set(sx + 1, sy, orange[4])
        c.set(sx + 2, sy, orange[3])
        c.set(sx + 1, sy + 1, green[4])

    # 4) Soy Sauce Dispenser Bottle (간장병: x=23..24, y=11..14)
    c.fill(23, 12, 24, 14, darkwood[0])
    c.set(23, 13, white[5])
    c.set(23, 11, red[4])
    c.set(24, 11, red[2])

    # Chopsticks at front places
    c.hline(7, 9, 18, aka[7])
    c.hline(20, 22, 18, aka[7])

    c.save("mc-in-r10-home-dining-set")


# ---------------------------------------------------------------------------
# 6. mc-in-r10-home-drying-rack — 실내 빨래 건조대
# ---------------------------------------------------------------------------
def draw_home_drying_rack() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    white = R["white"]
    cool = R["coolwhite"]
    blue = R["blue"]
    pink = R["pink"]
    teal = R["teal"]
    red = R["red"]
    orange = R["orange"]
    aka = R["aka"]

    # Grounded shadow bars under folding leg feet
    c.hline(5, 26, 29, asphalt[0])
    c.hline(6, 25, 30, ink[0])
    c.hline(7, 24, 26, asphalt[1])

    # Back X-frame chrome legs (darker chrome, landing at y=26 for 3/4 depth)
    c.line(9, 10, 23, 26, steel[2])
    c.line(22, 10, 8, 26, steel[2])
    c.hline(8, 23, 26, steel[3])

    # Back gull-wing & center horizontal frame bars (y=4..10)
    c.line(3, 4, 8, 6, steel[4])
    c.hline(8, 23, 6, steel[4])
    c.line(23, 6, 28, 4, steel[4])
    c.hline(8, 23, 8, steel[2])
    c.hline(8, 23, 10, steel[2])

    # --- Back-layer hanging laundry ---
    # Back-Center: Sky-blue T-shirt clipped to back rail (x=9..18, y=5..20)
    c.fill(11, 6, 16, 19, blue[4])
    c.vline(11, 6, 19, blue[5])
    # Distinct T-shirt sleeves sticking out left & right
    c.fill(9, 7, 10, 11, blue[5])
    c.vline(8, 8, 11, blue[1])
    c.hline(9, 10, 12, blue[1])
    c.fill(17, 7, 18, 11, blue[3])
    c.vline(19, 8, 11, blue[1])
    c.hline(17, 18, 12, blue[1])
    c.vline(10, 12, 19, blue[1])
    c.vline(17, 12, 19, blue[1])
    c.hline(11, 16, 20, blue[1])
    c.hline(13, 14, 6, blue[2])  # crew neck collar
    c.set(13, 7, white[5])
    c.vline(14, 10, 18, blue[3])
    # Orange clothespins holding T-shirt
    c.vline(11, 5, 6, orange[5])
    c.vline(16, 5, 6, orange[5])

    # Left Wing: White & mint-striped bath towel draped over angled left wing (x=2..8, y=5..21)
    for y in range(6, 21):
        c.hline(3, 7, y, white[5])
        c.set(2, y, cool[1])
        c.set(3, y, white[6])
        c.set(7, y, cool[3])
        c.set(8, y, cool[1])
    c.hline(3, 7, 18, teal[4])
    c.hline(3, 7, 19, teal[3])
    c.hline(3, 7, 21, cool[1])
    c.vline(4, 4, 5, red[4])
    c.vline(7, 5, 6, red[4])

    # Right Wing: Warm peach/cream towel draped over angled right wing (x=23..29, y=5..19)
    for y in range(6, 19):
        c.hline(24, 28, y, aka[6])
        c.set(23, y, aka[3])
        c.set(24, y, aka[7])
        c.set(28, y, aka[5])
        c.set(29, y, aka[2])
    c.hline(24, 28, 16, orange[4])
    c.hline(24, 28, 19, aka[2])
    c.vline(25, 5, 6, teal[5])
    c.vline(27, 4, 5, teal[5])

    # Front X-frame chrome legs (crossing crisply below clothes in y=19..29)
    c.line(8, 13, 24, 28, steel[4])
    c.line(8, 14, 24, 29, steel[1])
    c.line(23, 13, 7, 28, steel[5])
    c.line(23, 14, 7, 29, steel[1])
    c.hline(7, 24, 28, steel[5])
    c.hline(7, 24, 29, steel[1])
    c.fill(6, 28, 7, 29, blue[2])
    c.fill(24, 28, 25, 29, blue[2])

    # Front gull-wing & center chrome rail (y=9..12)
    c.line(2, 9, 8, 12, steel[6])
    c.line(2, 10, 8, 13, steel[2])
    c.line(2, 9, 3, 4, steel[5])
    c.hline(8, 23, 12, steel[6])
    c.hline(8, 23, 13, steel[2])
    c.line(23, 12, 29, 9, steel[6])
    c.line(23, 13, 29, 10, steel[2])
    c.line(29, 9, 28, 4, steel[5])

    # --- Front-layer hanging laundry (clipped to front rail y=12) ---
    # Front-Left: Pink hand towel (x=8..13, y=12..23)
    for y in range(13, 23):
        c.hline(9, 12, y, pink[4])
        c.set(8, y, pink[1])
        c.set(9, y, pink[5])
        c.set(11, y, pink[3])
        c.set(13, y, pink[1])
    c.hline(9, 12, 23, pink[1])
    c.vline(9, 11, 12, white[6])
    c.vline(12, 11, 12, white[6])

    # Front-Right: Pair of L-shaped crew socks with crisp dark contours so they pop against X-legs!
    # Sock 1 (x=15..18, y=13..19: white sock with red cuff, heel & toe)
    c.fill(15, 13, 18, 19, cool[0])  # crisp sock contour
    c.fill(16, 13, 17, 17, white[6])
    c.hline(16, 17, 13, red[4])      # red ribbed cuff
    c.set(17, 17, red[4])            # red heel
    c.set(15, 17, red[4])            # red toe pointing left
    c.set(16, 18, white[5])
    c.set(15, 18, red[3])
    c.set(18, 13, steel[1])          # trim upper-right corner for L-shape
    c.set(15, 14, blue[3])           # restore T-shirt pixel outside L-ankle
    c.set(15, 15, blue[3])
    c.set(15, 16, cool[0])
    c.vline(16, 11, 12, orange[5])   # clothespin

    # Sock 2 (x=19..22, y=13..19: white sock with teal cuff, heel & toe)
    c.fill(19, 13, 22, 19, cool[0])
    c.fill(20, 13, 21, 17, white[6])
    c.hline(20, 21, 13, teal[4])     # teal ribbed cuff
    c.set(21, 17, teal[4])           # teal heel
    c.set(19, 17, teal[4])           # teal toe pointing left
    c.set(20, 18, white[5])
    c.set(19, 18, teal[3])
    c.set(19, 13, steel[2])
    c.set(19, 14, steel[1])
    c.set(19, 15, steel[1])
    c.vline(21, 11, 12, red[4])      # clothespin

    c.save("mc-in-r10-home-drying-rack")


# ---------------------------------------------------------------------------
# 7. mc-in-r10-home-kotatsu — 코타츠(2×2)
# ---------------------------------------------------------------------------
def draw_home_kotatsu() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    maple = R["maple"]
    brick = R["brick"]
    cream = R["cream"]
    navy = R["navy"]
    orange = R["orange"]
    green = R["green"]
    midori = R["midori"]
    kuro = R["kuro"]
    white = R["white"]
    blue = R["blue"]

    # Tucked green zabuton floor cushion peeking behind north side (x=10..21, y=3..6)
    c.fill(10, 3, 21, 6, midori[1])
    c.fill(11, 3, 20, 5, midori[4])
    c.hline(12, 19, 3, midori[6])
    c.set(15, 4, midori[2])

    # Grounded organic shadow beneath billowing quilt hem
    c.ellipse_fill(15.5, 28.6, 13.2, 2.1, asphalt[0])
    c.hline(5, 26, 30, ink[0])

    # Smoothly flaring checkered kotatsu futon quilt (x=2..29, y=7..28)
    for y in range(7, 29):
        # Smooth organic bell-skirt flare from tabletop corners (x=6..25 at y=7) out to (x=2..29 at y=22..27)
        t = min(1.0, max(0.0, (y - 7) / 14.0))
        flare = round(4.0 * math.sin(t * math.pi * 0.5))
        x0 = 6 - flare
        x1 = 25 + flare
        if y >= 27:
            x0 += 1
            x1 -= 1

        for x in range(x0, x1 + 1):
            # Soft scalloped pooled blanket hem
            hem_y = 28 if ((x - 2) % 6 in (1, 2, 3, 4)) else 27
            if y > hem_y:
                continue
            if x == x0 or x == x1 or y == hem_y:
                c.set(x, y, maple[0] if x < 21 else navy[0])
                continue

            # Warm woven gingham/tartan check following radial drape from table center
            dx_rel = x - 15.5
            flare_factor = 1.0 + max(0, y - 14) * 0.035
            u = int((dx_rel / flare_factor) + 16.0)
            gx = (u // 3) % 2
            gy = ((y - 1) // 3) % 2

            # Soft 3D fabric fold valleys & upper-left directional lighting
            in_fold = (x in (9, 16, 22) and y >= 18)
            right_shade = (x >= 23) or (y >= 25)
            upper_lit = (x <= 14) and (y <= 20)

            if gx == 0 and gy == 0:
                # Warm ivory/oatmeal check square (aka/cream blend so it feels soft & woven, not stark!)
                col = brick[4] if in_fold else (aka[6] if right_shade else (aka[7] if upper_lit else cream[4]))
            elif gx == 1 and gy == 1:
                # Deep burgundy/plum check intersection
                col = maple[0] if (in_fold or right_shade) else maple[2]
            else:
                # Warm crimson-berry check square
                col = maple[1] if in_fold else (red[2] if right_shade else (red[4] if upper_lit else red[3]))
            c.set(x, y, col)

    # Soft quilt-crease shadow directly around wooden tabletop
    c.hline(6, 25, 17, maple[0])
    c.vline(26, 8, 16, maple[1])

    # 3/4 Rounded-Square Wooden Tabletop (네모 나무 상판, x=6..25, y=5..16 -> 12px deep!)
    c.fill(6, 6, 25, 16, cha[1])
    c.hline(7, 24, 5, cha[1])
    c.fill(7, 6, 24, 15, cha[5])
    c.hline(7, 23, 6, cha[6])
    c.vline(7, 6, 14, cha[6])
    c.hline(8, 19, 9, cha[6])
    c.hline(9, 23, 13, cha[4])
    c.hline(7, 24, 15, cha[7])  # crisp 1px front bevel highlight
    c.hline(7, 24, 16, cha[2])  # 1px wood thickness lip

    # --- Tabletop Props: Round Mikan Bowl (귤 그릇) & Slim TV Remote (리모컨) ---
    # Round ceramic bowl (x=9..14, y=8..12 with rounded corners!)
    c.hline(10, 14, 13, cha[2])  # bowl contact shadow
    c.fill(10, 8, 13, 12, cream[4])
    c.fill(9, 9, 14, 11, cream[4])
    c.hline(10, 13, 12, cream[5])
    c.set(9, 10, cream[6])
    # Plump orange mikan tangerines heaped in bowl
    c.set(10, 9, orange[5])
    c.set(11, 9, orange[4])
    c.set(12, 9, orange[5])
    c.set(13, 9, orange[3])
    c.set(10, 10, orange[4])
    c.set(11, 10, orange[5])
    c.set(12, 10, orange[3])
    c.set(13, 10, orange[4])
    c.set(11, 8, green[4])  # tiny green mikan leaf speck!

    # Sleek Slim TV Remote Control (리모컨, x=19..21, y=8..13 -> 3x6 px)
    c.vline(22, 9, 13, cha[3])  # subtle drop shadow on tabletop
    c.fill(19, 8, 21, 13, kuro[1])
    c.vline(19, 8, 12, kuro[3])
    c.set(20, 9, red[4])    # red power button
    c.set(20, 10, white[5])
    c.set(20, 11, blue[4])  # channel rocker
    c.set(20, 12, kuro[4])

    c.save("mc-in-r10-home-kotatsu")


# ---------------------------------------------------------------------------
# 8. mc-in-r10-home-laptop-desk — 노트북 책상
# ---------------------------------------------------------------------------
def draw_home_laptop_desk() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    floorwood = R["floorwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    steel = R["steel"]
    kuro = R["kuro"]
    glass = R["glass"]
    blue = R["blue"]
    white = R["white"]
    red = R["red"]
    orange = R["orange"]
    navy = R["navy"]
    darkwood = R["darkwood"]

    # Grounded floor shadow (asymmetric: open legroom left, drawer pedestal right)
    c.hline(3, 9, 29, asphalt[0])
    c.fill(18, 28, 29, 30, asphalt[0])
    c.hline(19, 28, 30, ink[0])
    c.hline(5, 18, 27, asphalt[1])

    # Recessed back-left wooden leg (3/4 depth offset at y=20..26)
    c.fill(6, 20, 7, 26, floorwood[0])
    c.vline(6, 20, 25, floorwood[1])

    # Front-left wooden leg (x=3..5, y=18..29)
    c.fill(3, 18, 5, 29, floorwood[0])
    c.vline(3, 18, 28, floorwood[4])
    c.vline(4, 18, 28, floorwood[2])

    # Left under-desk slim pencil drawer (x=6..18, y=18..20)
    c.fill(6, 18, 18, 20, floorwood[0])
    c.hline(6, 18, 18, floorwood[1])
    c.hline(6, 18, 19, floorwood[3])
    c.hline(11, 13, 19, steel[5])

    # Right 2-drawer wooden pedestal cabinet (x=19..28, y=18..29)
    c.fill(19, 18, 28, 28, floorwood[0])
    c.fill(19, 28, 20, 29, floorwood[0])
    c.fill(27, 28, 28, 29, floorwood[0])
    c.fill(20, 19, 27, 22, floorwood[3])
    c.hline(20, 27, 19, floorwood[2])
    c.vline(20, 19, 22, floorwood[4])
    c.hline(23, 24, 21, steel[5])
    c.fill(20, 24, 27, 27, floorwood[2])
    c.vline(20, 24, 27, floorwood[3])
    c.hline(23, 24, 25, steel[5])

    # 3/4 Warm Oak Wooden Desktop (x=2..29, y=7..17 -> 11px deep!)
    c.fill(2, 7, 29, 17, floorwood[0])
    c.fill(3, 8, 28, 15, cedar[5])
    c.hline(3, 28, 7, floorwood[1])
    c.hline(3, 27, 8, cedar[6])
    c.vline(3, 8, 15, cedar[6])
    c.hline(4, 10, 10, cha[7])  # warm pool of lamp light
    c.hline(4, 9, 11, cha[7])
    c.hline(15, 27, 11, cedar[4])
    c.hline(5, 27, 14, cedar[4])
    c.hline(3, 28, 16, cha[7])
    c.hline(3, 28, 17, floorwood[2])

    # --- Desktop Items: Desk Lamp (스탠드), Open Laptop (펼친 노트북), Mug (머그) ---
    # 1) Articulated Architect Desk Lamp on left (x=4..9, y=2..12)
    c.fill(4, 10, 7, 12, steel[2])
    c.hline(4, 6, 10, steel[5])
    c.vline(4, 6, 9, steel[4])
    c.set(4, 5, orange[5])  # brass pivot joint
    c.set(5, 4, steel[5])
    c.set(6, 3, steel[5])
    c.fill(6, 2, 9, 4, navy[2])
    c.hline(6, 8, 2, navy[4])
    c.set(6, 3, navy[5])
    c.hline(6, 9, 5, orange[5])
    c.set(7, 5, white[6])

    # 2) Open Laptop in center (Class B: slim 1px lid bezel + flat keyboard base, x=11..20, y=3..14)
    c.fill(11, 3, 20, 9, kuro[1])
    c.hline(11, 20, 3, steel[4])
    c.fill(12, 4, 19, 8, blue[3])
    c.fill(13, 4, 18, 7, glass[5])
    c.hline(13, 16, 5, white[6])
    c.hline(13, 17, 6, white[5])
    c.hline(12, 19, 8, navy[1])
    c.set(12, 4, glass[6])
    c.fill(11, 10, 20, 14, steel[5])
    c.hline(11, 20, 14, steel[2])
    c.vline(11, 10, 13, steel[6])
    c.fill(12, 10, 19, 12, kuro[2])
    for kx in range(12, 20, 2):
        c.set(kx, 10, kuro[4])
        c.set(kx + 1, 11, kuro[4])
    c.fill(14, 13, 17, 13, steel[4])

    # 3) Ceramic Coffee Mug & Wireless Mouse on right (x=21..27, y=9..13)
    c.fill(21, 12, 22, 13, white[5])
    c.set(21, 12, white[6])
    c.fill(24, 9, 26, 13, red[3])
    c.vline(24, 9, 12, red[4])
    c.hline(24, 26, 9, white[5])
    c.set(25, 9, darkwood[0])
    c.set(27, 10, red[4])
    c.set(27, 11, red[2])
    c.hline(24, 26, 13, red[1])

    c.save("mc-in-r10-home-laptop-desk")


# ---------------------------------------------------------------------------
# 9. mc-in-r10-home-low-shelf — 거실 낮은 장식장
# ---------------------------------------------------------------------------
def draw_home_low_shelf() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    asphalt = R["asphalt"]
    cha = R["cha"]
    darkwood = R["darkwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cool = R["coolwhite"]
    cream = R["cream"]
    blue = R["blue"]
    green = R["green"]
    foliage = R["foliage"]
    red = R["red"]
    orange = R["orange"]
    teal = R["teal"]
    pink = R["pink"]
    aka = R["aka"]
    navy = R["navy"]

    # Grounded contact shadow beneath short mid-century tapered legs
    c.fill(3, 29, 28, 30, asphalt[0])
    c.hline(4, 27, 30, ink[0])

    # Tapered wooden legs (y=27..29)
    c.vline(7, 27, 28, cha[1])
    c.vline(24, 27, 28, cha[1])
    c.fill(4, 27, 5, 29, cha[0])
    c.vline(4, 27, 28, cha[4])
    c.fill(26, 27, 27, 29, cha[0])
    c.vline(26, 27, 28, cha[3])

    # Low Sideboard Cabinet Body (x=2..29, y=10..27 — waist-high low credenza, NOT bookcase!)
    c.fill(2, 10, 29, 27, cha[0])

    # 3/4 Wooden Top Plane (y=10..17, 7px deep!)
    c.fill(3, 11, 28, 16, cha[5])
    c.hline(3, 27, 11, cha[6])
    c.vline(3, 11, 16, cha[6])
    c.hline(5, 26, 14, cha[4])
    c.hline(3, 28, 17, cha[7])
    c.hline(3, 28, 18, cha[2])

    # Single Low Front Bay (y=19..26): Open Manga Cubby (left/center) + Slatted Wood Door (right)
    c.vline(3, 19, 26, cha[4])
    c.vline(28, 19, 26, cha[2])
    c.hline(3, 28, 26, cha[3])

    # Left/Center Open Cubby (x=4..19, y=19..25): Row of colorful manga volumes (만화책 줄)
    c.fill(4, 19, 19, 25, darkwood[0])
    c.hline(4, 19, 19, darkwood[1])
    manga_spines = [
        (5, red[4], white[5]),
        (6, red[3], orange[5]),
        (7, white[5], blue[4]),
        (8, orange[4], white[6]),
        (9, blue[4], white[5]),
        (10, blue[3], orange[5]),
        (11, teal[4], white[6]),
        (12, pink[4], white[5]),
        (13, aka[6], red[3]),
        (14, green[4], white[5]),
        (15, white[5], red[4]),
    ]
    for mx, spine_c, tick_c in manga_spines:
        c.vline(mx, 20, 25, spine_c)
        c.set(mx, 21, tick_c)
        c.set(mx, 25, darkwood[2] if mx % 2 else spine_c)
    c.line(16, 20, 17, 25, orange[5])
    c.line(17, 20, 18, 25, orange[3])

    # Center divider post + Right slatted wood cabinet door (x=21..27, y=19..25)
    c.vline(20, 19, 25, cha[3])
    for dx in range(21, 28):
        c.vline(dx, 19, 25, cha[4] if dx % 2 == 1 else cha[2])
    c.set(22, 22, orange[5])

    # --- Props Standing ON TOP of the Low Shelf ---
    # 1) Compact Bookshelf Speaker on left (작은 스피커, x=5..9, y=6..14)
    c.hline(5, 10, 14, cha[3])
    c.fill(5, 6, 9, 13, kuro[0])
    c.hline(5, 9, 6, kuro[4])
    c.hline(5, 9, 7, kuro[5])
    c.fill(6, 8, 8, 12, kuro[1])
    c.set(7, 9, steel[5])
    c.fill(6, 11, 8, 12, steel[3])
    c.set(7, 11, steel[6])
    c.set(7, 12, kuro[2])

    # 2) Framed Family Photo in center (가족 사진 액자, x=13..19, y=5..13)
    c.hline(13, 20, 14, cha[3])
    c.set(20, 12, cha[1])
    c.fill(13, 5, 19, 13, cha[1])
    c.hline(13, 19, 5, aka[7])
    c.hline(13, 19, 13, cha[6])
    c.vline(13, 5, 13, aka[7])
    c.vline(19, 5, 13, cha[6])
    c.fill(14, 6, 18, 9, blue[5])
    c.fill(14, 10, 18, 12, green[4])
    c.set(15, 8, aka[7])
    c.vline(15, 9, 11, navy[3])
    c.set(16, 9, aka[7])
    c.vline(16, 10, 11, orange[4])
    c.set(17, 8, aka[7])
    c.vline(17, 9, 11, red[4])

    # 3) Crisp-contoured ceramic plant pot on right (x=22..26, y=6..13)
    c.hline(23, 27, 14, cha[3])
    c.fill(22, 9, 26, 13, cool[0])
    c.fill(23, 10, 25, 12, cream[5])
    c.hline(23, 25, 9, white[6])
    c.set(24, 8, foliage[3])
    c.set(23, 7, green[5])
    c.set(22, 8, green[4])
    c.set(25, 7, foliage[5])
    c.set(26, 8, foliage[4])
    c.set(24, 6, green[4])

    c.save("mc-in-r10-home-low-shelf")


# ---------------------------------------------------------------------------
# 10. mc-in-r10-home-ofuro — 욕조(2×2)
# ---------------------------------------------------------------------------
def draw_home_ofuro() -> None:
    c = Canvas(32, 32)
    tile = R["tile"]
    white = R["white"]
    cool = R["coolwhite"]
    steel = R["steel"]
    glass = R["glass"]
    teal = R["teal"]
    orange = R["orange"]

    # Grounded bathroom contact shadow beneath curved porcelain tub base
    c.fill(4, 29, 28, 30, tile[0])
    c.hline(3, 28, 29, tile[1])

    # Wall-mounted digital water-heater remote (급탕 리모컨, x=4..10, y=3..7, mounted just above back-left rim)
    c.fill(4, 3, 10, 7, cool[0])
    c.fill(5, 4, 9, 6, white[5])
    c.hline(5, 9, 3, white[6])
    c.fill(5, 4, 7, 5, teal[4])   # glowing LCD temperature screen
    c.set(6, 4, glass[6])
    c.set(8, 4, orange[5])        # warm auto-bath button
    c.set(9, 4, orange[4])
    c.set(8, 6, steel[3])
    c.set(9, 6, steel[3])

    # Deep Rounded White Bathtub Body (x=2..29, y=8..28)
    for y in range(9, 28):
        x0 = 3 if y in (9, 27) else 2
        x1 = 28 if y in (9, 27) else 29
        c.hline(x0, x1, y, cool[0])
    c.hline(4, 27, 8, cool[0])
    c.hline(4, 27, 28, tile[1])

    # 3/4 Molded White Tub Top Rim (y=9..18, 10px deep!)
    for y in range(9, 19):
        x0 = 4 if y in (9, 18) else 3
        x1 = 27 if y in (9, 18) else 28
        c.hline(x0, x1, y, white[5] if y < 14 else cool[4])
    c.hline(5, 22, 9, white[6])
    c.vline(3, 10, 17, white[6])

    # Inner Tub Basin & Hot Steaming Water (x=5..22, y=10..17)
    c.hline(6, 21, 10, cool[2])
    c.hline(5, 22, 11, cool[3])
    c.vline(5, 11, 16, cool[2])

    # Steaming cyan-aqua hot bathwater
    c.fill(6, 11, 22, 17, glass[4])
    c.hline(6, 21, 11, glass[3])
    c.fill(6, 12, 21, 16, glass[5])
    c.hline(7, 20, 13, teal[5])
    c.hline(8, 19, 15, glass[6])
    c.hline(9, 12, 12, white[6])
    c.hline(15, 18, 14, white[6])
    c.hline(10, 14, 16, glass[6])
    c.hline(6, 21, 17, cool[3])

    # Chrome bath spout/faucet on left inner rim (x=4..6, y=12..14)
    c.fill(4, 12, 6, 13, steel[5])
    c.set(4, 12, white[6])
    c.set(6, 13, steel[2])
    c.set(6, 14, white[6])

    # Sculpted Deep White Front Apron Skirt (y=18..28) — drawn before cover overhang so cover casts shadow
    c.hline(4, 22, 18, white[6])
    c.hline(4, 27, 19, cool[3])
    for y in range(20, 28):
        x0 = 4 if y == 27 else 3
        x1 = 27 if y == 27 else 28
        for x in range(x0, x1 + 1):
            if x == 3:
                col = white[6]
            elif x < 10:
                col = white[5]
            elif x < 21:
                col = white[4]
            elif x < 26:
                col = cool[3]
            else:
                col = cool[2]
            c.set(x, y, col)
    # Molded recessed apron panel line on front skirt
    c.hline(6, 24, 22, cool[3])
    c.hline(6, 24, 26, cool[2])
    c.vline(6, 22, 26, cool[3])
    c.vline(24, 22, 26, cool[2])

    # Rolled-up Slatted Bath Cover resting across right end of tub (끝에 말아 둔 덮개, x=22..28, y=7..19)
    c.hline(23, 27, 20, cool[2])  # subtle drop shadow from rolled cover onto front rim
    c.fill(22, 8, 28, 18, cool[0])
    c.hline(23, 27, 7, cool[0])
    c.hline(23, 27, 19, cool[0])
    # Cylindrical slatted roll body (y=8..15)
    for y in range(8, 16):
        c.set(23, y, cool[5])
        c.set(24, y, white[6])
        c.set(25, y, cool[4])
        c.set(26, y, cool[3])
        c.set(27, y, cool[2])
    for sy in (10, 13):
        c.hline(23, 27, sy, cool[3])
        c.set(24, sy, white[5])
    # Clear round spiral coil end-cap facing front (x=23..27, y=15..18)
    c.fill(23, 15, 27, 18, cool[4])
    c.hline(24, 26, 15, white[6])
    c.set(23, 16, white[5])
    c.set(24, 16, cool[1])
    c.set(25, 16, cool[1])
    c.set(26, 16, white[5])
    c.set(26, 17, cool[1])
    c.set(25, 17, white[6])  # center of spiral roll
    c.set(24, 17, cool[1])
    c.hline(24, 26, 18, cool[2])

    # Rising Steam Wisps above hot bathwater (김 오르는 물)
    steam_pixels = [
        (13, 8, cool[4]), (13, 7, white[5]), (12, 6, white[6]),
        (12, 5, white[5]), (13, 4, cool[4]), (13, 3, white[5]),
        (16, 9, cool[4]), (17, 8, white[5]), (17, 7, white[6]),
        (16, 6, white[6]), (16, 5, white[5]), (17, 4, white[6]),
        (17, 3, cool[4]), (16, 2, white[5]),
        (20, 8, cool[4]), (20, 7, white[5]), (19, 6, white[6]),
        (19, 5, cool[4]), (20, 4, white[5]),
    ]
    for sx, sy, scol in steam_pixels:
        c.set(sx, sy, scol)

    c.save("mc-in-r10-home-ofuro")


def main() -> None:
    draw_dept_rack_pastel()
    draw_dept_rack_warm()
    draw_dept_tie_case()
    draw_dept_watch_case()
    draw_home_dining_set()
    draw_home_drying_rack()
    draw_home_kotatsu()
    draw_home_laptop_desk()
    draw_home_low_shelf()
    draw_home_ofuro()
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
