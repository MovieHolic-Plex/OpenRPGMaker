#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Japanese Akihabara, Otaku, Retro Game Shop, Gacha & Maid Cafe — Batch j10_b01
(레트로 게임샵·소프트 진열·카드샵 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned counters, demo kiosks, showcases & duel tables!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, vertical sides)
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
    Strict vertical left/right edges (no trapezoid, no isometric side face).
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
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


def _draw_famicom_cart(c: Canvas, x: int, y: int, shell_lt: RGBA, shell_dk: RGBA, label_col: RGBA) -> None:
    """Draws a crisp 4x3 upright or 5x2 horizontal Famicom cartridge."""
    c.fill_rect(x, y, x + 3, y + 2, shell_lt)
    c.vline(x + 3, y, y + 2, shell_dk)
    c.hline(x + 1, x + 2, y + 1, label_col)
    c.set(x + 1, y + 1, P["white"][6])


def _draw_pop_tag(c: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draws a classic Akihabara yellow-and-red price/POP tag."""
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    c.fill_rect(x, y, x + w - 1, y + 2, yl[4])
    c.hline(x, x + w - 1, y, rd[3])
    if w >= 4:
        c.set(x + 1, y + 1, rd[2])
        c.set(x + w - 2, y + 1, wh[6])


# ==============================================================================
# 1. jp-j10-retro-game-shelf (48x48, 3x3, Class A) — 레트로 게임팩 진열장
# ==============================================================================
def gen_retro_game_shelf() -> None:
    """
    Akihabara retro game shop yellow-and-wood shelving packed with colorful
    Famicom/Super Famicom cartridges and boxed RPGs.
    """
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    tl = P["teal"]
    pk = P["pink"]
    wh = P["white"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow (strictly at ground footprint so vertical sides stay pure)
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Top Plane (x=3..44, y=2..9, 8px total) ---
    _draw_top_plane(c, 3, 2, 44, 9, wd[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Outer wooden bookcase body (x=3..44, y=10..45) — strict vertical sides!
    c.fill_rect(3, 10, 44, 45, wd[0])
    # Left & right vertical wooden stiles (x=4..5 and x=42..43)
    c.fill_rect(4, 10, 5, 44, cd[4])
    c.vline(4, 10, 44, cd[5])
    c.fill_rect(42, 10, 43, 44, cd[2])
    c.vline(42, 10, 44, cd[3])

    # --- 2. Bright Yellow Akiba Retro Shop Header Fascia (x=5..42, y=10..14) ---
    c.fill_rect(5, 10, 42, 14, yl[4])
    c.hline(5, 42, 10, yl[5])
    c.hline(5, 42, 14, or_[2])
    # Red retro cartridge icon badge on left (x=7..12, y=11..13)
    c.fill_rect(7, 11, 12, 13, rd[3])
    c.hline(8, 11, 12, wh[6])
    c.set(9, 12, yl[4])
    # Bold pixel lettering blocks ("RETRO GAME" / "名作ソフト") in crimson & navy
    for bx in (15, 17, 19, 22, 24, 27, 29, 31):
        c.vline(bx, 11, 13, nv[1])
    c.hline(15, 20, 11, rd[2])
    c.hline(27, 32, 12, rd[2])
    # Mini pixel star & slime accent on right of yellow header (x=35..40)
    c.fill_rect(36, 11, 39, 13, bl[3])
    c.set(37, 11, tl[5])
    c.set(37, 12, wh[6])
    c.set(39, 12, wh[6])

    # --- 3. Three Deep Recessed Wooden Shelves (y=15..23, y=25..33, y=35..42) ---
    shelf_bays = [(15, 22), (25, 32), (35, 42)]
    for sy1, sy2 in shelf_bays:
        # Dark recessed back panel
        c.fill_rect(6, sy1, 41, sy2, dw[1])
        c.hline(6, 41, sy1, dw[0])
        # Wooden shelf plank below bay (sy2+1 .. sy2+2)
        c.hline(5, 42, sy2 + 1, yl[4])  # yellow Akiba price-rail trim!
        c.hline(5, 42, sy2 + 2, cd[2])

    # --- Shelf 1 (y=15..22): Colorful Famicom Cartridges (Stacks & Face-Out Boxed RPGs) ---
    # Left: 3 horizontal stacks of colorful Famicom carts (3 carts high each)
    cart_stacks = [
        (7, [rd[3], yl[4], bl[3]]),
        (13, [gn[3], pk[3], or_[3]]),
        (19, [wh[5], tl[3], rd[4]]),
    ]
    for sx, cols in cart_stacks:
        for idx_c, col in enumerate(cols):
            cy = 21 - idx_c * 2
            c.fill_rect(sx, cy, sx + 4, cy + 1, col)
            c.set(sx + 1, cy, wh[6])  # tiny label glint
            c.set(sx + 2, cy, yl[5] if col != yl[4] else rd[3])
            c.set(sx + 4, cy + 1, dw[2])

    # Center-Right of Shelf 1: Face-out Legendary Boxed JRPGs!
    # Box 1: Dragon/Sword Blue RPG Box (x=25..31, y=16..22)
    c.fill_rect(25, 16, 31, 22, bl[2])
    c.stroke_rect(25, 16, 31, 22, bl[4])
    c.hline(26, 30, 17, yl[4])  # gold title logo
    c.vline(28, 18, 21, wh[6])  # hero sword blade
    c.hline(27, 29, 19, rd[4])  # sword hilt / crest
    # Box 2: Crimson Crystal RPG Box (x=33..39, y=16..22)
    c.fill_rect(33, 16, 39, 22, rd[2])
    c.stroke_rect(33, 16, 39, 22, or_[4])
    c.hline(34, 38, 17, wh[6])
    c.fill_rect(35, 19, 37, 21, tl[4])  # glowing crystal artwork
    c.set(36, 19, wh[6])

    # --- Shelf 2 (y=25..32): Super Famicom Grey Carts & Vertical Spine Rows ---
    # Tightly packed SFC boxed spine row (x=7..24, y=26..32)
    spine_cols = [
        (wh[5], rd[3]),
        (sl[5], bl[3]),
        (yl[4], rd[2]),
        (wh[6], gn[3]),
        (sl[4], or_[3]),
        (nv[3], yl[4]),
        (wh[5], pk[3]),
        (sl[5], tl[3]),
        (rd[3], yl[5]),
    ]
    for i, (base_c, band_c) in enumerate(spine_cols):
        sx = 7 + i * 2
        c.vline(sx, 26, 32, base_c)
        c.vline(sx + 1, 26, 32, sl[3] if i % 2 == 0 else dw[2])
        c.set(sx, 27, band_c)
        c.set(sx, 28, band_c)
        c.set(sx, 31, wh[6])

    # Loose grey Super Famicom cartridges in display trays (x=26..40, y=27..32)
    for gx, lbl in ((26, rd[3]), (31, bl[4]), (36, gn[3])):
        c.fill_rect(gx, 27, gx + 3, 32, sl[5])
        c.vline(gx + 3, 27, 32, sl[3])
        c.hline(gx, gx + 2, 27, sl[6])
        c.fill_rect(gx + 1, 29, gx + 2, 30, lbl)
        c.set(gx + 1, 29, yl[4])

    # --- Shelf 3 (y=35..42): Big Collector RPG Boxes & Yellow Disk Cases ---
    # Yellow Famicom Disk System stack (x=7..12, y=36..42)
    for dy, dc in ((36, yl[5]), (38, yl[4]), (40, or_[4])):
        c.fill_rect(7, dy, 12, dy + 1, dc)
        c.set(8, dy, rd[3])
        c.set(10, dy, wh[6])
    # Big Collector RPG Box (x=14..22, y=36..42)
    c.fill_rect(14, 36, 22, 42, nv[1])
    c.stroke_rect(14, 36, 22, 42, yl[4])
    c.hline(16, 20, 38, yl[5])
    c.fill_rect(17, 39, 19, 41, rd[4])
    c.set(18, 39, wh[6])
    # Neat row of colorful retro game boxes (x=24..40, y=36..42)
    bottom_spines = [tl[3], rd[3], yl[4], bl[3], pk[3], gn[3], or_[3], wh[5]]
    for i, sc in enumerate(bottom_spines):
        sx = 24 + i * 2
        c.vline(sx, 36, 42, sc)
        c.vline(sx + 1, 36, 42, dw[2])
        c.set(sx, 37, wh[6])
        c.set(sx, 40, yl[5] if sc != yl[4] else rd[3])

    # --- Hanging Akihabara Yellow/Red Handwritten POP Price Cards on Shelf Rails! ---
    _draw_pop_tag(c, 11, 23, 5)
    _draw_pop_tag(c, 32, 23, 6)
    _draw_pop_tag(c, 20, 33, 6)

    # Bottom wooden base kickplate (y=43..45)
    c.fill_rect(4, 43, 43, 44, dw[2])
    c.hline(3, 44, 45, wd[0])

    c.save("jp-j10-retro-game-shelf")


# ==============================================================================
# 2. jp-j10-console-glass-case (48x32, 3x2, Class B) — 희귀 게임기 유리 진열장
# ==============================================================================
def gen_console_glass_case() -> None:
    """
    Illuminated Akiba glass display cabinet showcasing vintage white-red and grey
    retro game consoles, handhelds and controllers with price tags.
    """
    c = Canvas(48, 32)
    sl = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    gn = P["green"]
    tl = P["teal"]
    or_ = P["orange"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 46, 30, pv[0], pv[1])

    # --- 1. Illuminated 3/4 Glass & Aluminum Top Plane (x=2..45, y=3..9, 7px deep) ---
    # Aluminum perimeter + cool glowing glass interior top
    c.fill_rect(2, 3, 45, 7, sl[2])
    c.hline(3, 44, 3, sl[5])
    c.fill_rect(4, 4, 43, 7, gl[4])
    c.fill_rect(5, 4, 38, 6, gl[5])
    # Diagonal top-glass specular reflection streaks
    for dx in (8, 12, 26, 30):
        c.line(dx, 7, dx + 3, 4, gl[6])
    c.line(10, 7, 13, 4, wh[6])
    # Front aluminum bezel highlight (y=8) + 1px overhang shadow (y=9)
    c.hline(2, 45, 8, sl[6])
    c.set(2, 8, sl[2])
    c.set(45, 8, sl[2])
    c.hline(2, 45, 9, gl[1])

    # --- 2. Illuminated Glass Front Showcase Window (x=2..45, y=10..24) ---
    c.fill_rect(2, 10, 45, 24, sl[1])
    # Vertical aluminum corner mullions (x=2..3 and x=44..45)
    c.vline(3, 10, 24, sl[5])
    c.vline(44, 10, 24, sl[4])
    # Warm-cool backlit showcase interior background (x=4..43, y=10..24)
    c.fill_rect(4, 10, 43, 24, gl[2])
    c.hline(4, 43, 10, cw[5])  # top LED strip tube!
    c.hline(4, 43, 11, gl[5])
    # Center glass shelf divider at y=17
    c.hline(4, 43, 17, gl[6])
    c.hline(4, 43, 18, gl[3])

    # --- Upper Tier (y=12..16): Famicom, Handhelds & Super Famicom ---
    # (A) Vintage White- & Crimson-Red Famicom Console (x=6..15, y=12..16)
    c.fill_rect(7, 12, 14, 16, wh[6])
    c.fill_rect(7, 12, 14, 13, wh[5])
    c.hline(9, 12, 13, rd[3])  # crimson cartridge slot door
    c.vline(10, 14, 15, rd[3])  # eject lever
    # Docked red-gold controllers on left & right sides of Famicom
    c.vline(6, 13, 15, rd[3])
    c.set(6, 14, yl[4])
    c.vline(15, 13, 15, rd[3])
    c.set(15, 14, yl[4])
    # Tiny price card
    c.fill_rect(16, 15, 18, 16, yl[4])
    c.set(17, 15, rd[3])

    # (B) Vintage Handhelds on Stands (x=20..29, y=12..16)
    # Classic Grey-Cream Brick Handheld (DMG Game Boy, x=20..23, y=12..16)
    c.fill_rect(20, 12, 23, 16, wh[4])
    c.fill_rect(21, 13, 22, 14, gn[3])  # olive dot-matrix screen
    c.set(21, 15, kr[2])  # D-pad
    c.set(22, 15, pk[2])  # A/B buttons
    # Teal Color Handheld (x=25..28, y=12..16)
    c.fill_rect(25, 12, 28, 16, tl[4])
    c.fill_rect(26, 13, 27, 14, cw[4])
    c.set(26, 15, kr[1])
    c.set(27, 15, rd[3])

    # (C) Grey Super Famicom Console + 4-Color Controller (x=31..41, y=12..16)
    c.fill_rect(31, 12, 38, 16, cw[3])
    c.fill_rect(32, 12, 37, 13, sl[4])
    c.hline(33, 36, 13, kr[2])  # cartridge slot
    c.set(33, 15, sl[3])
    c.set(36, 15, sl[3])
    # Tiny SFC controller + yellow price tag (x=39..42, y=14..16)
    c.fill_rect(39, 14, 41, 15, cw[4])
    c.set(41, 14, rd[3])
    c.set(40, 15, bl[3])
    c.fill_rect(39, 16, 42, 16, yl[5])

    # --- Lower Tier (y=19..24): Dark 16-bit Console, Indigo Cube, Controllers & Price Tags ---
    c.fill_rect(4, 23, 43, 24, nv[1])  # dark velvet lower deck liner
    # (D) Sleek Black/Gold 16-Bit Console (Mega Drive style, x=6..14, y=19..23)
    c.fill_rect(6, 19, 14, 23, kr[1])
    c.fill_rect(8, 20, 12, 22, kr[2])
    c.set(10, 20, yl[4])  # gold "16-BIT" badge!
    c.set(7, 22, rd[4])  # power LED
    c.fill_rect(15, 22, 18, 23, yl[4])
    c.set(16, 22, rd[3])

    # (E) Spice-Orange & Indigo Retro Compact Consoles (x=20..31, y=19..23)
    c.fill_rect(20, 19, 24, 23, or_[3])
    c.hline(20, 24, 19, or_[4])
    c.fill_rect(21, 20, 23, 21, cw[4])  # top disc lid
    c.fill_rect(26, 19, 30, 23, bl[2])
    c.hline(26, 30, 19, bl[4])
    c.set(28, 21, wh[5])

    # (F) Neat Trio of Collectible Controllers & "RARE" Red/Yellow Price Card (x=32..42, y=20..23)
    c.fill_rect(32, 20, 35, 22, yl[4])  # yellow controller
    c.set(33, 21, kr[1])
    c.set(34, 21, rd[3])
    c.fill_rect(36, 20, 39, 22, rd[3])  # red controller
    c.set(37, 21, wh[6])
    c.fill_rect(40, 21, 42, 23, wh[6])  # price card
    c.hline(40, 42, 21, rd[3])

    # Subtle front glass reflection diagonals & central sliding-glass seam (x=24)
    c.vline(24, 10, 24, gl[4])
    c.line(7, 22, 11, 18, gl[6])
    c.line(28, 16, 31, 13, gl[6])

    # --- 3. Lower Dark-Navy & Steel Cabinet Plinth Base (x=2..45, y=25..29) ---
    c.fill_rect(2, 25, 45, 29, nv[0])
    c.fill_rect(3, 25, 44, 28, nv[1])
    c.hline(3, 44, 25, sl[4])
    # Yellow Akiba shop stripe & sliding-door chrome lock
    c.hline(4, 43, 27, yl[4])
    c.fill_rect(23, 25, 25, 26, sl[6])

    c.save("jp-j10-console-glass-case")


# ==============================================================================
# 3. jp-j10-game-demo-kiosk (48x48, 3x3, Class A) — 매장 게임 시연대 키오스크
# ==============================================================================
def gen_game_demo_kiosk() -> None:
    """
    Bright retail arcade-style game demo kiosk with glowing screen showing a
    pixel RPG battle and two wired controllers. Strictly NO people!
    """
    c = Canvas(48, 48)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(6, 43, 43, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Kiosk Top Canopy (x=7..40, y=2..8, 7px total) ---
    _draw_top_plane(c, 7, 2, 40, 8, rd[0], rd[2], rd[3], rd[4], rd[5], rd[1])

    # --- 2. Illuminated Marquee Header & Stereo Speakers (x=7..40, y=9..13) ---
    c.fill_rect(7, 9, 40, 13, kr[0])
    # Left & right stereo speaker grilles (x=8..11 and x=36..39)
    for sx in (8, 36):
        c.fill_rect(sx, 9, sx + 3, 12, sl[2])
        for gx in (sx + 1, sx + 2):
            for gy in (10, 11):
                c.set(gx, gy, kr[0])
    # Glowing center "DEMO PLAY" marquee lightbox (x=13..34, y=9..12)
    c.fill_rect(13, 9, 34, 12, yl[4])
    c.hline(14, 33, 9, yl[5])
    # Pixel gamepad icon + bold red/blue "PLAY!" pixels
    c.fill_rect(15, 10, 18, 11, wh[6])
    c.set(16, 10, rd[3])
    c.set(17, 11, bl[3])
    for px in (21, 23, 25, 28, 30, 32):
        c.vline(px, 10, 11, rd[2] if px < 27 else bl[2])
    c.set(22, 10, rd[2])
    c.set(29, 10, bl[2])

    # --- 3. Upper Kiosk Frame & Glowing Pixel RPG Battle Monitor (x=8..39, y=14..27) ---
    c.fill_rect(8, 14, 39, 27, kr[0])
    # Crisp white-and-red vertical retail kiosk side pillars (x=8..10, x=37..39)
    c.fill_rect(8, 14, 10, 27, wh[5])
    c.vline(8, 14, 27, rd[3])
    c.vline(9, 14, 27, wh[6])
    c.fill_rect(37, 14, 39, 27, wh[4])
    c.vline(39, 14, 27, rd[2])

    # Dark monitor bezel (x=11..36, y=14..27)
    c.fill_rect(11, 14, 36, 27, kr[1])
    # Glowing 16-bit Pixel RPG Battle Screen (x=12..35, y=15..26)!
    # Battle sky + distant mountains + green grass field
    c.fill_rect(12, 15, 35, 19, bl[2])
    c.hline(12, 35, 18, bl[3])
    c.hline(12, 35, 19, tl[4])
    c.fill_rect(12, 20, 35, 22, gn[3])
    c.hline(12, 35, 20, gn[4])
    # Left Enemy Monster on Screen: Cute Blue-Teal Slime + Crimson Mini-Dragonwing Boss! (x=14..21, y=16..21)
    c.fill_rect(15, 18, 20, 21, tl[4])
    c.hline(16, 19, 17, tl[5])
    c.set(17, 16, wh[6])  # slime tip
    c.set(16, 19, wh[6])  # left eye
    c.set(19, 19, wh[6])  # right eye
    c.set(16, 20, kr[0])
    c.set(19, 20, kr[0])
    c.hline(17, 18, 20, rd[3])  # happy slime smile!
    # Slash spark effect in center of screen (x=23..25, y=17..20)
    c.line(23, 20, 25, 17, yl[5])
    c.set(24, 18, wh[6])
    # Right Hero Party Sprite on Screen: Tiny Pixel Hero Holding Golden Sword (x=28..33, y=17..21)
    c.vline(27, 17, 19, yl[5])  # raised golden sword
    c.set(27, 16, wh[6])
    c.fill_rect(29, 17, 31, 18, or_[4])  # hero hair/helm
    c.fill_rect(29, 19, 31, 20, bl[4])  # blue tunic
    c.set(32, 19, rd[3])  # fluttering red cape!
    c.set(29, 21, wh[5])
    c.set(31, 21, wh[5])
    # Classic JRPG White-Bordered Blue Battle Command / HP Window at Screen Bottom (x=13..34, y=23..26)
    c.fill_rect(13, 23, 34, 26, nv[1])
    c.stroke_rect(13, 23, 34, 26, wh[6])
    c.hline(15, 19, 24, yl[4])  # command cursor + text
    c.hline(22, 27, 24, gn[4])  # green HP bar!
    c.hline(29, 32, 24, tl[4])  # MP bar!

    # --- 4. Projecting 3/4 Controller Deck Tray with Two Wired Gamepads (x=6..41, y=28..34) ---
    _draw_top_plane(c, 6, 28, 41, 33, sl[1], cw[3], cw[4], wh[5], wh[6], sl[2])
    c.hline(6, 41, 34, rd[3])  # red accent bumper trim under controller tray!

    # P1 Wired Controller resting on left cradle (x=10..19, y=29..31)
    c.fill_rect(10, 29, 19, 31, kr[2])
    c.fill_rect(11, 29, 18, 30, wh[6])
    c.set(12, 30, kr[1])  # D-pad
    c.set(16, 29, bl[4])  # X/Y
    c.set(17, 30, rd[4])  # A/B
    c.set(15, 30, yl[4])

    # P2 Wired Controller resting on right cradle (x=28..37, y=29..31)
    c.fill_rect(28, 29, 37, 31, kr[2])
    c.fill_rect(29, 29, 36, 30, wh[6])
    c.set(30, 30, kr[1])  # D-pad
    c.set(34, 29, gn[4])
    c.set(35, 30, rd[4])
    c.set(33, 30, yl[4])

    # Coiled dark controller cords looping from tray into console bay
    c.vline(15, 32, 36, kr[1])
    c.set(16, 36, kr[1])
    c.vline(32, 32, 36, kr[1])
    c.set(31, 36, kr[1])

    # --- 5. Lower Retail Kiosk Pedestal & Clear Console Lockbox (x=8..39, y=35..45) ---
    c.fill_rect(8, 35, 39, 44, rd[0])
    c.fill_rect(9, 35, 38, 43, wh[5])
    # Red vertical racing stripes on left & right pedestal flanks
    c.fill_rect(9, 35, 12, 43, rd[3])
    c.vline(10, 35, 43, rd[4])
    c.fill_rect(35, 35, 38, 43, rd[2])
    # Clear acrylic console display window in center (x=15..32, y=36..41)
    c.fill_rect(15, 36, 32, 41, gl[1])
    c.stroke_rect(15, 36, 32, 41, sl[4])
    # Demo console hardware sitting inside lockbox (x=18..29, y=38..40)
    c.fill_rect(18, 38, 29, 40, cw[4])
    c.hline(20, 27, 38, rd[3])
    c.set(19, 39, gn[4])  # glowing green power LED!
    c.line(16, 40, 19, 37, gl[5])  # acrylic reflection
    # Heavy steel kiosk baseplate & leveling feet (x=7..40, y=43..45)
    c.fill_rect(7, 43, 40, 44, kr[2])
    c.hline(8, 39, 43, sl[4])
    c.fill_rect(8, 45, 12, 45, kr[0])
    c.fill_rect(35, 45, 39, 45, kr[0])

    c.save("jp-j10-game-demo-kiosk")


# ==============================================================================
# 4. jp-j10-bargain-bin-games (48x32, 3x2, Class B) — 500엔 중고 게임 덤핑 박스
# ==============================================================================
def gen_bargain_bin_games() -> None:
    """
    Red-and-yellow Akiba sidewalk discount wagon overflowing with bargain used
    game cases and a bold yellow sale price POP sign.
    """
    c = Canvas(48, 32)
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    tl = P["teal"]
    pk = P["pink"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow underneath wheeled cart
    c.shadow_rect(4, 27, 45, 30, pv[0], pv[1])

    # --- 1. Bold Yellow Akiba "¥500 SALE" POP Sign on Chrome T-Pole (x=15..32, y=1..10) ---
    # Chrome upright pole at back center (x=23..24, y=8..11)
    c.vline(23, 8, 11, sl[5])
    c.vline(24, 8, 11, sl[2])
    # Thin Class B POP signboard (x=15..32, y=1..8) with jagged/starburst yellow-red rim
    c.fill_rect(15, 1, 32, 8, rd[2])
    c.fill_rect(16, 2, 31, 7, yl[5])
    c.hline(16, 31, 7, yl[4])
    # Jagged corner starburst ticks
    for sx in (14, 33):
        c.set(sx, 3, yl[4])
        c.set(sx, 6, rd[3])
    # Bold crisp 5px-tall pixel "500!" in crimson red (x=18..30, y=2..6)!
    # '5' (x=18..20, y=2..6)
    c.hline(18, 20, 2, rd[2])
    c.set(18, 3, rd[2])
    c.hline(18, 20, 4, rd[2])
    c.set(20, 5, rd[2])
    c.hline(18, 20, 6, rd[2])
    # '0' (x=22..24, y=2..6)
    c.stroke_rect(22, 2, 24, 6, rd[2])
    # '0' (x=26..28, y=2..6)
    c.stroke_rect(26, 2, 28, 6, rd[2])
    # '!' exclamation mark at x=30
    c.vline(30, 2, 4, bl[2])
    c.set(30, 6, bl[2])

    # --- 2. Deep 3/4 Open Wagon Bin Rim & Overflowing Bargain Games (x=3..44, y=10..18) ---
    # Back & side red bin rim (x=3..44, y=10..18) — strict vertical left/right walls!
    c.fill_rect(3, 10, 44, 18, rd[0])
    c.hline(4, 43, 10, rd[4])  # back steel rim highlight
    c.vline(4, 10, 17, rd[4])  # left inner rim
    c.vline(43, 10, 17, rd[2])  # right inner rim
    c.fill_rect(5, 11, 42, 17, nv[0])  # deep bin interior cavity

    # Overflowing jumble of bargain used game cases, Famicom carts & DS/PS cases (x=5..42, y=9..17)!
    game_pile = [
        # (x1, y1, x2, y2, body_col, trim_col, tag_col)
        (5, 11, 9, 15, bl[3], wh[6], yl[4]),     # PS2/PS4 blue case
        (9, 9, 13, 13, yl[4], rd[3], wh[6]),     # yellow Famicom cart poking up!
        (13, 11, 17, 15, gn[3], wh[5], yl[5]),   # green Xbox/retro case
        (17, 10, 21, 14, rd[3], yl[5], wh[6]),   # red Famicom RPG cart
        (21, 11, 25, 15, wh[5], bl[3], yl[4]),   # white PC-Engine/SFC case
        (25, 9, 29, 13, tl[4], wh[6], yl[4]),    # cyan handheld cart box
        (29, 11, 33, 15, pk[3], wh[6], yl[5]),   # pink anime visual-novel case
        (33, 10, 37, 14, or_[3], yl[5], wh[6]),  # orange action cart
        (37, 11, 41, 15, nv[3], tl[4], yl[4]),   # navy JRPG jewel case
        # Foreground overlapping row inside front lip (y=13..17)
        (6, 14, 11, 17, wh[6], rd[3], yl[4]),
        (12, 13, 16, 17, tl[3], yl[5], wh[6]),
        (17, 14, 22, 17, bl[4], wh[6], yl[5]),
        (23, 13, 28, 17, yl[4], gn[3], wh[6]),
        (29, 14, 34, 17, rd[4], wh[6], yl[4]),
        (35, 13, 41, 17, sl[5], bl[3], yl[5]),
    ]
    for x1, y1, x2, y2, bcol, tcol, pcol in game_pile:
        c.fill_rect(x1, y1, x2, y2, bcol)
        c.hline(x1, x2, y1, wh[6] if bcol == wh[5] else tcol)
        c.vline(x2, y1, y2, kr[1])
        c.set(x1 + 1, y1 + 1, pcol)  # tiny bargain price sticker!

    # Front top steel lip of wagon bin (y=17..18)
    c.hline(3, 44, 17, yl[5])
    c.set(3, 17, rd[0])
    c.set(44, 17, rd[0])
    c.hline(3, 44, 18, or_[2])

    # --- 3. Front Red-and-Yellow Wagon Apron Panel (x=3..44, y=19..24) ---
    c.fill_rect(3, 19, 44, 24, rd[0])
    c.fill_rect(4, 19, 43, 23, rd[3])
    c.hline(4, 43, 19, rd[4])
    # Bold yellow-and-black diagonal sale stripes on left & right ends
    for dx in (5, 7, 39, 41):
        c.vline(dx, 20, 23, yl[4])
        c.vline(dx + 1, 20, 23, kr[1])
    # Center white-and-yellow bargain banner ("ワゴン特価 / BARGAIN") (x=11..36, y=20..23)
    c.fill_rect(11, 20, 36, 23, yl[4])
    c.fill_rect(12, 21, 35, 22, wh[6])
    for tx in range(14, 34, 3):
        c.hline(tx, tx + 1, 21, rd[2])
        c.set(tx, 22, rd[3])

    # --- 4. Tubular Steel Undercarriage & 4 Caster Wheels (y=25..29) ---
    # Back wheels (tucked higher & darker for 3/4 depth: x=9..10, x=37..38, y=25..27)
    for bx in (9, 37):
        c.fill_rect(bx, 25, bx + 1, 27, kr[1])
    # Lower wire shelf bar connecting legs (x=7..40, y=26)
    c.hline(7, 40, 26, sl[3])
    # Front steel legs & swivel caster wheels (x=5..7 and x=40..42, y=25..29)
    for fx in (5, 40):
        c.fill_rect(fx, 25, fx + 2, 26, sl[4])
        c.fill_rect(fx, 27, fx + 2, 29, kr[1])
        c.set(fx + 1, 28, sl[5])  # wheel axle hub

    c.save("jp-j10-bargain-bin-games")


# ==============================================================================
# 5. jp-j10-strategy-guide-rk (48x48, 3x3, Class A) — 공략집·게임잡지 진열 선반
# ==============================================================================
def gen_strategy_guide_rk() -> None:
    """
    Tall metal bookstore rack displaying colorful retro RPG strategy guides,
    gaming magazines and sealed collector boxes.
    """
    c = Canvas(48, 48)
    sl = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow (strictly at ground footprint so vertical sides stay pure)
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Metal Rack Top Plane (x=3..44, y=2..9, 8px total) ---
    _draw_top_plane(c, 3, 2, 44, 9, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1])

    # Main metallic bookstore rack frame (x=3..44, y=10..45) — strict vertical sides!
    c.fill_rect(3, 10, 44, 45, kr[0])
    # Brushed steel vertical side uprights (x=4..5 and x=42..43)
    c.fill_rect(4, 10, 5, 44, sl[4])
    c.vline(4, 10, 44, sl[5])
    c.fill_rect(42, 10, 43, 44, sl[3])

    # --- 2. Bookstore Category Sign Header ("攻略本・GAME MAG") (x=6..41, y=10..13) ---
    c.fill_rect(6, 10, 41, 13, bl[2])
    c.hline(6, 41, 10, bl[4])
    # Open book pixel icon on left (x=8..12, y=11..12)
    c.fill_rect(8, 11, 9, 12, wh[6])
    c.fill_rect(11, 11, 12, 12, cw[4])
    c.vline(10, 11, 12, yl[4])
    # Yellow & white pixel label blocks
    for lx in (15, 18, 21, 25, 28, 31):
        c.fill_rect(lx, 11, lx + 1, 12, yl[4] if lx < 23 else wh[6])
    # Red "NEW!" badge on right (x=35..39, y=11..12)
    c.fill_rect(35, 11, 39, 12, rd[3])
    c.hline(36, 38, 11, wh[6])

    # --- 3. Shelf 1 (y=14..22): Face-Out Colorful Gaming Magazines behind Chrome Bar ---
    c.fill_rect(6, 14, 41, 22, kr[1])
    magazines = [
        # (x1, x2, cover_bg, masthead_col, art_col1, art_col2)
        (7, 14, yl[4], rd[3], bl[3], wh[6]),     # Famitsu yellow issue
        (16, 23, tl[4], wh[6], or_[3], yl[5]),   # RPG Special cyan issue
        (25, 32, pk[3], yl[5], wh[6], nv[2]),    # Anime/JRPG pink issue
        (34, 40, gn[3], yl[4], rd[3], wh[6]),    # Monster Guide green issue
    ]
    for mx1, mx2, bg, mcol, acol1, acol2 in magazines:
        c.fill_rect(mx1, 15, mx2, 22, bg)
        c.hline(mx1, mx2, 15, wh[6])
        c.hline(mx1 + 1, mx2 - 1, 16, mcol)  # magazine masthead logo
        c.fill_rect(mx1 + 2, 18, mx2 - 2, 20, acol1)  # cover character/emblem art
        c.set(mx1 + 3, 18, acol2)
        c.vline(mx2, 15, 22, kr[2])
    # Thin chrome magazine retaining bar across front (y=21) + shelf lip (y=23)
    c.hline(6, 41, 21, sl[6])
    c.hline(5, 42, 23, sl[4])

    # --- 4. Shelf 2 (y=24..33): Thick Retro RPG Strategy Guides (Spines + Face-Out Ultimania) ---
    c.fill_rect(6, 24, 41, 32, kr[1])
    # Left half: Thick numbered RPG Strategy Guide spines (x=7..25, y=25..32)
    guide_spines = [
        (rd[3], yl[4], 2),
        (bl[3], wh[6], 2),
        (wh[6], rd[3], 2),
        (nv[2], yl[5], 3),
        (or_[3], wh[6], 2),
        (tl[3], yl[4], 2),
        (gn[3], wh[6], 2),
        (pk[2], yl[5], 2),
    ]
    gx = 7
    for scol, bcol, sw in guide_spines:
        c.fill_rect(gx, 25, gx + sw - 1, 32, scol)
        c.hline(gx, gx + sw - 1, 26, bcol)  # top publisher band
        c.set(gx, 30, wh[6])  # volume number dot
        c.vline(gx + sw - 1, 25, 32, kr[2])
        gx += sw
    # Right half: Two thick Face-Out Official RPG Guidebooks (x=26..32 and x=34..40, y=25..32)
    c.fill_rect(26, 25, 32, 32, nv[2])
    c.stroke_rect(26, 25, 32, 32, yl[4])
    c.hline(28, 30, 27, yl[5])  # golden crest
    c.vline(29, 28, 30, wh[6])
    c.fill_rect(34, 25, 40, 32, rd[2])
    c.stroke_rect(34, 25, 40, 32, wh[5])
    c.fill_rect(36, 27, 38, 29, tl[4])
    c.set(37, 28, wh[6])

    c.hline(5, 42, 33, sl[4])
    _draw_pop_tag(c, 16, 33, 6)  # Akiba POP card on middle shelf!

    # --- 5. Shelf 3 (y=34..43): Sealed Collector RPG Boxes & Oversized Artbooks ---
    c.fill_rect(6, 34, 41, 42, kr[1])
    # Sealed Black- & Gold-Trimmed Limited Collector Box (x=7..15, y=35..42)
    c.fill_rect(7, 35, 15, 42, kr[2])
    c.stroke_rect(7, 35, 15, 42, yl[4])
    c.line(8, 41, 12, 37, sl[6])  # shrink-wrap specular sheen!
    c.fill_rect(10, 38, 12, 39, rd[4])
    # White & Crimson Deluxe Soundtrack/Art Box (x=17..25, y=35..42)
    c.fill_rect(17, 35, 25, 42, wh[5])
    c.fill_rect(17, 35, 19, 42, rd[3])  # Japanese obi belly-band!
    c.hline(21, 24, 37, nv[2])
    c.fill_rect(21, 39, 23, 41, bl[4])
    # Teal Mecha/Fantasy Box Set (x=27..33, y=36..42)
    c.fill_rect(27, 36, 33, 42, tl[2])
    c.stroke_rect(27, 36, 33, 42, tl[5])
    c.set(30, 38, yl[5])
    c.hline(29, 31, 39, wh[6])
    # Horizontal stack of oversized hardcover artbooks (x=35..40, y=37..42)
    for ay, acol in ((37, pk[3]), (39, yl[4]), (41, bl[3])):
        c.fill_rect(35, ay, 40, ay + 1, acol)
        c.hline(36, 39, ay, wh[6])

    # Solid steel kickplate base (y=43..45)
    c.fill_rect(4, 43, 43, 44, sl[2])
    c.hline(4, 43, 43, sl[4])
    c.hline(3, 44, 45, kr[0])

    c.save("jp-j10-strategy-guide-rk")


# ==============================================================================
# 6. jp-j10-game-shop-counter (64x32, 4x2, Class B) — 게임샵 매입·계산대 카운터
# ==============================================================================
def gen_game_shop_counter() -> None:
    """
    Unmanned Akiba retro game store register counter with barcode scanner,
    buyback price board and stacked console boxes. Strictly NO people!
    """
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    tl = P["teal"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 62, 30, pv[0], pv[1])

    # --- 1. Main Unmanned Checkout Counter 3/4 Top Plane (x=2..61, y=10..17, 8px deep) ---
    _draw_top_plane(c, 2, 10, 61, 17, nv[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Blue rubber game-inspection trade-in mat laid flat on center countertop (x=26..40, y=11..15)
    c.fill_rect(26, 11, 40, 15, bl[2])
    c.stroke_rect(26, 11, 40, 15, bl[4])
    c.hline(28, 33, 13, tl[5])

    # --- 2. Counter Front Facade with "買取 (Buyback)" Price Chart & Showcase Inset (x=2..61, y=18..29) ---
    c.fill_rect(2, 18, 61, 29, nv[0])
    c.fill_rect(3, 18, 60, 27, nv[1])
    # Brushed steel vertical trim stiles
    for vx in (3, 33, 60):
        c.vline(vx, 18, 27, sl[4])

    # Left-Center Front: Iconic Akiba "高価買取! BUYBACK PRICE" Chart Board (x=5..31, y=19..27)
    c.fill_rect(5, 19, 31, 27, wh[6])
    c.stroke_rect(5, 19, 31, 27, rd[3])
    # Red header bar ("買取表")
    c.fill_rect(6, 20, 30, 21, rd[3])
    for hx in (9, 12, 16, 19, 23, 26):
        c.set(hx, 20, yl[5])
    # 3 columns of retro console buyback tiers (FC red, SFC blue, GB green) with yellow Yen prices!
    tier_cols = [(7, rd[3]), (15, bl[3]), (23, gn[3])]
    for tx, tcol in tier_cols:
        c.fill_rect(tx, 22, tx + 2, 23, tcol)
        c.hline(tx + 3, tx + 6, 22, yl[4])
        c.hline(tx, tx + 2, 25, kr[2])
        c.hline(tx + 3, tx + 6, 25, or_[3])

    # Right Front: Mini Illuminated Rare-Cartridge Inset & Yellow Akiba Stickers (x=35..58, y=19..27)
    c.fill_rect(35, 19, 49, 26, P["glass"][2])
    c.stroke_rect(35, 19, 49, 26, sl[4])
    c.hline(36, 48, 20, P["glass"][5])
    # Three rare gold/red/cyan cartridges displayed behind mini counter glass
    _draw_famicom_cart(c, 37, 22, yl[5], or_[3], rd[3])
    _draw_famicom_cart(c, 43, 22, tl[4], tl[2], yl[4])
    # Bold yellow-and-red Akiba shop promo poster on far right (x=51..58, y=19..26)
    c.fill_rect(51, 19, 58, 26, yl[4])
    c.hline(51, 58, 19, rd[3])
    c.fill_rect(53, 21, 56, 24, rd[3])
    c.set(54, 22, wh[6])
    c.set(55, 23, yl[5])

    # Recessed dark steel toe-kick base (y=28..29)
    c.fill_rect(3, 28, 60, 28, kr[1])
    c.hline(2, 61, 29, nv[0])

    # --- 3. Unmanned Countertop Props (Stacked Console Boxes, POS Register, Scanner, Standee) ---
    # (A) Left: Two Stacked Retro Console Boxes in crisp 3/4 miniature! (x=5..17, y=3..14)
    # Bottom Box: Blue/Yellow Super Console Box (x=5..17, y=8..14)
    _draw_top_plane(c, 5, 8, 17, 11, nv[0], bl[2], bl[3], bl[4], cw[5], nv[1])
    c.fill_rect(5, 12, 17, 14, nv[0])
    c.fill_rect(6, 12, 16, 13, bl[3])
    c.hline(7, 11, 12, yl[4])
    c.hline(13, 15, 13, rd[4])
    # Top Stacked Box: White & Crimson Famicom Box (x=6..15, y=3..9)
    _draw_top_plane(c, 6, 3, 15, 6, rd[0], wh[4], wh[5], wh[6], wh[6], rd[2])
    c.fill_rect(6, 7, 15, 9, rd[0])
    c.fill_rect(7, 7, 14, 8, rd[3])
    c.hline(8, 12, 7, wh[6])
    c.set(13, 8, yl[5])

    # (B) Left-Center: POS Cash Register & Handheld Barcode Scanner on Stand (x=19..39, y=4..14)
    # POS Register Body (x=19..27, y=4..13) — 3/4 boxy POS terminal
    _draw_top_plane(c, 19, 4, 27, 8, sl[1], cw[3], cw[4], wh[5], wh[6], sl[2])
    c.fill_rect(19, 9, 27, 13, sl[1])
    c.fill_rect(20, 9, 26, 12, cw[4])
    # Customer-facing glowing green Yen digital display (x=20..25, y=9..10)
    c.fill_rect(20, 9, 25, 10, kr[1])
    c.hline(21, 24, 9, gn[4])
    c.hline(20, 26, 12, sl[3])  # cash drawer seam

    # Handheld Barcode Scanner in Gooseneck Cradle (x=35..39, y=6..13)
    c.fill_rect(36, 12, 39, 13, kr[1])  # weighted base on counter
    c.vline(38, 8, 11, kr[2])  # stand neck
    c.fill_rect(35, 6, 38, 8, yl[4])  # yellow/black rugged scanner head
    c.hline(35, 37, 6, kr[1])
    c.set(34, 7, rd[4])  # red laser emitter glint!

    # Two loose trade-in cartridges sitting on the blue inspection mat (x=28..33, y=12..14)
    c.fill_rect(28, 12, 30, 13, yl[4])
    c.set(29, 12, rd[3])
    c.fill_rect(31, 13, 33, 14, wh[6])
    c.set(32, 13, bl[4])

    # (C) Right: Yellow "買取受付 / BUYBACK HERE" Mini Standee & Yellow Shop Bag Stack (x=43..58, y=5..14)
    # Mini acrylic POP standee (x=43..49, y=5..13)
    c.fill_rect(43, 5, 49, 12, rd[2])
    c.fill_rect(44, 6, 48, 11, yl[5])
    c.hline(44, 48, 6, rd[3])
    c.hline(45, 47, 8, rd[2])
    c.hline(45, 47, 10, nv[1])
    c.hline(43, 49, 13, sl[5])  # acrylic base foot

    # Neat stack of bright yellow Akiba shop carrier bags & receipt printer (x=51..58, y=9..14)
    _draw_top_plane(c, 51, 9, 58, 13, or_[1], yl[3], yl[4], yl[5], wh[6], or_[2])
    c.hline(53, 56, 10, rd[3])  # red shop logo printed on top bag

    c.save("jp-j10-game-shop-counter")


# ==============================================================================
# 7. jp-j10-crt-retro-monitor (32x32, 2x2, Class B) — 레트로 브라운관 TV와 게임기
# ==============================================================================
def gen_crt_retro_monitor() -> None:
    """
    Chunky beige-grey 14-inch CRT television displaying a colorful pixel-art
    title screen beside a plugged-in retro console and cartridges.
    """
    c = Canvas(32, 32)
    st = P["stone"]
    sl = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadows under CRT TV, console, spare carts & gamepad
    c.shadow_rect(2, 22, 21, 26, pv[0], pv[1])
    c.shadow_rect(20, 22, 30, 26, pv[0], pv[1])
    c.shadow_rect(3, 26, 26, 29, pv[0], pv[1])

    # --- 1. Chunky 14-Inch Beige-Grey CRT Television (x=2..20, y=3..24) ---
    # Deep 3/4 boxy CRT top casing (x=2..20, y=3..8, 6px total)
    _draw_top_plane(c, 2, 3, 20, 8, st[1], st[3], st[4], st[5], wh[5], st[2])
    # Top cooling vent slots on CRT casing (y=4..5)
    for vx in range(5, 18, 2):
        c.set(vx, 4, st[2])
        c.set(vx, 5, st[2])

    # Front CRT plastic bezel & chin (x=2..20, y=9..24) — strict vertical sides!
    c.fill_rect(2, 9, 20, 24, st[1])
    c.fill_rect(3, 9, 19, 23, st[5])
    c.vline(3, 9, 23, st[6])
    c.vline(19, 9, 23, st[4])
    c.fill_rect(3, 20, 19, 23, st[4])  # lower control chin

    # Recessed dark CRT screen surround (x=4..18, y=10..19)
    c.fill_rect(4, 10, 18, 19, kr[1])

    # Glowing 4:3 Pixel-Art JRPG Title Screen (x=5..17, y=11..18)!
    # Deep royal-blue sky gradient
    c.fill_rect(5, 11, 17, 15, bl[2])
    c.hline(5, 17, 14, bl[3])
    c.hline(5, 17, 15, tl[4])
    # Rolling green fantasy hills & distant white castle tower on horizon (y=16..18)
    c.fill_rect(5, 16, 17, 18, gn[3])
    c.hline(6, 14, 16, gn[4])
    c.vline(15, 14, 16, wh[5])  # tiny white castle spire on right horizon!
    c.set(15, 13, rd[4])  # tiny red flag on spire!
    # Golden JRPG Title Logo Banner with Crimson Sword Crest (x=7..15, y=12..13)
    c.hline(7, 15, 12, yl[5])
    c.hline(8, 14, 13, or_[4])
    c.vline(11, 11, 14, rd[4])  # crimson emblem sword crossing title!
    c.set(11, 12, wh[6])
    # Blinking white "PUSH START" pixel prompt at y=17 + curved CRT glass glint at (5,11)
    c.hline(9, 13, 17, wh[6])
    c.set(5, 11, wh[6])
    c.set(6, 11, cw[5])

    # CRT Chin Details (y=21..22): Speaker Grille, Power LED & Front Yellow/White/Red AV Jacks!
    for sx in (4, 5, 6):
        c.set(sx, 21, st[2])
        c.set(sx, 22, st[2])
    c.set(10, 22, yl[4])  # composite video yellow RCA
    c.set(11, 22, wh[6])  # mono/left white RCA
    c.set(12, 22, rd[4])  # right audio red RCA
    c.set(16, 21, gn[4])  # glowing green power LED!
    c.fill_rect(17, 21, 18, 22, st[2])  # power button

    # --- 2. Plugged-In Retro White-and-Crimson Console Beside CRT (x=21..29, y=13..24) ---
    # 3/4 Console body (x=21..29, y=16..24)
    _draw_top_plane(c, 21, 16, 29, 20, rd[0], wh[4], wh[5], wh[6], wh[6], rd[2])
    c.fill_rect(21, 21, 29, 24, rd[0])
    c.fill_rect(22, 21, 28, 23, rd[3])
    c.hline(23, 27, 22, wh[5])  # front expansion trim
    c.set(23, 21, yl[4])
    # Bright Yellow Game Cartridge Inserted Vertically in Console Slot! (x=23..27, y=13..17)
    c.fill_rect(23, 13, 27, 17, or_[1])
    c.fill_rect(24, 14, 26, 17, yl[4])
    c.hline(24, 26, 14, yl[5])
    c.hline(24, 26, 15, rd[3])  # cartridge label art strip
    c.set(25, 15, wh[6])

    # Dark AV cable connecting console to CRT side/front (x=19..21, y=22..23)
    c.hline(19, 21, 22, kr[1])

    # --- 3. Foreground Plugged-In Wired Gamepad & Neat Stack of Spare Cartridges (y=25..28) ---
    # Two colorful spare Famicom cartridges stacked on left front (x=4..9, y=25..28)
    c.fill_rect(4, 26, 9, 28, tl[3])  # bottom cyan cart
    c.hline(5, 8, 27, wh[6])
    c.fill_rect(4, 24, 9, 26, pk[3])  # top magenta/pink cart
    c.hline(4, 9, 24, pk[4])
    c.hline(5, 7, 25, yl[5])

    # Corded retro gamepad resting in front of console (x=16..24, y=26..28)
    c.vline(24, 24, 26, kr[1])  # controller cord to console front port
    c.hline(22, 24, 25, kr[1])
    c.fill_rect(16, 26, 23, 28, rd[2])
    c.fill_rect(17, 26, 22, 27, yl[4])  # classic gold faceplate!
    c.set(18, 27, kr[0])  # D-pad
    c.set(21, 27, rd[3])  # A/B buttons

    c.save("jp-j10-crt-retro-monitor")


# ==============================================================================
# 8. jp-j10-import-poster-wall (48x32, 3x2, Class A) — 신작 게임 예약 포스터 벽판
# ==============================================================================
def gen_import_poster_wall() -> None:
    """
    Storefront promotional display wall plastered with vibrant JRPG release
    posters, countdown banner and pre-order cards.
    Class A: thick freestanding promo display wall with 6px 3/4 top cabinet plane.
    """
    c = Canvas(48, 32)
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 46, 30, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Display Wall Top Plane (x=2..45, y=2..7, 6px total) ---
    _draw_top_plane(c, 2, 2, 45, 7, kr[0], nv[1], nv[2], nv[3], sl[5], kr[1])
    # Three subtle front-edge spotlight tabs along y=6 so top slab stays flat & unmistakable
    for lx in (9, 23, 36):
        c.hline(lx, lx + 1, 6, yl[5])

    # --- 2. Main Display Board Front Frame (x=2..45, y=8..29) — strict vertical sides! ---
    c.fill_rect(2, 8, 45, 29, kr[0])
    c.fill_rect(3, 8, 44, 27, nv[1])
    c.vline(3, 8, 27, sl[4])
    c.vline(44, 8, 27, sl[3])

    # --- 3. Top-Spanning JRPG Launch Countdown Banner ("予約受付中! あと3日") (x=4..43, y=8..11) ---
    c.fill_rect(4, 8, 43, 11, rd[2])
    c.hline(4, 43, 8, rd[4])
    # Gold & white pixel text blocks ("NEW RPG PRE-ORDER") on left
    for bx in (6, 9, 12, 16, 19, 22, 25):
        c.fill_rect(bx, 9, bx + 1, 10, yl[5] if bx < 14 else wh[6])
    # Bright Yellow Countdown Number Badge Box on right ("あと 3 日!", x=31..42, y=8..11)
    c.fill_rect(31, 8, 42, 11, yl[4])
    c.stroke_rect(31, 8, 42, 11, or_[3])
    c.fill_rect(35, 9, 38, 10, rd[2])  # bold red countdown numeral highlight
    c.set(36, 9, wh[6])
    c.set(40, 9, kr[0])

    # --- 4. Three Vibrant JRPG Release Posters Side by Side (y=12..22) ---
    # Poster 1 (Left, x=5..15, y=12..22): "CRYSTAL BLADE" Blue Night Fantasy RPG Poster
    c.fill_rect(5, 12, 15, 22, bl[1])
    c.stroke_rect(5, 12, 15, 22, wh[5])
    c.fill_rect(6, 13, 14, 15, bl[3])
    # Glowing cyan crystal & diagonal golden sword
    c.fill_rect(9, 14, 11, 17, tl[4])
    c.set(10, 14, wh[6])
    c.line(7, 19, 13, 14, yl[5])
    c.set(8, 19, rd[4])
    # Bottom logo bar
    c.hline(6, 14, 20, yl[4])
    c.hline(7, 13, 21, wh[6])

    # Poster 2 (Center Flagship, x=17..30, y=12..22): "DRAGON FLAME" Fiery Crimson Epic Poster
    c.fill_rect(17, 12, 30, 22, rd[1])
    c.stroke_rect(17, 12, 30, 22, yl[4])
    c.fill_rect(18, 13, 29, 17, or_[3])
    c.hline(18, 29, 13, yl[5])
    # Dramatic dark boss silhouette + bright glowing core & twin wings
    c.fill_rect(22, 14, 25, 18, kr[0])
    c.line(19, 14, 21, 16, rd[2])
    c.line(28, 14, 26, 16, rd[2])
    c.set(23, 15, yl[5])  # glowing dragon eyes
    c.set(24, 15, yl[5])
    c.set(23, 17, tl[5])
    # Diagonal yellow release-date sash ("12.24 ON SALE")
    c.fill_rect(18, 19, 29, 21, yl[4])
    c.hline(19, 28, 20, rd[2])

    # Poster 3 (Right, x=32..42, y=12..22): "SKY ODYSSEY" Emerald & Pastel Party RPG Poster
    c.fill_rect(32, 12, 42, 22, tl[3])
    c.stroke_rect(32, 12, 42, 22, wh[6])
    c.fill_rect(33, 13, 41, 15, cw[5])  # bright cloud sky
    # Floating green sky-island & pink airship sail
    c.fill_rect(34, 16, 40, 18, gn[3])
    c.hline(35, 39, 16, gn[4])
    c.fill_rect(36, 14, 38, 15, pk[3])
    c.set(37, 14, wh[6])
    c.hline(33, 41, 20, nv[2])
    c.hline(34, 40, 21, yl[5])

    # --- 5. Bottom Row of Clear Acrylic Pre-Order Ticket Pockets ("予約券", x=5..42, y=23..26) ---
    pocket_cards = [
        (5, bl[4]),
        (10, tl[4]),
        (15, rd[4]),
        (20, yl[4]),
        (25, or_[4]),
        (30, pk[3]),
        (35, gn[4]),
        (39, bl[3]),
    ]
    for px, pcol in pocket_cards:
        # Miniature pull-off pre-order reservation card inside clear pocket
        c.fill_rect(px, 23, px + 3, 26, pcol)
        c.hline(px, px + 3, 23, wh[6])
        c.hline(px, px + 3, 25, P["glass"][5])  # clear acrylic pocket lip!
        c.hline(px, px + 3, 26, sl[4])

    # Sturdy steel display wall base plinth & feet (y=28..29)
    c.fill_rect(3, 28, 44, 28, sl[2])
    c.fill_rect(3, 29, 8, 29, kr[0])
    c.fill_rect(39, 29, 44, 29, kr[0])

    c.save("jp-j10-import-poster-wall")


# ==============================================================================
# 9. jp-j10-trading-card-case (64x32, 4x2, Class B) — 트레이딩 카드 유리 쇼케이스
# ==============================================================================
def gen_trading_card_case() -> None:
    """
    Long brightly lit Akiba TCG shop glass display counter neatly lined with
    rare holographic foil trading cards in sleeves and price tags. Strictly NO people!
    """
    c = Canvas(64, 32)
    sl = P["steel"]
    gl = P["glass"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 62, 30, pv[0], pv[1])

    # --- 1. Deep 3/4 Glass Top Display Deck (x=2..61, y=4..12, 9px deep) ---
    # Brushed silver aluminum perimeter frame (x=2..61, y=4..10)
    c.fill_rect(2, 4, 61, 10, sl[2])
    c.hline(3, 60, 4, sl[5])
    c.vline(3, 4, 10, sl[5])
    c.vline(60, 4, 10, sl[4])
    # Cool illuminated glass top surface with foreshortened top-shelf cards underneath (x=4..59, y=5..10)
    c.fill_rect(4, 5, 59, 10, gl[3])
    c.hline(4, 59, 5, gl[5])  # inner LED glow along back rim
    c.fill_rect(5, 6, 58, 9, gl[2])

    # Foreshortened 3/4 overhead view of 10 sleeved rare cards resting flat under top glass (y=7..8)
    top_cards = [
        rd[4], bl[4], yl[4], tl[4], pk[3], gn[4], or_[4], cw[5], rd[3], yl[5]
    ]
    for idx, fcol in enumerate(top_cards):
        cx = 7 + idx * 5
        c.fill_rect(cx, 7, cx + 2, 8, fcol)
        c.set(cx, 7, wh[6])  # holo sleeve corner

    # Crisp diagonal top-glass specular reflection streaks
    for rx in (10, 26, 44):
        c.line(rx, 10, rx + 5, 5, gl[6])
        c.line(rx + 1, 10, rx + 5, 6, wh[6])

    # Front aluminum counter rail highlight (y=11) + overhang shadow (y=12)
    c.hline(2, 61, 11, sl[6])
    c.set(2, 11, sl[2])
    c.set(61, 11, sl[2])
    c.hline(2, 61, 12, gl[1])

    # --- 2. Brightly Lit Front Glass Showcase Window (x=2..61, y=13..24) ---
    c.fill_rect(2, 13, 61, 24, sl[1])
    c.vline(3, 13, 24, sl[5])
    c.vline(60, 13, 24, sl[4])
    # Illuminated showcase interior with 2 stepped velvet card tiers
    c.fill_rect(4, 13, 59, 24, nv[1])
    c.hline(4, 59, 13, wh[6])  # bright white LED strip light!
    c.hline(4, 59, 18, gl[5])  # middle glass shelf edge
    c.hline(4, 59, 19, nv[0])

    # Tier 1 Front Cards (y=14..17) — 11 sleeved rare foil cards with miniature art & price stickers!
    tier1_specs = [
        (rd[3], yl[5]),   # Fire Dragon SSR
        (tl[4], wh[6]),   # Ice Leviathan UR
        (yl[4], or_[3]),  # Lightning Knight
        (pk[3], wh[6]),   # Psychic Idol Holo
        (gn[3], yl[5]),   # Emerald Elf
        (nv[3], tl[5]),   # Dark Abyss Foil
        (or_[4], wh[6]),  # Solar Phoenix
        (bl[4], yl[5]),   # Sapphire Mage
        (cw[5], pk[3]),   # Silver Ghost Rare!
        (rd[4], yl[4]),   # Crimson Mecha
        (tl[3], wh[6]),   # Aqua Spirit
    ]
    for idx, (ccol, hcol) in enumerate(tier1_specs):
        cx = 5 + idx * 5
        # Outer metallic/holo card sleeve (3x4 px)
        c.fill_rect(cx, 14, cx + 2, 17, yl[4] if idx % 2 == 0 else cw[4])
        c.fill_rect(cx, 14, cx + 1, 15, ccol)  # card artwork window
        c.set(cx + 1, 14, hcol)  # holographic foil glint!
        # Tiny white/yellow Yen price tag next to card base (cx+3, y=16..17)
        c.set(cx + 3, 16, yl[5] if idx in (0, 3, 8) else wh[6])
        c.set(cx + 3, 17, rd[3] if idx in (0, 3, 8) else cw[3])

    # Tier 2 Lower Cards (y=20..23) — 11 more sleeved rare cards + 1 special red "PSA 10 / 激レア" slab!
    for idx in range(11):
        cx = 5 + idx * 5
        ccol, hcol = tier1_specs[(idx + 4) % len(tier1_specs)]
        if idx == 5:
            # Center Graded Slab Showcase Piece ("PSA/BGS Graded Card", x=30..33, y=19..23)
            c.fill_rect(cx, 19, cx + 3, 23, cw[5])
            c.hline(cx, cx + 3, 19, rd[3])  # red graded slab header label!
            c.fill_rect(cx + 1, 20, cx + 2, 22, yl[5])
            c.set(cx + 1, 20, wh[6])
        else:
            c.fill_rect(cx, 20, cx + 2, 23, cw[4] if idx % 2 == 0 else yl[4])
            c.fill_rect(cx, 20, cx + 1, 21, ccol)
            c.set(cx + 1, 20, hcol)
            c.set(cx + 3, 22, wh[6])
            c.set(cx + 3, 23, yl[4])

    # Vertical glass pane divider at x=32 & diagonal glass sheen
    c.vline(32, 13, 24, gl[4])
    c.line(14, 23, 18, 19, gl[6])
    c.line(43, 17, 46, 14, gl[6])

    # --- 3. Lower Dark-Navy & Brushed-Steel TCG Cabinet Base (x=2..61, y=25..29) ---
    c.fill_rect(2, 25, 61, 29, nv[0])
    c.fill_rect(3, 25, 60, 28, nv[1])
    c.hline(3, 60, 25, sl[4])
    # Cyan & gold TCG shop accent stripe + twin sliding-cabinet locks
    c.hline(4, 59, 27, tl[4])
    c.fill_rect(20, 25, 21, 26, sl[6])
    c.fill_rect(42, 25, 43, 26, sl[6])

    c.save("jp-j10-trading-card-case")


# ==============================================================================
# 10. jp-j10-duel-table-mat (48x32, 3x2, Class B) — 카드샵 듀얼 대전 테이블
# ==============================================================================
def gen_duel_table_mat() -> None:
    """
    Card shop wooden tournament table laid with two colorful playmats,
    deck boxes, dice and life counters. Strictly NO people!
    """
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow underneath table legs & open span
    c.shadow_rect(4, 24, 44, 29, pv[0], pv[1])

    # --- 1. Broad 3/4 Orthographic Wooden Tournament Tabletop (x=3..44, y=4..19) ---
    # 14px deep top surface (y=4..17) + 1px front bevel highlight (y=18) + 1px overhang shadow (y=19)
    _draw_top_plane(c, 3, 4, 44, 19, wd[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Center match-line divider strip painted softly on tournament table (x=4..43, y=11)
    c.hline(5, 42, 11, cd[2])

    # --- 2. North Player Rubber TCG Playmat (Ocean-Blue & Teal Dragon Mat, x=10..37, y=5..10) ---
    c.fill_rect(10, 5, 37, 10, bl[2])
    c.stroke_rect(10, 5, 37, 10, tl[4])
    # Subtle playmat monster artwork swirl in center
    c.hline(20, 27, 7, bl[3])
    c.hline(22, 25, 8, tl[3])
    # North Player Crimson Deck Box (tiny 3/4 box on top-left of mat, x=11..14, y=5..8)
    c.fill_rect(11, 5, 14, 6, rd[4])  # deck box top lid
    c.fill_rect(11, 7, 14, 8, rd[2])  # deck box front
    c.set(12, 7, wh[6])  # clasp
    # North Player Sleeved Draw Deck Stack (x=16..18, y=6..8)
    c.fill_rect(16, 6, 18, 7, wh[6])
    c.hline(16, 18, 8, bl[4])
    # North Player Active Field Cards in Zones (3 miniature cards facing battle line, y=7..9)
    for fx, ccol in ((21, yl[5]), (25, tl[5]), (29, pk[4])):
        c.fill_rect(fx, 7, fx + 1, 9, wh[6])
        c.set(fx, 8, ccol)
    # Graveyard / Extra Deck card stack on North right (x=34..36, y=6..8)
    c.fill_rect(34, 6, 36, 8, nv[3])
    c.set(35, 7, yl[4])

    # --- 3. South Player Rubber TCG Playmat (Crimson-Red & Gold Flame Mat, x=10..37, y=12..17) ---
    c.fill_rect(10, 12, 37, 17, rd[1])
    c.stroke_rect(10, 12, 37, 17, yl[4])
    # Subtle playmat flame emblem artwork
    c.hline(20, 27, 14, rd[2])
    c.hline(22, 25, 15, or_[3])
    # South Player Active Field Cards in Monster/Spell Zones (y=13..15)
    for fx, ccol in ((18, tl[4]), (22, or_[4]), (26, bl[4]), (30, gn[4])):
        c.fill_rect(fx, 13, fx + 1, 15, wh[6])
        c.set(fx + 1, 14, ccol)
    # South Player Royal-Blue Deck Box & Draw Pile on bottom-right of mat (x=33..36, y=13..16)
    c.fill_rect(33, 13, 36, 14, bl[4])  # deck box top lid
    c.fill_rect(33, 15, 36, 16, bl[2])  # deck box front
    c.set(34, 15, yl[5])  # gold clasp
    # South Player Extra Deck on bottom-left (x=11..13, y=14..16)
    c.fill_rect(11, 14, 13, 16, yl[4])
    c.set(12, 15, rd[3])

    # --- 4. Tabletop Duel Accessories: Electronic Life Counter, Dice & Coins! ---
    # Left Wooden Margin: Digital Life-Point Counter ("8000 LP", x=5..8, y=9..13)
    c.fill_rect(5, 9, 8, 13, kr[1])
    c.hline(5, 8, 9, sl[4])
    c.hline(6, 7, 10, gn[4])  # glowing green P1 LP digits!
    c.hline(6, 7, 12, yl[5])  # glowing yellow P2 LP digits!

    # Right Wooden Margin: 6-Sided Dice & Metallic Damage Counter Coins (x=39..42, y=7..15)
    # White die with red pip (x=40..41, y=8..9)
    c.fill_rect(40, 8, 41, 9, wh[6])
    c.set(40, 8, rd[3])
    # Translucent cyan die (x=39..40, y=11..12)
    c.fill_rect(39, 11, 40, 12, tl[5])
    c.set(40, 12, bl[3])
    # Two gold damage-counter coins (x=40..42, y=14..15)
    c.set(41, 14, yl[5])
    c.set(40, 15, or_[4])

    # --- 5. Sturdy Wooden Apron, Table Number Plaque ("No.1") & 4 3/4 Legs (y=20..28) ---
    # Front wooden table apron skirt (x=4..43, y=20..21)
    c.fill_rect(4, 20, 43, 21, wd[2])
    c.hline(4, 43, 21, wd[0])
    # White/Blue Tournament Table Number Plaque ("TABLE 01") mounted in center of apron (x=21..26, y=19..21)
    c.fill_rect(21, 19, 26, 21, wh[6])
    c.hline(21, 26, 19, bl[3])
    c.set(23, 20, nv[1])
    c.set(25, 20, rd[3])

    # Back wooden legs (tucked inward & shorter/darker for authentic 3/4 depth: x=9..11, x=36..38, y=22..25)
    for bx in (9, 36):
        c.fill_rect(bx, 22, bx + 2, 25, dw[1])
        c.vline(bx, 22, 25, dw[2])

    # Front wooden legs (foreground, taller & brighter: x=5..7 and x=40..42, y=22..28)
    for fx in (5, 40):
        c.fill_rect(fx, 22, fx + 2, 28, wd[0])
        c.vline(fx + 1, 22, 27, cd[3])
        c.set(fx + 1, 27, sl[4])  # rubber/metal floor glide foot

    c.save("jp-j10-duel-table-mat")


ITEMS = [
    ("jp-j10-retro-game-shelf", 3, 3, "A"),
    ("jp-j10-console-glass-case", 3, 2, "B"),
    ("jp-j10-game-demo-kiosk", 3, 3, "A"),
    ("jp-j10-bargain-bin-games", 3, 2, "B"),
    ("jp-j10-strategy-guide-rk", 3, 3, "A"),
    ("jp-j10-game-shop-counter", 4, 2, "B"),
    ("jp-j10-crt-retro-monitor", 2, 2, "B"),
    ("jp-j10-import-poster-wall", 3, 2, "A"),
    ("jp-j10-trading-card-case", 4, 2, "B"),
    ("jp-j10-duel-table-mat", 3, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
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
        "J10 Akihabara Retro Game Shop, Software Racks & TCG Card Shop - Batch j10_b01 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (266 - up.height) // 2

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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_retro_game_shelf()
    gen_console_glass_case()
    gen_game_demo_kiosk()
    gen_bargain_bin_games()
    gen_strategy_guide_rk()
    gen_game_shop_counter()
    gen_crt_retro_monitor()
    gen_import_poster_wall()
    gen_trading_card_case()
    gen_duel_table_mat()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
