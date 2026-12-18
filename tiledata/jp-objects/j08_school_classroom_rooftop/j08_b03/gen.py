#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b03
(보건실·양호실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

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
# Shared 3/4 Top-Plane Helper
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
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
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


# ==============================================================================
# 1. jp-j08-infirmary-bed-curt (48x48, 3x3, Class A)
# Japanese school infirmary white steel single bed with crisp white sheets,
# soft mint blanket, pillow and overhead ceiling-track pale curtain half-drawn.
# NO people.
# ==============================================================================
def gen_infirmary_bed_curt() -> None:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    gr = P["green"]
    cr = P["cream"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Bed, Slippers & Hanging Curtain Hem ---
    c.fill_rect(10, 42, 37, 45, pv[0])
    c.fill_rect(28, 41, 43, 43, pv[0])
    c.fill_rect(4, 34, 9, 38, pv[0])

    # Pair of green infirmary vinyl slippers neatly placed beside left side of bed (x=4..8, y=33..37)
    for sx in (4, 7):
        c.fill_rect(sx, 33, sx + 1, 36, tl[3])
        c.set(sx, 34, tl[5])  # vinyl strap gloss
        c.hline(sx, sx + 1, 37, gr[1])
        c.set(sx, 36, cr[5])  # inner sole

    # --- 2. Overhead Ceiling Curtain Track Loop in 3/4 Perspective (x=4..43, y=1..8) ---
    # Ceiling drop suspension rods at corners
    for rx in (6, 24, 41):
        c.vline(rx, 1, 3, st[3])
        c.set(rx, 1, st[5])

    # Back track rail (y=3..4) & left/right depth return rails (y=3..8)
    c.hline(5, 42, 3, st[2])
    c.hline(5, 42, 4, st[5])
    c.vline(4, 4, 7, st[2])
    c.vline(5, 4, 7, st[5])
    c.vline(42, 4, 7, st[4])
    c.vline(43, 4, 7, st[2])

    # --- 3. White Steel Pipe Infirmary Single Bed (x=10..35, y=9..44) ---
    # Back arched tubular steel headboard (x=11..34, y=9..14)
    c.hline(12, 33, 9, st[2])
    c.hline(12, 33, 10, wh[6])
    c.hline(12, 33, 11, cw[3])
    c.vline(11, 10, 15, st[2])
    c.vline(12, 10, 15, wh[6])
    c.vline(33, 10, 15, cw[4])
    c.vline(34, 10, 15, st[2])
    # Headboard vertical spindles
    for hx in (16, 20, 25, 29):
        c.vline(hx, 11, 14, cw[4])
        c.vline(hx + 1, 11, 14, st[2])

    # Under-bed dark void & side steel bedframe rail shadow
    c.fill_rect(12, 38, 33, 42, ku[0])

    # Expansive 3/4 Mattress & Bedding Top Plane (x=11..34, y=14..36 — 23px deep 3/4 top!)
    c.stroke_rect(11, 14, 34, 38, st[2])
    # Upper white sheet zone (y=15..22)
    c.fill_rect(12, 15, 33, 22, wh[5])
    c.hline(12, 32, 15, wh[6])
    c.vline(12, 15, 22, wh[6])

    # Plump 3/4 White Pillow resting at head of bed (x=15..30, y=14..19)
    c.fill_rect(15, 19, 30, 20, cw[3])  # pillow cast shadow onto sheet
    c.fill_rect(15, 14, 30, 18, wh[6])
    c.stroke_rect(15, 14, 30, 18, cw[2])
    c.hline(16, 29, 15, wh[6])
    c.hline(16, 29, 18, cw[4])  # pillow lower plump thickness
    c.hline(19, 26, 16, cw[4])  # subtle soft center pillow crease

    # Folded white sheet turn-down cuff across mattress (y=21..23)
    c.fill_rect(12, 21, 33, 22, wh[6])
    c.hline(12, 33, 23, cw[3])

    # Soothing Pale-Mint Infirmary Blanket covering lower 3/4 top surface (y=24..35)
    for y in range(24, 36):
        for x in range(12, 34):
            col = tl[5] if (x + (y - 24) < 38) else tl[4]
            if x in (17, 24) and 26 <= y <= 34:
                col = tl[4] if col == tl[5] else tl[3]  # gentle lengthwise blanket drape fold
            c.set(x, y, col)
    c.hline(12, 32, 24, wh[6])  # crisp highlight along blanket fold edge
    c.vline(12, 24, 35, tl[5])
    c.vline(33, 24, 35, tl[3])

    # Front mattress thickness & blanket overhang skirt (y=36..38)
    c.hline(12, 33, 36, tl[5])  # front 3/4 bevel highlight
    c.hline(12, 33, 37, tl[3])  # vertical blanket skirt front
    c.hline(12, 33, 38, st[3])  # white steel bedframe rail

    # Front White Tubular Steel Footboard & Legs (x=11..34, y=34..44)
    # Left & right tubular legs with dark rubber floor caps
    for lx in (11, 33):
        c.fill_rect(lx, 34, lx + 1, 43, wh[5])
        c.vline(lx, 34, 43, st[2])
        c.vline(lx + 1, 35, 42, wh[6])
        c.hline(lx, lx + 1, 44, ku[1])
    # Arched front footboard top crossbar (y=34..35), mattress skirt behind spindles (y=36..38), lower bar (y=40..41)
    c.hline(12, 33, 34, st[2])
    c.hline(12, 33, 35, wh[6])
    c.hline(13, 26, 36, tl[4])
    c.hline(13, 26, 37, tl[3])
    c.hline(13, 26, 38, st[3])
    c.hline(13, 32, 40, cw[4])
    c.hline(13, 32, 41, st[2])
    for fx in (16, 20, 24):
        c.vline(fx, 36, 39, cw[4])
        c.vline(fx + 1, 36, 39, st[2])

    # --- 4. Front Overhead Track Rail & Half-Drawn Pleated Privacy Curtains! ---
    # Front chrome ceiling rail (x=5..42, y=7..8) passing OVER the bed!
    c.hline(5, 42, 7, st[2])
    c.hline(5, 42, 8, st[6])

    # Left Gathered Tie-Back Curtain Wing (x=4..9, y=8..30)
    c.fill_rect(5, 9, 9, 29, cw[5])
    c.vline(4, 9, 28, cw[2])
    c.vline(6, 9, 29, wh[6])
    c.vline(8, 9, 29, cw[3])
    c.vline(9, 9, 28, cw[2])
    # Mint hospital mesh header band (y=9..11) + mint waist tie-back sash (y=19..20)
    c.fill_rect(5, 9, 8, 11, tl[4])
    c.hline(4, 9, 19, tl[3])
    c.hline(5, 8, 20, tl[5])
    c.hline(5, 8, 29, cw[3])

    # Right Half-Drawn Pleated Privacy Curtain screening right half of bed (x=27..42, y=8..41)
    # Curtain slider hooks along front chrome track
    for hx in range(28, 42, 3):
        c.set(hx, 7, wh[6])
        c.set(hx, 8, cw[3])

    # Upper sanitary hospital ventilation mesh band (y=9..12)
    for y in range(9, 13):
        for x in range(27, 43):
            if x in (27, 42):
                c.set(x, y, cw[2])
            elif (x + y) % 2 == 0:
                c.set(x, y, tl[4])
            else:
                c.set(x, y, cw[4])
    c.hline(28, 41, 13, cw[2])

    # Main billowing vertical pleated white/pale-mint washable curtain (y=14..40)
    # 5 rhythmic vertical accordion folds across x=28..41
    fold_tones = [
        cw[2],  # x=27 left leading edge outline
        wh[6],  # x=28 crest 1
        cw[5],  # x=29
        cw[3],  # x=30 valley 1
        wh[6],  # x=31 crest 2
        cw[5],  # x=32
        cw[3],  # x=33 valley 2
        cw[4],  # x=34
        wh[6],  # x=35 crest 3
        cw[5],  # x=36
        cw[3],  # x=37 valley 3
        wh[6],  # x=38 crest 4
        cw[5],  # x=39
        cw[3],  # x=40 valley 4
        cw[4],  # x=41
        cw[2],  # x=42 right outer edge outline
    ]
    for y in range(14, 41):
        for i, col in enumerate(fold_tones):
            x = 27 + i
            c.set(x, y, col)
    # Pale mint accent stripe near bottom hem (y=37..38) + wavy scalloped bottom hem (y=40..41)
    for i in range(1, 15):
        x = 27 + i
        c.set(x, 37, tl[5] if fold_tones[i] in (wh[6], cw[5]) else tl[4])
        if fold_tones[i] in (wh[6], cw[5]):
            c.set(x, 41, cw[4])
            c.set(x, 42, cw[2])
        else:
            c.set(x, 40, cw[2])

    # Soft shadow cast by curtain's left edge onto the bed blanket (x=26, y=15..38)
    for y in range(15, 38):
        cur = c.get(26, y)
        if cur == wh[6] or cur == wh[5]:
            c.set(26, y, cw[3])
        elif cur in (tl[5], tl[4]):
            c.set(26, y, tl[2])

    c.save("jp-j08-infirmary-bed-curt")


# ==============================================================================
# 2. jp-j08-infirmary-bed-open (32x48, 2x3, Class B)
# Single white infirmary rest bed with neatly folded pale-blue blanket,
# white pillow and classic pleated cloth ice-pack resting on nightstand.
# NO people.
# ==============================================================================
def gen_infirmary_bed_open() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadows for Open Rest Bed & Nightstand ---
    c.fill_rect(3, 42, 20, 45, pv[0])
    c.fill_rect(21, 37, 30, 40, pv[0])

    # --- 2. Left/Center: White Steel Infirmary Single Rest Bed (x=2..19, y=8..44) ---
    # Back arched white steel headboard (x=3..18, y=8..13)
    c.hline(4, 17, 8, st[2])
    c.hline(4, 17, 9, wh[6])
    c.hline(4, 17, 10, cw[3])
    c.vline(3, 9, 14, st[2])
    c.vline(4, 9, 14, wh[6])
    c.vline(17, 9, 14, cw[4])
    c.vline(18, 9, 14, st[2])
    for hx in (7, 10, 14):
        c.vline(hx, 10, 13, cw[3])

    # Under-bed shadow clearance
    c.fill_rect(4, 38, 17, 42, ku[0])

    # Mattress 3/4 Top Plane (x=3..18, y=13..36)
    c.stroke_rect(3, 13, 18, 38, st[2])
    # Crisp white bottom sheet visible on upper half (y=14..25)
    c.fill_rect(4, 14, 17, 25, wh[5])
    c.hline(4, 16, 14, wh[6])
    c.vline(4, 14, 25, wh[6])

    # Plump white pillow at head of mattress (x=5..16, y=14..18)
    c.hline(5, 16, 19, cw[3])
    c.fill_rect(5, 14, 16, 18, wh[6])
    c.stroke_rect(5, 14, 16, 18, cw[2])
    c.hline(6, 15, 15, wh[6])
    c.hline(6, 15, 17, cw[4])
    c.hline(8, 13, 16, cw[4])

    # Half-Folded Pale-Blue Blanket with angled turn-back corner! (y=23..36)
    # Turn-back diagonal fold revealing crisp white top sheet underside (y=23..26)
    c.fill_rect(4, 25, 17, 35, bl[5])
    for x in range(4, 18):
        # Diagonal fold rising toward right side for dynamic "half-folded" look
        fold_y = 25 - max(0, (x - 8) // 3)
        c.vline(x, fold_y, fold_y + 1, wh[6])  # crisp white folded sheet cuff
        c.set(x, fold_y - 1, cw[3])  # fold seam line
        c.set(x, fold_y + 2, gl[6])  # top highlight of pale-blue blanket
        for by in range(fold_y + 3, 36):
            col = bl[5] if (x + by < 44) else bl[4]
            if x == 11 and by >= 28:
                col = bl[4]
            c.set(x, by, col)

    # Front mattress/blanket thickness & steel side rail (y=36..38)
    c.hline(4, 17, 36, gl[6])
    c.hline(4, 17, 37, bl[3])
    c.hline(4, 17, 38, st[3])

    # Front White Steel Pipe Footboard & Legs (x=3..18, y=34..44)
    for lx in (3, 17):
        c.fill_rect(lx, 34, lx + 1, 43, wh[5])
        c.vline(lx, 34, 43, st[2])
        c.vline(lx + 1, 35, 42, wh[6])
        c.hline(lx, lx + 1, 44, ku[1])
    c.hline(4, 17, 34, st[2])
    c.hline(4, 17, 35, wh[6])
    c.hline(5, 16, 40, cw[4])
    c.hline(5, 16, 41, st[2])
    for fx in (7, 11, 14):
        c.vline(fx, 36, 39, cw[4])

    # --- 3. Right Side: Bedside Nightstand Cabinet + Classic Pleated Cloth Ice-Bag (氷嚢)! ---
    # White Steel Bedside Nightstand (x=21..29, y=21..38)
    # 6px 3/4 top surface (y=21..26: top plane y=21..24 + bevel y=25 + overhang y=26)
    _draw_top_plane(
        c,
        21,
        21,
        29,
        26,
        out=st[2],
        dk=cw[3],
        md=cw[4],
        lt=cw[5],
        hi=wh[6],
        eave=st[2],
    )
    # Nightstand front drawer + lower cupboard door (y=27..38)
    c.fill_rect(21, 27, 29, 38, cw[4])
    c.stroke_rect(21, 27, 29, 38, st[2])
    c.vline(22, 27, 37, wh[6])
    # Top drawer (y=27..30)
    c.hline(22, 28, 30, st[3])
    c.set(25, 28, st[5])  # tiny chrome drawer knob
    # Lower cupboard door (y=31..37)
    c.stroke_rect(22, 31, 28, 37, cw[3])
    c.vline(23, 33, 35, st[5])  # vertical door pull

    # HERO PROP on Nightstand Top: Classic Japanese Pleated Cloth Ice-Pack (氷嚢, x=22..28, y=15..23)
    # Small folded white towel pad underneath ice-bag on table top (x=22..28, y=22..24)
    c.fill_rect(22, 22, 28, 23, wh[6])
    c.hline(22, 28, 24, cw[3])

    # Plump round pleated sky-blue/teal rubberized cloth pouch (x=22..28, y=17..22)
    c.fill_ellipse(25.0, 20.0, 3.2, 2.6, bl[4])
    c.stroke_ellipse(25.0, 20.0, 3.2, 2.6, bl[2])
    # Radial cloth pleat highlights converging toward neck collar
    c.set(23, 19, gl[6])
    c.set(24, 18, wh[6])
    c.set(25, 19, gl[5])
    c.set(26, 18, gl[6])
    c.set(24, 20, gl[5])
    c.set(26, 20, bl[3])
    c.hline(24, 26, 21, bl[3])

    # Gathered cloth neck ring (y=17) + shiny ribbed aluminum screw cap at top (x=24..26, y=15..16)!
    c.hline(24, 26, 17, tl[2])
    c.fill_rect(24, 15, 26, 16, st[5])
    c.set(24, 15, wh[6])  # metallic cap glint
    c.set(26, 16, st[3])

    c.save("jp-j08-infirmary-bed-open")


# ==============================================================================
# 3. jp-j08-medicine-cabinet-gl (32x48, 2x3, Class A)
# White enameled steel medical glass cabinet stocked with green-cross first aid
# kits, amber antiseptic bottles, white gauze rolls and cotton jars.
# ==============================================================================
def gen_medicine_cabinet_gl() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    og = P["orange"]
    wd = P["wood"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.fill_rect(5, 43, 28, 45, pv[0])
    c.vline(28, 9, 44, pv[0])

    # --- Class A 3/4 White Enameled Steel Cabinet Roof (6px top plane y=4..9 + bevel y=10 + overhang y=11) ---
    _draw_top_plane(
        c,
        4,
        4,
        27,
        11,
        out=st[1],
        dk=cw[3],
        md=cw[4],
        lt=cw[5],
        hi=wh[6],
        eave=st[2],
    )

    # Small white reserve gauze/first-aid tin resting on top-left of cabinet roof (3/4 silhouette cue, x=6..12, y=2..7)
    c.hline(7, 13, 7, cw[2])
    c.fill_rect(6, 2, 12, 6, wh[6])
    c.stroke_rect(6, 2, 12, 6, st[2])
    c.hline(7, 11, 3, cw[4])  # lid seam
    c.set(9, 4, gr[3])  # tiny green cross tick on box front
    c.set(9, 5, gr[3])
    c.hline(8, 10, 5, gr[3])

    # --- Main White Steel Cabinet Body (x=4..27, y=12..43) ---
    c.fill_rect(4, 12, 27, 43, cw[4])
    c.stroke_rect(4, 12, 27, 43, st[1])
    c.vline(5, 12, 42, wh[6])  # left outer frame highlight
    c.vline(26, 12, 42, cw[2])  # right outer frame shade

    # --- Upper Double Glass-Door Showcase (x=6..25, y=13..32) ---
    # Deep dark medical glass interior (left pane x=7..14, right pane x=17..24)
    c.fill_rect(6, 13, 25, 32, st[2])
    c.fill_rect(7, 14, 24, 31, gl[0])

    # 3 Internal White Steel Shelves at y=19, y=25, y=31
    for sy in (19, 25, 31):
        c.hline(7, 24, sy, cw[4])

    # --- Shelf 1 (y=14..18): Green-Cross First-Aid Box & Stainless Cotton Canisters (脱脂綿) ---
    # Left pane: Crisp white First-Aid Box (x=8..13, y=14..18) with Green Safety Cross (+)
    c.fill_rect(8, 14, 13, 18, wh[6])
    c.vline(13, 14, 18, cw[3])
    c.hline(9, 11, 16, gr[3])
    c.vline(10, 15, 17, gr[3])
    # Right pane: Two round stainless-steel cotton jars (x=18..20 and x=21..23, y=15..18)
    for jx in (18, 21):
        c.fill_rect(jx, 15, jx + 2, 18, st[5])
        c.hline(jx, jx + 2, 15, wh[6])  # shiny domed lid
        c.vline(jx + 2, 16, 18, st[3])
        c.set(jx + 1, 17, bl[4])  # tiny label

    # --- Shelf 2 (y=20..24): Classic Amber Glass Antiseptic & Iodine Bottles! ---
    # Left pane: Tall amber bottle (x=8..10, y=20..24) + medium amber bottle (x=11..13, y=21..24)
    c.fill_rect(8, 21, 10, 24, wd[3])
    c.set(9, 20, ku[2])  # bottle cap
    c.set(8, 21, og[4])  # amber glass glint
    c.fill_rect(9, 22, 10, 23, wh[6])  # white medicine label

    c.fill_rect(11, 22, 13, 24, og[2])
    c.set(12, 21, wh[6])  # white dropper cap
    c.hline(11, 12, 23, wh[6])

    # Right pane: Ethanol bottle (blue cap, x=18..20) + dark amber tincture bottle (x=21..23)
    c.fill_rect(18, 21, 20, 24, cw[5])
    c.set(19, 20, bl[4])  # blue screw cap
    c.hline(18, 20, 22, bl[3])

    c.fill_rect(21, 21, 23, 24, wd[3])
    c.set(22, 20, rd[3])  # red cap
    c.set(21, 22, og[4])
    c.set(22, 23, wh[6])

    # --- Shelf 3 (y=26..30): Rolled White Gauze Bandages, Pink Plasters & Hydrogen Peroxide ---
    # Left pane: Neat stack of white rolled gauze bandages (包帯, x=8..13, y=27..30)
    for gx in (8, 11):
        c.fill_rect(gx, 27, gx + 2, 30, wh[6])
        c.vline(gx + 2, 27, 30, cw[3])
        c.hline(gx, gx + 1, 28, bl[4])  # sterile wrapper band
    # Right pane: Pink bandage box (x=18..20, y=27..30) + green box (x=21..23, y=26..30)
    c.fill_rect(18, 27, 20, 30, P["pink"][4])
    c.hline(18, 20, 27, wh[6])
    c.fill_rect(21, 26, 23, 30, wh[5])
    c.hline(21, 23, 27, gr[4])

    # Center Vertical Double-Door Mullion Frame & Glass Reflection Streaks!
    c.fill_rect(15, 13, 16, 32, cw[5])
    c.vline(16, 13, 32, st[3])
    # Subtle diagonal specular glass sheen on both panes
    c.line(8, 16, 11, 13, gl[5])
    c.line(18, 28, 22, 24, gl[5])
    # Tiny chrome door handles & keyhole at center mullion (y=22..24)
    c.vline(14, 22, 24, st[6])
    c.vline(17, 22, 24, st[6])

    # --- Lower Solid Steel Cupboard Doors & Base Plinth (y=33..43) ---
    c.hline(5, 26, 33, st[2])
    # Left lower door (x=6..15, y=34..41) & right lower door (x=16..25, y=34..41)
    c.stroke_rect(6, 34, 15, 41, st[2])
    c.stroke_rect(16, 34, 25, 41, st[2])
    c.vline(7, 35, 40, wh[6])
    c.vline(17, 35, 40, wh[6])
    # Recessed chrome door pulls
    c.vline(14, 36, 38, st[5])
    c.vline(17, 36, 38, st[5])
    # Crisp green medical safety cross emblem painted on left lower steel door (x=9..11, y=36..38)
    c.hline(9, 11, 37, gr[3])
    c.vline(10, 36, 38, gr[3])

    # Recessed dark steel plinth kick-plate (y=42..43)
    c.fill_rect(5, 42, 26, 43, st[2])
    c.hline(4, 27, 43, st[0])

    c.save("jp-j08-medicine-cabinet-gl")


# ==============================================================================
# 4. jp-j08-height-weight-scl (32x48, 2x3, Class A)
# Classic Japanese school health-check wooden stadiometer height rod standing
# beside a cream analog step-on mechanical weight scale.
# ==============================================================================
def gen_height_weight_scl() -> None:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    rd = P["red"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadows for Both Health-Check Instruments ---
    c.fill_rect(3, 42, 15, 45, pv[0])
    c.fill_rect(16, 42, 30, 45, pv[0])

    # ==========================================================================
    # LEFT INSTRUMENT: Classic Wooden School Stadiometer Height Rod (身長計, x=3..15)
    # ==========================================================================
    # Class A 3/4 Wooden Footplate Base (x=3..14, y=35..43: 6px top plane y=35..40 + bevel y=41 + front y=42..43)
    _draw_top_plane(
        c,
        3,
        35,
        14,
        41,
        out=dw[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[2],
        grain=True,
    )
    # Front base thickness (y=42..43)
    c.fill_rect(3, 42, 14, 43, wd[3])
    c.stroke_rect(3, 42, 14, 43, dw[1])
    c.hline(4, 13, 42, cd[4])
    # Cute heel/footprint guide marks printed on wooden stadiometer platform (x=5..6 & x=10..11, y=37..39)
    c.fill_rect(5, 37, 6, 39, wd[2])
    c.fill_rect(10, 37, 11, 39, wd[2])

    # Tall Vertical Graduated Oak Pillar rising from back-center of base (x=7..11, y=3..37)
    # Pillar 3/4 top cap (y=3..5)
    c.fill_rect(7, 3, 11, 5, cd[6])
    c.stroke_rect(7, 3, 11, 5, dw[1])
    c.hline(8, 10, 4, cd[5])

    # Pillar vertical shaft (x=7..11, y=6..37)
    c.fill_rect(7, 6, 11, 37, cd[4])
    c.vline(7, 6, 37, dw[1])
    c.vline(8, 6, 36, cd[5])  # warm oak left edge
    c.vline(11, 6, 37, dw[2])
    # Crisp white vertical centimeter ruler strip inlaid down center-right (x=9..10, y=6..36)
    c.fill_rect(9, 6, 10, 36, wh[6])
    for ty in range(7, 36, 2):
        # Major 10cm red tick every 6px, minor dark 5cm tick every 2px
        tick_col = rd[3] if ((ty - 7) % 6 == 0) else ku[2]
        c.set(10, ty, tick_col)

    # Sliding Horizontal Head-Measuring Bar projecting forward/right in 3/4 (x=6..15, y=13..16)
    # Brass/steel sliding collar around pillar (x=6..11, y=13..16) + forward wooden/white arm (x=8..15)
    c.fill_rect(6, 13, 15, 15, wh[6])
    c.stroke_rect(6, 13, 15, 16, st[1])
    c.hline(7, 14, 14, cw[5])  # 3/4 top plane of head-bar
    c.hline(7, 14, 15, wh[6])  # front bevel highlight
    c.set(6, 14, st[5])  # locking thumbscrew knob on left

    # ==========================================================================
    # RIGHT INSTRUMENT: Cream Analog Step-On Mechanical Weight Scale (体重計, x=16..29)
    # ==========================================================================
    # 1. Analog Dial Head & Neck Column at back of scale (x=17..28, y=13..33)
    # Cream enameled vertical neck column (x=21..24, y=25..33)
    c.fill_rect(21, 25, 24, 33, cr[4])
    c.vline(21, 25, 33, st[2])
    c.vline(22, 25, 33, cr[6])
    c.vline(24, 25, 33, st[2])

    # Boxy-Round 3/4 Analog Dial Housing (x=17..28, y=13..25)
    # 4px 3/4 top hood of scale head (y=13..16) + chrome front bezel (y=17..25)
    _draw_top_plane(
        c,
        18,
        13,
        27,
        17,
        out=st[1],
        dk=cr[3],
        md=cr[4],
        lt=cr[5],
        hi=cr[6],
        eave=st[3],
    )
    # Front dial bezel housing (x=17..28, y=17..25)
    c.fill_rect(17, 17, 28, 25, cr[5])
    c.stroke_rect(17, 17, 28, 25, st[1])
    c.hline(18, 27, 17, st[5])  # chrome top rim
    # Circular white analog dial face inside housing (center 22.5, 21.0, rx=4.2, ry=3.3)
    c.fill_ellipse(22.5, 21.0, 4.2, 3.3, wh[6])
    c.stroke_ellipse(22.5, 21.0, 4.2, 3.3, st[3])
    # Dial graduation ticks around arc + crisp red weight needle!
    for tx, ty in ((20, 19), (22, 19), (25, 19), (19, 21), (26, 21), (20, 23), (25, 23)):
        c.set(tx, ty, ku[3])
    c.line(22, 22, 24, 19, rd[4])  # red indicator needle pointing up-right!
    c.set(22, 22, ku[1])  # needle hub

    # 2. Class A 3/4 Step-On Weighing Platform Base (x=16..29, y=33..43)
    # Cream steel platform outer frame + 7px 3/4 top plane (y=33..39) + front bevel (y=40) + 3px front chassis (y=41..43)
    _draw_top_plane(
        c,
        16,
        33,
        29,
        41,
        out=st[1],
        dk=cr[3],
        md=cr[4],
        lt=cr[5],
        hi=cr[6],
        eave=st[2],
    )
    # Non-slip ribbed dark teal-green rubber mat inlaid on platform 3/4 top surface (x=18..27, y=34..39)
    for y in range(34, 40):
        for x in range(18, 28):
            col = tl[2] if (y % 2 == 0) else tl[1]
            if x == 18 or y == 34:
                col = tl[3]
            c.set(x, y, col)
    # Front cream enameled steel scale body (y=41..43)
    c.fill_rect(16, 41, 29, 43, cr[4])
    c.stroke_rect(16, 41, 29, 43, st[1])
    c.hline(17, 28, 41, cr[6])
    c.fill_rect(21, 42, 24, 42, st[4])  # front manufacturer badge plate

    c.save("jp-j08-height-weight-scl")


# ==============================================================================
# 5. jp-j08-eye-chart-stand (32x48, 2x3, Class A)
# Standing white Landolt-C vision test chart mounted on metal tripod stand with
# black plastic eye-occluder spoon hooked on the side.
# ==============================================================================
def gen_eye_chart_stand() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]
    gr = P["green"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under 3/4 Tripod Stand Base ---
    c.fill_ellipse(15.5, 42.5, 9.0, 2.8, pv[0])

    # --- 2. Lower Metal Tripod Stand & Telescoping Chrome Pole (y=29..45) ---
    # Back tripod leg receding up-center/left/right in 3/4 depth
    c.line(15, 39, 9, 37, st[2])
    c.line(16, 39, 22, 37, st[2])
    c.fill_rect(8, 37, 9, 38, ku[1])  # back-left rubber foot
    c.fill_rect(22, 37, 23, 38, ku[1])  # back-right rubber foot

    # Wide front-left & front-right tripod legs + center-front leg projecting forward!
    c.line(15, 40, 7, 43, st[4])
    c.line(15, 41, 8, 43, st[2])
    c.line(16, 40, 24, 43, st[4])
    c.line(16, 41, 23, 43, st[2])
    c.fill_rect(6, 43, 8, 44, ku[1])  # front-left rubber cap
    c.fill_rect(23, 43, 25, 44, ku[1])  # front-right rubber cap
    # Center front leg projecting down to y=45
    c.fill_rect(15, 40, 16, 44, st[5])
    c.fill_rect(15, 44, 16, 45, ku[1])

    # Tripod central collar hub (x=14..17, y=38..40)
    c.fill_rect(14, 38, 17, 40, st[3])
    c.hline(14, 17, 38, st[5])

    # Chrome telescoping vertical stand pole (x=15..16, y=29..38)
    c.vline(15, 29, 38, wh[6])
    c.vline(16, 29, 38, st[3])
    # Black height-adjustment locking collar & knob at y=33..34
    c.fill_rect(14, 33, 17, 34, ku[2])
    c.set(18, 33, ku[1])  # adjustment wing-knob

    # --- 3. Class A Illuminated Landolt-C Vision Lightbox Cabinet (x=6..25, y=4..29) ---
    # 5px 3/4 rectangular steel lightbox top plane (y=4..8) + bevel (y=9) + eave (y=10)
    _draw_top_plane(
        c,
        6,
        4,
        25,
        10,
        out=st[1],
        dk=st[3],
        md=st[4],
        lt=st[5],
        hi=st[6],
        eave=st[2],
    )
    # Top carrying handle / power toggle switch on top of lightbox (x=14..17, y=3..4)
    c.hline(14, 17, 3, st[2])
    c.hline(15, 16, 4, st[6])

    # Lightbox front steel frame & glowing milky-white acrylic chart face (x=6..25, y=11..29)
    c.fill_rect(6, 11, 25, 29, st[4])
    c.stroke_rect(6, 11, 25, 29, st[1])
    c.vline(7, 11, 28, st[6])
    c.vline(24, 11, 28, st[2])

    # Illuminated white Landolt-C test screen (x=8..23, y=11..27)
    c.fill_rect(8, 11, 23, 27, wh[6])
    c.hline(8, 23, 11, cw[4])  # recessed inner bezel top shadow
    c.vline(8, 11, 27, cw[4])

    # --- Crisp Iconic Japanese Landolt-C Rings (ランドルト環)! ---
    # Row 1 (0.1 / 0.2 big rings, y=13..16): Two bold 4x4 Landolt-C rings!
    # Left ring (x=10..13, y=13..16): 'C' gap on right
    c.stroke_rect(10, 13, 13, 16, ku[1])
    c.fill_rect(11, 14, 13, 15, wh[6])  # hollow center + open right gap!
    # Right ring (x=17..20, y=13..16): 'U'-inverted / gap at top
    c.stroke_rect(17, 13, 20, 16, ku[1])
    c.fill_rect(18, 13, 19, 15, wh[6])  # hollow center + open top gap!

    # Row 2 (0.4 / 0.6 medium 3x3 rings, y=18..20): Three 3x3 Landolt-C rings!
    # Ring A (x=10..12, y=18..20): gap on bottom
    c.stroke_rect(10, 18, 12, 20, ku[1])
    c.set(11, 19, wh[6])
    c.set(11, 20, wh[6])
    # Ring B (x=14..16, y=18..20): gap on left
    c.stroke_rect(14, 18, 16, 20, ku[1])
    c.set(15, 19, wh[6])
    c.set(14, 19, wh[6])
    # Ring C (x=18..20, y=18..20): gap on right
    c.stroke_rect(18, 18, 20, 20, ku[1])
    c.set(19, 19, wh[6])
    c.set(20, 19, wh[6])

    # Red/Green Astigmatism / Acuity Reference Dots on right margin (x=22)
    c.set(22, 15, rd[4])
    c.set(22, 19, gr[4])

    # Row 3 (0.8 / 1.0 small rings, y=22..23): Four crisp 2x2 broken rings
    for rx in (10, 13, 16, 19):
        c.fill_rect(rx, 22, rx + 1, 23, ku[2])
    c.set(11, 22, wh[6])
    c.set(13, 23, wh[6])
    c.set(17, 23, wh[6])
    c.set(19, 22, wh[6])

    # Row 4 (1.2 / 1.5 / 2.0 tiny bottom acuity row, y=25..26)
    for rx in (10, 12, 14, 16, 18, 20):
        c.set(rx, 25, ku[2])
        if rx % 4 == 0:
            c.set(rx, 26, ku[3])

    # --- 4. Side Hook + Black Plastic Spoon Eye-Occluder (遮眼子, x=26..29, y=18..28)! ---
    c.hline(25, 27, 18, st[4])  # side metal hook protruding from lightbox right side
    # Round black plastic spoon paddle (x=26..29, y=19..22) + slim handle hanging down (x=27..28, y=23..28)
    c.fill_rect(26, 19, 29, 22, ku[1])
    c.set(27, 19, ku[4])  # glossy curved plastic highlight on spoon head!
    c.set(26, 20, ku[3])
    c.vline(27, 23, 28, ku[1])
    c.vline(28, 23, 27, ku[2])
    c.set(27, 28, st[5])  # tiny hanging eyelet ring at bottom of handle

    c.save("jp-j08-eye-chart-stand")


# ==============================================================================
# 6. jp-j08-nurse-desk-infirm (48x32, 3x2, Class B)
# Clean white school nurse desk holding health ledger binder, red-cross
# first-aid box, thermometer cup, desk lamp and swivel chair. NO people.
# ==============================================================================
def gen_nurse_desk_infirm() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Nurse Desk & Swivel Chair ---
    c.fill_rect(4, 27, 44, 29, pv[0])

    # --- 2. Unoccupied Mint-Blue Swivel Nurse Chair tucked behind Desk (x=16..29, y=2..10) ---
    # Rounded ergonomic upholstered backrest with 3/4 top cushion rim & center spine post (NO people!)
    c.fill_rect(18, 3, 27, 7, tl[3])
    c.hline(19, 26, 2, tl[1])
    c.hline(19, 26, 3, tl[5])  # rounded 3/4 top cushion highlight
    c.vline(18, 3, 7, tl[1])
    c.vline(27, 3, 7, tl[1])
    c.fill_rect(19, 4, 26, 7, tl[4])
    c.vline(25, 4, 7, tl[3])  # ergonomic cushion contour shade
    c.hline(19, 26, 7, tl[2])
    c.fill_rect(22, 7, 23, 8, ku[2])  # chair backrest support spine stem
    # Curved loop armrests peeking on both sides behind desk edge (x=16..17 and x=28..29, y=6..8)
    c.fill_rect(16, 6, 17, 8, ku[2])
    c.set(16, 6, ku[4])
    c.fill_rect(28, 6, 29, 8, ku[2])
    c.set(28, 6, ku[4])

    # --- 3. Desk Lower Pedestals, Knee-Space & Chair Casters (x=5..42, y=18..28) ---
    # Recessed knee-space modesty panel in shadow (x=13..29, y=18..25)
    c.fill_rect(13, 18, 29, 24, cw[1])
    # Swivel chair chrome 5-star caster base peeking underneath knee-space (x=18..27, y=25..28)
    c.vline(22, 24, 26, st[4])
    c.hline(19, 26, 26, st[4])
    c.fill_rect(18, 27, 19, 28, ku[1])
    c.fill_rect(22, 27, 23, 28, ku[1])
    c.fill_rect(26, 27, 27, 28, ku[1])

    # Left steel leg panel (x=5..12, y=18..28)
    c.fill_rect(5, 18, 12, 28, cw[3])
    c.stroke_rect(5, 18, 12, 28, st[1])
    c.vline(6, 18, 27, wh[5])
    # Center shallow drawer under desktop (x=13..29, y=18..20)
    c.fill_rect(13, 18, 29, 20, cw[4])
    c.stroke_rect(13, 18, 29, 20, st[2])
    c.hline(20, 22, 19, st[5])

    # Right 3-drawer white steel pedestal (x=30..42, y=18..28)
    c.fill_rect(30, 18, 42, 28, cw[4])
    c.stroke_rect(30, 18, 42, 28, st[1])
    c.vline(31, 18, 27, wh[6])
    for dy in (21, 24):
        c.hline(31, 41, dy, st[2])
    for hy in (19, 22, 26):
        c.hline(35, 37, hy, st[5])  # chrome drawer pulls

    # --- 4. Expansive 3/4 White Infirmary Desktop (x=4..43, y=9..17) ---
    # 7px 3/4 top surface (y=9..15) + 1px front bevel (y=16) + 1px overhang shadow (y=17)
    _draw_top_plane(
        c,
        4,
        9,
        43,
        17,
        out=st[1],
        dk=cw[3],
        md=cw[4],
        lt=cw[5],
        hi=wh[6],
        eave=st[2],
    )
    # Pale-green vinyl medical desk mat centered on desktop (x=14..28, y=10..14)
    c.fill_rect(14, 10, 28, 14, tl[4])
    c.hline(14, 28, 10, tl[3])

    # --- 5. Desktop Infirmary Props: Desk Lamp, Health Ledger, Thermometer Cup, Red-Cross Box! ---
    # (A) Left: White/Chrome Gooseneck Desk Lamp (x=6..13, y=3..13)
    c.fill_ellipse(8.5, 12.5, 2.5, 1.3, cw[2])
    c.fill_ellipse(8.5, 12.0, 2.2, 1.1, wh[6])  # weighted white lamp base
    c.line(8, 11, 7, 6, st[4])  # gooseneck arm rising
    c.line(7, 6, 10, 4, st[5])  # gooseneck curving right
    # Conical white lamp shade (x=9..13, y=4..7) with warm yellow bulb glow underneath
    c.fill_rect(10, 4, 12, 6, wh[6])
    c.stroke_rect(9, 4, 13, 6, st[2])
    c.hline(10, 12, 5, wh[6])
    c.hline(10, 12, 7, yl[5])  # warm bulb glow!

    # (B) Center: Open Health Record Ledger Binder (保健室日誌, x=15..26, y=10..14)
    c.fill_rect(15, 10, 25, 14, bl[3])  # blue binder cover edge
    c.fill_rect(16, 10, 20, 13, wh[6])  # left open page
    c.fill_rect(21, 10, 24, 13, wh[5])  # right open page
    c.vline(20, 10, 13, cw[3])  # center binding gutter
    c.hline(17, 19, 11, cw[3])  # tiny ruled text lines
    c.hline(17, 19, 12, cw[3])
    c.hline(22, 23, 11, cw[3])
    c.line(26, 11, 27, 13, ku[1])  # ballpoint pen beside ledger

    # (C) Center-Right: Stainless/White Cup holding Thermometers & Tongue Depressors (x=29..32, y=7..13)
    c.fill_rect(29, 10, 32, 13, wh[6])
    c.vline(29, 10, 13, cw[3])
    c.vline(32, 10, 13, st[3])
    c.hline(29, 32, 13, st[2])
    # Thermometers & wooden depressor sticking out at top (y=7..9)
    c.vline(30, 7, 9, st[6])
    c.set(30, 7, rd[4])  # red-tip clinical thermometer
    c.vline(31, 8, 9, P["cedar"][5])
    c.set(32, 8, bl[4])  # digital thermometer cap

    # (D) Far Right: Boxy White First-Aid Box with Bold Red Cross! (救急箱, x=34..41, y=6..14)
    # 3px 3/4 lid top plane (y=6..8) + 6px front face (y=9..14)
    c.fill_rect(34, 6, 41, 14, wh[6])
    c.stroke_rect(34, 6, 41, 14, st[2])
    c.fill_rect(35, 7, 40, 8, cw[5])  # 3/4 lid top surface
    c.hline(35, 40, 9, cw[3])  # lid seam
    c.set(37, 6, st[4])  # tiny silver carry handle on lid
    c.set(38, 6, st[5])
    # Bold Red Cross (+) on front face (x=36..38, y=10..12)
    c.hline(36, 38, 11, rd[4])
    c.vline(37, 10, 12, rd[4])
    c.set(37, 11, rd[3])

    c.save("jp-j08-nurse-desk-infirm")


# ==============================================================================
# 7. jp-j08-folding-screen-med (48x32, 3x2, Class A)
# Three-panel chrome-framed hospital privacy screen with crisp pale mint-white
# washable cloth panels on tiny rolling casters.
# ==============================================================================
def gen_folding_screen_med() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Zig-Zag Ground Contact Shadow Matching 3-Panel Accordion Footprint ---
    c.fill_rect(5, 26, 17, 29, pv[0])
    c.fill_rect(17, 24, 31, 27, pv[0])
    c.fill_rect(31, 26, 43, 29, pv[0])

    # --- 2. Perpendicular 3/4 Stabilizer Legs & Tiny Rolling Casters (y=23..29) ---
    # 4 stabilizer cross-bars at x=6, x=17, x=30, x=41 extending back-to-front in 3/4!
    caster_mounts = [
        (6, 25),   # left outer leg (forward panel)
        (17, 24),  # hinge 1 leg (stepped)
        (30, 24),  # hinge 2 leg (stepped)
        (41, 25),  # right outer leg (forward panel)
    ]
    for cx, cy in caster_mounts:
        # Back caster wheel (higher Y = deeper in 3/4!)
        c.fill_rect(cx - 1, cy - 2, cx + 1, cy - 1, st[4])
        c.set(cx - 1, cy - 1, ku[1])
        # Vertical post & forward stabilizer foot bar projecting to cy+2..cy+3
        c.vline(cx, cy - 2, cy + 2, st[5])
        c.hline(cx - 1, cx + 1, cy + 2, st[6])
        # Front rolling caster wheel
        c.fill_rect(cx, cy + 3, cx + 1, cy + 3, ku[1])
        c.set(cx - 1, cy + 3, ku[2])

    # --- 3. Helper to Draw One Chrome-Framed Cloth Screen Panel in 3/4 Accordion Depth ---
    def draw_screen_leaf(x1: int, y_top: int, x2: int, y_bot: int, recessed: bool) -> None:
        # Chrome outer tubular frame with 2px 3/4 top bar thickness
        c.fill_rect(x1, y_top, x2, y_bot, st[3])
        c.hline(x1 + 1, x2 - 1, y_top, st[2])
        c.hline(x1 + 1, x2 - 1, y_top + 1, st[6])  # bright chrome top tube highlight!
        c.hline(x1 + 1, x2 - 1, y_bot - 1, st[5])
        c.hline(x1 + 1, x2 - 1, y_bot, st[2])
        c.vline(x1, y_top + 1, y_bot - 1, st[2])
        c.vline(x1 + 1, y_top + 1, y_bot - 1, st[6])
        c.vline(x2 - 1, y_top + 1, y_bot - 1, st[4])
        c.vline(x2, y_top + 1, y_bot - 1, st[1])

        # Open gap between chrome frame and taut fabric attachment (1px clinical rod margin)
        # Taut washable pale-mint & crisp-white cloth panel (x1+2..x2-2, y_top+2..y_bot-2)
        fx1, fx2 = x1 + 2, x2 - 2
        fy1, fy2 = y_top + 2, y_bot - 2
        base_mint = tl[4] if recessed else tl[5]
        shade_mint = tl[3] if recessed else tl[4]
        cloth_hi = cw[5] if recessed else wh[6]
        cloth_md = cw[4] if recessed else cw[5]

        for y in range(fy1, fy2 + 1):
            for x in range(fx1, fx2 + 1):
                # Soft mint clinical header & lower band, crisp white-mint center field
                if y <= fy1 + 2 or y >= fy2 - 2:
                    col = base_mint if (x - fx1 < (fx2 - fx1) * 0.65) else shade_mint
                else:
                    col = cloth_hi if (x - fx1 < (fx2 - fx1) * 0.6) else cloth_md
                    # Subtle vertical taut cloth tension crease folds
                    if (x - fx1) in (3, 7):
                        col = cw[3] if recessed else cw[4]
                c.set(x, y, col)
        # Top & bottom fabric hem stitching lines
        c.hline(fx1, fx2, fy1, cw[3])
        c.hline(fx1, fx2, fy1 + 3, wh[6])
        c.hline(fx1, fx2, fy2 - 3, cw[3])

    # Draw Center Recessed Panel FIRST (x=17..30, y=3..22 — shifted 2px UP in 3/4 depth!)
    draw_screen_leaf(17, 3, 30, 22, recessed=True)
    # Draw Left Forward Panel (x=4..16, y=5..24) & Right Forward Panel (x=31..43, y=5..24)
    draw_screen_leaf(4, 5, 16, 24, recessed=False)
    draw_screen_leaf(31, 5, 43, 24, recessed=False)

    # Diagonal 3/4 top connector hinge knuckles bridging y=5 (forward panels) to y=3 (recessed middle panel)!
    for hx_l, hx_r in ((16, 17), (30, 31)):
        for hy in (8, 19):
            c.hline(hx_l, hx_r, hy, st[6])
            c.hline(hx_l, hx_r, hy + 1, st[2])
    c.set(16, 4, st[5])
    c.set(31, 4, st[5])

    c.save("jp-j08-folding-screen-med")


# ==============================================================================
# 8. jp-j08-anatomy-model-sgl (32x48, 2x3, Class A)
# Classic school nurse/biology room standing white anatomical skeleton model
# mounted on a wheeled metal pole stand. (Educational specimen prop)
# ==============================================================================
def gen_anatomy_model_sgl() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sn = P["stone"]
    st = P["steel"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under 5-Caster Wheeled Stand ---
    c.fill_ellipse(15.5, 42.5, 8.2, 2.8, pv[0])

    # --- 2. Wheeled Metal Pole Stand (Behind & Below Mounted Specimen, y=2..45) ---
    # 5-star wheeled metal caster base in 3/4 depth (x=8..23, y=38..45)
    # Back two caster legs (y=38..40)
    c.line(15, 40, 10, 38, st[3])
    c.line(16, 40, 21, 38, st[3])
    c.fill_rect(9, 38, 10, 39, ku[1])
    c.fill_rect(21, 38, 22, 39, ku[1])
    # Side/front-diagonal caster legs (y=40..43)
    c.line(15, 41, 8, 42, st[5])
    c.line(16, 41, 23, 42, st[4])
    c.fill_rect(7, 42, 8, 44, ku[1])
    c.fill_rect(23, 42, 24, 44, ku[1])
    # Center front caster leg projecting forward (y=41..45)
    c.fill_rect(15, 40, 16, 43, st[6])
    c.fill_rect(15, 44, 16, 45, ku[1])

    # Heavy cast-metal stand hub collar (x=14..17, y=39..41)
    c.fill_rect(14, 39, 17, 41, st[3])
    c.hline(14, 17, 39, st[6])

    # Vertical chrome support rod running all the way up behind the skeleton to top hook (y=2..39)
    c.vline(15, 2, 39, st[5])
    c.vline(16, 2, 39, st[2])
    # Top overhanging metal hook ring clasping the top of the skull (x=15..17, y=2..4)
    c.hline(15, 17, 2, st[5])
    c.set(17, 3, st[3])

    # --- 3. Educational Ivory-White Anatomical Skeleton Specimen (y=4..38) ---
    # (A) Skull (x=12..19, y=4..11) — 3/4 rounded cranium dome + dark eye sockets + jawbone
    c.fill_rect(13, 4, 18, 8, wh[6])
    c.fill_rect(12, 5, 19, 8, cr[6])
    c.stroke_rect(12, 4, 19, 9, sn[2])
    c.set(12, 4, TRANSPARENT)
    c.set(19, 4, TRANSPARENT)
    c.hline(13, 17, 5, wh[6])  # bright top-left cranium dome highlight
    c.vline(13, 5, 7, wh[6])
    # Eye sockets & nasal hollow
    c.fill_rect(13, 7, 14, 8, ku[1])  # left orbit
    c.fill_rect(17, 7, 18, 8, ku[1])  # right orbit
    c.set(15, 8, ku[2])  # nasal cavity
    # Narrower maxilla/mandible jawbone (x=13..18, y=9..11)
    c.fill_rect(13, 9, 18, 11, cr[5])
    c.vline(13, 9, 11, sn[2])
    c.vline(18, 9, 11, sn[2])
    c.hline(14, 17, 10, sn[3])  # teeth row seam
    c.hline(14, 17, 11, sn[2])

    # Cervical neck vertebrae (x=15..16, y=12)
    c.hline(15, 16, 12, cr[5])

    # (B) Clavicles & Ribcage (x=10..21, y=13..21)
    # Shoulder girdle / clavicles (y=13)
    c.hline(10, 21, 13, wh[6])
    c.set(10, 13, sn[3])
    c.set(21, 13, sn[2])
    # Ribcage outline & individual horizontal ribs with dark intercostal spaces
    for ry, rx1, rx2 in ((14, 11, 20), (16, 11, 20), (18, 11, 20), (20, 12, 19)):
        c.hline(rx1, rx2, ry, cr[6])
        c.set(rx1, ry, sn[3])
        c.set(rx2, ry, sn[2])
        # Dark intercostal hollow gaps on left & right of central sternum (x=15..16)
        if ry < 20:
            c.hline(rx1 + 1, 14, ry + 1, ku[1])
            c.hline(17, rx2 - 1, ry + 1, ku[1])
    # Central sternum breastbone (x=15..16, y=14..19)
    c.fill_rect(15, 14, 16, 19, wh[6])
    c.vline(16, 15, 19, cr[4])

    # Lumbar spine vertebrae + metal stand clamp bracket (y=21..23)
    c.fill_rect(15, 21, 16, 23, cr[5])
    c.hline(14, 17, 22, st[4])  # steel waist mounting bracket clasping spine to stand rod!

    # (C) Butterfly-Shaped Pelvic Bone (x=11..20, y=24..26)
    c.fill_rect(11, 24, 20, 26, cr[6])
    c.stroke_rect(11, 24, 20, 26, sn[2])
    c.set(13, 25, ku[1])  # left pelvic foramen hollow
    c.set(18, 25, ku[1])  # right pelvic foramen hollow
    c.hline(12, 14, 24, wh[6])

    # (D) Hanging Articulated Arm Bones (Left x=8..9, Right x=22..23, y=14..28)
    for ax, hi_c in ((9, wh[6]), (22, cr[5])):
        c.vline(ax, 14, 19, hi_c)      # humerus
        c.set(ax, 20, sn[3])           # elbow joint
        c.vline(ax, 21, 25, cr[6])     # radius/ulna
        c.fill_rect(ax - 1 if ax == 9 else ax, 26, ax if ax == 9 else ax + 1, 27, cr[4])  # bony hand

    # (E) Suspended Leg Bones Hovering Above Stand Base (Femur + Knee + Tibia + Foot, y=27..38)
    for lx in (12, 18):
        c.vline(lx, 27, 31, wh[6])     # femur highlight
        c.vline(lx + 1, 27, 31, sn[3])
        c.hline(lx, lx + 1, 32, sn[2])  # patella knee joint
        c.vline(lx, 33, 36, cr[6])     # tibia/fibula
        c.vline(lx + 1, 33, 36, sn[3])
        # Tiny articulated skeletal foot hovering at y=37..38 (clearly mounted off floor!)
        foot_x1 = lx - 1 if lx == 12 else lx
        foot_x2 = lx + 1 if lx == 12 else lx + 2
        c.hline(foot_x1, foot_x2, 37, wh[6])
        c.hline(foot_x1, foot_x2, 38, sn[2])

    c.save("jp-j08-anatomy-model-sgl")


# ==============================================================================
# 9. jp-j08-handwash-sink-med (32x32, 2x2, Class B)
# Compact white porcelain clinic sink with chrome swan-neck faucet, pump
# disinfectant bottle, mirror and paper-towel box.
# ==============================================================================
def gen_handwash_sink_med() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    gr = P["green"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Porcelain Pedestal ---
    c.fill_rect(8, 28, 23, 30, pv[0])

    # --- 2. Upper Left: Wall-Mounted Clinic Mirror (x=4..18, y=2..13) ---
    # 2px 3/4 top frame bezel (y=2..3) + reflective glass pane (y=4..12)
    c.fill_rect(4, 2, 18, 3, st[5])
    c.hline(4, 18, 2, st[2])
    c.vline(19, 3, 13, pv[1])  # subtle wall drop shadow
    c.fill_rect(4, 3, 18, 13, wh[6])
    c.stroke_rect(4, 3, 18, 13, st[2])
    # Crisp sky-blue mirror glass with diagonal specular streaks
    for y in range(4, 12):
        for x in range(5, 18):
            d = x + y
            if d in (12, 13, 18):
                col = wh[6]
            elif d in (14, 19):
                col = gl[6]
            else:
                col = gl[5] if x < 13 else gl[4]
            c.set(x, y, col)
    c.hline(5, 17, 12, cw[4])  # small mirror bottom shelf lip

    # --- 3. Upper Right: Wall Paper-Towel Dispenser Box (ペーパータオル, x=21..28, y=4..12) ---
    # 3px 3/4 top surface (y=4..6) + white box front (y=7..11) + white towel sheet sticking out (y=11..12)
    c.vline(29, 5, 12, pv[1])
    c.fill_rect(21, 4, 28, 6, cw[5])
    c.stroke_rect(21, 4, 28, 11, st[2])
    c.hline(22, 27, 5, wh[6])
    c.fill_rect(22, 7, 27, 10, wh[6])
    c.hline(22, 27, 8, tl[4])  # clean green/mint medical stripe across dispenser front
    # Crisp white folded paper towel peeking from bottom slot (x=23..26, y=11..12)
    c.fill_rect(23, 11, 26, 12, wh[6])
    c.set(26, 12, cw[4])

    # --- 4. Lower Porcelain Clinic Washbasin & Pedestal (x=4..27, y=14..29) ---
    # White porcelain pedestal column + chrome drain pipe peek (x=10..20, y=23..29)
    c.fill_rect(11, 23, 19, 29, cw[4])
    c.vline(11, 23, 29, st[2])
    c.vline(12, 23, 28, wh[6])
    c.vline(13, 23, 28, wh[5])
    c.vline(18, 23, 28, cw[3])
    c.vline(19, 23, 29, st[2])
    c.hline(10, 20, 29, st[1])
    c.hline(11, 19, 28, wh[6])  # flared pedestal foot rim

    # Deep 3/4 Porcelain Sink Deck & Recessed Basin (x=4..27, y=14..23)
    # 7px 3/4 top deck (y=14..20) + front bevel highlight (y=21) + front porcelain apron (y=22..23)
    c.fill_rect(4, 14, 27, 23, wh[5])
    c.stroke_rect(4, 14, 27, 23, st[2])
    c.hline(5, 26, 15, wh[6])
    c.vline(5, 15, 21, wh[6])

    # Recessed oval porcelain washbowl on left/center of deck (x=6..19, y=16..20)
    c.fill_rect(6, 16, 19, 19, cw[3])
    c.hline(6, 19, 16, cw[2])  # inner back basin wall shadow in 3/4
    c.fill_rect(7, 18, 18, 19, cw[4])
    c.fill_rect(10, 18, 15, 19, gl[5])  # clean water shimmer inside bowl
    c.set(12, 18, st[1])  # chrome drain hole
    c.set(13, 16, st[4])  # overflow slot

    # Thick porcelain front apron (y=21..23)
    c.hline(5, 26, 21, wh[6])  # 3/4 front lip highlight
    c.hline(5, 26, 22, cw[4])
    c.hline(5, 26, 23, st[2])

    # --- 5. Chrome Swan-Neck Clinic Faucet & Blue-Label Pump Disinfectant Bottle! ---
    # High-arc chrome swan-neck medical faucet (x=11..15, y=10..16)
    c.fill_rect(11, 14, 13, 15, st[4])  # faucet base collar
    c.vline(12, 10, 14, st[6])          # bright vertical swan neck
    c.hline(12, 14, 10, st[6])          # top arch
    c.set(14, 11, st[5])                # downward spout tip
    c.set(14, 13, gl[6])                # tiny sparkling water drop!
    c.hline(9, 11, 14, st[6])           # medical elbow/wrist lever handle

    # Iconic Pump Alcohol Hand-Disinfectant Bottle on right sink deck (消毒液, x=21..25, y=12..19)
    c.fill_rect(21, 15, 25, 19, wh[6])
    c.stroke_rect(21, 15, 25, 19, cw[2])
    c.vline(22, 15, 18, wh[6])
    c.fill_rect(22, 16, 24, 18, bl[4])  # crisp blue clinical alcohol label!
    c.set(23, 17, wh[6])                # label cross/text dot
    # Pump collar & left-pointing pump nozzle (y=12..14)
    c.vline(23, 13, 14, cw[4])
    c.hline(20, 24, 12, wh[6])
    c.set(20, 13, gl[6])

    c.save("jp-j08-handwash-sink-med")


# ==============================================================================
# 10. jp-j08-first-aid-cart (32x32, 2x2, Class B)
# Two-tier stainless-steel wheeled medical treatment trolley holding kidney
# tray, bandage rolls, medical scissors and spray bottle.
# ==============================================================================
def gen_first_aid_cart() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    og = P["orange"]
    wd = P["wood"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under 4-Caster Medical Trolley ---
    c.fill_rect(5, 27, 27, 29, pv[0])

    # --- 2. Back Frame Legs & Back Swivel Casters (3/4 Depth Offset, y=8..26) ---
    for bx in (7, 24):
        c.vline(bx, 15, 24, st[3])
        c.fill_rect(bx, 25, bx + 1, 26, ku[2])  # back caster wheels higher in Y!

    # --- 3. Lower Stainless-Steel Shelf & Medical Supplies (x=5..26, y=18..25) ---
    # 5px 3/4 lower shelf top plane (y=18..22) + front bevel (y=23) + stainless lip (y=24)
    _draw_top_plane(
        c,
        5,
        18,
        26,
        24,
        out=st[1],
        dk=st[3],
        md=st[4],
        lt=st[5],
        hi=st[6],
        eave=st[2],
    )
    # Supplies stocked on lower shelf:
    # (a) White green-cross dressing pack box on left (x=8..13, y=16..21)
    c.fill_rect(8, 16, 13, 21, wh[6])
    c.stroke_rect(8, 16, 13, 21, cw[2])
    c.hline(10, 12, 19, gr[3])
    c.vline(11, 18, 20, gr[3])
    # (b) Round stainless cotton canister in center (x=15..18, y=16..21)
    c.fill_rect(15, 17, 18, 21, st[5])
    c.hline(15, 18, 16, wh[6])
    c.vline(18, 17, 21, st[3])
    # (c) Brown amber antiseptic bottle on right (x=20..22, y=16..21)
    c.fill_rect(20, 17, 22, 21, wd[3])
    c.set(21, 16, wh[6])
    c.set(20, 18, og[4])
    c.set(21, 19, wh[6])

    # --- 4. Side Chrome Push-Handles & Front Vertical Corner Posts ---
    # Curved tubular side handles at left (x=3..4, y=6..13) & right (x=27..28, y=6..13)
    c.vline(3, 7, 12, st[5])
    c.set(4, 6, st[6])
    c.set(4, 12, st[4])
    c.vline(28, 7, 12, st[4])
    c.set(27, 6, st[6])
    c.set(27, 12, st[3])

    # Front vertical stainless corner legs (x=5..6 and x=25..26, y=8..26) + front swivel casters (y=27..29)
    for fx in (5, 25):
        c.vline(fx, 14, 26, st[2])
        c.vline(fx + 1, 14, 26, st[6])
        # Chrome caster fork + dark rubber wheel
        c.hline(fx, fx + 1, 26, st[5])
        c.fill_rect(fx, 27, fx + 1, 29, ku[1])
        c.set(fx, 27, ku[4])

    # --- 5. Upper Stainless-Steel Treatment Tray (x=5..26, y=7..15) ---
    # 7px 3/4 top tray plane (y=7..13) + shiny chrome front lip (y=14) + under-tray shadow (y=15)
    _draw_top_plane(
        c,
        5,
        7,
        26,
        15,
        out=st[1],
        dk=st[3],
        md=st[4],
        lt=st[5],
        hi=st[6],
        eave=st[2],
    )
    # 1px raised stainless guard rail around back & sides of upper tray (y=6..7)
    c.hline(6, 25, 6, st[5])

    # --- 6. Hero Medical Props on Upper Tray: Kidney Tray + Scissors, Bandages, Spray Bottle! ---
    # (A) Curved Stainless Kidney Dish (膿盆, x=7..13, y=9..12) + Glinting Medical Scissors!
    c.fill_rect(7, 9, 13, 12, st[2])
    c.fill_rect(8, 10, 12, 11, st[3])
    c.hline(8, 12, 9, wh[6])  # curved kidney rim highlight
    c.set(7, 12, st[5])
    c.set(13, 12, st[5])
    # Crossed silver surgical scissors resting across kidney tray (x=9..13, y=8..11)
    c.line(9, 11, 13, 8, wh[6])
    c.set(12, 8, st[3])  # finger ring loop 1
    c.set(13, 9, st[3])  # finger ring loop 2

    # (B) Rolled White Gauze Bandages & Red/Pink Medical Tape in center (x=15..19, y=8..12)
    c.fill_rect(15, 8, 17, 12, wh[6])
    c.vline(17, 8, 12, cw[3])
    c.hline(15, 16, 9, cw[4])  # spiral roll top
    c.fill_rect(18, 10, 19, 12, rd[4])  # red/pink surgical tape roll
    c.set(18, 10, wh[6])

    # (C) Tall Antiseptic Trigger-Spray Bottle on right (消毒スプレー, x=21..24, y=3..12)
    c.fill_rect(21, 7, 24, 12, wh[6])
    c.vline(24, 7, 12, cw[3])
    c.fill_rect(21, 9, 23, 11, tl[4])  # teal-green medical label
    c.set(22, 10, wh[6])
    # Neck & trigger spray head pointing left (x=20..24, y=3..6)
    c.vline(22, 5, 6, tl[3])
    c.hline(20, 23, 3, wh[6])
    c.hline(20, 23, 4, cw[4])
    c.set(20, 5, rd[4])  # red spray trigger lever!

    c.save("jp-j08-first-aid-cart")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-infirmary-bed-curt", 3, 3, "A"),
    ("jp-j08-infirmary-bed-open", 2, 3, "B"),
    ("jp-j08-medicine-cabinet-gl", 2, 3, "A"),
    ("jp-j08-height-weight-scl", 2, 3, "A"),
    ("jp-j08-eye-chart-stand", 2, 3, "A"),
    ("jp-j08-nurse-desk-infirm", 3, 2, "B"),
    ("jp-j08-folding-screen-med", 3, 2, "A"),
    ("jp-j08-anatomy-model-sgl", 2, 3, "A"),
    ("jp-j08-handwash-sink-med", 2, 2, "B"),
    ("jp-j08-first-aid-cart", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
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
        "J08 Japanese School Infirmary (Hokenshitsu) - Batch j08_b03 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (260 - up.height) // 2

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
    gen_infirmary_bed_curt()
    gen_infirmary_bed_open()
    gen_medicine_cabinet_gl()
    gen_height_weight_scl()
    gen_eye_chart_stand()
    gen_nurse_desk_infirm()
    gen_folding_screen_med()
    gen_anatomy_model_sgl()
    gen_handwash_sink_med()
    gen_first_aid_cart()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
