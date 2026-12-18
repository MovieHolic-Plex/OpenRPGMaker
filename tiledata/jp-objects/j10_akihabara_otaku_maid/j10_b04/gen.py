#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe — Batch j10_b04
(메이드카페·컨셉카페 인테리어 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned tables, counters, stage, sofas & archways!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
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


def _draw_mini_bow(c: Canvas, cx: int, cy: int, main: RGBA, hi: RGBA, dk: RGBA) -> None:
    """Draws a crisp 5x3 pixel satin ribbon bow centered at (cx, cy)."""
    c.set(cx - 2, cy - 1, main)
    c.set(cx - 2, cy, hi)
    c.set(cx - 2, cy + 1, dk)
    c.set(cx - 1, cy, main)
    c.set(cx, cy, hi)
    c.set(cx + 1, cy, main)
    c.set(cx + 2, cy - 1, main)
    c.set(cx + 2, cy, main)
    c.set(cx + 2, cy + 1, dk)
    c.set(cx - 1, cy + 1, dk)
    c.set(cx + 1, cy + 1, dk)


def _draw_heart_5x5(c: Canvas, cx: int, cy: int, fill: RGBA, hi: RGBA, out: RGBA | None = None) -> None:
    """Draws a crisp 5x5 pixel heart centered at (cx, cy)."""
    pts_fill = [
        (-1, -2), (1, -2),
        (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1),
        (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
        (-1, 1), (0, 1), (1, 1),
        (0, 2),
    ]
    if out is not None:
        for dx, dy in pts_fill:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.set(cx + dx + ox, cy + dy + oy, out)
    for dx, dy in pts_fill:
        c.set(cx + dx, cy + dy, fill)
    c.set(cx - 1, cy - 1, hi)
    c.set(cx - 2, cy - 1, hi)


def _draw_maid_chair_34(c: Canvas, x1: int, y_top: int) -> None:
    """
    Draws an unmanned 10px-wide pastel-pink & white Victorian maid-cafe chair
    in true 3/4 top-down perspective (NO side-elevation L-profile!):
    - North arched heart backrest with visible 2px top rim thickness
    - 5px-deep horizontal padded pink cushion top surface + 1px front piping + apron
    - 4 white wooden legs with front/back depth offset.
    """
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    pv = P["pavement"]
    kn = P["kinari"]

    x2 = x1 + 9
    cx = x1 + 4

    # Ground contact shadow under 4 chair legs
    c.shadow_oval(x1 + 4.8, y_top + 22.5, 5.2, 2.2, pv[0], pv[1])

    # Back legs (darker cream, ending higher for 3/4 depth offset)
    c.vline(x1 + 1, y_top + 15, y_top + 20, kn[1])
    c.vline(x2 - 1, y_top + 15, y_top + 20, kn[1])

    # Arched white-and-pink Victorian backrest at north (y_top..y_top+9)
    # Curved top arch outline & 2px top thickness cap
    c.hline(x1 + 2, x2 - 2, y_top, pk[0])
    c.set(x1 + 1, y_top + 1, pk[0])
    c.set(x2 - 1, y_top + 1, pk[0])
    c.hline(x1 + 2, x2 - 2, y_top + 1, wh[6])  # top thickness highlight
    c.hline(x1 + 2, x2 - 2, y_top + 2, cr[5])
    # Side posts of backrest
    c.vline(x1 + 1, y_top + 2, y_top + 9, pk[0])
    c.vline(x1 + 2, y_top + 2, y_top + 9, wh[5])
    c.vline(x2 - 2, y_top + 2, y_top + 9, cr[4])
    c.vline(x2 - 1, y_top + 2, y_top + 9, pk[0])
    # Padded pink velvet inner backrest cushion (x1+3..x2-3, y_top+3..y_top+8)
    c.fill_rect(x1 + 3, y_top + 3, x2 - 3, y_top + 8, pk[4])
    c.hline(x1 + 3, x2 - 3, y_top + 3, pk[5])
    c.vline(x2 - 3, y_top + 4, y_top + 8, pk[3])
    # Tiny crimson bow emblem on backrest crest
    c.set(cx, y_top + 4, rd[4])
    c.set(cx + 1, y_top + 4, rd[3])
    c.set(cx - 1, y_top + 4, rd[3])
    c.set(cx, y_top + 5, wh[6])

    # 5px-deep 3/4 Padded Pink Seat Cushion Top Surface (y_top+9..y_top+13)
    c.hline(x1 + 1, x2 - 1, y_top + 9, pk[1])
    for sy in range(y_top + 10, y_top + 14):
        c.set(x1, sy, pk[0])
        c.set(x2, sy, pk[0])
        for sx in range(x1 + 1, x2):
            col = pk[5] if (sx - x1 + (sy - y_top - 10) < 6) else pk[4]
            c.set(sx, sy, col)
    # Specular highlight & tuft dot on seat top
    c.hline(x1 + 1, x1 + 5, y_top + 10, wh[5])
    c.set(cx, y_top + 12, pk[2])
    c.set(cx + 1, y_top + 12, pk[3])

    # 1px white lace piping front rim (y_top+14) + pink seat apron (y_top+15)
    c.set(x1, y_top + 14, pk[0])
    c.set(x2, y_top + 14, pk[0])
    c.hline(x1 + 1, x2 - 1, y_top + 14, wh[6])
    c.set(x1, y_top + 15, pk[0])
    c.set(x2, y_top + 15, pk[0])
    c.hline(x1 + 1, x2 - 1, y_top + 15, pk[2])
    # Scallop lace droplets under seat apron
    for lx in range(x1 + 1, x2, 2):
        c.set(lx, y_top + 16, cr[5])

    # Front cabriole white wooden legs (brighter, reaching y_top+22)
    c.vline(x1 + 1, y_top + 16, y_top + 22, kn[0])
    c.vline(x1 + 2, y_top + 16, y_top + 22, wh[5])
    c.vline(x2 - 2, y_top + 16, y_top + 22, cr[4])
    c.vline(x2 - 1, y_top + 16, y_top + 22, kn[0])
    c.set(x1 + 2, y_top + 22, kn[2])
    c.set(x2 - 2, y_top + 22, kn[2])


# ==============================================================================
# 1. jp-j10-maid-cafe-table (48x32, 3x2, Class B)
# Round white lace-draped Akiba maid-cafe table set with ketchup-heart omurice,
# strawberry parfait, ribbon napkin and two pink chairs. NO people.
# ==============================================================================
def gen_maid_cafe_table() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]
    wd = P["cedar"]

    # 1. Ground contact shadow under central round table pedestal
    c.shadow_oval(23.5, 27.5, 10.5, 3.2, pv[0], pv[1])

    # 2. Two unmanned 3/4 pastel-pink Victorian maid-cafe chairs flanking table
    _draw_maid_chair_34(c, 1, 5)
    _draw_maid_chair_34(c, 37, 5)

    # 3. Central Table Turned White/Cream Wooden Pedestal & 3-Claw Base (y=22..29)
    # Left/right/front cabriole feet
    c.hline(17, 30, 28, kn[0])
    c.hline(18, 29, 27, cr[5])
    c.hline(19, 28, 28, wh[5])
    c.set(17, 29, kn[0])
    c.set(18, 29, cr[4])
    c.set(30, 29, kn[0])
    c.set(29, 29, cr[3])
    c.fill_rect(22, 23, 25, 28, cr[4])
    c.vline(22, 23, 27, wh[5])
    c.vline(21, 23, 27, kn[0])
    c.vline(26, 23, 27, kn[0])

    # 4. Round Table Pink Under-Skirt & Scalloped White Lace Tablecloth (cx=23.5, cy=14.5)
    # Pink satin under-drape visible below lace hem (y=19..24)
    for y in range(18, 25):
        half_w = 11 if y < 22 else (10 if y == 22 else 8)
        x_start = 24 - half_w
        x_end = 23 + half_w
        for x in range(x_start, x_end + 1):
            if x in (x_start, x_end) or y == 24:
                c.set(x, y, pk[0])
            else:
                fold = ((x - x_start) % 4 == 0)
                col = pk[2] if (fold or x > 27) else pk[3]
                if x < 20 and not fold:
                    col = pk[4]
                c.set(x, y, col)

    # 3/4 Elliptical White Tablecloth Top Plane (rx=12.0, ry=6.5, cy=13.5 -> y=7..20)
    cx, cy, rx, ry = 23.5, 13.5, 12.2, 6.4
    for y in range(6, 22):
        for x in range(10, 38):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Outer border outline
                dx_out = ((x - cx) / (rx - 1.0)) ** 2 + ((y - cy) / (ry - 0.9)) ** 2
                if dx_out > 1.0:
                    c.set(x, y, kn[0] if y >= 14 else wh[1])
                else:
                    # Top-left bright white silk cloth, bottom-right soft cream-white shading
                    if x + (y - 7) * 2 < 34:
                        col = wh[6] if (x + y < 33) else wh[5]
                    else:
                        col = wh[4]
                    c.set(x, y, col)

    # Frilly Scalloped White Lace Hem Hanging Down Front Arc of Tablecloth (y=17..22)
    import math
    for sx in range(12, 36):
        norm = max(-0.98, min(0.98, (sx - 23.5) / 12.0))
        arc_y = int(round(17.2 + 3.2 * math.sqrt(1.0 - norm * norm)))
        scallop = 1 if ((sx - 12) % 3 == 1) else 0
        sy = arc_y + scallop
        hi_col = wh[6] if sx < 26 else wh[5]
        hem_col = cr[6] if sx < 26 else wh[4]
        c.vline(sx, arc_y - 1, sy - 1, hi_col)
        c.set(sx, sy, hem_col)
        c.set(sx, sy + 1, pk[1])  # crisp drop shadow onto pink satin underskirt
        if scallop == 1 and 14 <= sx <= 33:
            c.set(sx, sy - 1, kn[2])  # delicate eyelet lace hole

    # Cute crimson mini ribbon bows pinned along the lace tablecloth front
    _draw_mini_bow(c, 16, 19, rd[3], rd[4], rd[1])
    _draw_mini_bow(c, 31, 19, rd[3], rd[4], rd[1])

    # Soft pink lace doily runner in center of tabletop
    c.fill_ellipse(23.5, 13.5, 7.5, 3.6, pk[5])
    c.fill_ellipse(23.5, 13.5, 6.5, 2.9, cr[6])

    # 5. Ketchup-Heart Omurice on White Porcelain Plate (x=16..26, y=12..17)
    # Plate shadow & rim
    c.fill_ellipse(21.0, 15.0, 5.2, 2.7, wh[2])
    c.fill_ellipse(21.0, 14.6, 5.0, 2.5, wh[6])
    c.fill_ellipse(21.0, 14.6, 3.8, 1.9, yl[4])  # plump golden omelette
    c.hline(19, 22, 13, yl[5])  # egg highlight
    c.hline(19, 23, 16, or_[4])  # warm egg shading
    # Crisp Red Ketchup Heart drawn on top of omurice!
    c.set(20, 14, rd[3])
    c.set(22, 14, rd[3])
    c.hline(20, 22, 15, rd[2])
    c.set(21, 16, rd[2])
    # Tiny parsley sprig
    c.set(18, 15, P["green"][3])

    # 6. Tall Strawberry Parfait in Fluted Glass (x=27..31, y=5..14)
    # Glass foot on tabletop
    c.hline(28, 30, 14, gl[3])
    c.set(29, 14, gl[6])
    c.vline(29, 12, 13, gl[5])
    # Glass goblet body (y=8..11) with layered strawberry & cream
    c.hline(28, 30, 11, pk[3])
    c.hline(27, 31, 10, wh[6])
    c.set(27, 10, gl[5])
    c.set(31, 10, gl[4])
    c.hline(27, 31, 9, pk[4])
    c.set(27, 9, gl[6])
    # Whipped cream swirl crown + red strawberry + wafer stick (y=5..8)
    c.hline(27, 31, 8, wh[5])
    c.hline(28, 30, 7, wh[6])
    c.set(29, 6, rd[3])  # strawberry topper
    c.set(29, 7, rd[2])
    c.set(31, 5, wd[4])  # crispy biscuit straw
    c.set(30, 6, wd[5])

    # 7. Ribbon-Folded Pink Napkin & Silver Spoon/Fork on Left (x=13..16, y=11..15)
    c.fill_rect(14, 11, 16, 13, pk[4])
    c.set(14, 11, pk[5])
    c.set(15, 12, rd[3])  # napkin ring ribbon
    c.vline(15, 15, 16, st[5])  # silver fork

    c.save("jp-j10-maid-cafe-table")


# ==============================================================================
# 2. jp-j10-maid-counter-bar (64x32, 4x2, Class B)
# Unmanned pastel-pink and cream scalloped maid-cafe service counter with
# espresso machine, tiered cake dome and checkered menu board. NO people.
# ==============================================================================
def gen_maid_counter_bar() -> None:
    c = Canvas(64, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]
    wd = P["cedar"]
    ink = P["ink"]
    tl = P["teal"]

    # 1. Ground Contact Shadow under long service counter (x=2..62, y=28..30)
    c.shadow_rect(2, 28, 62, 30, pv[0], pv[1])

    # 2. Deep 3/4 Pastel-Pink & Cream Service Countertop (x=3..60, y=10..17, 8px total)
    _draw_top_plane(c, 3, 10, 60, 17, pk[0], cr[3], cr[4], cr[5], cr[6], pk[1])
    # Inner pastel-pink trim inlay along countertop border
    c.hline(5, 58, 11, pk[4])
    c.hline(5, 58, 15, wh[6])

    # 3. Counter Front Vertical Waistcoat & Scalloped Lace Frieze (x=3..60, y=18..28)
    c.fill_rect(3, 18, 60, 28, pk[3])
    c.stroke_rect(3, 18, 60, 28, pk[0])

    # Scalloped white lace valance overhanging upper counter front (y=17..19)
    for sx in range(4, 60):
        c.set(sx, 17, wh[6] if sx < 44 else wh[5])
        if sx % 4 in (1, 2):
            c.set(sx, 18, cr[6] if sx < 44 else cr[5])
            c.set(sx, 19, pk[1])
        else:
            c.set(sx, 18, pk[1])
    # Mini crimson bows along the lace frieze
    for bx in (13, 31, 49):
        _draw_mini_bow(c, bx, 18, rd[3], rd[4], rd[1])

    # Three Ornate Cream Wainscoting Recessed Panels on Counter Front (y=20..26)
    panels = [(6, 21), (24, 39), (42, 57)]
    for px1, px2 in panels:
        c.fill_rect(px1, 20, px2, 26, cr[5])
        c.stroke_rect(px1, 20, px2, 26, pk[1])
        c.hline(px1 + 1, px2 - 1, 21, wh[6])
        c.vline(px1 + 1, 21, 25, wh[6])
        c.hline(px1 + 1, px2 - 1, 25, cr[3])
        # Cute pink heart cameo in the center of each front panel
        mid_x = (px1 + px2) // 2
        c.hline(mid_x - 1, mid_x + 1, 22, pk[3])
        c.set(mid_x, 22, pk[1])
        c.set(mid_x - 1, 22, pk[4])
        c.hline(mid_x - 1, mid_x + 1, 23, pk[3])
        c.set(mid_x, 24, pk[2])

    # Warm brass/gold base kickplate (y=27..28)
    c.hline(4, 59, 27, yl[3])
    c.hline(4, 28, 27, yl[4])
    c.hline(4, 59, 28, pk[0])

    # 4. Countertop Prop 1 (Left, x=6..18, y=2..14): Pastel-Pink & Chrome Espresso Machine
    c.shadow_rect(7, 13, 19, 14, cr[2])
    # Machine body (x=6..17, y=4..13)
    _draw_top_plane(c, 6, 4, 17, 8, st[0], st[3], st[4], pk[4], pk[5], st[1])
    # Tiny stacked white porcelain espresso cups on cup-warmer top (y=2..4)
    c.fill_rect(8, 2, 10, 4, wh[6])
    c.vline(10, 2, 4, wh[3])
    c.fill_rect(12, 3, 14, 4, wh[6])
    c.set(14, 3, wh[3])
    # Front brew group, chrome boiler & drip tray (y=8..13)
    c.fill_rect(6, 8, 17, 13, pk[3])
    c.stroke_rect(6, 8, 17, 13, st[0])
    c.fill_rect(8, 8, 15, 11, st[2])  # recessed brew bay
    c.hline(8, 15, 8, st[5])
    # Twin portafilters & pressure gauge
    c.set(10, 9, st[6])
    c.set(9, 9, ink[0])  # black handle
    c.set(13, 9, st[6])
    c.set(14, 9, ink[0])
    c.set(16, 9, yl[5])  # brass gauge
    # White espresso cups sitting on chrome drip grate
    c.set(10, 11, wh[6])
    c.set(13, 11, wh[6])
    c.hline(7, 16, 12, st[5])
    # Steam wand on right side
    c.vline(18, 9, 11, st[5])

    # 5. Countertop Prop 2 (Center-Left, x=22..32, y=3..14): Tiered Glass Cake Dome
    c.shadow_oval(27.0, 13.8, 4.8, 1.4, cr[2])
    # White porcelain pedestal stand (y=11..14)
    c.hline(25, 29, 14, kn[1])
    c.hline(26, 28, 13, wh[5])
    c.hline(23, 31, 12, kn[1])
    c.hline(22, 32, 11, wh[6])
    # Strawberry shortcake inside dome (x=24..30, y=7..10)
    c.fill_rect(24, 8, 30, 10, wh[5])
    c.hline(24, 30, 9, pk[4])  # strawberry jam layer
    c.hline(24, 30, 8, wh[6])
    c.set(25, 7, rd[3])
    c.set(27, 7, rd[3])
    c.set(29, 7, rd[3])
    # Clear glass cloche dome outline & specular gleam (y=4..10)
    c.hline(25, 29, 4, gl[5])
    c.set(27, 3, gl[6])  # glass knob finial
    c.vline(23, 6, 10, gl[5])
    c.vline(31, 6, 10, gl[4])
    c.set(24, 5, gl[6])
    c.set(30, 5, gl[4])
    c.set(25, 6, wh[6])  # diagonal glass highlight
    c.set(24, 7, wh[6])

    # 6. Countertop Prop 3 (Center-Right, x=36..47, y=2..14): Checkered Menu Stand
    c.shadow_rect(37, 13, 48, 14, cr[2])
    # Wooden/brass menu frame with 2px top thickness (x=36..46, y=2..13)
    c.fill_rect(36, 2, 46, 13, wd[1])
    c.hline(37, 45, 2, wd[5])  # 3/4 top edge thickness
    c.hline(37, 45, 3, wd[3])
    # Pastel pink & cream checkered header inside menu board (y=4..6)
    for my in range(4, 7):
        for mx in range(37, 46):
            chk = pk[4] if ((mx + my) % 2 == 0) else cr[6]
            c.set(mx, my, chk)
    # Dark menu body with pastel text lines & tiny heart (y=7..12)
    c.fill_rect(37, 7, 45, 12, ink[1])
    c.hline(38, 41, 8, pk[5])
    c.hline(38, 42, 10, cr[5])
    c.hline(38, 41, 11, yl[4])
    c.set(43, 8, rd[3])
    c.set(44, 8, rd[4])
    c.set(43, 9, rd[3])

    # 7. Countertop Prop 4 (Right, x=50..58, y=5..14): Pastel POS Terminal & Service Bell
    # Silver service call bell (x=49..50, y=12..13)
    c.hline(48, 50, 13, st[2])
    c.hline(48, 50, 12, yl[4])
    c.set(49, 11, yl[5])
    # Compact pastel-pink touchscreen register (x=52..58, y=6..13)
    _draw_top_plane(c, 52, 6, 58, 9, pk[0], pk[3], pk[4], pk[5], wh[6], pk[1])
    c.fill_rect(52, 9, 58, 13, wh[5])
    c.stroke_rect(52, 9, 58, 13, pk[0])
    c.fill_rect(53, 8, 57, 10, tl[4])  # glowing cyan POS screen
    c.set(54, 8, wh[6])
    c.hline(53, 57, 12, pk[3])

    c.save("jp-j10-maid-counter-bar")


# ==============================================================================
# 3. jp-j10-maid-live-stage (64x48, 4x3, Class A)
# Unmanned tiny pink-curtained maid-cafe corner stage with glowing heart
# backdrop, pink floor spotlights and ribboned microphone stand. NO people.
# ==============================================================================
def gen_maid_live_stage() -> None:
    c = Canvas(64, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    tl = P["teal"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    wd = P["cedar"]

    # 1. Ground Contact Shadow under raised corner stage & front mini stairs
    c.shadow_rect(2, 42, 62, 45, pv[0], pv[1])
    c.shadow_rect(24, 44, 39, 47, pv[0], pv[1])

    # 2. Class A Stage Proscenium Canopy Roof (x=4..59, y=2..9, 8px total: 6px top + bevel + eave)
    _draw_top_plane(c, 4, 2, 59, 9, pk[0], pk[3], pk[4], pk[5], wh[5], pk[1])
    # Cream inlay frame & lighting truss bar mounted on proscenium roof
    c.stroke_rect(7, 3, 56, 6, cr[5])
    c.hline(12, 51, 5, st[3])
    for lx in (15, 26, 37, 48):
        c.fill_rect(lx, 4, lx + 2, 5, kr[2])
        c.set(lx + 1, 5, yl[5])

    # 3. Stage Backdrop Wall & Velvet Curtains (x=5..58, y=10..30)
    # Deep burgundy/plum acoustic velvet back wall
    c.fill_rect(5, 10, 58, 30, mp[0])
    c.stroke_rect(5, 10, 58, 30, pk[0])
    # Subtle quilted diamond shimmer on dark stage wall
    for wy in range(13, 29, 4):
        for wx in range(15, 49, 4):
            c.set(wx + ((wy // 4) % 2) * 2, wy, mp[1])

    # Corner mini PA speakers under proscenium (left x=15..18, right x=45..48, y=12..16)
    for sx in (15, 45):
        c.fill_rect(sx, 12, sx + 3, 16, kr[1])
        c.stroke_rect(sx, 12, sx + 3, 16, kr[0])
        c.set(sx + 1, 13, st[4])
        c.set(sx + 2, 15, tl[4])

    # Glowing Concentric Neon Heart Backdrop (cx=31.5, cy=20)
    # Outer magenta-pink neon heart aura (width ~19, height ~14)
    heart_rows = [
        (13, [(25, 29), (34, 38)]),
        (14, [(23, 30), (33, 40)]),
        (15, [(22, 41)]),
        (16, [(22, 41)]),
        (17, [(22, 41)]),
        (18, [(23, 40)]),
        (19, [(24, 39)]),
        (20, [(25, 38)]),
        (21, [(26, 37)]),
        (22, [(27, 36)]),
        (23, [(28, 35)]),
        (24, [(29, 34)]),
        (25, [(30, 33)]),
        (26, [(31, 32)]),
    ]
    for hy, spans in heart_rows:
        for hx1, hx2 in spans:
            c.hline(hx1, hx2, hy, mp[2])
    # Bright neon pink tube outline & hot white/yellow inner heart
    for hy, spans in heart_rows:
        for hx1, hx2 in spans:
            c.set(hx1, hy, pk[4])
            c.set(hx2, hy, pk[4])
            if hy in (13, 25, 26):
                c.hline(hx1, hx2, hy, pk[5])
            elif hy == 14:
                c.set(hx1 + 1, hy, wh[6])
                c.set(hx2 - 1, hy, wh[6])
    # Inner glowing cream/white neon heart core
    inner_rows = [
        (16, [(26, 29), (34, 37)]),
        (17, [(25, 38)]),
        (18, [(26, 37)]),
        (19, [(27, 36)]),
        (20, [(28, 35)]),
        (21, [(29, 34)]),
        (22, [(30, 33)]),
        (23, [(31, 32)]),
    ]
    for hy, spans in inner_rows:
        for hx1, hx2 in spans:
            c.set(hx1, hy, wh[6])
            c.set(hx2, hy, wh[6])
            if hy in (16, 22, 23):
                c.hline(hx1, hx2, hy, pk[5])
    # Twinkling star sparkles around heart backdrop
    for sx, sy, col in ((20, 15, yl[5]), (43, 15, yl[5]), (19, 22, tl[5]), (44, 22, tl[5]), (31, 18, yl[5])):
        c.set(sx, sy, wh[6])
        c.set(sx - 1, sy, col)
        c.set(sx + 1, sy, col)

    # Draped Pastel-Pink Velvet Stage Curtains on Left (x=5..14) & Right (x=49..58)
    for side_x1, side_x2, tie_x in ((5, 14, 9), (49, 58, 54)):
        for y in range(10, 30):
            # Curtain narrows slightly at tie-back waist y=21..23
            inward = 2 if 20 <= y <= 24 else (1 if y > 24 else 0)
            lx1 = side_x1 if side_x1 == 5 else side_x1 + inward
            lx2 = side_x2 - inward if side_x1 == 5 else side_x2
            for x in range(lx1, lx2 + 1):
                if x in (lx1, lx2):
                    c.set(x, y, pk[0])
                else:
                    pleat = (x - lx1) % 3
                    col = pk[5] if pleat == 0 else (pk[4] if pleat == 1 else pk[2])
                    c.set(x, y, col)
        # Golden/crimson ribbon tie-back sash at y=22
        c.hline(side_x1 + 1, side_x2 - 1, 22, rd[3])
        c.set(tie_x, 22, yl[5])
        c.set(tie_x, 23, rd[2])

    # Scalloped Cream & Crimson Pelmet Valance Across Top of Stage Opening (y=9..12)
    for x in range(5, 59):
        wave = 12 if ((x // 3) % 2 == 0) else 11
        c.vline(x, 9, wave - 1, cr[5] if (x % 3 != 0) else cr[4])
        c.set(x, wave, yl[4])
        c.set(x, 9, wh[6])
    for bx in (14, 31, 49):
        _draw_mini_bow(c, bx, 10, rd[3], rd[4], rd[1])

    # 4. Raised 3/4 Stage Platform Deck (x=3..60, y=29..37 top plane, y=38..43 front riser)
    # 8px deep 3/4 glossy pastel-checkered wooden stage floor (y=29..36)
    c.hline(3, 60, 29, pk[0])
    for y in range(30, 37):
        c.set(3, y, pk[0])
        c.set(60, y, pk[0])
        for x in range(4, 60):
            tile_chk = (((x - 4) // 5) + ((y - 30) // 3)) % 2 == 0
            if tile_chk:
                col = cr[6] if (20 <= x <= 43 and y <= 33) else cr[5]
            else:
                col = pk[5] if (20 <= x <= 43 and y <= 33) else pk[4]
            c.set(x, y, col)

    # 1px gold/white stage front lip highlight (y=37) + overhang shadow (y=38)
    c.set(3, 37, pk[0])
    c.set(60, 37, pk[0])
    c.hline(4, 59, 37, wh[6])
    c.hline(4, 59, 38, pk[1])
    c.set(3, 38, pk[0])
    c.set(60, 38, pk[0])

    # Stage front riser apron (y=39..43) with pastel panels & fairy LEDs
    c.fill_rect(3, 39, 60, 43, pk[2])
    c.stroke_rect(3, 39, 60, 43, pk[0])
    for lx in range(7, 58, 5):
        if not (24 <= lx <= 39):
            c.set(lx, 41, yl[5])
            c.set(lx + 1, 41, pk[5])

    # Center 2-Step Mini Stage Staircase (x=25..38, y=37..45) in 3/4 view
    # Upper step tread (y=37..39) + front riser (y=40)
    _draw_top_plane(c, 25, 37, 38, 40, pk[0], cr[4], cr[5], cr[6], wh[6], pk[1])
    # Lower step tread (y=41..43) + front riser (y=44..45)
    _draw_top_plane(c, 24, 41, 39, 44, pk[0], pk[3], pk[4], pk[5], wh[6], pk[1])
    c.hline(24, 39, 45, pk[0])

    # 5. Four Pink Floor Spotlights Along Front Stage Edge (x=9, 18, 45, 54)
    for fx in (8, 17, 44, 53):
        c.fill_rect(fx, 34, fx + 3, 36, kr[2])
        c.hline(fx, fx + 3, 34, pk[5])  # glowing pink lens angled toward stage
        c.set(fx + 1, 34, wh[6])
        c.set(fx + 1, 33, pk[5])  # soft floor light pool

    # 6. Unmanned Center Ribboned Microphone Stand (cx=31..32, y=20..34)
    # 1px dark backdrop separation halo around mic head & bow so it pops cleanly against neon heart
    c.fill_rect(29, 19, 33, 22, mp[0])
    c.fill_rect(28, 23, 34, 26, mp[0])
    # Round weighted chrome base on stage deck (y=33..34)
    c.hline(29, 34, 34, st[1])
    c.hline(30, 33, 33, st[5])
    # Vertical chrome mic stand pole
    c.vline(31, 21, 33, st[6])
    c.vline(32, 21, 33, st[2])
    # Cute fluttering crimson & gold-tipped ribbon bow tied on mic stand (y=23..26)
    _draw_mini_bow(c, 31, 24, rd[3], yl[5], rd[1])
    c.set(30, 26, rd[4])
    c.set(33, 26, rd[3])
    # Silver dynamic microphone capsule angled slightly up-left (y=20..21)
    c.fill_rect(30, 20, 32, 21, wh[6])
    c.set(32, 21, st[4])

    c.save("jp-j10-maid-live-stage")


# ==============================================================================
# 4. jp-j10-maid-cake-showcase (48x32, 3x2, Class B)
# Refrigerated glass bakery showcase displaying bear-shaped pancakes,
# rainbow parfaits, strawberry shortcakes and pastel macarons.
# ==============================================================================
def gen_maid_cake_showcase() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gl = P["glass"]
    cw = P["coolwhite"]
    st = P["steel"]
    pv = P["pavement"]
    wd = P["wood"]

    # 1. Ground Contact Shadow
    c.shadow_rect(2, 28, 46, 30, pv[0], pv[1])

    # 2. 3/4 Top Glass & Brass Showcase Roof Plane (x=3..44, y=4..10, 7px total)
    _draw_top_plane(c, 3, 4, 44, 10, gl[1], gl[4], gl[5], gl[6], wh[6], gl[2])
    # Cream/brass frame molding around top glass + cute pink lace runner & napkin box on top
    c.stroke_rect(3, 4, 44, 8, yl[3])
    c.hline(4, 43, 5, wh[6])
    # Diagonal specular shine on top glass
    c.line(8, 7, 11, 5, wh[6])
    c.line(33, 7, 36, 5, wh[6])
    # Small pink pastry tongs tray & POP card resting on top of showcase (x=18..28, y=3..7)
    c.fill_rect(18, 5, 28, 7, pk[4])
    c.hline(18, 28, 5, pk[5])
    c.fill_rect(21, 2, 25, 5, cr[6])
    c.stroke_rect(21, 2, 25, 5, pk[2])
    c.set(23, 3, rd[3])  # tiny heart on POP card

    # 3. Illuminated Refrigerated Glass Display Chamber (x=3..44, y=10..21)
    c.fill_rect(3, 10, 44, 21, gl[2])
    c.stroke_rect(3, 10, 44, 21, gl[0])
    # Warm LED interior ceiling strip (y=10) & middle glass shelf (y=16) & bottom tray deck (y=21)
    c.hline(4, 43, 10, wh[6])
    c.hline(4, 43, 16, gl[6])
    c.hline(4, 43, 21, cw[5])

    # --- Upper Shelf Desserts (y=11..15) ---
    # (A) Bear-shaped pancakes on two white plates (x=6..15, y=12..15)
    for bx in (7, 12):
        c.hline(bx - 1, bx + 2, 15, wh[6])  # plate
        # Cute bear ears + round golden pancake face
        c.set(bx - 1, 12, or_[4])
        c.set(bx + 2, 12, or_[4])
        c.fill_rect(bx - 1, 13, bx + 2, 14, or_[4])
        c.hline(bx, bx + 1, 13, yl[4])  # butter pat / snout highlight
        c.set(bx - 1, 13, wd[1])  # tiny choco eye
        c.set(bx + 2, 13, wd[1])

    # (B) Three Rainbow Parfaits in Tall Cups (x=18..28, y=11..15)
    for px, top_c in ((19, pk[4]), (23, tl[5]), (27, yl[4])):
        c.set(px, 15, gl[5])  # cup stem
        c.hline(px - 1, px + 1, 14, pk[4])  # pink layer
        c.hline(px - 1, px + 1, 13, yl[4])  # yellow layer
        c.hline(px - 1, px + 1, 12, tl[5])  # mint/cyan layer
        c.set(px, 11, wh[6])  # cream peak
        c.set(px + 1, 11, top_c)

    # (C) Strawberry Shortcakes & Whole Berry Gateau (x=31..42, y=12..15)
    # Triangular slices (x=31..35)
    for sx in (31, 34):
        c.fill_rect(sx, 13, sx + 1, 15, wh[6])
        c.hline(sx, sx + 1, 14, pk[4])
        c.set(sx, 12, rd[3])
    # Whole round strawberry cream cake (x=37..42, y=12..15)
    c.fill_rect(37, 13, 42, 15, wh[6])
    c.hline(37, 42, 14, pk[3])
    c.vline(42, 13, 15, wh[4])
    for rx in (38, 40, 41):
        c.set(rx, 12, rd[3])

    # --- Lower Shelf Desserts (y=17..20): Pastel Macarons & Custard Puddings ---
    # Neat bakery tray of colorful pastel macarons (x=6..27, y=18..20)
    macaron_cols = [pk[4], tl[5], yl[4], cr[6], pk[5], P["green"][4], or_[5]]
    for idx, mcol in enumerate(macaron_cols):
        mx = 6 + idx * 3
        c.hline(mx, mx + 1, 20, wh[5])  # tray liner
        c.hline(mx, mx + 1, 18, mcol)
        c.hline(mx, mx + 1, 19, wh[6])  # cream filling line

    # Caramel custard puddings & berry tarts on right (x=29..42, y=18..20)
    for px in (30, 34):
        c.hline(px, px + 2, 20, wh[6])
        c.hline(px, px + 2, 19, yl[4])
        c.hline(px, px + 2, 18, wd[2])  # caramel glaze
        c.set(px + 1, 17, wh[6])
    # Berry tartlets (x=38..42)
    c.fill_rect(38, 19, 42, 20, or_[4])
    c.set(39, 18, rd[3])
    c.set(41, 18, P["blue"][4])

    # Vertical silver mullion & crisp diagonal glass reflections over chamber
    c.vline(4, 11, 20, gl[5])
    c.vline(43, 11, 20, gl[4])
    c.vline(24, 11, 20, gl[4])  # center sliding glass seam
    c.line(7, 14, 9, 12, wh[6])
    c.line(36, 19, 38, 17, wh[6])

    # 4. Pastel-Pink Scalloped Refrigerated Base Cabinet (x=3..44, y=22..28)
    c.fill_rect(3, 22, 44, 28, pk[3])
    c.stroke_rect(3, 22, 44, 28, pk[0])
    # Scalloped cream lace trim at y=22
    for x in range(4, 44):
        c.set(x, 22, wh[6] if (x % 2 == 0) else cr[5])
        if x % 3 == 0:
            c.set(x, 23, cr[5])
    # Recessed cream panel on left + digital chiller vent on right (y=24..27)
    c.fill_rect(6, 24, 30, 26, cr[5])
    c.hline(6, 30, 24, wh[6])
    _draw_mini_bow(c, 18, 25, rd[3], rd[4], rd[1])
    # Chiller louver & cyan digital temp display (x=33..41, y=24..26)
    c.fill_rect(33, 24, 41, 26, st[2])
    c.set(34, 25, tl[5])
    c.set(35, 25, tl[5])
    c.hline(37, 40, 25, st[4])
    # Dark steel plinth at y=28
    c.hline(4, 43, 28, st[1])

    c.save("jp-j10-maid-cake-showcase")


# ==============================================================================
# 5. jp-j10-maid-cheki-wall (48x32, 3x2, Class A)
# Pink-framed velvet corkboard pinned with colorful decorated instant cheki
# photo cards, ribbons and fairy lights.
# ==============================================================================
def gen_maid_cheki_wall() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    pv = P["pavement"]
    wd = P["cedar"]

    # 1. Wall/Floor Projection Shadow behind deep shadowbox board
    c.shadow_rect(4, 27, 46, 30, pv[0], pv[1])

    # 2. Class A 7px-Deep 3/4 Shadowbox Cabinet Top Plane (x=2..45, y=2..8)
    _draw_top_plane(c, 2, 2, 45, 8, pk[0], pk[3], pk[4], pk[5], wh[5], pk[1])
    # Cream lace inlay stripe & brass wall-mount brackets on top surface
    c.hline(5, 42, 4, cr[6])
    for bx in (10, 35):
        c.fill_rect(bx, 3, bx + 2, 5, yl[3])
        c.set(bx + 1, 3, yl[5])
    # Twin crimson ribbon bows perched on top corners of the frame
    _draw_mini_bow(c, 6, 7, rd[3], rd[4], rd[1])
    _draw_mini_bow(c, 41, 7, rd[3], rd[4], rd[1])

    # 3. Framed Velvet & Cork Cheki Display Board Face (x=2..45, y=9..28)
    c.fill_rect(2, 9, 45, 28, pk[4])
    c.stroke_rect(2, 9, 45, 28, pk[0])
    # Inner cream beaded molding (x=4..43, y=10..27)
    c.stroke_rect(4, 10, 43, 27, cr[6])
    c.hline(5, 42, 27, cr[4])

    # Rich plum-velvet & warm cork interior backing (x=5..42, y=11..26)
    for y in range(11, 27):
        for x in range(5, 43):
            col = mp[1] if ((x + y * 3) % 5 != 0) else mp[2]
            if y == 11:
                col = mp[0]  # recessed inner top shadow
            c.set(x, y, col)

    # 4. Draped Glowing Golden Fairy-Light Garland Across Top (y=11..13)
    wire_y = [11, 12, 13, 13, 12, 11, 12, 13, 13, 12, 11, 12, 13, 13, 12, 11]
    for i, wy in enumerate(wire_y):
        wx = 6 + i * 2
        if wx <= 41:
            c.set(wx, wy, wd[3])
            if i % 2 == 1:
                c.set(wx, wy, wh[6])
                c.set(wx + 1, wy, yl[5])

    # 5. Eight Decorated Instant Cheki Polaroid Cards (2 rows x 4 cols, NO realistic humans!)
    # Each cheki card is 6x6px white Polaroid frame (thick 2px bottom margin) + cute deco motif
    cheki_specs = [
        # (x, y, bg_col, motif_col, deco_col)
        (7, 13, pk[3], wh[6], yl[5]),    # white heart deco
        (16, 14, tl[3], yl[5], pk[4]),   # star wand motif
        (25, 13, bl[2], pk[5], tl[5]),   # neon ribbon crown
        (34, 14, cr[4], rd[3], pk[4]),   # strawberry shortcake polaroid
        (8, 20, yl[3], rd[3], pk[5]),    # ketchup-heart omurice polaroid
        (17, 20, pk[2], tl[5], yl[5]),   # glowing penlight X-cross
        (26, 20, gr[2], wh[6], pk[4]),   # melon-float parfait polaroid
        (35, 20, mp[2], yl[5], tl[5]),   # cat-ear ribbon silhouette badge
    ]
    for cx, cy, bg_c, fg_c, dc_c in cheki_specs:
        # 1px drop shadow on velvet
        c.hline(cx + 1, cx + 6, cy + 6, mp[0])
        c.vline(cx + 6, cy + 1, cy + 6, mp[0])
        # White instant-film Polaroid card (6x6)
        c.fill_rect(cx, cy, cx + 5, cy + 5, wh[6])
        c.hline(cx, cx + 5, cy + 5, wh[4])  # bottom edge shading
        # Inner photo square (4x3: cx+1..cx+4, cy+1..cy+3)
        c.fill_rect(cx + 1, cy + 1, cx + 4, cy + 3, bg_c)
        # Cute non-human icon inside photo + marker doodle on white bottom margin
        c.set(cx + 2, cy + 2, fg_c)
        c.set(cx + 3, cy + 2, fg_c)
        c.set(cx + 2, cy + 1, dc_c)
        c.set(cx + 1, cy + 4, dc_c)  # deco marker scribble on Polaroid border
        c.set(cx + 4, cy + 4, pk[4])
        # Tiny gold/pink pushpin at top center
        c.set(cx + 2, cy, yl[5])

    # Tiny ribbon stickers between cheki cards
    c.set(14, 17, pk[5])
    c.set(15, 17, rd[3])
    c.set(32, 18, tl[5])
    c.set(23, 17, yl[5])

    c.save("jp-j10-maid-cheki-wall")


# ==============================================================================
# 6. jp-j10-maid-easel-menu (32x48, 2x3, Class A)
# Cute heart-topped pink wooden A-frame sidewalk signboard showing illustrated
# omurice, parfait and menu chart.
# ==============================================================================
def gen_maid_easel_menu() -> None:
    c = Canvas(32, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gl = P["glass"]
    ink = P["ink"]
    pv = P["pavement"]
    wd = P["cedar"]

    # 1. Ground Contact Shadow spanning front legs and rear A-frame support legs
    c.shadow_rect(4, 39, 28, 45, pv[0], pv[1])

    # 2. Rear A-Frame Support Legs & Brass Spreader Hinge (3/4 depth offset behind front board!)
    # Rear legs visible slightly inset & ending at y=40 (darker pink-wood shade)
    c.fill_rect(8, 36, 10, 40, pk[1])
    c.vline(8, 36, 40, pk[0])
    c.fill_rect(21, 36, 23, 40, pk[1])
    c.vline(23, 36, 40, pk[0])
    # Brass folding chain between front & rear legs
    c.hline(7, 9, 38, yl[4])
    c.hline(22, 24, 38, yl[4])

    # 3. Class A 3/4 Sculpted Heart Crest & Hinged Signboard Top Cap (x=5..26, y=2..11)
    # 5px-deep 3/4 wooden hinged gable cap (x=5..26, y=6..11)
    _draw_top_plane(c, 5, 6, 26, 11, pk[0], pk[3], pk[4], pk[5], wh[5], pk[1])
    # Brass top hinge plates
    c.hline(8, 10, 7, yl[4])
    c.hline(21, 23, 7, yl[4])

    # Sculpted 3D Heart Crest Finial Rising from Top Center (x=11..20, y=2..7)
    # 3/4 heart top thickness highlight + crimson/pink heart face
    c.hline(12, 14, 2, rd[0])
    c.hline(17, 19, 2, rd[0])
    c.hline(12, 14, 3, pk[5])  # top thickness highlight
    c.hline(17, 19, 3, pk[5])
    c.set(11, 3, rd[0])
    c.set(15, 3, rd[0])
    c.set(16, 3, rd[0])
    c.set(20, 3, rd[0])
    c.hline(12, 19, 4, rd[3])
    c.set(11, 4, rd[0])
    c.set(20, 4, rd[0])
    c.set(13, 4, wh[6])  # heart specular gleam
    c.hline(13, 18, 5, rd[3])
    c.set(12, 5, rd[0])
    c.set(19, 5, rd[0])
    c.hline(14, 17, 6, rd[2])
    c.hline(15, 16, 7, rd[1])

    # 4. Pastel-Pink Framed Menu Signboard Face (x=5..26, y=12..34)
    c.fill_rect(5, 12, 26, 34, pk[4])
    c.stroke_rect(5, 12, 26, 34, pk[0])
    # White lace-dot inner frame trim
    c.stroke_rect(6, 12, 25, 33, cr[6])
    for dy in range(13, 33, 3):
        c.set(6, dy, pk[3])
        c.set(25, dy, pk[3])

    # Dark Slate Chalkboard Menu Interior (x=7..24, y=13..32)
    c.fill_rect(7, 13, 24, 32, ink[0])
    # Top pastel ribbon banner inside chalkboard ("MAID CAFE" color blocks, y=14..16)
    c.hline(8, 23, 14, pk[4])
    c.hline(9, 22, 15, wh[6])
    c.set(11, 15, rd[3])
    c.set(15, 15, rd[3])
    c.set(20, 15, rd[3])

    # Left Chalk Illustration: Golden Omurice with Red Ketchup Heart (x=8..15, y=18..23)
    c.hline(9, 14, 23, wh[5])  # white oval dish
    c.fill_rect(9, 20, 14, 22, yl[4])  # yellow omelette
    c.hline(10, 13, 19, yl[5])
    # Red ketchup heart on omurice
    c.set(11, 20, rd[3])
    c.set(12, 20, rd[3])
    c.set(11, 21, rd[2])
    c.set(12, 21, rd[4])

    # Right Chalk Illustration: Tall Pink Strawberry Parfait (x=18..22, y=17..24)
    c.hline(19, 21, 24, gl[5])  # glass base
    c.set(20, 23, gl[6])
    c.hline(19, 21, 22, pk[4])
    c.hline(18, 22, 21, wh[6])
    c.hline(18, 22, 20, pk[5])
    c.hline(19, 21, 19, wh[6])
    c.set(20, 18, rd[3])  # berry on top
    c.set(22, 17, wd[5])  # wafer straw

    # Neat Menu Chart Lines & Price Dots Below Illustrations (y=26..31)
    c.hline(8, 16, 26, cr[6])
    c.hline(19, 22, 26, yl[5])
    c.hline(8, 15, 28, pk[5])
    c.hline(19, 22, 28, yl[5])
    c.hline(8, 17, 30, tl[5])
    c.hline(19, 22, 30, yl[5])

    # 5. Protruding 3/4 Chalk & Takeaway Flyer Ledge at Bottom of Board (x=4..27, y=34..37)
    _draw_top_plane(c, 4, 34, 27, 37, pk[0], cr[4], cr[5], cr[6], wh[6], pk[1])
    # Tiny stack of pink maid-cafe takeaway flyers & white chalk stick on ledge
    c.fill_rect(8, 33, 12, 35, pk[5])
    c.set(10, 34, rd[3])
    c.hline(19, 21, 35, wh[6])

    # 6. Front A-Frame Pastel-Pink Wooden Legs Reaching Sidewalk (y=38..44)
    c.fill_rect(5, 38, 7, 44, pk[4])
    c.vline(5, 38, 44, pk[0])
    c.vline(7, 38, 44, pk[0])
    c.hline(5, 7, 44, pk[0])
    c.set(6, 43, wh[5])  # white foot cap

    c.fill_rect(24, 38, 26, 44, pk[3])
    c.vline(24, 38, 44, pk[0])
    c.vline(26, 38, 44, pk[0])
    c.hline(24, 26, 44, pk[0])
    c.set(25, 43, cr[5])

    c.save("jp-j10-maid-easel-menu")


# ==============================================================================
# 7. jp-j10-maid-velvet-sofa (48x32, 3x2, Class B)
# Plush tufted pastel-pink Victorian-style cafe booth sofa with cream lace
# trim and heart cushion. NO people.
# ==============================================================================
def gen_maid_velvet_sofa() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(3, 27, 45, 30, pv[0], pv[1])

    # 2. Carved Cream-and-Gold Victorian Crest Rail with 4px 3/4 Curved Top Thickness (y=2..8)
    # Scalloped double-humped Victorian sofa back silhouette
    for x in range(5, 43):
        top_y = 4
        if 10 <= x <= 19 or 28 <= x <= 37:
            top_y = 3
        elif 21 <= x <= 26:
            top_y = 2  # center cameo crest peak
        c.set(x, top_y, kn[0])
        c.set(x, top_y + 1, wh[6])  # 3/4 top thickness highlight
        c.set(x, top_y + 2, cr[5])  # 3/4 top plane depth
        c.set(x, top_y + 3, yl[4] if (x % 3 == 0) else cr[4])  # gilt molding line
    c.vline(4, 5, 11, kn[0])
    c.vline(43, 5, 11, kn[0])

    # Center crimson heart cameo set into the top Victorian crest (x=22..25, y=3..6)
    c.fill_rect(22, 3, 25, 5, rd[3])
    c.set(22, 3, rd[4])
    c.hline(23, 24, 6, rd[2])

    # 3. Plush Diamond-Tufted Pastel-Pink Velvet Backrest (x=5..42, y=7..15)
    for y in range(7, 16):
        for x in range(5, 43):
            if c.get(x, y) == TRANSPARENT or y >= 7:
                # Soft curved gradient top-left to bottom-right
                base = pk[4] if (x + y < 38) else pk[3]
                if y == 7:
                    base = pk[5]
                elif y == 15:
                    base = pk[2]
                c.set(x, y, base)
    # Re-stamp center cameo tip over y=6..7 cleanly
    c.hline(22, 25, 6, cr[5])
    c.hline(23, 24, 5, rd[2])

    # Diamond quilting lines & pearl button tufts across backrest (y=8..14)
    for ty in (9, 12):
        offset = 0 if ty == 9 else 3
        for tx in range(8 + offset, 41, 6):
            c.set(tx, ty, pk[1])       # deep tuft dimple
            c.set(tx, ty - 1, wh[6])   # pearl button highlight
            c.set(tx - 1, ty + 1, pk[2])
            c.set(tx + 1, ty + 1, pk[2])
            c.set(tx, ty + 1, pk[5])   # plush puff below button

    # 4. Left (x=3..8) & Right (x=39..44) Rolled Velvet Armrests with 5px 3/4 Top Planes (y=11..23)
    for ax1, ax2 in ((3, 8), (39, 44)):
        # 5px 3/4 top surface of rolled armrest (y=11..15)
        _draw_top_plane(c, ax1, 11, ax2, 16, pk[0], pk[2], pk[3], pk[4], pk[5], pk[1])
        # Front scroll bolster face of armrest (y=17..23)
        c.fill_rect(ax1, 17, ax2, 23, pk[3])
        c.stroke_rect(ax1, 17, ax2, 23, pk[0])
        # Cream spiral scroll medallion on front of armrest
        c.fill_rect(ax1 + 1, 18, ax2 - 1, 21, cr[5])
        c.set(ax1 + 2, 19, wh[6])
        c.set(ax1 + 3, 20, pk[3])

    # 5. Deep 7px 3/4 Velvet Seat Cushion Top Plane (x=9..38, y=15..21)
    c.hline(9, 38, 15, pk[1])
    for y in range(16, 22):
        for x in range(9, 39):
            is_seam = x in (23, 24)
            if is_seam:
                col = pk[2] if x == 23 else pk[4]
            else:
                col = pk[5] if (x + (y - 16) * 2 < 34) else pk[4]
            c.set(x, y, col)
    # Front cushion piping highlight (y=21)
    c.hline(9, 38, 21, wh[5])
    c.set(23, 21, pk[3])

    # 6. Cute Ruffled Crimson Heart Cushion & Cream Ribbon Bolster on Seat (NO people!)
    # Heart throw pillow angled on left cushion (cx=15, cy=16)
    _draw_heart_5x5(c, 15, 16, rd[3], rd[4], wh[6])
    # Cream & pink ribbon bolster pillow on right cushion (x=30..36, y=15..18)
    c.fill_rect(30, 15, 36, 18, cr[6])
    c.stroke_rect(30, 15, 36, 18, kn[1])
    c.vline(33, 15, 18, pk[4])
    c.set(33, 16, rd[3])

    # 7. Frilly Cream Scalloped Lace Trim Skirt & Carved Cabriole Feet (y=22..29)
    for x in range(4, 44):
        c.set(x, 22, wh[6] if x < 34 else wh[5])
        wave = 24 if ((x // 2) % 2 == 0) else 23
        c.vline(x, 23, wave, cr[5] if x < 34 else cr[4])
        c.set(x, wave + 1, pk[1])
    # Pink upholstered base rail (y=25..26)
    c.hline(4, 43, 25, pk[2])
    c.hline(4, 43, 26, pk[0])
    c.set(3, 24, pk[0])
    c.set(44, 24, pk[0])

    # Four carved cream-and-gold Victorian cabriole legs (y=26..29)
    for lx in (5, 16, 30, 40):
        c.fill_rect(lx, 26, lx + 2, 29, cr[5])
        c.vline(lx, 26, 29, kn[0])
        c.vline(lx + 2, 26, 29, kn[0])
        c.set(lx + 1, 27, yl[4])
        c.set(lx + 1, 29, kn[0])

    c.save("jp-j10-maid-velvet-sofa")


# ==============================================================================
# 8. jp-j10-maid-ribbon-arch (64x48, 4x3, Class A)
# Ornate cream-and-pink decorative indoor entryway arch trimmed with crimson
# ribbons, roses and tiny glowing chandelier. Open walkthrough center, NO people.
# ==============================================================================
def gen_maid_ribbon_arch() -> None:
    c = Canvas(64, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    fl = P["foliage"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Separate Ground Contact Shadows ONLY under Left & Right Column Bases
    # (Center walkthrough x=20..43, y=22..47 remains 100% transparent & open!)
    c.shadow_rect(3, 42, 19, 46, pv[0], pv[1])
    c.shadow_rect(44, 42, 60, 46, pv[0], pv[1])

    # 2. Class A 8px-Deep 3/4 Classical Entablature Roof Plane (x=3..60, y=2..9)
    _draw_top_plane(c, 3, 2, 60, 9, kn[0], cr[3], cr[4], cr[5], wh[6], kn[1])
    # Pastel-pink decorative rooftop coffer band on the 3/4 top surface
    c.fill_rect(7, 4, 56, 6, pk[4])
    c.hline(7, 56, 4, pk[5])
    c.stroke_rect(6, 3, 57, 7, cr[6])

    # 3. Left (x=5..17) & Right (x=46..58) Cream-and-Pink Columns (y=10..44)
    for col_x1, col_x2 in ((5, 17), (46, 58)):
        # Upper frieze capital (y=10..13)
        c.fill_rect(col_x1 - 1, 10, col_x2 + 1, 13, cr[5])
        c.stroke_rect(col_x1 - 1, 10, col_x2 + 1, 13, kn[0])
        c.hline(col_x1, col_x2, 11, wh[6])
        c.hline(col_x1, col_x2, 12, pk[4])

        # Fluted cream-and-white column shaft (y=14..35)
        for y in range(14, 36):
            for x in range(col_x1, col_x2 + 1):
                if x in (col_x1, col_x2):
                    c.set(x, y, kn[0])
                else:
                    dx = x - col_x1
                    if dx in (1, 2):
                        col = wh[6]
                    elif dx in (4, 7, 10):
                        col = kn[2]  # vertical fluting groove
                    elif dx >= 9:
                        col = cr[4]
                    else:
                        col = cr[6]
                    c.set(x, y, col)

        # Diagonal crimson satin ribbon spiralling around column shaft
        for ry_base in (18, 26, 32):
            for dx in range(1, 12):
                ry = ry_base + (dx // 3) - 1
                if 14 <= ry <= 35:
                    c.set(col_x1 + dx, ry, rd[3] if dx < 8 else rd[2])
                    c.set(col_x1 + dx, ry - 1, rd[4] if dx < 6 else rd[3])

        # Big crimson satin bow + pink rose bouquet mounted on column upper chest (y=15..19)
        mid_cx = (col_x1 + col_x2) // 2
        _draw_mini_bow(c, mid_cx, 16, rd[3], rd[4], rd[1])
        c.set(mid_cx - 2, 18, fl[4])
        c.set(mid_cx + 2, 18, fl[3])
        c.set(mid_cx - 1, 18, pk[5])
        c.set(mid_cx + 1, 18, pk[4])

        # 3/4 Stepped Pedestal Base Plinth (x=col_x1-1..col_x2+1, y=36..44)
        _draw_top_plane(c, col_x1 - 1, 36, col_x2 + 1, 39, kn[0], cr[4], cr[5], cr[6], wh[6], kn[1])
        c.fill_rect(col_x1 - 1, 40, col_x2 + 1, 44, pk[3])
        c.stroke_rect(col_x1 - 1, 40, col_x2 + 1, 44, kn[0])
        c.fill_rect(col_x1 + 1, 41, col_x2 - 1, 43, cr[5])
        c.hline(col_x1 + 1, col_x2 - 1, 41, wh[6])

    # 4. Ornate Arched Header Spandrel Across Walkthrough Top (x=18..45, y=10..21)
    # Arch curve profile: y_arch(x) rises smoothly from y=20 at columns to y=13 at center
    for x in range(18, 46):
        dist = abs(x - 31.5)  # 0.5 .. 13.5
        arch_bottom = int(13.0 + (dist / 13.5) ** 2 * 7.5)
        for y in range(10, arch_bottom + 1):
            if y == arch_bottom:
                c.set(x, y, kn[0])
            elif y == arch_bottom - 1:
                c.set(x, y, wh[6])  # scalloped white lace arch rim
            elif y == 10:
                c.set(x, y, pk[1])
            else:
                c.set(x, y, pk[4] if (x + y < 52) else pk[3])
        # Tiny lace scallops along underside of arch curve
        if x % 2 == 0 and arch_bottom < 21:
            c.set(x, arch_bottom + 1, cr[6])

    # Climbing Rose Garland & Green Leaves Along the Arch Spandrels
    rose_spots = [
        (19, 16, rd[3], pk[5]),
        (22, 13, pk[4], wh[6]),
        (25, 11, rd[3], rd[4]),
        (38, 11, rd[3], rd[4]),
        (41, 13, pk[4], wh[6]),
        (44, 16, rd[3], pk[5]),
    ]
    for rx, ry, rc1, rc2 in rose_spots:
        c.set(rx - 1, ry, fl[4])
        c.set(rx + 1, ry + 1, fl[3])
        c.set(rx, ry - 1, fl[5])
        c.fill_rect(rx, ry, rx + 1, ry + 1, rc1)
        c.set(rx, ry, rc2)

    # Grand Center Crimson Ribbon Bow & Heart Crest Keystoned at Arch Apex (cx=31..32, y=7..13)
    for dx in (-4, -3, -2, 2, 3, 4):
        c.fill_rect(31 + dx, 8, 32 + dx, 11, rd[3] if dx < 0 else rd[2])
        c.set(31 + dx, 8, rd[4])
    _draw_heart_5x5(c, 31, 10, pk[5], wh[6], rd[1])
    # Ribbon tails fluttering at sides of keystone
    c.set(28, 12, rd[3])
    c.set(27, 13, rd[2])
    c.set(35, 12, rd[2])
    c.set(36, 13, rd[1])

    # 5. Tiny Glowing Crystal & Gold Mini-Chandelier Hanging Cleanly Below Arch Apex (x=28..35, y=14..22)
    # (Leaves y=23..47 completely open walkthrough space!)
    c.vline(31, 14, 17, yl[4])
    c.vline(32, 14, 17, yl[3])
    # Golden chandelier arms (y=19)
    c.hline(28, 35, 19, yl[4])
    c.hline(30, 33, 18, yl[5])
    # Three glowing candle bulbs (x=28, 31, 35)
    for cx_b in (28, 31, 35):
        c.set(cx_b, 18, yl[5])
        c.set(cx_b, 17, wh[6])
    # Sparkling crystal prism droplets
    c.set(29, 20, gl[6])
    c.set(34, 20, gl[6])
    c.set(31, 20, wh[6])
    c.set(32, 20, gl[5])
    c.set(31, 21, gl[6])
    c.set(32, 21, wh[6])
    c.set(31, 22, gl[5])

    c.save("jp-j10-maid-ribbon-arch")


# ==============================================================================
# 9. jp-j10-maid-merch-shelf (48x48, 3x3, Class A)
# White scalloped boutique shelf holding ribboned photo albums, acrylic stands,
# glowing lightsticks and gift tins.
# ==============================================================================
def gen_maid_merch_shelf() -> None:
    c = Canvas(48, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # 2. Class A 7px-Deep 3/4 White Boutique Cabinet Top Plane (x=4..43, y=2..8)
    _draw_top_plane(c, 4, 2, 43, 8, kn[0], wh[3], wh[5], wh[6], wh[6], kn[1])
    # Pastel-pink decorative inlay rectangle on top roof plane
    c.stroke_rect(7, 3, 40, 6, pk[4])
    c.hline(8, 39, 4, pk[5])

    # 3. Boutique Shelf Body & Scalloped Valance Header (x=4..43, y=9..44)
    c.fill_rect(4, 9, 43, 43, wh[5])
    c.stroke_rect(4, 9, 43, 43, kn[0])
    # Side vertical frame stiles (3px wide each: x=4..6 and x=41..43)
    c.fill_rect(5, 9, 6, 42, wh[6])
    c.fill_rect(41, 9, 42, 42, wh[4])

    # Deep plum-pink illuminated interior recess (x=7..40, y=11..40)
    c.fill_rect(7, 11, 40, 40, mp[0])

    # Scalloped White & Pink Boutique Valance Header (y=9..12) + Center Crimson Bow
    for x in range(5, 43):
        c.set(x, 9, pk[4])
        c.set(x, 10, wh[6])
        if 7 <= x <= 40 and (x % 3 != 0):
            c.set(x, 11, cr[6])
            c.set(x, 12, mp[1])
    _draw_mini_bow(c, 23, 10, rd[3], rd[4], rd[1])

    # Three Horizontal 2px Boutique Shelf Planks (y=20..21, y=30..31, y=40..41)
    for sy in (20, 30, 40):
        c.hline(7, 40, sy, wh[6])
        c.hline(7, 40, sy + 1, kn[2])
        if sy < 40:
            c.hline(7, 40, sy + 2, mp[1])  # under-shelf LED strip glow

    # --- Shelf 1 (Top, y=13..19): Ribboned Cheki Photo Albums & Bromide Folders ---
    # Upright pastel spine binders (x=8..23)
    album_cols = [
        (8, 10, pk[4], pk[5], rd[3]),
        (11, 13, cr[5], wh[6], pk[4]),
        (14, 16, tl[4], tl[5], yl[5]),
        (17, 19, pk[3], pk[4], wh[6]),
        (20, 22, bl[4], bl[5], pk[5]),
    ]
    for ax1, ax2, main_c, hi_c, rib_c in album_cols:
        c.fill_rect(ax1, 13, ax2, 19, main_c)
        c.vline(ax1, 13, 19, hi_c)
        c.hline(ax1, ax2, 16, rib_c)  # ribbon band across spine
        c.set(ax1 + 1, 14, wh[6])

    # Front-facing Ribboned Heart Photo Album & Gold-Framed Emblem Card (x=25..39, y=13..19)
    c.fill_rect(25, 13, 31, 19, pk[4])
    c.stroke_rect(25, 13, 31, 19, wh[6])
    c.set(28, 15, rd[3])
    c.set(27, 16, rd[3])
    c.set(28, 16, wh[6])
    c.set(29, 16, rd[3])
    c.set(28, 17, rd[2])
    # Framed star bromide card (x=33..39, y=14..19)
    c.fill_rect(33, 14, 39, 19, yl[4])
    c.fill_rect(34, 15, 38, 18, bl[2])
    c.set(36, 16, yl[5])
    c.set(35, 17, pk[5])
    c.set(37, 17, tl[5])

    # --- Shelf 2 (Middle, y=23..29): Clear Acrylic Mascot Standees & Glowing Lightsticks ---
    # Three Cute Non-Human Mascot/Emblem Acrylic Standees on Clear Bases (x=8..23)
    standees = [
        (9, pk[4], pk[5]),    # pink cat-ear ribbon charm standee
        (14, yl[4], yl[5]),   # golden star-crown standee
        (19, tl[4], tl[5]),   # cyan melody-heart standee
    ]
    for sx, sc1, sc2 in standees:
        c.hline(sx, sx + 3, 29, gl[6])  # clear acrylic oval base
        c.stroke_rect(sx, 24, sx + 3, 28, gl[5])  # clear acrylic contour outline
        c.fill_rect(sx + 1, 25, sx + 2, 28, sc1)
        c.set(sx + 1, 25, sc2)
        c.set(sx + 2, 26, wh[6])

    # Display Rack of 4 Glowing Concert Lightsticks / Penlights (x=26..39, y=23..29)
    c.hline(26, 39, 28, wh[4])  # acrylic holder bar
    penlights = [
        (27, pk[5], pk[4]),
        (30, tl[5], tl[4]),
        (33, yl[5], yl[4]),
        (36, rd[4], pk[5]),
    ]
    for px, glow_hi, glow_outer in penlights:
        # White grip handle at bottom (y=27..29)
        c.vline(px, 27, 29, wh[5])
        c.set(px, 27, rd[3])  # strap button
        # Glowing neon tube (y=23..26) with soft 1px side aura
        c.vline(px, 23, 26, wh[6])
        c.vline(px + 1, 23, 26, glow_hi)
        c.set(px - 1, 24, glow_outer)

    # --- Shelf 3 (Bottom, y=33..39): Pastel Tea & Cookie Gift Tins + POP Tags ---
    tins = [
        (8, 13, pk[4], pk[5], rd[3]),    # round pink rose-tea tin
        (15, 21, cr[5], wh[6], pk[4]),   # cream lace biscuit box
        (23, 28, tl[4], tl[5], yl[5]),   # mint macaron tin
        (30, 38, rd[3], rd[4], yl[5]),   # crimson heart chocolate gift box
    ]
    for tx1, tx2, tc_main, tc_hi, bow_c in tins:
        c.fill_rect(tx1, 34, tx2, 39, tc_main)
        c.hline(tx1, tx2, 34, yl[4])  # gold tin lid rim
        c.vline(tx1, 35, 39, tc_hi)
        mid_tx = (tx1 + tx2) // 2
        c.set(mid_tx, 33, bow_c)  # ribbon bow knot on lid
        c.set(mid_tx, 36, wh[6])  # label emblem

    # Tiny yellow POP price tags clipped to middle & bottom shelf edges
    for tx, ty in ((12, 20), (31, 20), (18, 30), (34, 30)):
        c.fill_rect(tx, ty, tx + 2, ty + 1, yl[5])
        c.set(tx + 1, ty, rd[3])

    # Scalloped bottom apron & cute white bracket feet (y=42..45)
    for x in range(6, 42):
        if x % 4 in (1, 2):
            c.set(x, 42, pk[4])
    c.fill_rect(5, 43, 8, 45, wh[5])
    c.stroke_rect(5, 43, 8, 45, kn[0])
    c.fill_rect(39, 43, 42, 45, wh[4])
    c.stroke_rect(39, 43, 42, 45, kn[0])

    c.save("jp-j10-maid-merch-shelf")


# ==============================================================================
# 10. jp-j10-maid-check-carpet (48x32, 3x2, Class C)
# Walkable ground decal of a charming pastel pink-and-cream checkered cafe
# floor rug edged with lace trim.
# ==============================================================================
def gen_maid_check_carpet() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]

    # Walkable flat ground decal (x=2..45, y=2..29) — lies completely flat, soft harmonious contrast!
    # 1. Outer Scalloped White & Cream Eyelet Lace Border (x=2..45, y=2..29)
    # Rounded lace scallops around all 4 edges
    for x in range(4, 44):
        bump = (x % 3 != 0)
        # North lace edge (y=2..4)
        if bump:
            c.set(x, 2, kn[1])
            c.set(x, 3, wh[6])
        else:
            c.set(x, 3, kn[1])
        c.set(x, 4, cr[5] if (x % 2 == 0) else wh[5])

        # South lace edge (y=27..29) with 1px woven fabric thickness at y=29
        c.set(x, 27, cr[5] if (x % 2 == 0) else wh[5])
        if bump:
            c.set(x, 28, wh[5])
            c.set(x, 29, kn[1])
        else:
            c.set(x, 28, kn[1])

    for y in range(4, 28):
        bump = (y % 3 != 0)
        # West lace edge (x=2..4)
        if bump:
            c.set(2, y, kn[1])
            c.set(3, y, wh[6])
        else:
            c.set(3, y, kn[1])
        c.set(4, y, cr[5] if (y % 2 == 0) else wh[5])

        # East lace edge (x=43..45)
        c.set(43, y, cr[5] if (y % 2 == 0) else wh[5])
        if bump:
            c.set(44, y, wh[5])
            c.set(45, y, kn[1])
        else:
            c.set(44, y, kn[1])

    # Neat rounded corners
    for cx, cy in ((4, 4), (43, 4), (4, 27), (43, 27)):
        c.set(cx, cy, wh[6])

    # 2. Inner Rose-Pink Ribbon Piping Frame (x=5..42, y=5..26)
    c.stroke_rect(5, 5, 42, 26, pk[3])
    c.hline(6, 41, 5, pk[4])

    # 3. Woven Pastel Pink-and-Cream Checkered Rug Field (x=6..41, y=6..25 -> 36x20 = 6x5 tiles of 6x4px)
    for y in range(6, 26):
        ty = (y - 6) // 4
        ly = (y - 6) % 4
        for x in range(6, 42):
            tx = (x - 6) // 6
            lx = (x - 6) % 6
            is_pink_tile = (tx + ty) % 2 == 0
            weave = (x + y) % 2 == 0
            if is_pink_tile:
                col = pk[5] if weave else pk[4]
                # Soft gingham twill cross-stitch accent at tile edges
                if lx == 0 or ly == 0:
                    col = pk[4]
            else:
                col = cr[6] if weave else kn[4]
                if lx == 0 or ly == 0:
                    col = kn[3]
            c.set(x, y, col)

    # 4. Charming Woven Center Heart-and-Diamond Medallion (x=19..28, y=11..20)
    # Soft cream woven oval medallion in the middle of the rug
    c.fill_ellipse(23.5, 15.5, 5.2, 4.2, pk[3])
    c.fill_ellipse(23.5, 15.5, 4.2, 3.3, cr[6])
    # Woven pastel rose heart in the center of the medallion
    c.hline(22, 23, 14, pk[4])
    c.hline(24, 25, 14, pk[4])
    c.set(23, 14, cr[6])
    c.hline(22, 25, 15, pk[3])
    c.hline(22, 25, 16, pk[4])
    c.hline(23, 24, 17, pk[3])

    # 5. Four Tiny Woven Ribbon Bows at Inner Piping Corners
    for bx, by in ((7, 7), (40, 7), (7, 24), (40, 24)):
        c.set(bx - 1, by, rd[4])
        c.set(bx, by, wh[6])
        c.set(bx + 1, by, rd[4])
        c.set(bx, by + 1, pk[3])

    c.save("jp-j10-maid-check-carpet")


ITEMS = [
    ("jp-j10-maid-cafe-table", 3, 2, "B"),
    ("jp-j10-maid-counter-bar", 4, 2, "B"),
    ("jp-j10-maid-live-stage", 4, 3, "A"),
    ("jp-j10-maid-cake-showcase", 3, 2, "B"),
    ("jp-j10-maid-cheki-wall", 3, 2, "A"),
    ("jp-j10-maid-easel-menu", 2, 3, "A"),
    ("jp-j10-maid-velvet-sofa", 3, 2, "B"),
    ("jp-j10-maid-ribbon-arch", 4, 3, "A"),
    ("jp-j10-maid-merch-shelf", 3, 3, "A"),
    ("jp-j10-maid-check-carpet", 3, 2, "C"),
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
        "J10 Akihabara Maid Cafe & Concept Cafe Interior - Batch j10_b04 (4x QA + 1x | fable-city.json)",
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
    gen_maid_cafe_table()
    gen_maid_counter_bar()
    gen_maid_live_stage()
    gen_maid_cake_showcase()
    gen_maid_cheki_wall()
    gen_maid_easel_menu()
    gen_maid_velvet_sofa()
    gen_maid_ribbon_arch()
    gen_maid_merch_shelf()
    gen_maid_check_carpet()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
