#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b04
(야키토리(닭꼬치)·로바타야키·야키니쿠 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned standing tables, robata hearth, yakiniku booth & motsunabe table!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j13-yakitori-grill-lg (64x32, 4x2, Class B)
# Long rectangular Japanese yakitori charcoal grill glowing with orange binchotan
# embers, neatly lined skewered chicken negima and overhead steel smoke hood.
# ==============================================================================
def gen_yakitori_grill_lg() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    ib = P["ibushi"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    ch = P["cha"]
    cd = P["cedar"]
    cr = P["cream"]
    bk = P["brick"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 61, 30, pv[0], pv[1])

    # 2. Overhead Commercial Brushed-Steel Smoke Hood Canopy (x=3..60, y=1..10)
    # Two vertical duct risers peeking at top (x=14..20 and x=43..49, y=0..2)
    for dx in (14, 43):
        c.fill_rect(dx, 0, dx + 6, 2, st[0])
        c.fill_rect(dx + 1, 0, dx + 5, 2, st[3])
        c.vline(dx + 1, 0, 2, st[5])
        c.vline(dx + 5, 0, 2, st[2])

    # Deep 3/4 Top Plane of Exhaust Hood (y=2..6) + Front Fascia Skirt (y=7..9)
    _draw_top_plane(c, 3, 2, 60, 7, st[0], st[3], st[4], st[5], wh[6], st[2])
    c.fill_rect(3, 7, 60, 9, st[0])
    c.fill_rect(4, 7, 59, 8, st[4])
    c.hline(4, 58, 7, st[6])
    c.vline(4, 7, 8, cw[5])
    c.vline(59, 7, 8, st[2])
    # Recessed Grease Baffle Slots & Warm Amber Hood Work-Lamp Strip (y=9..10)
    c.fill_rect(3, 9, 60, 10, kr[0])
    c.hline(5, 58, 9, st[2])
    for lx in (12, 26, 38, 51):
        c.hline(lx, lx + 3, 9, yl[5])
        c.hline(lx + 1, lx + 2, 10, or_[4])
    for gx in range(7, 57, 6):
        c.set(gx, 9, kr[1])

    # Subtle savory white-blue smoke wisps rising from grill into hood (y=10..13)
    for sx, sy in ((11, 11), (12, 10), (21, 12), (22, 11), (31, 11), (32, 10), (42, 12), (43, 11)):
        c.set(sx, sy, cw[5])
        c.set_if_empty(sx + 1, sy, ib[6])

    # 3. Main Yakitori Counter Deck & Refractory Binchotan Charcoal Trough (x=2..61, y=13..29)
    # Stainless work counter 3/4 deck surrounding the grill box (x=2..61, y=14..21)
    _draw_top_plane(c, 2, 14, 61, 21, st[0], st[2], st[3], st[4], st[6], st[1])

    # Raised Narrow Rectangular Yakitori Charcoal Trough ("焼き台", x=5..50, y=12..20)
    c.fill_rect(5, 12, 50, 20, kr[0])
    # Refractory brick/cast-iron inner liner & back chrome skewer bar (鉄久 tekkyu)
    c.hline(6, 49, 13, st[5])       # Rear polished steel skewer rest bar
    c.set(6, 13, wh[6])
    c.hline(6, 49, 19, st[6])       # Front polished steel skewer rest bar
    c.hline(6, 49, 20, st[2])

    # Glowing White-Hot Kishu Binchotan Charcoal Bed inside trough (x=6..49, y=14..18)
    for gy in range(14, 19):
        for gx in range(6, 50):
            v = (gx * 7 + gy * 13) % 11
            if v in (0, 1):
                col = yl[5]         # fierce yellow-white incandescent coal core
            elif v in (2, 3, 4):
                col = or_[5]        # bright orange ember
            elif v in (5, 6, 7):
                col = or_[4]        # deep glowing orange
            elif v in (8, 9):
                col = rd[3]         # crimson charcoal heat
            else:
                col = ib[6]         # white binchotan ash fleck
            c.set(gx, gy, col)
    # Dark coal log gaps for crisp binchotan cylinder structure
    for cx_gap in range(10, 48, 7):
        c.vline(cx_gap, 15, 17, rd[1])

    # 4. Nine Neatly Lined Yakitori Skewers (Negima, Tsukune, Kawa, Reba) across the Trough!
    # Each skewer runs vertically from y=12 (back tip) across coals (y=14..18) to bamboo grip (y=20..22)
    skewer_specs = [
        (8, "negima"),
        (12, "negima"),
        (16, "negima"),
        (21, "tsukune"),
        (25, "tsukune"),
        (30, "negima"),
        (34, "negima"),
        (39, "kawa"),
        (43, "kawa"),
        (47, "reba"),
    ]
    for sx, kind in skewer_specs:
        # Tiny bamboo tip peeking past rear bar
        c.set(sx, 12, cr[5])
        if kind == "negima":
            # Chicken thigh + charred green Welsh onion + chicken thigh
            c.fill_rect(sx - 1, 14, sx + 1, 14, or_[4])
            c.set(sx, 14, yl[4])
            c.fill_rect(sx - 1, 15, sx + 1, 16, gr[4])
            c.set(sx - 1, 15, wh[6])    # sweet white leek core with char
            c.set(sx + 1, 16, ch[2])
            c.fill_rect(sx - 1, 17, sx + 1, 18, ch[5])
            c.set(sx, 17, or_[5])
        elif kind == "tsukune":
            # Two glossy dark-tare glazed chicken meatballs!
            c.fill_rect(sx - 1, 14, sx + 1, 15, rd[2])
            c.set(sx - 1, 14, or_[4])   # glossy tare glaze highlight
            c.fill_rect(sx - 1, 17, sx + 1, 18, ch[3])
            c.set(sx, 17, or_[4])
        elif kind == "kawa":
            # Crispy golden-amber folded chicken skin
            c.fill_rect(sx - 1, 14, sx + 1, 18, or_[4])
            c.set(sx, 15, yl[5])
            c.set(sx - 1, 17, yl[4])
            c.set(sx + 1, 16, ch[3])
        else:
            # Rich dark ruby-mahogany glazed liver/heart
            c.fill_rect(sx - 1, 14, sx + 1, 18, rd[1])
            c.set(sx - 1, 15, rd[3])
            c.set(sx, 17, or_[3])
        # Pale bamboo handle sticking out over front chrome bar (y=20..21)
        c.vline(sx, 20, 21, cr[5])
        c.set(sx, 22, cd[3])

    # Right Side Prep Station on Counter (x=52..59, y=11..19): Glossy Tare Sauce Jar & Salt Shaker!
    # Dark glazed tare dipping pot (x=53..57, y=12..18)
    c.fill_rect(53, 13, 57, 18, ch[1])
    c.hline(53, 57, 12, ch[3])
    c.hline(54, 56, 13, rd[1])      # dark sauce inside rim
    c.set(54, 14, cr[5])            # ceramic glaze gleam
    c.set(56, 11, cd[5])            # bamboo basting brush / skewer sticking out
    # Tiny sea-salt shaker beside jar (x=58..59, y=15..18)
    c.fill_rect(58, 16, 59, 18, wh[6])
    c.hline(58, 59, 15, rd[3])

    # 5. Front Body of Grill Counter: Refractory Vent Dampers & Lower Charcoal Shelf (y=21..29)
    c.fill_rect(3, 21, 60, 28, st[0])
    c.fill_rect(4, 21, 59, 24, st[3])
    c.vline(4, 21, 27, st[5])
    # Brass/steel sliding air-draft vent doors along grill front (y=22..23)
    for vx in (9, 20, 31, 42):
        c.fill_rect(vx, 22, vx + 6, 23, kr[1])
        c.fill_rect(vx + 1, 22, vx + 3, 23, yl[3])  # brass damper slider
        c.set(vx + 1, 22, yl[5])
    # Open lower stainless under-shelf holding spare charcoal tray & stacked plates (y=25..27)
    c.fill_rect(6, 25, 49, 27, kr[1])
    c.hline(6, 49, 27, st[4])
    # Spare binchotan box & white rectangular yakitori plates on lower shelf
    c.fill_rect(8, 25, 18, 26, cd[4])
    c.fill_rect(22, 25, 31, 26, ib[3])
    c.fill_rect(36, 25, 45, 26, wh[5])
    c.hline(36, 45, 25, wh[6])
    # Right cabinet door under tare station (x=51..58, y=22..27)
    c.fill_rect(51, 22, 58, 27, st[2])
    c.stroke_rect(51, 22, 58, 27, st[1])
    c.vline(52, 23, 25, st[5])

    # Sturdy stainless legs (y=28..29)
    for lx in (4, 28, 50, 57):
        c.fill_rect(lx, 28, lx + 2, 29, st[1])
        c.set(lx, 28, st[4])

    c.save("jp-j13-yakitori-grill-lg")


# ==============================================================================
# 2. jp-j13-yakitori-skewer-c (48x32, 3x2, Class B)
# Yakitori counter glass chilled skewer display filled with raw chicken/leek
# skewers beside a glossy dark-glazed tare dipping sauce crock.
# ==============================================================================
def gen_yakitori_skewer_c() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dkw = P["darkwood"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    ch = P["cha"]
    cr = P["cream"]
    sw = P["straw"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 45, 30, pv[0], pv[1])

    # 2. Warm Hinoki/Cedar Yakitori Counter Base (x=2..45, y=16..29)
    # 5px 3/4 Wooden Countertop Deck (y=16..20)
    _draw_top_plane(c, 2, 16, 45, 20, dkw[1], cd[3], cd[4], cd[5], cd[6], dkw[2], grain=True)

    # Vertical Ribbed Cedar Slats Front Panel (x=3..44, y=21..29)
    c.fill_rect(3, 21, 44, 29, dkw[0])
    for x in range(4, 44):
        if x % 3 == 0:
            col = wd[2]
        elif x % 3 == 1:
            col = cd[4] if x < 34 else cd[3]
        else:
            col = cd[3] if x < 34 else wd[3]
        c.vline(x, 21, 27, col)
    c.hline(4, 43, 21, dkw[2])      # under-counter overhang shadow
    c.hline(4, 43, 28, dkw[2])      # dark timber baseboard plinth

    # 3. Left & Center: Chilled Glass Yakitori Skewer Neta Showcase (x=3..33, y=4..18)
    # Brushed Stainless & Cyan-Glass 3/4 Top Lid (5px top plane: y=4..8)
    c.fill_rect(3, 4, 33, 8, st[0])
    c.fill_rect(4, 5, 32, 7, gl[4])
    c.hline(4, 32, 4, st[5])        # rear stainless frame rail
    c.hline(4, 32, 8, st[6])        # crisp front chrome bezel edge
    c.vline(4, 5, 7, st[5])
    c.vline(32, 5, 7, st[3])
    # Top glass diagonal sheen lines
    c.hline(6, 13, 5, gl[6])
    c.hline(18, 24, 5, wh[6])

    # Clear Chilled Front Display Chamber (x=3..33, y=9..16)
    c.fill_rect(3, 9, 33, 18, st[0])
    c.fill_rect(4, 9, 32, 15, gl[1])    # deep chilled interior
    c.vline(4, 9, 15, gl[5])
    c.vline(32, 9, 15, gl[3])

    # Four Stainless Steel Trays on Crushed Ice inside Glass Case:
    # Tray 1 (x=5..10, y=10..15): Raw Pink Chicken & Scallion Negima Skewers
    c.fill_rect(5, 10, 10, 15, cw[4])   # crushed ice tray base
    for sx in (6, 8, 9):
        c.set(sx, 10, pk[5])
        c.set(sx, 11, gr[4])
        c.set(sx, 12, pk[4])
        c.set(sx, 13, gr[5])
        c.set(sx, 14, cr[5])            # bamboo skewer handle

    # Tray 2 (x=12..17, y=10..15): Plump Tsukune Meatballs & Golden Quail Egg/Ginkgo Skewers
    c.fill_rect(12, 10, 17, 15, cw[4])
    for sx in (13, 15, 16):
        c.set(sx, 10, pk[5] if sx != 16 else yl[5])
        c.set(sx, 11, cr[5] if sx != 16 else yl[4])
        c.set(sx, 12, pk[4] if sx != 16 else wh[6])
        c.set(sx, 13, pk[5] if sx != 16 else yl[5])
        c.set(sx, 14, cd[5])

    # Tray 3 (x=19..24, y=10..15): Rich Crimson Reba / Harami Beef Skewers
    c.fill_rect(19, 10, 24, 15, cw[4])
    for sx in (20, 22, 23):
        c.set(sx, 10, rd[4])
        c.set(sx, 11, rd[2])
        c.set(sx, 12, rd[3])
        c.set(sx, 13, pk[3])
        c.set(sx, 14, cr[5])

    # Tray 4 (x=26..31, y=10..15): Bright Green Shishito Peppers & Shiitake Mushroom Caps
    c.fill_rect(26, 10, 31, 15, cw[4])
    for sx in (27, 29, 30):
        c.set(sx, 10, gr[4] if sx != 30 else ch[4])
        c.set(sx, 11, gr[5] if sx != 30 else wh[6])
        c.set(sx, 12, gr[3] if sx != 30 else ch[3])
        c.set(sx, 13, gr[4] if sx != 30 else ch[4])
        c.set(sx, 14, cr[5])

    # Crisp diagonal glass reflection pixels across front pane (non-obscuring!)
    for gx, gy in ((7, 10), (8, 9), (16, 11), (17, 10), (28, 10), (29, 9)):
        c.set(gx, gy, wh[6])

    # Stainless Lower Chiller Base Trim & Blue Digital Temp LED (y=16..18)
    c.fill_rect(4, 16, 32, 17, st[4])
    c.hline(4, 32, 16, st[6])
    c.fill_rect(6, 16, 8, 17, kr[0])
    c.set(7, 16, gl[6])                 # glowing cyan-blue chill indicator

    # 4. Right Side: Heirloom Glossy Dark-Glazed Ceramic Tare Sauce Crock ("秘伝のタレ壺", x=35..44, y=6..19)
    # Elliptical Ceramic Crock Mouth (4px 3/4 open mouth: y=7..10)
    c.fill_rect(36, 7, 43, 10, dkw[0])
    c.fill_rect(37, 8, 42, 9, rd[1])    # rich glossy dark mahogany tare inside crock!
    c.hline(37, 42, 7, ch[4])           # thick glazed ceramic lip top
    c.set(38, 7, cr[6])                 # ceramic rim gleam
    c.hline(37, 42, 10, ch[3])          # front lip edge
    # Bamboo dipping ladle / wooden skewer resting out of crock (x=42..44, y=5..8)
    c.line(41, 8, 44, 5, cd[6])
    c.set(44, 5, cr[6])

    # Bulbous Dark-Amber Oribe/Mashiko Glazed Ceramic Belly (x=35..44, y=11..19)
    for py in range(11, 19):
        x_l = 36 if py in (11, 18) else 35
        x_r = 43 if py in (11, 18) else 44
        for px in range(x_l, x_r + 1):
            if px in (x_l, x_r) or py == 18:
                col = dkw[0]
            elif px <= 37:
                col = ch[4]             # warm amber-brown lit left glaze
            elif px <= 40:
                col = ch[2]             # deep glossy brown midtone
            else:
                col = dkw[2]            # rich dark shaded right curve
            c.set(px, py, col)
    # Crisp glossy ceramic specular highlights + traditional straw neck cord & paper label!
    c.vline(37, 12, 14, cr[6])
    c.set(37, 12, wh[6])
    c.hline(36, 43, 11, sw[4])          # braided straw neck band
    c.set(38, 11, sw[5])
    # Tiny cream vertical "秘伝" brush seal label on front of crock (x=39..41, y=13..16)
    c.fill_rect(39, 13, 41, 16, cr[5])
    c.set(40, 14, kr[0])
    c.set(40, 15, rd[3])

    c.save("jp-j13-yakitori-skewer-c")


# ==============================================================================
# 3. jp-j13-yakitori-stand-tb (48x32, 3x2, Class B)
# Compact tall Japanese standing-bar (tachinomi) round barrel-wood table topped
# with highball glasses, yakitori plate and bamboo skewer cup. NO people!
# ==============================================================================
def gen_yakitori_stand_tb() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    gl = P["glass"]
    bl = P["blue"]
    pv = P["pavement"]

    # 1. Ground contact shadows (round barrel shadow + side beer-crate stand shadow)
    c.shadow_oval(19.5, 27.5, 13.0, 3.2, pv[0], pv[1])
    c.shadow_rect(33, 26, 44, 29, pv[0], pv[1])

    # 2. Coopered Tall Wooden Barrel Standing Table ("立呑み樽テーブル", x=7..32, y=4..29)
    # Barrel Staved Body first (y=13..28), tapering gently at top & bottom like a real cask!
    for y in range(13, 29):
        inset = 2 if y in (13, 28) else (1 if y in (14, 15, 26, 27) else 0)
        xl = 8 + inset
        xr = 31 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 28:
                col = dkw[0]
            else:
                # Vertical barrel wood stave seams every 4px + cylindrical 3/4 shading
                if (x - 8) % 4 == 0:
                    col = dkw[2] if x < 22 else dkw[1]
                elif x <= 13:
                    col = cd[4]
                elif x <= 19:
                    col = wd[5]
                elif x <= 25:
                    col = wd[3]
                else:
                    col = wd[2]
            c.set(x, y, col)

    # Two Dark Riveted Iron Cooper Hoops curving gently across the barrel (y=17..18 and y=23..24)
    for hy in (17, 23):
        inset = 1 if hy == 23 else 0
        xl = 8 + inset
        xr = 31 - inset
        for x in range(xl, xr + 1):
            dy_curve = 1 if (12 <= x <= 27) else 0
            ry = hy + dy_curve
            if x in (xl, xr):
                c.set(x, ry, kr[0])
            else:
                col = st[3] if x < 17 else (st[2] if x < 24 else st[1])
                c.set(x, ry, col)
                if x in (11, 16, 22, 27):
                    c.set(x, ry, st[5])     # shiny iron hoop rivets!

    # Generous Elliptical 3/4 Wooden Barrel Tabletop (cx=19.5, cy=9.0, rx=13.0, ry=5.2 -> 11px deep!)
    cx, cy, rx, ry = 19.5, 9.0, 13.0, 5.2
    # 2px thick front circular tabletop rim lip first (shifted +1/+2 in y)
    for dy_lip, lip_col in ((2, dkw[0]), (1, wd[3])):
        for y in range(4, 17):
            for x in range(6, 34):
                dx = (x - cx) / rx
                dy = (y - (cy + dy_lip)) / ry
                if dx * dx + dy * dy <= 1.0:
                    c.set(x, y, lip_col)
    # Main flat elliptical cedar tabletop surface
    for y in range(3, 15):
        for x in range(6, 34):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.84:
                    col = dkw[1]
                elif d2 >= 0.72:
                    col = cd[6] if y > cy else cd[4]    # warm cedar rim ring
                else:
                    col = cd[5] if (x + y * 2 < 38) else cd[4]
                    if y % 2 == 0 and (x % 5 == 0):
                        col = cd[3]                     # subtle horizontal wood plank grain
                c.set(x, y, col)

    # 3. Tabletop Spread on Standing Barrel (Strictly UNMANNED — highballs, skewers & bamboo cup!)
    # Left Frosty Lemon Highball Mug (x=10..13, y=3..8)
    c.fill_rect(10, 3, 13, 8, gl[3])
    c.fill_rect(11, 4, 12, 7, yl[4])        # sparkling golden whisky highball
    c.hline(10, 13, 3, wh[6])               # frothy rim & ice
    c.set(13, 3, yl[5])                     # tiny yellow lemon wedge on rim!
    c.vline(14, 5, 7, gl[5])                # glass mug handle

    # Right Tall Highball / Draft Glass (x=25..28, y=4..9)
    c.fill_rect(25, 4, 28, 9, gl[3])
    c.fill_rect(26, 5, 27, 8, or_[4])
    c.hline(25, 28, 4, wh[6])
    c.set(26, 5, yl[5])
    c.vline(24, 6, 8, gl[5])

    # Back-Center Tall Bamboo Spent-Skewer Cup ("串入れ", x=18..21, y=1..7)
    c.fill_rect(18, 3, 21, 7, gr[2])
    c.fill_rect(19, 3, 20, 7, gr[4])        # fresh green/tan bamboo cylinder
    c.hline(18, 21, 3, cr[5])
    # 3 spent bamboo skewer sticks poking out at angles!
    c.vline(18, 1, 2, cr[6])
    c.vline(20, 0, 2, cd[5])
    c.set(21, 1, cr[5])

    # Front-Center White Ceramic Plate with 3 Glazed Yakitori Skewers & Edamame! (x=14..24, y=8..12)
    c.fill_rect(14, 8, 23, 11, cw[3])
    c.fill_rect(15, 9, 22, 10, wh[6])
    # Glazed skewers lying across plate
    c.hline(15, 20, 9, or_[4])
    c.set(17, 9, gr[4])                     # negima leek piece
    c.hline(16, 21, 10, rd[3])
    c.hline(21, 23, 9, cr[5])               # skewer handles sticking off right of plate
    c.hline(22, 23, 10, cr[5])

    # 4. Right Side Accessory: Stacked Yellow Beer-Crate Side Stand with Condiments & Menu (x=34..43, y=12..28)
    # Authentic Japanese tachinomi alley touch — overturned plastic beer crate side caddy!
    _draw_top_plane(c, 34, 15, 43, 19, yl[1], yl[3], yl[4], yl[5], wh[6], yl[2])
    c.fill_rect(34, 20, 43, 27, yl[1])
    c.fill_rect(35, 20, 42, 26, yl[3])
    c.vline(35, 20, 26, yl[4])
    # Classic beer crate lattice handle cutouts!
    for cy_slot in (21, 24):
        c.fill_rect(36, cy_slot, 38, cy_slot + 1, kr[1])
        c.fill_rect(40, cy_slot, 41, cy_slot + 1, kr[1])
    # Standing vertical cedar menu plaque ("立呑") + red-cap shichimi spice jar atop crate (y=11..16)
    c.fill_rect(35, 11, 38, 16, dkw[1])
    c.fill_rect(36, 12, 37, 15, cr[6])
    c.set(36, 13, kr[0])
    c.set(37, 14, rd[3])
    # Red-cap shichimi pepper shaker & blue-label soy bottle (x=40..42, y=12..16)
    c.fill_rect(40, 14, 40, 16, wh[6])
    c.set(40, 13, rd[4])
    c.fill_rect(42, 13, 42, 16, dkw[1])
    c.set(42, 12, rd[3])
    c.set(42, 14, bl[4])

    c.save("jp-j13-yakitori-stand-tb")


# ==============================================================================
# 4. jp-j13-robata-hearth-cnt (64x32, 4x2, Class B)
# Traditional Japanese robatayaki sunken sand charcoal hearth surrounded by
# skewered grilled fish, fresh vegetables on ice and a long wooden serving paddle.
# NO people!
# ==============================================================================
def gen_robata_hearth_cnt() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    sn = P["stone"]
    ib = P["ibushi"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    ch = P["cha"]
    sw = P["straw"]
    cr = P["cream"]
    ink = P["ink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # 2. Wide Rustic Zelkova/Cedar Robatayaki Hearth Counter (x=2..61, y=4..29)
    # Deep 3/4 Top Wooden Frame Deck (y=4..20)
    _draw_top_plane(c, 2, 4, 61, 20, dkw[0], wd[3], wd[4], cd[4], cd[5], dkw[1], grain=True)

    # Thick Timber Front Apron & Vertical Slatted Wood Base (x=3..60, y=21..28)
    c.fill_rect(3, 21, 60, 28, dkw[0])
    for x in range(4, 60):
        if x % 4 == 0:
            col = dkw[2]
        elif x % 4 == 1:
            col = wd[4]
        else:
            col = wd[3]
        c.vline(x, 21, 27, col)
    # Heavy horizontal timber beam across front (y=23..24)
    c.hline(4, 59, 23, cd[4])
    c.hline(4, 59, 24, dkw[2])
    c.hline(4, 59, 28, dkw[1])

    # 3. Center Sunken Sand Charcoal Irori Hearth ("炉端砂床", x=16..47, y=5..17)
    c.fill_rect(16, 5, 47, 17, dkw[0])
    c.stroke_rect(17, 6, 46, 16, sn[1])
    # Fine grey-tan raked hearth sand bed (x=18..45, y=7..15)
    for y in range(7, 16):
        for x in range(18, 46):
            col = sn[4] if (y % 2 == 0) else sn[3]
            if (x + y) % 7 == 0:
                col = ib[5]
            c.set(x, y, col)

    # Glowing Binchotan Charcoal Mound in Hearth Center (x=25..38, y=9..14)
    c.fill_ellipse(31.5, 11.5, 6.8, 2.8, kr[1])
    for y in range(9, 15):
        for x in range(25, 39):
            dx = (x - 31.5) / 6.2
            dy = (y - 11.5) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 < 0.25:
                    col = yl[5]
                elif d2 < 0.55:
                    col = or_[5] if (x + y) % 2 == 0 else or_[4]
                elif d2 < 0.82:
                    col = rd[3]
                else:
                    col = ib[2]
                c.set(x, y, col)
    # White ash sparks on top of coals
    for ax, ay in ((29, 11), (32, 10), (34, 12)):
        c.set(ax, ay, wh[6])

    # Four Authentic Upright "Genshiyaki" Skewered Whole Fish Staked Around the Fire!
    # Left Fish 1 (x=20..23, y=6..12) leaning toward fire
    c.line(20, 12, 23, 7, cr[5])        # bamboo stake into sand
    c.fill_rect(21, 7, 23, 10, st[5])   # silver-skinned ayu sweetfish
    c.set(22, 8, wh[6])
    c.set(23, 9, or_[4])                # golden fire-kissed belly!
    c.set(21, 6, st[4])                 # tail fin

    # Back-Left Fish 2 (x=26..29, y=4..8)
    c.vline(28, 5, 8, cr[5])
    c.fill_rect(27, 4, 29, 7, or_[4])   # golden grilled sea-bream/mackerel
    c.set(27, 5, cw[5])
    c.set(28, 4, wh[6])

    # Back-Right Fish 3 (x=34..37, y=4..8)
    c.vline(35, 5, 8, cr[5])
    c.fill_rect(35, 4, 37, 7, st[5])
    c.set(35, 6, or_[4])
    c.set(36, 4, wh[6])

    # Right Fish 4 (x=40..43, y=6..12) leaning left toward fire
    c.line(43, 12, 40, 7, cr[5])
    c.fill_rect(40, 7, 42, 10, cw[5])
    c.set(40, 9, or_[4])
    c.set(41, 8, wh[6])
    c.set(42, 6, st[4])

    # 4. Left Wing Display: Crushed-Ice Seafood Tray (Prawns, Scallops & Whole Red Snapper! x=4..14, y=5..16)
    c.fill_rect(4, 5, 14, 16, dkw[1])
    c.fill_rect(5, 6, 13, 15, cw[5])    # bed of sparkling crushed ice
    for ix, iy in ((6, 7), (10, 6), (12, 11), (6, 14)):
        c.set(ix, iy, wh[6])
        c.set(ix + 1, iy, gl[5])
    # Vibrant red whole kuruma-ebi prawns & red sea-bream on ice
    c.hline(6, 11, 8, rd[4])
    c.hline(7, 12, 9, or_[4])
    c.set(12, 8, wh[6])                 # fish eye gleam
    # White scallop shells & green scallion bundle (y=11..14)
    c.fill_rect(6, 11, 8, 13, cr[6])
    c.set(7, 12, or_[4])
    c.hline(9, 12, 13, gr[4])
    c.hline(9, 11, 14, gr[5])

    # 5. Right Wing Display: Woven Bamboo Baskets of Fresh Robata Vegetables (x=49..59, y=5..16)
    # Upper Basket (x=49..59, y=5..10): Shiitake Mushrooms & Golden Corn-on-the-Cob
    c.fill_rect(49, 5, 59, 10, wd[2])
    c.fill_rect(50, 6, 58, 9, sw[4])
    # Brown shiitake caps with white star-scored tops + bright yellow corn
    c.fill_rect(50, 6, 53, 8, ch[3])
    c.set(51, 7, cr[6])
    c.set(52, 6, cr[5])
    c.fill_rect(55, 6, 58, 8, yl[5])
    c.hline(55, 58, 8, gr[4])           # green corn husk

    # Lower Basket (x=49..59, y=11..16): Glossy Purple Eggplant, Green Peppers & Red Tomato
    c.fill_rect(49, 11, 59, 16, wd[2])
    c.fill_rect(50, 12, 58, 15, sw[3])
    c.fill_rect(50, 12, 52, 14, ink[2]) # glossy Japanese nasu eggplant
    c.set(51, 12, pk[3])
    c.fill_rect(53, 12, 55, 14, gr[4])  # green piman pepper
    c.set(54, 12, gr[5])
    c.fill_rect(56, 13, 58, 14, rd[4])  # bright red tomato
    c.set(57, 13, or_[5])

    # 6. Signature Long Wooden Robata Serving Paddle ("掘返べら", x=14..56, y=17..20)
    # Long pale hinoki handle stretching across the front counter ledge + wide square blade!
    c.hline(14, 47, 18, cd[6])          # bright hinoki wood handle top
    c.hline(14, 47, 19, dkw[1])         # crisp drop shadow on counter ledge
    # Wide rectangular wooden serving blade (x=47..55, y=16..20)
    c.fill_rect(47, 16, 55, 20, dkw[1])
    c.fill_rect(48, 17, 54, 19, cd[5])
    c.hline(48, 54, 17, cr[5])
    # Small blue-white ceramic dish with freshly grilled fish resting right on the paddle blade!
    c.fill_rect(49, 17, 53, 19, wh[6])
    c.set(49, 18, gl[4])
    c.hline(50, 52, 18, or_[4])

    c.save("jp-j13-robata-hearth-cnt")


# ==============================================================================
# 5. jp-j13-charcoal-bincho (32x32, 2x2, Class B)
# Sturdy cardboard and wooden binchotan white-charcoal box beside long iron
# tongs and a soot-smudged bamboo fanning uchiwa.
# ==============================================================================
def gen_charcoal_bincho() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dkw = P["darkwood"]
    ib = P["ibushi"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    rd = P["red"]
    pv = P["pavement"]

    # 1. Ground contact shadows
    c.shadow_rect(2, 25, 29, 29, pv[0], pv[1])

    # 2. Open Sturdy Kishu Binchotan Cardboard & Wood-Slatted Shipping Box (x=3..20, y=5..27)
    # Open 3/4 Top Box Rim & Folded Kraft Flaps (x=2..21, y=5..13)
    c.fill_rect(3, 5, 20, 13, dkw[1])
    # Slightly flared open top cardboard flaps on left & back
    c.hline(3, 20, 5, cd[5])
    c.hline(2, 3, 7, cd[5])
    c.vline(2, 7, 11, cd[4])
    c.vline(21, 7, 11, cd[3])

    # Dense Bundle of Cylindrical White-Ash Kishu Binchotan Charcoal Logs inside Open Box (x=4..19, y=6..12)
    c.fill_rect(4, 6, 19, 12, kr[0])
    log_centers = [(6, 7), (10, 7), (14, 7), (17, 7), (5, 10), (9, 10), (13, 10), (17, 10)]
    for lx, ly in log_centers:
        c.fill_rect(lx, ly, lx + 2, ly + 1, ib[2])
        c.set(lx, ly, ib[6])            # signature silvery-white binchotan ash sheen!
        c.set(lx + 1, ly, ib[4])
        c.set(lx + 2, ly + 1, kr[1])

    # Front & Bottom Kraft Cardboard + Cedar Reinforcement Battens (x=3..20, y=13..27)
    c.hline(3, 20, 13, cr[4])           # crisp 3/4 front folded cardboard rim highlight
    c.fill_rect(3, 14, 20, 27, dkw[1])
    c.fill_rect(4, 14, 19, 26, cd[4])
    c.vline(4, 14, 26, cd[5])           # left lit corner
    c.vline(19, 14, 26, wd[3])          # right shaded edge
    c.hline(4, 19, 26, wd[3])

    # Two Yellow Polypropylene Packing Straps around the Heavy Charcoal Carton (x=6 and x=17)
    for sx in (6, 17):
        c.vline(sx, 13, 26, yl[4])
        c.set(sx, 13, yl[5])

    # Traditional White Vertical Brush-Calligraphy Label ("紀州備長炭" + Red Hanko Seal, x=9..14, y=15..25)
    c.fill_rect(9, 15, 14, 25, wh[6])
    c.vline(14, 15, 25, cr[4])
    # Bold black kanji strokes down the center
    for ky in (16, 18, 20, 22):
        c.hline(10, 12, ky, kr[0])
    c.vline(11, 16, 23, kr[0])
    # Vermilion red square hanko stamp at bottom of label
    c.fill_rect(11, 23, 12, 24, rd[3])

    # 3. Right Back: Cast-Iron Charcoal Extinguisher Pot ("火消し壺", x=21..28, y=11..24)
    # 4px 3/4 Elliptical Iron Lid with Knob (y=11..14)
    c.fill_rect(21, 11, 28, 14, kr[0])
    c.fill_rect(22, 12, 27, 13, ib[3])
    c.hline(22, 26, 11, ib[4])
    c.fill_rect(24, 10, 25, 11, ib[5])  # top lid knob
    # Dark Cast-Iron Belly (y=15..24)
    c.fill_rect(21, 15, 28, 24, kr[0])
    c.fill_rect(22, 15, 27, 23, ib[2])
    c.vline(22, 15, 23, ib[4])
    c.vline(27, 15, 23, kr[1])

    # 4. Long Forged Iron Charcoal Tongs ("火箸 / トング", leaning diagonally x=19..26, y=6..26)
    c.line(23, 6, 19, 25, st[4])
    c.line(25, 6, 21, 25, st[2])
    c.hline(23, 25, 6, st[6])           # looped top spring grip of iron tongs
    c.set(19, 26, ib[5])                # ash-dusted tong tips
    c.set(21, 26, ib[4])

    # 5. Front-Right: Soot-Smudged Bamboo Fanning Uchiwa ("団扇", x=19..29, y=18..28)
    # Rounded washi paper fan head (x=20..28, y=18..25)
    for y in range(18, 26):
        for x in range(20, 29):
            if (x in (20, 28)) and (y in (18, 25)):
                continue
            if x in (20, 28) or y in (18, 25):
                c.set(x, y, wd[2])
            else:
                c.set(x, y, cr[6] if (x + y < 46) else cr[4])
    # Red circular tavern crest in center of uchiwa + bamboo ribs at base
    c.fill_rect(23, 20, 25, 22, rd[3])
    c.set(23, 20, rd[4])
    c.set(24, 24, sw[3])
    # Authentic dark charcoal soot smudges along upper-right edge of fan!
    for sx, sy in ((26, 19), (27, 19), (27, 20), (26, 20), (27, 21)):
        c.set(sx, sy, ib[2] if (sx + sy) % 2 == 0 else kr[2])
    # Bamboo handle sticking out bottom-left (x=23..24, y=26..28)
    c.vline(24, 26, 28, sw[4])
    c.set(23, 28, wd[3])

    c.save("jp-j13-charcoal-bincho")


# ==============================================================================
# 6. jp-j13-yakiniku-table-gr (64x32, 4x2, Class B)
# Japanese yakiniku BBQ dining booth with recessed glowing round tabletop
# roaster grill, hanging silver exhaust duct pipe, meat platters and tongs.
# NO people!
# ==============================================================================
def gen_yakiniku_table_gr() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    gr = P["green"]
    gl = P["glass"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow across booth & central table
    c.shadow_rect(3, 27, 60, 30, pv[0], pv[1])

    # 2. Left & Right Unmanned Dark-Wood & Burgundy-Leather Booth Benches (3/4 Top Caps + Seats!)
    # Left Bench (x=3..13, y=10..28): Backrest on outer left (x=3..7), Seat extending right (x=7..13)
    _draw_top_plane(c, 3, 10, 7, 14, dkw[0], rd[1], rd[2], rd[3], rd[4], dkw[1])  # 5px 3/4 backrest top
    c.fill_rect(3, 15, 7, 28, dkw[0])
    c.fill_rect(4, 15, 6, 27, dkw[2])
    _draw_top_plane(c, 7, 18, 13, 22, dkw[0], rd[1], rd[2], rd[3], rd[4], dkw[1]) # 5px 3/4 seat cushion
    c.fill_rect(7, 23, 13, 28, dkw[0])
    c.fill_rect(8, 23, 12, 27, dkw[2])

    # Right Bench (x=50..60, y=10..28): Seat on inner left (x=50..56), Backrest on outer right (x=56..60)
    _draw_top_plane(c, 56, 10, 60, 14, dkw[0], rd[1], rd[2], rd[3], rd[4], dkw[1])
    c.fill_rect(56, 15, 60, 28, dkw[0])
    c.fill_rect(57, 15, 59, 27, dkw[2])
    _draw_top_plane(c, 50, 18, 56, 22, dkw[0], rd[1], rd[2], rd[3], rd[4], dkw[1])
    c.fill_rect(50, 23, 56, 28, dkw[0])
    c.fill_rect(51, 23, 55, 27, dkw[2])

    # 3. Central Glossy Lacquered Wood Yakiniku Dining Table (x=14..49, y=11..28)
    # 11px Deep Orthographic 3/4 Tabletop (y=11..21)
    _draw_top_plane(c, 14, 11, 49, 21, dkw[0], wd[3], wd[4], cd[4], cd[6], dkw[1], grain=True)
    # Under-table smoke-extraction box column & sturdy table legs (y=22..28)
    c.fill_rect(16, 22, 18, 28, dkw[1])
    c.vline(17, 22, 28, wd[3])
    c.fill_rect(45, 22, 47, 28, dkw[1])
    c.vline(46, 22, 28, wd[2])
    # Central stainless under-table smokeless roaster housing (x=26..37, y=22..27)
    c.fill_rect(26, 22, 37, 27, st[0])
    c.fill_rect(27, 22, 36, 26, st[2])
    c.vline(27, 22, 26, st[4])
    c.set(34, 24, or_[4])               # orange power/heat dial indicator under table

    # 4. Recessed Round Tabletop Charcoal Roaster Grill ("無煙ロースター", cx=31.5, cy=15.5, rx=6.5, ry=3.2)
    c.fill_ellipse(31.5, 15.5, 6.8, 3.4, st[1])
    c.fill_ellipse(31.5, 15.5, 5.8, 2.7, st[5])     # shiny stainless outer ring
    c.fill_ellipse(31.5, 15.5, 4.8, 2.1, kr[0])
    # Glowing orange-red binchotan embers & fine silver mesh wire grate
    for y in range(14, 18):
        for x in range(27, 37):
            dx = (x - 31.5) / 4.6
            dy = (y - 15.5) / 1.9
            if dx * dx + dy * dy <= 1.0:
                if (x + y) % 2 == 0:
                    c.set(x, y, or_[5] if y == 15 else rd[3])
                else:
                    c.set(x, y, st[5])              # fine mesh grill wire
    # Three sizzling slices of marbled kalbi beef right on the hot mesh!
    c.hline(29, 30, 15, pk[4])
    c.hline(32, 33, 15, or_[4])
    c.hline(30, 32, 16, rd[4])
    c.set(31, 14, wh[6])                            # tiny sizzle/steam spark

    # 5. Hanging Telescopic Silver Exhaust Duct Pipe ("排煙ダクト", x=26..37, y=0..10)
    # Corrugated accordion silver exhaust tube descending from ceiling (x=29..34, y=0..7)
    for y in range(0, 8):
        c.set(29, y, st[0])
        c.set(34, y, st[0])
        is_rib = (y % 2 == 0)
        c.set(30, y, st[6] if is_rib else st[4])
        c.set(31, y, wh[6] if is_rib else st[5])
        c.set(32, y, st[5] if is_rib else st[3])
        c.set(33, y, st[3] if is_rib else st[2])
    # Flared Chrome/Copper Bell-Mouth Suction Hood + Damper Handle (x=26..37, y=8..10)
    c.fill_rect(27, 8, 36, 8, st[0])
    c.hline(28, 35, 8, st[5])
    c.fill_rect(26, 9, 37, 10, st[0])
    c.hline(27, 36, 9, or_[4])          # warm copper-gold suction hood band!
    c.set(28, 9, yl[5])
    c.hline(27, 36, 10, kr[1])          # dark underside opening hovering 3px above grill
    c.hline(35, 36, 6, yl[4])           # side damper key knob

    # 6. Tabletop Yakiniku Feast Spread (Strictly UNMANNED!)
    # Left Black-Lacquer Wagyu Platter (x=16..23, y=13..18) + Stainless BBQ Tongs (x=24..25)
    c.fill_rect(16, 13, 23, 18, kr[0])
    c.stroke_rect(16, 13, 23, 18, rd[2])
    # Fanned ruby-and-pink marbled beef slices inside lacquer tray
    for mx in range(17, 23):
        c.set(mx, 14, rd[3] if mx % 2 == 0 else pk[5])
        c.set(mx, 15, pk[4] if mx % 2 == 0 else wh[6])
        c.set(mx, 16, rd[4] if mx % 2 == 0 else pk[4])
    c.set(22, 17, gr[4])                # shiso garnish leaf
    # Silver yakiniku tongs resting beside tray (x=24..25, y=15..19)
    c.vline(24, 15, 19, st[5])
    c.set(25, 18, st[4])

    # Right Side: Lettuce Wrap Bowl (Sanchu), Tare Dipping Saucer & Frothy Draft Beer Mug!
    # Small white tare dipping dishes (x=38..40, y=16..18 and x=38..40, y=12..14)
    c.fill_rect(38, 16, 40, 18, wh[6])
    c.set(39, 17, rd[1])                # dark yakiniku tare dip
    c.fill_rect(38, 12, 41, 14, gr[2])  # fresh green sanchu lettuce bowl
    c.fill_rect(39, 12, 40, 13, gr[5])
    # Frothy Golden Draft Beer Mug on Right (x=43..46, y=11..16)
    c.fill_rect(43, 11, 46, 16, gl[3])
    c.fill_rect(44, 13, 45, 15, yl[4])
    c.hline(43, 46, 11, wh[6])
    c.hline(44, 45, 12, wh[6])
    c.vline(47, 13, 15, gl[5])

    c.save("jp-j13-yakiniku-table-gr")


# ==============================================================================
# 7. jp-j13-yakiniku-meat-cs (48x32, 3x2, Class B)
# Chilled glass butcher/yakiniku showcase displaying marbled red-and-pink wagyu
# beef slices, short ribs and wooden grade plaques.
# ==============================================================================
def gen_yakiniku_meat_cs() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    kr = P["kuro"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    gr = P["green"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Chilled Showcase 3/4 Top Stainless & Dark-Wood Crown (x=3..44, y=4..9)
    _draw_top_plane(c, 3, 4, 44, 9, st[0], st[3], st[4], st[5], wh[6], st[2])

    # Two Standing Hinoki Wooden Wagyu Grade Plaques Perched on Top ("A5和牛" & "特選", y=1..6)
    # Left Gold-Trimmed "A5和牛" Certificate Plaque (x=7..15, y=1..6)
    c.fill_rect(7, 1, 15, 6, dkw[1])
    c.fill_rect(8, 2, 14, 5, cd[6])
    c.hline(8, 14, 2, yl[5])
    c.set(9, 3, kr[0])
    c.set(10, 4, kr[0])
    c.set(12, 3, kr[0])
    c.set(13, 4, rd[3])                 # red official wagyu hanko stamp!
    # Right Cedar Cut Plaque (x=33..40, y=2..6)
    c.fill_rect(33, 2, 40, 6, dkw[1])
    c.fill_rect(34, 3, 39, 5, cr[6])
    c.set(35, 4, kr[0])
    c.set(37, 4, kr[0])
    c.set(38, 4, rd[3])

    # 3. Illuminated 2-Tier Chilled Glass Meat Display Chamber (x=3..44, y=10..22)
    c.fill_rect(3, 10, 44, 22, st[0])
    c.fill_rect(4, 10, 43, 21, kr[1])   # sleek dark butcher showcase interior
    c.vline(4, 10, 21, gl[6])           # left glass edge gleam
    c.vline(43, 10, 21, gl[3])          # right glass edge
    c.hline(5, 42, 10, wh[5])           # top interior cold LED bar!
    c.hline(5, 42, 15, st[4])           # middle glass/chrome shelf divider

    # --- UPPER SHELF (y=11..14): 3 Black-Lacquer Trays of Marbled Wagyu ---
    # Tray 1 (x=6..16, y=11..14): A5 Shimofuri Sirloin Steaks (intricate pink/white marbling!)
    c.fill_rect(6, 12, 16, 14, kr[0])
    for mx, my, mcol in (
        (7, 12, pk[4]), (8, 12, wh[6]), (9, 12, rd[3]), (10, 12, pk[5]),
        (7, 13, rd[3]), (8, 13, pk[5]), (9, 13, wh[6]), (10, 13, pk[4]),
        (12, 12, pk[5]), (13, 12, rd[3]), (14, 12, wh[6]),
        (12, 13, wh[5]), (13, 13, pk[4]), (14, 13, rd[3]),
    ):
        c.set(mx, my, mcol)
    c.set(11, 13, gr[4])                # fresh shiso garnish
    c.fill_rect(15, 11, 16, 13, cd[6])  # tiny upright cedar grade tag!

    # Tray 2 (x=19..29, y=11..14): Fanned Ruby-Red Jo-Kalbi Short Ribs
    c.fill_rect(19, 12, 29, 14, kr[0])
    for sx in range(20, 27):
        c.set(sx, 12, rd[3] if sx % 2 == 0 else pk[5])
        c.set(sx, 13, wh[6] if sx % 3 == 0 else rd[4])
    c.fill_rect(28, 11, 29, 13, cd[6])

    # Tray 3 (x=32..41, y=11..14): Rose-Pink Sliced Gyutan (Beef Tongue) & Lemon
    c.fill_rect(32, 12, 41, 14, kr[0])
    for gx in (33, 35, 37):
        c.fill_rect(gx, 12, gx + 1, 13, pk[4])
        c.set(gx, 12, pk[5])
    c.set(39, 13, yl[5])                # bright yellow lemon slice
    c.fill_rect(40, 11, 41, 13, cd[6])

    # --- LOWER SHELF (y=16..20): Prime Roast Block, Harami & Rolled Yakisuki ---
    # Tray 4 (x=6..17, y=17..20): Deep Crimson Harami Skirt Steak on Green Bamboo Leaf
    c.fill_rect(6, 17, 17, 20, kr[0])
    c.hline(7, 15, 19, gr[3])           # green sasa bamboo leaf bed
    for hx in range(7, 15):
        c.set(hx, 17, rd[2] if hx % 2 == 0 else rd[4])
        c.set(hx, 18, pk[3] if hx % 2 == 0 else rd[3])
    c.fill_rect(15, 16, 16, 18, cd[6])

    # Tray 5 (x=19..29, y=17..20): Rolled Marbled Wagyu Yakisuki Ribbons
    c.fill_rect(19, 17, 29, 20, kr[0])
    for rx_pos in (20, 23, 26):
        c.fill_rect(rx_pos, 17, rx_pos + 1, 19, pk[4])
        c.set(rx_pos, 17, wh[6])
        c.set(rx_pos + 1, 18, rd[3])
    c.fill_rect(28, 16, 29, 18, yl[5])  # gold "特選" tag

    # Tray 6 (x=31..41, y=16..20): Showpiece A5 Wagyu Chateaubriand Block Roast with Twine!
    c.fill_rect(31, 18, 41, 20, kr[0])
    c.fill_rect(32, 16, 38, 19, rd[3])
    c.hline(32, 38, 16, pk[5])          # marbled top face of beef block
    c.vline(34, 16, 19, wh[6])          # white butcher twine 1
    c.vline(36, 16, 19, wh[6])          # white butcher twine 2
    c.set(33, 17, pk[5])
    c.set(37, 18, pk[4])
    c.fill_rect(39, 16, 41, 19, yl[4])  # gold wooden A5 plaque beside roast
    c.set(40, 17, kr[0])

    # Crisp glass front corner gleams
    c.line(6, 11, 8, 11, wh[6])
    c.set(30, 11, gl[6])
    c.hline(5, 42, 21, gl[5])

    # 4. Lower Brushed Stainless & Dark-Cedar Refrigerated Base (x=3..44, y=22..28)
    c.fill_rect(3, 22, 44, 28, st[0])
    c.fill_rect(4, 22, 43, 27, dkw[2])
    c.hline(4, 43, 22, st[5])           # stainless trim rail
    # Digital Chiller Thermometer Panel on Left (x=6..12, y=24..26)
    c.fill_rect(6, 24, 12, 26, kr[0])
    c.set(7, 25, gl[6])                 # glowing cyan "1°C" readout
    c.set(9, 25, gl[6])
    c.set(11, 25, gr[4])
    # Brushed steel compressor louver panel on Right (x=15..41, y=24..26)
    c.fill_rect(15, 24, 41, 26, st[3])
    for lx in range(17, 40, 3):
        c.vline(lx, 24, 26, st[1])
    # Sturdy dark feet (y=28..29)
    c.fill_rect(5, 28, 8, 29, kr[0])
    c.fill_rect(39, 28, 42, 29, kr[0])

    c.save("jp-j13-yakiniku-meat-cs")


# ==============================================================================
# 8. jp-j13-yakitori-smoke-fn (48x48, 3x3, Class A)
# Weathered back-alley yakitori tavern wall fitted with a greasy galvanized
# metal exhaust duct, whirring box fan and faint wisps of savory smoke.
# ==============================================================================
def gen_yakitori_smoke_fn() -> None:
    c = Canvas(48, 48)
    kw = P["kawara"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dkw = P["darkwood"]
    st = P["steel"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    ch = P["cha"]
    or_ = P["orange"]
    yl = P["yellow"]
    cn = P["concrete"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Class A Deep 7px Orthographic 3/4 Tavern Roof Eave & Wall Coping (x=3..44, y=3..9)
    c.fill_rect(3, 3, 44, 10, kw[0])
    for x in range(4, 44):
        rib = (x % 4 == 0)
        for y in range(4, 8):
            if rib:
                col = kw[2]
            else:
                col = kw[5] if y <= 5 else kw[4]
            c.set(x, y, col)
    c.hline(4, 43, 8, kw[6])            # crisp 1px front eave tile lip highlight
    c.hline(4, 43, 9, dkw[1])           # 1px dark timber rafter beam
    c.hline(4, 43, 10, kr[0])           # deep eave overhang shadow onto wall

    # 3. Weathered Back-Alley Izakaya Plaster & Charred-Cedar Yakisugi Wall (x=4..43, y=11..44)
    c.fill_rect(4, 11, 43, 44, kr[0])
    # Upper aged cream-tan stucco plaster wall (y=11..29) with warm yakitori grease patina!
    for y in range(11, 30):
        for x in range(5, 43):
            col = cr[4] if (x + y < 44) else cr[3]
            if (x * 5 + y * 3) % 13 == 0:
                col = cr[2]
            # Realistic smoky amber-brown grease halo around the exhaust fan (x=6..25, y=12..29)
            if 6 <= x <= 25 and 12 <= y <= 29:
                dist = abs(x - 15) + abs(y - 21)
                if dist <= 11:
                    col = ch[4] if (x + y) % 2 == 0 else cr[2]
                if dist <= 8:
                    col = ch[3]
            c.set(x, y, col)
    c.vline(5, 11, 29, cr[5])           # left plaster corner highlight

    # Horizontal timber waist rail at y=30
    c.hline(5, 42, 30, dkw[3])
    c.hline(5, 42, 31, dkw[1])

    # Lower Charred-Cedar Vertical Siding ("焼き杉" yakisugi, y=32..41)
    for x in range(5, 43):
        if x % 3 == 0:
            col = dkw[1]
        elif x % 3 == 1:
            col = dkw[3]
        else:
            col = wd[2]
        c.vline(x, 32, 41, col)

    # Concrete alley foundation curb plinth (y=42..44)
    c.fill_rect(5, 42, 42, 44, cn[2])
    c.hline(5, 42, 42, cn[4])

    # 4. Left Side: Protruding Greasy Square Galvanized Box Exhaust Fan ("換気扇", x=7..23, y=13..28)
    # 3px 3/4 Top Metal Hood Ledge of Fan Box (y=13..15)
    c.fill_rect(7, 13, 23, 28, kr[0])
    c.hline(8, 22, 13, st[4])
    c.hline(8, 22, 14, ch[4])           # amber grease film on top hood ledge!
    c.hline(8, 22, 15, st[5])           # front bezel edge

    # Square Metal Fan Frame (x=8..22, y=16..27)
    c.fill_rect(8, 16, 22, 27, st[3])
    c.vline(8, 16, 27, st[4])
    c.vline(22, 16, 27, ch[2])          # grease-stained right frame edge
    c.hline(8, 22, 27, ch[2])

    # Deep Circular Dark Exhaust Tunnel & 4 Whirring Sooty Propeller Blades (cx=15, cy=21.5, r=5.5)
    c.fill_ellipse(15.0, 21.5, 5.6, 5.2, kr[0])
    c.fill_ellipse(15.0, 21.5, 4.6, 4.3, kr[1])
    # Four curved fan blades + motion gleam arcs!
    # Top-left blade
    c.fill_rect(12, 18, 14, 20, st[4])
    c.set(12, 18, st[6])
    # Top-right blade
    c.fill_rect(16, 18, 18, 20, ch[4])  # amber tare-smoke patina on blade
    c.set(18, 19, st[4])
    # Bottom-right blade
    c.fill_rect(16, 23, 18, 25, st[3])
    c.set(17, 25, ib[5])
    # Bottom-left blade
    c.fill_rect(12, 23, 14, 25, st[4])
    c.set(11, 22, cw[5])                # whirring air motion glint
    c.set(19, 21, cw[5])
    # Central motor hub cap
    c.fill_rect(14, 21, 16, 22, st[5])
    c.set(14, 21, wh[6])

    # Authentic amber-brown grease drip streaks below fan frame onto wall (y=29..33)
    c.vline(10, 29, 31, ch[2])
    c.vline(15, 29, 33, dkw[2])
    c.vline(19, 29, 32, ch[2])

    # 5. Right Side: Heavy Galvanized Sheet-Metal Vertical Exhaust Duct & Conical Rain Hood (x=27..40, y=2..37)
    # Wall exit hole & 90-degree elbow bend at bottom of duct (x=28..38, y=30..37)
    c.fill_rect(27, 30, 38, 37, st[0])
    c.fill_rect(28, 31, 37, 36, st[3])
    c.hline(28, 36, 31, st[4])
    c.hline(29, 37, 36, ch[2])          # grease stain under duct elbow

    # Vertical Cylindrical Galvanized Exhaust Pipe rising past roof eave! (x=29..37, y=6..31)
    for y in range(6, 32):
        c.set(29, y, st[0])
        c.set(30, y, st[4])
        c.set(31, y, st[6])             # crisp left-center metallic cylinder highlight
        c.set(32, y, st[5])
        c.set(33, y, st[4])
        c.set(34, y, st[3])
        c.set(35, y, st[2])
        c.set(36, y, st[1])
        c.set(37, y, st[0])
    # Riveted duct collar seams & rusty wall mounting brackets (y=13, 20, 27)
    for by in (13, 20, 27):
        c.hline(28, 38, by, st[1])
        c.hline(29, 36, by + 1, st[5])
        c.set(28, by + 1, or_[2])       # rust-patina wall bracket bolt
        c.set(38, by + 1, or_[2])

    # Conical 3/4 Galvanized Rain-Cap Hood atop Exhaust Chimney (x=27..39, y=1..6)
    c.fill_rect(31, 1, 35, 2, st[5])
    c.hline(29, 37, 2, st[6])
    c.hline(27, 39, 3, st[5])
    c.hline(27, 39, 4, st[3])
    c.hline(28, 38, 5, kr[0])           # open dark exhaust gap beneath rain cap

    # 6. Faint Savory Yakitori Smoke Wisps (100% binary alpha=255 pixel clusters!)
    # Drifting up-left from the whirring box fan:
    fan_smoke = [
        (6, 17, cw[5]), (5, 16, cw[5]), (6, 16, wh[6]), (4, 15, ib[6]),
        (5, 14, cw[4]), (3, 13, ib[5]), (9, 12, cw[5]), (8, 11, wh[5]), (7, 10, ib[6]),
    ]
    # Drifting up-right from under the chimney rain-cap:
    duct_smoke = [
        (40, 4, cw[5]), (41, 4, wh[6]), (41, 3, cw[5]), (42, 3, ib[6]),
        (43, 2, cw[4]), (44, 1, ib[6]), (26, 3, cw[5]), (25, 2, ib[6]),
    ]
    for sx, sy, scol in fan_smoke + duct_smoke:
        c.set(sx, sy, scol)

    # 7. Back-Alley Ground Detail: Stacked Yellow Plastic Beer Crate at Wall Base (x=7..16, y=37..44)
    _draw_top_plane(c, 7, 37, 16, 40, yl[1], yl[3], yl[4], yl[5], wh[6], yl[2])
    c.fill_rect(7, 41, 16, 44, yl[1])
    c.fill_rect(8, 41, 15, 43, yl[3])
    c.fill_rect(9, 42, 11, 42, kr[1])
    c.fill_rect(13, 42, 14, 42, kr[1])

    c.save("jp-j13-yakitori-smoke-fn")


# ==============================================================================
# 9. jp-j13-izakaya-sign-lamp (32x48, 2x3, Class A)
# 'やきとり' 빨간 초롱 스탠드와 칠판 — Yakitori alley entrance stand combining a
# glowing red cylindrical lantern and handwritten daily skewer special chalkboard.
# ==============================================================================
def gen_izakaya_sign_lamp() -> None:
    c = Canvas(32, 48)
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    gr = P["green"]
    pk = P["pink"]
    md = P["midori"]
    sn = P["stone"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 43, 28, 46, pv[0], pv[1])

    # 2. Class A 6px Orthographic 3/4 Shingled Wood Shelter Roof Cap atop Stand (x=4..27, y=2..7)
    c.fill_rect(4, 2, 27, 7, dkw[0])
    # Dark kawara roof tiles on 3/4 top slope (y=3..5) + warm cedar fascia trim (y=6)
    for x in range(5, 27):
        is_rib = (x % 3 == 0)
        c.set(x, 3, kw[3] if is_rib else kw[5])
        c.set(x, 4, kw[2] if is_rib else kw[4])
        c.set(x, 5, kw[2] if is_rib else kw[3])
    c.hline(5, 26, 6, cd[5])            # warm cedar eave trim highlight
    c.hline(5, 26, 7, dkw[1])           # eave overhang shadow

    # 3. Main Dark-Cedar Vertical Timber Stand Frame & Weighted Feet (x=5..26, y=8..45)
    # Right main vertical support post (x=23..25, y=8..44) & Left lower support post (x=6..8, y=26..44)
    c.fill_rect(23, 8, 25, 44, dkw[0])
    c.vline(24, 8, 43, wd[4])
    c.vline(23, 8, 43, cd[4])
    # Angled wooden brace under roof on right (x=20..22, y=8..10)
    c.line(20, 8, 22, 10, wd[3])

    # Small vertical cedar "営業中" (Open) wooden tag hanging on right post (x=21..25, y=13..21)
    c.fill_rect(21, 13, 25, 21, dkw[0])
    c.fill_rect(22, 14, 24, 20, cr[6])
    c.set(23, 15, rd[3])
    c.set(23, 17, kr[0])
    c.set(23, 19, kr[0])

    # 4. Glowing Red Cylindrical "やきとり" Akachochin Lantern (x=5..19, y=8..25)
    # Hanging iron hook at x=12, y=8 + black lacquered top lantern cap (x=8..16, y=8..9)
    c.fill_rect(8, 8, 16, 9, kr[0])
    c.hline(9, 15, 9, kr[3])

    # Plump Cylindrical Red Paper Lantern Body (x=5..19, y=10..23)
    for y in range(10, 24):
        inset = 1 if y in (10, 23) else 0
        xl = 5 + inset
        xr = 19 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = rd[0]
            else:
                # Warm incandescent center glow shifted slightly left!
                dist_x = abs(x - 11.5)
                if dist_x <= 2.0 and 11 <= y <= 22:
                    col = or_[5]
                elif dist_x <= 4.0:
                    col = rd[4]
                elif x < 12:
                    col = rd[3]
                else:
                    col = rd[2]
                # Horizontal bamboo lantern ribs every 3px
                if y in (13, 16, 19, 22) and dist_x > 2.0:
                    col = rd[2] if col in (rd[4], rd[3]) else rd[1]
            c.set(x, y, col)

    # Crisp Vertical Black Brush Calligraphy "やきとり" (4 distinct hiragana blocks down x=10..13, y=11..22!)
    c.fill_rect(10, 11, 13, 22, or_[5])
    c.vline(11, 11, 22, yl[5])          # bright warm paper glow behind brush ink
    # "や" (y=11..12)
    c.set(10, 11, kr[0])
    c.set(11, 11, kr[0])
    c.set(12, 11, kr[0])
    c.set(11, 12, kr[0])
    # "き" (y=14..15)
    c.set(10, 14, kr[0])
    c.set(12, 14, kr[0])
    c.set(11, 15, kr[0])
    # "と" (y=17..18)
    c.set(11, 17, kr[0])
    c.set(10, 18, kr[0])
    c.set(12, 18, kr[0])
    # "り" (y=20..22)
    c.vline(10, 20, 21, kr[0])
    c.vline(12, 20, 22, kr[0])

    # Bottom Black Lacquered Lantern Cap & Golden Tassel (x=8..16, y=24..25)
    c.fill_rect(8, 24, 16, 25, kr[0])
    c.hline(9, 15, 24, kr[3])
    c.set(12, 26, yl[4])

    # 5. Lower Handwritten Daily Skewer Specials Chalkboard ("本日のおすすめ", x=5..26, y=27..42)
    # 3px 3/4 Cedar Frame Top Ledge of Chalkboard (y=27..29)
    c.fill_rect(5, 27, 26, 42, dkw[0])
    c.hline(6, 25, 27, cd[5])
    c.hline(6, 25, 28, cd[6])           # bright front bevel of cedar frame
    c.vline(6, 28, 41, cd[4])
    c.vline(25, 28, 41, wd[3])
    c.hline(6, 25, 41, cd[4])           # bottom chalk tray ledge!

    # Dark Slate-Green Chalkboard Surface (x=7..24, y=29..40)
    c.fill_rect(7, 29, 24, 40, md[0])
    c.vline(7, 29, 40, kr[1])

    # Colorful Handwritten Chalk Menu Art inside Board!
    # Top Yellow/Pink Chalk Header Banner ("名物! 炭火串", y=30..31)
    c.hline(8, 15, 30, yl[5])
    c.hline(17, 22, 30, pk[4])
    # Cute Chalk Skewer Illustration on Left (x=8..12, y=33..38): chicken + green leek on skewer!
    c.line(8, 38, 12, 34, cr[5])
    c.fill_rect(10, 34, 11, 35, or_[4])
    c.set(9, 36, gr[5])
    c.fill_rect(9, 37, 10, 37, or_[5])
    # Three Handwritten White Chalk Menu Lines + Yellow Chalk Yen Prices on Right (x=14..23, y=33, 36, 39)
    for my in (33, 36, 39):
        c.hline(14, 18, my, wh[6])
        c.set(16, my, md[0])            # word break so it reads like neat Japanese script
        c.hline(20, 23, my, yl[4])      # yellow price "150" / "180"
        c.set(21, my, md[0])

    # Tiny pink & white chalk sticks resting on bottom cedar ledge (y=41)
    c.hline(10, 11, 41, wh[6])
    c.set(14, 41, pk[5])
    c.set(18, 41, yl[5])

    # 6. Sturdy Wooden Cross-Feet & Grey Stone Wind-Ballast Block at Base (y=43..45)
    c.fill_rect(4, 43, 10, 45, dkw[1])
    c.hline(5, 9, 43, cd[4])
    c.fill_rect(21, 43, 27, 45, dkw[1])
    c.hline(22, 26, 43, cd[4])
    # Heavy grey concrete/stone weight block resting on crossbar between feet (x=12..19, y=43..45)
    c.fill_rect(12, 43, 19, 45, sn[1])
    c.fill_rect(13, 43, 18, 44, sn[4])
    c.hline(13, 18, 43, sn[5])

    c.save("jp-j13-izakaya-sign-lamp")


# ==============================================================================
# 10. jp-j13-motsunabe-table (48x32, 3x2, Class B)
# Low Japanese izakaya table with a portable gas stove simmering a brimming
# steel hotpot of cabbage, chives and tofu with ladles and bowls. NO people!
# ==============================================================================
def gen_motsunabe_table() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dkw = P["darkwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow (low zataku table + flanking unmanned zabuton cushions)
    c.shadow_rect(2, 24, 45, 29, pv[0], pv[1])

    # 2. Two Unmanned Indigo Floor Cushions ("座布団" zabuton) tucked neatly at Left & Right!
    # Left Zabuton (x=1..7, y=16..24) — 3/4 low square floor pillow with white center tuft
    c.fill_rect(1, 16, 7, 24, nv[0])
    c.fill_rect(2, 17, 6, 21, nv[3])
    c.hline(2, 6, 17, nv[4])
    c.hline(2, 6, 22, nv[2])            # plump 2px cushion front thickness!
    c.hline(2, 6, 23, nv[1])
    c.set(4, 19, wh[6])                 # traditional corner/center stitch tuft

    # Right Zabuton (x=40..46, y=16..24)
    c.fill_rect(40, 16, 46, 24, nv[0])
    c.fill_rect(41, 17, 45, 21, nv[3])
    c.hline(41, 45, 17, nv[4])
    c.hline(41, 45, 22, nv[2])
    c.hline(41, 45, 23, nv[1])
    c.set(43, 19, wh[6])

    # 3. Low Japanese Izakaya Lacquered Wooden Zataku Table (x=7..40, y=8..27)
    # Spacious 12px-Deep Orthographic 3/4 Tabletop (y=8..19)
    _draw_top_plane(c, 7, 8, 40, 20, dkw[0], wd[2], wd[3], wd[4], cd[5], dkw[1], grain=True)
    # Carved horizontal apron & short sturdy low-table legs (y=21..27 — unmistakably a low zataku!)
    c.fill_rect(8, 21, 39, 22, dkw[2])
    c.hline(9, 38, 21, wd[3])
    # Short curved front & back legs (only 5px tall: y=23..27)
    c.fill_rect(9, 23, 11, 27, dkw[0])
    c.vline(10, 23, 26, wd[3])
    c.fill_rect(36, 23, 38, 27, dkw[0])
    c.vline(37, 23, 26, dkw[2])
    # Subtle rear leg bottoms peeking at y=24..25
    c.fill_rect(13, 23, 14, 25, dkw[1])
    c.fill_rect(33, 23, 34, 25, dkw[1])

    # 4. Portable Tabletop Cassette Gas Stove ("カセットコンロ", x=17..30, y=10..17)
    c.fill_rect(17, 11, 30, 17, kr[0])
    c.fill_rect(18, 12, 26, 16, rd[2])  # classic burgundy-red izakaya portable gas burner!
    c.fill_rect(27, 11, 29, 16, st[4])  # rounded brushed-steel butane canister cover on right
    c.vline(28, 11, 16, st[6])
    c.set(28, 16, kr[1])                # ignition dial knob
    # Bright blue gas flame ring glowing beneath the hotpot! (x=20..25, y=14)
    for fx in (20, 22, 24):
        c.set(fx, 14, gl[6])
        c.set(fx + 1, 14, bl[4])

    # 5. Brimming Two-Handled Stainless Hakata Motsunabe Hotpot ("もつ鍋", x=16..31, y=4..14)
    # Side stainless loop handles at x=15..16 and x=31..32, y=8..10
    c.fill_rect(15, 8, 16, 10, st[4])
    c.set(15, 8, wh[6])
    c.fill_rect(31, 8, 32, 10, st[3])
    c.set(32, 8, st[5])

    # Shallow Stainless-Steel Nabe Pot Body (x=17..30, y=9..13)
    c.fill_rect(17, 8, 30, 13, st[0])
    c.fill_rect(18, 10, 29, 12, st[4])
    c.hline(18, 24, 11, st[6])          # bright metallic pot belly reflection
    c.hline(25, 29, 11, st[3])

    # Brimming Simmering Hotpot Mound (cx=23.5, cy=8.0, rx=6.5, ry=3.5 -> y=4..11!)
    # Outer stainless pot rim & rich golden soy-miso broth ring
    c.fill_ellipse(23.5, 8.2, 6.6, 3.2, st[5])
    c.fill_ellipse(23.5, 8.2, 5.8, 2.6, or_[4])     # simmering golden broth

    # Hearty Mounded Ingredients: Pale Cabbage, White Tofu, Plump Motsu & Iconic Green Chive Crown!
    # Left & Bottom perimeter: tender boiled cabbage & plump pink-cream beef offal (motsu)
    for px, py, pcol in (
        (19, 8, cr[6]), (20, 9, cr[5]), (19, 9, gr[5]),
        (21, 9, pk[5]), (22, 10, cr[6]), (23, 10, pk[4]),
        (27, 8, wh[6]), (28, 8, cr[5]), (27, 9, wh[6]), (26, 9, cr[4]),  # white tofu cubes
        (20, 7, pk[5]), (27, 7, cr[6]),
    ):
        c.set(px, py, pcol)

    # Iconic Hakata Motsunabe Mountain Crown of Fresh Green Garlic Chives ("ニラ", x=20..26, y=5..8)!
    c.fill_rect(21, 5, 26, 8, gr[3])
    c.hline(20, 26, 7, gr[4])
    c.hline(21, 25, 6, gr[5])
    c.hline(22, 25, 5, gr[4])
    # Sliced white garlic chips & bright red takanotsume chili pepper rings atop the chives!
    c.set(22, 6, wh[6])
    c.set(24, 6, wh[6])
    c.set(23, 5, rd[4])                 # red chili ring 1
    c.set(25, 7, rd[4])                 # red chili ring 2

    # Savory white steam wisps curling above hotpot (y=2..4)
    c.set(21, 3, cw[5])
    c.set(22, 2, wh[6])
    c.set(26, 3, cw[5])
    c.set(25, 1, ib_col := P["ibushi"][6])

    # 6. Surrounding Tabletop Bowls (Tonsui), Chopsticks & Silver Ladle (Strictly UNMANNED!)
    # Four White-and-Blue Ceramic Tonsui Individual Bowls + Wooden Chopsticks
    bowls = [
        (9, 9, True),       # back-left bowl
        (35, 9, False),     # back-right bowl
        (9, 15, True),      # front-left bowl (filled with broth & veggies!)
        (35, 15, False),    # front-right bowl
    ]
    for bx, by, has_food in bowls:
        c.fill_rect(bx, by, bx + 3, by + 2, bl[2])
        c.fill_rect(bx + 1, by, bx + 2, by + 1, wh[6])
        c.set(bx, by, wh[6])
        if has_food:
            c.set(bx + 1, by, or_[4])
            c.set(bx + 2, by, gr[4])

    # Pairs of pale cedar chopsticks beside front bowls (y=18)
    c.hline(9, 13, 18, cr[5])
    c.hline(34, 38, 18, cr[5])

    # Stainless Soup Ladle ("お玉") resting on a small white saucer on right-center (x=31..34, y=13..17)
    c.fill_rect(31, 15, 33, 17, cw[4])
    c.fill_rect(31, 15, 32, 16, st[6])  # shiny ladle bowl
    c.line(32, 15, 34, 13, st[5])       # angled ladle handle

    c.save("jp-j13-motsunabe-table")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-yakitori-grill-lg", 4, 2, "B"),
    ("jp-j13-yakitori-skewer-c", 3, 2, "B"),
    ("jp-j13-yakitori-stand-tb", 3, 2, "B"),
    ("jp-j13-robata-hearth-cnt", 4, 2, "B"),
    ("jp-j13-charcoal-bincho", 2, 2, "B"),
    ("jp-j13-yakiniku-table-gr", 4, 2, "B"),
    ("jp-j13-yakiniku-meat-cs", 3, 2, "B"),
    ("jp-j13-yakitori-smoke-fn", 3, 3, "A"),
    ("jp-j13-izakaya-sign-lamp", 2, 3, "A"),
    ("jp-j13-motsunabe-table", 3, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J13 Ramen, Izakaya, Sushi & Teppan - Batch j13_b04 Yakitori, Robata & Yakiniku (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (280 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_yakitori_grill_lg()
    gen_yakitori_skewer_c()
    gen_yakitori_stand_tb()
    gen_robata_hearth_cnt()
    gen_charcoal_bincho()
    gen_yakiniku_table_gr()
    gen_yakiniku_meat_cs()
    gen_yakitori_smoke_fn()
    gen_izakaya_sign_lamp()
    gen_motsunabe_table()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
