#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J14 Konbini, Vending & Daily Infrastructure — Batch j14_b10
(콘비니 음식·생활 인프라 마이크로소품 10종 — all 32x16 px / 2x1 tiles, Class C)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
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
                if (x in (x1, x2)) and (y in (y1, y2)):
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
        """Opaque stepped ground contact shadow on empty pixels."""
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


# ==============================================================================
# 1. jp-j14-konbini-bag-bnt (32x16, 2x1, Class C)
# White plastic konbini shopping bag beside a nori onigiri triangle and tiny
# silver canned coffee.
# ==============================================================================
def gen_konbini_bag_bnt() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    tl = P["tile"]
    st = P["steel"]
    kr = P["kuro"]
    fl = P["foliage"]
    gr = P["green"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.2, 13.6, 5.4, 1.6, pv[0], pv[1])
    c.shadow_oval(18.5, 13.6, 4.0, 1.4, pv[0], pv[1])
    c.shadow_oval(27.0, 13.5, 3.0, 1.3, pv[0], pv[1])

    # --- LEFT: Crinkly White Plastic Konbini Shopping Bag / Regi-Bukuro (x=2..12, y=1..13) ---
    # Two arched loop handles at top (left handle x=3..5, right handle x=9..11, y=1..4)
    c.hline(3, 5, 1, cw[4])
    c.set(3, 1, wh[6])
    c.vline(3, 2, 4, wh[6])
    c.vline(5, 2, 4, cw[2])
    c.vline(2, 2, 4, cw[1])

    c.hline(9, 11, 1, cw[3])
    c.vline(9, 2, 4, cw[4])
    c.vline(11, 2, 4, cw[2])
    c.vline(12, 2, 4, cw[0])

    # Groceries peeking inside the open top of the bag (x=5..9, y=3..4)
    c.fill_rect(6, 3, 7, 4, or_[4])   # golden snack / bread corner
    c.set(6, 3, yl[5])
    c.set(8, 3, gr[4])                # green tea bottle cap peeking out
    c.set(8, 4, gr[3])

    # Plump crinkled white plastic bag body (x=2..12, y=5..13)
    c.fill_rect(2, 5, 12, 12, wh[5])
    c.vline(2, 5, 12, cw[1])
    c.vline(12, 5, 12, cw[0])
    c.hline(3, 11, 13, cw[1])
    c.hline(3, 11, 12, cw[3])
    # Top bag rim fold & sunlit left plastic highlights
    c.hline(3, 11, 5, wh[6])
    c.vline(3, 5, 11, wh[6])
    c.vline(4, 6, 11, wh[6])
    c.vline(11, 6, 12, cw[3])
    # Soft diagonal crinkle crease lines in plastic bag
    c.set(5, 7, cw[3])
    c.set(6, 11, cw[3])
    c.set(9, 6, cw[3])
    c.set(10, 11, cw[2])

    # Iconic Konbini Tri-Color Stripe Emblem printed across front of bag (x=5..10, y=8..10)
    c.hline(5, 10, 8, or_[4])
    c.hline(5, 10, 9, gr[4])
    c.hline(5, 10, 10, rd[3])
    c.set(5, 8, or_[5])
    c.set(5, 9, gr[5])

    # --- CENTER: Classic Triangular Nori Onigiri Rice Ball (x=14..22, y=5..13) ---
    # Konbini red tear-strip tip at very apex (x=18, y=5)
    c.set(18, 5, rd[4])
    # True stepped diagonal triangular silhouette widening smoothly from apex (y=6) to base (y=12)!
    tri_rows = [
        (6, 17, 19),
        (7, 17, 19),
        (8, 16, 20),
        (9, 16, 20),
        (10, 15, 21),
        (11, 15, 21),
        (12, 14, 22),
    ]
    for ry, x_l, x_r in tri_rows:
        c.hline(x_l, x_r, ry, wh[6] if ry <= 9 else wh[5])
        c.set(x_l, ry, cw[2] if ry <= 9 else cw[1])
        c.set(x_r, ry, cw[1] if ry <= 9 else cw[0])

    # Crisp dark nori seaweed sheet wrapping the lower-center triangle (y=8..13)
    c.hline(17, 19, 8, kr[1])
    c.fill_rect(17, 9, 19, 10, kr[1])
    c.fill_rect(16, 11, 20, 12, kr[1])
    c.vline(16, 11, 12, fl[0])         # subtle roasted green-black nori sheen
    c.set(17, 9, fl[0])
    c.vline(20, 11, 12, kr[0])
    # 3/4 bottom base edge (y=13: white rice corners at 15, 21 + dark nori wrap at 16..20)
    c.hline(15, 21, 13, kr[0])
    c.set(15, 13, cw[1])
    c.set(21, 13, cw[0])
    # Tiny salmon-red filling / label dot in center of nori wrap (x=18, y=10)
    c.set(18, 10, rd[4])
    c.set(18, 9, wh[6])

    # --- RIGHT: Tiny Silver & Navy Canned Coffee (Boss / Georgia style, x=24..29, y=4..13) ---
    # Cylindrical can body (x=24..29, y=6..13)
    c.fill_rect(24, 6, 29, 13, st[4])
    c.vline(24, 5, 12, st[1])
    c.vline(29, 5, 12, st[0])
    # Metallic silver upper half (y=6..8) + rich navy/gold coffee band (y=9..12)
    c.vline(25, 6, 8, wh[6])           # bright metallic left highlight
    c.vline(26, 6, 8, cw[5])
    c.vline(27, 6, 8, cw[3])
    c.vline(28, 6, 8, st[2])

    c.fill_rect(25, 9, 28, 11, nv[2])
    c.vline(25, 9, 11, bl[4])
    c.set(26, 10, yl[5])               # golden coffee emblem badge
    c.set(27, 10, or_[4])
    c.hline(25, 28, 12, yl[4])         # gold bottom pinstripe
    c.hline(25, 28, 13, st[1])

    # 3/4 elliptical metallic pull-tab top cap (x=24..29, y=4..6 -> 3px deep)
    c.hline(25, 28, 4, cw[4])
    c.hline(24, 29, 5, cw[5])
    c.set(24, 5, st[2])
    c.set(29, 5, st[1])
    c.set(25, 5, wh[6])                # rim catchlight
    c.set(27, 5, kr[1])                # dark pull-tab sipper indent
    c.hline(25, 28, 6, wh[6])

    c.save("jp-j14-konbini-bag-bnt")


# ==============================================================================
# 2. jp-j14-famichiki-cup-n (32x16, 2x1, Class C)
# Warm yellow-striped paper pouch of fried konbini chicken beside a cup noodle
# and iced coffee tumbler.
# ==============================================================================
def gen_famichiki_cup_n() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    gl = P["glass"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 10, 14, pv[0], pv[1])
    c.shadow_oval(16.0, 13.6, 4.2, 1.5, pv[0], pv[1])
    c.shadow_oval(25.5, 13.6, 3.6, 1.4, pv[0], pv[1])

    # --- LEFT: Yellow-Striped Paper Pouch with Crispy Fried Famichiki Chicken (x=1..10, y=2..13) ---
    # Crispy golden-fried boneless chicken cutlet protruding above open paper sleeve (x=2..9, y=2..7)
    c.hline(4, 7, 2, or_[2])
    c.fill_rect(3, 3, 8, 6, or_[4])
    c.vline(2, 4, 6, or_[2])
    c.vline(9, 4, 6, wd[2])
    # Crunchy golden breading texture & sunlit crust highlights
    c.set(4, 3, yl[5])
    c.set(5, 3, or_[5])
    c.set(3, 4, yl[5])
    c.set(6, 4, yl[4])
    c.set(4, 5, or_[5])
    c.set(7, 5, or_[3])
    c.set(5, 6, wd[3])                 # savory black-pepper / spice fleck
    c.set(8, 4, cd[3])

    # Warm yellow-and-white vertical-striped paper hot-snack pouch (x=2..9, y=7..13)
    c.fill_rect(2, 7, 9, 13, wh[6])
    c.vline(1, 7, 12, cd[2])
    c.vline(10, 7, 12, wd[1])
    c.hline(2, 9, 13, cd[2])
    # Vertical sunny yellow stripes across pouch (x=3, 5, 7, 9)
    for sx, scol in ((3, yl[5]), (5, yl[4]), (7, yl[4]), (9, yl[3])):
        c.vline(sx, 7, 12, scol)
    c.vline(8, 7, 12, cr[5])           # warm right paper shading
    # Iconic red horizontal tear-strip perforation band across middle of pouch (y=9)
    c.hline(2, 9, 9, rd[3])
    c.set(3, 9, rd[4])
    c.set(6, 9, wh[6])                 # tiny white logo dot on red band

    # --- CENTER: Classic Japanese Cup Noodle Tub with Half-Open Lid (x=12..20, y=1..13) ---
    # Subtle hot steam wisp above open noodles (y=1)
    c.set(16, 1, cw[5])

    # Tapered white foam cup body (upper x=12..20 at y=5..8, lower x=13..19 at y=9..13)
    c.fill_rect(13, 8, 19, 12, wh[5])
    c.vline(12, 5, 8, cw[1])
    c.vline(20, 5, 8, cw[0])
    c.vline(13, 9, 12, cw[1])
    c.vline(19, 9, 12, cw[0])
    c.hline(14, 18, 13, cw[1])
    c.hline(14, 18, 12, yl[4])         # classic gold lower border ring
    # Left sunlit foam highlight + iconic red Cup Noodle logo band
    c.vline(14, 7, 11, wh[6])
    c.hline(13, 19, 7, rd[3])          # upper red collar stripe
    c.set(13, 7, rd[4])
    c.hline(14, 18, 9, rd[3])          # center red brand block
    c.set(15, 9, rd[4])
    c.set(16, 9, wh[6])
    c.vline(18, 8, 11, cw[3])

    # 3/4 elliptical top mouth (x=12..20, y=3..6 -> 4px deep cap!)
    # Back half has peeled-up white/gold foil lid (y=3..4); front half reveals hot noodles & shrimp!
    c.hline(14, 18, 3, wh[6])
    c.set(13, 3, cw[2])
    c.set(19, 3, cw[1])
    c.hline(13, 19, 4, cr[6])          # curled foil lid underside
    c.hline(13, 19, 5, yl[4])          # golden ramen noodles inside!
    c.set(14, 5, yl[5])
    c.set(16, 5, pk[4])                # pink mini shrimp topping!
    c.set(17, 5, gr[4])                # chopped green negi scallion!
    c.set(18, 5, or_[4])               # golden egg cube!
    c.hline(13, 19, 6, wh[6])          # bright front foam cup lip

    # --- RIGHT: Clear Konbini Iced Coffee Tumbler with Dome Lid & Green Straw (x=22..29, y=1..13) ---
    # Green drinking straw rising through dome lid (x=26..27, y=1..4)
    c.set(27, 1, gr[5])
    c.set(26, 2, gr[4])
    c.set(26, 3, gr[3])

    # Tapered clear plastic tumbler filled with dark iced coffee & floating ice cubes (x=23..28, y=6..13)
    c.fill_rect(23, 6, 28, 12, dw[2])
    c.vline(22, 5, 8, tl[2])
    c.vline(29, 5, 8, tl[1])
    c.vline(23, 9, 12, tl[2])
    c.vline(28, 9, 12, dw[0])
    c.hline(24, 27, 13, dw[1])

    # Amber-brown coffee glow & crisp floating ice cubes inside clear cup
    c.vline(24, 7, 11, wd[3])
    c.fill_rect(24, 7, 25, 8, cw[5])   # top-left ice cube gleaming in coffee!
    c.set(24, 7, wh[6])
    c.fill_rect(26, 9, 27, 10, gl[5])  # submerged translucent-feel ice cube
    c.set(26, 9, cw[5])
    c.vline(23, 6, 8, cw[5])           # left clear plastic specular edge
    # Tiny white konbini cup logo patch at center-front (x=25..26, y=11)
    c.set(25, 11, wh[6])
    c.set(26, 11, cw[4])

    # Clear plastic 3/4 dome lid (x=22..29, y=3..6 -> 4px deep cap!)
    c.hline(24, 27, 3, cw[4])
    c.hline(23, 28, 4, gl[6])
    c.set(24, 4, wh[6])                # bright dome specular arc
    c.set(26, 4, gr[4])                # straw entry point
    c.hline(22, 29, 5, cw[5])
    c.set(22, 5, tl[2])
    c.set(29, 5, tl[1])
    c.hline(23, 28, 6, wh[6])          # snap-on clear lid collar rim

    c.save("jp-j14-famichiki-cup-n")


# ==============================================================================
# 3. jp-j14-nikuman-oden-cp (32x16, 2x1, Class C)
# Fluffy steamed pork nikuman bun on paper square beside a winter konbini oden
# cup and green tea bottle.
# ==============================================================================
def gen_nikuman_oden_cp() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    ib = P["ibushi"]
    gr = P["green"]
    fl = P["foliage"]
    ms = P["moss"]
    gl = P["glass"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(1, 12, 10, 14, pv[0], pv[1])
    c.shadow_oval(16.5, 13.6, 4.6, 1.5, pv[0], pv[1])
    c.shadow_oval(26.2, 13.6, 3.0, 1.3, pv[0], pv[1])

    # --- LEFT: Fluffy Steamed White Pork Nikuman Bun on Square Wax Paper Sheet (x=1..10, y=4..13) ---
    # Crisp white-cream wax paper square underneath the steamed bun (x=1..10, y=10..13)
    c.fill_rect(2, 10, 9, 12, cr[6])
    c.hline(1, 10, 11, wh[6])
    c.set(1, 12, cw[3])
    c.set(10, 11, cw[2])
    c.hline(2, 9, 13, cw[2])
    c.hline(3, 8, 12, cr[5])

    # Plump pillowy 3/4 domed steamed white nikuman bun (x=2..9, y=4..11)
    c.fill_ellipse(5.5, 8.0, 3.9, 3.4, cw[1])
    c.fill_ellipse(5.5, 7.8, 3.3, 2.8, wh[5])
    c.fill_ellipse(5.0, 7.1, 2.5, 2.0, wh[6])   # soft warm top-left dome glow
    c.hline(3, 8, 10, kn[4])                    # gentle warm underside bounce
    # Cute pinched dough pleats spiraled at crown of nikuman (x=5..6, y=5..6)
    c.set(5, 5, cw[3])
    c.set(6, 6, kn[3])
    c.set(6, 5, wh[6])

    # --- CENTER: Winter Konbini Oden Cup Brimming with Simmered Skewers & Broth (x=12..21, y=2..13) ---
    # Bamboo oden skewer handle sticking diagonally out top-right (x=20..21, y=2..4)
    c.set(21, 2, cr[6])
    c.set(20, 3, cd[5])

    # Tapered insulated cream-and-vermilion paper oden tub (x=12..21, y=5..13)
    c.fill_rect(13, 8, 20, 12, cr[5])
    c.vline(12, 5, 8, wd[2])
    c.vline(21, 5, 8, wd[1])
    c.vline(13, 9, 12, wd[2])
    c.vline(20, 9, 12, wd[1])
    c.hline(14, 19, 13, wd[1])
    # Traditional Japanese winter oden cup crimson-and-gold wave band (y=9..11)
    c.hline(14, 19, 9, rd[2])
    c.hline(14, 19, 10, rd[3])
    c.set(15, 10, yl[5])               # gold wave crest motif
    c.set(18, 10, yl[4])
    c.hline(14, 19, 11, cr[6])
    c.vline(14, 8, 12, cr[6])          # left warm highlight

    # Wide 3/4 elliptical open oden cup rim & golden dashi broth (x=12..21, y=4..7 -> 4px deep!)
    c.hline(14, 19, 4, cr[6])
    c.set(13, 4, wd[2])
    c.set(20, 4, wd[2])
    c.fill_rect(13, 5, 20, 6, cd[5])   # rich golden-amber soy dashi broth
    # Three distinct oden ingredients nestled inside the steaming broth:
    # 1) Simmered white boiled egg / daikon round on left (x=13..15, y=4..6) + yellow karashi mustard!
    c.fill_rect(13, 5, 15, 6, wh[6])
    c.set(14, 4, cr[6])
    c.set(14, 5, yl[5])                # bright dab of yellow karashi mustard!
    # 2) Grey speckled triangular konnyaku cake in center-back (x=16..17, y=3..5)
    c.fill_rect(16, 4, 17, 5, ib[4])
    c.set(16, 3, ib[5])
    c.set(17, 5, ib[2])
    # 3) Golden grilled chikuwa fishcake tube on right (x=18..20, y=4..6)
    c.fill_rect(18, 4, 19, 6, or_[4])
    c.set(18, 4, yl[5])
    c.set(19, 5, wd[2])                # hollow chikuwa center
    # Front paper cup rim lip (y=7)
    c.hline(13, 20, 7, wh[6])
    c.set(20, 7, cr[4])

    # --- RIGHT: Japanese 500ml Green Tea PET Bottle (Oi Ocha style, x=24..28, y=2..13) ---
    # Bright green screw cap (x=25..27, y=2..3)
    c.hline(25, 27, 2, gr[5])
    c.hline(25, 27, 3, gr[3])
    c.set(25, 3, gr[4])

    # Clear plastic bottle neck & molded shoulder (x=24..28, y=4..5)
    c.hline(25, 27, 4, gl[6])
    c.hline(24, 28, 5, fl[5])
    c.set(24, 5, fl[2])
    c.set(28, 5, fl[1])
    c.set(25, 5, wh[6])                # glossy PET shoulder highlight

    # Rectangular-rounded 500ml PET bottle body (x=24..28, y=6..13)
    c.fill_rect(24, 6, 28, 12, fl[4])
    c.vline(24, 6, 12, fl[1])
    c.vline(28, 6, 12, fl[0])
    c.hline(25, 27, 13, fl[1])
    # Golden-green sencha tea visible above and below wrap label + left refraction glint
    c.vline(25, 6, 12, ms[5])
    c.set(25, 6, wh[6])
    c.set(25, 11, ms[5])
    c.set(26, 12, fl[3])
    # Iconic emerald-and-white Japanese green tea wrapper label (y=8..10)
    c.fill_rect(25, 8, 27, 10, gr[3])
    c.set(25, 8, gr[5])
    c.vline(26, 8, 10, wh[6])          # crisp vertical white kanji label strip!
    c.set(27, 9, yl[4])                # gold leaf seal dot

    c.save("jp-j14-nikuman-oden-cp")


# ==============================================================================
# 4. jp-j14-soda-cans-pack (32x16, 2x1, Class C)
# Tiny cluster of colorful Japanese vending-machine drink cans, clear melon soda
# bottle and popsicle.
# ==============================================================================
def gen_soda_cans_pack() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    fl = P["foliage"]
    tl_c = P["teal"]
    tl = P["tile"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.5, 13.6, 5.6, 1.6, pv[0], pv[1])
    c.shadow_oval(16.2, 13.6, 3.0, 1.3, pv[0], pv[1])
    c.shadow_rect(20, 11, 29, 14, pv[0], pv[1])

    # --- LEFT: Cluster of 3 Colorful Japanese Vending-Machine Drink Cans (x=1..12, y=3..14) ---
    # 1) Back-Left Can: Glossy Red Cola / Berry Soda Can (x=1..5, y=3..12)
    c.fill_rect(1, 5, 5, 11, rd[3])
    c.vline(1, 4, 11, mp[1])
    c.vline(5, 4, 11, mp[0])
    c.vline(2, 5, 11, rd[4])           # left metallic sheen
    c.hline(2, 4, 12, mp[1])
    c.set(2, 8, wh[6])                 # dynamic white soda ribbon wave
    c.set(3, 7, wh[6])
    c.set(4, 7, rd[5])
    # Silver 3/4 elliptical can top (x=1..5, y=3..4)
    c.hline(2, 4, 3, cw[4])
    c.hline(2, 4, 4, wh[6])
    c.set(3, 4, st[2])

    # 2) Back-Right Can: Sky-Blue & White Sports Drink Can (Pocari style, x=7..11, y=3..12)
    c.fill_rect(7, 5, 11, 11, bl[4])
    c.vline(7, 4, 11, nv[1])
    c.vline(11, 4, 11, nv[0])
    c.vline(8, 5, 11, bl[5])
    c.hline(8, 10, 12, nv[1])
    c.hline(8, 10, 7, wh[6])           # crisp white sports drink wave band
    c.set(9, 8, wh[6])
    # Silver 3/4 elliptical can top (x=7..11, y=3..4)
    c.hline(8, 10, 3, cw[4])
    c.hline(8, 10, 4, wh[6])
    c.set(9, 4, st[2])

    # 3) Front-Center Overlapping Short Can: Sunny Yellow Lemon Vitamin / Corn Can (x=4..8, y=6..13)
    c.fill_rect(4, 8, 8, 12, yl[4])
    c.vline(4, 7, 12, or_[1])
    c.vline(8, 7, 12, or_[0])
    c.vline(5, 8, 12, yl[5])           # bright sunny left highlight
    c.hline(5, 7, 13, or_[1])
    c.set(6, 10, or_[4])               # orange citrus emblem dot
    c.set(7, 10, rd[4])
    c.set(6, 11, wh[6])
    # Silver 3/4 elliptical can top (x=4..8, y=6..7)
    c.hline(5, 7, 6, cw[4])
    c.hline(5, 7, 7, wh[6])
    c.set(6, 7, st[2])

    # --- CENTER: Clear Sparkling Emerald Melon-Soda PET Bottle (x=14..18, y=1..13) ---
    # Lime-white bottle cap (x=15..17, y=1..2)
    c.hline(15, 17, 1, wh[6])
    c.hline(15, 17, 2, gr[4])
    # Clear dome shoulder (x=14..18, y=3..4)
    c.hline(15, 17, 3, gl[6])
    c.hline(14, 18, 4, gr[5])
    c.set(14, 4, gr[2])
    c.set(18, 4, gr[1])
    # Sparkling emerald melon-soda body (x=14..18, y=5..13)
    c.fill_rect(14, 5, 18, 12, gr[4])
    c.vline(14, 5, 12, gr[1])
    c.vline(18, 5, 12, gr[0])
    c.hline(15, 17, 13, gr[1])
    c.vline(15, 5, 12, gr[5])          # glowing neon-emerald refraction column
    c.set(15, 5, wh[6])                # carbonation sparkle
    c.set(16, 11, wh[6])               # rising fizzy bubble
    # Cute cream-melon soda band with red cherry dot (y=7..9)
    c.fill_rect(15, 7, 17, 9, cr[6])
    c.set(16, 8, rd[4])                # maraschino cherry icon!
    c.set(17, 8, gr[4])

    # --- RIGHT: Iconic Sky-Blue Ramune Soda Popsicle (GariGari-kun style, x=20..30, y=6..13) ---
    # Clean standalone 3/4 icy sky-blue popsicle bar with rounded tip & wooden stick!
    # Wooden birch popsicle stick protruding cleanly from right center (x=27..30, y=9..10)
    c.hline(27, 30, 9, cd[6])
    c.hline(27, 30, 10, cd[4])
    c.set(30, 9, cr[6])
    c.set(30, 10, wd[2])

    # Thick rectangular 3/4 icy sky-blue ramune popsicle bar with rounded left corners (x=20..27, y=6..12)
    c.fill_rect(20, 6, 27, 10, gl[5])
    c.stroke_rect(20, 6, 27, 10, gl[2])
    # Rounded frozen bar left tip at x=20
    c.set(20, 6, TRANSPARENT)
    c.set(20, 11, TRANSPARENT)
    c.set(20, 12, TRANSPARENT)
    c.set(21, 6, gl[3])
    c.vline(20, 7, 10, gl[3])
    # Frosty icy top-left highlight & twin molded popsicle ridges
    c.hline(21, 26, 7, gl[6])
    c.set(22, 7, wh[6])
    c.hline(22, 26, 8, tl_c[4])        # refreshing soda-blue molded ice groove
    c.hline(21, 26, 9, gl[6])
    # 1px front vertical ice thickness (y=11) & dark lower ice edge (y=12)
    c.hline(21, 27, 11, gl[4])
    c.set(27, 11, gl[2])
    c.hline(21, 27, 12, gl[1])

    c.save("jp-j14-soda-cans-pack")


# ==============================================================================
# 5. jp-j14-laundry-basket (32x16, 2x1, Class C)
# Mint plastic laundry basket piled with folded pastel clothes beside a tiny
# detergent bottle and silver coins.
# ==============================================================================
def gen_laundry_basket() -> None:
    c = Canvas(32, 16)
    tl_c = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pk = P["pink"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(9.0, 13.7, 7.5, 1.6, pv[0], pv[1])
    c.shadow_oval(21.8, 13.6, 3.2, 1.3, pv[0], pv[1])
    c.shadow_oval(28.0, 13.6, 2.6, 1.2, pv[0], pv[1])

    # --- LEFT: Mint-Teal Plastic Coin-Laundry Basket Piled with Folded Pastel Clothes (x=1..17, y=2..13) ---
    # Back inner rim of mint basket (x=2..16, y=5..6)
    c.hline(3, 15, 5, tl_c[2])

    # Neatly folded stacks of fluffy pastel clothes piled inside & above basket rim (x=3..15, y=2..8):
    # 1) Back-right crisp folded white shirt stack (x=8..14, y=2..5)
    c.fill_rect(8, 2, 14, 4, wh[6])
    c.hline(8, 14, 2, cw[3])
    c.vline(8, 2, 4, cw[3])
    c.vline(14, 2, 4, cw[2])
    c.hline(9, 13, 4, cw[4])           # folded shirt layer crease

    # 2) Left folded pastel-pink sweater/towel stack (x=3..9, y=3..7)
    c.fill_rect(3, 3, 9, 7, pk[4])
    c.hline(4, 8, 3, pk[5])            # soft top-left fabric highlight
    c.hline(4, 8, 4, pk[5])
    c.vline(3, 4, 7, pk[2])
    c.vline(9, 4, 7, pk[2])
    c.hline(4, 8, 6, pk[3])            # towel fold seam
    c.hline(4, 8, 7, pk[5])

    # 3) Front-right folded sunny pastel-yellow & sky-blue laundry layers (x=9..15, y=5..8)
    c.fill_rect(9, 5, 15, 6, yl[5])
    c.hline(10, 14, 6, yl[4])
    c.fill_rect(9, 7, 15, 8, bl[5])
    c.vline(15, 5, 8, bl[3])

    # Tapered Mint-Plastic Mesh Basket Front Body & Rim (x=1..17, y=6..13)
    # Molded side carry handle arches at x=1..2 and x=16..17 (y=6..8)
    c.vline(1, 6, 8, tl_c[3])
    c.set(2, 6, tl_c[5])
    c.set(2, 7, TRANSPARENT)           # hollow basket handle cutout!
    c.vline(17, 6, 8, tl_c[1])
    c.set(16, 6, tl_c[4])
    c.set(16, 7, TRANSPARENT)

    # Lower tapered mint plastic basket wall (x=2..16 at y=8..10, x=3..15 at y=11..13)
    c.fill_rect(2, 8, 16, 10, tl_c[4])
    c.fill_rect(3, 11, 15, 12, tl_c[3])
    c.vline(2, 8, 10, tl_c[2])
    c.vline(16, 8, 10, tl_c[1])
    c.vline(3, 11, 12, tl_c[2])
    c.vline(15, 11, 12, tl_c[1])
    c.hline(4, 14, 13, tl_c[1])

    # Bright 3/4 front mint plastic rim band (x=2..16, y=8)
    c.hline(2, 16, 8, tl_c[5])
    c.hline(3, 8, 8, wh[6])            # crisp top-left plastic rim highlight
    c.set(2, 8, tl_c[2])
    c.set(16, 8, tl_c[1])

    # Breathable coin-laundry basket lattice mesh slots across front wall (y=10, y=12)
    for mx in (5, 7, 9, 11, 13):
        c.set(mx, 10, tl_c[1])
        if 5 <= mx <= 13:
            c.set(mx, 12, tl_c[0])
    c.vline(4, 9, 12, tl_c[5])         # sunlit left basket curvature

    # --- CENTER-RIGHT: White-and-Blue Liquid Detergent Jug with Measuring Cap (x=19..25, y=3..13) ---
    # Sky-blue measuring cap (x=20..22, y=3..4)
    c.hline(20, 22, 3, bl[5])
    c.hline(20, 22, 4, bl[3])
    # Plump white plastic bottle body (x=19..24, y=5..13) + side grip handle at x=24..25
    c.fill_rect(19, 6, 23, 12, wh[5])
    c.hline(20, 22, 5, wh[6])
    c.vline(19, 6, 12, cw[1])
    c.vline(23, 6, 12, cw[2])
    c.hline(20, 23, 13, cw[1])
    c.vline(20, 6, 12, wh[6])          # bright left jug highlight
    # Molded right pouring handle loop (x=24..25, y=6..10)
    c.vline(25, 7, 9, cw[1])
    c.vline(24, 6, 10, wh[5])
    c.set(24, 8, TRANSPARENT)          # hollow detergent jug handle hole!
    c.set(24, 6, cw[2])
    c.set(24, 10, cw[1])
    # Cheerful blue & pink detergent label sticker on front (x=20..22, y=8..11)
    c.fill_rect(20, 8, 22, 10, bl[4])
    c.set(21, 9, wh[6])
    c.set(22, 10, pk[4])

    # --- FAR-RIGHT: Stack of Gleaming Silver 100-Yen Coins (x=26..30, y=9..13) ---
    # 3-coin stack at x=27..30, y=9..13
    c.hline(28, 29, 9, wh[6])          # top 100-yen coin 3/4 face
    c.hline(27, 30, 10, cw[5])
    c.set(27, 10, st[3])
    c.set(30, 10, st[2])
    c.set(28, 10, wh[6])
    # Stacked milled silver coin edges underneath (y=11..13)
    c.hline(27, 30, 11, st[4])
    c.set(28, 11, cw[5])
    c.hline(27, 30, 12, st[2])
    c.set(28, 12, st[4])
    c.hline(28, 29, 13, st[1])
    # Single extra 100-yen coin resting beside stack at x=25..26, y=12..13
    c.fill_rect(25, 12, 26, 13, cw[5])
    c.set(25, 12, wh[6])
    c.set(26, 13, st[2])

    c.save("jp-j14-laundry-basket")


# ==============================================================================
# 6. jp-j14-parcel-cardboard (32x16, 2x1, Class C)
# Taped brown Japanese courier cardboard box with bright orange-pink shipping
# label and packing tape roll.
# ==============================================================================
def gen_parcel_cardboard() -> None:
    c = Canvas(32, 16)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    tl_c = P["teal"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 20, 15, pv[0], pv[1])
    c.shadow_oval(26.2, 13.5, 4.2, 1.5, pv[0], pv[1])

    # --- LEFT: True 3/4 Orthographic Japanese Courier Cardboard Box (x=2..19, y=1..13) ---
    # Straight vertical left/right walls (NO trapezoid, NO isometric side face!)
    # 1) 3/4 Horizontal Top Lid Plane (x=2..19, y=1..6 -> 6px deep!)
    c.fill_rect(2, 1, 19, 6, cd[5])
    c.hline(2, 19, 1, wd[2])
    c.vline(2, 1, 13, wd[2])
    c.vline(19, 1, 13, wd[1])
    c.hline(3, 18, 2, cd[6])           # warm top-left sunlight on kraft cardboard

    # Center horizontal kraft packing tape sealing the top flaps (x=3..18, y=3..4)
    c.hline(3, 18, 3, cr[5])
    c.hline(3, 18, 4, cr[4])
    c.set(4, 3, cr[6])                 # glossy tape highlight

    # Iconic bright orange-pink Japanese Takkyubin courier shipping label (denpyo) on top-right (x=11..17, y=2..5)
    c.fill_rect(11, 2, 17, 5, pk[5])
    c.hline(11, 17, 2, or_[4])         # bright orange courier header stripe
    c.set(11, 2, or_[5])
    c.hline(12, 16, 3, pk[4])          # pink carbon-copy address fields
    c.hline(12, 14, 4, wh[6])          # white barcode box
    c.set(15, 4, kr[2])                # tiny barcode tick
    c.set(16, 4, wh[6])
    c.hline(11, 17, 5, pk[3])

    # 2) 1px Bright Front Cardboard Crease Edge (x=2..19, y=7)
    c.hline(3, 18, 7, cd[6])
    c.hline(3, 9, 7, cr[6])            # crisp top-left front edge highlight
    # Vertical packing tape tab folding over front center edge (x=9..11, y=5..8)
    c.fill_rect(9, 5, 11, 8, cr[5])
    c.set(9, 7, cr[6])

    # 3) Front Vertical Cardboard Wall (x=2..19, y=8..13 -> 6px tall!)
    c.fill_rect(3, 8, 18, 12, cd[4])
    c.vline(17, 8, 12, cd[3])
    c.vline(18, 8, 12, cd[3])
    c.hline(2, 19, 13, wd[1])

    # Authentic Japanese courier box markings on front wall:
    # Left: White & red "FRAGILE / 取扱注意" sticker badge (x=4..6, y=9..11)
    c.fill_rect(4, 9, 6, 11, wh[6])
    c.hline(4, 6, 9, rd[4])
    c.set(5, 10, rd[3])
    c.set(5, 11, rd[3])

    # Right: Classic Japanese courier teal-and-yellow oval delivery stripe & emblem (x=12..17, y=10..11)
    c.hline(12, 17, 10, tl_c[3])
    c.hline(13, 16, 11, yl[5])
    c.set(14, 10, yl[5])
    c.set(15, 10, kr[1])

    # --- RIGHT: Kraft Packing Tape Roll Lying in 3/4 View (x=21..30, y=6..13) ---
    # Outer 3/4 front vertical thickness wall of tape roll (y=10..13)
    c.fill_ellipse(26.0, 10.4, 4.1, 2.7, wd[1])
    c.fill_ellipse(26.0, 10.0, 3.6, 2.2, cd[4])
    # Top 3/4 elliptical tape ring face (cx=26.0, cy=8.8, rx=4.1, ry=2.6)
    c.fill_ellipse(26.0, 8.8, 4.1, 2.6, wd[2])
    c.fill_ellipse(26.0, 8.8, 3.5, 2.0, cr[4])
    c.hline(24, 27, 7, cr[6])          # glossy top-left tape roll sheen
    c.set(23, 8, cr[5])

    # Inner white paper core ring & hollow dark center hole (x=24..28, y=8..9)
    c.fill_rect(25, 8, 27, 9, wh[5])
    c.set(26, 8, pv[1])                # hollow center core shadow!
    c.set(26, 9, wd[1])

    # Loose pulled tape end tab sticking out front-left (x=21..23, y=11..12)
    c.fill_rect(21, 11, 23, 12, cr[5])
    c.set(21, 11, cr[6])
    c.set(21, 12, cd[4])

    c.save("jp-j14-parcel-cardboard")


# ==============================================================================
# 7. jp-j14-clear-umbrella (32x16, 2x1, Class C)
# Crisp folded clear Japanese vinyl convenience-store umbrella resting beside a
# compact navy folding umbrella.
# ==============================================================================
def gen_clear_umbrella() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["tile"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows separating back long vinyl umbrella and front compact folding umbrella
    c.shadow_rect(2, 6, 30, 8, pv[0], pv[1])
    c.shadow_rect(4, 12, 27, 14, pv[0], pv[1])

    # --- BACK / UPPER: Crisp Folded Clear Japanese Vinyl Konbini Umbrella (x=1..30, y=1..7) ---
    # Classic curved white plastic J-hook handle on left (x=1..7, y=1..6)
    c.hline(2, 4, 1, tl[2])
    c.hline(2, 4, 2, wh[6])
    c.set(1, 2, tl[2])
    c.vline(1, 3, 5, wh[6])
    c.vline(2, 3, 5, cw[4])
    c.set(1, 6, tl[2])
    c.hline(2, 7, 5, wh[6])            # straight lower handle stem into umbrella
    c.hline(2, 7, 6, tl[2])
    c.set(4, 3, tl[2])                 # inner J-hook tip!
    c.set(5, 2, wh[5])

    # Silver metal shaft ring collar (x=8, y=4..6)
    c.set(8, 4, st[4])
    c.set(8, 5, wh[6])
    c.set(8, 6, st[2])

    # Rolled translucent-look clear vinyl canopy (x=9..27, y=3..7)
    # Upper & lower crisp cool glass-blue contour (no harsh black!)
    c.hline(9, 24, 3, tl[3])
    c.hline(25, 27, 4, tl[3])
    c.hline(9, 24, 7, tl[2])
    c.hline(25, 27, 6, tl[2])

    # Glossy clear vinyl folds + internal metal ribs peeking faintly through vinyl!
    c.hline(9, 24, 4, gl[6])           # icy top vinyl specular ridge
    for wx in (10, 11, 14, 15, 20, 21):
        c.set(wx, 4, wh[6])            # crisp vinyl crinkle highlights
    c.hline(9, 26, 5, cw[4])           # internal steel shaft/ribs seen through clear plastic
    c.hline(9, 24, 6, gl[5])
    for rx in (11, 14, 19, 22):
        c.set(rx, 6, tl[4])            # pleated vinyl rib shadows

    # Snap-button white vinyl tie strap wrapped vertically around center (x=17..18, y=3..7)
    c.vline(17, 3, 7, wh[6])
    c.vline(18, 3, 7, cw[4])
    c.set(17, 5, st[5])                # shiny silver snap button!

    # Pointed white/silver umbrella ferrule tip on far right (x=28..30, y=5)
    c.set(28, 5, wh[6])
    c.set(29, 5, cw[4])
    c.set(30, 5, tl[2])

    # --- FRONT / LOWER: Compact Navy-Blue Folding Umbrella (Oritatami-Gasa, x=3..26, y=9..13) ---
    # Thin navy wrist strap loop on far left (x=3..5, y=11..12)
    c.set(3, 11, nv[3])
    c.set(4, 10, nv[4])
    c.set(4, 12, nv[1])
    c.set(5, 11, nv[2])

    # Warm turned-wood / brown cylindrical compact grip handle (x=6..9, y=10..12)
    c.fill_rect(6, 10, 9, 12, cd[4])
    c.hline(6, 9, 10, cd[6])           # warm top-left wood sheen
    c.hline(6, 9, 12, wd[1])
    c.vline(6, 10, 12, wd[2])

    # Short chrome telescopic neck ring (x=10, y=10..12)
    c.set(10, 10, cw[5])
    c.set(10, 11, wh[6])
    c.set(10, 12, st[2])

    # Plump neatly-rolled navy fabric canopy cylinder (x=11..24, y=9..13)
    c.fill_rect(11, 9, 24, 13, nv[2])
    c.hline(11, 23, 9, nv[1])
    c.hline(11, 23, 13, nv[0])
    c.vline(11, 9, 13, nv[1])
    c.vline(24, 10, 12, nv[0])
    c.set(24, 9, TRANSPARENT)
    c.set(24, 13, TRANSPARENT)

    # 3/4 fabric fold highlights along upper side of navy folding umbrella
    c.hline(12, 23, 10, bl[4])
    for hx in (12, 13, 16, 20, 21):
        c.set(hx, 10, bl[5])
    c.hline(12, 23, 11, nv[3])
    c.hline(12, 23, 12, nv[1])

    # Crisp red-and-brass snap band around middle of navy folding umbrella (x=18, y=9..13)
    c.vline(18, 9, 13, rd[3])
    c.set(18, 10, rd[4])
    c.set(18, 11, yl[5])               # tiny brass snap button!

    # Flat silver end cap at right tip (x=25, y=11)
    c.set(25, 11, cw[5])

    c.save("jp-j14-clear-umbrella")


# ==============================================================================
# 8. jp-j14-traffic-cone-jp (32x16, 2x1, Class C)
# Pair of bright red-and-white reflective Japanese street safety traffic cones
# and a yellow curb weight.
# ==============================================================================
def gen_traffic_cone_jp() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    cr = P["cream"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(1, 11, 11, 13, pv[0], pv[1])
    c.shadow_rect(10, 12, 20, 14, pv[0], pv[1])
    c.shadow_rect(21, 12, 30, 14, pv[0], pv[1])

    def draw_jp_cone(cx: int, base_y: int, black_weight_ring: bool) -> None:
        """Draw a crisp 3/4 Japanese reflective red-and-white street traffic cone."""
        # 3/4 rectangular base flange (width 9px: cx-4..cx+4, height 3px: base_y-2..base_y)
        x1, x2 = cx - 4, cx + 4
        c.fill_rect(x1, base_y - 2, x2, base_y - 1, rd[3])
        c.hline(x1 + 1, x2 - 1, base_y - 2, rd[4])
        c.set(x1, base_y - 2, mp[1])
        c.set(x2, base_y - 2, mp[0])
        c.hline(x1, x2, base_y, mp[0])
        c.hline(x1 + 1, x2 - 1, base_y - 1, rd[2])
        c.set(x1 + 1, base_y - 1, rd[4])

        # Optional heavy black rubber Japanese cone-bed weight collar on base flange
        if black_weight_ring:
            c.hline(x1 + 1, x2 - 1, base_y - 2, kr[3])
            c.hline(x1 + 1, x2 - 1, base_y - 1, kr[1])
            c.set(x1 + 2, base_y - 2, kr[4])

        # Tapered conical body rising 9px above base (from width 7px down to 2px rounded tip)
        # dy = 1..9 above base_y-2:
        cone_rows = [
            (base_y - 2, 3, False),   # bottom join into base (width 7: cx-3..cx+3)
            (base_y - 3, 3, False),   # lower red skirt
            (base_y - 4, 2, False),   # lower red
            (base_y - 5, 2, True),    # WHITE reflective collar band row 1!
            (base_y - 6, 2, True),    # WHITE reflective collar band row 2!
            (base_y - 7, 1, True),    # WHITE reflective collar band row 3!
            (base_y - 8, 1, False),   # upper red neck
            (base_y - 9, 1, False),   # upper red tip
            (base_y - 10, 0, False),  # rounded crown pixel
        ]
        for ry, hw, is_refl in cone_rows:
            if hw == 0:
                c.set(cx, ry, rd[4])
                c.set(cx - 1, ry, mp[1])
                continue
            lx, rx = cx - hw, cx + hw
            if is_refl:
                c.hline(lx, rx, ry, cw[5])
                c.set(lx, ry, wh[6])
                if hw >= 2:
                    c.set(lx + 1, ry, wh[6])
                c.set(rx, ry, cw[2])
            else:
                c.hline(lx, rx, ry, rd[3])
                c.set(lx, ry, rd[4])
                if hw >= 2:
                    c.set(lx + 1, ry, rd[5] if ry < base_y - 4 else rd[4])
                c.set(rx, ry, mp[1])

    # Cone 1: Back-Left (cx=6, base_y=12, classic red flange)
    draw_jp_cone(cx=6, base_y=12, black_weight_ring=False)

    # Cone 2: Center-Front overlapping slightly (cx=15, base_y=13, with black rubber weight collar!)
    draw_jp_cone(cx=15, base_y=13, black_weight_ring=True)

    # --- RIGHT: Bright Yellow Molded Water-Filled Curb Weight Block (x=21..30, y=6..13) ---
    # True 3/4 orthographic rectangular yellow block (no trapezoid, no iso side!)
    # 1) 3/4 Horizontal Molded Top Plane (x=21..30, y=6..9 -> 4px deep!)
    c.fill_rect(21, 6, 30, 9, yl[4])
    c.hline(21, 30, 6, yl[1])
    c.vline(21, 6, 13, yl[1])
    c.vline(30, 6, 13, yl[0])
    c.hline(22, 29, 7, yl[5])          # bright sunlit top highlight
    # Molded recessed carry-grip slot & blue water-fill cap on top!
    c.hline(23, 26, 8, or_[3])         # recessed handle groove
    c.set(28, 7, bl[4])                # blue screw-cap water filler plug!
    c.set(28, 8, bl[2])

    # 2) 1px Bright Front Top Bevel (x=21..30, y=10)
    c.hline(22, 29, 10, yl[5])
    c.set(22, 10, cr[6])

    # 3) Ribbed Yellow Front Vertical Face with Black Hazard Stripes (x=21..30, y=11..13)
    c.fill_rect(22, 11, 29, 12, yl[4])
    c.set(22, 11, yl[5])
    # Diagonal black safety chevrons on front face
    c.set(24, 11, kr[1])
    c.set(23, 12, kr[1])
    c.set(27, 11, kr[1])
    c.set(26, 12, kr[1])
    c.set(29, 12, or_[3])
    c.hline(21, 30, 13, yl[1])

    c.save("jp-j14-traffic-cone-jp")


# ==============================================================================
# 9. jp-j14-gas-can-sponge (32x16, 2x1, Class C)
# Iconic Japanese winter bright-red plastic kerosene poly-tank with manual
# siphon pump and yellow wash sponge.
# ==============================================================================
def gen_gas_can_sponge() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    gl = P["glass"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 15, 14, pv[0], pv[1])
    c.shadow_oval(18.5, 13.5, 3.4, 1.3, pv[0], pv[1])
    c.shadow_rect(22, 12, 30, 14, pv[0], pv[1])

    # --- LEFT: Iconic Bright-Red Japanese 18L Winter Kerosene Poly-Tank (x=2..14, y=2..13) ---
    # True 3/4 rectangular molded jerrycan (straight vertical sides x=2 and x=14!)
    # 1) 3/4 Molded Top Deck with Twin Screw Caps & Center Carry Handle (x=2..14, y=2..6 -> 5px deep!)
    c.fill_rect(2, 3, 14, 6, rd[3])
    c.hline(3, 13, 2, mp[1])
    c.vline(2, 3, 13, mp[1])
    c.vline(14, 3, 13, mp[0])
    c.hline(3, 13, 3, rd[4])

    # Molded center carry-handle arch (x=6..10, y=2..5)
    c.hline(6, 10, 2, rd[5])
    c.hline(6, 10, 3, rd[4])
    c.hline(7, 9, 4, mp[1])            # recessed finger grip cavity under handle!

    # Twin white plastic screw caps on left & right shoulders of top deck!
    c.fill_rect(3, 3, 4, 4, wh[6])     # left pouring nozzle cap
    c.set(4, 4, cw[3])
    c.fill_rect(12, 3, 13, 4, wh[6])   # right vent/fill cap
    c.set(13, 4, cw[3])

    # 2) 1px Crisp Front Shoulder Bevel Highlight (x=2..14, y=7)
    c.hline(3, 13, 7, rd[5])
    c.hline(9, 13, 7, rd[4])

    # 3) Ribbed Vertical Crimson Front Body (x=2..14, y=8..13 -> 6px tall!)
    c.fill_rect(3, 8, 13, 12, rd[3])
    c.vline(3, 8, 12, rd[4])           # warm left plastic highlight
    c.vline(13, 8, 12, rd[1])          # right plastic shade
    # Vertical molded structural ribs across tank front (x=6, 9, 11)
    for rx in (6, 9, 11):
        c.vline(rx, 8, 12, rd[2])
    c.vline(7, 8, 12, rd[4])
    # Tiny white-and-yellow JIS kerosene safety sticker on upper-left front (x=4..5, y=9..10)
    c.fill_rect(4, 9, 5, 10, wh[6])
    c.set(5, 9, yl[5])
    c.hline(2, 14, 13, mp[0])

    # --- CENTER: Classic Japanese Manual Siphon Pump / Shupo-Shupo (x=16..21, y=1..13) ---
    # Squeezable bright red-orange bellows pump bulb at top (x=16..19, y=1..4)
    c.hline(17, 18, 1, mp[1])
    c.fill_rect(16, 2, 19, 3, rd[3])
    c.set(16, 2, mp[1])
    c.set(19, 2, mp[1])
    c.set(17, 2, rd[5])                # glossy squeeze-bulb highlight
    c.set(18, 2, rd[4])
    c.set(16, 3, rd[4])
    c.set(19, 3, mp[0])
    c.hline(17, 18, 4, rd[2])
    # White plastic T-valve collar below bulb (x=17..19, y=5)
    c.hline(17, 19, 5, wh[6])
    c.set(19, 5, cw[3])

    # Rigid straight suction tube descending vertically on left (x=17, y=6..13)
    c.vline(17, 6, 12, cw[5])
    c.set(17, 9, gl[5])
    c.set(17, 13, tl[3])

    # Curved flexible corrugated white/clear discharge hose arching down-right (x=19..21, y=6..13)
    c.set(19, 6, wh[6])
    c.set(20, 7, cw[5])
    c.set(20, 8, wh[6])
    c.set(21, 9, cw[4])
    c.set(21, 10, wh[6])
    c.set(21, 11, cw[4])
    c.set(20, 12, gl[6])
    c.set(20, 13, tl[3])

    # --- RIGHT: Plump Yellow Car-Wash Sponge with Bubbly White Suds (x=23..30, y=7..13) ---
    # 3/4 rectangular/pinched sunny yellow foam sponge top face (x=23..30, y=7..10 -> 4px deep!)
    c.fill_rect(23, 7, 30, 10, yl[5])
    c.hline(23, 30, 7, or_[2])
    c.vline(23, 7, 12, or_[2])
    c.vline(30, 7, 12, or_[1])
    # Ergonomic pinched middle waist indents at y=9 & porous sponge dots
    c.set(23, 9, TRANSPARENT)
    c.set(24, 9, or_[2])
    c.set(30, 9, TRANSPARENT)
    c.set(29, 9, or_[1])
    c.set(25, 8, cr[6])                # bright sunlit foam top
    c.set(27, 8, or_[4])               # tiny sponge pore dot
    c.set(26, 9, yl[4])

    # Front 3/4 sponge vertical thickness (y=11..13)
    c.hline(24, 29, 10, cr[6])         # 1px top-front sponge bevel
    c.fill_rect(24, 11, 29, 12, yl[4])
    c.set(28, 12, or_[4])
    c.hline(23, 30, 13, or_[2])

    # Fluffy white soapy wash foam bubbles at front-left corner of sponge (x=22..24, y=11..13)
    c.fill_rect(22, 12, 24, 13, cw[5])
    c.set(23, 11, wh[6])
    c.set(22, 12, wh[6])
    c.set(24, 13, gl[6])

    c.save("jp-j14-gas-can-sponge")


# ==============================================================================
# 10. jp-j14-firstaid-exting (32x16, 2x1, Class C)
# Compact red Japanese fire extinguisher resting beside a white cross first-aid
# tin and emergency flashlight.
# ==============================================================================
def gen_firstaid_exting() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    gl = P["glass"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(5.8, 13.6, 4.0, 1.5, pv[0], pv[1])
    c.shadow_rect(11, 12, 23, 14, pv[0], pv[1])
    c.shadow_oval(27.0, 13.5, 3.6, 1.4, pv[0], pv[1])

    # --- LEFT: Compact Red Japanese ABC Fire Extinguisher / Shoukaki (x=2..9, y=1..13) ---
    # Chrome squeeze lever handle, yellow safety pull-pin & green pressure gauge (x=4..8, y=1..3)
    c.hline(5, 8, 1, cw[5])            # upper chrome squeeze lever
    c.set(5, 1, wh[6])
    c.set(4, 2, yl[5])                 # bright yellow safety pull-ring!
    c.hline(5, 7, 2, st[4])
    c.set(6, 2, gr[5])                 # tiny green OK pressure gauge dot!
    c.hline(5, 6, 3, st[3])

    # Glossy red cylindrical steel tank with 3/4 domed shoulder (x=3..8, y=4..13)
    c.hline(4, 7, 4, rd[4])
    c.fill_rect(3, 5, 8, 12, rd[3])
    c.vline(3, 5, 12, mp[1])
    c.vline(8, 5, 12, mp[0])
    c.vline(4, 4, 12, rd[4])           # left specular red cylinder highlight
    c.set(4, 5, rd[5])
    c.vline(7, 5, 12, rd[2])
    # Black rubber base boot (y=13)
    c.hline(4, 7, 13, kr[1])
    c.set(4, 13, kr[2])

    # Authentic Japanese white-and-yellow extinguisher instruction band (x=4..7, y=7..10)
    c.fill_rect(4, 7, 7, 10, wh[6])
    c.hline(4, 7, 7, yl[5])            # yellow "ABC" top stripe
    c.set(5, 8, rd[3])
    c.set(6, 9, kr[2])
    c.vline(7, 7, 10, cw[3])

    # Black rubber discharge hose & flared horn clipped along left/right side (x=2, y=3..11)
    c.set(3, 3, kr[2])
    c.vline(2, 4, 10, kr[1])
    c.set(2, 11, kr[2])                # nozzle horn flare

    # --- CENTER: Crisp Enamel First-Aid Tin Box (Kyuukyuubako) with Medical Cross (x=11..22, y=4..13) ---
    # True 3/4 orthographic rectangular tin box (straight vertical walls x=11 and x=22!)
    # 1) 3/4 Hinged White Enamel Top Lid (x=11..22, y=4..8 -> 5px deep!)
    c.fill_rect(11, 4, 22, 8, wh[5])
    c.hline(11, 22, 4, cw[1])
    c.vline(11, 4, 13, cw[1])
    c.vline(22, 4, 13, cw[0])
    c.hline(12, 21, 5, wh[6])          # bright glossy top-left lid sheen
    c.vline(12, 5, 8, wh[6])

    # Crisp 3x3 Red Medical Cross centered on top lid (x=16..18, y=5..7)
    c.hline(16, 18, 6, rd[3])
    c.vline(17, 5, 7, rd[3])
    c.set(17, 5, rd[4])

    # 2) 1px Lid Seam / Bevel Highlight (x=11..22, y=9) with silver front latch clasp!
    c.hline(12, 21, 9, cw[3])
    c.hline(12, 15, 9, wh[6])
    c.fill_rect(16, 9, 17, 10, st[5])  # shiny chrome toggle clasp!
    c.set(16, 9, wh[6])

    # 3) Front Vertical Enamel Box Wall (x=11..22, y=10..13 -> 4px tall!)
    # Clean classic red horizontal medical stripe flanking the silver center latch!
    c.fill_rect(12, 10, 21, 12, wh[5])
    c.vline(12, 10, 12, wh[6])
    c.vline(21, 10, 12, cw[3])
    c.hline(13, 15, 11, rd[3])
    c.hline(18, 20, 11, rd[3])
    c.set(13, 11, rd[4])
    c.hline(11, 22, 13, cw[1])

    # --- RIGHT: Emergency Disaster Flashlight / Kaichuudentou (x=24..30, y=8..13) ---
    # Bright emergency red-and-yellow cylindrical body angled slightly forward-right (x=24..28, y=8..12)
    c.fill_rect(24, 9, 27, 12, yl[4])
    c.hline(24, 27, 8, or_[2])
    c.vline(24, 9, 12, rd[3])          # red tail-cap grip ring!
    c.set(24, 9, rd[4])
    c.hline(25, 27, 9, yl[5])          # bright yellow barrel highlight
    c.set(26, 8, kr[2])                # raised black thumb slide-switch on top!
    c.hline(24, 27, 13, or_[1])

    # Flared grey/silver reflector bezel & glowing glass flashlight lens on right (x=28..30, y=8..13)
    c.vline(28, 8, 13, st[3])
    c.set(28, 9, cw[5])
    # 3/4 elliptical glowing lens face (x=29..30, y=8..13)
    c.vline(29, 8, 13, st[2])
    c.vline(30, 9, 12, tl[2])
    c.fill_rect(29, 9, 30, 12, gl[6])  # bright icy reflector lens
    c.set(29, 10, wh[6])               # intense LED/bulb specular center!
    c.set(29, 11, yl[5])               # warm bulb filament glow

    c.save("jp-j14-firstaid-exting")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-konbini-bag-bnt", 2, 1, "C"),
    ("jp-j14-famichiki-cup-n", 2, 1, "C"),
    ("jp-j14-nikuman-oden-cp", 2, 1, "C"),
    ("jp-j14-soda-cans-pack", 2, 1, "C"),
    ("jp-j14-laundry-basket", 2, 1, "C"),
    ("jp-j14-parcel-cardboard", 2, 1, "C"),
    ("jp-j14-clear-umbrella", 2, 1, "C"),
    ("jp-j14-traffic-cone-jp", 2, 1, "C"),
    ("jp-j14-gas-can-sponge", 2, 1, "C"),
    ("jp-j14-firstaid-exting", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J14 Konbini, Vending & Daily Infrastructure Micro-Props - Batch j14_b10 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 18 + (116 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_konbini_bag_bnt()
    gen_famichiki_cup_n()
    gen_nikuman_oden_cp()
    gen_soda_cans_pack()
    gen_laundry_basket()
    gen_parcel_cardboard()
    gen_clear_umbrella()
    gen_traffic_cone_jp()
    gen_gas_can_sponge()
    gen_firstaid_exting()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
