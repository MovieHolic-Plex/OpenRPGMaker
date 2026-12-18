#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b03
(심야 이자카야·아카초친·사케·생맥주 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned izakaya bar counter, horigotatsu banquet table,
    outdoor beer-crate table, and akachochin noren entrance!)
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


def _draw_beer_mug(c: Canvas, x: int, y_top: int, handle_right: bool = True, filled: bool = True) -> None:
    """
    Draws a crisp 4x6px Japanese draft beer jokki mug with side glass handle.
    x..x+3 = mug body, y_top..y_top+5 = foam/rim down to thick glass base.
    """
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    cw = P["coolwhite"]
    st = P["steel"]

    hx = x + 4 if handle_right else x - 1
    # Side glass loop handle
    c.set(hx, y_top + 2, cw[5])
    c.set(hx, y_top + 3, gl[5])
    c.set(hx, y_top + 4, st[4])

    if filled:
        # Fluffy overflowing white draft foam head (2px)
        c.hline(x, x + 3, y_top, wh[6])
        c.set(x + 3, y_top, cr[6])
        c.hline(x, x + 3, y_top + 1, wh[6])
        c.set(x + 2, y_top + 1, cr[5])
        c.set(x + 3, y_top + 1, cw[4])
        # Golden-amber sparkling beer body (3px)
        for by in range(y_top + 2, y_top + 5):
            c.set(x, by, yl[5])       # top-left lit glass edge
            c.set(x + 1, by, yl[4])   # bright golden lager
            c.set(x + 2, by, or_[4])  # rich amber core
            c.set(x + 3, by, or_[2])  # shaded right glass edge
        c.set(x + 1, y_top + 3, wh[6])  # sparkling carbonation glint
    else:
        # Chilled frosty empty glass mug
        c.hline(x, x + 3, y_top, wh[6])
        for by in range(y_top + 1, y_top + 5):
            c.set(x, by, wh[6])
            c.set(x + 1, by, gl[6])
            c.set(x + 2, by, gl[5])
            c.set(x + 3, by, gl[3])
        c.set(x + 1, y_top + 2, wh[6])

    # Thick heavy glass mug bottom base
    c.hline(x, x + 3, y_top + 5, cw[4])
    c.set(x, y_top + 5, wh[6])
    c.set(x + 3, y_top + 5, st[3])


# ==============================================================================
# 1. jp-j13-izakaya-counter-w (64x32, 4x2, Class B)
# Unmanned warm aged-cedar Japanese izakaya bar counter with glowing wood stools,
# frothy golden draft beer mugs, edamame bowl and small plates. NO people!
# ==============================================================================
def gen_izakaya_counter_w() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under aged-cedar bar counter & 3 glowing wood stools
    c.shadow_rect(3, 22, 61, 26, pv[0], pv[1])
    for sx in (13, 32, 51):
        c.shadow_rect(sx - 4, 27, sx + 5, 30, pv[0], pv[1])

    # 2. Main Aged-Cedar Izakaya Bar Counter Body (x=2..61, y=5..25)
    # Deep 3/4 Warm Aged-Cedar Live-Edge Slab Countertop (x=2..61, y=5..14: 10px deep!)
    _draw_top_plane(c, 2, 5, 61, 14, dw[0], wd[4], cd[4], cd[5], cd[6], dw[1], grain=True)
    # Rich warm amber honey wood-grain streaks across aged cedar slab
    for gy, gx1, gx2, gcol in (
        (7, 8, 22, fw[4]),
        (9, 26, 44, fw[4]),
        (11, 12, 33, ch[5]),
        (11, 45, 58, fw[5]),
        (13, 4, 59, cr[5]),  # glowing live-edge front bevel highlight
    ):
        c.hline(gx1, gx2, gy, gcol)

    # Front vertical aged-cedar plank apron with warm under-counter lantern glow strip (y=15..25)
    c.fill_rect(3, 15, 60, 23, wd[3])
    c.stroke_rect(3, 15, 60, 25, dw[0])
    # Warm amber indirect under-counter light washing down top of cedar planks!
    c.hline(4, 59, 15, or_[4])
    c.hline(4, 59, 16, fw[4])
    for vx in range(5, 59, 4):
        c.vline(vx, 16, 22, cd[4])
        c.vline(vx + 1, 17, 22, wd[4])
        c.vline(vx + 3, 15, 22, dw[1])
    # Recessed dark-cedar toe-kick & brass/iron foot rail
    c.fill_rect(4, 23, 59, 24, dw[1])
    c.hline(6, 57, 22, dw[0])

    # 3. Back-Edge Izakaya Condiment Caddies, Chopstick Box & Sake Set (y=2..9)
    # Left back: Dark wooden condiment caddy (red-cap soy, shichimi chili shaker, toothpick jar)
    c.fill_rect(5, 4, 11, 8, dw[2])
    c.stroke_rect(5, 4, 11, 8, dw[0])
    c.fill_rect(6, 2, 7, 6, kr[1])   # shoyu bottle
    c.hline(6, 7, 2, rd[3])
    c.fill_rect(9, 3, 10, 6, rd[4])  # shichimi spice tube
    c.set(9, 3, kr[0])

    # Center-right back: Wooden hashi-ire chopstick box & napkin holder (x=37..44, y=4..8)
    c.fill_rect(37, 5, 43, 8, wd[3])
    c.stroke_rect(37, 5, 43, 8, dw[0])
    c.hline(38, 42, 6, cr[5])  # bamboo disposable chopsticks inside!
    c.hline(38, 42, 5, cd[5])

    # Far-right back: Ceramic white-blue sake tokkuri flask & two ochoko cups (x=53..59, y=3..9)
    c.fill_rect(55, 4, 57, 8, wh[6])
    c.hline(55, 57, 6, bl[3])  # blue indigo ceramic band
    c.set(56, 3, wh[5])        # narrow flared tokkuri spout
    c.fill_rect(53, 7, 54, 8, wh[6])
    c.set(53, 7, bl[4])
    c.fill_rect(58, 7, 59, 8, wh[6])
    c.set(58, 7, bl[4])

    # 4. Unmanned Izakaya Drinks & Otsumami Appetizers Spread Across Cedar Bar!
    # Two Frothy Golden Draft Beer Mugs (Nama-Biiru!) on Left & Center-Right
    _draw_beer_mug(c, 13, 5, handle_right=True, filled=True)
    _draw_beer_mug(c, 19, 6, handle_right=True, filled=True)
    _draw_beer_mug(c, 46, 5, handle_right=False, filled=True)

    # Plump Mound of Bright Green Salted Edamame in a Dark Ceramic Bowl (x=25..31, y=7..11)
    c.fill_ellipse(28.0, 10.0, 3.4, 1.8, dw[0])
    c.fill_ellipse(28.0, 9.4, 3.2, 1.6, kr[2])
    for ex, ey, ecol in (
        (26, 8, fl[5]), (27, 8, gr[5]), (28, 7, fl[6]), (29, 8, gr[4]), (30, 8, fl[5]),
        (27, 9, fl[4]), (28, 9, fl[6]), (29, 9, gr[5]), (28, 8, wh[6]),  # sea-salt crystal glint!
    ):
        c.set(ex, ey, ecol)

    # Small Otoshi / Dashimaki Tamago & Yakitori Ceramic Plates (x=32..36 & x=39..43, y=9..12)
    # Plate 1: Golden rolled omelet (dashimaki tamago) with grated daikon on dark-blue plate
    c.fill_rect(32, 9, 36, 11, bl[2])
    c.hline(32, 36, 11, bl[1])
    c.fill_rect(33, 9, 35, 10, yl[5])
    c.set(35, 9, wh[6])  # grated daikon oroshi dot

    # Plate 2: Two glazed yakitori chicken skewers on cream ceramic rectangular dish
    c.fill_rect(38, 10, 43, 12, cr[6])
    c.hline(38, 43, 12, cd[3])
    c.hline(39, 42, 10, or_[3])
    c.hline(39, 42, 11, ch[3])
    c.set(40, 10, gr[4])  # charred green negi scallion piece
    c.set(42, 11, cd[6])  # bamboo skewer tip

    # Three guest cedar coasters / small sharing torizara plates aligned with the 3 stools (NO people!)
    for px in (9, 28, 50):
        c.fill_rect(px, 11, px + 2, 12, cr[6])
        c.set(px + 1, 11, wh[6])

    # 5. Three Glowing Warm-Wood Izakaya Bar Stools Tucked in Front (cx=13, 32, 51)
    for sx in (13, 32, 51):
        # 5px deep 3/4 warm honey-cedar stool seat top (y=18..23)
        _draw_top_plane(c, sx - 4, 18, sx + 4, 23, dw[0], cd[4], fw[4], cd[5], cr[5], wd[2], grain=False)
        # Depth-staggered wooden legs (back legs darker & shorter y=24..27, front legs warm lit y=24..29)
        c.vline(sx - 1, 24, 27, wd[2])
        c.vline(sx + 1, 24, 27, wd[2])
        c.fill_rect(sx - 3, 24, sx - 2, 29, cd[4])
        c.vline(sx - 4, 24, 29, dw[0])
        c.fill_rect(sx + 2, 24, sx + 3, 29, fw[3])
        c.vline(sx + 4, 24, 29, dw[0])
        # Horizontal wooden foot stretcher bar
        c.hline(sx - 2, sx + 2, 26, cd[5])
        c.hline(sx - 2, sx + 2, 27, dw[0])

    c.save("jp-j13-izakaya-counter-w")


# ==============================================================================
# 2. jp-j13-izakaya-sake-wall (64x48, 4x3, Class A)
# Dark-wood backlit Japanese izakaya liquor shelving crammed with 1.8L green and
# amber glass nihonshu sake and shochu bottles with white brush labels.
# ==============================================================================
def gen_izakaya_sake_wall() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    ch = P["cha"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    md = P["midori"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 43, 60, 46, pv[0], pv[1])

    # 2. Class A 3/4 Deep Dark-Wood Top Crown Cornice (x=2..61, y=2..8: 7px deep!)
    _draw_top_plane(c, 2, 2, 61, 8, dw[0], dw[3], wd[3], wd[4], cd[4], dw[1], grain=True)

    # 3. Main Dark-Wood Liquor Shelving Cabinet Body (x=2..61, y=9..44)
    c.fill_rect(2, 9, 61, 44, dw[0])
    # Outer vertical dark-cedar pillars (x=3..4 & x=59..60) + two interior bay dividers (x=21..22 & x=41..42)
    for px, lit in ((3, wd[3]), (21, wd[3]), (41, wd[3]), (59, dw[3])):
        c.fill_rect(px, 9, px + 1, 43, dw[2])
        c.vline(px, 9, 43, lit)

    # Horizontal wooden shelf beams: top soffit (y=9), mid shelf (y=22..23), lower counter shelf (y=35..36)
    c.hline(3, 60, 9, dw[2])
    for sy in (22, 35):
        c.hline(4, 59, sy, cd[4])      # lit 3/4 shelf top edge
        c.hline(4, 59, sy + 1, dw[1])  # shelf front face

    # 4. Lower Storage Base Cabinet (y=37..44): Slatted Hikido Sliding Doors & Stacked Masu Sake Cups
    for bx1, bx2 in ((5, 20), (23, 40), (43, 58)):
        c.fill_rect(bx1, 37, bx2, 43, dw[1])
        c.stroke_rect(bx1, 37, bx2, 43, dw[0])
        for sx in range(bx1 + 1, bx2, 2):
            c.vline(sx, 38, 42, wd[3] if sx < (bx1 + bx2) // 2 else dw[3])
        # Recessed brass/wood sliding door pull
        mid_x = (bx1 + bx2) // 2
        c.vline(mid_x, 37, 43, dw[0])
        c.set(mid_x - 2, 40, yl[3])
        c.set(mid_x + 2, 40, yl[3])
    c.hline(3, 60, 44, dw[0])

    # 5. Backlit Amber-Gold Shelf Niches & 24 Crammed 1.8L Isshobin Sake/Shochu Bottles!
    bays = [(5, 20), (23, 40), (43, 58)]
    shelves = [(10, 21), (24, 34)]

    def draw_isshobin(bx: int, y_bot: int, glass_kind: str, cap_col: RGBA, seal_red: bool) -> None:
        """
        Draws an iconic 3px-wide x 11px-tall 1.8L Japanese Isshobin bottle (bx..bx+2, y_bot-10..y_bot)
        with foil cap, narrow neck, glass shoulder glint, and white brush-calligraphy label.
        """
        if glass_kind == "green":
            g_lt, g_md, g_dk = gr[4], gr[2], gr[0]
        elif glass_kind == "amber":
            g_lt, g_md, g_dk = or_[3], ch[3], dw[1]
        elif glass_kind == "cobalt":
            g_lt, g_md, g_dk = bl[4], bl[2], nv[0]
        elif glass_kind == "emerald":
            g_lt, g_md, g_dk = md[5], md[3], md[1]
        else:  # frosted clear ginjo / mugi shochu
            g_lt, g_md, g_dk = wh[6], gl[5], gl[3]

        # Foil capsule cap & narrow bottle neck (3px tall: y_bot-10..y_bot-8)
        c.set(bx + 1, y_bot - 10, cap_col)
        c.set(bx + 1, y_bot - 9, cap_col)
        c.set(bx + 1, y_bot - 8, g_md)
        # Sloped bottle shoulder (y_bot-7) with bright backlit glass highlight on left
        c.set(bx, y_bot - 7, g_lt)
        c.set(bx + 1, y_bot - 7, g_md)
        c.set(bx + 2, y_bot - 7, g_dk)
        c.set(bx, y_bot - 6, wh[6])  # crisp glass shoulder glint!
        c.set(bx + 1, y_bot - 6, g_md)
        c.set(bx + 2, y_bot - 6, g_dk)

        # Cylindrical lower bottle body (y_bot-5..y_bot)
        for by in range(y_bot - 5, y_bot + 1):
            c.set(bx, by, g_lt)
            c.set(bx + 1, by, g_md)
            c.set(bx + 2, by, g_dk)

        # Crisp White/Cream Washi Paper Brush-Calligraphy Label (y_bot-5..y_bot-1)
        lbl_hi = wh[6] if glass_kind != "clear" else cr[5]
        lbl_sh = cr[5] if glass_kind != "clear" else kn[3]
        for ly in range(y_bot - 5, y_bot):
            c.set(bx, ly, lbl_hi)
            c.set(bx + 1, ly, lbl_hi)
            c.set(bx + 2, ly, lbl_sh)
        # Vertical sumi-ink kanji calligraphy strokes + optional red hanko brewery seal!
        c.set(bx + 1, y_bot - 4, kr[0])
        c.set(bx + 1, y_bot - 3, kr[1])
        if seal_red:
            c.set(bx + 1, y_bot - 2, rd[3])
        else:
            c.set(bx, y_bot - 2, kr[0])

    # Bottle recipes across the 3 bays x 2 tiers (varied green, amber, cobalt, clear & emerald 1.8L bottles)
    specs = [
        # Upper Tier (y_bot = 21)
        [
            ("green", yl[5], True), ("amber", rd[3], False), ("green", wh[6], True), ("cobalt", yl[4], False),
        ],
        [
            ("amber", yl[5], True), ("clear", nv[2], True), ("green", rd[4], False), ("amber", wh[6], True),
        ],
        [
            ("emerald", yl[5], False), ("amber", rd[3], True), ("cobalt", wh[6], True), ("green", yl[4], True),
        ],
        # Lower Tier (y_bot = 34)
        [
            ("amber", wh[6], True), ("green", yl[5], False), ("clear", rd[3], True), ("amber", yl[4], True),
        ],
        [
            ("green", rd[3], True), ("cobalt", yl[5], True), ("amber", kr[1], False), ("emerald", wh[6], True),
        ],
        [
            ("amber", yl[4], False), ("green", wh[6], True), ("amber", rd[4], True), ("clear", yl[5], False),
        ],
    ]

    spec_idx = 0
    for sy1, sy2 in shelves:
        for bx1, bx2 in bays:
            # Warm golden-amber LED/lantern backlight glowing inside each dark-wood shelf niche!
            for ny in range(sy1, sy2 + 1):
                if ny == sy1:
                    bg = yl[5]  # warm recessed LED strip under shelf soffit
                elif ny <= sy1 + 2:
                    bg = cr[5]
                elif ny <= sy1 + 5:
                    bg = fw[5]
                else:
                    bg = wd[3]
                c.hline(bx1, bx2, ny, bg)

            # Place 4 crammed 1.8L isshobin bottles inside the bay
            bay_bottles = specs[spec_idx]
            spec_idx += 1
            xs = [bx1 + 1, bx1 + 5, bx1 + 9, bx1 + 13]
            if bx2 - bx1 >= 17:
                xs = [bx1 + 1, bx1 + 5, bx1 + 10, bx1 + 14]
            for (g_kind, cap_c, has_red), bot_x in zip(bay_bottles, xs):
                draw_isshobin(bot_x, sy2, g_kind, cap_c, has_red)

    # Small cedar wooden masu sake box accent sitting neatly on center shelf divider ledge (x=21..22)
    c.fill_rect(20, 33, 22, 34, cd[5])
    c.set(20, 33, cr[6])

    c.save("jp-j13-izakaya-sake-wall")


# ==============================================================================
# 3. jp-j13-izakaya-beer-tap (48x32, 3x2, Class B)
# Gleaming chrome Japanese izakaya twin-spout draft beer dispenser tower resting
# on a steel counter beside chilled glass beer mugs.
# ==============================================================================
def gen_izakaya_beer_tap() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 44, 30, pv[0], pv[1])

    # 2. Refrigerated Stainless-Steel Draft Kegerator Counter Base (x=3..44, y=10..28)
    # Deep 3/4 Brushed Stainless Countertop (x=3..44, y=10..17: 8px deep!)
    _draw_top_plane(c, 3, 10, 44, 17, st[0], st[3], st[4], st[5], cw[5], st[1], grain=False)
    # Subtle diagonal brushed-steel sheen on countertop
    c.line(7, 11, 12, 15, wh[6])
    c.line(35, 11, 39, 15, wh[6])

    # Front stainless chiller cabinet body (x=4..43, y=18..28)
    c.fill_rect(4, 18, 43, 26, st[3])
    c.stroke_rect(4, 18, 43, 28, st[0])
    c.hline(5, 42, 18, st[5])

    # Left compressor louver grille & green digital chill readout ('2°C')
    c.fill_rect(6, 19, 14, 25, st[2])
    for ly in (20, 22, 24):
        c.hline(7, 13, ly, st[0])
    c.fill_rect(8, 19, 11, 19, kr[0])
    c.set(9, 19, gr[4])   # chilled temp green LED
    c.set(10, 19, gr[5])

    # Twin brushed-steel kegerator doors (x=16..28 & x=29..41, y=19..25)
    c.vline(15, 18, 26, st[1])
    c.vline(28, 18, 26, st[0])
    c.vline(29, 18, 26, st[5])
    # Recessed vertical door handles
    c.vline(26, 20, 23, st[0])
    c.vline(27, 20, 23, st[5])
    c.vline(31, 20, 23, st[0])
    c.vline(32, 20, 23, st[5])
    # Dark rubber base kickplate (y=26..27)
    c.fill_rect(5, 26, 42, 27, kr[1])

    # 3. Perforated Stainless Drip Tray & Gleaming Chrome Twin-Spout Beer Tower (x=15..32, y=1..15)
    # Recessed slotted stainless drip grate on counter (x=15..32, y=12..15)
    c.fill_rect(15, 12, 32, 15, st[1])
    c.stroke_rect(15, 12, 32, 15, st[0])
    for gx in range(17, 31, 2):
        c.vline(gx, 13, 14, st[4])

    # Gleaming Chrome Twin-Spout Dispenser Tower Housing (x=18..29, y=4..13)
    # 4px 3/4 Chrome Top Cap (y=4..7) + Vertical Specular Chrome Column (y=8..13)
    c.fill_rect(18, 4, 29, 13, st[4])
    c.stroke_rect(18, 4, 29, 13, st[0])
    # 3/4 Top plane of chrome tower
    c.hline(19, 28, 5, cw[5])
    c.hline(19, 28, 6, st[5])
    c.hline(19, 28, 7, wh[6])  # front top chrome bevel
    # Bright vertical chrome cylinder reflection stripes
    c.vline(19, 8, 12, cw[5])
    c.vline(20, 8, 12, wh[6])
    c.vline(27, 8, 12, st[3])
    c.vline(28, 8, 12, st[2])
    # Golden Japanese Draft-Beer Brand Medallion on tower front (x=23..24, y=8..9)
    c.fill_rect(23, 8, 24, 9, yl[4])
    c.set(23, 8, yl[5])
    c.set(24, 9, rd[3])

    # Twin Vertical Draft Tap Handles & Forward Chrome Pouring Spouts (x=20..21 & x=26..27)
    # Left Tap Handle (x=20..21, y=1..4: Black Lager Lever with Brass Ferrule) + Spout (y=8..10)
    c.fill_rect(20, 1, 21, 3, kr[1])
    c.set(20, 1, kr[4])
    c.hline(20, 21, 4, yl[5])     # brass ferrule collar
    c.fill_rect(20, 8, 21, 9, st[6])
    c.set(20, 8, wh[6])
    c.set(20, 10, kr[0])          # dark precision pouring nozzle tip

    # Right Tap Handle (x=26..27, y=1..4: Gold Creamy-Foam Lever) + Spout (y=8..10)
    c.fill_rect(26, 1, 27, 3, yl[4])
    c.set(26, 1, yl[5])
    c.hline(26, 27, 4, st[6])
    c.fill_rect(26, 8, 27, 9, st[6])
    c.set(26, 8, wh[6])
    c.set(26, 10, kr[0])          # dark precision pouring nozzle tip

    # 4. Chilled Empty Frosted Mugs (Left) & Freshly Poured Golden Draft Jokki Mugs (Center & Right)!
    # Blue rubber glass-chill mat on left counter (x=5..14, y=12..15) holding 2 frosty empty chilled mugs
    c.fill_rect(5, 12, 14, 15, bl[2])
    c.hline(5, 14, 15, bl[0])
    _draw_beer_mug(c, 5, 7, handle_right=True, filled=False)
    _draw_beer_mug(c, 10, 9, handle_right=True, filled=False)

    # Freshly poured foaming golden beer mug resting on front-right of drip grate!
    _draw_beer_mug(c, 28, 9, handle_right=True, filled=True)

    # Two ready-to-serve frothy golden draft beer mugs on right stainless counter (x=35..43)
    _draw_beer_mug(c, 35, 7, handle_right=True, filled=True)
    _draw_beer_mug(c, 39, 9, handle_right=True, filled=True)

    c.save("jp-j13-izakaya-beer-tap")


# ==============================================================================
# 4. jp-j13-izakaya-horigotat (64x32, 4x2, Class B)
# Cozy sunken-floor Japanese izakaya group dining table spread with sashimi
# plate, karaage chicken, beer pitchers and warm cushions. NO people!
# ==============================================================================
def gen_izakaya_horigotat() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    sw = P["straw"]
    ms = P["moss"]
    nv = P["navy"]
    ak = P["aka"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow around raised tatami horigotatsu banquette platform
    c.shadow_rect(2, 26, 61, 30, pv[0], pv[1])

    # 2. Raised Tatami Platform & Recessed Sunken Horigotatsu Legwell Pit (x=2..61, y=8..28)
    # Left Tatami Seating Platform (x=2..18, y=8..28)
    _draw_top_plane(c, 2, 8, 18, 25, dw[0], ms[2], ms[3], ms[4], sw[4], dw[1], grain=True)
    c.vline(17, 9, 23, nv[1])   # traditional dark-indigo tatami cloth heri border!
    c.hline(3, 17, 16, nv[1])   # tatami mat seam border
    # Wooden platform front riser on left (y=26..28)
    c.fill_rect(2, 26, 18, 28, wd[3])
    c.stroke_rect(2, 26, 18, 28, dw[0])
    c.hline(3, 17, 26, cd[4])

    # Right Tatami Seating Platform (x=45..61, y=8..28)
    _draw_top_plane(c, 45, 8, 61, 25, dw[0], ms[2], ms[3], ms[4], sw[4], dw[1], grain=True)
    c.vline(46, 9, 23, nv[1])   # dark-indigo tatami heri border
    c.hline(46, 60, 16, nv[1])
    c.fill_rect(45, 26, 61, 28, wd[3])
    c.stroke_rect(45, 26, 61, 28, dw[0])
    c.hline(46, 60, 26, cd[4])

    # Central Recessed Dark Sunken Footwell Pit (Horigotatsu Well, x=19..44, y=20..28)
    c.fill_rect(19, 20, 44, 28, dw[0])
    c.fill_rect(20, 24, 43, 27, dw[1])  # dark sunken floor well interior
    c.hline(19, 44, 28, dw[2])          # front wooden rim sill of sunken well

    # 3. Four Warm Crimson-Terracotta Zabuton Floor Cushions on Tatami (STRICTLY NO PEOPLE!)
    def draw_warm_zabuton(x1: int, y1: int, x2: int, y2: int) -> None:
        _draw_top_plane(c, x1, y1, x2, y2, ak[0], ak[2], ak[3], rd[3], rd[4], ak[1], grain=False)
        cx = (x1 + x2) // 2
        cy = (y1 + y2 - 2) // 2
        c.set(cx, cy, cr[6])          # cream silk center tuft knot
        c.set(cx + 1, cy, yl[4])
        c.set(x1 + 1, y1 + 1, yl[4])  # tiny corner tassel accents
        c.set(x2 - 1, y1 + 1, yl[4])

    # Two left cushions & two right cushions (depth-staggered on tatami!)
    draw_warm_zabuton(4, 9, 14, 15)
    draw_warm_zabuton(3, 18, 14, 24)
    draw_warm_zabuton(49, 9, 59, 15)
    draw_warm_zabuton(49, 18, 60, 24)

    # 4. Warm Aged-Cedar Low Horigotatsu Dining Table Spanning the Sunken Well (x=15..48, y=6..27)
    # Table legs descending into sunken pit (x=19..21 & x=42..44, y=21..27)
    for lx in (19, 42):
        c.fill_rect(lx, 21, lx + 2, 27, wd[2])
        c.vline(lx, 21, 27, dw[0])
        c.vline(lx + 1, 21, 26, wd[4])

    # Deep 3/4 Warm Cedar Izakaya Group Tabletop (x=15..48, y=6..20: 15px deep!)
    _draw_top_plane(c, 15, 6, 48, 20, dw[0], wd[4], cd[4], cd[5], cd[6], dw[1], grain=True)
    c.hline(17, 30, 8, fw[4])
    c.hline(32, 46, 13, fw[4])

    # 5. Abundant Izakaya Banquet Feast Spread Across the Table (NO people!)
    # A) Sashimi Moriawase Platter on Dark Slate Dish (left-center: x=17..26, y=8..13)
    c.fill_rect(17, 9, 26, 13, kr[1])
    c.stroke_rect(17, 9, 26, 13, kr[0])
    c.hline(18, 25, 10, wh[6])  # bed of crushed ice / daikon ken
    c.set(18, 11, gr[4])        # green shiso leaf
    # Ruby tuna slices, orange salmon & pink sea bream
    c.fill_rect(19, 9, 20, 11, rd[3])
    c.set(19, 9, rd[4])
    c.fill_rect(21, 9, 22, 11, or_[4])
    c.set(22, 10, wh[6])
    c.fill_rect(23, 10, 25, 11, pk[4])
    c.set(24, 10, wh[6])

    # B) Crispy Golden Karaage Fried Chicken Basket with Lemon Wedge (center: x=28..36, y=9..14)
    c.fill_ellipse(32.0, 12.2, 4.3, 2.3, dw[1])
    c.fill_ellipse(32.0, 11.6, 4.0, 2.0, cr[5])  # paper liner inside bamboo basket
    for kx, ky, kcol in (
        (29, 11, or_[3]), (30, 10, or_[4]), (31, 11, ch[4]), (32, 9, or_[5]),
        (32, 11, or_[3]), (33, 10, or_[4]), (34, 11, ch[3]), (31, 12, or_[4]),
    ):
        c.set(kx, ky, kcol)
    c.set(35, 11, yl[5])  # bright yellow fresh lemon wedge!
    c.set(35, 12, yl[4])
    c.set(29, 12, fl[5])  # green garnish leaf

    # C) Tall Chilled Draft Beer Pitcher & Frothy Beer Glasses (back-right: x=38..46, y=3..12)
    # Large clear beer pitcher (x=38..42, y=3..9)
    c.hline(38, 41, 3, wh[6])         # white foam top & spout lip
    c.hline(38, 41, 4, wh[6])
    c.fill_rect(38, 5, 41, 8, yl[4])  # golden lager inside pitcher
    c.vline(38, 5, 8, yl[5])
    c.vline(41, 5, 8, or_[3])
    c.hline(38, 41, 9, gl[5])         # heavy glass base
    c.vline(42, 5, 7, cw := P["coolwhite"][5])  # pitcher loop handle

    # Four frothy small beer glasses placed near the four seats!
    for gx, gy in ((24, 5), (34, 5), (43, 8), (18, 14)):
        c.hline(gx, gx + 1, gy, wh[6])
        c.fill_rect(gx, gy + 1, gx + 1, gy + 2, yl[4])
        c.set(gx + 1, gy + 2, or_[4])

    # D) Green Edamame Bowl, Small Torizara Sharing Plates, Chopsticks & Izakaya Call Bell (y=14..17)
    # Edamame bowl (x=27..31, y=15..17)
    c.fill_rect(27, 15, 31, 17, kr[2])
    c.hline(28, 30, 15, fl[5])
    c.set(29, 15, gr[5])
    # Four white porcelain sharing plates & chopsticks
    for px, py in ((21, 15), (34, 15), (41, 14)):
        c.fill_rect(px, py, px + 2, py + 1, wh[6])
        c.set(px + 2, py + 1, cw)
    c.hline(21, 24, 17, cr[5])
    c.hline(35, 38, 17, cr[5])
    # Classic round black-and-red push-button server call bell at front corner (x=44..45, y=16..17)
    c.fill_rect(44, 16, 45, 17, kr[1])
    c.set(44, 16, rd[4])

    c.save("jp-j13-izakaya-horigotat")


# ==============================================================================
# 5. jp-j13-izakaya-oden-pot (48x32, 3x2, Class B)
# Warm steaming rectangular divided brass Japanese oden simmering pot filled with
# daikon radish, konnyaku triangles, boiled eggs and chikuwa fishcakes.
# ==============================================================================
def gen_izakaya_oden_pot() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    ch = P["cha"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    sn = P["stone"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 44, 30, pv[0], pv[1])

    # 2. Wooden Counter Stand & Lower Oden Serving Dish Shelf (x=3..44, y=18..28)
    c.fill_rect(4, 19, 43, 27, dw[1])
    c.stroke_rect(4, 19, 43, 28, dw[0])
    # Left & right wooden corner legs
    c.fill_rect(4, 19, 6, 28, wd[3])
    c.vline(5, 19, 27, cd[4])
    c.fill_rect(41, 19, 43, 28, wd[2])
    # Lower wooden storage shelf (x=7..40, y=25..26)
    c.hline(7, 40, 25, cd[4])
    c.hline(7, 40, 26, dw[0])

    # Stacked ceramic white oden bowls, yellow karashi mustard pot & sake carafe on lower shelf!
    # Two stacks of white ceramic bowls (x=9..19, y=21..24)
    for bx in (9, 15):
        c.fill_rect(bx, 22, bx + 4, 24, cw[4])
        c.hline(bx, bx + 4, 21, wh[6])
        c.hline(bx, bx + 4, 23, wh[6])
    # Yellow karashi mustard ceramic jar with red lid (x=23..26, y=21..24)
    c.fill_rect(23, 22, 26, 24, yl[4])
    c.hline(23, 26, 21, rd[3])
    c.set(24, 22, yl[5])
    # Bamboo skewer bundle & extra wooden ladle tray (x=30..38, y=22..24)
    c.fill_rect(30, 23, 38, 24, wd[4])
    c.hline(31, 37, 22, cr[5])

    # 3. Warm Hinoki Wooden Insulating Surround & Gleaming Rectangular Brass Oden Vat (x=3..44, y=5..20)
    # Outer cedar box collar (x=3..44, y=5..20)
    c.fill_rect(3, 5, 44, 20, dw[0])
    # Front wooden apron of oden box (y=17..20)
    c.fill_rect(4, 17, 43, 19, cd[4])
    c.hline(4, 43, 17, cd[6])  # 1px front bevel highlight of cedar surround
    c.hline(4, 43, 19, wd[3])
    # Recessed black thermostat control plate with glowing red power lamp & silver dial (x=7..12, y=18..19)
    c.fill_rect(7, 18, 12, 19, kr[0])
    c.set(8, 18, rd[4])        # glowing red heater pilot LED
    c.set(11, 18, st[6])       # chrome temperature dial knob
    # Outer cedar top rim around brass vat (y=5..16)
    c.hline(4, 43, 5, cd[5])
    c.vline(4, 5, 16, cd[5])
    c.vline(43, 5, 16, cd[3])

    # Gleaming Golden-Brass Rectangular Inner Oden Pot Rim (x=6..41, y=6..16)
    c.stroke_rect(6, 6, 41, 16, yl[1])
    c.hline(7, 40, 6, yl[5])   # bright specular brass top rim
    c.vline(6, 6, 15, yl[5])
    c.hline(7, 40, 16, yl[4])  # front brass lip
    c.vline(41, 7, 15, or_[3])

    # Rich Simmering Amber Soy-Dashi Broth Pool (x=7..40, y=7..15)
    for by in range(7, 16):
        for bx in range(7, 41):
            col = ch[3] if (bx + by) % 5 != 0 else ch[4]
            if by == 7:
                col = ch[2]  # inner pot wall shadow above broth
            c.set(bx, by, col)

    # 6-Compartment Gleaming Brass Grid Dividers (vertical at x=18, 29; horizontal at y=11)!
    c.hline(7, 40, 11, yl[4])
    c.vline(18, 7, 15, yl[4])
    c.vline(29, 7, 15, yl[4])
    c.set(18, 11, yl[5])
    c.set(29, 11, yl[5])

    # 4. Six Iconic Simmering Oden Ingredients in the Divided Brass Compartments!
    # Compartment 1 (Top-Left, x=8..17, y=8..10): Plump Round Simmered Daikon Radish Slices
    for dx in (9, 14):
        c.fill_rect(dx, 8, dx + 2, 10, cr[5])
        c.set(dx + 1, 8, cr[6])
        c.set(dx + 1, 9, kn[4])  # tender translucent dashi-soaked core

    # Compartment 2 (Top-Center, x=19..28, y=8..10): Grey Speckled Konnyaku Triangles
    # Left triangle (x=20..23) & right triangle (x=24..27)
    c.hline(20, 22, 10, sn[3])
    c.hline(20, 21, 9, sn[4])
    c.set(21, 8, sn[5])
    c.set(21, 10, kr[2])  # konnyaku speckle
    c.hline(24, 27, 10, sn[3])
    c.hline(25, 26, 9, sn[4])
    c.set(26, 8, sn[5])
    c.set(25, 10, kr[2])

    # Compartment 3 (Top-Right, x=30..39, y=8..10): Three Smooth Simmered Boiled Eggs (Tamago)
    for ex in (31, 34, 37):
        c.fill_rect(ex, 8, ex + 1, 10, cr[6])
        c.set(ex, 8, wh[6])
        c.set(ex + 1, 10, cr[3])

    # Compartment 4 (Bottom-Left, x=8..17, y=12..15): Toasted Tube Chikuwa Fishcakes (skewered/angled)
    for cy_off, cx_off in ((12, 8), (14, 11)):
        c.hline(cx_off, cx_off + 5, cy_off, or_[4])
        c.set(cx_off + 2, cy_off, yl[4])
        c.set(cx_off, cy_off, wh[6])      # white fishcake ring end
        c.set(cx_off + 5, cy_off, wh[6])
        c.set(cx_off + 5, cy_off + 1, dw[1])  # hollow chikuwa tube opening

    # Compartment 5 (Bottom-Center, x=19..28, y=12..15): Mochi Kinchaku Tofu Pouches & Skewer
    for kx in (20, 25):
        c.fill_rect(kx, 13, kx + 2, 15, or_[4])
        c.set(kx + 1, 14, yl[4])
        c.hline(kx, kx + 2, 12, gr[4])    # green kanpyo tie around pouch neck!
        c.set(kx + 1, 12, yl[5])          # ruffled pouch top

    # Compartment 6 (Bottom-Right, x=30..39, y=12..15): Snowy White Hanpen Triangle & Fried Satsuma-age
    # White puffy hanpen triangle (x=31..34, y=12..15)
    c.hline(31, 34, 14, wh[6])
    c.hline(31, 33, 13, wh[6])
    c.hline(31, 32, 12, wh[6])
    c.set(34, 14, cw[4])
    # Golden fried satsuma-age patty (x=36..39, y=13..15)
    c.fill_rect(36, 13, 39, 15, or_[3])
    c.hline(36, 38, 13, or_[4])

    # Long Stainless/Brass Oden Soup Ladle handle resting out over right edge (x=39..45, y=3..7)
    c.line(39, 7, 44, 3, st[6])
    c.set(45, 3, wd[3])  # wooden ladle tip hook

    # 5. Gentle Crisp Wisps of Savory White Steam Rising Above the Hot Pot (y=1..4)
    for sx, sy, scol in (
        (13, 4, cw[4]), (12, 3, wh[6]), (13, 2, cw[5]),
        (24, 4, wh[6]), (25, 3, wh[6]), (24, 1, cw[4]),
        (35, 4, cw[4]), (34, 2, wh[6]),
    ):
        c.set(sx, sy, scol)

    c.save("jp-j13-izakaya-oden-pot")


# ==============================================================================
# 6. jp-j13-izakaya-menu-wall (48x32, 3x2, Class A)
# Aged plaster-and-wood izakaya interior wall covered in dozens of handwritten
# vertical cream and yellow paper tanzaku dish strips.
# ==============================================================================
def gen_izakaya_menu_wall() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Class A 3/4 Aged Dark-Cedar Top Wall Beam Cap (x=2..45, y=2..8: 7px deep!)
    _draw_top_plane(c, 2, 2, 45, 8, dw[0], wd[2], wd[3], cd[3], cd[4], dw[1], grain=True)

    # 3. Aged Plaster-and-Timber Showa Izakaya Wall Body (x=2..45, y=9..28)
    c.fill_rect(2, 9, 45, 28, dw[0])
    # Left & right structural dark-cedar pillars (x=3..4 & x=43..44)
    c.fill_rect(3, 9, 4, 27, wd[3])
    c.vline(3, 9, 27, cd[4])
    c.fill_rect(43, 9, 44, 27, wd[2])

    # Smoky Aged Shikkui Plaster Wall Background (x=5..42, y=9..24)
    for wy in range(9, 25):
        for wx in range(5, 43):
            col = kn[3] if (wx + wy * 2) < 56 else kn[2]
            if (wx * 7 + wy * 11) % 17 == 0:
                col = cr[2]
            c.set(wx, wy, col)

    # Horizontal dark-wood hanging rails (nuki battens) at y=9 and y=17
    c.hline(5, 42, 9, dw[2])
    c.hline(5, 42, 17, dw[2])

    # Lower Aged-Cedar Wainscot Dado Slats (x=5..42, y=25..28)
    c.hline(5, 42, 25, dw[1])
    for wx in range(5, 43):
        c.vline(wx, 26, 27, wd[3] if wx % 3 != 0 else dw[1])
    c.hline(3, 44, 28, dw[0])

    # 4. Dozens of Handwritten Vertical Cream, White & Yellow Paper Tanzaku Dish Strips!
    def draw_tanzaku(tx: int, ty1: int, ty2: int, kind: str, seed: int) -> None:
        """Draws a 2px-wide vertical paper tanzaku menu slip with sumi brush strokes & price dot."""
        if kind == "yellow":
            p_hi, p_sh = yl[5], yl[4]
        elif kind == "white":
            p_hi, p_sh = wh[6], cr[5]
        elif kind == "red_special":
            p_hi, p_sh = cr[6], cr[5]
        else:  # aged cream washi
            p_hi, p_sh = cr[6], cr[4]

        for y in range(ty1, ty2 + 1):
            c.set(tx, y, p_hi)
            c.set(tx + 1, y, p_sh)

        if kind == "red_special":
            # Festive red header border ("おすすめ" seasonal special!)
            c.hline(tx, tx + 1, ty1, rd[3])
            if ty2 - ty1 >= 5:
                c.hline(tx, tx + 1, ty2, rd[3])

        # Crisp vertical black sumi-ink brush kanji strokes down the strip
        start_y = ty1 + 1
        end_y = ty2 - 1
        for ky in range(start_y, end_y):
            if (ky + seed) % 2 == 0:
                c.set(tx + ((ky + seed // 2) % 2), ky, kr[0])
        # Price mark / red hanko dot near bottom of strip
        c.set(tx + (seed % 2), ty2 - 1, rd[3] if seed % 3 == 0 else kr[1])

    # Upper Row: 10 Tanzaku Strips (x=6..34, y=10..16) + Retro Draft-Beer Poster Plaque on Right (x=36..41)
    upper_kinds = [
        "cream", "yellow", "white", "red_special", "cream",
        "yellow", "cream", "white", "yellow", "cream",
    ]
    for i, kind in enumerate(upper_kinds):
        tx = 6 + i * 3
        bot = 16 if i % 3 != 1 else 15  # natural 1px length variation!
        draw_tanzaku(tx, 10, bot, kind, seed=i + 3)

    # Retro Showa Draft-Beer Tin Poster on Upper-Right Wall (x=36..41, y=10..16)
    c.fill_rect(36, 10, 41, 16, bl[2])
    c.stroke_rect(36, 10, 41, 16, dw[0])
    c.hline(37, 40, 11, rd[3])       # red beer brand header banner
    c.fill_rect(38, 13, 39, 15, yl[4])  # tiny golden beer mug icon on poster!
    c.hline(38, 39, 12, wh[6])       # white foam head

    # Lower Row: 12 Tanzaku Strips spanning full width (x=6..40, y=18..24) — 22 strips total!
    lower_kinds = [
        "yellow", "cream", "white", "cream", "yellow", "red_special",
        "cream", "yellow", "white", "cream", "red_special", "yellow",
    ]
    for i, kind in enumerate(lower_kinds):
        tx = 6 + i * 3
        bot = 24 if i % 4 != 2 else 23
        draw_tanzaku(tx, 18, bot, kind, seed=i + 11)

    c.save("jp-j13-izakaya-menu-wall")


# ==============================================================================
# 7. jp-j13-izakaya-bottle-kp (48x48, 3x3, Class A)
# Neighborhood Japanese izakaya wooden bottle-keep cubby rack packed with
# half-full shochu bottles wearing white paper regular-customer neck tags.
# ==============================================================================
def gen_izakaya_bottle_kp() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Class A 3/4 Warm Cedar Bottle-Keep Cabinet Top Plane (x=3..44, y=2..8: 7px deep!)
    _draw_top_plane(c, 3, 2, 44, 8, dw[0], wd[4], cd[4], cd[5], cd[6], dw[1], grain=True)

    # 3. Wooden Bottle-Keep Cubby Grid Structure (x=3..44, y=9..44)
    # 4 columns x 3 rows = 12 individual regular-customer bottle cubbies!
    c.fill_rect(3, 9, 44, 44, dw[0])
    # Outer vertical wooden frame sides (x=4..5 & x=42..43)
    c.fill_rect(4, 9, 5, 42, cd[4])
    c.vline(4, 9, 42, cd[5])
    c.fill_rect(42, 9, 43, 42, wd[3])

    # Cubby coordinates:
    # Cols: (6..13), (15..22), (25..32), (34..41) -> dividers at x=14, x=23..24, x=33
    # Rows: (10..19), (21..30), (32..41) -> shelves at y=20, y=31, bottom plinth y=42..44
    col_ranges = [(6, 13), (15, 22), (25, 32), (34, 41)]
    row_ranges = [(10, 19), (21, 30), (32, 41)]

    # Vertical wooden cubby dividers
    c.vline(14, 9, 41, cd[4])
    c.vline(23, 9, 41, cd[5])
    c.vline(24, 9, 41, wd[3])
    c.vline(33, 9, 41, cd[4])

    # Horizontal wooden shelves & lower base plinth
    c.hline(4, 43, 9, dw[2])
    c.hline(4, 43, 20, cd[5])
    c.hline(4, 43, 31, cd[5])
    c.fill_rect(4, 42, 43, 43, wd[3])
    c.hline(4, 43, 42, cd[4])

    # 4. Twelve Half-Full Shochu & Whisky Keep-Bottles Wearing White Customer Neck Tags!
    def draw_keep_bottle(
        cx1: int,
        cy1: int,
        cx2: int,
        cy2: int,
        btype: str,
        fill_rows: int,
        tag_side: int,
    ) -> None:
        """
        Draws a dark recessed cubbyhole containing a 4px-wide half-full shochu/whisky bottle
        draped with a crisp white regular-customer paper keep-tag around its neck!
        """
        # Recessed dark-wood cubby interior with warm wood side depth
        c.fill_rect(cx1, cy1, cx2, cy2, dw[1])
        c.hline(cx1, cx2, cy1, dw[0])       # top cubby soffit shadow
        c.vline(cx1, cy1 + 1, cy2, wd[2])   # inner left cubby wall

        bx = cx1 + 2  # 4px wide bottle: bx..bx+3 (inside 8px wide cubby)
        y_bot = cy2

        if btype == "clear_mugi":
            # Clear glass barley/rice shochu bottle showing distinct half-full liquid level!
            cap_c = yl[5]
            empty_lt, empty_md, empty_dk = gl[6], gl[4], gl[2]
            liq_lt, liq_md, liq_dk = wh[6], gl[5], gl[3]
            meniscus = wh[6]
        elif btype == "amber_whisky":
            # Square amber-gold Japanese whisky / aged mugi shochu bottle (half-full golden amber!)
            cap_c = kr[1]
            empty_lt, empty_md, empty_dk = cr[4], wd[4], dw[2]
            liq_lt, liq_md, liq_dk = yl[5], or_[4], ch[3]
            meniscus = yl[5]
        elif btype == "blue_shochu":
            # Pale cyan-blue glass shochu bottle showing half-full shimmering level
            cap_c = bl[4]
            empty_lt, empty_md, empty_dk = gl[5], bl[2], nv[0]
            liq_lt, liq_md, liq_dk = gl[6], bl[4], bl[2]
            meniscus = wh[6]
        else:  # "dark_imo" — classic dark brown/black Kuro-Kirishima sweet-potato shochu bottle
            cap_c = rd[3]
            empty_lt, empty_md, empty_dk = wd[4], dw[2], kr[0]
            liq_lt, liq_md, liq_dk = ch[4], dw[3], kr[1]
            meniscus = ch[5]

        # Screw cap (y_bot-8) & narrow bottle neck (y_bot-7)
        c.hline(bx + 1, bx + 2, y_bot - 8, cap_c)
        c.set(bx + 1, y_bot - 7, empty_lt)
        c.set(bx + 2, y_bot - 7, empty_dk)

        # Bottle shoulders & body (y_bot-6..y_bot, 7px tall)
        liq_top = y_bot - fill_rows + 1
        for by in range(y_bot - 6, y_bot + 1):
            if by < liq_top:
                c.set(bx, by, empty_lt)
                c.set(bx + 1, by, empty_md)
                c.set(bx + 2, by, empty_md)
                c.set(bx + 3, by, empty_dk)
            elif by == liq_top:
                # Crisp visible half-full liquid meniscus line!
                c.hline(bx, bx + 2, by, meniscus)
                c.set(bx + 3, by, liq_dk)
            else:
                c.set(bx, by, liq_lt)
                c.set(bx + 1, by, liq_md)
                c.set(bx + 2, by, liq_md)
                c.set(bx + 3, by, liq_dk)

        # Lower distillery label band near bottom of bottle (y_bot-2..y_bot-1)
        c.fill_rect(bx + 1, y_bot - 2, bx + 2, y_bot - 1, cr[4])
        c.set(bx + 1, y_bot - 1, kr[1])

        # SIGNATURE DETAIL: Crisp White Paper Customer Name Keep-Tag (ボトルキープ札) hanging from neck!
        # Gold/red string around neck (y_bot-7) + bright white 3x4px tag offset left or right
        c.set(bx + 1, y_bot - 7, rd[4] if tag_side > 0 else yl[5])
        tx = bx + 2 if tag_side > 0 else bx - 1
        ty = y_bot - 6
        c.fill_rect(tx, ty, tx + 2, ty + 3, wh[6])
        c.vline(tx + 2, ty, ty + 3, cr[5])
        # Handwritten black sumi customer name strokes + tiny red stamp on keep-tag!
        c.set(tx + 1, ty + 1, kr[0])
        c.set(tx + 1, ty + 2, kr[0])
        c.set(tx, ty + 3, rd[3])

    cubby_recipes = [
        # Row 0 (Top)
        ("clear_mugi", 4, 1), ("amber_whisky", 3, -1), ("dark_imo", 5, 1), ("blue_shochu", 3, -1),
        # Row 1 (Middle)
        ("amber_whisky", 5, -1), ("clear_mugi", 3, 1), ("blue_shochu", 4, 1), ("dark_imo", 4, -1),
        # Row 2 (Bottom)
        ("dark_imo", 4, 1), ("amber_whisky", 2, 1), ("clear_mugi", 5, -1), ("amber_whisky", 4, 1),
    ]

    idx = 0
    for ry1, ry2 in row_ranges:
        for cx1, cx2 in col_ranges:
            btype, fill_r, tside = cubby_recipes[idx]
            idx += 1
            draw_keep_bottle(cx1, ry1, cx2, ry2, btype, fill_r, tside)

    c.save("jp-j13-izakaya-bottle-kp")


# ==============================================================================
# 8. jp-j13-izakaya-crate-st (48x32, 3x2, Class B)
# Authentic Japanese alley tavern outdoor makeshift table made from stacked
# yellow and red plastic beer crates topped with plywood and mugs. NO people!
# ==============================================================================
def gen_izakaya_crate_st() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    ak = P["aka"]
    gr = P["green"]
    fl = P["foliage"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows under left crate stool, central stacked-crate table & right crate stool
    c.shadow_rect(2, 25, 12, 29, pv[0], pv[1])
    c.shadow_rect(14, 26, 33, 30, pv[0], pv[1])
    c.shadow_rect(35, 25, 45, 29, pv[0], pv[1])

    # Helper to draw a molded plastic Japanese beer crate front/body
    def draw_plastic_crate_face(
        x1: int, y1: int, x2: int, y2: int, out: RGBA, dk: RGBA, md: RGBA, lt: RGBA, hi: RGBA
    ) -> None:
        c.fill_rect(x1, y1, x2, y2, md)
        c.stroke_rect(x1, y1, x2, y2, out)
        c.hline(x1 + 1, x2 - 1, y1, hi)
        c.vline(x1 + 1, y1, y2 - 1, lt)
        c.vline(x2 - 1, y1, y2 - 1, dk)
        # Molded vertical plastic crate ribs & recessed dark hand-grip slot!
        mid = (x1 + x2) // 2
        if y2 - y1 >= 5:
            c.hline(mid - 2, mid + 2, y1 + 2, kr[0])  # dark hand-grip cutout
        for rx in range(x1 + 2, x2 - 1, 2):
            if y1 + 3 <= y2 - 1:
                c.vline(rx, y1 + 3, y2 - 1, dk)
                if rx + 1 < x2 - 1:
                    c.vline(rx + 1, y1 + 3, y2 - 1, lt)

    # 2. Left & Right Upside-Down Plastic Beer-Crate Stools (STRICTLY UNMANNED — NO PEOPLE!)
    # Left Crate Stool (x=2..11, y=15..27): Crimson-Red Plastic Beer Crate + Thin Cardboard/Wood Seat Pad
    _draw_top_plane(c, 2, 15, 11, 20, ak[0], rd[2], rd[3], rd[4], rd[5], rd[1], grain=False)
    # Molded top lattice pattern on upturned red crate seat
    c.hline(4, 9, 17, rd[2])
    draw_plastic_crate_face(2, 21, 11, 27, ak[0], rd[1], rd[3], rd[4], rd[5])

    # Right Crate Stool (x=36..45, y=15..27): Golden-Yellow Plastic Beer Crate
    _draw_top_plane(c, 36, 15, 45, 20, yl[0], yl[2], yl[3], yl[4], yl[5], yl[1], grain=False)
    c.hline(38, 43, 17, yl[2])
    draw_plastic_crate_face(36, 21, 45, 27, yl[0], yl[1], yl[3], yl[4], yl[5])

    # 3. Central Stacked Double-Crate Base (x=16..31, y=16..28)
    # Upper Crate (y=16..21): Bright Golden-Yellow Beer Crate with overhang shadow from plywood
    draw_plastic_crate_face(16, 16, 31, 21, yl[0], yl[1], yl[3], yl[4], yl[5])
    c.hline(17, 30, 16, yl[1])  # crisp overhang shadow directly beneath plywood tabletop
    # Lower Crate (y=22..28): Vibrant Crimson-Red Beer Crate
    draw_plastic_crate_face(16, 22, 31, 28, ak[0], rd[1], rd[3], rd[4], rd[5])

    # 4. Makeshift Raw Plywood Board Tabletop Resting Atop the Stacked Crates (x=13..34, y=8..15: 8px deep!)
    _draw_top_plane(c, 13, 8, 34, 15, dw[0], cd[4], cd[5], cr[4], cr[6], wd[3], grain=True)
    # Raw lauan plywood grain streaks & corner knot
    c.hline(16, 25, 10, fw[5])
    c.hline(22, 31, 12, cd[4])

    # 5. Yokocho Alley Drinks & Skewers Spread on Plywood Tabletop (NO people!)
    # Two Frothy Golden Draft Beer Mugs (left x=15..19, right x=28..32)
    _draw_beer_mug(c, 15, 5, handle_right=False, filled=True)
    _draw_beer_mug(c, 28, 6, handle_right=True, filled=True)

    # Plate of Glazed Yakitori Skewers (center-back: x=21..26, y=7..9)
    c.fill_rect(21, 7, 26, 9, wh[6])
    c.hline(21, 26, 9, st[4])
    c.hline(22, 25, 8, or_[3])
    c.set(23, 7, or_[4])
    c.set(24, 8, gr[4])   # grilled scallion
    c.set(26, 8, cd[6])   # skewer stick end

    # Small Green Edamame Dish & Red Shichimi Chili Bottle (center-front: x=20..26, y=11..13)
    c.fill_rect(20, 11, 23, 12, kr[2])
    c.set(21, 11, fl[5])
    c.set(22, 11, gr[5])
    c.fill_rect(25, 10, 26, 12, rd[4])  # red shichimi shaker
    c.set(25, 10, kr[0])

    c.save("jp-j13-izakaya-crate-st")


# ==============================================================================
# 9. jp-j13-izakaya-taru-sake (32x48, 2x3, Class A)
# Decorative straw-wrapped traditional Japanese komodaru ceremonial sake barrels
# stacked two-high with bold red-white crest labels.
# ==============================================================================
def gen_izakaya_taru_sake() -> None:
    c = Canvas(32, 48)
    sw = P["straw"]
    cr = P["cream"]
    kn = P["kinari"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 42, 28, 46, pv[0], pv[1])

    # 2. Dark-Cedar Ceremonial Display Stand Plinth at Base (x=4..27, y=40..44)
    c.fill_rect(4, 40, 27, 44, wd[2])
    c.stroke_rect(4, 40, 27, 44, dw[0])
    c.hline(5, 26, 40, cd[4])
    # Short stout feet at left & right corners
    c.fill_rect(9, 43, 22, 44, dw[0])
    c.fill_rect(5, 42, 8, 44, wd[3])
    c.fill_rect(23, 42, 26, 44, wd[2])

    # Helper to draw a rounded straw-wrapped Komodaru barrel cylinder body
    def draw_komodaru_body(x_mid: int, rx_base: int, y_top: int, y_bot: int) -> None:
        mid_y = (y_top + y_bot) / 2.0
        half_h = max((y_bot - y_top) / 2.0, 1.0)
        for y in range(y_top, y_bot + 1):
            # Subtle barrel belly curvature (+1px wider through middle)
            norm = abs(y - mid_y) / half_h
            w_half = rx_base + (1 if norm < 0.62 else 0)
            x1 = x_mid - w_half
            x2 = x_mid + w_half - 1
            for x in range(x1, x2 + 1):
                if x == x1 or x == x2 or y == y_bot:
                    col = sw[0]
                elif x <= x1 + 2:
                    col = sw[5] if (x + y) % 2 == 0 else cr[5]  # top-left sunlit woven straw
                elif x <= x_mid + 2:
                    col = sw[4] if y % 2 == 0 else sw[3]        # woven tatami/komo straw mat texture
                elif x <= x2 - 2:
                    col = sw[2] if y % 2 == 0 else sw[3]
                else:
                    col = sw[1]                                  # right cylinder core shadow
                c.set(x, y, col)

        # Traditional braided black-and-straw horizontal binding ropes (nawame) at top, mid-ribs & bottom!
        for ry in (y_top + 1, y_bot - 1):
            for x in range(x_mid - rx_base + 1, x_mid + rx_base - 1):
                c.set(x, ry, kr[0] if x % 2 == 0 else sw[4])

    # 3. Bottom Tier Ceremonial Komodaru Sake Barrel (x=4..27, y=22..40)
    draw_komodaru_body(x_mid=16, rx_base=11, y_top=22, y_bot=40)
    # Bold Ceremonial White-and-Crimson Brewery Crest Label on Bottom Barrel (x=8..23, y=26..37)
    c.fill_rect(8, 26, 23, 37, wh[6])
    c.stroke_rect(8, 26, 23, 37, rd[3])   # festive vermilion-red crest border!
    c.vline(22, 27, 36, cr[5])
    # Diagonal black rope bindings crossing barrel corners outside label
    c.line(5, 25, 7, 29, kr[1])
    c.line(26, 25, 24, 29, kr[0])
    c.line(5, 37, 7, 34, kr[1])
    c.line(26, 37, 24, 34, kr[0])
    # Bold Red Sun Circle & Black Sumi-Ink Sake Kanji Crest inside Bottom Label
    c.fill_ellipse(15.5, 31.5, 3.2, 3.2, rd[3])
    c.set(14, 30, rd[4])
    # Crisp white/black ceremonial calligraphy strokes ('酒' / crest)
    for kx, ky in ((15, 29), (16, 29), (14, 31), (15, 31), (16, 31), (17, 31), (15, 32), (16, 33)):
        c.set(kx, ky, wh[6])
    c.set(10, 28, kr[0])
    c.set(10, 30, kr[0])
    c.set(20, 28, yl[4])  # gold brewery award stamp
    c.set(20, 29, rd[4])

    # Contact shadow of Top Barrel resting on Bottom Barrel (y=22..24)
    c.hline(7, 24, 23, sw[0])
    c.hline(8, 23, 24, sw[1])

    # 4. Top Tier Ceremonial Komodaru Sake Barrel (x=5..26, y=3..22)
    draw_komodaru_body(x_mid=16, rx_base=10, y_top=7, y_bot=22)

    # CRITICAL VIEW-3/4 BARREL RULE: Prominent 7px-Tall 3/4 Elliptical Woven-Straw & Cedar Lid (y=3..9)!
    c.fill_ellipse(15.5, 6.2, 10.2, 3.4, sw[0])   # outer dark straw rim outline
    c.fill_ellipse(15.5, 6.0, 9.4, 2.8, sw[4])    # thick braided straw collar ring
    c.fill_ellipse(15.2, 5.8, 8.8, 2.5, sw[5])    # sunlit top-left straw rim
    c.fill_ellipse(15.5, 6.0, 6.8, 1.9, cd[6])    # inner wooden kagami-ita cedar barrel head!
    c.hline(11, 20, 5, cr[6])                     # cedar plank highlight
    # Traditional cross-tied black/straw ropes across the elliptical top lid!
    c.hline(8, 23, 6, kr[1])
    c.vline(15, 4, 8, kr[1])
    c.vline(16, 4, 8, sw[3])
    c.set(15, 6, yl[5])                           # ceremonial gold knot seal at center of lid!

    # Bold Red-White-and-Indigo Crest Label on Top Barrel Front (x=9..22, y=11..20)
    c.fill_rect(9, 11, 22, 20, wh[6])
    c.stroke_rect(9, 11, 22, 20, nv[2])   # crisp indigo outer frame
    c.hline(10, 21, 12, rd[3])            # bold red ceremonial top band!
    # Bold black sumi calligraphy ('酒') & red hanko seal in center of top label
    for kx, ky in (
        (13, 14), (13, 16), (13, 18),
        (15, 14), (16, 14), (17, 14), (18, 14),
        (16, 15), (17, 15),
        (15, 16), (16, 16), (17, 16), (18, 16),
        (15, 17), (18, 17),
        (15, 18), (16, 18), (17, 18), (18, 18),
    ):
        c.set(kx, ky, kr[0])
    c.fill_rect(10, 17, 11, 18, rd[3])    # red brewery hanko seal
    c.set(20, 14, yl[4])                  # gold corner seal dot

    c.save("jp-j13-izakaya-taru-sake")


# ==============================================================================
# 10. jp-j13-izakaya-noren-ent (48x32, 3x2, Class A)
# Inviting Japanese tavern entrance framed with dark indigo rope/cloth noren
# curtain and a glowing crimson paper akachochin lantern. Open walkthrough,
# NO people!
# ==============================================================================
def gen_izakaya_noren_ent() -> None:
    c = Canvas(48, 32)
    kw = P["kawara"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    sw = P["straw"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    sn = P["stone"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows under left & right entrance jambs (open walkthrough center!)
    c.shadow_rect(2, 27, 13, 30, pv[0], pv[1])
    c.shadow_rect(35, 27, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Traditional Dark Kawara-Tile Eave Canopy & Aged Cedar Lintel (x=2..45, y=2..9: 8px deep!)
    c.fill_rect(2, 2, 45, 9, dw[0])
    for ry in range(3, 7):
        base_col = kw[4] if ry == 3 else (kw[3] if ry in (4, 5) else kw[2])
        c.hline(3, 44, ry, base_col)
    for rx in range(5, 43, 4):
        c.vline(rx, 3, 6, kw[5])
        c.vline(rx + 1, 3, 6, kw[1])
        c.set(rx, 6, kw[6])  # round nokimaru eave-end tile highlight
    # Warm aged-cedar front fascia lintel beam (y=7..8) + eave shadow (y=9)
    c.hline(3, 44, 7, cd[5])
    c.hline(3, 44, 8, wd[4])
    c.hline(3, 44, 9, dw[1])

    # 3. Left & Right Aged Dark-Cedar Timber Jambs (x=3..11 & x=36..44, y=10..29)
    # Left Timber Post (x=3..11) — cast in warm crimson-amber glow from the Akachochin lantern!
    c.fill_rect(3, 10, 11, 29, dw[0])
    c.fill_rect(4, 10, 10, 28, wd[3])
    c.vline(4, 10, 28, cd[4])
    c.vline(10, 10, 28, wd[4])
    # Warm red-orange lantern light reflection on wooden post behind lantern
    c.vline(9, 13, 22, fw[4])

    # Right Timber Jamb with Warm Backlit Koshi-do Wooden Lattice Window (x=36..44, y=10..29)
    c.fill_rect(36, 10, 44, 29, dw[0])
    c.vline(37, 10, 28, cd[4])
    c.vline(43, 10, 28, wd[3])
    # Warm golden izakaya interior glow shining through vertical cedar lattice bars (y=11..23)
    c.fill_rect(38, 11, 42, 23, yl[4])
    c.fill_rect(39, 12, 41, 22, cr[5])
    c.vline(39, 11, 23, wd[3])
    c.vline(41, 11, 23, wd[3])
    c.hline(38, 42, 17, wd[3])
    # Lower dark-cedar kick panel (y=24..28)
    c.fill_rect(38, 24, 42, 28, wd[2])
    c.hline(38, 42, 24, dw[1])

    # 4. Glowing Crimson Paper Akachochin Lantern (赤提灯) Hanging on Left Jamb (x=2..10, y=10..24)!
    # Hanging iron hook under eaves (x=6, y=10) + black lacquer top cap (x=4..8, y=11)
    c.set(6, 10, kr[2])
    c.hline(4, 8, 11, kr[0])
    c.set(5, 11, kr[3])

    # Plump Oval Glowing Crimson-Red Paper Lantern Body (x=2..10, y=12..21)
    for ly in range(12, 22):
        half_w = 3 if ly in (12, 21) else 4
        lx1, lx2 = 6 - half_w, 6 + half_w
        for lx in range(lx1, lx2 + 1):
            if lx == lx1 or lx == lx2:
                col = rd[1]
            elif lx == 6 and 14 <= ly <= 19:
                col = yl[5]       # bright warm incandescent core glow!
            elif 5 <= lx <= 7 and 13 <= ly <= 20:
                col = or_[4] if ly % 2 == 0 else rd[4]  # warm glowing orange-red ribs
            elif lx < 6:
                col = rd[4] if ly % 2 == 0 else rd[3]   # horizontal bamboo-ribbed paper texture
            else:
                col = rd[2] if ly % 2 == 0 else rd[3]
            c.set(lx, ly, col)

    # Bold Vertical Sumi-Ink Tavern Kanji Strokes down the Glowing Akachochin Center (x=6, y=13..19)!
    for ky in (13, 14, 16, 17, 19):
        c.set(6, ky, kr[0])
    c.set(5, 14, kr[1])
    c.set(7, 17, kr[1])

    # Black lacquer bottom lantern ring (x=4..8, y=22) & warm golden tassel (x=6, y=23..24)
    c.hline(4, 8, 22, kr[0])
    c.set(5, 22, kr[3])
    c.set(6, 23, yl[5])
    c.set(6, 24, or_[4])

    # 5. Open Unmanned Walkthrough Doorway Threshold (x=12..35, y=10..29) — STRICTLY NO PEOPLE!
    # Cozy darkened tavern interior recession behind noren
    c.fill_rect(12, 10, 35, 25, dw[0])
    c.fill_rect(13, 20, 34, 25, dw[1])
    # Warm golden interior bar glow peeking along far floor below the noren hem (y=21..23)
    c.hline(16, 31, 21, wd[3])
    c.hline(19, 28, 22, fw[3])
    c.set(23, 21, yl[4])
    c.set(24, 21, or_[4])

    # Wet-stone gray flagstone entrance threshold step (x=12..35, y=26..29)
    c.fill_rect(12, 26, 35, 28, sn[3])
    c.hline(12, 35, 26, sn[4])
    c.hline(12, 35, 29, sn[1])
    for sx in (20, 28):
        c.vline(sx, 26, 28, sn[2])

    # 6. Bamboo Rod & 3-Panel Deep-Indigo Rope/Cloth Noren Curtain (x=12..35, y=10..20)
    c.hline(12, 35, 10, sw[4])
    for lx in range(13, 35, 3):
        c.set(lx, 10, nv[2])

    # Three split indigo cloth panels with 1px open vertical slits at x=19 and x=28!
    panels = [(12, 18), (20, 27), (29, 35)]
    for px1, px2 in panels:
        for ny in range(11, 21):
            for nx in range(px1, px2 + 1):
                if ny == 20:
                    col = nv[0]  # bottom hem shadow
                elif nx == px1:
                    col = nv[3]  # left fold lit
                elif nx == px2:
                    col = nv[1]  # right fold shaded
                else:
                    col = nv[2] if (nx + ny) % 6 != 0 else bl[2]
                c.set(nx, ny, col)
        # Crisp white decorative wave/line trim along bottom hem (y=19)
        c.hline(px1 + 1, px2 - 1, 19, wh[5] if (px1 % 2 == 0) else cw[4])

    # Panel 1 (x=12..18): Crisp White Sake Gourd (Hyotan) Tavern Crest
    for gx, gy in ((15, 13), (14, 14), (16, 14), (15, 15), (14, 16), (15, 16), (16, 16), (14, 17), (16, 17), (15, 17)):
        c.set(gx, gy, wh[6])

    # Panel 2 (x=20..27): Bold White Brush Kanji '酒' (Sake / Izakaya Centerpiece!)
    sake_kanji = [
        (21, 13), (21, 15), (21, 17),                      # left water-radical drops (氵)
        (23, 12), (24, 12), (25, 12), (26, 12),            # top horizontal bar of 酉
        (24, 13), (25, 13),                                # vertical drop stems
        (23, 14), (24, 14), (25, 14), (26, 14),            # bottle box top
        (23, 15), (26, 15),
        (23, 16), (24, 16), (25, 16), (26, 16),            # inner bar
        (23, 17), (24, 17), (25, 17), (26, 17),            # bottom closure
    ]
    for kx, ky in sake_kanji:
        c.set(kx, ky, wh[6])

    # Panel 3 (x=29..35): Crisp White Circular Maru Crest / '処' Tavern Seal
    for kx, ky in (
        (31, 13), (32, 13), (33, 13),
        (31, 14), (33, 14),
        (31, 15), (32, 15), (33, 15),
        (32, 16), (31, 17), (33, 17),
    ):
        c.set(kx, ky, wh[6])

    c.save("jp-j13-izakaya-noren-ent")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-izakaya-counter-w", 4, 2, "B"),
    ("jp-j13-izakaya-sake-wall", 4, 3, "A"),
    ("jp-j13-izakaya-beer-tap", 3, 2, "B"),
    ("jp-j13-izakaya-horigotat", 4, 2, "B"),
    ("jp-j13-izakaya-oden-pot", 3, 2, "B"),
    ("jp-j13-izakaya-menu-wall", 3, 2, "A"),
    ("jp-j13-izakaya-bottle-kp", 3, 3, "A"),
    ("jp-j13-izakaya-crate-st", 3, 2, "B"),
    ("jp-j13-izakaya-taru-sake", 2, 3, "A"),
    ("jp-j13-izakaya-noren-ent", 3, 2, "A"),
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
        "J13 Late-Night Izakaya, Akachochin, Sake & Draft Beer - Batch j13_b03 (4x QA + 1x | fable-city.json)",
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
    gen_izakaya_counter_w()
    gen_izakaya_sake_wall()
    gen_izakaya_beer_tap()
    gen_izakaya_horigotat()
    gen_izakaya_oden_pot()
    gen_izakaya_menu_wall()
    gen_izakaya_bottle_kp()
    gen_izakaya_crate_st()
    gen_izakaya_taru_sake()
    gen_izakaya_noren_ent()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
