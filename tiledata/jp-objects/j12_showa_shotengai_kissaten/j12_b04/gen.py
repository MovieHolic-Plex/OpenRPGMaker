#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Town — Batch j12_b04
(야오야(채소가게)·생선가게·정육점·전통식료 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned fishmonger counter, butcher deli showcase, stands & shops!)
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
# 1. jp-j12-yaoya-veg-stand (64x32, 4x2, Class B)
# Bustling Japanese Shotengai greengrocer (yaoya) slanted wooden produce stand
# piled with white daikon radishes, cabbages, carrots, tomatoes and yellow price cards.
# ==============================================================================
def gen_yaoya_veg_stand() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    gr = P["green"]
    fl = P["foliage"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]
    sw = P["straw"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Lower wooden stand frame & under-rack storage (x=2..61, y=19..29)
    c.fill_rect(3, 19, 60, 28, dw[1])
    c.hline(3, 60, 28, dw[0])

    # Under-rack spare produce cartons & woven basket (y=21..27)
    # Left green-striped Shotengai cardboard produce box
    c.fill_rect(7, 21, 19, 27, cd[4])
    c.stroke_rect(7, 21, 19, 27, dw[0])
    c.hline(8, 18, 22, cd[5])
    c.hline(8, 18, 24, gr[3])
    c.fill_rect(10, 23, 16, 25, wh[5])
    c.hline(11, 15, 24, gr[2])

    # Middle-left red-stamped apple/tomato carton
    c.fill_rect(21, 22, 29, 27, cr[3])
    c.stroke_rect(21, 22, 29, 27, dw[0])
    c.hline(22, 28, 24, rd[3])

    # Right woven bamboo basket & crate under rack
    c.fill_rect(35, 22, 45, 27, sw[3])
    c.stroke_rect(35, 22, 45, 27, dw[0])
    for bx in range(36, 45, 2):
        c.set(bx, 23, sw[5])
        c.set(bx + 1, 25, sw[2])
    c.fill_rect(47, 21, 56, 27, cd[3])
    c.stroke_rect(47, 21, 56, 27, dw[0])
    c.hline(48, 55, 24, dw[2])

    # Sturdy front wooden legs (left, center, right)
    for lx in (2, 30, 58):
        c.fill_rect(lx, 19, lx + 3, 29, wd[3])
        c.stroke_rect(lx, 19, lx + 3, 29, dw[0])
        c.vline(lx + 1, 20, 28, cd[4])

    # 3. Deep 3/4 Slanted Wooden Produce Tray Box (x=2..61, y=3..19)
    c.fill_rect(2, 3, 61, 19, dw[0])
    c.fill_rect(3, 4, 60, 16, dw[2])
    # Back top rail
    c.hline(3, 60, 3, dw[0])
    c.hline(3, 60, 4, cd[5])
    c.hline(3, 60, 5, wd[3])
    # Left & right thick wooden side rails (vertical straight!)
    c.fill_rect(2, 3, 4, 19, wd[4])
    c.stroke_rect(2, 3, 4, 19, dw[0])
    c.vline(3, 4, 17, cd[5])
    c.fill_rect(59, 3, 61, 19, wd[3])
    c.stroke_rect(59, 3, 61, 19, dw[0])
    c.vline(60, 4, 17, cd[4])

    # Compartment wooden dividers (4 bins: 5..16, 18..31, 33..45, 47..58)
    for dx in (17, 32, 46):
        c.vline(dx, 4, 17, dw[0])
        c.vline(dx, 5, 16, cd[4])

    # 4. Bin 1 (x=5..16, y=2..16): Fresh White Daikon Radishes with Leafy Green Tops
    c.fill_rect(5, 6, 16, 16, fl[1])
    # Lush green radish leaves rising at back (y=2..7)
    leaf_pts = [
        (6, 3, fl[4]), (7, 2, gr[4]), (8, 3, fl[5]), (9, 3, fl[3]),
        (10, 2, gr[4]), (11, 3, fl[5]), (12, 4, fl[3]), (13, 2, gr[4]),
        (14, 3, fl[5]), (15, 4, fl[4]), (6, 4, fl[3]), (8, 4, gr[5]),
        (11, 4, gr[5]), (14, 4, gr[4]), (7, 5, fl[2]), (10, 5, fl[3]), (13, 5, fl[2]),
    ]
    for lx, ly, lc in leaf_pts:
        c.set(lx, ly, lc)
    # Four plump white daikon roots angled forward-down (y=6..16)
    for rx in (6, 9, 12, 14):
        w_r = 2 if rx < 14 else 2
        c.fill_rect(rx, 6, rx + w_r - 1, 15, wh[5])
        c.vline(rx, 6, 15, wh[6])
        c.vline(rx + w_r - 1, 7, 15, wh[3])
        c.hline(rx, rx + w_r - 1, 6, gr[4])  # pale green neck of daikon
        c.hline(rx, rx + w_r - 1, 7, gr[5])
        if rx in (6, 12):
            c.hline(rx, rx + 1, 11, wh[4])

    # 5. Bin 2 (x=18..31, y=5..16): Plump Round Green Cabbages (2 tiered rows)
    c.fill_rect(18, 6, 31, 16, fl[1])
    cabbages = [
        # Back row (y=5..10)
        (20, 8), (25, 8), (29, 8),
        # Front row (y=11..15)
        (20, 13), (24, 13), (29, 13),
    ]
    for cx, cy in cabbages:
        c.fill_ellipse(cx, cy, 2.4, 2.2, fl[3])
        c.fill_ellipse(cx - 0.4, cy - 0.4, 1.7, 1.5, fl[5])
        c.set(cx - 1, cy - 1, fl[6])
        c.set(cx, cy, cr[5])  # pale cabbage leaf vein
        c.set(cx + 1, cy + 1, fl[2])

    # 6. Bin 3 (x=33..45, y=4..16): Bright Orange Carrots in Neat Bundles
    c.fill_rect(33, 6, 45, 16, dw[2])
    # Green feathery carrot stems along top (y=4..6)
    for sx in range(34, 45):
        c.set(sx, 5, fl[3] if sx % 2 == 0 else gr[4])
        if sx % 3 != 0:
            c.set(sx, 4, fl[5] if sx % 2 == 1 else gr[3])
    # Upper & lower rows of tapered orange carrots
    for row_y in (7, 11):
        for cx in range(34, 45, 2):
            c.vline(cx, row_y, row_y + 4, or_[4])
            c.set(cx, row_y, or_[5])
            if cx + 1 <= 44:
                c.vline(cx + 1, row_y, row_y + 3, or_[3])
                c.set(cx + 1, row_y + 4, or_[2])

    # 7. Bin 4 (x=47..58, y=5..16): Glossy Ripe Red Tomatoes
    c.fill_rect(47, 6, 58, 16, rd[0])
    tomatoes = [
        (49, 8), (53, 8), (57, 8),
        (49, 13), (53, 13), (57, 13),
    ]
    for tx, ty in tomatoes:
        c.fill_ellipse(tx, ty, 1.9, 1.8, rd[3])
        c.set(tx - 1, ty, rd[4])
        c.set(tx, ty - 1, gr[4])      # green star calyx stem
        c.set(tx - 1, ty - 1, wh[6])  # crisp glossy highlight
        c.set(tx + 1, ty + 1, rd[1])

    # 8. Front Wooden Retaining Lip (y=17..19) + Yellow Shotengai Price Cards!
    c.hline(3, 60, 16, dw[0])
    c.hline(3, 60, 17, cd[5])
    c.hline(3, 60, 18, wd[3])
    c.hline(2, 61, 19, dw[0])

    # Cheerful Showa yellow price tags ("100円", "80円") clipped along front lip & back
    for px in (8, 22, 36, 50):
        c.fill_rect(px, 15, px + 5, 19, yl[5])
        c.stroke_rect(px, 15, px + 5, 19, rd[2])
        c.set(px + 1, 17, rd[3])
        c.set(px + 2, 17, rd[2])
        c.set(px + 3, 17, rd[3])
    # Top starburst sale card on back rail center
    c.fill_rect(26, 1, 35, 5, yl[4])
    c.stroke_rect(26, 1, 35, 5, rd[2])
    c.hline(27, 34, 2, yl[5])
    for sx in (28, 30, 33):
        c.set(sx, 3, rd[2])

    c.save("jp-j12-yaoya-veg-stand")


# ==============================================================================
# 2. jp-j12-yaoya-melon-box (48x32, 3x2, Class B)
# Stacked wooden Japanese fruit-shop crates brimming with striped green
# watermelons, bright orange mikan tangerines and red apples.
# ==============================================================================
def gen_yaoya_melon_box() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sw = P["straw"]
    gr = P["green"]
    fl = P["foliage"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Left Crate (x=2..17, y=5..28): Striped Summer Watermelons on Straw
    # 3/4 Open Crate Top Box (y=5..16)
    c.fill_rect(2, 5, 17, 28, dw[0])
    c.fill_rect(3, 6, 16, 15, sw[3])
    # Golden straw cushioning
    for sx in range(3, 17):
        if sx % 2 == 0:
            c.set(sx, 6, sw[5])
            c.set(sx, 14, sw[4])
    # Crate back & side wooden rims
    c.hline(2, 17, 5, dw[0])
    c.hline(3, 16, 6, cd[5])
    c.vline(3, 6, 16, cd[4])
    c.vline(16, 6, 16, wd[3])

    # Two plump round striped Japanese watermelons nestled inside (back-left & front-right)
    for wx, wy, wr in ((7, 9, 4.0), (12, 12, 4.2)):
        c.fill_ellipse(wx, wy, wr, wr - 0.4, gr[3])
        c.fill_ellipse(wx - 0.6, wy - 0.6, wr - 1.1, wr - 1.3, gr[4])
        # Wavy dark green vertical watermelon stripes
        for off in (-2, 0, 2):
            for dy in range(-2, 3):
                sx = int(wx + off + (dy % 2) * 0.5)
                sy = int(wy + dy)
                if (sx - wx) ** 2 + (sy - wy) ** 2 <= (wr - 0.5) ** 2:
                    c.set(sx, sy, fl[0] if dy >= 0 else fl[1])
        # Crisp glossy highlight
        c.set(int(wx - 1), int(wy - 2), gr[5])
        c.set(int(wx - 2), int(wy - 1), wh[6])

    # Watermelon Crate Slatted Front Face (y=16..28)
    c.hline(3, 16, 16, cd[5])
    c.fill_rect(3, 17, 16, 27, cd[3])
    c.hline(3, 16, 21, dw[1])  # horizontal slat gap
    c.hline(3, 16, 22, cd[4])
    c.vline(4, 17, 27, wd[4])
    c.vline(15, 17, 27, wd[2])
    # White shipping label with red watermelon icon
    c.fill_rect(7, 18, 12, 24, cr[5])
    c.stroke_rect(7, 18, 12, 24, rd[2])
    c.fill_rect(9, 20, 10, 22, gr[3])
    c.set(9, 20, rd[3])

    # 3. Right Crate (x=31..45, y=5..28): Glossy Crimson Aomori Apples on Wood-Wool
    c.fill_rect(31, 5, 45, 28, dw[0])
    c.fill_rect(32, 6, 44, 15, sw[4])
    c.hline(32, 44, 6, cd[5])
    c.vline(32, 6, 16, cd[4])
    c.vline(44, 6, 16, wd[3])

    # 3x2 mound of plump red apples
    apples = [
        (35, 8), (38, 8), (42, 8),
        (34, 12), (38, 12), (42, 12),
    ]
    for ax, ay in apples:
        c.fill_ellipse(ax, ay, 2.1, 1.9, rd[2])
        c.fill_ellipse(ax - 0.4, ay - 0.3, 1.4, 1.3, rd[4])
        c.set(ax - 1, ay - 1, pk[5])
        c.set(ax, ay - 1, dw[1])  # stem dimple
        c.set(ax + 1, ay - 2, gr[4])

    # Apple Crate Slatted Front Face (y=16..28)
    c.hline(32, 44, 16, cd[5])
    c.fill_rect(32, 17, 44, 27, cd[3])
    c.hline(32, 44, 21, dw[1])
    c.hline(32, 44, 22, cd[4])
    # Red apple brand crest on crate front
    c.fill_rect(36, 18, 40, 24, wh[5])
    c.fill_rect(37, 19, 39, 22, rd[3])
    c.set(38, 19, gr[3])

    # 4. Center Stepped-Forward Mikan Crate (x=16..32, y=7..29): Overflowing Orange Tangerines!
    c.fill_rect(16, 7, 32, 29, dw[0])
    c.fill_rect(17, 8, 31, 17, or_[1])
    c.hline(17, 31, 7, cd[5])
    c.vline(17, 8, 18, cd[5])
    c.vline(31, 8, 18, wd[3])

    # Overflowing pyramid mound of bright Satsuma mikan oranges (y=6..17)
    mikans = [
        (21, 7), (24, 6), (27, 7),
        (19, 10), (22, 10), (26, 10), (29, 10),
        (19, 14), (22, 14), (26, 14), (29, 14),
    ]
    for mx, my in mikans:
        c.fill_ellipse(mx, my, 1.8, 1.6, or_[3])
        c.set(mx - 1, my, or_[4])
        c.set(mx, my - 1, or_[5])
        c.set(mx - 1, my - 1, yl[5])
    # Tiny green mikan leaves
    for lx, ly in ((20, 8), (25, 7), (28, 12), (21, 13)):
        c.set(lx, ly, gr[4])

    # Classic Showa Mikan Carton/Crate Front (y=18..29) with wavy green & orange band
    c.hline(17, 31, 18, cd[5])
    c.fill_rect(17, 19, 31, 28, cr[5])
    c.hline(17, 31, 19, cr[6])
    c.hline(17, 31, 25, gr[3])
    c.hline(17, 31, 26, gr[4])
    c.hline(17, 31, 27, or_[3])
    # Orange emblem + retro green calligraphy strokes + Yellow price card ("みかん")
    c.fill_rect(19, 21, 22, 23, or_[4])
    c.set(20, 20, gr[4])
    for kx in (24, 26, 28):
        c.vline(kx, 22, 23, gr[2])
    c.set(25, 23, or_[3])
    c.set(29, 22, gr[2])
    c.fill_rect(24, 16, 29, 20, yl[5])
    c.stroke_rect(24, 16, 29, 20, rd[2])
    c.hline(25, 28, 18, rd[3])

    c.save("jp-j12-yaoya-melon-box")


# ==============================================================================
# 3. jp-j12-sakanaya-ice-tray (64x32, 4x2, Class B)
# Unmanned Japanese Shotengai fishmonger (sakanaya) tilted crushed-ice counter
# displaying fresh silver mackerel, red sea bream, squid and red plastic
# washbasins. NO people!
# ==============================================================================
def gen_sakanaya_ice_tray() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    tl = P["tile"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    pk = P["pink"]
    kn = P["kinari"]
    yl = P["yellow"]
    cd = P["cedar"]
    dw = P["darkwood"]
    bl = P["blue"]
    pv = P["pavement"]
    nv = P["navy"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Main Unmanned Stainless-Steel & Blue-Tile Fish Counter (x=2..48, y=4..28)
    # Lower blue-mosaic tiled base (x=3..47, y=19..28)
    c.fill_rect(3, 19, 47, 28, tl[1])
    c.stroke_rect(3, 19, 47, 28, st[0])
    for ty in range(20, 28):
        for tx in range(4, 47):
            if (tx % 3 == 0) or (ty % 3 == 0):
                c.set(tx, ty, tl[2])
            else:
                c.set(tx, ty, tl[4] if (tx + ty) % 2 == 0 else tl[3])

    # Recessed under-counter storage bay (x=15..35, y=21..27) holding spare red basin & blue box
    c.fill_rect(15, 21, 35, 27, st[0])
    c.hline(15, 35, 21, st[1])
    # Stacked red plastic washbasin inside bay
    c.fill_rect(17, 23, 25, 26, rd[2])
    c.hline(16, 26, 23, rd[4])
    c.hline(17, 25, 24, rd[3])
    # Blue plastic fish box inside bay
    c.fill_rect(27, 22, 34, 26, bl[2])
    c.hline(27, 34, 22, bl[4])

    # 3/4 Tilted Stainless-Steel Crushed-Ice Tray Top (x=2..48, y=4..19)
    c.fill_rect(2, 4, 48, 19, st[0])
    # Stainless outer frame
    c.hline(3, 47, 4, st[5])
    c.hline(3, 47, 5, st[3])
    c.vline(3, 4, 18, st[5])
    c.vline(47, 4, 18, st[3])

    # Sparkling Crushed-Ice Bed (x=4..46, y=6..16)
    for iy in range(6, 17):
        for ix in range(4, 47):
            h = (ix * 7 + iy * 13) % 11
            if h in (0, 1):
                col = wh[6]
            elif h in (2, 3, 4):
                col = cw[5]
            elif h in (5, 6, 7):
                col = gl[6]
            else:
                col = gl[5]
            c.set(ix, iy, col)

    # Subtle tray divider strips on ice
    c.vline(18, 6, 16, st[4])
    c.vline(33, 6, 16, st[4])

    # Section 1 (x=5..17, y=7..15): Three Sleek Silver-Blue Saba Mackerel
    for fx in (6, 10, 14):
        # Diagonal-vertical sleek fish body (y=7..14)
        c.vline(fx, 8, 13, nv[2])
        c.vline(fx + 1, 7, 13, tl[4])
        c.vline(fx + 2, 8, 12, cw[5])
        c.set(fx + 1, 8, wh[6])    # shiny fish scale highlight
        c.set(fx + 1, 7, nv[1])    # head nose
        c.set(fx, 8, wh[6])        # eye ring
        c.set(fx, 14, tl[3])       # forked tail left
        c.set(fx + 2, 14, tl[3])   # forked tail right

    # Section 2 (x=20..32, y=7..15): Two Plump Prized Red Tai (Sea Bream)
    for bx, by in ((21, 8), (27, 9)):
        c.fill_ellipse(bx + 2, by + 2, 2.6, 2.2, rd[3])
        c.fill_ellipse(bx + 1.8, by + 1.8, 1.8, 1.4, pk[4])
        c.set(bx + 1, by + 1, wh[6])  # eye/scale gleam
        c.set(bx, by + 1, nv[0])      # eye pupil
        c.set(bx + 2, by, rd[4])      # dorsal fin
        # Fanned crimson tail at bottom-right
        c.set(bx + 4, by + 4, rd[3])
        c.set(bx + 5, by + 3, rd[4])
        c.set(bx + 3, by + 4, pk[3])

    # Section 3 (x=35..46, y=7..15): Three Fresh Surume-Ika Squid
    for qx in (35, 39, 43):
        # Triangular diamond mantle top
        c.hline(qx, qx + 2, 7, pk[2])
        c.set(qx + 1, 6, rd[2])
        # Smooth cream-pink squid body
        c.fill_rect(qx, 8, qx + 2, 12, kn[4])
        c.vline(qx, 8, 12, kn[5])
        c.vline(qx + 2, 8, 12, pk[3])
        c.set(qx, 12, nv[0])          # squid eye
        # Tentacles trailing onto ice (y=13..15)
        c.set(qx, 13, kn[3])
        c.set(qx + 1, 14, pk[3])
        c.set(qx + 2, 13, kn[4])
        c.set(qx + 2, 15, pk[2])

    # Front stainless-steel counter ledge (y=17..19) + Yellow Waterproof Price Tags!
    c.hline(3, 47, 17, wh[6])
    c.hline(3, 47, 18, st[4])
    c.hline(2, 48, 19, st[0])
    for px in (8, 23, 37):
        c.fill_rect(px, 14, px + 4, 17, yl[5])
        c.stroke_rect(px, 14, px + 4, 17, rd[2])
        c.hline(px + 1, px + 3, 15, rd[3])

    # 3. Right Side (x=49..62): Wooden Sunoko Duckboard + Round Red Plastic Tarai Washbasin + Tap!
    # Low chrome standpipe water tap at back (x=53..57, y=6..14)
    c.vline(55, 6, 14, st[3])
    c.vline(54, 6, 14, st[5])
    c.hline(52, 55, 6, st[5])
    c.set(52, 7, st[4])
    c.set(56, 5, bl[4])  # blue tap valve wheel
    c.vline(52, 8, 15, gl[6])  # trickling water stream into red basin!

    # Wet cedar sunoko duckboard mat on floor (x=49..61, y=24..28)
    c.fill_rect(49, 24, 61, 28, cd[3])
    c.stroke_rect(49, 24, 61, 28, dw[0])
    for sx in range(51, 60, 2):
        c.vline(sx, 25, 27, dw[1])

    # Round 3/4 Red Plastic Tarai Washbasin (cx=55, cy=19) brimming with ice water & fish!
    c.fill_ellipse(55, 21, 6.2, 4.2, rd[1])
    c.fill_ellipse(55, 20, 6.2, 4.0, rd[2])
    c.fill_ellipse(55, 18.5, 6.2, 3.6, rd[4])
    c.fill_ellipse(55, 18.5, 5.0, 2.6, gl[4])
    c.fill_ellipse(54.5, 18.3, 4.0, 2.0, gl[6])
    # Ice chunks & silver fish tail peeking from red basin
    c.set(53, 18, wh[6])
    c.set(54, 19, wh[6])
    c.set(57, 17, tl[4])
    c.set(58, 16, cw[5])
    c.set(51, 18, rd[5])  # rim highlight

    c.save("jp-j12-sakanaya-ice-tray")


# ==============================================================================
# 4. jp-j12-sakanaya-tanks (48x48, 3x3, Class A)
# Bubbling stacked blue-tinted glass Shotengai fish-shop live seafood tanks with
# clams, crabs and woven drainage baskets below.
# ==============================================================================
def gen_sakanaya_tanks() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    gl = P["glass"]
    tl = P["tile"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    or_ = P["orange"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sw = P["straw"]
    yl = P["yellow"]
    pv = P["pavement"]
    gr = P["green"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 45, 46, pv[0], pv[1])

    # 2. Heavy Steel 2-Tier Aquarium Frame (x=3..44, y=3..44)
    c.fill_rect(3, 10, 44, 44, st[0])

    # Class A 3/4 Top Plane of Upper Live Aquarium (x=3..44, y=3..10: 7px deep!)
    # Outer stainless rim + open shimmering 3/4 water surface top + back-left pump box
    _draw_top_plane(c, 3, 3, 44, 10, st[0], st[3], st[4], st[5], st[6], st[1], grain=False)
    # Recessed open water top plane inside upper rim (x=5..42, y=4..8)
    c.fill_rect(5, 4, 42, 8, gl[3])
    c.hline(5, 42, 4, st[2])
    c.hline(5, 42, 5, gl[4])
    for wx in range(7, 41, 4):
        c.hline(wx, wx + 2, 6 + (wx % 2), gl[6])
    c.set(19, 6, wh[6])
    c.set(20, 7, wh[6])
    c.set(34, 6, wh[6])
    c.set(35, 6, gl[6])

    # Small compact air-pump filter box on back-left corner of top rim (x=5..14, y=2..6)
    _draw_top_plane(c, 5, 2, 14, 6, st[0], bl[2], bl[3], bl[4], bl[5], st[1], grain=False)
    # Green air hose dipping into water
    c.set(15, 4, gr[4])
    c.set(16, 5, gr[3])

    # Vertical steel frame posts (left & right)
    c.fill_rect(3, 10, 4, 44, st[3])
    c.vline(3, 10, 44, st[0])
    c.vline(4, 10, 43, st[5])
    c.fill_rect(43, 10, 44, 44, st[2])
    c.vline(44, 10, 44, st[0])

    # 3. Tier 1 Upper Glass Seafood Tank (x=5..42, y=10..22)
    c.fill_rect(5, 10, 42, 22, gl[2])
    c.hline(5, 42, 10, gl[5])  # front water meniscus line
    c.hline(5, 42, 11, gl[4])
    # Sandy pebble tank bed at y=20..22
    for sx in range(5, 43):
        c.set(sx, 21, cd[3] if sx % 2 == 0 else sw[3])
        c.set(sx, 22, dw[2] if sx % 3 == 0 else cd[2])

    # Rising white air-bubble columns
    for bx in (18, 35):
        c.fill_rect(bx - 1, 21, bx + 1, 21, st[4])  # airstone
        for by in (19, 17, 15, 13, 11):
            ox = bx + ((by // 2) % 2)
            c.set(ox, by, wh[6] if by % 4 == 3 else gl[6])

    # Live Red Snow Crab / Gazami in left half of upper tank (x=8..16, y=15..20)
    c.fill_ellipse(12, 18, 2.6, 1.8, rd[3])
    c.hline(11, 13, 17, or_[4])
    c.set(11, 16, wh[6])
    c.set(13, 16, wh[6])
    # Claws & legs
    for lx in (8, 9, 15, 16):
        c.set(lx, 18, rd[4])
        c.set(lx, 20, rd[2])
    c.set(9, 16, or_[4])
    c.set(15, 16, or_[4])

    # Two swimming live silver-blue Sea Bream / Horse Mackerel in right half (x=23..39)
    for fx, fy in ((24, 14), (31, 17)):
        c.fill_rect(fx, fy, fx + 4, fy + 2, tl[4])
        c.hline(fx + 1, fx + 3, fy, cw[5])
        c.set(fx + 1, fy + 1, wh[6])
        c.set(fx, fy + 1, st[0])       # eye
        c.set(fx + 5, fy, tl[3])       # tail top
        c.set(fx + 5, fy + 2, tl[3])   # tail bottom

    # Crisp diagonal glass reflection streaks + yellow tank label
    c.line(7, 12, 10, 15, gl[6])
    c.line(38, 12, 40, 14, gl[6])
    c.fill_rect(21, 11, 26, 13, yl[5])
    c.hline(22, 25, 12, rd[3])

    # Steel Mid-Shelf Beam (y=23..25)
    c.hline(4, 43, 23, st[5])
    c.hline(4, 43, 24, st[3])
    c.hline(4, 43, 25, st[0])

    # 4. Tier 2 Lower Divided Shellfish Tanks (x=5..22 & x=25..42, y=26..34)
    c.fill_rect(23, 26, 24, 34, st[3])  # center steel mullion
    for tx1, tx2, mode in ((5, 22, "clams"), (25, 42, "turban")):
        c.fill_rect(tx1, 26, tx2, 34, gl[2])
        c.hline(tx1, tx2, 26, gl[5])
        # Submerged blue mesh plastic trays inside water (y=29..33)
        c.fill_rect(tx1 + 1, 29, tx2 - 1, 33, bl[3])
        c.hline(tx1 + 1, tx2 - 1, 29, bl[5])
        for mx in range(tx1 + 2, tx2 - 1):
            for my in range(30, 33):
                if mode == "clams":
                    col = sw[4] if (mx + my) % 2 == 0 else cd[4]
                else:
                    col = dw[2] if (mx + my) % 3 == 0 else (rd[3] if mx % 4 == 0 else sw[3])
                c.set(mx, my, col)
        # Bubble stream
        c.set(tx1 + 3, 28, wh[6])
        c.set(tx1 + 4, 27, gl[6])
        c.set(tx2 - 3, 28, gl[6])

    # Lower Steel Beam (y=35..36)
    c.hline(4, 43, 35, st[5])
    c.hline(4, 43, 36, st[1])

    # 5. Open Bottom Rack with Wet Cedar Duckboard & 3 Woven/Plastic Shellfish Baskets (y=37..44)
    c.fill_rect(5, 37, 42, 43, st[0])
    c.fill_rect(5, 42, 42, 43, cd[3])
    for sx in range(7, 42, 3):
        c.set(sx, 42, dw[1])

    baskets = [
        (10.5, 40, sw, [sw[5], cd[4], wh[5]]),   # Woven bamboo basket of scallops
        (23.5, 40, bl, [cd[3], sw[4], cd[5]]),   # Blue drainage colander of asari clams
        (36.5, 40, sw, [rd[3], or_[4], sw[4]]),  # Woven basket of boiled crabs/shrimp
    ]
    for bcx, bcy, bramp, contents in baskets:
        c.fill_ellipse(bcx, bcy + 1, 5.2, 2.5, bramp[1])
        c.fill_ellipse(bcx, bcy, 5.2, 2.3, bramp[3])
        c.fill_ellipse(bcx, bcy - 0.8, 4.4, 1.8, bramp[4])
        for ix in range(int(bcx - 3), int(bcx + 4)):
            c.set(ix, int(bcy - 1), contents[ix % len(contents)])
            if ix % 2 == 0:
                c.set(ix, int(bcy - 2), contents[(ix + 1) % len(contents)])

    c.save("jp-j12-sakanaya-tanks")


# ==============================================================================
# 5. jp-j12-butcher-croquette (64x32, 4x2, Class B)
# Unmanned Shotengai butcher-shop illuminated warm glass deli showcase lined with
# golden fried croquettes, tonkatsu cutlets, skewered katsu and red price tags.
# NO people!
# ==============================================================================
def gen_butcher_croquette() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    cd = P["cedar"]
    dw = P["darkwood"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Main Butcher Hot-Deli Glass Showcase Body (x=2..61, y=3..28)
    # Class B Deep 3/4 Stainless-Steel Flat Countertop (x=2..61, y=3..9: 6px deep!)
    _draw_top_plane(c, 2, 3, 61, 9, st[0], st[3], st[4], st[5], wh[6], st[1], grain=False)

    # Small unmanned takeoff accessories on far-right of countertop (x=48..58, y=1..6)
    # Stack of crisp white paper croquette bags + tonkatsu sauce bottle (80%+ top plane clear)
    c.fill_rect(48, 3, 53, 6, cr[5])
    c.stroke_rect(48, 3, 53, 6, cd[2])
    c.hline(49, 52, 4, wh[6])
    c.set(50, 5, rd[3])
    # Dark brown tonkatsu sauce bottle with red cap
    c.fill_rect(55, 3, 57, 6, dw[2])
    c.hline(55, 57, 1, rd[3])
    c.hline(55, 57, 2, rd[4])
    c.set(55, 4, or_[4])

    # 3. Warm Illuminated Glass Deli Display Window (x=2..61, y=10..21)
    c.fill_rect(2, 10, 61, 21, st[0])
    # Chrome side pillars & center mullion
    c.vline(3, 10, 21, st[5])
    c.vline(60, 10, 21, st[4])
    # Warm amber incandescent top lamp glow inside case
    c.hline(4, 59, 10, yl[5])
    c.hline(4, 59, 11, or_[3])
    c.fill_rect(4, 12, 59, 20, ch[1])

    # Four Gleaming Stainless Steel Trays (y=13..20) with Shredded Green Cabbage & Fried Foods!
    trays = [
        (5, 17, "croquette"),
        (19, 31, "tonkatsu"),
        (33, 45, "kushikatsu"),
        (47, 58, "menchi"),
    ]
    for tx1, tx2, kind in trays:
        # Silver tray rim & green shredded cabbage bed
        c.fill_rect(tx1, 14, tx2, 20, ch[2])
        c.hline(tx1, tx2, 20, st[5])
        c.vline(tx1, 14, 20, st[4])
        c.vline(tx2, 14, 20, st[3])
        c.hline(tx1 + 1, tx2 - 1, 14, gr[4])
        c.hline(tx1 + 1, tx2 - 1, 19, gr[3])

        if kind == "croquette":
            # 2x3 oval golden panko potato croquettes (コロッケ) with crisp separation
            for ry in (15, 17):
                for cx in (tx1 + 1, tx1 + 5, tx1 + 9):
                    c.fill_rect(cx, ry, cx + 2, ry + 1, or_[3])
                    c.set(cx, ry, yl[5])
                    c.set(cx + 1, ry, or_[4])
                    c.set(cx + 2, ry + 1, ch[3])
        elif kind == "tonkatsu":
            # Thick golden sliced pork loin tonkatsu cutlets (とんかつ)
            for cx in (tx1 + 1, tx1 + 7):
                c.fill_rect(cx, 15, cx + 4, 18, or_[3])
                c.hline(cx, cx + 3, 15, yl[4])
                c.vline(cx + 1, 15, 18, or_[4])
                c.vline(cx + 2, 15, 18, ch[2])  # crisp slice cut line
                c.vline(cx + 3, 15, 18, or_[4])
                c.vline(cx + 4, 16, 18, ch[3])
        elif kind == "kushikatsu":
            # Skewered kushi-katsu cutlets with tiny pale wooden bamboo skewer sticks
            for cx in (tx1 + 1, tx1 + 4, tx1 + 7, tx1 + 10):
                if cx + 1 < tx2:
                    c.set(cx, 13, cr[6])  # bamboo skewer tip peeking up
                    c.fill_rect(cx, 14, cx + 1, 18, or_[4])
                    c.set(cx, 14, yl[5])
                    c.set(cx + 1, 17, or_[2])
                    c.set(cx + 1, 18, ch[3])
        else:
            # Plump round Menchi-katsu / Karaage fried mince balls
            for ry in (15, 17):
                for cx in (tx1 + 1, tx1 + 4, tx1 + 7):
                    c.fill_rect(cx, ry, cx + 1, ry + 1, or_[4])
                    c.set(cx, ry, yl[5])
                    c.set(cx + 1, ry + 1, ch[3])

        # Iconic red-and-white butcher shop price card clipped neatly at tray front-right
        px = tx2 - 4
        c.fill_rect(px, 18, px + 3, 20, wh[6])
        c.hline(px, px + 3, 18, rd[3])
        c.set(px + 1, 19, rd[3])
        c.set(px + 2, 19, rd[2])

    # Center vertical chrome glass seam + crisp white specular glass sheen
    c.vline(32, 10, 20, st[5])
    c.line(8, 11, 11, 14, wh[6])
    c.line(36, 11, 39, 14, wh[6])

    # 4. Classic Retro Shotengai Crimson-and-Cream Showcase Base (x=2..61, y=22..28)
    c.hline(2, 61, 21, st[5])
    c.fill_rect(2, 22, 61, 28, st[0])
    c.fill_rect(3, 22, 60, 27, cr[5])
    c.hline(3, 60, 22, wh[6])
    # Bold nostalgic crimson butcher shop stripe + "コロッケ" plaque
    c.fill_rect(3, 24, 46, 26, rd[3])
    c.hline(3, 46, 24, rd[4])
    c.fill_rect(18, 23, 31, 26, wh[6])
    c.stroke_rect(18, 23, 31, 26, rd[2])
    for kx in (20, 23, 26, 29):
        c.set(kx, 24, rd[3])
        c.set(kx, 25, rd[2])
    # Warm machine louver grille on lower right (x=49..58, y=23..26)
    c.fill_rect(49, 23, 58, 26, st[3])
    for gy in (24, 26):
        c.hline(50, 57, gy, st[1])

    c.save("jp-j12-butcher-croquette")


# ==============================================================================
# 6. jp-j12-tofu-shop-basin (48x32, 3x2, Class B)
# Traditional Japanese tofu-shop stainless-steel chilled water basin floating
# neat white tofu blocks beside golden fried aburaage and ganmodoki trays.
# ==============================================================================
def gen_tofu_shop_basin() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    sw = P["straw"]
    ink = P["ink"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Left Unit (x=2..27, y=3..28): Deep Stainless-Steel Chilled Tofu Water Basin (水槽)
    c.fill_rect(2, 5, 27, 28, st[0])
    # Outer brushed stainless rim around 3/4 open water tank (y=5..18)
    c.fill_rect(3, 5, 26, 18, st[4])
    c.hline(3, 26, 5, st[6])
    c.vline(3, 5, 18, st[6])
    c.hline(3, 26, 17, wh[6])  # crisp front rim bevel
    c.hline(3, 26, 18, st[3])

    # Inner recessed stainless tank wall & chilled sky-blue water (x=5..24, y=7..16)
    c.hline(5, 24, 6, st[2])
    c.fill_rect(5, 7, 24, 16, gl[4])
    c.hline(5, 24, 7, gl[3])
    # Gentle chilled water ripple highlights
    c.hline(6, 9, 16, gl[6])
    c.hline(19, 23, 8, gl[6])

    # Small chrome cold-water faucet tap on back-left rim (x=6..9, y=2..7)
    c.vline(7, 2, 6, st[5])
    c.vline(8, 2, 6, st[3])
    c.hline(7, 10, 2, st[6])
    c.set(10, 3, st[4])
    c.vline(10, 4, 7, wh[6])  # fresh cold water stream
    c.set(10, 8, gl[6])

    # Six Neat Snow-White Floating Tofu Blocks (2 rows x 3 cols inside chilled water!)
    for ry in (8, 12):
        for tx in (6, 12, 18):
            # 3/4 white tofu top face (4x2px) + submerged pale cool-white front thickness (1px)
            c.fill_rect(tx, ry, tx + 4, ry + 1, wh[6])
            c.set(tx + 4, ry + 1, cr[6])
            c.hline(tx, tx + 4, ry + 2, cw[4])

    # Brushed Stainless Tank Front Apron & Legs (x=3..26, y=19..28)
    c.fill_rect(3, 19, 26, 26, st[3])
    c.vline(4, 19, 26, st[5])
    c.vline(25, 19, 26, st[2])
    c.hline(3, 26, 19, st[1])
    c.hline(5, 24, 22, st[4])
    # Tank legs & bottom drain pipe
    c.fill_rect(3, 26, 5, 28, st[2])
    c.fill_rect(24, 26, 26, 28, st[2])
    c.fill_rect(6, 27, 23, 28, pv[0])  # open floor shadow under tank legs
    c.fill_rect(13, 26, 15, 28, st[4])  # drain valve

    # 3. Right Unit (x=28..45, y=4..28): Traditional Cedar Counter with Aburaage & Ganmodoki Trays
    c.fill_rect(28, 4, 45, 28, dw[0])
    # 3/4 Wooden Countertop Rim (y=4..18) holding two bamboo trays
    c.fill_rect(29, 4, 44, 18, cd[4])
    c.hline(29, 44, 4, cd[5])
    c.vline(29, 4, 18, cd[5])

    # Upper Bamboo Tray (x=30..43, y=5..10): Golden Fried Aburaage Pouches (油揚げ)
    c.fill_rect(30, 5, 43, 10, sw[2])
    for ax in (31, 35, 39):
        c.fill_rect(ax, 6, ax + 2, 9, or_[4])
        c.hline(ax, ax + 2, 6, yl[4])
        c.set(ax + 1, 7, yl[5])
        c.set(ax + 2, 9, or_[3])

    # Lower Bamboo Tray (x=30..43, y=11..16): Plump Round Ganmodoki Fritters (がんもどき)
    c.fill_rect(30, 11, 43, 16, sw[2])
    for gx in (32, 36, 41):
        c.fill_ellipse(gx, 13.5, 1.8, 1.5, cd[4])
        c.set(gx - 1, 13, yl[4])
        c.set(gx, 13, or_[4])
        c.set(gx, 14, rd[3])   # tiny carrot fleck
        c.set(gx + 1, 14, ink[1])  # black sesame fleck

    # Front cedar edge bevel (y=17..18) + Cedar Paneled Front with "豆腐" White Plaque (y=19..28)
    c.hline(29, 44, 17, cd[6])
    c.hline(29, 44, 18, wd[3])
    c.fill_rect(29, 19, 44, 27, wd[3])
    for vx in range(31, 44, 3):
        c.vline(vx, 19, 27, wd[2])
    # Crisp white "とうふ" shop sign plaque on front
    c.fill_rect(33, 20, 40, 26, wh[6])
    c.stroke_rect(33, 20, 40, 26, dw[1])
    c.hline(35, 38, 22, ink[1])
    c.vline(36, 21, 24, ink[1])
    c.set(38, 24, rd[3])  # red hanko stamp

    c.save("jp-j12-tofu-shop-basin")


# ==============================================================================
# 7. jp-j12-rice-shop-bags (48x48, 3x3, Class A)
# Nostalgic neighborhood Japanese rice shop display with beige-green milling
# machine and stacked kraft-paper 30kg rice sacks stamped with crimson crests.
# ==============================================================================
def gen_rice_shop_bags() -> None:
    c = Canvas(48, 48)
    md = P["midori"]
    tl = P["teal"]
    cr = P["cream"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 45, 46, pv[0], pv[1])

    # 2. Left Half (x=3..23, y=3..44): Vintage Showa Beige-Green Rice Milling Machine (精米機)
    # Class A Top Grain Hopper (x=4..22, y=3..11: 8px deep 3/4 top!)
    _draw_top_plane(c, 4, 3, 22, 11, md[0], md[3], md[4], md[5], md[6], md[1], grain=False)
    # Recessed open hopper mouth brimming with golden-cream brown rice grains (x=6..20, y=4..8)
    c.fill_rect(6, 4, 20, 8, md[2])
    for gy in range(5, 9):
        for gx in range(7, 20):
            c.set(gx, gy, cr[5] if (gx + gy) % 2 == 0 else (yl[4] if (gx * 3 + gy) % 5 == 0 else cr[4]))
    c.hline(7, 19, 8, cr[6])

    # Main Two-Tone Machine Body (x=3..23, y=12..44)
    c.fill_rect(3, 12, 23, 44, md[0])
    # Upper cream-beige control cabinet (y=12..25)
    c.fill_rect(4, 12, 22, 25, cr[4])
    c.vline(4, 12, 25, cr[6])
    c.vline(22, 12, 25, cr[2])
    c.hline(4, 22, 12, cr[6])

    # Crimson & white "精米" badge (x=6..12, y=14..16)
    c.fill_rect(6, 14, 12, 16, rd[3])
    c.set(7, 15, wh[6])
    c.set(9, 15, wh[6])
    c.set(11, 15, yl[5])

    # Round analog milling grade dial (x=15..20, y=14..19)
    c.fill_rect(15, 14, 20, 19, st[3])
    c.fill_rect(16, 15, 19, 18, wh[6])
    c.set(17, 16, rd[3])
    c.set(18, 15, rd[3])

    # Clear glass rice-flow sight window (x=6..13, y=18..23)
    c.fill_rect(6, 18, 13, 23, gl[2])
    c.stroke_rect(6, 18, 13, 23, st[2])
    c.fill_rect(7, 20, 12, 22, wh[6])  # gleaming white rice visible inside window
    c.set(7, 19, gl[6])
    # Green start switch & rotary knob on right (x=16..20, y=21..23)
    c.fill_rect(16, 21, 17, 22, gr[4])
    c.fill_rect(19, 21, 20, 22, rd[3])

    # Lower Mint-Green Machine Base & Spout Niche (x=4..22, y=26..43)
    c.hline(4, 22, 26, md[6])
    c.fill_rect(4, 27, 22, 43, md[4])
    c.vline(4, 27, 43, md[5])
    c.vline(22, 27, 43, md[2])
    # Recessed dark dispensing niche (x=7..19, y=29..41)
    c.fill_rect(7, 29, 19, 41, md[1])
    c.stroke_rect(7, 29, 19, 41, md[0])
    # Chrome rice spout pouring snow-white rice into a cedar Masu box!
    c.fill_rect(12, 29, 14, 32, st[5])
    c.vline(13, 33, 35, wh[6])  # pouring stream of white rice
    # Wooden square Masu measuring box (x=9..17, y=35..41) brimming with white rice
    c.fill_rect(10, 35, 16, 36, wh[6])
    c.fill_rect(9, 37, 17, 41, cd[4])
    c.stroke_rect(9, 37, 17, 41, dw[0])
    c.hline(10, 16, 37, cd[6])

    # 3. Right Half (x=24..45, y=9..44): Wooden Pallet & Stacked 30kg Kraft-Paper Rice Sacks (米袋)
    # Wooden slatted pallet at bottom (x=24..45, y=40..44)
    c.fill_rect(24, 40, 45, 44, dw[0])
    c.hline(25, 44, 40, cd[5])
    c.hline(25, 44, 41, cd[4])
    for px in (26, 34, 42):
        c.fill_rect(px, 42, px + 2, 43, wd[3])

    # Three Stacked Plump 30kg Kraft-Paper Rice Sacks (bottom y=32..39, mid y=24..31, top y=14..23)
    sacks = [
        (25, 32, 44, 39, False),
        (25, 24, 44, 31, False),
        (26, 14, 43, 23, True),   # Top sack shows full 6px 3/4 upper surface!
    ]
    for sx1, sy1, sx2, sy2, is_top in sacks:
        c.fill_rect(sx1, sy1, sx2, sy2, dw[1])
        c.fill_rect(sx1 + 1, sy1 + 1, sx2 - 1, sy2 - 1, cd[4])
        # Rounded sack corners
        for cx, cy in ((sx1, sy1), (sx2, sy1)):
            c.set(cx, cy, dw[2])
        if is_top:
            # Clear 6px 3/4 Kraft-paper top surface of upper sack (y=15..19)
            c.fill_rect(sx1 + 1, sy1 + 1, sx2 - 1, sy1 + 5, cr[4])
            c.hline(sx1 + 2, sx2 - 2, sy1 + 1, cr[5])
            c.hline(sx1 + 1, sx2 - 1, sy1 + 5, cr[6])
            # Crimson circular "米" crest & green harvest band printed on top face of upper sack!
            c.fill_rect(32, sy1 + 2, 36, sy1 + 4, rd[3])
            c.set(34, sy1 + 3, cr[5])
            c.vline(29, sy1 + 2, sy1 + 4, gr[3])
            c.vline(39, sy1 + 2, sy1 + 4, gr[3])
            front_y = sy1 + 6
        else:
            c.hline(sx1 + 1, sx2 - 1, sy1 + 1, cr[4])
            front_y = sy1 + 2

        # Plump front belly of kraft rice sack with tied ear seam & red crest stamp
        c.fill_rect(sx1 + 1, front_y, sx2 - 1, sy2 - 1, cd[5])
        c.hline(sx1 + 1, sx2 - 1, sy2 - 1, cd[3])
        # Kraft stitched brown/red string binding on left & right ends
        c.vline(sx1 + 2, front_y, sy2 - 1, rd[2])
        c.vline(sx2 - 2, front_y, sy2 - 1, gr[3])
        # Crimson crest stamp on sack front edge
        mid_x = (sx1 + sx2) // 2
        c.fill_rect(mid_x - 2, front_y, mid_x + 2, min(front_y + 2, sy2 - 1), rd[3])
        c.set(mid_x, front_y + 1 if front_y + 1 < sy2 else front_y, cr[6])

    # Festive Showa "新米" (New Harvest Rice) red-and-yellow sign card standing atop sack stack!
    c.vline(39, 8, 14, wd[2])
    c.fill_rect(35, 6, 43, 11, yl[5])
    c.stroke_rect(35, 6, 43, 11, rd[2])
    c.hline(36, 42, 7, wh[6])
    c.set(37, 8, rd[3])
    c.set(38, 9, rd[2])
    c.set(40, 8, rd[3])
    c.set(41, 9, rd[2])

    c.save("jp-j12-rice-shop-bags")


# ==============================================================================
# 8. jp-j12-pickle-barrel-shp (48x32, 3x2, Class B)
# Three traditional cedar-banded wooden Japanese pickle barrels filled with
# bright yellow takuan radish, red pickled plums and green cucumber tsukemono.
# ==============================================================================
def gen_pickle_barrel_shp() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    sw = P["straw"]
    ink = P["ink"]
    pv = P["pavement"]

    # 1. Ground contact shadows under the 3 barrels
    for scx in (9.0, 24.0, 39.0):
        c.shadow_oval(scx, 27.5, 6.8, 2.8, pv[0], pv[1])

    # 2. Three Traditional Cedar Taru Pickle Barrels (width 13px each: x=2..14, 17..29, 32..44)
    barrel_specs = [
        (2, 14, "takuan"),
        (17, 29, "umeboshi"),
        (32, 44, "kyuri"),
    ]

    for bx1, bx2, kind in barrel_specs:
        cx = (bx1 + bx2) / 2.0

        # Wooden Ki-fuda vertical price plaque standing at back-right of each barrel (y=1..7)
        fx = bx2 - 4
        c.fill_rect(fx, 1, fx + 3, 7, cr[5])
        c.stroke_rect(fx, 1, fx + 3, 7, dw[1])
        c.set(fx + 1, 2, ink[1])
        c.set(fx + 2, 3, ink[1])
        c.set(fx + 1, 4, rd[3])

        # Cylindrical Cedar Barrel Body (y=10..27) with curved bottom (y=28)
        for y in range(11, 28):
            for x in range(bx1, bx2 + 1):
                if x == bx1 or x == bx2:
                    c.set(x, y, dw[0])
                else:
                    t = (x - bx1) / float(bx2 - bx1)
                    if t < 0.25:
                        col = cd[5]
                    elif t < 0.55:
                        col = cd[4]
                    elif t < 0.78:
                        col = cd[3]
                    else:
                        col = wd[3]
                    # Vertical cedar stave seam lines every 3px
                    if (x - bx1) in (3, 6, 9):
                        col = wd[3] if col in (cd[5], cd[4]) else wd[2]
                    c.set(x, y, col)

        # Curved bottom edge of barrel (y=27..28)
        c.hline(bx1 + 2, bx2 - 2, 28, dw[0])
        c.set(bx1 + 1, 27, dw[0])
        c.set(bx2 - 1, 27, dw[0])
        c.hline(bx1 + 2, bx2 - 2, 27, wd[2])

        # Two Braided Bamboo Hoops curving downward by 1px across the cylinder front!
        for hy in (17, 23):
            for x in range(bx1 + 1, bx2):
                dip = 1 if (bx1 + 3 <= x <= bx2 - 3) else 0
                c.set(x, hy + dip, sw[4] if (x % 2 == 0) else sw[2])
                c.set(x, hy + dip + 1, dw[1])

        # Rich 3/4 Elliptical Cedar Barrel Top Rim (cy=10.0, rx=6.2, ry=4.2 -> 9px tall ellipse!)
        c.fill_ellipse(cx, 10.0, 6.3, 4.3, dw[0])
        c.fill_ellipse(cx, 10.0, 5.4, 3.5, cd[5])
        c.fill_ellipse(cx, 10.2, 4.5, 2.7, wd[2])  # inner barrel shadow

        # Brimming Tsukemono Pickles Mounded Inside Elliptical Top (cy=10.0, rx=4.3, ry=2.5)
        if kind == "takuan":
            # Bright golden-yellow Takuan pickled daikon logs & half-moons
            c.fill_ellipse(cx, 10.0, 4.3, 2.5, yl[3])
            for px, py, pc in (
                (-2, -1, yl[5]), (-1, -1, yl[4]), (0, -1, wh[6]), (1, -1, yl[5]),
                (-3, 0, yl[4]), (-1, 0, yl[5]), (1, 0, yl[4]), (2, 0, yl[3]),
                (-2, 1, yl[5]), (0, 1, yl[4]), (2, 1, yl[2]),
            ):
                c.set(int(cx + px), int(10 + py), pc)
        elif kind == "umeboshi":
            # Plump ruby-crimson Umeboshi pickled plums
            c.fill_ellipse(cx, 10.0, 4.3, 2.5, mp[2])
            plums = [(-2, -1), (0, -1), (2, -1), (-2, 0), (0, 0), (2, 0), (-1, 1), (1, 1)]
            for px, py in plums:
                c.set(int(cx + px), int(10 + py), rd[3])
            c.set(int(cx - 2), 9, pk[4])
            c.set(int(cx), 10, rd[4])
            c.set(int(cx + 1), 9, pk[5])
        else:
            # Crisp emerald-green Kyuri pickled cucumbers & sliced cores
            c.fill_ellipse(cx, 10.0, 4.3, 2.5, fl[2])
            for px, py, pc in (
                (-2, -1, gr[4]), (-1, -1, gr[5]), (1, -1, fl[4]), (2, -1, gr[3]),
                (-3, 0, gr[3]), (-1, 0, cr[5]), (0, 0, gr[4]), (2, 0, gr[5]),
                (-1, 1, gr[4]), (1, 1, fl[5]),
            ):
                c.set(int(cx + px), int(10 + py), pc)

        # Front lower elliptical rim lip highlight so the cedar hoop wraps cleanly in front
        c.hline(int(cx - 3), int(cx + 3), 13, cd[5])
        c.hline(int(cx - 3), int(cx + 3), 14, dw[0])

    c.save("jp-j12-pickle-barrel-shp")


# ==============================================================================
# 9. jp-j12-tea-shop-tin-wall (48x48, 3x3, Class A)
# Warm wooden Japanese tea merchant wall shelving lined with gleaming large
# crimson, green and gold cylindrical chazutsu tea canisters and kyusu teapots.
# ==============================================================================
def gen_tea_shop_tin_wall() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    md = P["midori"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    st = P["steel"]
    cr = P["cream"]
    wh = P["white"]
    br = P["brick"]
    ink = P["ink"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 45, 46, pv[0], pv[1])

    # 2. Main Showa Tea Merchant Keyaki/Cedar Wall Cabinet (x=3..44, y=3..44)
    c.fill_rect(3, 10, 44, 44, dw[1])
    c.stroke_rect(3, 10, 44, 44, dw[0])

    # Class A 3/4 Wooden Top Plane (x=3..44, y=3..10: 7px deep!)
    _draw_top_plane(c, 3, 3, 44, 10, dw[0], wd[3], wd[4], cd[4], cd[5], dw[0], grain=True)

    # Small ceremonial green matcha caddy on far-left corner of top (85%+ top plane clear)
    _draw_top_plane(c, 6, 1, 11, 5, gr[0], gr[2], gr[3], gr[4], gr[5], dw[1], grain=False)
    c.hline(7, 10, 5, yl[4])

    # Outer wooden side stiles
    c.fill_rect(4, 11, 5, 43, wd[3])
    c.vline(4, 11, 43, cd[4])
    c.fill_rect(42, 11, 43, 43, wd[2])
    c.vline(42, 11, 43, wd[3])

    # Warm recessed dark cedar back panel for upper 2 display shelves (x=6..41, y=11..33)
    c.fill_rect(6, 11, 41, 33, dw[2])
    for gx in range(10, 41, 5):
        c.vline(gx, 11, 33, dw[1])

    # 3. Tier 1 (y=12..21): Four Large Gleaming Cylindrical Chazutsu Tea Canisters (茶筒)
    canisters = [
        (7, rd, yl, cr[5], rd[3]),     # Crimson Uji Sencha canister with gold dome lid
        (16, gr, st, yl[5], gr[2]),    # Emerald Matcha canister with silver dome lid
        (25, yl, yl, wh[6], rd[3]),    # Burnished Gold Gyokuro canister
        (34, mp, yl, cr[5], ink[1]),   # Deep Maroon Hojicha canister with gold lid
    ]
    for cx1, body_r, lid_r, lbl_bg, lbl_fg in canisters:
        # Cylindrical canister body (width 7px: cx1..cx1+6, y=13..21)
        for x_off, shade in enumerate((1, 4, 5, 3, 3, 2, 0)):
            col = body_r[min(shade, len(body_r) - 1)]
            c.vline(cx1 + x_off, 14, 21, col)
        # Rounded 3/4 metallic dome cap (y=12..14)
        c.hline(cx1 + 1, cx1 + 5, 12, lid_r[5] if len(lid_r) > 5 else lid_r[4])
        c.hline(cx1, cx1 + 6, 13, lid_r[3])
        c.set(cx1 + 2, 13, wh[6])  # metallic gleam on lid
        c.hline(cx1, cx1 + 6, 14, body_r[0])  # lid seam
        # Vertical Washi paper tea label on front of cylinder (cx1+2..cx1+4, y=16..19)
        c.fill_rect(cx1 + 2, 16, cx1 + 4, 19, lbl_bg)
        c.set(cx1 + 3, 17, lbl_fg)
        c.set(cx1 + 3, 18, lbl_fg)

    # Shelf 1 Cedar Plank (y=22..23)
    c.hline(6, 41, 22, cd[5])
    c.hline(6, 41, 23, wd[3])

    # 4. Tier 2 (y=24..32): Kyusu Side-Handled Teapots (急須) & Paired Tea Caddies
    # Left (x=7..15): Tokoname Terracotta-Red Kyusu Teapot on woven coaster
    c.hline(8, 13, 32, cd[3])
    c.fill_ellipse(10.5, 29.5, 2.8, 2.2, br[3])
    c.fill_ellipse(10.2, 29.0, 1.8, 1.4, br[5])
    c.set(10, 27, br[5])       # lid knob
    c.hline(9, 12, 28, br[2])  # lid rim
    c.set(7, 29, br[4])        # left pouring spout
    c.hline(13, 15, 29, br[4]) # characteristic Japanese straight side handle!
    c.hline(13, 15, 30, dw[1])

    # Center-Left (x=17..26): Celadon Jade Porcelain Kyusu & Two Yunomi Teacups
    c.fill_ellipse(20.0, 29.5, 2.4, 2.0, tl[3])
    c.set(19, 28, tl[5])
    c.set(20, 27, wh[6])       # porcelain lid pearl
    c.set(17, 29, tl[4])       # spout
    c.hline(22, 23, 29, dw[2]) # dark wood side handle
    # Pair of white & green yunomi cups (x=24..27, y=29..32)
    for ux in (24, 26):
        c.fill_rect(ux, 29, ux + 1, 32, wh[5])
        c.set(ux, 29, wh[6])
        c.hline(ux, ux + 1, 31, gr[3])

    # Right (x=29..40): Two Medium Green & Crimson Gift Tea Tins in Wooden Box
    c.fill_rect(29, 26, 40, 32, cd[4])
    c.stroke_rect(29, 26, 40, 32, dw[0])
    # Green tin left, crimson tin right
    c.fill_rect(30, 25, 34, 31, gr[3])
    c.vline(31, 25, 31, gr[5])
    c.hline(30, 34, 25, yl[4])
    c.fill_rect(35, 25, 39, 31, rd[3])
    c.vline(36, 25, 31, rd[5])
    c.hline(35, 39, 25, yl[4])

    # Shelf 2 Cedar Plank (y=33..34)
    c.hline(4, 43, 33, cd[5])
    c.hline(4, 43, 34, wd[3])

    # 5. Lower Cabinet Base (y=35..43): Traditional Slatted Cedar Sliding Doors & "茶" Crest
    c.fill_rect(6, 35, 23, 42, wd[3])
    c.stroke_rect(6, 35, 23, 42, dw[0])
    c.fill_rect(24, 35, 41, 42, wd[3])
    c.stroke_rect(24, 35, 41, 42, dw[0])
    for sx in range(8, 22, 2):
        c.vline(sx, 36, 41, cd[3])
    for sx in range(26, 40, 2):
        c.vline(sx, 36, 41, cd[3])
    # Recessed finger pulls & small green "茶" medallion
    c.vline(21, 38, 40, dw[0])
    c.vline(26, 38, 40, dw[0])
    c.fill_rect(12, 37, 16, 40, md[3])
    c.stroke_rect(12, 37, 16, 40, dw[0])
    c.set(14, 38, yl[5])
    c.hline(13, 15, 39, yl[4])

    c.save("jp-j12-tea-shop-tin-wall")


# ==============================================================================
# 10. jp-j12-scale-hanging-sh (32x32, 2x2, Class B)
# Retro mint-green Japanese market tabletop spring dial scale resting beside
# rolled brown paper bags and red market baskets.
# ==============================================================================
def gen_scale_hanging_sh() -> None:
    c = Canvas(32, 32)
    tl = P["teal"]
    md = P["midori"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 29, 30, pv[0], pv[1])

    # 2. Compact Shotengai Wooden Packing Table (x=2..29, y=14..28)
    # Under-table shadow & lower shelf slat
    c.fill_rect(4, 20, 27, 27, dw[0])
    c.fill_rect(5, 20, 26, 25, pv[0])
    c.hline(5, 26, 25, cd[4])
    c.hline(5, 26, 26, wd[3])

    # Nested Bright Red Plastic Shotengai Shopping Baskets on Lower Shelf (x=12..25, y=20..25)
    c.fill_rect(12, 21, 24, 25, rd[2])
    c.stroke_rect(12, 21, 24, 25, rd[0])
    c.hline(11, 25, 21, rd[4])  # top rim of top red basket
    c.hline(11, 25, 22, rd[3])  # rim of second nested basket
    for mx in range(14, 23, 2):
        c.set(mx, 23, rd[4])
        c.set(mx, 24, dw[1])    # mesh holes
    # Folded yellow/white basket handles
    c.hline(15, 21, 20, yl[5])

    # Front left & right wooden table legs (x=3..5, x=26..28, y=19..28)
    for lx in (3, 26):
        c.fill_rect(lx, 19, lx + 2, 28, wd[3])
        c.stroke_rect(lx, 19, lx + 2, 28, dw[0])
        c.vline(lx + 1, 20, 27, cd[4])

    # Deep 3/4 Cedar Tabletop (x=2..29, y=13..19: 6px deep!)
    _draw_top_plane(c, 2, 13, 29, 19, dw[0], wd[3], cd[3], cd[4], cd[5], dw[0], grain=True)

    # 3. Left Side Atop Table (x=4..16, y=2..16): Retro Mint-Green Tabletop Analog Spring Dial Scale!
    # Gleaming 3/4 Stainless-Steel Weighing Tray Pan (x=4..16, y=2..5)
    c.hline(5, 15, 2, st[5])
    c.fill_rect(4, 3, 16, 4, st[4])
    c.hline(5, 15, 3, wh[6])
    c.set(4, 2, st[6])   # upturned left pan lip
    c.set(16, 2, st[4])  # upturned right pan lip
    c.hline(4, 16, 5, st[1])
    # Pan support stem (x=9..11, y=6)
    c.fill_rect(9, 6, 11, 6, st[3])
    c.set(9, 6, st[5])

    # Mint-Green Enameled Scale Housing (x=5..15, y=7..16)
    c.fill_rect(5, 7, 15, 16, tl[0])
    c.hline(6, 14, 7, tl[5])   # 3/4 mint top shoulder
    c.fill_rect(6, 8, 14, 15, tl[3])
    c.vline(6, 8, 15, tl[4])
    c.vline(14, 8, 15, tl[2])
    c.hline(5, 15, 15, tl[4])  # flared mint base foot
    c.hline(5, 15, 16, tl[1])

    # Large Round White Analog Dial Face (x=7..13, y=8..14)
    c.fill_ellipse(10.0, 11.0, 3.2, 3.2, st[3])
    c.fill_ellipse(10.0, 11.0, 2.4, 2.4, wh[6])
    # Tiny dark scale ticks + crisp red pointer needle!
    c.set(10, 9, st[2])
    c.set(8, 11, st[2])
    c.set(12, 11, st[2])
    c.set(10, 11, rd[3])  # center pivot
    c.set(11, 10, rd[3])  # angled red pointer needle

    # 4. Right Side Atop Table (x=18..28, y=5..16): Rolled Kraft Brown Paper Bags & Bag Stand!
    # Wooden/wire upright bag holder rack & flat kraft paper bag stack (x=18..24, y=6..15)
    c.fill_rect(18, 6, 24, 15, dw[1])
    c.fill_rect(19, 7, 23, 14, cd[5])
    c.hline(19, 23, 7, cr[5])   # 3/4 top edge of bag stack
    c.vline(19, 7, 14, cr[4])
    c.hline(19, 23, 10, rd[3])  # crimson twine/band holding bags
    c.set(21, 9, rd[2])         # tiny shop stamp

    # Rolled cylinder bundles of brown kraft bags leaning upright beside stack (x=24..28, y=8..16)
    for rx, ry in ((24, 8), (26, 9)):
        c.fill_rect(rx, ry, rx + 1, 15, cd[4])
        c.set(rx, ry, cr[5])        # hollow paper roll top
        c.vline(rx, ry + 1, 15, cr[4])
        c.set(rx, 12, rd[3])        # red rubber band

    c.save("jp-j12-scale-hanging-sh")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j12-yaoya-veg-stand", 4, 2, "B"),
    ("jp-j12-yaoya-melon-box", 3, 2, "B"),
    ("jp-j12-sakanaya-ice-tray", 4, 2, "B"),
    ("jp-j12-sakanaya-tanks", 3, 3, "A"),
    ("jp-j12-butcher-croquette", 4, 2, "B"),
    ("jp-j12-tofu-shop-basin", 3, 2, "B"),
    ("jp-j12-rice-shop-bags", 3, 3, "A"),
    ("jp-j12-pickle-barrel-shp", 3, 2, "B"),
    ("jp-j12-tea-shop-tin-wall", 3, 3, "A"),
    ("jp-j12-scale-hanging-sh", 2, 2, "B"),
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
        "J12 Showa Greengrocer, Fishmonger, Butcher & Grocery - Batch j12_b04 (4x QA + 1x | fable-city.json)",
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
    gen_yaoya_veg_stand()
    gen_yaoya_melon_box()
    gen_sakanaya_ice_tray()
    gen_sakanaya_tanks()
    gen_butcher_croquette()
    gen_tofu_shop_basin()
    gen_rice_shop_bags()
    gen_pickle_barrel_shp()
    gen_tea_shop_tin_wall()
    gen_scale_hanging_sh()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
