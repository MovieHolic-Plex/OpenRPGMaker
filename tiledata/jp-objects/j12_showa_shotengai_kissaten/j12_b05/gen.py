#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Town — Batch j12_b05
(쇼와 빵집·화과자점·꽃집·헌책방·이발소 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned wagashi counter, barbershop chair, dry-cleaner counter, etc.)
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
# 1. jp-j12-bakery-tray-shelf (64x48, 4x3, Class A)
# Warm wooden Showa neighborhood bakery shelving displaying golden melonpan,
# yakisoba-pan hotdog rolls, curry buns, silver trays and tongs.
# ==============================================================================
def gen_bakery_tray_shelf() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    ch = P["cha"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 60, 46, pv[0], pv[1])

    # 2. Main Wooden Bakery Cabinet Body (x=3..60, y=4..44)
    c.fill_rect(3, 11, 60, 44, dw[0])

    # Class A 3/4 Top Plane (x=3..60, y=4..11: 8px deep!)
    _draw_top_plane(c, 3, 4, 60, 11, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)

    # Top-Left Prop: Stack of Gleaming Silver Aluminum Bakery Trays (x=6..18, y=2..8)
    c.fill_rect(6, 3, 18, 8, st[1])
    c.fill_rect(7, 3, 17, 6, st[5])
    c.hline(7, 17, 2, st[2])
    c.hline(7, 17, 3, wh[6])
    c.hline(7, 17, 5, st[6])
    c.hline(6, 18, 7, st[4])
    c.hline(6, 18, 8, st[2])
    # Stainless Tong Cup beside trays (x=20..25, y=1..8) with silver bread tongs sticking up!
    c.fill_rect(20, 4, 24, 8, cd[2])
    c.stroke_rect(20, 4, 24, 8, dw[0])
    c.hline(21, 23, 4, cd[5])
    # Silver tongs handles & tips rising out of cup (y=1..4)
    c.vline(21, 1, 4, st[6])
    c.vline(23, 1, 4, st[5])
    c.set(20, 1, wh[6])
    c.set(24, 2, st[6])

    # Top-Right Prop: Warm Bakery Fresh-Baked Sign Card ("焼きたてパン", x=43..56, y=1..7)
    c.fill_rect(43, 1, 56, 7, rd[2])
    c.stroke_rect(43, 1, 56, 7, dw[0])
    c.fill_rect(44, 2, 55, 6, cr[6])
    # Tiny golden bread icon + red lettering dots
    c.fill_rect(45, 3, 48, 5, or_[4])
    c.set(46, 3, yl[5])
    for tx in (50, 52, 54):
        c.set(tx, 3, rd[3])
        c.set(tx, 5, rd[2])

    # Side vertical cedar pillars (straight vertical edges, zero trapezoid!)
    c.fill_rect(3, 11, 5, 44, wd[3])
    c.stroke_rect(3, 11, 5, 44, dw[0])
    c.vline(4, 12, 43, cd[4])
    c.fill_rect(58, 11, 60, 44, wd[2])
    c.stroke_rect(58, 11, 60, 44, dw[0])
    c.vline(59, 12, 43, wd[4])

    # 3. Tier 1 Bakery Display Shelf (x=6..57, y=12..22): Melonpan | Yakisoba-pan | Curry Buns
    c.fill_rect(6, 12, 57, 21, dw[2])
    c.hline(6, 57, 12, dw[0])
    c.hline(6, 57, 13, or_[2])  # warm bakery incandescent under-shelf glow!

    # Tray A (x=7..22, y=14..21): Silver Sheet Pan of Golden Lattice Melonpan!
    c.fill_rect(7, 15, 22, 21, st[3])
    c.hline(7, 22, 15, st[5])
    c.hline(7, 22, 21, st[6])
    for mx, my in ((10, 17), (15, 17), (20, 17), (12, 19), (18, 19)):
        c.fill_ellipse(mx, my, 2.2, 1.7, or_[4])
        c.fill_ellipse(mx - 0.3, my - 0.3, 1.6, 1.2, yl[4])
        # Crisp Melonpan crosshatch diamond cookie-crust scoring
        c.set(mx - 1, my - 1, yl[5])
        c.set(mx, my, or_[3])
        c.set(mx + 1, my - 1, cr[6])
        c.set(mx - 1, my, cr[5])

    # Tray B (x=24..39, y=14..21): Iconic Showa Yakisoba-pan Hotdog Rolls!
    c.fill_rect(24, 15, 39, 21, sw[3])  # woven rattan bread tray
    c.hline(24, 39, 15, sw[4])
    c.hline(24, 39, 21, sw[5])
    for bx, by in ((25, 15), (30, 15), (35, 15), (27, 18), (33, 18)):
        # Golden koppepan oval bun
        c.fill_rect(bx, by, bx + 3, by + 2, or_[3])
        c.hline(bx, bx + 3, by, or_[4])
        c.set(bx, by, or_[5])
        # Savory dark sauce yakisoba noodle filling down the center split!
        c.hline(bx + 1, bx + 2, by + 1, dw[3])
        c.set(bx + 1, by + 1, rd[4])  # bright red beni-shoga ginger speck!
        c.set(bx + 2, by + 1, gr[4])  # green aonori seaweed speck!

    # Tray C (x=41..56, y=14..21): Crispy Fried Kare-pan (Curry Buns) & Sesame Anpan
    c.fill_rect(41, 15, 56, 21, st[3])
    c.hline(41, 56, 15, st[5])
    c.hline(41, 56, 21, st[6])
    # Left 3 oval golden-orange crispy panko curry buns
    for kx, ky in ((43, 16), (48, 16), (45, 19)):
        c.fill_ellipse(kx, ky, 2.1, 1.4, or_[3])
        c.set(kx - 1, ky, or_[4])
        c.set(kx, ky - 1, yl[4])  # crispy panko highlight
        c.set(kx + 1, ky, or_[2])
    # Right 2 glossy glazed Anpan with dark sesame center dimple
    for ax, ay in ((53, 16), (52, 19)):
        c.fill_ellipse(ax, ay, 1.9, 1.5, ch[5])
        c.set(ax - 1, ay - 1, or_[5])
        c.set(ax, ay, dw[0])  # black sesame seed center!

    # Tier 1 Wooden Shelf Lip (y=22..24) + Cream/Red Bakery Price Cards
    c.hline(6, 57, 22, cd[5])
    c.hline(6, 57, 23, wd[3])
    c.hline(6, 57, 24, dw[0])
    for px in (12, 29, 46):
        c.fill_rect(px, 22, px + 4, 24, cr[6])
        c.hline(px, px + 4, 22, rd[3])
        c.hline(px + 1, px + 3, 23, dw[2])

    # 4. Tier 2 Bakery Display Shelf (x=6..57, y=25..34): Shokupan | Choco-Cornet | Cream/Jam Buns
    c.fill_rect(6, 25, 57, 33, dw[2])
    c.hline(6, 57, 25, or_[2])

    # Left (x=7..21, y=26..33): Fluffy Square White Shokupan Milk-Bread Loaves!
    for lx in (8, 13, 18):
        # Golden brown baked crust outer cube + snow-white crumb front face
        c.fill_rect(lx, 27, lx + 3, 32, ch[4])
        c.hline(lx, lx + 3, 27, or_[4])  # 3/4 golden crust top
        c.fill_rect(lx + 1, 29, lx + 2, 31, wh[6])
        c.set(lx + 1, 28, cr[6])

    # Center (x=24..39, y=27..33): Spiral Choco-Cornets & Golden Croissants!
    c.fill_rect(24, 28, 39, 33, sw[3])
    c.hline(24, 39, 33, sw[5])
    # Choco-cornets (cone pastry with dark chocolate wide mouth)
    for cx, cy in ((25, 28), (30, 28), (27, 31)):
        c.set(cx, cy + 1, dw[1])  # rich chocolate filling end
        c.set(cx + 1, cy + 1, ch[4])
        c.set(cx + 2, cy + 1, or_[4])
        c.set(cx + 3, cy + 1, yl[4])
        c.set(cx + 1, cy, or_[5])
    # Golden crescent croissants
    for rx, ry in ((35, 28), (34, 31)):
        c.hline(rx, rx + 3, ry + 1, or_[4])
        c.set(rx + 1, ry, yl[5])
        c.set(rx + 2, ry, or_[5])

    # Right (x=41..56, y=27..33): Glove-shaped Cream Pan & Strawberry Jam Buns
    c.fill_rect(41, 28, 56, 33, st[3])
    c.hline(41, 56, 33, st[6])
    for jx, jy, jam in ((43, 29, True), (48, 29, False), (53, 29, True), (46, 31, False), (51, 31, True)):
        c.fill_ellipse(jx, jy, 1.8, 1.3, or_[4])
        c.set(jx - 1, jy - 1, yl[5])
        if jam:
            c.set(jx, jy, rd[3])  # glossy ruby strawberry jam dot

    # Tier 2 Wooden Shelf Lip (y=34..36) + Price Cards
    c.hline(6, 57, 34, cd[5])
    c.hline(6, 57, 35, wd[3])
    c.hline(6, 57, 36, dw[0])
    for px in (13, 30, 47):
        c.fill_rect(px, 34, px + 4, 36, yl[5])
        c.hline(px + 1, px + 3, 35, rd[3])

    # 5. Lower Cedar Base Cabinet & Bag/Tray Cubby (y=37..43)
    # Left open cubby holding extra stacked silver trays & white paper bread bags (x=7..21, y=37..42)
    c.fill_rect(7, 37, 21, 42, dw[1])
    c.fill_rect(8, 39, 14, 42, st[4])
    c.hline(8, 14, 39, wh[6])
    c.hline(8, 14, 41, st[5])
    c.fill_rect(16, 38, 20, 42, cr[5])
    c.hline(16, 20, 40, rd[3])

    # Center & Right Warm Paneled Cedar Sliding Cabinet Doors (x=23..56, y=37..42)
    for dx1, dx2 in ((23, 39), (40, 56)):
        c.fill_rect(dx1, 37, dx2, 42, wd[3])
        c.stroke_rect(dx1, 37, dx2, 42, dw[0])
        c.fill_rect(dx1 + 2, 38, dx2 - 2, 41, cd[3])
        c.hline(dx1 + 2, dx2 - 2, 38, cd[4])
    # Brass finger pulls
    c.vline(37, 39, 40, yl[4])
    c.vline(42, 39, 40, yl[4])

    c.save("jp-j12-bakery-tray-shelf")


# ==============================================================================
# 2. jp-j12-wagashi-glass-cnt (64x32, 4x2, Class B)
# Unmanned traditional Shotengai wagashi sweets glass counter presenting skewered
# mitarashi dango, pink/white daifuku mochi, dorayaki and green tea gift boxes.
# NO people!
# ==============================================================================
def gen_wagashi_glass_cnt() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    gl = P["glass"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    md = P["midori"]
    fl = P["foliage"]
    ch = P["cha"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Unmanned Hinoki & Glass Wagashi Counter Body (x=2..61, y=5..28)
    c.fill_rect(2, 10, 61, 28, dw[0])

    # Class B 3/4 Countertop (x=2..61, y=5..10: 6px deep hinoki frame + glass top!)
    _draw_top_plane(c, 2, 5, 61, 10, dw[0], cd[4], cd[5], cd[6], cr[6], dw[1], grain=False)
    # Recessed clear glass window inset in countertop (x=6..41, y=6..8)
    c.fill_rect(6, 6, 41, 8, gl[5])
    c.hline(6, 41, 6, gl[4])
    for sx in (10, 22, 34):
        c.hline(sx, sx + 3, 7, wh[6])

    # Top-Left Prop: Wooden Wagashi Menu Plaque & Bamboo Packaging Twine (x=5..12, y=1..7)
    c.fill_rect(6, 1, 11, 7, cd[5])
    c.stroke_rect(6, 1, 11, 7, dw[0])
    c.fill_rect(7, 2, 10, 6, cr[6])
    c.vline(8, 3, 5, dw[2])
    c.set(9, 3, rd[3])

    # Top-Right Prop: Stacked Green-Tea Matcha Gift Boxes with Noshi Paper & Red Mizuhiki Ribbon (x=44..58, y=1..8)
    # Bottom larger matcha gift box (x=44..58, y=4..8)
    c.fill_rect(44, 4, 58, 8, md[1])
    c.fill_rect(45, 4, 57, 5, md[5])  # 3/4 top lid
    c.fill_rect(45, 6, 57, 7, md[3])  # box front
    # White formal noshi wrapping band + red-gold mizuhiki knot
    c.fill_rect(49, 4, 53, 7, wh[6])
    c.hline(45, 57, 6, rd[3])
    c.set(51, 5, rd[4])
    c.set(52, 5, yl[5])
    # Upper smaller cream/matcha wagashi gift box stacked on top (x=46..55, y=1..4)
    c.fill_rect(46, 1, 55, 4, md[1])
    c.hline(47, 54, 1, cr[6])
    c.fill_rect(47, 2, 54, 3, md[4])
    c.vline(50, 1, 3, rd[3])
    c.set(51, 2, yl[5])

    # 3. Illuminated Glass Display Showcase Interior (x=4..59, y=11..20)
    c.fill_rect(4, 11, 59, 20, cr[3])
    c.hline(4, 59, 11, gl[6])  # upper glass sheen bar
    c.vline(3, 10, 21, cd[5])
    c.vline(60, 10, 21, cd[4])
    # Center vertical brass/hinoki glass mullion at x=22 and x=41
    c.vline(22, 11, 20, cd[4])
    c.vline(41, 11, 20, cd[4])

    # Compartment 1 (x=5..21, y=12..19): Skewered Mitarashi Dango & Sanshoku Hanami Dango on Dark Lacquer Tray!
    c.fill_rect(5, 13, 21, 19, dw[1])
    c.stroke_rect(5, 13, 21, 19, rd[1])  # red-lacquer rimmed tray
    # Three glossy amber-glazed Mitarashi Dango skewers (x=7..14)
    for dx in (7, 10, 13):
        c.vline(dx, 13, 19, sw[5])  # bamboo skewer tip at bottom
        for dy in (14, 16, 17):
            c.set(dx, dy, or_[4])      # golden sweet soy glaze
            c.set(dx + 1, dy, ch[4])
        c.set(dx, 14, yl[5])           # glossy highlight
    # Two 3-color Sanshoku Dango skewers (pink, white, matcha green! x=16..19)
    for sx in (16, 19):
        c.vline(sx, 13, 19, sw[5])
        c.set(sx, 14, pk[4])
        c.set(sx + 1, 14, pk[5])
        c.set(sx, 16, wh[6])
        c.set(sx + 1, 16, wh[5])
        c.set(sx, 18, gr[4])
        c.set(sx + 1, 18, md[4])

    # Compartment 2 (x=23..40, y=12..19): Plump Pink & White Daifuku Mochi on Bamboo Leaf!
    c.fill_rect(23, 13, 40, 19, fl[2])  # fresh green sasa bamboo leaf liner
    c.hline(24, 39, 13, gr[4])
    daifuku = [
        (26, 15, "white"), (30, 15, "pink"), (34, 15, "white"), (38, 15, "matcha"),
        (26, 18, "pink"), (30, 18, "white"), (34, 18, "pink"), (38, 18, "white"),
    ]
    for mx, my, kind in daifuku:
        if kind == "white":
            c.fill_rect(mx - 1, my - 1, mx + 1, my, wh[5])
            c.set(mx - 1, my - 1, wh[6])
            c.set(mx, my - 1, rd[3])  # strawberry tip peeking from ichigo-daifuku!
        elif kind == "pink":
            c.fill_rect(mx - 1, my - 1, mx + 1, my, pk[4])
            c.set(mx - 1, my - 1, pk[5])
        else:
            c.fill_rect(mx - 1, my - 1, mx + 1, my, gr[4])
            c.set(mx - 1, my - 1, gr[5])

    # Compartment 3 (x=42..58, y=12..19): Golden-Brown Dorayaki Pancakes & Matcha Yokan!
    c.fill_rect(42, 13, 58, 19, dw[1])
    c.stroke_rect(42, 13, 58, 19, cd[3])
    # Two rows of plump golden-brown Dorayaki sandwiches
    for rx, ry in ((44, 14), (49, 14), (44, 17), (49, 17)):
        c.hline(rx, rx + 3, ry, ch[5])      # browned pancake top
        c.set(rx + 1, ry, or_[4])
        c.hline(rx, rx + 3, ry + 1, cr[5])  # pale pancake seam + azuki center
        c.set(rx + 1, ry + 1, rd[1])
    # Glossy dark-green Matcha Yokan jelly blocks on right (x=54..57)
    c.fill_rect(54, 14, 57, 18, md[2])
    c.vline(54, 14, 18, gr[4])
    c.set(54, 14, gr[5])

    # Crisp diagonal glass showcase reflection highlights + tiny paper price tags
    c.line(8, 12, 11, 15, wh[6])
    c.line(27, 12, 30, 15, gl[6])
    c.line(46, 12, 48, 14, wh[6])

    # 4. Traditional Hinoki Koshi-Lattice Lower Base (x=3..60, y=21..28)
    c.hline(3, 60, 21, cd[6])  # hinoki counter middle molding
    c.fill_rect(3, 22, 60, 27, cd[4])
    for lx in range(5, 59, 2):
        c.vline(lx, 22, 27, cd[5])
        c.vline(lx + 1, 22, 27, wd[3])
    c.hline(3, 60, 28, dw[0])

    # Traditional crimson-and-white Wagashi shop crest plaque centered on lattice (x=27..36, y=22..27)
    c.fill_rect(27, 22, 36, 27, rd[2])
    c.stroke_rect(27, 22, 36, 27, dw[0])
    c.fill_rect(28, 23, 35, 26, cr[6])
    c.set(30, 24, rd[3])
    c.set(31, 25, rd[2])
    c.set(33, 24, md[3])

    c.save("jp-j12-wagashi-glass-cnt")


# ==============================================================================
# 3. jp-j12-florist-bucket-st (64x32, 4x2, Class B)
# Tiered Shotengai neighborhood florist stand overflowing with galvanized
# buckets of sunflowers, pink tulips, red roses, carnations and wrapped bouquets.
# ==============================================================================
def gen_florist_bucket_st() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    md = P["midori"]
    fl = P["foliage"]
    gr = P["green"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    brk = P["brick"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # Helper: 3/4 cylindrical galvanized steel florist bucket (with elliptical rim!)
    def draw_bucket(cx: int, top_y: int, bot_y: int, rx: int = 4) -> None:
        for by in range(top_y + 1, bot_y + 1):
            for bx in range(cx - rx, cx + rx + 1):
                if bx == cx - rx or bx == cx + rx:
                    col = st[1]
                elif bx < cx - 1:
                    col = st[5]
                elif bx <= cx + 1:
                    col = st[4]
                else:
                    col = st[2]
                if by == (top_y + bot_y) // 2 and bx not in (cx - rx, cx + rx):
                    col = st[3] if col == st[4] else st[2]  # corrugated metal rib
                c.set(bx, by, col)
        c.hline(cx - rx + 1, cx + rx - 1, bot_y, st[1])
        # 3/4 Elliptical bucket mouth rim
        c.fill_ellipse(cx, top_y + 1, rx, 1.6, st[2])
        c.hline(cx - rx + 1, cx + rx - 1, top_y, st[6])

    # 2. Two-Tier Painted Green-and-Wood Florist Step Rack (x=2..61, y=10..28)
    # Upper back wooden/green shelf (x=3..60, y=10..18)
    _draw_top_plane(c, 3, 10, 60, 15, md[0], md[2], md[3], md[4], md[5], md[0], grain=False)
    c.fill_rect(3, 15, 60, 19, md[1])

    # 3. Back Tier Buckets &Lush Flowers (y=2..14)
    # Back Bucket 1 (cx=10): Tall Golden Sunflowers (Himawari)
    draw_bucket(10, 8, 13, rx=4)
    c.fill_ellipse(10, 7, 5.2, 3.5, fl[2])
    for fx, fy in ((7, 4), (11, 3), (14, 5), (9, 7)):
        c.fill_ellipse(fx, fy, 2.0, 1.8, yl[4])
        c.set(fx - 1, fy - 1, yl[5])
        c.set(fx + 1, fy - 1, yl[5])
        c.set(fx - 1, fy + 1, or_[4])
        c.set(fx, fy, dw[2])  # dark sunflower seed center!
    for lx, ly in ((5, 6), (13, 7), (6, 8), (15, 7)):
        c.set(lx, ly, gr[3])

    # Back Bucket 2 (cx=23): Deep Crimson Velvet Roses
    draw_bucket(23, 8, 13, rx=4)
    c.fill_ellipse(23, 7, 5.0, 3.4, fl[1])
    for rx_, ry_ in ((20, 4), (23, 3), (26, 4), (21, 6), (25, 6)):
        c.fill_rect(rx_ - 1, ry_ - 1, rx_ + 1, ry_ + 1, rd[2])
        c.set(rx_ - 1, ry_ - 1, rd[4])
        c.set(rx_, ry_, rd[3])
        c.set(rx_, ry_ + 1, rd[0])
    for lx, ly in ((18, 6), (22, 7), (27, 7), (24, 5)):
        c.set(lx, ly, fl[4])

    # Back Bucket 3 (cx=37): Pastel Pink & Magenta Spring Tulips
    draw_bucket(37, 8, 13, rx=4)
    c.fill_ellipse(37, 7, 5.0, 3.2, fl[2])
    for tx, ty, col_hi, col_md in (
        (34, 4, pk[5], pk[3]),
        (37, 3, pk[5], pk[4]),
        (40, 4, wh[6], pk[4]),
        (35, 6, pk[4], pk[2]),
        (39, 6, pk[5], pk[3]),
    ):
        c.fill_rect(tx, ty, tx + 1, ty + 1, col_md)
        c.set(tx, ty, col_hi)
        c.set(tx, ty + 2, gr[4])  # upright tulip stem/leaf
    for lx in (33, 36, 41):
        c.vline(lx, 6, 8, gr[3])

    # Back Bucket 4 (cx=51): Kraft-Paper & Cellophane Wrapped Gift Bouquets!
    draw_bucket(51, 8, 13, rx=5)
    # Two flared kraft/pink wrapping cones overflowing with mixed blooms
    for bx, wrap_lt, wrap_md in ((48, cr[6], cr[4]), (54, pk[5], kn[4])):
        # Paper bouquet cone
        c.fill_rect(bx - 2, 5, bx + 2, 8, wrap_md)
        c.hline(bx - 3, bx + 3, 4, wrap_lt)
        c.hline(bx - 1, bx + 1, 8, rd[3])  # red ribbon bow!
        # Tiny colorful flowers inside bouquet cone
        c.set(bx - 1, 3, yl[5])
        c.set(bx + 1, 3, rd[4])
        c.set(bx, 4, pk[4])
        c.set(bx - 2, 4, gr[4])
        c.set(bx + 2, 4, wh[6])

    # 4. Lower Stepped Wooden Bench & Front Row Flower Buckets (x=2..61, y=17..28)
    _draw_top_plane(c, 2, 17, 61, 22, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)
    # Wooden front skirt & legs (y=22..28)
    c.fill_rect(3, 22, 60, 26, wd[2])
    c.hline(3, 60, 26, dw[0])
    for lx in (3, 29, 58):
        c.fill_rect(lx, 22, lx + 2, 28, wd[3])
        c.stroke_rect(lx, 22, lx + 2, 28, dw[0])

    # Front Bucket 1 (cx=10, y=19..28): Red & Pink Mother's Day Carnations + Baby's Breath
    draw_bucket(10, 20, 27, rx=4)
    c.fill_ellipse(10, 19, 4.8, 2.8, fl[2])
    for cx_, cy_, cc in ((8, 17, rd[4]), (11, 16, pk[4]), (13, 18, rd[3]), (9, 19, pk[5]), (12, 19, rd[4])):
        c.fill_rect(cx_, cy_, cx_ + 1, cy_ + 1, cc)
    c.set(7, 18, wh[6])
    c.set(11, 18, wh[6])
    c.set(14, 17, wh[6])

    # Front Bucket 2 (cx=23, y=19..28): Cheerful White & Yellow Daisies / Kiku Chrysanthemums
    draw_bucket(23, 20, 27, rx=4)
    c.fill_ellipse(23, 19, 4.8, 2.8, fl[3])
    for dx, dy in ((20, 17), (23, 16), (26, 17), (21, 19), (25, 19)):
        c.fill_rect(dx - 1, dy, dx + 1, dy, wh[6])
        c.vline(dx, dy - 1, dy + 1, wh[6])
        c.set(dx, dy, yl[4])

    # Front Bucket 3 (cx=36, y=19..28): Bright Orange Marigolds & Gerberas
    draw_bucket(36, 20, 27, rx=4)
    c.fill_ellipse(36, 19, 4.8, 2.8, fl[2])
    for gx, gy in ((34, 17), (37, 16), (39, 18), (35, 19)):
        c.fill_rect(gx - 1, gy - 1, gx + 1, gy, or_[4])
        c.set(gx - 1, gy - 1, yl[5])
        c.set(gx, gy, rd[2])

    # Front Right (x=44..59, y=17..28): Wooden Crate of Cute Terracotta Potted Flowers + Yellow Price Tag!
    c.fill_rect(44, 20, 59, 28, dw[0])
    c.fill_rect(45, 21, 58, 27, cd[3])
    c.hline(45, 58, 21, cd[5])
    c.hline(45, 58, 24, dw[1])
    # Three tiny terracotta flowerpots nestled in crate
    for px, fc in ((47, pk[4]), (51, yl[5]), (55, rd[4])):
        c.fill_rect(px - 1, 19, px + 1, 20, brk[5])  # terracotta pot rim
        c.fill_rect(px - 1, 17, px + 1, 18, fl[3])
        c.set(px, 16, fc)
        c.set(px - 1, 17, fc)
    # Cheerful yellow Shotengai florist price tag ("100円")
    c.fill_rect(49, 22, 54, 26, yl[5])
    c.stroke_rect(49, 22, 54, 26, rd[2])
    c.hline(50, 53, 24, rd[3])

    c.save("jp-j12-florist-bucket-st")


# ==============================================================================
# 4. jp-j12-used-book-wagon (64x32, 4x2, Class B)
# Jinbocho-style secondhand bookstore sidewalk wooden bin packed with aged
# paperbacks, vintage magazines and a bold handwritten '100円' sign.
# ==============================================================================
def gen_used_book_wagon() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    md = P["midori"]
    tl = P["teal"]
    st = P["steel"]
    kr = P["kuro"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Caster Wheels & Under-Wagon Wooden Frame (x=3..60, y=19..29)
    # Four dark rubber & steel caster wheels at corners/mid
    for wx in (5, 22, 40, 56):
        c.fill_rect(wx, 27, wx + 2, 29, kr[1])
        c.set(wx + 1, 27, st[4])

    # Lower shelf & under-carriage frame (x=4..59, y=20..27)
    c.fill_rect(4, 20, 59, 26, dw[1])
    c.hline(4, 59, 26, dw[0])

    # Twine-tied vintage magazine stacks & cardboard bargain box on lower shelf (y=21..25)
    # Left twine-tied yellowed book bundle
    c.fill_rect(9, 21, 19, 25, cr[4])
    c.stroke_rect(9, 21, 19, 25, dw[0])
    c.hline(10, 18, 22, cr[5])
    c.vline(14, 21, 25, rd[3])  # red/brown packing twine
    # Center cardboard box of overflow paperbacks
    c.fill_rect(25, 21, 38, 25, cd[4])
    c.stroke_rect(25, 21, 38, 25, dw[0])
    c.hline(26, 37, 22, cd[5])
    c.fill_rect(29, 23, 34, 24, wh[5])
    # Right stack of bundled newspapers/manga
    c.fill_rect(43, 21, 53, 25, kn[4])
    c.stroke_rect(43, 21, 53, 25, dw[0])
    c.hline(44, 52, 23, bl[3])
    c.vline(48, 21, 25, cd[2])

    # Sturdy vertical wooden wagon legs
    for lx in (3, 30, 58):
        c.fill_rect(lx, 19, lx + 2, 27, wd[3])
        c.stroke_rect(lx, 19, lx + 2, 27, dw[0])
        c.vline(lx + 1, 20, 26, cd[4])

    # 3. Deep 3/4 Slanted Jinbocho Wooden Book Trough Bin (x=2..61, y=6..20)
    c.fill_rect(2, 6, 61, 20, dw[0])
    c.fill_rect(4, 7, 59, 17, dw[2])
    # Back & side thick cedar boards (3/4 top edge visible!)
    c.hline(3, 60, 6, dw[0])
    c.hline(3, 60, 7, cd[5])
    c.fill_rect(2, 6, 4, 20, wd[4])
    c.stroke_rect(2, 6, 4, 20, dw[0])
    c.vline(3, 7, 18, cd[5])
    c.fill_rect(59, 6, 61, 20, wd[3])
    c.stroke_rect(59, 6, 61, 20, dw[0])
    c.vline(60, 7, 18, cd[4])

    # Internal wooden compartment dividers (x=18, 33, 47)
    for dx in (18, 33, 47):
        c.vline(dx, 7, 17, cd[4])

    # 4. Compartment 1 (x=5..17, y=8..17): Crammed Rows of Showa Bunkobon Paperbacks (2 rows front/back!)
    spine_cols_1 = [rd[3], cr[5], bl[3], gr[3], cr[4], or_[3], nv[3], yl[4], rd[2], tl[3], cr[5], md[3]]
    for idx, bx in enumerate(range(5, 17)):
        sc = spine_cols_1[idx % len(spine_cols_1)]
        # Back row paperback (y=8..12)
        c.set(bx, 8, cr[5])  # aged page top edge
        c.vline(bx, 9, 12, sc)
        # Front row paperback (y=12..16)
        sc2 = spine_cols_1[(idx + 5) % len(spine_cols_1)]
        c.set(bx, 12, cr[4])
        c.vline(bx, 13, 16, sc2)
        if idx % 3 == 1:
            c.set(bx, 14, wh[6])  # tiny white author/title label block on spine!

    # 5. Compartment 2 (x=19..32, y=8..17): Aged Yellowed Novels & Manga Tankobon Spines
    spine_cols_2 = [yl[4], bl[4], rd[4], wh[5], gr[4], or_[4], nv[2], cr[5], rd[3], tl[4], yl[5], md[4], bl[3]]
    for idx, bx in enumerate(range(19, 32)):
        sc = spine_cols_2[idx % len(spine_cols_2)]
        c.set(bx, 8, cr[4])
        c.vline(bx, 9, 12, sc)
        sc2 = spine_cols_2[(idx + 4) % len(spine_cols_2)]
        c.set(bx, 12, cr[5])
        c.vline(bx, 13, 16, sc2)
        if idx % 2 == 0:
            c.set(bx, 15, rd[3] if sc2 != rd[3] else yl[5])

    # 6. Compartment 3 (x=34..46, y=8..17): Face-Out Retro Showa Weekly Magazines ("週刊")!
    # Left magazine cover (x=35..39, y=9..16)
    c.fill_rect(35, 9, 39, 16, wh[6])
    c.hline(35, 39, 9, rd[3])   # bold red magazine masthead bar!
    c.fill_rect(36, 11, 38, 14, bl[4])
    c.set(37, 12, yl[5])
    # Right magazine cover (x=41..45, y=9..16)
    c.fill_rect(41, 9, 45, 16, yl[5])
    c.hline(41, 45, 9, nv[2])   # navy masthead bar
    c.fill_rect(42, 11, 44, 14, rd[4])
    c.set(43, 12, wh[6])

    # 7. Compartment 4 (x=48..58, y=8..17): Stacked Thick Vintage Hardcovers & Tied Bundles
    # Flat horizontal stacks of thick hardcover tomes showing cream page edges
    c.fill_rect(49, 8, 57, 11, nv[2])
    c.hline(49, 57, 11, cr[4])
    c.fill_rect(49, 12, 57, 14, rd[2])
    c.hline(49, 57, 14, cr[5])
    c.fill_rect(49, 15, 57, 16, md[2])
    c.vline(53, 8, 16, sw[5])  # hemp twine tying stack

    # Front Wooden Retaining Lip of Book Wagon (y=17..20)
    c.hline(3, 60, 17, cd[5])
    c.hline(3, 60, 18, wd[3])
    c.hline(3, 60, 19, wd[2])
    c.hline(2, 61, 20, dw[0])

    # 8. Iconic Bold Handwritten "100円" Bargain Signboard Mounted on Center Back! (x=21..42, y=1..8)
    c.fill_rect(21, 1, 42, 8, rd[2])
    c.stroke_rect(21, 1, 42, 8, dw[0])
    c.fill_rect(22, 2, 41, 7, yl[5])
    # Crisp pixel "1" (x=24, y=3..6)
    c.vline(24, 3, 6, rd[2])
    c.set(23, 4, rd[2])
    # Crisp pixel "0" (x=27..29, y=3..6)
    c.stroke_rect(27, 3, 29, 6, rd[2])
    # Crisp pixel "0" (x=31..33, y=3..6)
    c.stroke_rect(31, 3, 33, 6, rd[2])
    # Crisp pixel "円" glyph (x=36..39, y=3..6)
    c.vline(36, 3, 6, dw[1])
    c.vline(39, 3, 6, dw[1])
    c.hline(36, 39, 3, dw[1])
    c.hline(36, 39, 5, dw[1])
    c.vline(37, 3, 4, dw[1])

    c.save("jp-j12-used-book-wagon")


# ==============================================================================
# 5. jp-j12-used-book-shelves (64x48, 4x3, Class A)
# Towering dark-cedar secondhand bookshop shelving crammed tightly with yellowed
# vintage hardcovers, bunkobon paperbacks and a tiny wooden step-stool.
# ==============================================================================
def gen_used_book_shelves() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    nv = P["navy"]
    md = P["midori"]
    tl = P["teal"]
    ch = P["cha"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow (main bookcase + protruding step-stool)
    c.shadow_rect(4, 41, 60, 45, pv[0], pv[1])
    c.shadow_rect(41, 43, 56, 47, pv[0], pv[1])

    # 2. Towering Dark-Cedar 3-Bay Bookcase Body (x=3..59, y=4..43)
    c.fill_rect(3, 11, 59, 43, dw[0])

    # Class A 3/4 Top Plane (x=3..59, y=4..11: 8px deep per view34-pairs.png bookshelf rule!)
    _draw_top_plane(c, 3, 4, 59, 11, dw[0], dw[3], dw[4], wd[4], cd[4], dw[1], grain=True)

    # Overflow Stacks of Antique Books & Tied Yellowed Manuscripts Piled on Top! (y=1..8)
    # Left overflow stack (x=8..20, y=2..8)
    c.fill_rect(8, 5, 20, 8, nv[1])
    c.hline(9, 19, 5, nv[3])
    c.hline(9, 19, 7, cr[4])  # cream page block
    c.fill_rect(10, 2, 18, 5, mp[2])
    c.hline(11, 17, 2, mp[4])
    c.hline(11, 17, 4, cr[5])
    # Right twine-tied yellowed old journal stack on top (x=39..52, y=2..8)
    c.fill_rect(39, 3, 52, 8, dw[1])
    c.fill_rect(40, 3, 51, 5, cr[5])  # 3/4 paper top
    c.fill_rect(40, 6, 51, 7, cr[3])
    c.vline(45, 3, 7, rd[2])          # twine tie
    c.hline(40, 51, 4, rd[2])

    # Outer & Inner Vertical Dark-Cedar Bookcase Pillars (x=3..5, x=21..22, x=40..41, x=57..59)
    for px1, px2 in ((3, 5), (21, 22), (40, 41), (57, 59)):
        c.fill_rect(px1, 11, px2, 43, dw[3])
        c.vline(px1, 11, 43, dw[0])
        c.vline(px2, 11, 43, dw[0])
        if px2 - px1 >= 2:
            c.vline(px1 + 1, 12, 42, wd[3])

    # Helper to cram a shelf bay with dense varied vintage hardcovers, slipcases & horizontal top jam-ins
    palette_spines = [
        (nv[2], yl[4]),   # navy cloth + gold foil band
        (mp[3], cr[5]),   # burgundy hardcover + cream title label
        (cr[4], dw[2]),   # yellowed Japanese chitsu/slipcase
        (md[2], yl[4]),   # forest green cloth + gold band
        (ch[3], wh[5]),   # brown leather + white label
        (rd[3], yl[5]),   # crimson bunkobon
        (bl[3], wh[6]),   # blue bunkobon
        (sw[3], dw[1]),   # aged kraft spine
        (tl[2], cr[5]),   # dark teal anthology
        (or_[3], wh[5]),  # vintage orange paperback
    ]

    shelf_tiers = [
        (12, 20),  # Upper shelf
        (22, 30),  # Middle shelf
        (32, 40),  # Lower shelf
    ]
    bays = [
        (6, 20),   # Left bay
        (23, 39),  # Center bay
        (42, 56),  # Right bay
    ]

    for t_idx, (sy1, sy2) in enumerate(shelf_tiers):
        for b_idx, (bx1, bx2) in enumerate(bays):
            # Deep dark wood shelf recess
            c.fill_rect(bx1, sy1, bx2, sy2, dw[1])
            c.hline(bx1, bx2, sy1, dw[0])

            # Cram vertical book spines tightly across the bay!
            x = bx1
            book_i = t_idx * 7 + b_idx * 3
            while x <= bx2:
                bw = 2 if ((x + t_idx) % 3 == 0 and x + 1 <= bx2) else 1
                top_off = 1 if ((x + b_idx + t_idx) % 4 != 0) else 2
                sc, lbl = palette_spines[book_i % len(palette_spines)]
                by_top = sy1 + top_off
                # 1px cream/aged page top peek in 3/4!
                c.hline(x, x + bw - 1, by_top, cr[4] if book_i % 2 == 0 else cr[3])
                c.fill_rect(x, by_top + 1, x + bw - 1, sy2, sc)
                # Spine title band / gold foil / library number sticker
                c.hline(x, x + bw - 1, by_top + 2, lbl)
                if sy2 - by_top >= 6 and book_i % 2 == 1:
                    c.set(x, sy2 - 1, wh[5])
                x += bw
                book_i += 1

            # Jammed horizontal book lying flat on top of vertical books in alternating bays!
            if (t_idx + b_idx) % 2 == 1:
                hx1 = bx1 + 2
                hx2 = min(bx1 + 8, bx2 - 1)
                c.hline(hx1, hx2, sy1 + 1, rd[3] if t_idx == 0 else bl[3])
                c.hline(hx1, hx2, sy1 + 2, cr[5])

        # Horizontal Dark-Cedar Shelf Plank below tier (sy2+1 .. sy2+2)
        c.hline(5, 57, sy2 + 1, wd[4])
        c.hline(5, 57, sy2 + 2, dw[0])

    # Hanging Vertical White Category Tags ("文学", "歴史", "古書") clipped to shelf beams!
    for tx, ty in ((12, 20), (30, 20), (26, 30)):
        c.fill_rect(tx, ty, tx + 2, ty + 4, cr[6])
        c.vline(tx + 1, ty + 1, ty + 3, dw[1])
        c.hline(tx, tx + 2, ty, rd[3])

    # 3. Foreground Right Prop (x=42..55, y=34..46): Cute Wooden 2-Step Library Footstool (Fumidai)!
    # Upper 3/4 cedar step top (x=43..54, y=34..38: 5px deep!)
    _draw_top_plane(c, 43, 34, 54, 38, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=False)
    # Stool side legs & lower front step tread (x=42..55, y=39..45)
    c.fill_rect(43, 39, 54, 44, dw[1])
    # Lower protruding front step (x=42..55, y=40..42)
    c.fill_rect(42, 40, 55, 42, cd[4])
    c.stroke_rect(42, 40, 55, 42, dw[0])
    c.hline(43, 54, 41, cd[6])
    # Stool front legs touching floor at y=45
    c.fill_rect(42, 42, 44, 45, wd[3])
    c.stroke_rect(42, 42, 44, 45, dw[0])
    c.fill_rect(53, 42, 55, 45, wd[3])
    c.stroke_rect(53, 42, 55, 45, dw[0])

    c.save("jp-j12-used-book-shelves")


# ==============================================================================
# 6. jp-j12-barber-pole-retro (32x48, 2x3, Class A)
# Classic freestanding chrome-capped Japanese Showa barbershop red-white-and-blue
# diagonal striped rotating glass barber pole.
# ==============================================================================
def gen_barber_pole_retro() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Elliptical ground contact shadow
    c.shadow_oval(16.0, 44.5, 9.5, 3.0, pv[0], pv[1])

    # 2. Freestanding Showa Enamel & Cast-Iron Pedestal Base (x=7..24, y=35..45)
    # Bottom heavy dark-steel foot ring (y=42..45)
    c.fill_ellipse(15.5, 43.5, 8.2, 2.2, st[1])
    c.fill_ellipse(15.5, 42.5, 8.0, 2.0, st[3])
    c.hline(10, 20, 42, st[5])

    # Retro Cream-Enamel Sign Pedestal Box (x=8..23, y=35..42)
    _draw_top_plane(c, 8, 34, 23, 38, st[0], cw[3], cw[4], wh[5], wh[6], st[1], grain=False)
    c.fill_rect(8, 38, 23, 42, st[0])
    c.fill_rect(9, 38, 22, 41, cr[5])
    c.vline(9, 38, 41, wh[6])
    c.vline(22, 38, 41, cr[3])
    # Tiny red-and-blue "理容" emblem badge on pedestal front!
    c.fill_rect(11, 39, 20, 40, bl[3])
    c.hline(11, 15, 39, rd[3])
    c.set(15, 39, wh[6])
    c.set(16, 40, wh[6])

    # Lower Chrome Elliptical Cylinder Collar (cx=15.5, cy=34, rx=6.5, ry=2.2)
    c.fill_ellipse(15.5, 34.5, 6.5, 2.2, st[1])
    c.fill_ellipse(15.5, 33.8, 6.2, 2.0, st[4])
    c.hline(11, 19, 34, st[6])

    # 3. Rotating Glass Cylinder with Crisp Red-White-Blue Diagonal Helix! (x=9..22, y=12..34)
    for y in range(12, 34):
        for x in range(9, 23):
            if x == 9 or x == 22:
                c.set(x, y, st[0])
                continue
            # Diagonal helix phase (period 9: 3px Red, 3px White, 3px Royal Blue)
            phase = (x + y) % 9
            # Cylindrical left-to-right shading factor (lit left-center, shaded right edge)
            if x in (10, 11):
                shade = 1   # left soft roll-off
            elif x in (12, 13, 14, 15):
                shade = 2   # bright lit core
            elif x in (16, 17, 18):
                shade = 1   # midtone
            else:
                shade = 0   # right cylinder shadow

            if phase in (0, 1, 2):
                # Crimson Red stripe
                col = rd[4] if shade == 2 else (rd[3] if shade == 1 else rd[1])
            elif phase in (3, 4, 5):
                # Crisp White stripe
                col = wh[6] if shade == 2 else (wh[5] if shade == 1 else cw[3])
            else:
                # Classic Royal Blue stripe
                col = bl[4] if shade == 2 else (bl[3] if shade == 1 else nv[2])
            c.set(x, y, col)

    # Outer Clear Glass Tube Specular Reflection Streak (x=11..12) & Glass Rim Tint (x=21)!
    for y in range(13, 33):
        if y % 5 != 0:
            c.set(11, y, wh[6])
        if y % 2 == 0:
            c.set(21, y, gl[3] if c.get(21, y) == cw[3] else c.get(21, y))

    # Thin vertical chrome guard rods flanking the glass cylinder (x=9 and x=22)
    c.vline(9, 12, 34, st[4])
    c.vline(8, 12, 34, st[1])
    c.vline(22, 12, 34, st[3])
    c.vline(23, 12, 34, st[0])

    # 4. Class A 3/4 Elliptical Chrome Dome Cap (y=8..13: 6px deep ellipse cap per view34-guide.png!)
    c.fill_ellipse(15.5, 11.5, 7.2, 2.8, st[0])
    c.fill_ellipse(15.5, 11.0, 6.6, 2.4, st[3])
    c.fill_ellipse(15.0, 10.4, 5.4, 1.9, st[5])
    c.fill_ellipse(14.2, 10.0, 3.4, 1.2, st[6])
    c.hline(12, 16, 9, wh[6])

    # 5. Glowing Milky-White Showa Lamp Globe Finial on Top! (cx=15.5, cy=5.2, y=2..9)
    c.fill_ellipse(15.5, 5.2, 4.0, 3.4, st[1])
    c.fill_ellipse(15.5, 5.2, 3.2, 2.7, cr[5])
    c.fill_ellipse(14.8, 4.6, 2.2, 1.9, cr[6])
    c.fill_rect(13, 3, 15, 4, wh[6])  # bright warm globe glow!
    c.hline(14, 17, 8, st[5])         # chrome neck ring under globe

    c.save("jp-j12-barber-pole-retro")


# ==============================================================================
# 7. jp-j12-barber-chair-shw (48x32, 3x2, Class B)
# Retro Japanese barbershop vintage cream-and-chrome reclining chair facing a
# wooden mirror counter with hot-towel steamer and tonic bottles. NO people!
# ==============================================================================
def gen_barber_chair_shw() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    gl = P["glass"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    pv = P["pavement"]

    # 1. Ground contact shadows (vanity counter, steamer stand, barber chair hydraulic base)
    c.shadow_rect(3, 21, 45, 26, pv[0], pv[1])
    c.shadow_oval(19.5, 28.0, 9.5, 2.8, pv[0], pv[1])

    # 2. Back-Left to Center (x=3..31, y=2..24): Showa Barbershop Mirror & Vanity Counter!
    # Wooden Mirror Frame & Cornice (x=4..30, y=2..13)
    c.fill_rect(4, 2, 30, 13, dw[0])
    c.hline(5, 29, 2, cd[4])   # 3/4 top cornice edge
    c.hline(5, 29, 3, wd[3])
    # Reflective Blue-Silver Barbershop Wall Mirror (x=6..28, y=4..12)
    c.fill_rect(6, 4, 28, 12, gl[4])
    c.hline(6, 28, 4, gl[3])
    c.fill_rect(7, 5, 27, 11, gl[5])
    # Diagonal mirror reflection streaks
    c.line(8, 5, 13, 10, gl[6])
    c.line(10, 5, 14, 9, wh[6])
    c.line(22, 6, 26, 10, gl[6])

    # Vanity Countertop (x=3..31, y=13..17: 5px deep 3/4 counter plane!)
    _draw_top_plane(c, 3, 13, 31, 17, dw[0], wd[3], cd[4], cd[5], cr[5], dw[1], grain=False)
    # Lower wooden vanity drawers & porcelain sink hint (x=3..31, y=17..23)
    c.fill_rect(3, 17, 31, 23, wd[2])
    c.stroke_rect(3, 17, 31, 23, dw[0])
    c.fill_rect(5, 18, 11, 21, wd[3])
    c.set(8, 19, yl[4])
    c.fill_rect(23, 18, 29, 21, wd[3])
    c.set(26, 19, yl[4])

    # Colorful Vintage Hair-Tonic Bottles & Shaving Mug on Vanity Counter! (y=9..15)
    # Emerald-green hair tonic bottle (x=6..7, y=10..14)
    c.fill_rect(6, 11, 7, 14, gr[3])
    c.set(6, 11, gr[5])
    c.set(6, 10, st[5])
    # Amber aftershave bottle (x=9..10, y=11..14)
    c.fill_rect(9, 11, 10, 14, or_[3])
    c.set(9, 11, yl[5])
    c.set(9, 10, st[6])
    # Cobalt-blue lotion bottle & white shaving-foam mug on right side of vanity (x=25..29, y=10..14)
    c.fill_rect(25, 11, 26, 14, bl[3])
    c.set(25, 11, bl[5])
    c.set(25, 10, st[5])
    c.fill_rect(28, 12, 29, 14, wh[6])
    c.set(28, 11, cd[4])  # badger shaving brush bristles!

    # 3. Back-Right (x=33..44, y=6..25): Classic Showa Hot-Towel Steamer ("タオルスチーマー")!
    # Lower White Enamel Stand Cabinet (x=33..44, y=17..25)
    c.fill_rect(33, 17, 44, 25, st[1])
    c.fill_rect(34, 18, 43, 24, cw[4])
    c.vline(34, 18, 24, wh[6])
    c.hline(35, 42, 20, tl[3])  # retro mint-teal trim stripe
    # Upper Chrome-and-Cream Hot-Towel Steamer Box (x=33..44, y=6..17)
    _draw_top_plane(c, 33, 6, 44, 11, st[0], cw[4], wh[5], wh[6], wh[6], st[2], grain=False)
    c.fill_rect(37, 5, 40, 6, st[4])  # top steam vent cap
    c.set(38, 5, wh[6])
    # Steamer Front Glass Door showing neatly rolled white hot oshibori towels! (x=34..43, y=11..17)
    c.fill_rect(34, 11, 43, 17, st[2])
    c.fill_rect(35, 12, 41, 15, gl[3])
    # Rolled white hot towels stacked inside steamer
    for tx in (36, 38, 40):
        c.set(tx, 13, wh[6])
        c.set(tx, 14, cr[6])
    c.set(42, 13, st[6])  # door latch handle
    c.set(35, 16, rd[4])  # glowing red heater pilot lamp!
    c.set(37, 16, gr[4])  # green ready switch

    # 4. Foreground Center (x=11..28, y=11..29): Unmanned Vintage Cream-Leather & Chrome Barber Chair!
    # Strictly 3/4 perspective (visible cushioned seat top plane + tufted backrest + front footrest, ZERO side-profile flat chair!)
    # Round Chrome Hydraulic Floor Base (cx=19.5, cy=27, y=24..28)
    c.fill_ellipse(19.5, 27.0, 5.2, 1.8, st[1])
    c.fill_ellipse(19.5, 26.5, 4.6, 1.5, st[4])
    c.hline(17, 21, 26, st[6])
    # Hydraulic center chrome column (x=18..21, y=22..26)
    c.fill_rect(18, 22, 21, 26, st[2])
    c.vline(19, 22, 26, wh[6])
    c.vline(20, 22, 26, st[5])

    # Tufted Ivory-Cream Leather Headrest & Backrest (x=14..24, y=10..18)
    # Headrest cushion (x=16..22, y=10..12)
    c.fill_rect(16, 10, 22, 12, dw[1])
    c.fill_rect(17, 10, 21, 11, cr[6])
    c.hline(17, 21, 12, cr[4])
    c.vline(19, 12, 13, st[5])  # chrome headrest post
    # Reclining tufted cream leather backrest (x=14..24, y=13..18)
    c.fill_rect(14, 13, 24, 18, dw[1])
    c.hline(15, 23, 13, wh[6])  # 3/4 top edge of cushion
    c.fill_rect(15, 14, 23, 17, cr[5])
    c.vline(15, 14, 17, cr[6])
    # Button-tufting dimples on backrest
    for bx in (17, 19, 21):
        c.set(bx, 15, cr[2])
        c.set(bx, 16, cr[6])

    # Deep 3/4 Cushioned Cream Seat Plane! (x=13..25, y=18..22: 5px visible seat depth!)
    c.fill_rect(13, 18, 25, 22, dw[1])
    c.fill_rect(14, 18, 24, 20, cr[6])
    c.hline(14, 24, 18, wh[6])
    c.hline(14, 24, 21, cr[4])  # thick seat front bolster

    # Gleaming Chrome Armrests with Cream Padded Tops (left x=12..14, right x=24..26, y=16..21)
    for ax in (12, 24):
        c.fill_rect(ax, 16, ax + 1, 21, st[1])
        c.hline(ax, ax + 1, 16, wh[6])
        c.hline(ax, ax + 1, 17, cr[5])
        c.vline(ax, 18, 20, st[5])

    # Front Cast-Iron & Chrome Extending Footrest Apron (x=15..23, y=23..29)
    c.vline(16, 22, 27, st[4])
    c.vline(22, 22, 27, st[3])
    c.fill_rect(15, 27, 23, 29, st[1])
    c.fill_rect(16, 27, 22, 28, st[5])
    for gx in (17, 19, 21):
        c.set(gx, 28, st[2])  # classic waffle-grid metal footrest texture!

    c.save("jp-j12-barber-chair-shw")


# ==============================================================================
# 8. jp-j12-laundry-press-cnt (64x32, 4x2, Class B)
# Unmanned Showa neighborhood dry-cleaner reception counter with overhead rail
# of plastic-wrapped pressed shirts, suits and vintage cleaning price chart.
# NO people!
# ==============================================================================
def gen_laundry_press_cnt() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Overhead Chrome Garment Rail & Plastic-Wrapped Pressed Clothes (x=4..44, y=2..17)
    # Vertical steel pipe supports rising from behind counter (x=5 and x=43)
    c.vline(5, 2, 16, st[4])
    c.vline(6, 2, 16, st[2])
    c.vline(43, 2, 16, st[4])
    c.vline(44, 2, 16, st[2])
    # Horizontal top chrome garment pipe (x=5..44, y=2..3)
    c.hline(5, 44, 2, wh[6])
    c.hline(5, 44, 3, st[3])

    # Five Crisp Pressed Garments in Poly-Wrap Hanging on Rail (x=8..41, y=4..15)
    garments = [
        # (cx, body_lt, body_md, body_dk, collar_col, tag_col)
        (10, wh[6], cw[4], cw[3], bl[4], pk[4]),   # Pressed white dress shirt + blue tie
        (17, nv[3], nv[2], nv[1], wh[6], yl[5]),   # Dark navy business suit jacket
        (24, cr[6], cd[5], cd[4], cr[5], pk[4]),   # Camel/tan trench coat
        (31, pk[5], pk[4], pk[3], wh[6], yl[5]),   # Pastel pink Showa blouse
        (38, tl[5], bl[4], bl[3], wh[6], rd[4]),   # Sky-blue collared work shirt
    ]
    for gx, c_lt, c_md, c_dk, c_col, tag_c in garments:
        # Wire hanger hook & shoulders (y=3..5)
        c.set(gx, 3, st[5])
        c.set(gx, 4, tag_c)  # colored paper dry-cleaning claim tag at hanger neck!
        # Garment shoulders & torso (x=gx-2..gx+2, y=5..14)
        c.fill_rect(gx - 2, 6, gx + 2, 14, c_md)
        c.hline(gx - 1, gx + 1, 5, c_lt)
        c.vline(gx - 2, 6, 14, c_lt)
        c.vline(gx + 2, 6, 14, c_dk)
        # V-neck collar / lapel detail
        c.set(gx, 6, c_col)
        c.set(gx, 7, c_col)
        # Clear poly-bag plastic wrap sheen border & diagonal glint!
        c.vline(gx - 3, 6, 14, gl[6] if gx % 2 == 0 else cw[5])
        c.set(gx - 1, 9, wh[6])
        c.set(gx, 10, wh[6])

    # 3. Back-Right (x=46..59, y=2..14): Vintage Showa Cleaning Price Chart ("クリーニング料金表")!
    c.fill_rect(46, 2, 59, 14, bl[2])
    c.stroke_rect(46, 2, 59, 14, nv[0])
    c.fill_rect(47, 5, 58, 13, cr[6])
    # Blue header banner ("料金表")
    c.hline(47, 58, 3, bl[4])
    for hx in (49, 52, 55):
        c.set(hx, 3, wh[6])
    # Neat price chart rows (item name left in navy, yen price right in red!)
    for ry in (6, 8, 10, 12):
        c.hline(48, 52, ry, nv[3])
        c.hline(54, 57, ry, rd[3])

    # 4. Unmanned Showa Dry-Cleaner Reception Counter (x=3..60, y=15..28)
    # Class B Deep 3/4 Pastel Sky-Blue Formica Countertop (x=3..60, y=15..21: 7px deep!)
    _draw_top_plane(c, 3, 15, 60, 21, dw[0], gl[4], gl[5], gl[6], wh[6], dw[1], grain=False)
    # Warm cedar edge trim along front of Formica top
    c.hline(4, 59, 20, cd[5])

    # Countertop Props (Unmanned!):
    # Left (x=8..18, y=12..18): Stack of Freshly Pressed White Shirts Bound in Blue Paper Band!
    c.fill_rect(8, 13, 18, 18, cw[2])
    c.fill_rect(9, 13, 17, 15, wh[6])   # 3/4 crisp folded shirt top
    c.fill_rect(9, 16, 17, 17, cw[5])   # folded layers front
    c.fill_rect(12, 13, 14, 17, bl[4])  # blue paper laundry belly-band!
    c.set(13, 14, wh[6])

    # Center-Left (x=23..26, y=14..18): Classic Chrome Desk Service Call-Bell ("チーン")
    c.hline(23, 26, 17, st[2])
    c.fill_rect(23, 15, 26, 16, st[5])
    c.hline(24, 25, 15, wh[6])
    c.set(24, 14, st[6])  # top bell plunger button

    # Center-Right (x=31..39, y=15..19): Pink Claim-Ticket Pad & Blue Ballpoint Pen Stand
    c.fill_rect(31, 16, 36, 18, pk[5])
    c.hline(31, 36, 16, rd[3])
    c.set(38, 17, nv[2])
    c.line(38, 16, 40, 13, bl[4])  # angled pen in holder!

    # Far Right on Counter (x=46..57, y=12..18): Sky-Blue Plastic Laundry Drop Basket
    c.fill_rect(46, 13, 57, 18, bl[2])
    c.hline(46, 57, 13, bl[5])
    c.fill_rect(47, 14, 56, 17, bl[3])
    # Folded colored clothes inside basket + mesh dots
    c.hline(48, 52, 13, wh[6])
    c.hline(52, 55, 13, yl[5])
    for mx in range(48, 56, 2):
        c.set(mx, 15, nv[1])
        c.set(mx + 1, 16, bl[4])

    # Counter Front Face (x=3..60, y=21..28): Retro Cream & Sky-Blue Striped Showa Paneling
    c.fill_rect(3, 21, 60, 28, dw[0])
    c.fill_rect(4, 21, 59, 27, cr[5])
    c.hline(4, 59, 21, cr[6])
    c.hline(4, 59, 24, bl[4])
    c.hline(4, 59, 25, tl[4])
    # Center Retro Sign Plaque on Counter Front (x=24..39, y=22..26)
    c.fill_rect(24, 22, 39, 26, bl[3])
    c.stroke_rect(24, 22, 39, 26, nv[1])
    for lx in (26, 29, 32, 35, 37):
        c.hline(lx, lx + 1, 24, wh[6])

    c.save("jp-j12-laundry-press-cnt")


# ==============================================================================
# 9. jp-j12-watch-repair-case (48x32, 3x2, Class B)
# Cozy Shotengai watchmaker glass showcase displaying wristwatches and eyeglasses
# beside a jeweler loupe, tiny screwdrivers and antique desk clock.
# ==============================================================================
def gen_watch_repair_case() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    gl = P["glass"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    md = P["midori"]
    tl = P["teal"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Left Unit (x=2..28, y=7..28): Illuminated Glass Watch & Eyeglass Showcase Counter!
    c.fill_rect(2, 13, 28, 28, dw[0])

    # Class B 3/4 Glass & Walnut Showcase Top (x=2..28, y=7..13: 7px deep!)
    _draw_top_plane(c, 2, 7, 28, 13, dw[0], dw[4], wd[3], cd[4], cd[5], dw[1], grain=False)
    # Recessed clear glass top pane (x=4..26, y=8..11)
    c.fill_rect(4, 8, 26, 11, gl[4])
    c.hline(4, 26, 8, gl[3])
    c.line(15, 8, 18, 11, wh[6])
    c.line(21, 8, 23, 10, gl[6])

    # Prop Atop Left Showcase (x=5..12, y=1..10): Antique Chiming Wooden Mantel/Desk Clock!
    c.fill_rect(5, 2, 12, 10, dw[0])
    c.hline(6, 11, 1, dw[0])
    c.hline(6, 11, 2, cd[5])   # arched wooden top highlight
    c.fill_rect(6, 3, 11, 9, wd[3])
    # Brass bezel & crisp white clock face (x=7..10, y=3..6)
    c.fill_rect(7, 3, 10, 6, yl[4])
    c.fill_rect(8, 4, 9, 5, wh[6])
    c.set(8, 4, dw[1])         # tiny clock hand!
    # Lower brass pendulum glass window (x=8..9, y=7..8)
    c.fill_rect(8, 7, 9, 8, yl[5])
    c.hline(5, 12, 9, cd[4])   # wooden clock plinth foot

    # Velvet Customer Inspection Pad on Showcase Right Top (x=17..25, y=8..11)
    c.fill_rect(17, 9, 25, 11, mp[2])
    c.stroke_rect(17, 9, 25, 11, yl[4])

    # Illuminated Glass Showcase Front Display (x=4..26, y=13..22)
    c.fill_rect(4, 13, 26, 22, gl[2])
    c.hline(4, 26, 13, wh[6])  # warm showcase tube light!

    # Upper Shelf (y=14..17): Burgundy Velvet Tray of 5 Gold & Silver Wristwatches!
    c.fill_rect(5, 15, 25, 17, mp[2])
    for wx, strap_c, bezel_c in (
        (7, dw[2], yl[5]),
        (11, st[4], wh[6]),
        (15, cd[3], yl[5]),
        (19, st[5], wh[6]),
        (23, dw[1], or_[4]),
    ):
        c.vline(wx, 14, 17, strap_c)  # watch band
        c.set(wx, 15, bezel_c)        # gleaming watch dial face!
        c.set(wx + 1, 15, wh[6])

    # Glass middle shelf divider at y=18
    c.hline(4, 26, 18, gl[6])

    # Lower Shelf (y=19..22): Emerald Velvet Tray Displaying Two Pairs of Classic Showa Eyeglasses!
    c.fill_rect(5, 20, 25, 22, tl[1])
    # Pair 1 (x=7..13): Tortoiseshell eyeglasses
    c.stroke_rect(7, 19, 9, 21, cd[4])
    c.set(8, 20, gl[6])
    c.set(10, 20, yl[4])  # bridge
    c.stroke_rect(11, 19, 13, 21, cd[4])
    c.set(12, 20, wh[6])
    # Pair 2 (x=17..23): Silver wire-rim round Showa glasses
    c.stroke_rect(17, 19, 19, 21, st[5])
    c.set(18, 20, wh[6])
    c.set(20, 20, st[6])
    c.stroke_rect(21, 19, 23, 21, st[5])
    c.set(22, 20, gl[6])

    # Lower Dark-Walnut Showcase Base Plinth (x=3..27, y=23..28)
    c.hline(3, 27, 23, cd[4])
    c.fill_rect(3, 24, 27, 27, dw[3])
    c.fill_rect(6, 25, 14, 26, dw[2])
    c.fill_rect(16, 25, 24, 26, dw[2])

    # 3. Right Unit (x=29..45, y=2..28): Watchmaker Precision Repair Desk & Mini Wall Clocks!
    # Back Wooden Wall-Clock Pegboard Panel (x=30..44, y=2..12)
    c.fill_rect(30, 2, 44, 12, dw[0])
    c.fill_rect(31, 3, 43, 11, wd[3])
    c.hline(31, 43, 2, cd[4])
    # Hanging Miniature Octagonal Showa Pendulum Wall Clock (x=32..36, y=3..10)
    c.fill_rect(32, 4, 36, 7, cd[4])
    c.fill_rect(33, 5, 35, 6, wh[6])
    c.set(34, 5, dw[0])
    c.fill_rect(33, 8, 35, 10, dw[2])
    c.set(34, 9, yl[5])  # brass pendulum bob!
    # Hanging Round Brass Wall Clock beside it (x=38..42, y=4..8)
    c.fill_ellipse(40.0, 6.0, 2.1, 2.1, yl[4])
    c.fill_rect(39, 5, 41, 7, wh[6])
    c.set(40, 6, dw[1])

    # Watchmaker's Precision Repair Desk (x=29..45, y=12..28)
    # Class B 3/4 Walnut Desk Top with Green Anti-Static Watchmaker Mat! (y=12..18: 7px deep!)
    _draw_top_plane(c, 29, 12, 45, 18, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=False)
    # Green precision repair mat inset (x=31..43, y=13..16)
    c.fill_rect(31, 13, 43, 16, md[3])
    c.hline(31, 43, 13, md[4])

    # Precision Tools on Repair Mat:
    # Black & Silver Jeweler's Loupe Eyepiece (x=32..34, y=13..15)
    c.fill_rect(32, 14, 33, 15, kr[1])
    c.set(32, 13, st[6])
    c.set(33, 13, gl[6])
    # Open gold pocket-watch movement & tiny brass gears on mat (x=35..37, y=14..15)
    c.set(35, 15, yl[5])
    c.set(36, 15, wh[6])
    c.set(37, 14, or_[4])
    # Mini Stand of Color-Coded Precision Micro-Screwdrivers (x=39..42, y=11..15)
    c.hline(39, 42, 14, st[4])
    c.vline(39, 12, 14, rd[4])
    c.vline(40, 12, 14, yl[5])
    c.vline(41, 12, 14, bl[4])
    # Articulated Brass Watchmaker Desk Lamp on Right Corner (x=42..45, y=6..13)
    c.vline(44, 8, 13, yl[4])
    c.line(44, 8, 41, 7, yl[5])
    c.hline(40, 42, 8, md[4])  # classic green banker/watchmaker lamp shade!
    c.set(41, 9, wh[6])        # warm bulb glow

    # Repair Desk Precision Tool Drawers & Leg Frame (x=29..45, y=18..28)
    c.fill_rect(29, 18, 45, 28, dw[0])
    c.fill_rect(30, 19, 34, 27, dw[2])  # kneehole recess
    # Right stack of 3 narrow watch-parts drawers (x=35..44, y=19..27)
    for dy in (19, 22, 25):
        c.fill_rect(35, dy, 44, dy + 1, wd[3])
        c.hline(35, 44, dy, cd[4])
        c.set(39, dy + 1, yl[5])
    # Left desk leg
    c.fill_rect(29, 18, 31, 28, wd[3])
    c.stroke_rect(29, 18, 31, 28, dw[0])

    c.save("jp-j12-watch-repair-case")


# ==============================================================================
# 10. jp-j12-record-shop-shw (48x48, 3x3, Class A)
# Nostalgic 1980s neighborhood music-shop rack stocked with bright city-pop
# vinyl sleeves, cassette singles and yellow top-10 hit chart tags.
# ==============================================================================
def gen_record_shop_shw() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 44, 46, pv[0], pv[1])

    # 2. Main 1980s Music-Shop Wooden Display Rack Body (x=3..44, y=4..44)
    c.fill_rect(3, 11, 44, 44, dw[0])

    # Class A 3/4 Top Canopy Box (x=3..44, y=4..11: 8px deep!)
    _draw_top_plane(c, 3, 4, 44, 11, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)

    # Top-Left Prop: Bright Yellow & Red "TOP 10 HIT" Pop Header Sign! (x=6..24, y=1..7)
    c.fill_rect(6, 1, 24, 7, rd[3])
    c.stroke_rect(6, 1, 24, 7, dw[0])
    c.fill_rect(7, 2, 23, 6, yl[5])
    # Bold pixel "TOP 10" strokes in red/navy
    c.hline(8, 10, 3, rd[3])
    c.vline(9, 3, 5, rd[3])    # T
    c.stroke_rect(12, 3, 14, 5, rd[3])  # O
    c.vline(16, 3, 5, rd[3])
    c.set(17, 3, rd[3])        # P
    c.vline(19, 3, 5, nv[2])   # 1
    c.stroke_rect(21, 3, 22, 5, nv[2])  # 0

    # Top-Right Prop: Black 12" Vinyl LP Disc Display Mascot! (cx=36, cy=4.5, y=1..8)
    c.fill_ellipse(36.0, 4.5, 4.2, 3.6, kr[0])
    c.fill_ellipse(36.0, 4.5, 3.4, 2.9, kr[1])
    # Diagonal vinyl groove sheen + bright crimson center record label!
    c.set(34, 3, kr[5])
    c.set(38, 6, kr[5])
    c.fill_rect(35, 4, 37, 5, rd[4])
    c.set(36, 4, wh[6])  # spindle hole

    # Vertical cedar side walls (x=3..4 and x=43..44)
    c.fill_rect(3, 11, 4, 44, wd[3])
    c.vline(3, 11, 44, dw[0])
    c.vline(4, 12, 43, cd[4])
    c.fill_rect(43, 11, 44, 44, wd[2])
    c.vline(44, 11, 44, dw[0])

    # 3. Tier 1 (x=5..42, y=12..24): Face-Out 1980s City-Pop 12" Vinyl LP Browser Bins!
    c.fill_rect(5, 12, 42, 23, dw[1])

    # Back peeking stacked LP edges behind each browser bin (3/4 flip-rack depth!)
    for sx in (6, 18, 30):
        c.hline(sx + 1, sx + 10, 12, wh[5])
        c.hline(sx, sx + 10, 13, cr[4])

    # LP Jacket 1 (x=6..16, y=14..23): Iconic Summer Blue Ocean & Palm City-Pop Album (with Red Obi Strip!)
    c.fill_rect(6, 14, 16, 23, bl[4])
    c.hline(6, 16, 14, bl[5])         # bright summer sky
    c.hline(8, 16, 18, pk[4])         # pink sunset horizon glow
    c.hline(8, 16, 19, wh[6])         # white poolside/surf line
    c.fill_rect(8, 20, 16, 23, tl[3]) # turquoise pool/ocean
    # Tiny dark palm tree silhouette on right of sleeve
    c.vline(14, 16, 19, nv[1])
    c.hline(13, 15, 16, nv[1])
    # Japanese Obi-strip wrapping left edge of LP jacket! (x=6..7)
    c.fill_rect(6, 14, 7, 23, rd[3])
    c.set(6, 16, wh[6])
    c.set(6, 18, yl[5])

    # LP Jacket 2 (x=18..29, y=14..23): Pastel Pink & Sunset Idol Pop LP (with White Obi Strip!)
    c.fill_rect(18, 14, 29, 23, pk[4])
    c.fill_rect(20, 15, 28, 22, pk[5])
    # Retro 80s diagonal neon stripes & portrait silhouette motif
    c.line(21, 21, 27, 15, or_[4])
    c.line(22, 22, 28, 16, yl[5])
    c.fill_rect(23, 17, 26, 20, rd[3])
    c.set(24, 17, wh[6])
    # White Obi-strip on left edge (x=18..19)
    c.fill_rect(18, 14, 19, 23, wh[6])
    c.set(18, 16, rd[3])
    c.set(18, 19, bl[3])

    # LP Jacket 3 (x=31..41, y=14..23): Night City Navy & Neon Yellow Jazz-Fusion LP (with Mint Obi Strip!)
    c.fill_rect(31, 14, 41, 23, nv[1])
    # Glowing 80s Tokyo skyline towers on cover
    c.fill_rect(34, 17, 35, 22, nv[3])
    c.fill_rect(37, 15, 39, 22, bl[3])
    for wy in (16, 18, 20):
        c.set(38, wy, yl[5])
    c.set(35, 18, pk[4])
    c.hline(33, 40, 22, or_[4])
    # Mint-green Obi-strip on left edge (x=31..32)
    c.fill_rect(31, 14, 32, 23, gr[4])
    c.set(31, 16, wh[6])
    c.set(31, 19, nv[1])

    # Wooden LP Retaining Rail (y=23..25) + Bright Yellow Top-10 Hit Chart Tags ("1位", "2位", "3位")!
    c.hline(5, 42, 23, cd[5])
    c.hline(5, 42, 24, wd[3])
    c.hline(5, 42, 25, dw[0])
    for tx in (9, 21, 34):
        c.fill_rect(tx, 22, tx + 4, 25, yl[5])
        c.stroke_rect(tx, 22, tx + 4, 25, rd[3])
        c.set(tx + 1, 23, rd[3])
        c.set(tx + 3, 23, nv[1])

    # 4. Tier 2 (x=5..42, y=26..34): 1980s Cassette Singles ("カセット") & 7-inch EP Rack!
    c.fill_rect(5, 26, 42, 33, dw[1])
    # Left Section (x=6..26, y=27..33): Neat Vertical Rows of Colorful Plastic Cassette Tape Cases!
    cassette_cols = [bl[4], pk[4], yl[5], rd[4], tl[4], or_[4], gr[4]]
    for idx, cx in enumerate(range(6, 27, 3)):
        cc = cassette_cols[idx % len(cassette_cols)]
        c.fill_rect(cx, 27, cx + 1, 33, cc)
        c.set(cx, 27, wh[6])       # white J-card top header
        c.set(cx, 30, wh[5])       # cassette spine title window
        c.vline(cx + 2, 27, 33, dw[0])

    # Right Section (x=28..41, y=27..33): Two 7-inch EP Single Picture Sleeves!
    # 7-inch EP 1 (x=28..34, y=27..33)
    c.fill_rect(28, 27, 34, 33, yl[4])
    c.fill_rect(29, 28, 33, 32, rd[4])
    c.set(31, 30, wh[6])
    # 7-inch EP 2 (x=35..41, y=27..33)
    c.fill_rect(35, 27, 41, 33, tl[4])
    c.fill_rect(36, 28, 40, 32, nv[2])
    c.hline(37, 39, 29, pk[4])

    # Tier 2 Shelf Lip (y=34..35)
    c.hline(5, 42, 34, cd[5])
    c.hline(5, 42, 35, dw[0])

    # 5. Tier 3 Lower Base (x=5..42, y=36..43): Dense Vinyl LP Spine Storage + Retro "MUSIC" Sticker Plaque!
    c.fill_rect(5, 36, 30, 42, dw[1])
    spine_mix = [rd[3], wh[5], bl[3], yl[4], nv[2], cr[4], pk[3], gr[3], or_[3], tl[3], wh[6], rd[4]]
    for idx, sx in enumerate(range(6, 30)):
        sc = spine_mix[idx % len(spine_mix)]
        c.set(sx, 36, cr[4])       # 3/4 top cardboard edge of sleeve
        c.vline(sx, 37, 42, sc)
        if idx % 3 == 0:
            c.set(sx, 38, wh[6])

    # Right Lower Wooden Panel with Retro 80s Red-Yellow "RECORD" Decal (x=31..42, y=36..42)
    c.fill_rect(31, 36, 42, 42, wd[3])
    c.vline(31, 36, 42, dw[0])
    c.fill_rect(33, 37, 40, 41, rd[3])
    c.hline(33, 40, 37, yl[5])
    for dx in (34, 36, 38):
        c.set(dx, 39, wh[6])

    c.save("jp-j12-record-shop-shw")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j12-bakery-tray-shelf", 4, 3, "A"),
    ("jp-j12-wagashi-glass-cnt", 4, 2, "B"),
    ("jp-j12-florist-bucket-st", 4, 2, "B"),
    ("jp-j12-used-book-wagon", 4, 2, "B"),
    ("jp-j12-used-book-shelves", 4, 3, "A"),
    ("jp-j12-barber-pole-retro", 2, 3, "A"),
    ("jp-j12-barber-chair-shw", 3, 2, "B"),
    ("jp-j12-laundry-press-cnt", 4, 2, "B"),
    ("jp-j12-watch-repair-case", 3, 2, "B"),
    ("jp-j12-record-shop-shw", 3, 3, "A"),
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
        "J12 Showa Bakery, Wagashi, Florist, Bookstore & Barber - Batch j12_b05 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_bakery_tray_shelf()
    gen_wagashi_glass_cnt()
    gen_florist_bucket_st()
    gen_used_book_wagon()
    gen_used_book_shelves()
    gen_barber_pole_retro()
    gen_barber_chair_shw()
    gen_laundry_press_cnt()
    gen_watch_repair_case()
    gen_record_shop_shw()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
