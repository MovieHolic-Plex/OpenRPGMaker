#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Town — Batch j12_b02
(쇼와 과자가게 다가시야(駄菓子屋)·문방구·뽑기 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned counter, panda ride, doorway noren, arcade & shelves!)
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
# 1. jp-j12-dagashi-jar-shelf (64x48, 4x3, Class A)
# Warm wooden Showa penny-candy shop (dagashiya) wall cabinet packed with clear
# slanted glass candy jars, colorful snack boxes and 10-yen/30-yen tags.
# ==============================================================================
def gen_dagashi_jar_shelf() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    pv = P["pavement"]
    mp = P["maple"]

    # 1. Ground contact shadow (offset down-right)
    c.shadow_rect(4, 41, 61, 46, pv[0], pv[1])

    # 2. Main Showa Wooden Cabinet Body (x=3..60, y=3..44)
    c.fill_rect(3, 10, 60, 44, dw[1])
    c.stroke_rect(3, 10, 60, 44, dw[0])

    # Deep Class A 3/4 Wooden Cabinet Top Plane (x=3..60, y=3..10: 6px top + bevel + eave)
    _draw_top_plane(c, 3, 3, 60, 10, dw[0], wd[3], wd[4], cd[4], cd[5], dw[0], grain=True)

    # Small nostalgic red biscuit tin on far-left corner of top plane (leaving 80%+ of top clear)
    _draw_top_plane(c, 6, 1, 14, 5, rd[0], rd[2], rd[3], rd[4], rd[5], dw[1], grain=False)
    c.fill_rect(6, 5, 14, 7, rd[2])
    c.stroke_rect(6, 5, 14, 7, rd[0])
    c.hline(8, 12, 6, yl[4])

    # Outer side stiles & center divider stile
    c.fill_rect(4, 11, 5, 43, wd[3])
    c.vline(4, 11, 43, cd[4])
    c.fill_rect(58, 11, 59, 43, wd[2])
    c.vline(58, 11, 43, wd[3])
    c.fill_rect(31, 11, 32, 34, wd[3])
    c.vline(31, 11, 34, cd[3])

    # Recessed warm wood slatted interior back panels
    for bx1, bx2 in ((6, 30), (33, 57)):
        c.fill_rect(bx1, 11, bx2, 34, dw[2])
        c.hline(bx1, bx2, 11, dw[0])
        for gx in range(bx1 + 4, bx2, 5):
            c.vline(gx, 12, 34, dw[1])

    # 3. Tier 1 (y=12..21): Six Slanted Clear Glass Nekobin Candy Jars (地球瓶 / 猫瓶)
    jar_specs = [
        # (x_left, lid_ramp, candy_colors)
        (7, st, [pk[4], pk[5], yl[4], yl[5], tl[4], wh[6]]),     # Konpeito sugar stars
        (15, rd, [rd[2], rd[3], mp[3], rd[4]]),                  # Sumomo / pickled plums
        (23, bl, [tl[4], tl[5], bl[4], wh[6], cr[5]]),           # Ramune soda drops
        (34, st, [cd[3], cd[4], cd[5], yl[3]]),                  # Kinako-bo / kokuto sticks
        (42, rd, [or_[3], or_[4], yl[4], yl[5]]),                # Mikan & lemon drops
        (50, st, [gr[3], gr[4], gr[5], yl[4]]),                  # Melon & matcha candies
    ]
    for jx, lid_r, candies in jar_specs:
        # Clear rounded glass jar body (jx..jx+6, y=13..20)
        c.fill_rect(jx, 14, jx + 6, 20, gl[2])
        c.hline(jx + 1, jx + 5, 13, gl[3])
        c.vline(jx, 14, 19, gl[4])
        c.vline(jx + 6, 14, 19, gl[1])
        c.hline(jx + 1, jx + 5, 20, gl[1])
        # Colorful candy fill inside bottom 2/3 of jar (y=16..19)
        for cy in range(16, 20):
            for cx in range(jx + 1, jx + 6):
                col = candies[(cx * 3 + cy * 5) % len(candies)]
                c.set(cx, cy, col)
        # Slanted 3/4 round metal screw-lid facing forward-left (jx+1..jx+5, y=12..14)
        c.fill_rect(jx + 1, 12, jx + 5, 14, lid_r[3])
        c.hline(jx + 1, jx + 4, 12, lid_r[5] if len(lid_r) > 5 else lid_r[4])
        c.hline(jx + 1, jx + 5, 14, lid_r[1])
        # Crisp glass specular shine over candy
        c.set(jx + 1, 15, wh[6])
        c.set(jx + 1, 16, gl[6])
        c.set(jx + 2, 15, gl[5])

    # Shelf 1 Plank (y=21..23) + 10-yen / 20-yen price tags
    c.hline(6, 57, 21, cd[5])
    c.hline(6, 57, 22, wd[3])
    c.hline(6, 57, 23, dw[0])
    for tx in (9, 17, 25, 36, 44, 52):
        c.fill_rect(tx, 22, tx + 3, 23, yl[5] if tx % 2 == 1 else wh[5])
        c.set(tx + 1, 22, rd[3])
        c.set(tx + 2, 22, rd[2])

    # 4. Tier 2 (y=24..33): Open Tilted Dagashi Display Cartons (Umaibo, Big Katsu, Gum, Choco)
    box_specs = [
        # (x1, x2, box_col, inner_cols)
        (7, 13, yl, [yl[4], rd[3], or_[4], wh[5]]),       # Corn puff Umaibo yellow carton
        (15, 21, rd, [rd[4], wh[6], yl[5], pk[4]]),       # Berry/Choco snack packs
        (23, 29, bl, [bl[4], wh[6], yl[4], tl[4]]),       # Soda gum & mint boxes
        (34, 40, fw, [cd[3], dw[3], cr[5], fw[4]]),       # Big Katsu & Fugashi brown sugar
        (42, 49, pk, [pk[3], pk[5], wh[6], yl[4]]),       # Sakura mochi candy tray
        (51, 56, gr, [gr[3], gr[5], yl[4], wh[5]]),       # Melon & sour gum packs
    ]
    for bx1, bx2, bramp, icols in box_specs:
        # Open tilted cardboard display box (y=25..32)
        c.fill_rect(bx1, 26, bx2, 32, bramp[2])
        c.hline(bx1, bx2, 25, bramp[4])  # back lip of tilted carton
        # Packed snack wrappers inside tilted top (y=26..29)
        for sy in range(26, 30):
            for sx in range(bx1 + 1, bx2):
                c.set(sx, sy, icols[(sx + sy * 2) % len(icols)])
        # Front lower cardboard lip (y=30..32)
        c.fill_rect(bx1, 30, bx2, 32, bramp[3])
        c.hline(bx1, bx2, 30, bramp[5] if len(bramp) > 5 else bramp[4])
        c.hline(bx1 + 1, bx2 - 1, 31, wh[5])

    # Shelf 2 Plank (y=33..35) + 10円 / 30円 tags
    c.hline(4, 59, 33, cd[5])
    c.hline(4, 59, 34, wd[3])
    c.hline(4, 59, 35, dw[0])
    for tx in (9, 17, 25, 36, 44, 52):
        c.fill_rect(tx, 34, tx + 3, 35, wh[6] if tx % 2 == 0 else yl[4])
        c.set(tx + 1, 34, rd[3])

    # 5. Tier 3 (y=36..43): Bulk Wooden Drawers & Penny-Candy Pull Cubbies
    cubbies = [(6, 17), (19, 30), (33, 44), (46, 57)]
    cubby_accents = [rd[3], yl[4], tl[3], or_[4]]
    for idx, (cx1, cx2) in enumerate(cubbies):
        c.fill_rect(cx1, 36, cx2, 42, wd[3])
        c.stroke_rect(cx1, 36, cx2, 42, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 37, cd[4])
        # Small clear window / label frame showing bulk candy tone
        c.fill_rect(cx1 + 2, 38, cx2 - 2, 40, gl[2])
        c.hline(cx1 + 3, cx2 - 3, 39, cubby_accents[idx])
        c.set(cx1 + 2, 38, gl[5])
        # Brass cup handle
        mx = (cx1 + cx2) // 2
        c.hline(mx - 1, mx + 1, 41, yl[4])

    # Base plinth & corner feet
    c.fill_rect(4, 43, 59, 44, dw[1])
    c.hline(3, 60, 44, dw[0])
    c.fill_rect(4, 44, 8, 45, dw[0])
    c.fill_rect(55, 44, 59, 45, dw[0])

    c.save("jp-j12-dagashi-jar-shelf")


# ==============================================================================
# 2. jp-j12-dagashi-kuji-board (48x48, 3x3, Class A)
# Vibrant nostalgic Japanese dagashiya wooden display rack hanging colorful
# punch-lottery cards, string-pull toy prizes and paper planes.
# ==============================================================================
def gen_dagashi_kuji_board() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 41, 45, 46, pv[0], pv[1])

    # 2. Wooden Display Rack Structure (x=4..43, y=3..44)
    c.fill_rect(4, 10, 43, 44, dw[1])
    c.stroke_rect(4, 10, 43, 44, dw[0])

    # Deep Class A 3/4 Top Canopy Box (x=4..43, y=3..10: 6px top + bevel + overhang)
    _draw_top_plane(c, 4, 3, 43, 10, dw[0], wd[3], wd[4], cd[4], cd[5], dw[0], grain=True)

    # Festive Showa Red & Gold Header Signboard (x=5..42, y=11..14)
    c.fill_rect(5, 11, 42, 14, rd[2])
    c.hline(5, 42, 11, rd[4])
    c.hline(5, 42, 14, dw[0])
    # Decorative yellow/white sunburst stripes & 'あたり / くじ' pixel lettering
    for sx in (6, 7, 10, 11, 36, 37, 40, 41):
        c.vline(sx, 11, 13, yl[4])
    # Bold white/yellow center plaque
    c.fill_rect(15, 11, 32, 13, yl[4])
    c.fill_rect(16, 12, 31, 13, wh[6])
    for lx in (18, 19, 22, 24, 27, 29):
        c.set(lx, 12, rd[2])
        c.set(lx, 13, rd[3])

    # Wooden side pillars (x=4..5, x=42..43) & Warm slatted pegboard back (x=6..41, y=15..35)
    c.fill_rect(4, 11, 5, 43, wd[3])
    c.vline(4, 11, 43, cd[4])
    c.fill_rect(42, 11, 43, 43, wd[2])
    c.fill_rect(6, 15, 41, 35, wd[2])
    for py in range(16, 35, 3):
        c.hline(6, 41, py, wd[1])

    # 3. Left Section (x=7..18, y=16..34): Colorful Punch-Lottery Board (当てくじ / パンチくじ)
    c.fill_rect(7, 16, 18, 34, cr[5])
    c.stroke_rect(7, 16, 18, 34, rd[2])
    # Grand prize #1 shiny robot/hero card pinned at top of board (x=9..16, y=17..21)
    c.fill_rect(9, 17, 16, 21, nv[2])
    c.hline(9, 16, 17, yl[4])
    c.fill_rect(11, 18, 14, 20, rd[4])
    c.set(12, 18, yl[5])
    c.set(13, 18, wh[6])
    # Grid of colorful numbered punch circles (y=23..33)
    punch_cols = [pk[4], tl[4], yl[4], or_[4], bl[4], gr[4], rd[4]]
    for gy_i, py in enumerate(range(23, 34, 2)):
        for gx_i, px in enumerate(range(8, 18, 2)):
            c.set(px, py, punch_cols[(gx_i * 3 + gy_i * 2) % len(punch_cols)])
            c.set(px + 1, py, wh[5] if (gx_i + gy_i) % 3 == 0 else punch_cols[(gx_i + gy_i) % len(punch_cols)])

    # 4. Center Section (x=20..30, y=16..35): String-Pull Toy Prizes (糸引きくじ)
    # Dangling miniature prizes at upper end (y=16..24)
    # Prize A: Golden champion medal (x=20..22, y=17..20)
    c.fill_rect(20, 17, 22, 19, yl[4])
    c.set(21, 18, yl[5])
    c.set(21, 16, rd[3])
    # Prize B: Green kaiju soft-vinyl monster figure (x=24..27, y=16..21)
    c.fill_rect(24, 17, 27, 21, gr[3])
    c.hline(25, 26, 16, gr[4])
    c.set(25, 17, yl[5])
    c.set(26, 19, rd[4])
    # Prize C: Pink sparkle heart compact & whistle (x=28..30, y=18..21)
    c.fill_rect(28, 18, 30, 20, pk[4])
    c.set(29, 19, wh[6])
    # Prize D: Mini red sports car & blue capsule (x=21..29, y=22..24)
    c.fill_rect(21, 22, 24, 24, rd[3])
    c.set(22, 22, gl[5])
    c.fill_rect(26, 22, 29, 24, bl[4])
    c.set(27, 22, wh[6])

    # Radiating bundle of colorful pull-strings gathering into bottom pull-tab cluster (y=25..34)
    string_cols = [rd[4], wh[6], yl[4], tl[4], pk[4]]
    for idx_s, sx in enumerate(range(20, 31, 2)):
        c.line(sx, 24, 25, 32, string_cols[idx_s % len(string_cols)])
    # Gathered pull-tabs at bottom (x=23..27, y=32..34)
    c.fill_rect(23, 32, 27, 34, yl[4])
    c.hline(23, 27, 34, rd[4])
    c.set(25, 33, wh[6])

    # 5. Right Section (x=32..40, y=16..34): Hanging Paper Planes / Balsa Gliders (ソフトグライダー)
    # Top hanging white-and-red paper plane pointing up-left (x=32..40, y=16..22)
    c.line(33, 17, 39, 21, wh[6])
    c.line(33, 17, 36, 22, wh[5])
    c.fill_rect(34, 18, 38, 20, wh[6])
    c.set(36, 19, rd[3])  # red wing roundel
    c.set(33, 17, rd[4])  # red nose cap
    # Second hanging colorful packaged glider envelopes (x=32..40, y=24..34)
    c.fill_rect(32, 24, 35, 33, bl[3])
    c.hline(32, 35, 24, yl[4])
    c.vline(33, 26, 32, wh[6])
    c.set(34, 28, rd[4])

    c.fill_rect(37, 24, 40, 33, or_[3])
    c.hline(37, 40, 24, wh[6])
    c.vline(38, 26, 32, yl[5])
    c.set(39, 28, bl[4])

    # 6. Lower 3/4 Toy & Superball Bin Base (x=4..43, y=35..44)
    # Visible 3px 3/4 bin interior & front rail
    c.fill_rect(6, 35, 41, 38, dw[2])
    # Colorful superballs, slime tubs & balsa glider tips peeking out of lower bin (y=35..38)
    bin_toys = [rd[4], yl[4], tl[4], bl[4], pk[4], gr[4], wh[6], or_[4]]
    for bx in range(7, 41):
        c.set(bx, 36, bin_toys[bx % len(bin_toys)])
        c.set(bx, 37, bin_toys[(bx * 3 + 1) % len(bin_toys)])
    # Front wooden bin apron (y=38..43)
    c.hline(5, 42, 38, cd[5])
    c.fill_rect(5, 39, 42, 43, wd[3])
    c.hline(5, 42, 43, dw[1])
    # Handwritten '10円 くじ' placard on front apron
    c.fill_rect(17, 39, 30, 42, cr[5])
    c.stroke_rect(17, 39, 30, 42, rd[2])
    for px in (19, 21, 24, 26, 28):
        c.set(px, 40, rd[3])
        c.set(px, 41, nv[2])

    c.hline(4, 43, 44, dw[0])

    c.save("jp-j12-dagashi-kuji-board")


# ==============================================================================
# 3. jp-j12-dagashi-ice-chest (48x32, 3x2, Class B)
# Retro cream-and-sky-blue sliding-glass dagashiya chest freezer stocked with
# colorful popsicles, ice cups and chilled green ramune bottles.
# ==============================================================================
def gen_dagashi_ice_chest() -> None:
    c = Canvas(48, 32)
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gl = P["glass"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    cd = P["cedar"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 25, 45, 30, pv[0], pv[1])

    # 2. Deep 3/4 Top Sliding-Glass Freezer Deck (x=3..44, y=4..16)
    # Outer cream/steel rounded top collar (x=3..44, y=4..15)
    c.fill_rect(3, 4, 44, 15, cw[4])
    c.stroke_rect(3, 4, 44, 15, st[1])
    c.hline(4, 43, 4, wh[6])
    c.vline(4, 5, 14, wh[6])
    # Dark gray rubber gasket track around sliding glass (x=5..42, y=5..14)
    c.stroke_rect(5, 5, 42, 14, st[2])
    c.fill_rect(6, 6, 41, 13, gl[1])

    # Stocked Frozen Treats Visible Under the Sliding Glass (y=6..13)
    # Left wire basket (x=7..18): Soda blue popsicles, orange twin bars, pink strawberry bars
    c.stroke_rect(6, 6, 19, 13, cw[3])
    # Sky-blue soda bars (Garigari-kun style)
    c.fill_rect(8, 7, 10, 11, tl[4])
    c.hline(8, 10, 7, tl[5])
    c.set(9, 12, cd[5])  # wooden stick
    # Bright orange mikan popsicle
    c.fill_rect(12, 7, 14, 11, or_[4])
    c.hline(12, 14, 7, yl[4])
    c.set(13, 12, cd[5])
    # Strawberry pink bar
    c.fill_rect(16, 7, 18, 11, pk[4])
    c.set(17, 12, cd[5])

    # Middle wire basket (x=20..30): Nostalgic round Showa vanilla/strawberry ice cups
    c.stroke_rect(20, 6, 30, 13, cw[3])
    for cx, cy, lid_c in ((22, 7, rd[3]), (27, 7, bl[4]), (22, 10, yl[4]), (27, 10, gr[3])):
        c.fill_rect(cx, cy, cx + 2, cy + 2, wh[6])
        c.set(cx + 1, cy + 1, lid_c)

    # Right chilled bay (x=31..40): Chilled green/aqua Codd-neck glass Ramune bottles on ice
    c.fill_rect(31, 6, 40, 13, gl[2])
    for rx in (32, 35, 38):
        c.fill_rect(rx, 8, rx + 1, 12, tl[4])
        c.set(rx, 9, tl[5])
        c.set(rx, 7, bl[4])   # blue plastic ramune marble-mouth cap
        c.set(rx + 1, 10, gr[3])

    # Center overlapping aluminum sliding-glass divider & plastic handles
    c.vline(23, 6, 13, st[4])
    c.vline(24, 6, 13, st[2])
    c.vline(8, 8, 11, st[3])   # left glass slide grip
    c.vline(39, 8, 11, st[3])  # right glass slide grip

    # Crisp diagonal chilled glass specular highlights across both glass panes
    c.line(9, 6, 14, 11, gl[6])
    c.line(10, 6, 15, 11, wh[6])
    c.line(27, 6, 32, 11, gl[6])
    c.set(28, 7, wh[6])

    # 1px front top rim highlight (y=15) & 1px under-collar overhang shadow (y=16)
    c.hline(4, 43, 15, wh[6])
    c.set(3, 15, st[1])
    c.set(44, 15, st[1])
    c.hline(4, 43, 16, bl[1])
    c.set(3, 16, st[0])
    c.set(44, 16, st[0])

    # 3. Retro Cream-and-Sky-Blue Front Enamel Body (x=3..44, y=17..28)
    # Upper cream band (y=17..20) & lower nostalgic sky-blue band (y=21..27)
    c.fill_rect(3, 17, 44, 20, cr[5])
    c.hline(4, 43, 17, cr[6])
    c.fill_rect(3, 21, 44, 27, bl[4])
    c.hline(4, 43, 21, tl[5])  # crisp aqua-white pinstripe
    c.hline(4, 43, 27, bl[2])
    # Side vertical outlines & subtle right shading
    c.vline(3, 17, 27, st[1])
    c.vline(4, 17, 20, wh[6])
    c.vline(4, 21, 26, bl[5])
    c.vline(43, 17, 20, cr[3])
    c.vline(43, 21, 26, bl[2])
    c.vline(44, 17, 27, nv[0])

    # Center Retro Red-and-White 'アイス (ICE)' Graphic Decal (x=13..29, y=18..25)
    c.fill_rect(13, 18, 29, 25, wh[6])
    c.stroke_rect(13, 18, 29, 25, rd[3])
    # Bold red 'アイス' katakana pixel strokes inside badge
    # ア (x=15..17)
    c.hline(15, 17, 20, rd[3])
    c.set(17, 21, rd[3])
    c.vline(16, 21, 23, rd[3])
    # イ (x=19..21)
    c.line(21, 20, 19, 22, rd[3])
    c.vline(20, 21, 23, rd[3])
    # ス (x=23..25)
    c.hline(23, 25, 20, rd[3])
    c.line(25, 20, 23, 23, rd[3])
    c.set(25, 23, rd[3])
    # Cute mini orange popsicle icon on badge right (x=27, y=20..23)
    c.vline(27, 20, 22, or_[4])
    c.set(27, 23, cd[4])

    # Right Lower Compressor Louver Grille & Temperature Dial (x=33..41, y=22..26)
    c.fill_rect(33, 22, 41, 26, st[2])
    for ly in (23, 25):
        c.hline(34, 40, ly, st[0])
    c.set(31, 24, gr[4])  # tiny green power pilot light

    # Dark rubber caster wheels / feet (y=28)
    c.hline(3, 44, 28, nv[0])
    c.fill_rect(5, 28, 8, 29, st[0])
    c.fill_rect(39, 28, 42, 29, st[0])

    c.save("jp-j12-dagashi-ice-chest")


# ==============================================================================
# 4. jp-j12-dagashi-counter-wd (64x32, 4x2, Class B)
# Unmanned weathered cedar dagashiya shopkeeper counter topped with tiny candy
# tubs, wooden soroban abacus, coin tray and yellow shopping baskets. NO people!
# ==============================================================================
def gen_dagashi_counter_wd() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 25, 61, 30, pv[0], pv[1])

    # 2. Weathered Cedar Shopkeeper Counter Lower Body (x=4..59, y=16..28)
    c.fill_rect(4, 16, 59, 28, wd[3])
    c.stroke_rect(4, 16, 59, 28, dw[0])

    # Vertical tongue-and-groove weathered cedar boards across front face
    for bx in range(5, 59):
        plank_col = cd[3] if (bx // 3) % 2 == 0 else wd[3]
        if bx > 46:
            plank_col = wd[2] if (bx // 3) % 2 == 0 else dw[3]
        c.vline(bx, 16, 26, plank_col)
        if bx % 3 == 0:
            c.vline(bx, 16, 26, dw[2])
    c.vline(5, 16, 26, cd[4])

    # Built-in Front Glass Penny-Candy Showcase Window on Left Half (x=7..28, y=18..25)
    c.fill_rect(7, 18, 28, 25, dw[1])
    c.stroke_rect(7, 18, 28, 25, dw[0])
    c.fill_rect(8, 19, 27, 24, gl[2])
    # Tiny colorful candy packets visible behind front counter glass
    front_treats = [rd[4], yl[4], pk[4], tl[4], or_[4], wh[5], gr[4]]
    for fx in range(9, 27, 3):
        c.fill_rect(fx, 21, fx + 1, 23, front_treats[(fx // 3) % len(front_treats)])
        c.set(fx, 20, wh[5])
    # Center glass mullion & diagonal glass shine
    c.vline(17, 19, 24, wd[3])
    c.line(10, 19, 13, 22, gl[5])
    c.set(10, 19, wh[6])
    c.line(20, 19, 23, 22, gl[5])

    # Faded retro red-and-cream enamel price sticker on right planks (x=38..45, y=19..23)
    c.fill_rect(38, 19, 45, 23, cr[5])
    c.stroke_rect(38, 19, 45, 23, rd[2])
    c.hline(39, 44, 20, rd[3])
    c.set(40, 21, rd[3])
    c.set(42, 21, bl[3])
    c.set(43, 21, rd[3])

    # Weathered dark kickplate plinth (y=27..28)
    c.fill_rect(5, 27, 58, 28, dw[1])
    c.hline(4, 59, 28, dw[0])

    # 3. Deep 3/4 Top-Down Weathered Cedar Countertop Slab (x=3..60, y=6..15: 8px top + bevel + eave)
    _draw_top_plane(c, 3, 6, 60, 15, dw[0], wd[3], wd[4], cd[4], cd[5], dw[0], grain=True)
    # Horizontal plank seam across deep cedar top
    c.hline(4, 59, 10, wd[3])

    # 4. Nostalgic Dagashiya Props Resting on Countertop (strictly ZERO people!)
    # (A) Left: Stack of Bright Yellow Mini Plastic Shopping Baskets (x=6..15, y=3..12)
    # Lower nested basket rims
    c.fill_rect(6, 8, 15, 12, yl[3])
    c.hline(6, 15, 10, or_[3])
    c.hline(6, 15, 12, dw[1])
    # Top basket 3/4 rectangular opening (x=6..15, y=4..8)
    c.fill_rect(6, 4, 15, 8, yl[4])
    c.stroke_rect(6, 4, 15, 8, or_[2])
    c.hline(7, 14, 4, yl[5])
    c.fill_rect(8, 5, 13, 7, yl[2])  # recessed basket interior mesh
    # Folded wire/plastic handles resting on rim
    c.hline(8, 13, 3, st[4])
    c.set(8, 4, st[3])
    c.set(13, 4, st[3])

    # (B) Mid-Left: Two Miniature Clear Penny-Candy Tubs with Red & Blue Snap Lids (x=19..31, y=4..12)
    # Tub 1 (Red lid, colorful gumballs, x=19..24, y=4..12)
    c.fill_rect(19, 6, 24, 11, gl[3])
    c.vline(19, 6, 11, gl[5])
    c.vline(24, 6, 11, gl[1])
    for gx, gy, gc in ((20, 8, rd[4]), (21, 9, yl[4]), (22, 8, pk[4]), (23, 9, gr[4]), (20, 10, tl[4]), (22, 10, or_[4])):
        c.set(gx, gy, gc)
    c.set(20, 7, wh[6])
    c.fill_rect(19, 4, 24, 6, rd[3])
    c.hline(20, 23, 4, rd[5])
    c.hline(19, 24, 12, dw[1])

    # Tub 2 (Sky-blue lid, sour lemon/soda candies, x=26..31, y=5..12)
    c.fill_rect(26, 7, 31, 11, gl[3])
    c.vline(26, 7, 11, gl[5])
    for gx, gy, gc in ((27, 9, yl[5]), (28, 10, tl[5]), (29, 9, wh[6]), (30, 10, yl[4])):
        c.set(gx, gy, gc)
    c.fill_rect(26, 5, 31, 7, bl[4])
    c.hline(27, 30, 5, tl[5])
    c.hline(26, 31, 12, dw[1])

    # (C) Mid-Right: Authentic Wooden Showa Soroban Abacus (そろばん, x=35..46, y=7..12)
    c.fill_rect(35, 7, 46, 12, dw[0])
    c.fill_rect(36, 8, 45, 11, dw[2])
    # Horizontal reckoning divider bar across soroban
    c.hline(36, 45, 9, cd[5])
    # Columns of tiny birch/bone abacus beads
    for ax in range(36, 46):
        if ax % 2 == 0:
            c.set(ax, 8, cr[5])
            c.set(ax, 10, cd[5])
            c.set(ax, 11, cr[4])
        else:
            c.set(ax, 10, cr[5])

    # (D) Far-Right: Blue Rubber Coin Tray (カルトン) with 10-Yen & 100-Yen Coins (x=49..57, y=7..12)
    c.fill_rect(49, 8, 57, 12, bl[2])
    c.fill_rect(50, 8, 56, 11, bl[4])
    c.hline(50, 56, 7, bl[3])
    c.hline(50, 56, 12, nv[0])
    # Gleaming copper 10-yen & silver 100-yen coins on tray
    c.set(51, 9, or_[4])
    c.set(52, 10, or_[3])
    c.set(54, 9, wh[6])
    c.set(55, 10, yl[5])

    c.save("jp-j12-dagashi-counter-wd")


# ==============================================================================
# 5. jp-j12-kiddy-ride-panda (32x48, 2x3, Class A)
# Classic nostalgic Japanese Showa rooftop/shopfront 100-yen coin-operated
# white-and-black mechanical panda kiddie ride on red base. NO people!
# ==============================================================================
def gen_kiddy_ride_panda() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 41, 29, 46, pv[0], pv[1])

    # 2. Class A Red Metal Coin-Op Platform Base (x=4..27, y=30..44)
    # Deep 6px 3/4 Top Platform Deck (x=4..27, y=30..37: 6px top + bevel + shadow)
    _draw_top_plane(c, 4, 30, 27, 37, rd[0], rd[2], rd[3], rd[4], rd[5], rd[0], grain=False)
    # Dark non-slip rubber tread mat on base top (x=6..19, y=31..34)
    c.fill_rect(6, 31, 19, 34, kr[1])
    for mx in range(7, 19, 2):
        c.set(mx, 32, kr[3])
        c.set(mx + 1, 33, kr[3])

    # Front Red Base Cabinet Face (x=4..27, y=38..43)
    c.fill_rect(4, 38, 27, 43, rd[2])
    c.stroke_rect(4, 38, 27, 43, rd[0])
    c.vline(5, 38, 42, rd[4])
    # Retro cream racing stripe & yellow lights on front base
    c.hline(6, 19, 40, wh[5])
    c.hline(6, 19, 41, yl[4])
    c.set(8, 40, yl[5])
    c.set(13, 40, bl[4])
    c.set(17, 40, yl[5])

    # 100-Yen Metal Coin-Box Pillar on Right of Base (x=20..26, y=32..42)
    _draw_top_plane(c, 20, 32, 26, 36, st[0], st[3], st[4], st[5], wh[6], st[1], grain=False)
    c.fill_rect(20, 37, 26, 42, yl[4])
    c.stroke_rect(20, 37, 26, 42, st[0])
    c.set(23, 38, rd[3])   # red 100-yen coin slot
    c.set(23, 39, rd[2])
    c.fill_rect(22, 40, 24, 41, st[2])  # coin return cup

    # Base rubber feet (y=44)
    c.hline(4, 27, 44, kr[0])
    c.fill_rect(5, 44, 8, 45, kr[0])
    c.fill_rect(23, 44, 26, 45, kr[0])

    # Black rubber bellows / rocker mount under panda belly (x=11..20, y=28..33)
    c.fill_rect(11, 28, 20, 33, kr[1])
    c.hline(12, 19, 29, kr[3])
    c.hline(12, 19, 31, kr[3])

    # 3. Chubby Fiberglass Showa Mechanical Panda (x=5..26, y=4..29) — Facing 3/4 Front-Left, NO Rider!
    # Plump fiberglass white torso (x=8..25, y=16..28)
    c.fill_ellipse(16.5, 22.5, 8.2, 6.0, wh[5])
    c.fill_ellipse(15.5, 22.0, 6.8, 4.8, wh[6])
    for py in range(16, 29):
        for px in range(7, 26):
            if c.get(px, py) != TRANSPARENT and py <= 28:
                if (
                    c.get(px - 1, py) == TRANSPARENT
                    or c.get(px + 1, py) == TRANSPARENT
                    or c.get(px, py - 1) == TRANSPARENT
                    or c.get(px, py + 1) == TRANSPARENT
                ):
                    c.set(px, py, kr[2])
                elif px > 21 or py > 26:
                    c.set(px, py, cw[3])

    # Iconic Black Panda Shoulder Yoke Band Wrapping Chest & Upper Back (y=18..20)
    c.fill_rect(8, 18, 19, 20, kr[1])
    c.hline(9, 17, 18, kr[2])

    # Plump Round White Fiberglass Belly Patch in Front-Left 3/4 View (x=9..16, y=21..26)
    c.fill_ellipse(12.5, 23.5, 3.6, 2.8, wh[6])
    c.vline(15, 22, 25, wh[5])
    c.hline(10, 14, 26, cw[3])

    # Empty Red Vinyl Saddle Seat on Panda's 3/4 Back (x=17..24, y=16..21) — unmistakably unmanned!
    c.fill_rect(17, 16, 24, 20, rd[3])
    c.hline(18, 23, 16, rd[5])  # top 3/4 cushion highlight
    c.hline(17, 24, 20, yl[4])  # yellow vinyl piping trim
    c.vline(24, 17, 20, rd[1])
    # Cute little round white panda tail bump at back-right (x=24..25, y=23..24)
    c.fill_rect(24, 23, 25, 24, wh[5])

    # Two Chubby Dark Panda Front Arms & Hind Paws (kuro[0..3], ZERO #000000!)
    # Far-left front paw (x=6..9, y=19..23)
    c.fill_rect(6, 19, 9, 23, kr[1])
    c.stroke_rect(6, 19, 9, 23, kr[0])
    c.set(7, 20, kr[3])
    # Near-front right paw resting on chest side (x=15..18, y=19..23)
    c.fill_rect(15, 19, 18, 23, kr[1])
    c.stroke_rect(15, 19, 18, 23, kr[0])
    c.set(16, 20, kr[3])
    # Front-left stubby hind foot (x=8..11, y=25..28)
    c.fill_rect(8, 25, 11, 28, kr[1])
    c.stroke_rect(8, 25, 11, 28, kr[0])
    c.set(9, 26, kr[3])
    # Rear-right hind leg on platform (x=17..22, y=24..28)
    c.fill_rect(17, 24, 22, 28, kr[1])
    c.stroke_rect(17, 24, 22, 28, kr[0])
    c.hline(18, 20, 25, kr[3])

    # Round Panda Ears with Crisp Dark Rim & Gloss Highlight
    c.fill_ellipse(7.0, 6.0, 2.4, 2.4, kr[0])
    c.fill_rect(6, 5, 8, 7, kr[2])
    c.set(6, 5, kr[4])
    c.fill_ellipse(18.0, 6.0, 2.4, 2.4, kr[0])
    c.fill_rect(17, 5, 19, 7, kr[2])
    c.set(17, 5, kr[4])

    # Plump Round Fiberglass Panda Head with 3/4 Crown Top (x=6..19, y=5..17)
    c.fill_ellipse(12.5, 11.2, 6.5, 5.8, wh[5])
    c.fill_ellipse(12.0, 9.8, 5.2, 4.2, wh[6])  # bright top-left fiberglass crown sheen
    for py in range(5, 18):
        for px in range(5, 20):
            col = c.get(px, py)
            if col in (wh[5], wh[6]):
                if (
                    c.get(px - 1, py) == TRANSPARENT
                    or c.get(px + 1, py) == TRANSPARENT
                    or c.get(px, py - 1) == TRANSPARENT
                    or c.get(px, py + 1) == TRANSPARENT
                ):
                    c.set(px, py, kr[2])

    # Chrome Handlebar Grips Behind Panda's Neck for Rider (x=17..23, y=12..16)
    c.vline(20, 13, 16, st[5])
    c.hline(18, 23, 12, st[6])
    c.fill_rect(17, 12, 18, 13, yl[4])  # left yellow rubber grip
    c.fill_rect(22, 12, 23, 13, yl[4])  # right yellow rubber grip

    # Cute Showa Panda Facial Features (facing 3/4 front-left)
    # Dark oval eye patches
    c.fill_rect(7, 10, 10, 13, kr[1])
    c.fill_rect(13, 10, 16, 13, kr[1])
    # Sparkly white eyes + dark pupil
    c.set(8, 11, wh[6])
    c.set(9, 11, kr[0])
    c.set(14, 11, wh[6])
    c.set(15, 11, kr[0])
    # Rosy pink fiberglass cheeks
    c.set(7, 14, pk[4])
    c.set(16, 14, pk[4])
    # Cute dark nose & cheerful open red mouth
    c.hline(11, 12, 13, kr[0])
    c.hline(11, 12, 15, rd[4])
    c.set(10, 14, kr[2])
    c.set(13, 14, kr[2])

    # Cheerful green collar & golden bell under chin (y=17..18)
    c.hline(9, 16, 17, gr[3])
    c.fill_rect(11, 17, 12, 18, yl[5])

    c.save("jp-j12-kiddy-ride-panda")


# ==============================================================================
# 6. jp-j12-retro-gacha-metal (32x48, 2x3, Class A)
# Vintage faded red-and-cream 1980s metal gachapon capsule machine standing on
# a rusted steel stand filled with pastel capsules.
# ==============================================================================
def gen_retro_gacha_metal() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    br = P["brick"]
    ak = P["aka"]
    cr = P["cream"]
    wh = P["white"]
    st = P["steel"]
    ch = P["cha"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    pv = P["pavement"]
    kr = P["kuro"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 41, 28, 46, pv[0], pv[1])

    # 2. Rusted Steel Stand Legs & Foot Frame (x=5..26, y=35..44)
    # Lower horizontal steel stabilizer footplate (x=5..26, y=42..44)
    c.fill_rect(5, 42, 26, 44, st[2])
    c.stroke_rect(5, 42, 26, 44, st[0])
    c.hline(6, 25, 42, st[4])
    # Rust spots on stabilizer bar
    c.set(9, 43, ch[3])
    c.set(18, 43, br[3])
    c.set(22, 42, ch[4])

    # Twin tubular rusted steel stand legs (left x=7..9, right x=22..24, y=35..42)
    for lx in (7, 22):
        c.fill_rect(lx, 35, lx + 2, 42, st[2])
        c.vline(lx, 35, 42, st[4])
        c.vline(lx + 2, 35, 42, st[0])
    # Middle horizontal rusted steel brace bar (y=38..39)
    c.fill_rect(9, 38, 22, 39, st[1])
    c.hline(10, 21, 38, st[3])
    c.set(8, 37, ch[3])
    c.set(23, 39, br[3])
    c.set(14, 38, ch[3])

    # 3. 1980s Metal Gachapon Main Cabinet (x=5..26, y=3..35, Class A)
    # Deep 6px 3/4 Faded-Red Metal Top Lid (x=5..26, y=3..10: 6px top + bevel + shadow)
    _draw_top_plane(c, 5, 3, 26, 10, rd[0], br[3], rd[3], ak[5], ak[6], rd[0], grain=False)
    # Sun-faded patina & central chrome screw-lock key cap on top lid (x=14..17, y=5..6)
    c.fill_rect(14, 5, 17, 6, st[5])
    c.set(15, 5, wh[6])
    c.set(16, 6, st[2])
    c.set(9, 6, ch[4])  # tiny weathered paint chip on lid

    # 4. Clear Capsule Hopper Window (x=6..25, y=11..23)
    # Faded red/steel side corner posts
    c.fill_rect(5, 11, 26, 23, br[3])
    c.vline(5, 11, 23, rd[0])
    c.vline(26, 11, 23, rd[0])
    c.fill_rect(7, 11, 24, 23, gl[1])
    c.stroke_rect(6, 11, 25, 23, st[3])

    # Tiny vintage colorful prize display card tucked inside top of window (x=8..23, y=12..14)
    c.fill_rect(8, 12, 23, 14, yl[5])
    c.fill_rect(9, 12, 13, 14, rd[3])
    c.set(10, 13, wh[6])
    c.set(12, 13, wh[6])
    c.set(16, 13, bl[3])
    c.set(18, 13, gr[3])
    c.set(21, 13, rd[4])

    # Pastel Two-Half Gachapon Capsules heaped inside hopper (y=15..22)
    capsules = [
        (8, 16, pk[4], wh[6]),
        (11, 15, tl[4], wh[5]),
        (15, 16, yl[4], wh[6]),
        (19, 15, bl[4], wh[5]),
        (22, 17, or_[4], wh[6]),
        (8, 19, yl[5], pk[4]),
        (11, 18, rd[4], wh[6]),
        (14, 19, gr[4], wh[5]),
        (17, 18, pk[5], tl[4]),
        (20, 19, tl[5], wh[6]),
        (9, 21, bl[4], wh[6]),
        (12, 21, or_[4], yl[5]),
        (16, 21, pk[4], wh[6]),
        (19, 21, yl[4], wh[5]),
        (22, 21, gr[4], wh[6]),
    ]
    for cx, cy, col_bot, col_top in capsules:
        c.fill_rect(cx, cy, cx + 1, cy + 1, col_bot)
        c.set(cx, cy, col_top)

    # Diagonal acrylic glass specular gleam over capsules
    c.line(8, 12, 13, 17, gl[6])
    c.set(9, 13, wh[6])
    c.line(20, 16, 23, 19, gl[5])

    # 5. Lower Faded Cream-and-Red Die-Cast Coin & Crank Mechanism Body (x=5..26, y=24..35)
    c.fill_rect(5, 24, 26, 35, br[3])
    c.stroke_rect(5, 24, 26, 35, rd[0])
    # Recessed cream metal front faceplate (x=7..24, y=25..34)
    c.fill_rect(7, 25, 24, 34, cr[4])
    c.hline(7, 24, 25, cr[6])
    c.vline(7, 25, 34, cr[5])
    # Subtle rust weathering flecks at bottom corners of cream plate
    c.set(7, 34, ch[3])
    c.set(24, 34, ch[3])
    c.set(23, 33, ch[4])

    # Red '100円' price plate on upper-left (x=8..12, y=26..28)
    c.fill_rect(8, 26, 12, 28, rd[3])
    c.set(9, 27, wh[6])
    c.set(11, 27, yl[5])

    # Round Chrome Coin & Rotary Turn-Crank Handle (x=15..22, y=26..31)
    c.fill_rect(16, 26, 21, 31, st[3])
    c.stroke_rect(16, 26, 21, 31, st[1])
    c.fill_rect(17, 27, 20, 30, st[5])
    c.set(19, 27, kr[0])  # vertical coin slot
    # Horizontal chrome turn-bar with 1px drop shadow
    c.hline(15, 22, 28, wh[6])
    c.hline(15, 22, 29, st[4])
    c.hline(16, 21, 30, st[1])

    # Recessed Metal Capsule Dispenser Flap Door on lower-left (x=8..14, y=30..33)
    c.fill_rect(8, 30, 14, 33, st[1])
    c.fill_rect(9, 31, 13, 33, st[3])
    c.hline(9, 13, 31, st[5])

    c.save("jp-j12-retro-gacha-metal")


# ==============================================================================
# 7. jp-j12-dagashi-arcade-10y (32x48, 2x3, Class A)
# Classic retro Japanese storefront 10-yen mechanical coin-flicking pinball game
# cabinet with bright red/yellow painted playfield.
# ==============================================================================
def gen_dagashi_arcade_10y() -> None:
    c = Canvas(32, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 41, 29, 46, pv[0], pv[1])

    # 2. Class A Upright Storefront 10-Yen Game Cabinet (新幹線ゲーム style, x=4..27, y=3..44)
    # Deep 6px 3/4 Top Cabinet Roof (x=4..27, y=3..10: 6px top + bevel + shadow)
    _draw_top_plane(c, 4, 3, 27, 10, nv[0], bl[2], bl[3], bl[4], tl[5], nv[0], grain=False)
    # Aluminum corner trim strips on top edges
    c.vline(4, 4, 9, st[4])
    c.vline(27, 4, 9, st[3])

    # Outer cabinet side rails (sky-blue painted retro wood/metal sides + silver trim, x=4..27, y=11..44)
    c.fill_rect(4, 11, 27, 44, bl[3])
    c.stroke_rect(4, 11, 27, 44, nv[0])
    c.vline(5, 11, 43, st[5])
    c.vline(26, 11, 43, st[3])

    # 3. Festive Red-and-Yellow '10円ゲーム' Top Marquee Header (x=6..25, y=11..14)
    c.fill_rect(6, 11, 25, 14, rd[3])
    c.hline(6, 25, 11, yl[5])
    c.hline(6, 25, 14, nv[0])
    # Bold white '10' + yellow '円' pixel glyphs
    c.vline(8, 12, 13, wh[6])
    c.fill_rect(10, 12, 11, 13, wh[6])
    c.hline(13, 14, 12, yl[5])
    c.hline(17, 23, 12, wh[6])
    c.hline(18, 22, 13, yl[4])

    # 4. Bright Yellow/Red Painted Coin-Flicking Playfield Under Glass (x=6..25, y=15..32)
    c.fill_rect(6, 15, 25, 32, yl[4])
    c.fill_rect(7, 16, 24, 31, yl[5])
    c.stroke_rect(6, 15, 25, 32, rd[2])

    # Winding Red-and-Blue Coin Route Track (start top-right -> S-curve -> bottom goal!)
    # Segment 1 (top right -> left): y=17..18
    c.hline(9, 22, 17, rd[3])
    c.hline(9, 22, 18, wh[6])
    # Left turn curve (x=8..10, y=18..21)
    c.vline(8, 18, 21, rd[3])
    c.vline(9, 18, 21, wh[6])
    # Segment 2 (left -> right): y=21..22
    c.hline(9, 22, 21, bl[3])
    c.hline(9, 22, 22, wh[6])
    # Right turn curve (x=22..23, y=22..25)
    c.vline(23, 22, 25, bl[3])
    c.vline(22, 22, 25, wh[6])
    # Segment 3 (right -> left): y=25..26
    c.hline(10, 22, 25, rd[3])
    c.hline(10, 22, 26, wh[6])
    # Final drop to goal pocket at bottom center (x=14..18, y=29..31)
    c.line(10, 26, 15, 29, rd[4])
    c.fill_rect(13, 29, 18, 31, rd[3])
    c.hline(14, 17, 30, wh[6])  # 'あたり' winning goal slot!

    # Dark hazard coin-trap holes along route + shiny silver pin nails + 1 copper 10-yen coin mid-play!
    for hx, hy in ((14, 18), (19, 22), (16, 26), (11, 29), (21, 29)):
        c.set(hx, hy, kr[0])
    for px, py in ((11, 16), (17, 16), (12, 20), (20, 20), (13, 24), (19, 24), (9, 28), (22, 28)):
        c.set(px, py, st[4])
    # Gleaming copper 10-yen coin poised on track!
    c.set(17, 17, or_[4])

    # Subtle glass reflection line across playfield
    c.line(8, 16, 12, 20, wh[6])

    # 5. Protruding 3/4 Metal Control Apron & Flick Lever (x=5..26, y=33..36)
    c.hline(5, 26, 33, st[5])
    c.fill_rect(5, 34, 26, 35, st[3])
    c.hline(5, 26, 36, nv[0])
    # Prize voucher ticket slot on left-center (x=9..14, y=34)
    c.hline(9, 14, 34, kr[0])
    c.hline(10, 12, 35, yl[5])  # tiny yellow prize ticket peeking out!
    # Iconic Spring-Loaded Coin Flick Lever on right (弾きレバー, x=20..24, y=34..35)
    c.fill_rect(20, 34, 22, 35, st[5])
    c.fill_rect(23, 34, 24, 35, rd[4])  # red finger trigger knob

    # 6. Lower Steel Coin Vault Door & Plinth (x=6..25, y=37..44)
    c.fill_rect(6, 37, 25, 43, bl[2])
    c.fill_rect(9, 38, 22, 42, rd[3])
    c.stroke_rect(9, 38, 22, 42, nv[0])
    c.hline(10, 21, 38, or_[4])
    c.set(19, 40, st[5])  # key cylinder lock
    c.fill_rect(4, 43, 27, 44, nv[0])

    c.save("jp-j12-dagashi-arcade-10y")


# ==============================================================================
# 8. jp-j12-stationery-rack-s (48x48, 3x3, Class A)
# Old-school neighborhood Japanese stationery shop wooden shelf stocked with
# Campus-style notebooks, colored pencil tins, erasers and origami packs.
# ==============================================================================
def gen_stationery_rack_s() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 41, 45, 46, pv[0], pv[1])

    # 2. Old-School Wooden Stationery Shelf Frame (x=4..43, y=3..44, Class A)
    c.fill_rect(4, 10, 43, 44, dw[1])
    c.stroke_rect(4, 10, 43, 44, dw[0])

    # Deep 7px Class A 3/4 Top Wooden Cabinet Plane (x=4..43, y=3..10)
    _draw_top_plane(c, 4, 3, 43, 10, dw[0], wd[3], wd[4], cd[4], cd[5], dw[0], grain=True)

    # Small neat stack of sketchbook pads on far-right top corner (x=33..41, y=2..6, keeping 80% top clear)
    c.fill_rect(33, 2, 41, 5, yl[4])
    c.fill_rect(34, 2, 40, 4, gr[3])
    c.stroke_rect(33, 2, 41, 6, dw[0])
    c.hline(34, 40, 5, wh[6])

    # Retro Navy-and-Cream Stationery Header Strip ('文具 / ノート', x=5..42, y=11..13)
    c.fill_rect(5, 11, 42, 13, nv[2])
    c.hline(5, 42, 11, bl[4])
    c.fill_rect(16, 11, 31, 12, wh[6])
    for lx in (18, 20, 23, 25, 28):
        c.set(lx, 12, nv[1])

    # Side wooden stiles (x=4..5, x=42..43) & warm recessed interior back
    c.fill_rect(4, 11, 5, 43, wd[3])
    c.vline(4, 11, 43, cd[4])
    c.fill_rect(42, 11, 43, 43, wd[2])
    c.fill_rect(6, 14, 41, 42, dw[2])

    # 3. Shelf 1 (y=14..22): Iconic Pastel Showa Campus-Style B5 Notebooks (キャンパスノート)
    notebooks = [
        (7, 12, pk[4], pk[5]),     # Classic pink Campus B5
        (14, 19, bl[4], bl[5]),    # Classic sky-blue Campus B5
        (21, 26, gr[4], gr[5]),    # Mint-green notebook
        (28, 33, yl[4], yl[5]),    # Sunny yellow notebook
        (35, 40, cr[5], wh[6]),    # Cream kanji practice notebook
    ]
    for nx1, nx2, ncol, nhi in notebooks:
        # Stacked notebook depth edge at bottom + front cover tilted toward viewer
        c.fill_rect(nx1, 15, nx2, 21, ncol)
        c.hline(nx1, nx2, 15, nhi)
        c.vline(nx1, 15, 21, nv[1])  # iconic dark cloth spine binding tape!
        # White horizontal title label strip across cover
        c.hline(nx1 + 2, nx2 - 1, 17, wh[6])
        c.hline(nx1 + 1, nx2, 21, wh[5])  # white paper page thickness at bottom

    # Shelf 1 Wooden Divider Plank (y=22..23)
    c.hline(6, 41, 22, cd[5])
    c.hline(6, 41, 23, wd[2])

    # 4. Shelf 2 (y=24..32): Colored Pencil Metal Tins (色鉛筆) & MONO-Style Eraser Cubbies (消しゴム)
    # Left: Crimson 12-color pencil tin propped open showing rainbow pencil tips (x=7..16, y=25..31)
    c.fill_rect(7, 25, 16, 31, rd[3])
    c.hline(7, 16, 25, rd[5])
    c.fill_rect(8, 26, 15, 28, cr[5])
    rainbow = [rd[4], or_[4], yl[4], gr[4], tl[4], bl[4], nv[3], pk[4]]
    for idx_p, px in enumerate(range(8, 16)):
        c.set(px, 26, rainbow[idx_p])
        c.set(px, 27, rainbow[idx_p])
    c.hline(8, 15, 30, yl[4])

    # Center: Yellow 24-color pencil tin (x=18..26, y=25..31)
    c.fill_rect(18, 25, 26, 31, yl[4])
    c.hline(18, 26, 25, yl[5])
    c.fill_rect(19, 26, 25, 28, wh[5])
    for idx_p, px in enumerate(range(19, 26)):
        c.set(px, 26, rainbow[(idx_p + 2) % len(rainbow)])
        c.set(px, 27, rainbow[(idx_p + 2) % len(rainbow)])
    c.hline(19, 25, 30, rd[3])

    # Right: Compartmented Eraser & Glue Cubby (x=28..40, y=25..31)
    c.fill_rect(28, 25, 40, 31, cw[3])
    c.stroke_rect(28, 25, 40, 31, st[3])
    c.vline(34, 25, 31, st[3])
    # Tiny blue-white-black MONO erasers in left cubby (x=29..33)
    for ey in (26, 29):
        c.set(29, ey, bl[4])
        c.set(30, ey, wh[6])
        c.set(31, ey, kr[1])
        c.set(32, ey, wh[6])
    # Yellow starch glue jars with red caps (フエキ糊 style!) in right cubby (x=35..39)
    for gx in (35, 38):
        c.fill_rect(gx, 28, gx + 1, 30, yl[4])
        c.hline(gx, gx + 1, 27, rd[4])

    # Shelf 2 Wooden Divider Plank (y=32..33)
    c.hline(6, 41, 32, cd[5])
    c.hline(6, 41, 33, wd[2])

    # 5. Shelf 3 (y=34..42): Square Rainbow Origami Packs (おりがみ)
    origami_sets = [
        (7, 13, rd[4], yl[4], tl[4]),
        (15, 21, tl[4], pk[4], yl[5]),
        (23, 29, yl[4], bl[4], rd[4]),
        (31, 37, pk[4], gr[4], wh[6]),
    ]
    for ox1, ox2, c1, c2, c3 in origami_sets:
        c.fill_rect(ox1, 35, ox2, 41, wh[6])
        # Diagonal multi-color origami paper fan graphic inside pack
        c.fill_rect(ox1 + 1, 36, ox2 - 1, 38, c1)
        c.fill_rect(ox1 + 2, 38, ox2 - 1, 40, c2)
        c.set(ox1 + 1, 40, c3)
        c.set(ox1 + 1, 35, wh[6])  # cellophane shine
    # Extra vertical rolled construction paper tubes on far right (x=39..40, y=35..41)
    c.vline(39, 35, 41, bl[4])
    c.vline(40, 35, 41, yl[5])

    # Solid Wooden Base Plinth (y=42..44)
    c.hline(5, 42, 42, cd[4])
    c.fill_rect(5, 43, 42, 44, dw[1])
    c.hline(4, 43, 44, dw[0])

    c.save("jp-j12-stationery-rack-s")


# ==============================================================================
# 9. jp-j12-beigoma-toy-basket (48x32, 3x2, Class B)
# Woven bamboo shopfront basket overflowing with retro wooden spinning tops,
# colorful menko cards, kendama and bamboo stilts leaning beside.
# ==============================================================================
def gen_beigoma_toy_basket() -> None:
    c = Canvas(48, 32)
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fl = P["foliage"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    wh = P["white"]
    cr = P["cream"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadows under round bamboo basket & stilt stand
    c.shadow_oval(18.5, 26.5, 15.0, 4.0, pv[0], pv[1])
    c.shadow_rect(32, 25, 45, 30, pv[0], pv[1])

    # 2. Large Round Woven Bamboo Shopfront Basket (x=4..32, y=7..28, Class B deep elliptical tub)
    # Woven cylindrical-tapered lower basket wall (x=5..31, y=15..28)
    for y in range(15, 29):
        t = (y - 15) / 13.0
        inset = 1 if y >= 26 else (0 if y < 23 else 1)
        if y == 28:
            inset = 3
        x_l = 5 + inset
        x_r = 31 - inset
        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r or y == 28:
                c.set(x, y, dw[0])
            else:
                # Crisscross woven bamboo splint texture with 3/4 cylindrical shading
                is_hi = x < 16
                is_sh = x > 25
                weave = (x + (y // 2) * 2) % 4
                if is_sh:
                    col = sw[1] if weave < 2 else wd[2]
                elif is_hi:
                    col = sw[4] if weave == 0 else (cd[5] if weave == 2 else sw[3])
                else:
                    col = sw[3] if weave < 2 else cd[3]
                c.set(x, y, col)

    # Deep 3/4 Elliptical Woven Basket Rim & Mouth (cx=18, cy=13, rx=14, ry=5.5 -> 11px tall ellipse!)
    c.fill_ellipse(18.0, 13.0, 14.0, 5.5, dw[0])
    c.fill_ellipse(18.0, 13.0, 13.0, 4.6, sw[4])
    c.fill_ellipse(18.0, 13.3, 11.4, 3.6, dw[2])  # recessed dark interior of basket

    # Highlight braided top-left bamboo rim
    for rx in range(7, 26):
        if c.get(rx, 8) == sw[4]:
            c.set(rx, 8, sw[5])
        if c.get(rx, 9) == sw[4]:
            c.set(rx, 9, sw[5])

    # 3. Overflowing Retro Showa Toys Piled Inside the Basket Mouth (x=7..29, y=7..16)
    # (A) Colorful Round & Rectangular Cardboard Menko Cards (めんこ, x=7..15, y=9..15)
    # Red-bordered round menko card
    c.fill_ellipse(10.0, 12.0, 2.6, 2.0, rd[3])
    c.fill_rect(9, 11, 11, 12, yl[5])
    c.set(10, 12, nv[2])
    # Blue rectangular hero menko cards
    c.fill_rect(12, 9, 15, 12, bl[3])
    c.stroke_rect(12, 9, 15, 12, wh[6])
    c.set(13, 10, rd[4])
    c.set(14, 11, yl[4])

    # (B) Wooden Spinning Tops (独楽 koma) & Cast-Iron Beigoma (ベーゴマ) in Center (x=14..23, y=10..16)
    # Concentric painted wooden koma top 1 (x=15..19, y=12..15)
    c.fill_ellipse(17.0, 13.5, 2.5, 1.8, rd[3])
    c.hline(16, 18, 13, gr[4])
    c.set(17, 13, cd[5])
    c.set(17, 12, st[6])  # steel center spindle tip!
    # Wooden koma top 2 (x=19..22, y=10..12)
    c.fill_rect(19, 10, 22, 12, cd[5])
    c.hline(19, 22, 11, rd[4])
    c.set(20, 10, st[5])
    # Dark cast-iron hexagonal beigoma tops (x=13..15, y=14..15 & x=21..23, y=14..15)
    c.fill_rect(13, 14, 14, 15, st[2])
    c.set(13, 14, wh[5])
    c.fill_rect(21, 14, 22, 15, st[3])
    c.set(22, 14, yl[5])

    # (C) Iconic Wooden Kendama (けん玉) with Glossy Red Ball on Right of Basket (x=23..29, y=8..15)
    # Wooden cross-cup ken handle
    c.line(23, 14, 27, 11, cd[5])
    c.line(24, 11, 27, 14, cd[4])
    # Glossy crimson tama ball resting at x=26..29, y=8..11
    c.fill_ellipse(27.5, 9.5, 1.8, 1.8, rd[3])
    c.set(27, 9, rd[5])
    c.set(27, 8, wh[6])  # crisp gloss highlight!

    # Handwritten '50円' price tag tied to front of bamboo basket (x=15..21, y=20..24)
    c.fill_rect(15, 20, 21, 24, cr[6])
    c.stroke_rect(15, 20, 21, 24, rd[3])
    c.set(17, 22, rd[3])
    c.set(19, 22, rd[3])

    # 4. Right Side: Wooden Rack Stand Holding Green Bamboo Stilts (竹馬 takeuma, x=33..45, y=2..28)
    # Small low wooden stand crate (x=33..44, y=19..28) with clear 4px 3/4 top surface (y=19..22)
    _draw_top_plane(c, 33, 19, 44, 23, dw[0], wd[2], wd[3], cd[4], cd[5], dw[0], grain=False)
    c.fill_rect(33, 24, 44, 28, wd[3])
    c.stroke_rect(33, 24, 44, 28, dw[0])
    c.hline(34, 43, 25, cd[4])

    # Pair of Tall Segmented Green Bamboo Stilts Leaning/Standing in Rack (poles at x=35..36 and x=40..41, y=2..27)
    for px in (35, 40):
        c.vline(px, 2, 26, fl[5])
        c.vline(px + 1, 2, 26, fl[3])
        # Red grip tape wrapped near top of bamboo poles (y=3..5)
        c.fill_rect(px, 3, px + 1, 5, rd[4])
        # Pale bamboo joint nodes every 6px
        for ny in (8, 14, 20, 25):
            c.hline(px, px + 1, ny, sw[5])

    # Protruding Horizontal Wooden Takeuma Foot-Pegs Lashed with Straw Rope (y=16..18)
    # Left stilt foot-peg (x=33..37, y=16..17)
    c.fill_rect(33, 16, 37, 17, cd[5])
    c.hline(33, 37, 17, wd[3])
    c.fill_rect(35, 16, 36, 17, sw[4])  # straw rope lashing knot
    # Right stilt foot-peg (x=39..44, y=17..18)
    c.fill_rect(39, 17, 44, 18, cd[5])
    c.hline(39, 44, 18, wd[3])
    c.fill_rect(40, 17, 41, 18, sw[4])

    # Coiled colorful vinyl jump-rope hung over right rack edge (x=42..45, y=21..26)
    c.vline(44, 21, 25, tl[4])
    c.vline(45, 22, 25, tl[5])
    c.set(43, 21, rd[4])  # red jump-rope handle

    c.save("jp-j12-beigoma-toy-basket")


# ==============================================================================
# 10. jp-j12-dagashi-noren-curt (48x32, 3x2, Class A)
# Cheerful faded crimson-and-white Japanese dagashiya doorway noren fabric curtain
# with bold white calligraphy. Open walkthrough, NO people!
# ==============================================================================
def gen_dagashi_noren_curt() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sw = P["straw"]
    st = P["steel"]
    kw = P["kawara"]
    rd = P["red"]
    ak = P["aka"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    tl = P["teal"]
    wh = P["white"]
    cr = P["cream"]
    sn = P["stone"]
    pv = P["pavement"]

    # 1. Separate Ground Contact Shadows for Left Post & Right Post/Flag (Center Walkthrough x=10..32 OPEN!)
    c.shadow_rect(2, 26, 9, 30, pv[0], pv[1])
    c.shadow_rect(33, 26, 46, 30, pv[0], pv[1])

    # 2. Class A Storefront Doorway Timber Frame & Deep 3/4 Corrugated Eave Roof (x=2..38, y=2..29)
    # Left & Right Weathered Cedar Doorway Posts (x=3..6 and x=34..37, y=9..29) — x=7..33 is open walkthrough!
    for px in (3, 34):
        c.fill_rect(px, 9, px + 3, 27, wd[3])
        c.vline(px, 9, 27, dw[0])
        c.vline(px + 1, 9, 27, cd[4])
        c.vline(px + 3, 9, 27, dw[0])
        # Stone plinth foot block (y=27..29)
        c.fill_rect(px, 27, px + 3, 29, sn[3])
        c.stroke_rect(px, 27, px + 3, 29, sn[0])
        c.hline(px + 1, px + 2, 27, sn[5])

    # Overhead cedar lintel beam spanning doorway (x=3..37, y=9..10)
    c.fill_rect(3, 9, 37, 10, dw[1])
    c.hline(4, 36, 9, wd[3])

    # Deep 6px Class A 3/4 Storefront Tin/Kawara Eave Roof (x=2..38, y=2..8)
    for y in range(2, 7):
        for x in range(2, 39):
            if x in (2, 38) or y == 2:
                c.set(x, y, kw[0])
            else:
                # Corrugated Showa tile/tin vertical rib rhythm across 3/4 roof slope
                rib = (x - 3) % 4
                if rib == 0:
                    col = kw[5] if x < 28 else kw[4]
                elif rib == 1:
                    col = kw[4] if x < 28 else kw[3]
                elif rib == 2:
                    col = kw[2]
                else:
                    col = kw[3]
                c.set(x, y, col)
    # Front eave highlight drip edge (y=7) & deep eave overhang shadow (y=8)
    c.hline(3, 37, 7, kw[6])
    c.set(2, 7, kw[0])
    c.set(38, 7, kw[0])
    c.hline(3, 37, 8, kw[0])

    # 3. Cheerful Faded Crimson-and-White 3-Panel Dagashiya Noren Curtain (x=7..33, y=10..21)
    # Note: Bottom of noren ends at y=21, leaving y=22..31 completely clear open doorway walkthrough!
    # Bamboo hanging rod & cord loops (x=7..33, y=10)
    c.hline(7, 33, 10, sw[4])
    for lx in (9, 13, 18, 22, 27, 31):
        c.set(lx, 10, rd[2])

    panels = [
        (7, 14, "da"),   # Panel 1: だ
        (16, 24, "ga"),  # Panel 2: が
        (26, 33, "shi"), # Panel 3: し
    ]
    for px1, px2, kana in panels:
        # Sun-faded warm Showa crimson cotton panel (y=11..21)
        for y in range(11, 22):
            for x in range(px1, px2 + 1):
                if x == px1 or x == px2 or y == 21:
                    c.set(x, y, rd[1])
                elif y == 19:
                    # Crisp white bottom wave stripe accent
                    c.set(x, y, cr[5] if x > px2 - 2 else wh[6])
                elif y == 20:
                    c.set(x, y, ak[4] if x < px1 + 3 else rd[2])
                else:
                    # Soft vertical fabric drape shading
                    if x == px1 + 1:
                        c.set(x, y, ak[5])
                    elif x >= px2 - 1:
                        c.set(x, y, rd[2])
                    else:
                        c.set(x, y, rd[3] if (x + y) % 5 != 0 else ak[4])
        c.hline(px1 + 1, px2 - 1, 11, rd[1])  # lintel shadow across top of cloth

        # Bold White Calligraphy Hiragana ('だ' · 'が' · 'し') Centered on Each Panel (y=12..17)
        if kana == "da":
            # 'だ' (x=8..13, y=12..17)
            c.hline(8, 11, 13, wh[6])
            c.vline(9, 12, 17, wh[6])
            c.hline(11, 12, 15, wh[6])
            c.hline(11, 13, 17, wh[6])
            c.set(12, 12, cr[6])  # dakuten
            c.set(13, 12, cr[6])
        elif kana == "ga":
            # 'が' (x=17..23, y=12..17)
            c.hline(17, 20, 14, wh[6])
            c.vline(20, 14, 17, wh[6])
            c.set(19, 17, wh[6])
            c.vline(18, 12, 17, wh[6])
            c.vline(22, 14, 16, cr[6])
            c.set(22, 12, wh[6])  # dakuten
            c.set(23, 12, wh[6])
        elif kana == "shi":
            # 'し' (x=28..32, y=12..17)
            c.vline(28, 12, 16, wh[6])
            c.vline(29, 12, 17, wh[6])
            c.hline(29, 31, 17, wh[6])
            c.set(32, 16, wh[6])
            c.set(32, 15, cr[6])

    # 4. Right Side: Cheerful Dagashi Candy Shopfront Mini-Nobori Flag (お菓子旗, x=39..46, y=4..29)
    # Weighted 3/4 concrete/red-plastic flag stand block (x=38..43, y=25..29)
    _draw_top_plane(c, 38, 25, 43, 28, rd[0], rd[2], rd[3], rd[4], rd[5], rd[0], grain=False)
    c.fill_rect(38, 28, 43, 29, rd[2])
    c.stroke_rect(38, 28, 43, 29, rd[0])

    # White coated steel flagpole & top horizontal arm (x=39, y=4..25; arm x=39..46, y=4)
    c.vline(39, 4, 25, wh[6])
    c.hline(39, 46, 4, wh[6])
    c.set(39, 3, yl[5])  # golden finial ball

    # Fluttering Colorful Candy Banner Cloth (x=40..46, y=5..22)
    c.fill_rect(40, 5, 46, 22, yl[5])
    # Festive red & sky-blue horizontal stripes + bold candy icon on flag
    c.fill_rect(40, 5, 46, 7, rd[4])
    c.fill_rect(40, 20, 46, 22, bl[4])
    # Wrapped candy icon in middle of yellow banner (y=10..17)
    c.hline(42, 44, 10, rd[3])
    c.fill_rect(41, 12, 45, 15, rd[4])
    c.set(42, 13, wh[6])
    c.set(44, 14, yl[5])
    c.hline(42, 44, 17, bl[4])
    # Fluttering cloth right-edge indent for lively wind motion
    c.set(46, 11, TRANSPARENT)
    c.set(46, 12, TRANSPARENT)
    c.vline(45, 11, 12, yl[3])
    # White cloth pole loops
    for ly in (6, 10, 15, 20):
        c.set(40, ly, wh[6])

    c.save("jp-j12-dagashi-noren-curt")


ITEMS = [
    ("jp-j12-dagashi-jar-shelf", 4, 3, "A"),
    ("jp-j12-dagashi-kuji-board", 3, 3, "A"),
    ("jp-j12-dagashi-ice-chest", 3, 2, "B"),
    ("jp-j12-dagashi-counter-wd", 4, 2, "B"),
    ("jp-j12-kiddy-ride-panda", 2, 3, "A"),
    ("jp-j12-retro-gacha-metal", 2, 3, "A"),
    ("jp-j12-dagashi-arcade-10y", 2, 3, "A"),
    ("jp-j12-stationery-rack-s", 3, 3, "A"),
    ("jp-j12-beigoma-toy-basket", 3, 2, "B"),
    ("jp-j12-dagashi-noren-curt", 3, 2, "A"),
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
        "J12 Showa Dagashiya, Stationery & Penny Arcade - Batch j12_b02 (4x QA + 1x | fable-city.json)",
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
    gen_dagashi_jar_shelf()
    gen_dagashi_kuji_board()
    gen_dagashi_ice_chest()
    gen_dagashi_counter_wd()
    gen_kiddy_ride_panda()
    gen_retro_gacha_metal()
    gen_dagashi_arcade_10y()
    gen_stationery_rack_s()
    gen_beigoma_toy_basket()
    gen_dagashi_noren_curt()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
