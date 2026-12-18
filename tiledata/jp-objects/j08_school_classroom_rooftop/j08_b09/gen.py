#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b09
(방과후 노을·학교 괴담·7대 불가사의 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow;
    stair-13th-decal is a walkable flat ground decal)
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


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash noise in [0, 999]."""
    n = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0x7FFFFFFF) % 1000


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


# ==============================================================================
# Shared 3/4 Top-Plane & Eerie Horror Helpers
# ==============================================================================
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
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.65) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_cobweb_corner(c: Canvas, cx: int, cy: int, dx: int, dy: int, size: int = 4) -> None:
    """Draws a delicate eerie cobweb in a corner expanding along (dx, dy) signs."""
    cw = P["coolwhite"]
    ib = P["ibushi"]
    for i in range(1, size + 1):
        c.set(cx + dx * i, cy, ib[5] if i % 2 == 0 else cw[3])
        c.set(cx, cy + dy * i, ib[5] if i % 2 == 0 else cw[3])
        if i <= size - 1:
            c.set(cx + dx * i, cy + dy * i, cw[4] if i == 1 else ib[4])
    if size >= 4:
        c.set(cx + dx * 3, cy + dy * 1, cw[3])
        c.set(cx + dx * 1, cy + dy * 3, cw[3])
        c.set(cx + dx * 2, cy + dy * 2, cw[4])


def _draw_ofuda(c: Canvas, x: int, y: int, vertical: bool = True, torn: bool = False) -> None:
    """Draws a weathered Japanese paper talisman (ofuda) with vermilion ink & seal."""
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    ink = P["ink"]
    wd = P["darkwood"]
    if vertical:
        h = 6 if not torn else 5
        for py in range(y, y + h):
            for px in range(x, x + 3):
                col = cr[4] if (px == x and py < y + 3) else yl[4]
                if py == y + h - 1:
                    col = cr[2]
                c.set(px, py, col)
        c.set(x + 1, y + 1, rd[3])  # upper red seal
        c.set(x + 1, y + 2, ink[1])
        c.set(x + 1, y + 3, rd[2])
        if not torn:
            c.set(x + 1, y + 4, ink[1])
        else:
            c.set(x + 2, y + h - 1, wd[2])  # charred/torn corner
    else:
        w = 6 if not torn else 5
        for py in range(y, y + 3):
            for px in range(x, x + w):
                col = yl[5] if (py == y and px < x + 3) else yl[4]
                if px == x + w - 1:
                    col = cr[2]
                c.set(px, py, col)
        c.set(x + 1, y + 1, rd[3])
        c.set(x + 2, y + 1, ink[1])
        c.set(x + 3, y + 1, rd[2])
        if not torn:
            c.set(x + 4, y + 1, ink[1])


# ==============================================================================
# 1. jp-j08-desk-vase-bully (32x32, 2x2, Class B)
# ==============================================================================
def gen_desk_vase_bully() -> None:
    """
    Eerie scratched wooden student classroom desk holding a clear glass vase
    with fresh white chrysanthemums and faint chalk/knife marks carved into desktop.
    """
    c = Canvas(32, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    fl = P["foliage"]
    cr = P["cream"]
    pk = P["pink"]

    # Ground contact shadow (desk + slightly pulled-out empty chair)
    c.shadow_rect(5, 25, 27, 30, ku[0], ku[1])

    # Rear recessed steel desk legs (darker for 3/4 depth)
    c.vline(7, 19, 25, st[1])
    c.vline(8, 19, 25, st[2])
    c.vline(23, 19, 25, st[1])
    c.vline(24, 19, 25, st[2])
    # Side horizontal tie bars
    c.hline(7, 8, 24, ku[1])
    c.hline(23, 24, 24, ku[1])

    # Under-desk open metal book box (y=18..21)
    c.fill_rect(7, 18, 24, 21, ib[1])
    c.hline(7, 24, 21, st[2])
    c.hline(8, 23, 19, ku[0])  # dark hollow interior
    # Crumpled torn notebook page stuffed inside cubby
    c.hline(9, 13, 20, cr[3])
    c.set(11, 20, ib[3])

    # Front steel desk legs (x=6..7 and x=24..25, y=18..28)
    for lx in (6, 24):
        c.vline(lx, 18, 27, st[3])
        c.vline(lx + 1, 18, 27, ib[1])
        c.hline(lx, lx + 1, 28, ku[1])  # rubber foot cap
    # Rusty side bag hook on right leg
    c.set(26, 19, st[2])
    c.set(26, 20, wd[2])

    # Thick 3/4 Scratched Wooden Desktop (x=5..26, y=8..17: 8px top + 1px bevel + 1px overhang)
    _draw_top_plane(
        c, 5, 8, 26, 17,
        out=dw[1], dk=wd[2], md=wd[3], lt=wd[4], hi=cd[4], eave=dw[0],
        grain=True,
    )
    # Dark knife gouges & aging stains on desktop
    c.hline(7, 10, 10, dw[1])
    c.set(8, 11, dw[2])
    c.line(13, 13, 16, 14, dw[1])
    c.set(23, 14, dw[2])
    c.set(24, 10, wd[2])

    # Eerie white chalk graffiti / scrawls carved across left & front of desk
    # Jagged chalk characters & tally marks
    c.set(7, 13, wh[5])
    c.set(8, 12, cw[4])
    c.set(8, 14, wh[4])
    c.set(10, 12, wh[5])
    c.set(10, 13, cw[3])
    c.set(11, 14, wh[5])
    c.set(12, 12, cw[4])
    # Faint chalk X / scribble
    c.set(14, 10, cw[3])
    c.set(15, 11, wh[4])
    c.set(16, 10, cw[3])
    c.set(14, 11, cw[2])
    # Small broken stub of pink/white chalk resting on desk
    c.set(12, 15, pk[4])
    c.set(13, 15, wh[5])
    # Fallen white chrysanthemum petal on desktop
    c.set(16, 15, wh[6])
    c.set(17, 15, cw[4])

    # Clear Glass Vase / Bottle on upper-right of desktop (x=18..22, y=7..14)
    # Vase contact shadow on wood
    c.hline(18, 22, 14, dw[1])
    # Glass bottle body with water refraction
    c.fill_rect(19, 9, 21, 13, gl[3])
    c.vline(18, 10, 13, gl[1])
    c.vline(22, 10, 13, gl[1])
    c.hline(19, 21, 13, gl[2])
    # Water meniscus & glass highlight
    c.hline(19, 21, 11, gl[5])
    c.vline(19, 9, 12, gl[6])
    c.set(21, 12, gl[4])
    # Bottle neck rim (y=8)
    c.hline(19, 21, 8, gl[5])
    c.set(18, 8, gl[2])
    c.set(22, 8, gl[2])

    # Green chrysanthemum stems inside & above bottle
    c.set(20, 10, fl[2])
    c.set(20, 12, fl[1])
    c.set(19, 7, fl[3])
    c.set(20, 6, fl[2])
    c.set(21, 7, fl[2])
    c.set(17, 7, fl[3])  # small dark leaf
    c.set(23, 7, fl[2])

    # Two crisp white mourning Chrysanthemum blooms (y=2..7)
    # Main upper-left white chrysanthemum (cx=19, cy=4)
    c.fill_rect(18, 3, 20, 5, wh[5])
    c.set(19, 2, wh[6])
    c.set(17, 4, wh[6])
    c.set(21, 4, cw[4])
    c.set(18, 2, cw[5])
    c.set(20, 2, cw[4])
    c.set(18, 6, cw[3])
    c.set(19, 4, cr[5])  # pale yellow-cream heart
    c.set(19, 3, wh[6])
    # Secondary slightly lower-right white chrysanthemum (cx=22, cy=5)
    c.fill_rect(21, 4, 23, 6, cw[4])
    c.set(22, 4, wh[6])
    c.set(21, 5, wh[5])
    c.set(24, 5, cw[3])
    c.set(22, 3, wh[5])
    c.set(22, 5, cr[4])

    # Empty student chair tucked slightly askew in front (x=10..22, y=19..30)
    # Seat 3/4 top surface peeking out (y=20..23)
    c.fill_rect(10, 20, 21, 22, wd[3])
    c.stroke_rect(10, 20, 21, 23, dw[1])
    c.hline(11, 20, 21, cd[3])
    c.hline(11, 20, 22, wd[4])
    # Chair backrest slat (facing desk / viewer sees back rail & steel uprights, slightly shifted 1px right for eerie offset)
    c.vline(11, 18, 29, st[3])
    c.vline(21, 18, 29, st[2])
    c.set(11, 29, ku[1])
    c.set(21, 29, ku[1])
    # Wooden backrest horizontal board (x=10..22, y=18..21)
    c.fill_rect(10, 18, 22, 20, wd[3])
    c.stroke_rect(10, 18, 22, 21, dw[1])
    c.hline(11, 21, 19, cd[4])  # top bevel of backrest
    c.hline(11, 21, 20, wd[2])
    # Scratch mark on backrest too
    c.set(15, 19, dw[2])
    c.set(16, 20, dw[1])
    # Chair rear legs touching floor
    c.vline(12, 24, 29, st[4])
    c.vline(20, 24, 29, st[3])
    c.set(12, 30, ku[1])
    c.set(20, 30, ku[1])

    c.save("jp-j08-desk-vase-bully")


# ==============================================================================
# 2. jp-j08-piano-midnight-rm (48x48, 3x3, Class A)
# ==============================================================================
def gen_piano_midnight_rm() -> None:
    """
    Dusty dark mahogany music-room upright piano with open yellowed sheet music,
    melted white wax candle stub, dusty metronome, and eerie moonlight sheen on keys.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    ak = P["aka"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["tile"]
    cr = P["cream"]
    st = P["straw"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    ib = P["ibushi"]
    ink = P["ink"]

    # Ground contact shadow
    c.shadow_rect(4, 41, 44, 46, ku[0], ku[1])

    # Main Upright Piano Upper Cabinet Top Plane (Class A: x=6..41, y=6..13 -> 6px top + bevel + eave)
    _draw_top_plane(
        c, 6, 6, 41, 13,
        out=dw[0], dk=dw[2], md=dw[3], lt=ak[2], hi=wd[4], eave=dw[0],
        grain=True,
    )
    # Moonlight bluish highlight dust streak across upper-left of top lid
    c.hline(8, 19, 7, ib[3])
    c.set(28, 9, ib[2])
    c.set(32, 8, ib[3])

    # Melted White Wax Candle Stub on brass saucer on left of top lid (x=9..14, y=2..10)
    c.hline(9, 14, 10, yl[2])  # brass saucer base
    c.hline(10, 13, 9, yl[4])
    c.fill_rect(11, 5, 12, 8, cr[5])  # candle wax body
    c.vline(11, 5, 8, wh[6])
    # Melted wax drips running down onto piano top & front edge
    c.vline(10, 7, 10, cr[4])
    c.vline(11, 11, 13, cr[3])
    c.set(13, 8, wh[5])
    # Tiny flickering eerie candle flame (y=2..4)
    c.set(11, 4, ink[0])  # wick
    c.set(11, 3, og[4])
    c.set(12, 3, yl[4])
    c.set(11, 2, yl[5])

    # Dusty Wooden Pyramid Metronome on right of top lid (x=34..38, y=3..10)
    c.hline(34, 38, 10, dw[1])
    c.fill_rect(35, 7, 37, 9, wd[3])
    c.hline(35, 37, 5, wd[4])
    c.set(36, 4, wd[5])
    c.vline(34, 8, 9, dw[1])
    c.vline(38, 8, 9, dw[1])
    # Brass pendulum needle tilted left
    c.set(36, 8, yl[3])
    c.set(35, 6, yl[5])
    c.set(34, 5, yl[4])

    # Upper Front Panel of Upright Piano (x=6..41, y=14..23)
    c.fill_rect(6, 14, 41, 23, dw[2])
    c.vline(6, 14, 23, dw[0])
    c.vline(41, 14, 23, dw[0])
    # Three recessed mahogany panels (left, center behind music rack, right)
    for px1, px2 in ((8, 15), (17, 30), (32, 39)):
        c.stroke_rect(px1, px1 if False else 15, px2, 22, dw[1])
        c.fill_rect(px1 + 1, 16, px2 - 1, 21, ak[1])
        c.hline(px1 + 1, px2 - 1, 16, dw[0])
        c.hline(px1 + 1, px2 - 1, 21, wd[3])
    # Cobweb in upper-right panel corner
    _draw_cobweb_corner(c, 40, 14, -1, 1, size=4)

    # Open Yellowed Sheet Music on music stand (x=18..29, y=14..22)
    c.hline(17, 30, 22, wd[4])  # music ledge strip
    # Left page (x=18..23) & right page (x=24..29) with center spine fold
    c.fill_rect(18, 14, 23, 21, cr[4])
    c.fill_rect(24, 14, 29, 21, st[4])
    c.vline(23, 14, 21, cr[2])  # center crease
    c.hline(18, 22, 14, cr[5])  # top page edge highlight
    # Torn / dog-eared right corner & musical staff lines
    c.set(29, 14, ak[1])
    for sy in (16, 18, 20):
        c.hline(19, 22, sy, ink[1])
        c.hline(25, 28, sy, ink[2])
    # Tiny blood/crimson smudge note on right page
    c.set(27, 18, rd[2])
    c.set(27, 19, rd[3])

    # Projecting 3/4 Keybed & Cheek Blocks (x=4..43, y=23..30)
    # Left cheek block (3/4 mini top + front)
    c.fill_rect(4, 23, 7, 27, ak[2])
    c.stroke_rect(4, 23, 7, 30, dw[0])
    c.hline(5, 6, 24, wd[4])
    c.hline(5, 6, 27, wd[5])
    c.fill_rect(5, 28, 6, 29, dw[2])
    # Right cheek block
    c.fill_rect(40, 23, 43, 27, dw[3])
    c.stroke_rect(40, 23, 43, 30, dw[0])
    c.hline(41, 42, 24, ak[2])
    c.hline(41, 42, 27, wd[3])
    c.fill_rect(41, 28, 42, 29, dw[1])

    # Open fallboard red felt strip behind keys (x=8..39, y=23..24)
    c.hline(8, 39, 23, dw[0])
    c.hline(8, 39, 24, rd[1])

    # Piano Keyboard bathed in diagonal eerie blue-white moonlight (x=8..39, y=25..28)
    for kx in range(8, 40):
        # Diagonal moonlight beam hits x=11..27 brightly, cooler blue-grey in shadow on right
        in_moon = 10 <= kx <= 28
        if in_moon:
            top_c = wh[6] if kx % 2 == 0 else gl[6]
            mid_c = cw[5] if kx % 2 == 0 else gl[5]
            front_c = cw[3]
        else:
            top_c = cw[3] if kx % 2 == 0 else tl[5]
            mid_c = tl[4] if kx % 2 == 0 else cw[2]
            front_c = tl[2]
        c.set(kx, 25, top_c)
        c.set(kx, 26, top_c)
        c.set(kx, 27, mid_c)
        c.set(kx, 28, front_c)

    # Black sharp/flat keys (2-3 octave grouping pattern)
    for kx in range(9, 39):
        mod = (kx - 9) % 7
        if mod in (0, 1, 3, 4, 5) and kx < 38:
            bk = ku[2] if (10 <= kx <= 27) else ku[0]
            c.set(kx, 25, ku[0])
            c.set(kx, 26, bk)
    # Eerie crimson stain on one moonlit white key
    c.set(24, 27, rd[3])
    c.set(24, 28, rd[2])

    # Front keybed apron rail (x=4..43, y=29..30)
    c.hline(7, 40, 29, ak[2])
    c.hline(11, 27, 29, wd[4])  # moonlight glint on wood lip
    c.hline(4, 43, 30, dw[0])
    # Brass keybed keyhole
    c.set(23, 29, yl[3])
    c.set(24, 29, yl[4])

    # Lower Cabinet Soundboard & Support Legs (x=6..41, y=31..43)
    c.fill_rect(6, 31, 41, 42, dw[1])
    c.vline(6, 31, 42, dw[0])
    c.vline(41, 31, 42, dw[0])
    # Under-keybed deep shadow
    c.hline(7, 40, 31, dw[0])
    # Recessed lower soundboard panel
    c.stroke_rect(10, 33, 37, 40, dw[0])
    c.fill_rect(11, 34, 36, 39, dw[2])
    c.hline(11, 36, 39, ak[2])
    # Cobweb under left cheek leg
    _draw_cobweb_corner(c, 9, 32, 1, 1, size=3)

    # Protruding left & right front support legs + toe blocks (x=5..8 and x=39..42, y=31..44)
    for lx in (5, 39):
        c.fill_rect(lx, 31, lx + 3, 43, dw[2])
        c.stroke_rect(lx, 31, lx + 3, 43, dw[0])
        c.vline(lx + 1, 32, 42, ak[2])
        # Toe block jutting forward at bottom (y=41..43)
        c.fill_rect(lx, 40, lx + 3, 42, ak[2])
        c.hline(lx + 1, lx + 2, 40, wd[4])
        # Tarnished brass caster wheel at y=44
        c.hline(lx + 1, lx + 2, 44, yl[2])

    # Bottom plinth & 3 tarnished brass pedals (x=20..27, y=41..43)
    c.hline(9, 38, 42, dw[0])
    c.fill_rect(19, 41, 28, 43, dw[0])
    for px in (20, 23, 26):
        c.set(px, 42, yl[3])
        c.set(px, 43, yl[4])

    c.save("jp-j08-piano-midnight-rm")


# ==============================================================================
# 3. jp-j08-anatomy-glow-night (32x48, 2x3, Class A)
# ==============================================================================
def gen_anatomy_glow_night() -> None:
    """
    Spooky school-legend half-muscle half-bone anatomical model mounted on
    a wheeled science-room steel pole stand with crimson glint in eye socket.
    (Inanimate classroom prop mounted on central metal rod + 4-caster rolling stand.)
    """
    c = Canvas(32, 48)
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    cr = P["cream"]
    sw = P["straw"]
    rd = P["red"]
    ak = P["aka"]
    mp = P["maple"]
    pk = P["pink"]
    wd = P["darkwood"]

    # Ground contact shadow
    c.shadow_oval(15.5, 44.0, 9.5, 2.8, ku[0], ku[1])

    # Wheeled Science-Room Pedestal Stand (Class A 3/4 circular/octagonal plinth + 4 casters, y=38..45)
    # 4 rolling caster wheels
    for wx, wy in ((8, 43), (23, 43), (11, 45), (20, 45)):
        c.fill_rect(wx, wy, wx + 1, wy + 1, ku[1])
        c.set(wx, wy, st[2])
    # Pedestal base cylinder/octagonal cap (x=8..23, y=39..43)
    c.fill_ellipse(15.5, 42.0, 7.5, 2.2, ku[1])
    c.fill_ellipse(15.5, 40.8, 7.2, 2.2, st[2])
    c.fill_ellipse(15.5, 40.2, 6.2, 1.7, st[4])
    c.hline(12, 18, 39, st[5])  # top-left 3/4 rim highlight

    # Central Vertical Chrome Mounting Pole (runs from base y=40 all the way through to finial knob y=3..4!)
    c.vline(15, 4, 40, st[5])
    c.vline(16, 4, 40, st[2])
    # Top brass/steel screw finial cap clearly protruding above skull (unmistakable classroom prop!)
    c.hline(14, 17, 3, st[4])
    c.hline(15, 16, 2, st[6])

    # Lower Steel Pelvis Clamp & Leg Stand Rods ( figure legs mounted off ground at y=25..37 )
    c.hline(13, 18, 25, st[3])  # metal waist/pelvis bracket clamp
    c.set(15, 25, st[6])

    # Left Leg (Viewer's Left x=11..14, y=26..37): Striated Red Muscle (근육)
    c.vline(11, 26, 35, mp[1])  # outer dark muscle outline
    c.vline(12, 26, 36, rd[3])  # lit quadriceps muscle
    c.vline(13, 26, 36, ak[3])  # muscle fiber midtone
    c.vline(14, 26, 35, mp[2])  # inner shadow
    # White tendon at knee & ankle
    c.hline(12, 13, 31, pk[4])
    c.hline(11, 13, 36, cr[4])
    c.hline(10, 13, 37, rd[2])  # anatomical foot model resting on stand bracket
    c.hline(11, 14, 38, st[2])  # foot support bar

    # Right Leg (Viewer's Right x=17..20, y=26..37): Exposed Yellowed Bone (골격)
    # Femur (y=26..31)
    c.vline(18, 26, 30, cr[5])
    c.vline(19, 26, 30, sw[3])
    c.set(17, 26, cr[4])
    # Knee joint (y=31)
    c.hline(18, 19, 31, cr[6])
    c.set(20, 31, sw[2])
    # Tibia & fibula (y=32..36)
    c.vline(18, 32, 36, cr[5])
    c.vline(20, 32, 36, sw[3])
    c.vline(19, 33, 35, ku[0])  # gap between tibia & fibula!
    c.hline(18, 21, 37, cr[4])  # skeletal foot bones
    c.hline(17, 20, 38, st[2])  # foot support bar

    # Pelvis (y=23..25): Left muscle hip / Right bone ilium
    c.fill_rect(11, 23, 15, 25, rd[2])
    c.hline(12, 14, 23, ak[4])
    c.fill_rect(16, 23, 20, 25, cr[4])
    c.set(18, 24, ku[0])  # pelvic foramen hole
    c.set(20, 23, sw[3])

    # Torso & Ribcage (x=10..21, y=14..22)
    # Dark thoracic interior cavity first
    c.fill_rect(11, 14, 20, 22, ku[0])
    # Viewer's Left Half (x=10..15): Striated Pectoral & Abdominal Muscles
    c.vline(10, 14, 21, mp[1])
    c.fill_rect(11, 14, 15, 17, rd[3])  # pectoral
    c.hline(11, 14, 14, rd[4])  # top-left 3/4 shoulder/chest highlight
    c.hline(11, 15, 17, mp[2])  # under-pec crease
    # Abdominal muscle segments
    for ay in (18, 20, 22):
        c.hline(12, 14, ay, ak[4])
        c.set(11, ay, rd[2])
        if ay < 22:
            c.hline(12, 14, ay + 1, mp[2])
    c.vline(15, 14, 22, cr[3])  # center sternum white tendon line

    # Viewer's Right Half (x=16..21): Ribcage Bones & Dark Organ Glimpse
    c.set(17, 16, mp[2])  # dark heart/lung hint deep inside ribs
    c.set(17, 17, rd[1])
    for ry in (14, 16, 18, 20):
        c.hline(16, 20, ry, cr[5])
        c.set(21, ry, sw[3])
    c.vline(21, 15, 19, sw[2])  # outer curve of ribcage
    c.vline(16, 20, 22, cr[4])  # lumbar spine

    # Left Arm (Viewer's Left x=8..10, y=14..26): Muscle Arm
    c.vline(8, 15, 24, mp[1])
    c.vline(9, 14, 25, rd[3])
    c.set(9, 14, rd[4])  # deltoid highlight
    c.set(9, 19, pk[4])  # elbow tendon
    c.hline(8, 9, 25, ak[4])  # muscle hand

    # Right Arm (Viewer's Right x=21..23, y=14..26): Skeletal Humerus & Radius/Ulna
    c.set(21, 14, cr[5])  # shoulder joint
    c.vline(22, 15, 19, cr[5])
    c.set(22, 20, cr[6])  # elbow
    c.vline(22, 21, 24, cr[4])
    c.vline(23, 21, 24, sw[3])
    c.hline(22, 23, 25, cr[5])  # bony hand

    # Neck (x=14..17, y=12..13)
    c.vline(14, 12, 13, rd[2])
    c.vline(15, 12, 13, pk[3])
    c.vline(16, 12, 13, cr[4])
    c.vline(17, 12, 13, sw[2])

    # Anatomical Head (x=12..19, y=5..12) — 3/4 Cranial Dome + Half-Muscle / Half-Skull
    # Top 3/4 cranium dome (y=5..7)
    c.hline(13, 15, 5, rd[3])
    c.hline(16, 18, 5, cr[6])
    c.fill_rect(12, 6, 15, 10, rd[2])
    c.hline(13, 15, 6, rd[4])  # top-left muscle cranium shine
    c.fill_rect(16, 6, 19, 10, cr[5])
    c.vline(19, 6, 10, sw[3])
    # Jaw & exposed teeth (x=13..18, y=10..11)
    c.hline(13, 15, 11, mp[2])
    c.hline(16, 18, 11, sw[3])
    for tx in range(14, 18):
        c.set(tx, 10, cr[6] if tx % 2 == 0 else ib[2])

    # Dark Eye Sockets + Ominous Crimson Glints!
    # Left eye socket (muscle side, x=13..14, y=8..9)
    c.fill_rect(13, 8, 14, 9, ku[0])
    c.set(14, 8, rd[4])  # faint red spark
    # Right eye socket (bone skull side, x=17..18, y=8..9) — bright ominous crimson glint!
    c.fill_rect(17, 8, 18, 9, ku[0])
    c.set(17, 8, rd[5])  # intense glowing crimson pinpoint!
    c.set(18, 9, rd[3])
    # Nasal cavity hole
    c.set(16, 9, ku[0])

    c.save("jp-j08-anatomy-glow-night")


# ==============================================================================
# 4. jp-j08-cracked-mirror-wc (32x48, 2x3, Class A)
# ==============================================================================
def gen_cracked_mirror_wc() -> None:
    """
    Old school restroom wall mirror unit fractured with spiderweb cracks over
    a stained 3/4 ceramic sink with dripping faucet and faint crimson handprint on glass.
    """
    c = Canvas(32, 48)
    ib = P["ibushi"]
    st = P["steel"]
    ku = P["kuro"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    ch = P["cha"]
    md = P["midori"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, ku[0], ku[1])

    # Class A Restroom Wall Backing / Mirror Cabinet Top Plane (x=4..27, y=4..10 -> 5px top + bevel + eave)
    _draw_top_plane(
        c, 4, 4, 27, 10,
        out=ku[1], dk=ib[2], md=ib[3], lt=ib[4], hi=ib[5], eave=ku[0],
        grain=False,
    )
    # Grimy greenish mold & dust patches on top ledge
    c.hline(21, 25, 6, md[2])
    c.set(7, 7, md[2])

    # Framed Restroom Mirror Housing (x=4..27, y=11..28)
    c.fill_rect(4, 11, 27, 28, ib[2])
    c.vline(4, 11, 28, ku[1])
    c.vline(27, 11, 28, ku[1])
    # Tarnished dark-steel mirror frame (x=6..25, y=12..27)
    c.stroke_rect(6, 12, 25, 27, ku[0])
    c.stroke_rect(7, 13, 24, 26, st[2])

    # Dark Eerie Restroom Mirror Glass (x=8..23, y=14..25)
    for y in range(14, 26):
        for x in range(8, 24):
            # Subtle diagonal dark reflection gradient
            v = (x - 8) + (y - 14)
            col = gl[1] if v < 10 else (gl[0] if v > 17 else tl[1])
            if 11 <= v <= 13:
                col = gl[2]
            c.set(x, y, col)

    # Missing shattered dark glass triangle in upper-right corner exposing dark backing
    c.set(23, 14, ku[0])
    c.set(22, 14, ku[0])
    c.set(23, 15, ku[0])

    # Faint Crimson Handprint & Drag Streaks inside/on lower-left mirror glass (x=9..14, y=17..24)
    # Palm smudge
    c.fill_rect(10, 20, 12, 22, mp[2])
    c.set(11, 21, rd[2])
    # Four eerie finger streaks reaching up & dripping down
    c.vline(9, 18, 20, mp[1])
    c.vline(10, 17, 19, rd[1])
    c.vline(11, 17, 19, rd[2])
    c.vline(12, 18, 19, mp[2])
    c.set(13, 20, mp[1])  # thumb smudge
    c.vline(11, 23, 25, mp[1])  # slow crimson drip trail

    # Spiderweb Fracture Cracks radiating from impact point (19, 19)
    cx, cy = 19, 19
    # Radial crack rays (bright fractured edge + adjacent dark fissure)
    c.line(cx, cy, 9, 15, gl[5])
    c.line(cx, cy, 23, 15, cw[5])
    c.line(cx, cy, 23, 23, gl[6])
    c.line(cx, cy, 13, 25, gl[5])
    c.line(cx, cy, 8, 21, gl[4])
    c.line(cx, cy, 18, 14, cw[4])
    # Concentric spiderweb cross-links
    c.line(16, 17, 18, 16, cw[4])
    c.line(18, 16, 21, 17, gl[5])
    c.line(21, 17, 21, 21, cw[4])
    c.line(21, 21, 17, 22, gl[5])
    c.line(17, 22, 15, 19, gl[4])
    c.line(13, 17, 12, 20, gl[4])
    # Impact center bright white star & dark void core
    c.set(cx, cy, ku[0])
    c.set(cx - 1, cy, wh[6])
    c.set(cx + 1, cy, cw[5])
    c.set(cx, cy - 1, wh[5])

    # Protruding 3/4 Stained Ceramic Sink Basin & Deck (x=3..28, y=28..39)
    # 7px deep 3/4 horizontal sink top deck (y=28..34) + 1px bevel (y=35) + 3px front apron (y=36..38)
    c.fill_rect(3, 28, 28, 35, cr[4])
    c.stroke_rect(3, 28, 28, 39, ku[1])
    c.hline(4, 27, 28, ib[1])  # wall-to-sink seam
    c.hline(4, 27, 29, wh[5])  # top deck highlight
    # Recessed stained oval sink bowl (x=7..24, y=30..34)
    c.fill_rect(7, 30, 24, 34, ib[3])
    c.hline(7, 24, 30, ib[1])  # inner back shadow wall of basin
    c.fill_rect(8, 31, 23, 33, cr[3])
    # Rust stain & crimson water pool around drain (x=14..18, y=32..33)
    c.set(15, 32, ku[0])  # dark drain hole
    c.set(16, 32, mp[2])
    c.set(17, 33, rd[2])
    c.set(14, 33, ch[4])
    c.set(10, 32, ch[5])  # yellow-brown rust streak

    # Chrome Faucet on rear sink deck (x=15..16, y=27..31) with red water droplet
    c.fill_rect(15, 27, 16, 30, st[4])
    c.set(15, 27, st[6])
    c.set(13, 29, st[3])  # cold tap knob
    c.set(18, 29, st[3])  # hot tap knob
    c.set(15, 31, rd[3])  # ominous crimson droplet hanging from spout

    # Front Ceramic Sink Apron (y=35..38)
    c.hline(4, 27, 35, wh[5])  # front bevel lip
    c.fill_rect(4, 36, 27, 38, cr[3])
    c.hline(4, 27, 38, ib[3])
    # Dirty rust & grime drips down sink apron
    c.vline(11, 35, 38, ch[4])
    c.vline(21, 36, 38, md[3])

    # Lower Tiled Wall Skirt & Exposed Corroded S-Trap Drain Pipe (x=5..26, y=39..44)
    c.fill_rect(5, 39, 26, 43, ib[1])
    c.vline(5, 39, 43, ku[0])
    c.vline(26, 39, 43, ku[0])
    # Tile grid lines in shadow
    for tx in (9, 13, 18, 22):
        c.vline(tx, 40, 43, ku[1])
    # Exposed metal S-trap drain pipe in center (x=14..17, y=39..44)
    c.fill_rect(15, 39, 16, 44, st[3])
    c.vline(14, 40, 43, st[1])
    c.set(15, 41, ch[3])  # rust patch on pipe
    # Fallen triangular mirror shard glinting on floor in front
    c.set(20, 44, cw[5])
    c.set(21, 44, gl[5])

    c.save("jp-j08-cracked-mirror-wc")


# ==============================================================================
# 5. jp-j08-stair-13th-decal (48x32, 3x2, Class C)
# ==============================================================================
def gen_stair_13th_decal() -> None:
    """
    Walkable ground decal of a dimly weathered concrete school stair step bearing
    chalk-scratched '13' warning mark and a fallen yellow paper talisman (ofuda).
    """
    c = Canvas(48, 32)
    pv = P["pavement"]
    cn = P["concrete"]
    as_ = P["asphalt"]
    ms = P["moss"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    ch = P["cha"]

    # Walkable flat concrete stair step slab footprint (x=3..44, y=5..26) with ragged weathered edges
    # Upper step riser shadow seam (y=5..7)
    for x in range(5, 43):
        if x in (5, 42) and (x % 2 == 0):
            continue
        c.set(x, 5, pv[0])
        c.set(x, 6, pv[1])
        c.set(x, 7, as_[1])

    # Main 13th Stair Concrete Tread Top Surface (x=3..44, y=8..20 — low-contrast weathered concrete)
    for y in range(8, 21):
        for x in range(3, 45):
            # Ragged chipped corners so it blends organically as a floor decal
            if (x in (3, 44) and y in (8, 9, 20)) or (x in (4, 43) and y == 8):
                continue
            if x in (3, 44) or y == 8:
                c.set(x, y, pv[1])
                continue
            n = hnoise(x, y, 13)
            col = pv[3] if (x + y * 2 < 52) else pv[2]
            if n < 130:
                col = cn[2]
            elif n > 880:
                col = pv[4]
            # Subtle damp moss/grime near back riser & edges
            if y <= 10 and (x < 10 or x > 37) and n < 500:
                col = ms[1]
            c.set(x, y, col)

    # Hairline crack across concrete tread (left & right)
    c.line(7, 9, 10, 14, pv[1])
    c.set(10, 15, pv[0])
    c.line(38, 15, 41, 19, pv[1])

    # Worn Anti-Slip Grooved Stair Nosing Strip along front edge of tread (x=4..43, y=19..20)
    for x in range(4, 44):
        c.set(x, 19, as_[3] if x % 2 == 0 else ch[2])
        c.set(x, 20, cn[3] if (10 <= x <= 34) else pv[3])  # scuffed front nosing bevel

    # Shallow 3/4 Concrete Step Riser Front Face (x=4..43, y=21..24) + dusty lower step contact line (y=25..26)
    for y in range(21, 25):
        for x in range(4, 44):
            if x in (4, 43) and y == 24:
                continue
            col = pv[1] if y < 23 else pv[0]
            if y == 21:
                col = as_[1]
            elif (x + y * 3) % 11 == 0:
                col = pv[2]
            c.set(x, y, col)
    # Ragged dust shadow at base of riser (y=25..26)
    for x in range(6, 42):
        if hnoise(x, 25, 99) < 820:
            c.set(x, 25, as_[0])
        if 10 <= x <= 38 and hnoise(x, 26, 99) < 420:
            c.set(x, 26, pv[0])

    # Eerie faint crimson warning circle / smear under the chalk '13' (x=13..25, y=10..18)
    c.set(14, 11, mp[2])
    c.set(24, 12, mp[2])
    c.set(13, 16, mp[1])
    c.set(23, 17, rd[1])
    c.set(18, 18, mp[2])

    # Chalk-scratched '13' Warning Mark in center-left of tread (x=14..24, y=10..17)
    # Digit '1' (x=15..16, y=10..17) with frantic double-scratched chalk strokes
    c.set(14, 11, cw[4])
    c.vline(15, 10, 17, wh[6])
    c.vline(16, 11, 16, cw[3])
    c.hline(14, 17, 17, wh[5])
    # Digit '3' (x=19..23, y=10..17)
    c.hline(19, 22, 10, wh[5])
    c.set(23, 11, wh[6])
    c.set(23, 12, cw[4])
    c.hline(20, 22, 13, wh[6])
    c.set(23, 14, wh[5])
    c.set(23, 15, wh[6])
    c.set(23, 16, cw[4])
    c.hline(19, 22, 17, wh[5])
    c.set(18, 16, cw[3])

    # Frantic chalk tally scratches ('||||') to the left of '13' (x=7..11, y=13..16)
    for tx in (7, 9, 11):
        c.vline(tx, 13, 16, cw[3] if tx != 9 else wh[4])
    c.line(6, 15, 11, 14, cw[4])  # diagonal strike-through
    # Tiny broken white chalk fragment left behind
    c.set(26, 17, wh[6])
    c.set(27, 17, cw[4])

    # Fallen Yellow Paper Talisman (Ofuda) lying on right side of tread (x=30..35, y=12..14)
    _draw_ofuda(c, 30, 12, vertical=False, torn=False)
    # Second charred/torn half of talisman fallen at bottom-right of riser (x=35..37, y=22..26)
    _draw_ofuda(c, 35, 21, vertical=True, torn=True)

    c.save("jp-j08-stair-13th-decal")


# ==============================================================================
# 6. jp-j08-broken-blackboard (64x48, 4x3, Class A)
# ==============================================================================
def gen_broken_blackboard() -> None:
    """
    Scratched dusty dark-green abandoned classroom blackboard covered in frantic
    overlapping white chalk scribbles, red curse marks, and a broken chalk tray.
    """
    c = Canvas(64, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    md = P["midori"]
    fl = P["foliage"]
    ku = P["kuro"]
    ib = P["ibushi"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    og = P["orange"]

    # Ground/wall-base contact shadow & fallen tray shadow
    c.shadow_rect(3, 41, 60, 46, ku[0], ku[1])

    # Top metal mounting brackets
    for bx in (15, 48):
        c.fill_rect(bx, 3, bx + 1, 4, st[2])
        c.set(bx, 3, st[4])

    # Class A Top Wooden Frame Cornice (x=3..60, y=5..11 -> 5px top + bevel + overhang)
    _draw_top_plane(
        c, 3, 5, 60, 11,
        out=dw[0], dk=dw[3], md=wd[2], lt=wd[3], hi=cd[3], eave=dw[0],
        grain=True,
    )
    # Heavy grey dust patches & chipped notches on top wooden cornice
    c.hline(8, 16, 6, ib[3])
    c.hline(43, 54, 7, ib[3])
    c.set(27, 9, dw[1])  # gouge in bevel
    c.set(28, 9, dw[0])

    # Left & Right Vertical Oak Frame Stiles (x=3..5 and x=58..60, y=11..38)
    c.fill_rect(3, 11, 5, 38, wd[2])
    c.vline(3, 11, 38, dw[0])
    c.vline(4, 12, 37, wd[3])
    c.vline(5, 12, 37, dw[1])

    c.fill_rect(58, 11, 60, 38, dw[3])
    c.vline(58, 12, 37, dw[1])
    c.vline(60, 11, 38, dw[0])

    # Dusty Scratched Dark-Green Slate Board (x=6..57, y=12..36)
    for y in range(12, 37):
        for x in range(6, 58):
            n = hnoise(x, y, 808)
            col = md[1] if (x + y < 44) else md[0]
            if n < 150:
                col = fl[1]
            elif n > 850:
                col = md[2]
            # Chalk dust haze cloud smeared in middle
            if 13 <= x <= 44 and 16 <= y <= 31 and 350 <= n <= 580:
                col = md[2] if col == md[1] else md[3]
            c.set(x, y, col)
    # Inner frame shadow along top & left of slate
    c.hline(6, 57, 12, ku[0])
    c.vline(6, 12, 36, ku[0])

    # Cracked / missing slate chunk in upper-right exposing dark wooden backing slats
    for py in range(12, 18):
        for px in range(51 + (py - 12), 58):
            c.set(px, py, dw[1] if py % 2 == 0 else dw[2])
    c.line(50, 12, 57, 18, md[3])  # jagged slate fracture edge

    # Deep diagonal claw/knife gouges across slate
    c.line(21, 14, 27, 24, ku[0])
    c.line(23, 14, 29, 24, ku[0])
    c.line(25, 15, 31, 25, ku[0])

    # Cobwebs in upper-left and upper-right slate corners
    _draw_cobweb_corner(c, 6, 12, 1, 1, size=5)
    _draw_cobweb_corner(c, 57, 12, -1, 1, size=4)

    # Frantic Overlapping White Chalk Scribbles & Ominous Red Symbols
    # 1) Left cluster: frantic tally marks & jagged scrawl lines (x=9..19, y=16..32)
    for tx in (9, 11, 13, 15):
        c.vline(tx, 17, 21, wh[5] if tx % 4 == 1 else cw[3])
    c.line(8, 20, 16, 18, wh[6])
    # Jagged frantic horizontal zigzags below
    c.hline(9, 17, 24, cw[4])
    c.hline(10, 18, 26, wh[5])
    c.line(9, 29, 18, 28, cw[3])
    c.line(10, 31, 16, 31, wh[5])

    # 2) Center cluster: eerie hypnotic chalk spiral / unblinking eye + red curse X (x=25..42, y=16..33)
    # Outer white chalk eye/vortex ring
    c.hline(29, 37, 17, wh[5])
    c.hline(27, 39, 18, cw[3])
    c.hline(29, 37, 29, wh[5])
    c.hline(27, 39, 28, cw[3])
    c.vline(26, 20, 26, wh[5])
    c.vline(40, 20, 26, cw[4])
    c.set(27, 19, wh[6])
    c.set(39, 19, cw[4])
    c.set(27, 27, cw[4])
    c.set(39, 27, wh[5])
    # Inner chalk ring
    c.stroke_rect(30, 20, 36, 26, wh[6])
    c.set(30, 20, md[2])
    c.set(36, 20, md[2])
    c.set(30, 26, md[2])
    c.set(36, 26, md[2])
    # Glowing crimson chalk pupil & dripping red slash X across the eye!
    c.fill_rect(32, 22, 34, 24, rd[3])
    c.set(33, 23, rd[5])
    c.line(25, 16, 41, 31, rd[3])
    c.line(41, 16, 25, 31, rd[2])
    c.vline(33, 25, 33, mp[2])  # red drip streak

    # 3) Right duty column (x=45..55, y=15..34) — crooked vertical divider & crossed-out names
    c.vline(45, 14, 35, cw[3])
    c.hline(46, 54, 19, cw[3])
    for ny in (22, 25, 28, 31):
        c.hline(47, 53, ny, wh[4] if ny != 28 else rd[3])
    # Frantic red cross-out over duty names
    c.line(47, 21, 54, 33, rd[3])
    c.line(54, 21, 47, 32, mp[3])

    # Lower Blackboard Frame & Broken Chalk Tray (y=37..45)
    c.hline(3, 60, 37, dw[2])
    c.hline(3, 60, 38, dw[0])

    # Left intact/sagging 3/4 Chalk Tray (x=3..38, y=38..42)
    for x in range(3, 39):
        sag = 1 if x >= 31 else 0
        c.set(x, 38 + sag, wd[4] if x < 30 else wd[3])  # tray top rim
        c.set(x, 39 + sag, dw[1])                       # recessed chalk trough
        c.set(x, 40 + sag, cd[3] if x < 28 else wd[3])  # front bevel of tray
        c.set(x, 41 + sag, dw[0])                       # tray bottom shadow
    c.vline(3, 38, 41, dw[0])
    # Overturned dusty orange blackboard eraser on left tray (x=10..14, y=36..39)
    c.fill_rect(10, 36, 14, 37, og[3])
    c.hline(10, 14, 36, og[4])
    c.hline(10, 14, 38, ib[2])  # dirty chalk-coated felt pad
    # Broken chalk pieces in trough
    c.hline(19, 21, 39, wh[6])
    c.hline(26, 27, 39, rd[4])

    # Right Broken-Off Section! Exposed nail holes at y=38, snapped tray piece lying on floor (x=41..58, y=41..45)
    c.set(43, 38, st[4])  # bent nail
    c.set(52, 38, ku[0])  # nail hole
    # Snapped wooden tray plank fallen diagonally on floor (x=41..57, y=41..45)
    for i in range(16):
        fx = 41 + i
        fy = 41 + (i // 6)
        c.set(fx, fy, cd[3] if i < 10 else wd[3])
        c.set(fx, fy + 1, wd[2])
        c.set(fx, fy + 2, dw[0])
    # Spilled white & red chalk dust and broken eraser on floor around snapped tray
    c.hline(38, 40, 44, wh[5])
    c.set(45, 45, wh[6])
    c.set(47, 45, cw[3])
    c.set(50, 45, rd[4])
    c.fill_rect(54, 40, 57, 42, og[2])  # second fallen eraser
    c.hline(54, 57, 40, ib[3])

    c.save("jp-j08-broken-blackboard")


# ==============================================================================
# 7. jp-j08-tipped-desks-bar (48x32, 3x2, Class B)
# ==============================================================================
def gen_tipped_desks_bar() -> None:
    """
    Jumbled barricade of overturned wooden student desks and tangled metal chairs
    piled hurriedly to block a classroom corridor.
    """
    c = Canvas(48, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow spanning barricade footprint
    c.shadow_rect(3, 24, 44, 29, ku[0], ku[1])

    # --- Back Layer Left: Upside-down Student Chair jutting steel legs upward (x=7..18, y=3..15) ---
    # Four steel pipe legs pointing straight up like barricade spikes!
    for lx, top_y, col in ((8, 4, st[3]), (11, 3, st[4]), (15, 4, st[3]), (17, 5, st[2])):
        c.vline(lx, top_y + 1, 12, col)
        c.set(lx, top_y, ku[1])  # rubber foot cap in the air!
    # Cross-brace between upside-down chair legs
    c.hline(8, 15, 8, st[2])
    c.hline(11, 17, 9, ib[2])
    # Upside-down wooden chair seat slab (x=7..17, y=11..14)
    c.fill_rect(7, 11, 17, 13, wd[3])
    c.stroke_rect(7, 11, 17, 14, dw[1])
    c.hline(8, 16, 12, cd[3])

    # --- Back Layer Right: Tilted Upright-Shield Desktop & Tangled Chair (x=19..43, y=5..17) ---
    # Student desk flipped on its edge so the wooden desktop forms a vertical shield wall (x=19..35, y=5..16)
    # 3px 3/4 top edge thickness of upright desktop (y=5..7)
    c.fill_rect(19, 5, 35, 7, cd[4])
    c.stroke_rect(19, 5, 35, 16, dw[0])
    c.hline(20, 34, 6, cd[5])
    # Front broadside of flipped desktop (y=8..15) showing underside steel frame + cubby box!
    c.fill_rect(20, 8, 34, 15, wd[2])
    c.stroke_rect(22, 9, 32, 14, st[2])  # steel underside frame
    c.fill_rect(23, 10, 31, 13, ib[1])   # underside metal book cubby
    # Steel legs of the flipped shield-desk sticking backward/right
    c.hline(20, 23, 4, st[2])
    c.hline(31, 35, 4, st[2])
    # Torn yellow caution tape strip snagged across the middle barricade desk
    c.line(20, 12, 28, 9, yl[4])
    c.set(22, 11, ku[1])
    c.set(25, 10, ku[1])

    # Tangled right-side sideways metal chair hooked over right desk (x=34..44, y=6..16)
    c.fill_rect(35, 7, 40, 13, wd[3])  # sideways wooden backrest
    c.stroke_rect(35, 7, 40, 13, dw[1])
    c.vline(36, 8, 12, cd[4])
    # Steel chair legs jutting out to the right (x=39..44)
    c.hline(39, 44, 8, st[4])
    c.set(44, 8, ku[1])
    c.hline(39, 43, 12, st[3])
    c.set(43, 12, ku[1])
    c.vline(41, 8, 12, st[2])

    # --- Front Layer Left: Overturned / Tilted Student Desk (x=3..22, y=13..28) ---
    # Deep 3/4 scratched wooden desktop (x=3..21, y=13..20: 6px top + bevel + eave)
    _draw_top_plane(
        c, 3, 13, 21, 20,
        out=dw[0], dk=wd[2], md=wd[3], lt=cd[3], hi=cd[4], eave=dw[0],
        grain=True,
    )
    # Scratches & faint red stain on left desk
    c.line(7, 15, 11, 17, dw[1])
    c.set(15, 16, rd[2])
    c.set(16, 16, rd[1])
    # Open dark cubby mouth below desktop (x=5..19, y=21..23)
    c.fill_rect(5, 21, 19, 23, ib[1])
    c.hline(6, 18, 21, ku[0])
    c.hline(5, 19, 23, st[2])
    # Steel desk legs (one bent/jammed against floor)
    for lx in (4, 19):
        c.vline(lx, 21, 27, st[3])
        c.vline(lx + 1, 21, 27, ku[1])
        c.set(lx, 28, ku[1])
    # Extra sideways chair wedged underneath left desk (x=8..17, y=22..28)
    c.fill_rect(9, 23, 16, 26, wd[3])
    c.stroke_rect(9, 23, 16, 26, dw[1])
    c.hline(10, 15, 24, cd[4])
    c.hline(7, 10, 27, st[4])  # horizontal chair leg lying on floor
    c.hline(15, 18, 27, st[3])

    # --- Front Layer Right: Jammed Lower Desk & Overturned Chair Seat (x=23..44, y=14..28) ---
    _draw_top_plane(
        c, 24, 14, 43, 21,
        out=dw[0], dk=dw[3], md=wd[2], lt=wd[4], hi=cd[4], eave=dw[0],
        grain=True,
    )
    # Gouges on right desktop
    c.hline(28, 33, 16, dw[1])
    c.set(38, 17, dw[1])
    # Under-desk cubby & legs (y=22..28)
    c.fill_rect(26, 22, 41, 24, ib[1])
    c.hline(27, 40, 22, ku[0])
    c.hline(26, 41, 24, st[2])
    for lx in (25, 41):
        c.vline(lx, 22, 27, st[3])
        c.vline(lx + 1, 22, 27, ib[1])
        c.set(lx, 28, ku[1])
    # Diagonal steel chair frame wedged across front of right desk (x=28..39, y=19..28)
    c.fill_rect(30, 18, 37, 21, wd[3])
    c.stroke_rect(30, 18, 37, 21, dw[0])
    c.hline(31, 36, 19, cd[4])
    c.line(30, 21, 28, 28, st[4])
    c.line(37, 21, 39, 28, st[3])
    c.hline(29, 38, 25, st[2])

    # Fallen white textbook/notebook page on floor at front center (x=20..24, y=27..29)
    c.fill_rect(20, 27, 23, 28, cr[4])
    c.set(21, 27, cr[5])
    c.set(22, 28, ib[2])

    c.save("jp-j08-tipped-desks-bar")


# ==============================================================================
# 8. jp-j08-flicker-tv-school (32x48, 2x3, Class A)
# ==============================================================================
def gen_flicker_tv_school() -> None:
    """
    Dusty wheeled school AV cart whose CRT television glows with eerie
    blue-white static snow and jagged scanlines in the dark.
    """
    c = Canvas(32, 48)
    ku = P["kuro"]
    ib = P["ibushi"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["tile"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    cr = P["cream"]

    # Ground contact shadow
    c.shadow_rect(5, 42, 27, 46, ku[0], ku[1])

    # --- Class A Boxy CRT Television on Upper Shelf (x=6..25, y=4..21) ---
    # 6px deep 3/4 top plane (y=4..9) + bevel + overhang
    _draw_top_plane(
        c, 6, 4, 25, 10,
        out=ku[0], dk=ku[2], md=ku[3], lt=ib[3], hi=ib[4], eave=ku[0],
        grain=False,
    )
    # Rear cooling vent slots & dust patch on CRT top
    for vx in range(9, 22, 2):
        c.set(vx, 5, ku[1])
    c.hline(19, 23, 7, ib[4])  # dust patch
    # Faint blue screen reflection along center of CRT front top bevel
    c.hline(9, 20, 9, tl[4])

    # CRT Front Bezel (x=6..25, y=10..21)
    c.fill_rect(6, 10, 25, 21, ku[2])
    c.stroke_rect(6, 10, 25, 21, ku[0])
    # Right control strip: speaker grille dots + eerie red power LED
    for sy in range(12, 18):
        c.set(23, sy, ku[0] if sy % 2 == 0 else ku[3])
        c.set(24, sy, ku[1])
    c.set(23, 19, rd[4])  # glowing red power LED

    # Recessed CRT Screen Frame (x=7..21, y=11..20)
    c.stroke_rect(7, 11, 21, 20, ku[0])
    # Glowing Blue-White Static Snow & Jagged Scanlines (x=8..20, y=12..19 -> 13x8 px)
    static_rows = [
        # Each row blends crisp white/cyan static snow, blue scanlines, and an eerie dark ring/silhouette in center!
        [gl[5], wh[6], tl[4], cw[5], gl[6], bl[4], wh[6], cw[4], gl[5], tl[3], wh[6], gl[5], bl[3]],
        [bl[3], gl[4], cw[5], bl[4], tl[3], nv[1], nv[0], nv[1], gl[5], wh[6], tl[4], cw[5], gl[4]],
        [wh[6], cw[5], gl[6], tl[4], nv[1], gl[5], wh[6], gl[5], nv[1], bl[4], gl[6], wh[5], tl[3]],
        [nv[0], bl[2], nv[1], bl[3], nv[0], cw[4], nv[0], gl[4], nv[0], tl[2], bl[3], nv[1], bl[2]],  # jagged dark glitch tear!
        [gl[6], tl[4], wh[6], gl[5], nv[1], wh[6], gl[6], cw[5], nv[1], wh[6], gl[5], cw[4], wh[6]],
        [cw[4], bl[4], gl[5], cw[5], tl[3], nv[1], nv[0], nv[1], tl[4], bl[3], wh[6], gl[5], tl[4]],
        [wh[5], gl[6], cw[5], wh[6], gl[4], bl[4], cw[5], gl[6], wh[6], tl[4], cw[4], wh[6], gl[5]],
        [tl[3], bl[3], gl[4], tl[4], cw[4], gl[5], tl[3], bl[4], gl[4], cw[4], bl[3], tl[3], bl[2]],
    ]
    for ry, row_cols in enumerate(static_rows):
        for rx, col in enumerate(row_cols):
            c.set(8 + rx, 12 + ry, col)
    # Screen bottom bezel catches bright cyan glow
    c.hline(9, 19, 20, tl[4])

    # --- Wheeled Classroom Steel AV Cart (x=5..26, y=22..45) ---
    # Upper AV cart shelf (x=5..26, y=22..25: 3px 3/4 top + 1px front lip, bathed in blue CRT static glow!)
    c.fill_rect(5, 22, 26, 24, st[2])
    c.stroke_rect(5, 22, 26, 25, ku[0])
    # Blue CRT glow pool projected onto center-left of shelf top & front lip
    c.fill_rect(8, 22, 20, 23, tl[4])
    c.hline(10, 18, 22, gl[5])
    c.hline(6, 25, 24, st[4])
    c.hline(9, 19, 24, gl[5])  # glowing cyan reflection on shelf front edge

    # Rear recessed vertical steel legs (x=8 and x=23, y=26..40)
    c.vline(8, 26, 40, ku[1])
    c.vline(23, 26, 40, ku[1])

    # Middle Cart Shelf (x=6..25, y=32..34) + Old VHS Deck (x=9..21, y=28..32)
    # Dark interior bay with cobweb on right
    _draw_cobweb_corner(c, 24, 26, -1, 1, size=4)
    # Boxy dark VHS Player on middle shelf
    c.fill_rect(9, 28, 21, 29, ku[3])  # 2px 3/4 top of VCR
    c.stroke_rect(9, 28, 21, 32, ku[0])
    c.fill_rect(10, 30, 20, 31, ku[1])
    c.hline(11, 15, 30, ib[4])  # half-ejected cassette slot
    c.set(18, 30, rd[4])        # VCR red standby/clock dot
    c.set(19, 30, rd[3])
    # Spilled dark magnetic VHS tape ribbon dangling down over middle shelf!
    c.set(13, 32, ku[1])
    c.set(12, 33, ku[2])
    c.set(13, 34, ku[0])
    c.set(12, 35, ku[1])
    c.set(13, 36, ku[2])

    # Middle steel shelf lip (y=32..34)
    c.hline(6, 25, 32, st[2])
    c.hline(6, 25, 33, st[3])
    c.hline(6, 25, 34, ku[0])

    # Bottom Cart Shelf (x=6..25, y=39..41) with dusty VHS tape boxes
    # Vertical & toppled VHS cases (y=35..39)
    c.fill_rect(9, 35, 10, 39, ku[2])
    c.vline(9, 36, 38, cr[4])  # white spine label
    c.fill_rect(11, 35, 12, 39, nv[2])
    c.vline(11, 36, 38, cw[4])
    # Toppled VHS case on right
    c.fill_rect(16, 37, 21, 39, ib[2])
    c.hline(17, 20, 38, cr[3])

    c.fill_rect(6, 39, 25, 40, st[2])
    c.hline(6, 25, 40, st[3])
    c.hline(6, 25, 41, ku[0])

    # Front Left & Right Vertical Steel Cart Posts (x=6..7 and x=24..25, y=25..42)
    for lx in (6, 24):
        c.vline(lx, 25, 42, st[3])
        c.vline(lx + 1, 25, 42, ku[1])

    # Four Rolling Caster Wheels (y=42..45)
    for wx, wy in ((6, 43), (24, 43), (8, 42), (22, 42)):
        c.fill_rect(wx, wy, wx + 1, wy + 2, ku[1])
        c.set(wx, wy, st[3])

    # Loose dangling power cord on left
    c.set(5, 20, ku[1])
    c.vline(4, 21, 27, ku[1])

    c.save("jp-j08-flicker-tv-school")


# ==============================================================================
# 9. jp-j08-sealed-locker-sch (32x48, 2x3, Class A)
# ==============================================================================
def gen_sealed_locker_sch() -> None:
    """
    Tall grey school steel locker crisscrossed with yellow caution tape,
    heavy iron chain & padlock, and faded paper talismans pasted across the seam.
    """
    c = Canvas(32, 48)
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    ch = P["cha"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 27, 46, ku[0], ku[1])

    # Class A Steel Locker Top Plane (x=5..26, y=4..10 -> 5px top + bevel + overhang)
    _draw_top_plane(
        c, 5, 4, 26, 10,
        out=ku[0], dk=ib[2], md=st[3], lt=st[4], hi=st[5], eave=ku[0],
        grain=False,
    )
    # Rust patches & heavy dust on locker top
    c.hline(19, 23, 6, ch[3])
    c.set(21, 7, ch[2])
    c.hline(8, 12, 7, ib[4])

    # Main Steel Locker Front Body (x=5..26, y=11..43)
    c.fill_rect(5, 11, 26, 43, st[3])
    c.stroke_rect(5, 11, 26, 43, ku[0])
    # Left & right outer locker frame stiles
    c.vline(6, 11, 42, st[4])
    c.vline(25, 11, 42, ib[2])
    # Double door recessed borders (left door x=7..15, right door x=16..24)
    for dx1, dx2, fill_c in ((7, 15, st[3]), (16, 24, ib[3])):
        c.fill_rect(dx1, 12, dx2, 41, fill_c)
        c.hline(dx1, dx2, 12, ku[1])
        c.hline(dx1, dx2, 41, ku[1])
    # Bowed / slightly ajar dark vertical center door gap (x=15..16)!
    c.vline(15, 12, 41, ku[0])
    c.vline(16, 18, 34, ku[0])  # ominously bowed 2px dark gap in the middle!
    # Eerie crimson glint / dark rust ooze inside & below the gap
    c.set(15, 22, rd[3])
    c.vline(15, 38, 42, mp[2])
    c.set(16, 41, mp[1])

    # Louver air vents (upper y=13..16, lower y=36..39) on both doors
    for vy in (14, 16, 36, 38):
        c.hline(9, 13, vy, ku[1])
        c.hline(9, 13, vy + 1, st[4])
        c.hline(18, 22, vy, ku[1])
        c.hline(18, 22, vy + 1, ib[4])
    # Rust streaks beneath lower vents
    c.vline(10, 39, 41, ch[3])
    c.vline(21, 39, 41, ch[2])
    # Cobweb at top-left corner of locker front
    _draw_cobweb_corner(c, 6, 11, 1, 1, size=4)

    # Yellow Hazard Caution Tape Crisscrossed in a Big X across Locker Front!
    # Diagonal 1: top-left (5, 15) -> bottom-right (26, 38)
    for i in range(22):
        tx = 5 + i
        ty = 15 + int(i * 23 / 21)
        stripe = (i % 4 == 0)
        c.set(tx, ty, ku[1] if stripe else yl[4])
        c.set(tx, ty + 1, ku[0] if ((i + 1) % 4 == 0) else yl[3])
    # Diagonal 2: top-right (26, 15) -> bottom-left (5, 38)
    for i in range(22):
        tx = 26 - i
        ty = 15 + int(i * 23 / 21)
        stripe = (i % 4 == 1)
        c.set(tx, ty, ku[1] if stripe else yl[5])
        c.set(tx, ty + 1, ku[0] if ((i + 1) % 4 == 1) else yl[4])
    # Horizontal caution tape band wrapping across upper chest (y=20..21)
    for tx in range(5, 27):
        stripe = (tx % 4 == 0)
        c.set(tx, 20, ku[1] if stripe else yl[4])
        c.set(tx, 21, ku[0] if ((tx + 1) % 4 == 0) else yl[3])

    # Faded Paper Talismans (Ofuda) pasted directly over the seam!
    # Upper vertical talisman sealing the top seam (x=14..16, y=13..18)
    _draw_ofuda(c, 14, 13, vertical=True, torn=False)
    # Lower horizontal talisman sealing the lower seam (x=12..17, y=32..34)
    _draw_ofuda(c, 12, 32, vertical=False, torn=False)

    # Heavy Iron Chain & Padlock around center handles (x=11..20, y=24..31)
    # Chain loop wrapping handles
    for cx_p, cy_p in ((11, 25), (12, 26), (13, 26), (18, 26), (19, 26), (20, 25), (12, 24), (19, 24)):
        c.set(cx_p, cy_p, st[4] if (cx_p + cy_p) % 2 == 0 else ku[1])
    # Padlock U-shackle (x=14..17, y=25..26)
    c.vline(14, 25, 26, st[5])
    c.vline(17, 25, 26, st[3])
    c.hline(15, 16, 24, st[5])
    # Heavy brass/iron padlock body (x=13..18, y=27..30)
    c.fill_rect(13, 27, 18, 30, yl[3])
    c.stroke_rect(13, 27, 18, 30, ku[0])
    c.hline(14, 17, 27, yl[4])
    c.vline(15, 28, 29, ku[0])  # dark keyhole

    # Dark steel plinth base (x=5..26, y=42..44)
    c.fill_rect(5, 42, 26, 44, ku[1])
    c.hline(6, 25, 42, st[1])
    c.hline(5, 26, 44, ku[0])

    c.save("jp-j08-sealed-locker-sch")


# ==============================================================================
# 10. jp-j08-old-school-bell-b (32x32, 2x2, Class B)
# ==============================================================================
def gen_old_school_bell_b() -> None:
    """
    Weathered red corridor emergency fire-alarm box with cracked glass cover,
    tarnished alarm gong bell, and gleaming red push button exposed inside.
    """
    c = Canvas(32, 32)
    rd = P["red"]
    mp = P["maple"]
    bk = P["brick"]
    ak = P["aka"]
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    ch = P["cha"]

    # Contact shadow & wall-mount base shadow
    c.shadow_rect(6, 26, 26, 30, ku[0], ku[1])

    # Top Red Emergency Indicator Dome Lamp (x=13..18, y=2..5)
    c.hline(13, 18, 5, st[2])  # metal lamp collar
    c.fill_rect(14, 3, 17, 4, rd[3])
    c.hline(14, 16, 2, rd[4])
    c.set(14, 3, rd[5])        # bright ruby specular
    c.set(17, 3, ku[0])        # cracked dark chip on lamp dome

    # Class B Thick Weathered Red Steel Alarm Box Top Plane (x=6..25, y=6..11 -> 4px top + bevel + eave)
    _draw_top_plane(
        c, 6, 6, 25, 11,
        out=mp[0], dk=mp[2], md=rd[2], lt=rd[3], hi=rd[4], eave=mp[0],
        grain=False,
    )
    # Dust & chipped paint exposing grey steel on top plane
    c.hline(19, 22, 7, ib[3])
    c.set(9, 8, st[3])
    c.set(10, 10, st[2])

    # Main Red Steel Box Front Face (x=6..25, y=12..27)
    c.fill_rect(6, 12, 25, 27, rd[2])
    c.stroke_rect(6, 12, 25, 27, mp[0])
    c.vline(7, 12, 26, rd[3])   # left highlight edge
    c.vline(24, 12, 26, mp[2])  # right shaded edge
    # Rust streaks & peeling paint spots
    c.vline(8, 21, 26, ch[2])
    c.vline(23, 15, 20, mp[1])
    c.set(22, 25, st[2])

    # Upper Round Red/Metal Emergency Bell Gong (cx=13, cy=15, radius ~3.5) + Peeling Kanji Plate on Right
    c.fill_ellipse(12.5, 15.5, 3.6, 3.6, mp[0])  # gong shadow housing
    c.fill_ellipse(12.5, 15.0, 3.2, 3.2, bk[3])  # tarnished red-bronze gong
    c.set(11, 13, rd[4])
    c.set(10, 14, rd[4])
    c.set(12, 13, rd[5])  # top-left bell dome sheen
    c.set(12, 15, st[5])  # central chrome striker bolt
    c.set(13, 15, ku[1])
    # Peeling vertical white kanji warning plate on upper right (x=19..22, y=13..17)
    c.fill_rect(19, 13, 22, 17, cr[4])
    c.set(22, 13, rd[2])  # peeled top-right corner
    c.vline(20, 14, 16, rd[2])
    c.set(21, 15, ku[1])

    # Lower Circular/Square Push-Button Recessed Housing with Shattered Glass Cover (x=8..23, y=19..26)
    c.stroke_rect(8, 19, 23, 26, mp[0])
    c.stroke_rect(9, 20, 22, 25, st[3])  # chrome/steel outer bezel ring
    c.set(9, 20, st[5])
    # Aged cream inner button faceplate (x=10..21, y=21..24)
    c.fill_rect(10, 21, 21, 24, cr[3])
    c.hline(10, 21, 21, ib[2])  # inner recess top shadow

    # Jagged Shattered Glass Shards clinging to left & right corners of bezel (center broken open!)
    c.set(10, 21, gl[5])
    c.set(11, 21, cw[5])
    c.set(10, 22, gl[6])
    c.set(10, 24, gl[4])
    c.set(11, 24, cw[5])
    c.set(20, 21, cw[5])
    c.set(21, 21, gl[5])
    c.set(21, 22, gl[4])
    c.set(20, 24, gl[6])
    c.set(19, 23, cw[4])  # jagged shard tip pointing toward button

    # Exposed Gleaming Crimson Emergency Push Button in center (x=14..17, y=21..24)
    c.stroke_rect(14, 21, 17, 24, ku[0])
    c.fill_rect(15, 22, 16, 23, rd[4])
    c.set(15, 22, rd[5])  # bright gleaming crimson button highlight!
    c.set(16, 23, rd[3])

    # Broken conduit pipe & dangling wire below box + fallen glass shards glinting on ground shadow
    c.vline(15, 28, 30, st[2])
    c.set(16, 28, ku[1])
    c.set(17, 29, ku[1])
    # Tiny broken glass shards on floor shadow
    c.set(11, 29, cw[5])
    c.set(19, 29, gl[5])
    c.set(20, 30, cw[4])

    c.save("jp-j08-old-school-bell-b")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-desk-vase-bully", 2, 2, "B"),
    ("jp-j08-piano-midnight-rm", 3, 3, "A"),
    ("jp-j08-anatomy-glow-night", 2, 3, "A"),
    ("jp-j08-cracked-mirror-wc", 2, 3, "A"),
    ("jp-j08-stair-13th-decal", 3, 2, "C"),
    ("jp-j08-broken-blackboard", 4, 3, "A"),
    ("jp-j08-tipped-desks-bar", 3, 2, "B"),
    ("jp-j08-flicker-tv-school", 2, 3, "A"),
    ("jp-j08-sealed-locker-sch", 2, 3, "A"),
    ("jp-j08-old-school-bell-b", 2, 2, "B"),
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
        "J08 Japanese School After-Hours, Ghost Stories & Seven Mysteries - Batch j08_b09 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j08-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_desk_vase_bully()
    gen_piano_midnight_rm()
    gen_anatomy_glow_night()
    gen_cracked_mirror_wc()
    gen_stair_13th_decal()
    gen_broken_blackboard()
    gen_tipped_desks_bar()
    gen_flicker_tv_school()
    gen_sealed_locker_sch()
    gen_old_school_bell_b()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
