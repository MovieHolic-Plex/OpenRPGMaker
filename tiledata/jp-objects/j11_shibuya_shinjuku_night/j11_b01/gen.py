#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Japanese Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b01
(시부야 스크램블·하치코·도심 랜드마크 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned metro stairs, smoking booth & crepe window!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides)
"""

from __future__ import annotations

import json
import math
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


def _draw_glyphs(
    c: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: RGBA,
    shadow: RGBA | None = None,
    spacing: int = 1,
) -> None:
    """Compact 3x5 / 4x5 pixel font helper for crisp 1x readable Shibuya signage."""
    font_map: dict[str, list[str]] = {
        "A": ["010", "101", "111", "101", "101"],
        "B": ["110", "101", "110", "101", "110"],
        "C": ["111", "100", "100", "100", "111"],
        "D": ["110", "101", "101", "101", "110"],
        "E": ["111", "100", "110", "100", "111"],
        "F": ["111", "100", "110", "100", "100"],
        "G": ["111", "100", "101", "101", "111"],
        "H": ["101", "101", "111", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "J": ["001", "001", "001", "101", "111"],
        "K": ["101", "101", "110", "101", "101"],
        "L": ["100", "100", "100", "100", "111"],
        "M": ["10001", "11011", "10101", "10001", "10001"],
        "N": ["1001", "1101", "1011", "1001", "1001"],
        "O": ["111", "101", "101", "101", "111"],
        "P": ["111", "101", "111", "100", "100"],
        "R": ["110", "101", "110", "101", "101"],
        "S": ["111", "100", "111", "001", "111"],
        "T": ["111", "010", "010", "010", "010"],
        "U": ["101", "101", "101", "101", "111"],
        "V": ["101", "101", "101", "101", "010"],
        "W": ["10001", "10001", "10101", "11011", "10001"],
        "X": ["101", "101", "010", "101", "101"],
        "Y": ["101", "101", "010", "010", "010"],
        "Z": ["111", "001", "010", "100", "111"],
        "8": ["111", "101", "111", "101", "111"],
        "2": ["111", "001", "111", "100", "111"],
    }
    cx = x0
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        rows = font_map.get(ch)
        if not rows:
            cx += 3
            continue
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    if shadow is not None:
                        c.set(cx + rx, y0 + ry + 1, shadow)
                    c.set(cx + rx, y0 + ry, fg)
        cx += gw + spacing


# ==============================================================================
# 1. jp-j11-shibuya-dog-statue (32x48, 2x3, Class A) — 시부야 충견 동상(하치코풍)
# ==============================================================================
def gen_shibuya_dog_statue() -> None:
    """
    Iconic bronze seated Akita dog statue mounted on a stepped granite stone
    plinth outside a bustling Tokyo station plaza.
    """
    c = Canvas(32, 48)
    cn = P["concrete"]
    st = P["stone"]
    pv = P["pavement"]
    ch = P["cha"]
    wd = P["wood"]
    yl = P["yellow"]
    md = P["midori"]
    fl = P["foliage"]
    rd = P["red"]
    wh = P["white"]
    kr = P["kuro"]

    # Ground contact shadow beneath stepped plaza plinth
    c.shadow_rect(3, 42, 28, 46, pv[0], pv[1])

    # --- 1. Lower Stepped Granite Plaza Curb Base (x=3..28, y=38..45) ---
    _draw_top_plane(c, 3, 38, 28, 41, st[0], cn[2], cn[3], cn[4], cn[5], st[1], grain=True)
    c.fill_rect(3, 42, 28, 45, st[0])
    c.fill_rect(4, 42, 27, 44, cn[3])
    c.hline(4, 27, 42, cn[4])
    c.vline(4, 42, 44, cn[5])
    c.vline(27, 42, 44, cn[2])
    # Granite masonry block joints on lower step
    for jx in (10, 16, 22):
        c.vline(jx, 42, 44, cn[1])

    # --- 2. Tall Granite Monument Pedestal (Class A 6px 3/4 Top Slab, x=5..26, y=23..39) ---
    _draw_top_plane(c, 5, 23, 26, 28, st[0], cn[3], cn[4], cn[5], cn[6], st[1], grain=True)
    # Strict vertical granite pedestal body (x=5..26, y=29..39)
    c.fill_rect(5, 29, 26, 39, st[0])
    c.fill_rect(6, 29, 25, 38, cn[3])
    c.vline(6, 29, 38, cn[5])
    c.vline(7, 29, 38, cn[4])
    c.vline(25, 29, 38, cn[2])
    # Subtle carved granite block horizontal course seam
    c.hline(6, 25, 34, cn[2])
    c.vline(15, 35, 38, cn[2])

    # Recessed Bronze Commemorative Plaque ("忠犬ハチ公", x=9..22, y=30..36)
    c.fill_rect(9, 30, 22, 36, ch[0])
    c.fill_rect(10, 31, 21, 35, ch[2])
    c.hline(10, 21, 31, ch[4])
    c.vline(10, 31, 35, ch[4])
    # Golden engraved vertical/horizontal kanji calligraphy strokes + corner rivets
    c.set(10, 31, yl[4])
    c.set(21, 31, yl[4])
    c.set(10, 35, yl[3])
    c.set(21, 35, yl[3])
    for kx in (12, 15, 18, 20):
        c.vline(kx, 32, 34, yl[4] if kx < 18 else yl[3])
    c.hline(12, 13, 33, yl[5])
    c.hline(15, 16, 32, yl[5])

    # Small fresh flower bouquet tribute resting on lower granite step left (x=5..9, y=39..42)
    c.fill_rect(5, 40, 8, 41, fl[3])
    c.set(5, 40, fl[5])
    c.set(6, 39, rd[4])
    c.set(7, 40, yl[5])
    c.set(8, 39, wh[6])

    # --- 3. Bronze Plinth Plate under Statue Paws (x=8..23, y=22..25) ---
    c.fill_rect(8, 23, 23, 25, ch[0])
    c.hline(9, 22, 23, ch[4])
    c.hline(9, 22, 24, ch[2])

    # --- 4. Iconic Seated Bronze Akita Dog Statue (Hachiko-style, x=8..24, y=3..24) ---
    # Patinated cast bronze palette: ch[0] deep outline, ch[1..2] shadow bronze,
    # ch[3..4] warm mid bronze, ch[5..6] / yl[4] polished snout/brow/paw highlights,
    # md[2..3] subtle aged verdigris patina in sheltered folds!

    # Curled Akita Spitz Tail arching proudly behind right haunch (x=20..24, y=13..21)
    c.fill_rect(20, 14, 23, 20, ch[0])
    c.fill_rect(21, 14, 23, 19, ch[3])
    c.set(22, 13, ch[0])
    c.set(21, 13, ch[4])
    c.set(22, 14, ch[5])
    c.set(20, 16, md[2])  # inner tail curl patina shadow

    # Seated Haunches & Broad Muscular Torso (x=9..21, y=12..23)
    c.fill_rect(9, 13, 20, 22, ch[0])
    c.fill_rect(10, 13, 19, 22, ch[2])
    # Broad Akita chest ruff illuminated from top-left (x=10..17, y=12..18)
    c.fill_rect(10, 12, 17, 17, ch[4])
    c.fill_rect(11, 12, 15, 15, ch[5])
    c.set(12, 13, ch[6])
    c.set(13, 14, ch[6])
    # Subtle verdigris patina in lower belly/leg crease
    c.vline(14, 18, 21, md[2])
    c.set(18, 20, md[2])

    # Seated Hind Haunch on Right (x=17..20, y=17..22)
    c.fill_rect(17, 17, 20, 22, ch[2])
    c.vline(18, 17, 21, ch[3])
    c.set(20, 22, ch[3])

    # Planted Upright Front Legs & Polished Bronze Paws (x=10..12 and x=15..17, y=17..23)
    # Left front leg (brighter)
    c.fill_rect(10, 17, 12, 23, ch[4])
    c.vline(10, 17, 22, ch[5])
    c.hline(9, 12, 23, ch[5])
    c.set(9, 23, yl[4])  # rubbed shiny bronze paw toe!
    # Right front leg
    c.fill_rect(15, 17, 17, 23, ch[3])
    c.vline(15, 17, 22, ch[4])
    c.hline(15, 17, 23, ch[5])
    c.set(15, 23, yl[4])  # rubbed shiny bronze paw toe!

    # Bronze Collar / Harness Band around Neck (x=10..18, y=11..12)
    c.hline(10, 17, 11, wd[1])
    c.hline(11, 16, 12, yl[3])
    c.set(13, 12, yl[5])  # collar buckle tag

    # Noble Akita Head (x=9..18, y=5..11)
    c.fill_rect(10, 5, 17, 10, ch[0])
    c.fill_rect(10, 6, 17, 10, ch[4])
    c.hline(11, 16, 5, ch[5])
    c.set(12, 5, ch[6])
    # Left Upright Pointed Akita Ear (x=9..11, y=3..5)
    c.set(10, 3, ch[0])
    c.hline(9, 11, 4, ch[0])
    c.set(10, 4, ch[5])
    c.set(10, 5, ch[3])
    # Right Iconic Drooped/Folded Ear (Hachiko's famous drooping ear! x=16..19, y=5..7)
    c.hline(16, 18, 5, ch[0])
    c.fill_rect(17, 6, 19, 7, ch[3])
    c.set(19, 7, ch[0])
    c.set(18, 6, ch[5])

    # Sculpted Bronze Eyes, Cheek Planes & Forward Muzzle Snout (x=11..16, y=7..10)
    c.set(11, 7, kr[0])   # left bronze eye
    c.set(15, 7, kr[0])   # right bronze eye
    # Projecting sculpted muzzle with shiny tourist-rubbed golden-bronze nose tip!
    c.fill_rect(12, 8, 15, 10, ch[5])
    c.hline(12, 14, 8, ch[6])
    c.set(13, 8, kr[0])   # bronze nose tip
    c.set(12, 8, yl[5])   # gleaming specular glint on snout
    c.hline(12, 14, 10, ch[1])  # mouth line shadow

    c.save("jp-j11-shibuya-dog-statue")


# ==============================================================================
# 2. jp-j11-scramble-signal-pl (32x64, 2x4, Class A) — 시부야 스크램블 대형 신호등
# ==============================================================================
def gen_scramble_signal_pl() -> None:
    """
    Tall galvanized steel Tokyo intersection traffic signal gantry with
    horizontal vehicle lights, pedestrian walk signals and street name plaque.
    """
    c = Canvas(32, 64)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pv = P["pavement"]

    # Ground contact shadow under mast base and cantilevered arm projection
    c.shadow_rect(2, 58, 14, 62, pv[0], pv[1])
    c.shadow_rect(14, 59, 28, 61, pv[1], None)

    # --- 1. Heavy Galvanized Steel Mast Pole on Left (x=4..9, y=3..60) ---
    # 4px Elliptical 3/4 Top Cap on Mast Column (x=4..9, y=3..6)
    c.fill_rect(5, 3, 8, 6, sl[0])
    c.fill_rect(4, 4, 9, 5, sl[0])
    c.hline(5, 8, 4, wh[6])
    c.hline(5, 8, 5, cw[4])
    # Cylindrical Steel Shaft (x=4..9, y=7..55)
    for y in range(7, 56):
        c.set(4, y, sl[0])
        c.set(5, y, sl[4])
        c.set(6, y, cw[5])
        c.set(7, y, sl[5])
        c.set(8, y, sl[3])
        c.set(9, y, sl[0])
    # Welded steel collar rings along mast
    for ry in (12, 26, 48):
        c.hline(4, 9, ry, sl[1])
        c.hline(5, 8, ry + 1, wh[6])

    # Bolted Octagonal Steel Flange Base & Concrete Anchor Pad (x=2..11, y=55..60)
    _draw_top_plane(c, 2, 55, 11, 58, sl[0], sl[2], sl[4], cw[4], wh[6], sl[1])
    c.fill_rect(2, 59, 11, 60, sl[0])
    c.hline(3, 10, 59, sl[3])
    for bx in (3, 6, 9):
        c.set(bx, 56, wh[6])  # anchor bolts

    # --- 2. Overhead Cantilever Gantry Arm & Bilingual "SHIBUYA" Intersection Plaque ---
    # Upper diagonal steel tension strut (x=9..21, y=6..10)
    c.line(9, 7, 21, 10, sl[2])
    c.line(9, 6, 21, 9, sl[5])
    # Main horizontal galvanized cantilever beam (x=9..30, y=10..13)
    c.hline(9, 30, 10, sl[0])
    c.hline(9, 29, 11, wh[6])
    c.hline(9, 29, 12, sl[4])
    c.hline(9, 30, 13, sl[1])
    c.vline(30, 10, 13, sl[0])

    # Bilingual Tokyo Blue Intersection Name Plaque ("渋谷駅前 / SHIBUYA", x=11..29, y=2..9)
    # 2px slim top bevel rim + crisp royal-blue enamel face
    c.fill_rect(11, 2, 29, 9, nv[0])
    c.hline(12, 28, 2, cw[5])
    c.fill_rect(12, 3, 28, 8, bl[2])
    c.stroke_rect(12, 3, 28, 8, cw[5])
    # Crisp separated white kanji glyphs ("渋谷駅") on y=4..5 + subtle light-blue romaji ticks on y=6
    for kx in (14, 18, 22, 25):
        c.fill_rect(kx, 4, kx + 1, 5, wh[6])
    for rx in range(14, 27, 2):
        c.set(rx, 7, bl[5])
    c.hline(13, 27, 8, cw[5])

    # --- 3. Horizontal 3-Lens Tokyo LED Vehicle Traffic Signal Head (x=11..30, y=14..24) ---
    # Class A 4px 3/4 White/Silver Signal Hood Top (x=11..30, y=14..17)
    _draw_top_plane(c, 11, 14, 30, 17, sl[0], cw[2], cw[4], cw[5], wh[6], sl[1])
    # Signal Front Casing (x=11..30, y=18..24)
    c.fill_rect(11, 18, 30, 24, sl[0])
    c.fill_rect(12, 18, 29, 23, cw[3])
    # Three dark hooded circular lens bays: Left (unlit green), Center (unlit amber), Right (GLOWING RED for All-Walk Scramble!)
    # Left unlit teal-green bay (x=13..16, y=19..22)
    c.fill_rect(13, 18, 16, 22, kr[0])
    c.fill_rect(14, 20, 15, 21, tl[1])
    c.set(14, 20, tl[2])
    # Center unlit amber bay (x=19..22, y=19..22)
    c.fill_rect(19, 18, 22, 22, kr[0])
    c.fill_rect(20, 20, 21, 21, yl[1])
    c.set(20, 20, yl[2])
    # Right VIVID GLOWING RED stop signal (x=25..28, y=19..22 — cars stopped so Shibuya pedestrians scramble!)
    c.fill_rect(25, 18, 28, 22, kr[0])
    c.fill_rect(25, 19, 28, 22, rd[3])
    c.fill_rect(26, 20, 27, 21, rd[5])
    c.set(26, 20, yl[5])  # intense LED center hotspot
    c.set(24, 20, rd[2])  # subtle red halo spill on casing

    # --- 4. Shibuya Pedestrian Walk Signal Box & Countdown Display (x=11..21, y=27..41) ---
    # Steel mounting bracket arms from mast (x=9..11, y=30 and y=38)
    c.hline(9, 11, 30, sl[2])
    c.hline(9, 11, 29, sl[5])
    c.hline(9, 11, 38, sl[2])
    c.hline(9, 11, 37, sl[5])
    # Pedestrian Signal Box Class A 4px 3/4 Top Hood (x=11..21, y=27..30)
    _draw_top_plane(c, 11, 27, 21, 30, sl[0], cw[2], cw[4], cw[5], wh[6], sl[1])
    c.fill_rect(11, 31, 21, 41, sl[0])
    c.fill_rect(12, 31, 20, 40, cw[4])
    # Upper Window: Unlit Red Standing Figure (x=13..19, y=31..34)
    c.fill_rect(13, 31, 19, 34, kr[0])
    c.set(16, 32, rd[1])
    c.vline(16, 33, 34, rd[0])
    # Lower Window: BRIGHT GLOWING EMERALD/CYAN WALKING FIGURE + Countdown Bar! (x=13..19, y=36..39)
    c.fill_rect(13, 36, 19, 39, kr[0])
    c.set(15, 36, wh[6])   # walking pictogram head glint
    c.hline(14, 16, 37, tl[5])
    c.set(14, 38, tl[5])   # striding leg L
    c.set(16, 38, gn[5])   # striding leg R
    c.vline(18, 36, 38, gn[4])  # vertical green LED countdown bar!

    # --- 5. Mid-Pole Signal Controller Cabinet & Yellow Acoustic Pushbutton Box ---
    # Signal Controller Box on Left/Front of Pole (x=3..10, y=40..48)
    _draw_top_plane(c, 3, 40, 10, 43, sl[0], sl[2], cw[3], cw[4], wh[6], sl[1])
    c.fill_rect(3, 44, 10, 48, sl[0])
    c.fill_rect(4, 44, 9, 47, cw[3])
    c.vline(4, 44, 47, cw[5])
    c.set(8, 45, kr[1])   # keyhole latch
    c.set(5, 45, yl[4])   # high-voltage sticker

    # Iconic Yellow Japanese Pedestrian Push-Button / Audio Guidance Box (x=5..9, y=50..54)
    c.fill_rect(5, 50, 9, 54, kr[0])
    c.fill_rect(6, 51, 8, 53, yl[4])
    c.hline(6, 8, 51, yl[5])
    c.set(7, 52, rd[4])   # center push button

    c.save("jp-j11-scramble-signal-pl")


# ==============================================================================
# 3. jp-j11-shibuya-led-screen (64x48, 4x3, Class A) — 대형 교차로 전광판 스크린
# ==============================================================================
def gen_shibuya_led_screen() -> None:
    """
    Massive bright LED Tokyo urban crossing billboard screen displaying vibrant
    neon music-video graphics and scrolling news ticker. ZERO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 42, 61, 46, pv[0], pv[1])

    # --- 1. Class A Monumental 7px Orthographic 3/4 Steel Billboard Roof Housing (x=2..61, y=2..8) ---
    _draw_top_plane(c, 2, 2, 61, 8, kr[0], kr[2], sl[2], sl[3], sl[5], kr[1])
    # Rooftop HVAC cooling louvers & twin LED accent beacon pods along top slab
    for vx in range(9, 54, 9):
        c.fill_rect(vx, 4, vx + 5, 5, kr[1])
        c.hline(vx, vx + 5, 4, sl[4])
    c.fill_rect(5, 3, 7, 5, tl[4])
    c.set(5, 3, wh[6])
    c.fill_rect(56, 3, 58, 5, pk[4])
    c.set(56, 3, wh[6])

    # --- 2. Outer Architectural Dark-Steel Frame & Line-Array Speakers (x=2..61, y=9..39) ---
    c.fill_rect(2, 9, 61, 39, kr[0])
    c.fill_rect(3, 9, 60, 38, kr[1])
    c.vline(3, 9, 38, sl[3])
    c.vline(60, 9, 38, kr[0])

    # Left & Right Vertical Concert Line-Array Speaker Grilles flanking LED Matrix (x=4..6 and x=57..59, y=10..37)
    for sx in (4, 57):
        c.fill_rect(sx, 10, sx + 2, 37, kr[0])
        for sy in range(11, 37, 3):
            c.hline(sx, sx + 2, sy, sl[2])
            c.set(sx + 1, sy + 1, sl[4])
        c.set(sx + 1, 10, tl[5])  # active audio indicator LED

    # --- 3. Giant High-Brightness Shibuya LED Video Matrix (x=7..56, y=10..33) ---
    # Deep night electro-indigo sky canvas with vibrant J-Pop / Cyber-Shibuya abstract MV visuals (ZERO people!)
    for y in range(10, 34):
        for x in range(7, 57):
            # Subtle diagonal cyber-gradient + 2px LED matrix pitch feel
            band = (x - 7) + (y - 10) * 2
            if band < 26:
                col = nv[1]
            elif band < 52:
                col = nv[2]
            elif band < 74:
                col = bl[1]
            else:
                col = nv[0]
            if y % 2 == 0 and x % 4 == 0 and col != nv[0]:
                col = bl[2] if col == nv[2] else nv[1]
            c.set(x, y, col)

    # Neon Synthwave Glowing Disc & Concentric Cyber Rings on Left-Center of Screen (cx=21, cy=21)
    c.fill_ellipse(21.0, 20.5, 8.2, 7.5, pk[2])
    c.fill_ellipse(21.0, 20.0, 6.5, 6.0, pk[4])
    c.fill_ellipse(21.0, 19.5, 4.6, 4.2, yl[4])
    c.fill_ellipse(20.5, 19.0, 2.8, 2.5, wh[6])
    # Synthwave horizontal slice lines cutting lower half of neon sun!
    for sy in (21, 23, 25, 27):
        c.hline(12, 30, sy, nv[1])
    # Orbiting electric-cyan diagonal laser ring across the sun
    c.line(10, 26, 32, 14, tl[5])
    c.line(11, 26, 32, 15, wh[6])

    # Crisp Neon Headline Typography ("SHIBUYA" + "LIVE!", x=33..55, y=12..23)
    # Glowing pink/white badge "LIVE" at top-right of screen (x=45..55, y=11..15)
    c.fill_rect(45, 11, 55, 15, rd[3])
    c.hline(45, 55, 11, pk[4])
    c.set(46, 13, wh[6])  # live dot
    for lx in (48, 50, 52, 54):
        c.vline(lx, 12, 14, wh[6])

    # Bold cyan/white stylized MV title "BEAT" on right half (x=34..54, y=17..22)
    _draw_glyphs(c, 34, 17, "BEAT", wh[6], shadow=tl[4], spacing=1)
    # Sparkling pixel stars & musical eighth-note icon (x=10..14, y=12..16 & x=51..54, y=24..27)
    c.set(11, 13, wh[6])
    c.hline(10, 12, 13, yl[5])
    c.vline(11, 12, 14, yl[5])
    c.set(11, 13, wh[6])
    # Musical note icon in bright yellow/cyan (x=35..39, y=11..15)
    c.hline(36, 39, 11, yl[5])
    c.vline(36, 11, 14, yl[5])
    c.vline(39, 11, 14, yl[5])
    c.fill_rect(35, 14, 36, 15, wh[6])
    c.fill_rect(38, 14, 39, 15, wh[6])

    # Multi-Color Neon Audio Spectrum Equalizer Bars across bottom of MV screen (x=9..54, y=24..32)
    eq_heights = [3, 6, 8, 5, 4, 7, 9, 6, 3, 5, 8, 7, 4, 6, 8, 5]
    for idx, eh in enumerate(eq_heights):
        bx = 9 + idx * 3
        y_bot = 32
        y_top = y_bot - eh + 1
        for ey in range(y_top, y_bot + 1):
            if ey <= y_top + 1:
                ecol = wh[6] if eh >= 8 else yl[5]
            elif ey <= 28:
                ecol = pk[4] if idx % 2 == 0 else tl[5]
            else:
                ecol = tl[4] if idx % 2 == 0 else bl[4]
            c.hline(bx, bx + 1, ey, ecol)

    # --- 4. Scrolling Shibuya News & Weather Ticker Band (x=7..56, y=34..37) ---
    c.hline(7, 56, 33, sl[2])
    c.fill_rect(7, 34, 56, 37, kr[0])
    # Red "NEWS" pill on left (x=8..16, y=35..36)
    c.fill_rect(8, 35, 16, 36, rd[3])
    for nx in (9, 11, 13, 15):
        c.set(nx, 35, wh[6])
    # Scrolling amber/white Japanese news ticker characters (x=19..45, y=35..36)
    for tx in (19, 21, 24, 26, 28, 31, 33, 36, 38, 41, 43):
        c.set(tx, 35, yl[5])
        if tx % 2 == 1:
            c.set(tx + 1, 36, yl[4])
    # Cyan digital clock & temperature readout on right (x=47..55, y=35..36)
    c.vline(46, 34, 37, sl[2])
    c.fill_rect(48, 35, 49, 36, tl[5])
    c.set(51, 35, wh[6])
    c.fill_rect(53, 35, 55, 36, gn[4])

    # --- 5. Lower Steel Apron & Twin Heavy Plaza Support Pillars (x=4..59, y=39..45) ---
    c.hline(3, 60, 39, sl[4])
    c.hline(7, 56, 40, tl[4])  # sleek cyan architectural under-glow strip
    # Left & Right Heavy Anchored Support Pedestals (x=6..18 and x=45..57, y=40..45)
    for px1, px2 in ((6, 18), (45, 57)):
        c.fill_rect(px1, 40, px2, 45, kr[0])
        c.fill_rect(px1 + 1, 40, px2 - 1, 44, sl[2])
        c.vline(px1 + 1, 40, 44, sl[4])
        c.stroke_rect(px1 + 3, 41, px2 - 3, 43, kr[1])
        c.set(px1 + 2, 44, yl[4])
        c.set(px2 - 2, 44, yl[4])

    c.save("jp-j11-shibuya-led-screen")


# ==============================================================================
# 4. jp-j11-metro-exit-stairs (64x48, 4x3, Class A) — 도쿄 메트로 지하철 출구 계단
# ==============================================================================
def gen_metro_exit_stairs() -> None:
    """
    Glass-and-steel Tokyo subway street entrance staircase descending underground
    with glowing blue-and-yellow metro exit sign. Strictly unmanned (NO people!).
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gn = P["green"]
    cr = P["cream"]
    cn = P["concrete"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # --- 1. Class A 8px Orthographic 3/4 Glass-and-Steel Subway Canopy Roof (x=3..60, y=2..9) ---
    _draw_top_plane(c, 3, 2, 60, 9, kr[0], sl[2], sl[3], sl[4], cw[5], kr[1])
    # 4 Translucent Laminated Glass Skylight Bays inset into the 3/4 canopy roof (y=3..6)
    for gx1 in (6, 19, 33, 46):
        gx2 = gx1 + 10
        c.fill_rect(gx1, 3, gx2, 6, kr[1])
        c.fill_rect(gx1 + 1, 4, gx2 - 1, 6, gl[3])
        c.hline(gx1 + 1, gx2 - 2, 4, gl[5])
        c.line(gx1 + 2, 6, gx1 + 5, 4, gl[6])  # skylight specular streak

    # --- 2. Illuminated Tokyo Metro Portal Header Signboard (x=3..60, y=10..16) ---
    c.fill_rect(3, 10, 60, 16, kr[0])
    # Crisp Backlit White Metro Fascia Lightbox (x=5..58, y=11..15)
    c.fill_rect(5, 11, 58, 15, wh[6])
    c.hline(5, 58, 15, cw[4])

    # Left: Iconic Sky-Blue Tokyo Metro "[M]" Emblem Badge (x=6..13, y=11..15)
    c.fill_rect(6, 11, 13, 15, bl[3])
    c.hline(6, 13, 11, tl[4])
    # Crisp white 'M' arch inside blue badge (x=7..12, y=12..14)
    c.vline(7, 12, 14, wh[6])
    c.vline(12, 12, 14, wh[6])
    c.set(8, 12, wh[6])
    c.set(11, 12, wh[6])
    c.vline(9, 13, 14, wh[6])
    c.vline(10, 13, 14, wh[6])

    # Center: Colorful Subway Line Rings (Ginza Orange, Hanzomon Purple/Pink, Fukutoshin Gold/Brown, JR Green)
    for lx, lcol in ((16, or_[4]), (20, pk[3]), (24, gn[4])):
        c.fill_rect(lx, 12, lx + 2, 14, lcol)
        c.set(lx + 1, 13, wh[6])
    # Station Name Kanji/Romaji dark-navy typography bars ("渋谷駅 SHIBUYA", x=29..47, y=12..14)
    for tx in (29, 32, 35, 38, 42, 45):
        c.fill_rect(tx, 12, tx + 1, 13, nv[1])
    c.hline(29, 46, 14, cw[3])

    # Right: Iconic Bright Yellow Tokyo Subway Exit Number Square ("↗ A1", x=49..58, y=11..15)
    c.fill_rect(49, 11, 58, 15, yl[4])
    c.hline(49, 58, 11, yl[5])
    # Bold dark "A1" + exit arrow glyph inside yellow exit square
    c.vline(51, 13, 14, kr[0])
    c.vline(53, 13, 14, kr[0])
    c.set(52, 12, kr[0])
    c.hline(51, 53, 13, kr[0])
    c.vline(56, 12, 14, kr[0])
    c.set(55, 12, kr[0])

    # --- 3. Left & Right Glass-and-Steel Portal Pillars / Side Balustrades (x=3..10 and x=53..60, y=17..44) ---
    for px1, px2 in ((3, 10), (53, 60)):
        c.fill_rect(px1, 17, px2, 44, kr[0])
        c.fill_rect(px1 + 1, 17, px2 - 1, 43, sl[2])
        # Tempered Blue-Tinted Side Glass Pane (y=18..36)
        c.fill_rect(px1 + 2, 18, px2 - 2, 36, gl[2])
        c.vline(px1 + 2, 18, 36, gl[4])
        c.line(px1 + 2, 26, px2 - 2, 20, gl[6])
        c.line(px1 + 2, 33, px2 - 2, 27, gl[5])
        # Granite curb base block under glass side wall (y=37..44)
        c.fill_rect(px1 + 1, 37, px2 - 1, 43, cn[3])
        c.hline(px1 + 1, px2 - 1, 37, cn[5])
    # Subway Line Map & Timetable Poster mounted inside left pillar glass (x=5..8, y=21..28)
    c.fill_rect(5, 21, 8, 28, wh[6])
    c.hline(5, 8, 21, bl[3])
    c.set(6, 23, or_[4])
    c.set(7, 25, tl[4])
    c.set(6, 26, pk[4])

    # --- 4. Open Unmanned Stairwell Descending Underground (x=11..52, y=17..44 — ZERO people!) ---
    # Deep underground lower landing recess at back (x=15..48, y=17..23)
    c.fill_rect(11, 17, 52, 44, nv[0])
    # Warm underground fluorescent ceiling cove light strip glowing inside tunnel header (x=16..47, y=17..18)
    c.hline(16, 47, 17, yl[5])
    c.hline(17, 46, 18, cr[5])

    # Inner Tiled Side Stairwell Cheek Walls receding downward (x=11..15 and x=48..52, y=17..43)
    for wx1, wx2, is_left in ((11, 15, True), (48, 52, False)):
        for wy in range(17, 44):
            # Cream/coolwhite subway ceramic tiles darkening slightly deeper underground
            tcol = cr[4] if wy > 30 else (cr[3] if wy > 22 else cr[2])
            if wy % 3 == 0:
                tcol = cr[2] if wy > 25 else cr[1]
            c.hline(wx1, wx2, wy, tcol)
        # Ginza-orange & Metro-blue guide stripe running diagonally down stairwell wall!
        c.line(wx1, 35 if is_left else 23, wx2, 23 if is_left else 35, or_[4])
        c.line(wx1, 36 if is_left else 24, wx2, 24 if is_left else 36, bl[3])
        # Chrome wall handrail descending inward
        hx = wx2 if is_left else wx1
        c.vline(hx, 21, 43, sl[6] if is_left else sl[5])

    # 8 Crisp Descending Granite Subway Steps (x=16..47, y=20..43)
    # Top step (y=41..43) is brightest street-level granite; each lower step recedes deeper into shadow!
    steps = [
        (20, 21, cn[0], cn[1]),
        (22, 24, cn[1], cn[2]),
        (25, 27, cn[1], cn[2]),
        (28, 30, cn[2], cn[3]),
        (31, 33, cn[2], cn[4]),
        (34, 36, cn[3], cn[4]),
        (37, 39, cn[3], cn[5]),
        (40, 43, cn[4], cn[6]),
    ]
    for sy1, sy2, riser_col, tread_col in steps:
        # Bright non-slip step nosing highlight at sy1, granite tread below, dark riser shadow at sy2
        c.hline(16, 47, sy1, tread_col)
        if sy2 - sy1 >= 2:
            c.fill_rect(16, sy1 + 1, 47, sy2 - 1, riser_col)
        c.hline(16, 47, sy2, st_dark := kr[1] if sy1 < 28 else pv[1])
        # Subtle yellow anti-slip safety nosing ticks near step edges
        c.set(17, sy1, yl[4])
        c.set(46, sy1, yl[4])

    # Center Stainless-Steel Twin-Lane Divider Handrail running straight down middle of staircase (x=31..32, y=19..44)
    c.vline(31, 20, 44, wh[6])
    c.vline(32, 20, 44, sl[3])
    c.fill_rect(30, 19, 33, 20, sl[5])  # upper post cap
    c.fill_rect(30, 42, 33, 44, sl[4])  # front stainless stanchion base

    # Iconic Bright Yellow Japanese Tactile Braille Warning Paving Strip at Street Entrance Threshold (x=11..52, y=44..45)
    c.fill_rect(11, 44, 52, 45, yl[4])
    for bx in range(12, 52, 2):
        c.set(bx, 44, yl[5])
        c.set(bx + 1, 45, or_[3])

    c.save("jp-j11-metro-exit-stairs")


# ==============================================================================
# 5. jp-j11-shibuya-smoking-bx (64x48, 4x3, Class A) — 유리벽 도심 흡연부스
# ==============================================================================
def gen_shibuya_smoking_bx() -> None:
    """
    Unmanned Tokyo plaza glass-partitioned outdoor designated smoking enclosure
    with steel ashtrays and blue smoking pictogram sign. Strictly NO people!
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    fl = P["foliage"]
    pv = P["pavement"]
    cn = P["concrete"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # --- 1. Concrete Enclosure Paving Pad (x=4..59, y=32..44) ---
    for y in range(32, 45):
        for x in range(4, 60):
            col = pv[3] if ((x // 6 + y // 4) % 2 == 0) else pv[2]
            c.set(x, y, col)
    c.hline(4, 59, 44, pv[1])

    # --- 2. Class A 7px Orthographic 3/4 Dark-Aluminum Roof Frame & Smoke-Baffle Louvers (x=3..60, y=3..9) ---
    _draw_top_plane(c, 3, 3, 60, 9, kr[0], kr[2], sl[2], sl[3], sl[5], kr[1])
    # Slatted aluminum smoke-extraction louver bays across the 3/4 roof plane (y=4..6)
    for lx1 in (7, 21, 35, 48):
        c.fill_rect(lx1, 4, lx1 + 9, 6, kr[1])
        c.hline(lx1 + 1, lx1 + 8, 4, sl[4])
        c.hline(lx1 + 1, lx1 + 8, 6, sl[3])

    # --- 3. Rear Tempered-Glass Partition Wall (4 Bays, x=4..59, y=10..34 — ZERO people!) ---
    c.fill_rect(3, 10, 60, 34, kr[0])
    for bx in (5, 19, 33, 46):
        bw = 12 if bx < 46 else 12
        # Upper clear tinted glass (y=10..17) + middle frosted privacy band (y=18..25) + lower dark glass (y=26..33)
        c.fill_rect(bx, 10, bx + bw, 17, gl[2])
        c.fill_rect(bx, 18, bx + bw, 25, gl[4])
        c.hline(bx, bx + bw, 18, gl[6])
        c.fill_rect(bx, 26, bx + bw, 33, gl[1])
        # Diagonal reflection highlight across rear glass bay
        c.line(bx + 2, 23, bx + 8, 12, gl[5])

    # --- 4. Two Unmanned Stainless-Steel Standing Cylinder Ashtrays Inside Booth (x=21..26 and x=45..50, y=22..40) ---
    # Left ashtray stands behind front frosted screen; Right ashtray is clearly visible through open right doorway!
    for ax in (21, 45):
        # Contact shadow on booth floor
        c.fill_rect(ax - 1, 39, ax + 6, 40, pv[0])
        # 3px Elliptical Chrome Snuff-Plate Top (y=23..25)
        c.fill_rect(ax, 23, ax + 5, 25, sl[0])
        c.hline(ax + 1, ax + 4, 23, wh[6])
        c.hline(ax + 1, ax + 4, 24, sl[5])
        c.set(ax + 2, 24, kr[0])  # center disposal hole (unmanned, clean!)
        # Brushed Stainless Cylinder Column (y=26..38)
        for ay in range(26, 39):
            c.set(ax, ay, sl[0])
            c.set(ax + 1, ay, sl[4])
            c.set(ax + 2, ay, wh[6])
            c.set(ax + 3, ay, sl[5])
            c.set(ax + 4, ay, sl[3])
            c.set(ax + 5, ay, sl[0])
        # Red/orange fire-safety disposal band & cigarette butt icon on cylinder (y=29..30)
        c.hline(ax + 1, ax + 4, 29, rd[3])
        c.set(ax + 2, 29, wh[6])
        # Weighted round steel base flange (y=38..39)
        c.hline(ax - 1, ax + 6, 38, sl[4])
        c.hline(ax - 1, ax + 6, 39, kr[1])

    # Small potted air-purifying green shrub planter tucked inside right corner (x=53..58, y=28..40)
    c.fill_rect(53, 34, 57, 40, kr[1])
    c.hline(53, 57, 34, sl[4])
    c.fill_ellipse(55.0, 31.0, 2.5, 3.0, fl[3])
    c.set(54, 29, fl[5])
    c.set(55, 30, fl[6])

    # --- 5. Front Glass Privacy Partition Wall (x=3..40, y=10..44) + Open Right Entrance Gap (x=41..58) ---
    # Heavy vertical dark-aluminum posts at x=3..4, x=21..22, x=39..40, and right corner post x=59..60
    c.fill_rect(3, 10, 4, 44, kr[0])
    c.vline(4, 10, 44, sl[2])
    c.fill_rect(39, 10, 40, 44, kr[0])
    c.vline(39, 10, 44, sl[3])
    c.fill_rect(59, 10, 60, 44, kr[0])
    c.vline(59, 10, 44, sl[3])

    # Front Left & Front Center Frosted/Tinted Glass Panels (x=5..38, y=13..42)
    # Note: lower rail sits 2px off ground (y=42) on stainless brackets, authentic Tokyo smoking partition style!
    c.hline(5, 38, 13, sl[4])
    c.hline(5, 38, 42, sl[3])
    for fy in range(14, 42):
        for fx in range(5, 39):
            if fx == 21:
                c.set(fx, fy, kr[1])  # center glass mullion seam
                continue
            if 18 <= fy <= 35:
                # Frosted translucent Etched-Glass Band
                gcol = cw[5] if ((fx + fy) % 7 == 0) else gl[6]
                if fy in (18, 35):
                    gcol = wh[6]
            else:
                # Clear blue-green architectural glass above & below frosted band
                gcol = gl[3] if fy < 18 else gl[2]
            c.set(fx, fy, gcol)
    # Crisp diagonal specular reflections across front glass
    c.line(7, 39, 17, 15, wh[6])
    c.line(8, 39, 18, 15, gl[5])
    c.line(25, 39, 35, 15, wh[6])

    # --- 6. Prominent Blue-and-White Tokyo Municipal "SMOKING AREA / 指定喫煙所" Sign (x=9..34, y=20..32) ---
    c.fill_rect(9, 20, 34, 32, nv[0])
    c.fill_rect(10, 21, 33, 31, bl[3])
    c.stroke_rect(10, 21, 33, 31, wh[6])
    # Iconic White Cigarette + Rising Smoke Curl Pictogram (x=13..24, y=23..27)
    c.hline(13, 15, 26, or_[4])  # orange filter tip
    c.hline(16, 22, 26, wh[6])   # white cigarette body
    c.set(23, 26, rd[4])         # glowing ember dot
    # Wavy white smoke pictogram curls rising at x=23..25, y=22..25
    c.set(23, 24, wh[6])
    c.set(24, 23, wh[6])
    c.set(23, 22, gl[6])
    # Clean white text ticks below ("SMOKING AREA") + Red "20+" warning badge on right (x=27..31, y=23..27)
    c.hline(13, 24, 29, wh[6])
    c.fill_rect(27, 23, 31, 27, wh[6])
    c.stroke_rect(27, 23, 31, 27, rd[3])
    c.set(29, 25, rd[4])

    # Yellow Tactile Braille Threshold Tiles at the Open Right Entrance (x=42..57, y=43..44)
    c.fill_rect(42, 43, 57, 44, yl[4])
    for tx in range(43, 57, 2):
        c.set(tx, 43, yl[5])

    c.save("jp-j11-shibuya-smoking-bx")


# ==============================================================================
# 6. jp-j11-street-fashion-rnk (48x48, 3x3, Class A) — 스트리트 패션샵 행거·스니커 벽
# ==============================================================================
def gen_street_fashion_rnk() -> None:
    """
    Trendy Shibuya streetwear boutique clothing rack displaying colorful hoodies,
    graphic tees, caps and backlit sneaker shelf.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    wd = P["wood"]
    cd = P["cedar"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 6px Orthographic 3/4 Matte-Black & Cedar Boutique Display Unit Roof (x=3..44, y=2..7) ---
    _draw_top_plane(c, 3, 2, 44, 7, kr[0], kr[2], sl[1], sl[2], sl[4], kr[1])
    c.hline(4, 43, 6, cd[4])  # warm Shibuya boutique natural wood trim strip

    # Main Boutique Wall Fixture Chassis (x=3..44, y=8..44 — strict vertical sides!)
    c.fill_rect(3, 8, 44, 44, kr[0])
    c.fill_rect(4, 8, 43, 43, kr[1])
    c.vline(4, 8, 43, sl[2])

    # Neon Streetwear Header Fascia ("DROP / KICKS", x=5..42, y=8..12)
    c.fill_rect(5, 8, 42, 12, nv[0])
    c.hline(5, 23, 12, pk[4])
    c.hline(24, 42, 12, tl[5])
    # Neon crown & tag logo on left + glowing "KICKS" ticks on right
    c.set(8, 9, yl[5])
    c.set(10, 9, yl[5])
    c.set(12, 9, yl[5])
    c.hline(8, 12, 10, yl[4])
    for lx in (27, 30, 33, 36, 39):
        c.vline(lx, 9, 10, wh[6])
        c.set(lx, 11, tl[5])

    # --- 2. Right Section: Backlit LED Limited-Edition Sneaker Wall (x=25..42, y=13..42) ---
    c.fill_rect(25, 13, 42, 42, kr[0])
    # 3 Backlit Glowing White/Cyan Acrylic Alcoves (y=14..21, y=23..30, y=32..39)
    sneaker_specs = [
        # (y_top, left_shoe_col1, left_shoe_col2, right_shoe_col1, right_shoe_col2)
        (14, rd[3], wh[6], tl[4], yl[5]),
        (23, pk[4], wh[6], yl[4], kr[2]),
        (32, bl[4], or_[4], gn[4], wh[6]),
    ]
    for ay, lc1, lc2, rc1, rc2 in sneaker_specs:
        # Recessed LED backlit backplate
        c.fill_rect(26, ay, 41, ay + 6, cw[4])
        c.hline(26, 41, ay, wh[6])      # top LED strip diffuser glow!
        c.hline(26, 41, ay + 7, tl[5])  # floating acrylic LED shelf edge!
        # Left High-Top / Chunky Sneaker Profile (x=27..32, y=ay+2..ay+6)
        c.fill_rect(27, ay + 2, 29, ay + 5, lc1)  # high-top ankle collar
        c.fill_rect(27, ay + 4, 32, ay + 5, lc1)  # vamp & toebox
        c.set(29, ay + 4, lc2)                    # iconic side stripe/swoosh!
        c.set(30, ay + 3, wh[6])                  # laces
        c.hline(27, 32, ay + 6, wh[6])            # crisp white rubber midsole!
        # Right Retro Runner Sneaker Profile (x=35..40, y=ay+3..ay+6)
        c.fill_rect(35, ay + 3, 37, ay + 5, rc1)
        c.fill_rect(35, ay + 4, 40, ay + 5, rc1)
        c.set(37, ay + 4, rc2)
        c.hline(35, 40, ay + 6, wh[6])            # crisp white midsole!

    # Stacked orange & black limited-edition shoeboxes at bottom of sneaker wall (x=26..41, y=40..42)
    c.fill_rect(26, 40, 33, 42, or_[3])
    c.hline(26, 33, 40, wh[6])
    c.fill_rect(34, 40, 41, 42, kr[2])
    c.hline(34, 41, 40, rd[4])

    # --- 3. Upper-Left Shelf: Snapback Streetwear Caps Cubby (x=5..23, y=13..19) ---
    c.fill_rect(5, 13, 23, 18, wd[1])
    c.hline(5, 23, 18, cd[4])  # warm wood shelf lip
    # 3 Streetwear Snapback Caps with flat brims (x=6..10, 12..16, 18..22)
    caps = [
        (6, rd[3], rd[4], wh[6]),
        (12, tl[3], tl[5], yl[5]),
        (18, kr[2], sl[3], pk[4]),
    ]
    for cx0, c_dk, c_lt, logo_c in caps:
        c.fill_rect(cx0, 15, cx0 + 3, 17, c_dk)
        c.hline(cx0 + 1, cx0 + 2, 14, c_lt)
        c.set(cx0 + 1, 15, logo_c)        # embroidered front patch
        c.hline(cx0, cx0 + 4, 17, kr[0])  # flat snapback visor shadow
        c.hline(cx0 + 1, cx0 + 4, 17, c_lt)

    # --- 4. Foreground-Left: Chrome Boutique Rolling Garment Rack & Colorful Hoodies/Tees (x=4..24, y=20..45) ---
    # Chrome garment rail bar & vertical side uprights projecting slightly forward (y=20..44)
    c.hline(5, 23, 21, wh[6])
    c.hline(5, 23, 22, sl[4])
    c.vline(5, 21, 43, sl[5])
    c.vline(23, 21, 43, sl[4])
    # Rolling rack bottom stretcher & 2 caster wheels (y=43..45)
    c.hline(4, 24, 43, sl[3])
    c.fill_rect(5, 44, 6, 45, kr[1])
    c.fill_rect(22, 44, 23, 45, kr[1])

    # 3 Distinct Hanging Streetwear Garments (Front-facing / 3/4 overlapped Hoodies & Varsity Jacket on Hangers!)
    garments = [
        # (x1, x2, y_bot, main_dk, main_lt, main_hi, graphic_col, has_white_sleeves)
        (6, 11, 38, yl[2], yl[4], yl[5], kr[1], False),    # Cyber-Yellow Pullover Hoodie
        (11, 16, 36, pk[2], pk[4], pk[5], wh[6], False),   # Neon-Pink Oversized Graphic Tee
        (16, 22, 38, bl[2], bl[4], tl[5], or_[4], True),   # Shibuya Cobalt/Cream Varsity Jacket
    ]
    for gx1, gx2, gy2, g_dk, g_lt, g_hi, gr_c, white_slv in garments:
        hx = (gx1 + gx2) // 2
        c.set(hx, 20, wh[6])      # chrome coat-hanger hook over rail
        c.set(hx, 22, sl[5])
        # Sculpted hoodie/collar shoulders (y=23..25)
        c.hline(gx1 + 1, gx2 - 1, 23, g_hi)
        c.set(hx, 23, kr[1])      # neck opening V-notch!
        c.fill_rect(gx1, 24, gx2, gy2, g_lt)
        # Left & Right hanging sleeves + subtle armpit crease!
        if white_slv:
            c.vline(gx1, 25, gy2 - 1, wh[6])
            c.vline(gx2, 25, gy2 - 1, cw[4])
        else:
            c.vline(gx1, 24, gy2 - 1, g_hi)
            c.vline(gx2, 24, gy2 - 1, g_dk)
        c.vline(gx1 + 1, 28, gy2 - 2, g_dk)  # inner left sleeve seam
        c.hline(gx1 + 1, gx2 - 1, gy2, g_dk) # ribbed waist hem
        # Bold streetwear chest graphic + white hang-tag & hoodie drawstrings!
        c.set(hx - 1, 25, wh[6])
        c.set(hx + 1, 25, wh[6])
        c.fill_rect(gx1 + 2, 27, gx2 - 1, 29, gr_c)
        c.set(gx1 + 2, 32, wh[6])            # crisp white boutique price tag!

    # Folded denim & graphic tee stack on lower rack shoe-shelf (x=7..21, y=40..42)
    c.fill_rect(7, 40, 13, 42, bl[3])
    c.hline(7, 13, 40, bl[5])
    c.fill_rect(15, 40, 21, 42, wh[5])
    c.hline(15, 21, 40, pk[4])

    c.save("jp-j11-street-fashion-rnk")


# ==============================================================================
# 7. jp-j11-boba-crepe-window (48x48, 3x3, Class A) — 시부야·하라주쿠 크레페 테이크아웃 창구
# ==============================================================================
def gen_boba_crepe_window() -> None:
    """
    Unmanned colorful Harajuku/Shibuya street crepe & boba takeout window lined
    with plastic crepe food samples and neon menu board. Strictly NO people!
    """
    c = Canvas(48, 48)
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    tl = P["teal"]
    gn = P["green"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 9px Orthographic 3/4 Kiosk Roof & Striped Strawberry-Cream Awning (x=2..45, y=2..11) ---
    # Flat upper kiosk roof crown (x=3..44, y=2..5)
    c.fill_rect(3, 2, 44, 5, pk[0])
    c.fill_rect(4, 3, 43, 4, pk[4])
    c.hline(4, 42, 3, pk[5])

    # Sloped 3/4 Alternating Pink & Cream-White Scalloped Crepe Awning (x=2..45, y=5..11)
    for x in range(2, 46):
        if x in (2, 45):
            c.vline(x, 6, 10, pk[0])
            continue
        stripe = ((x - 3) // 4) % 2
        for y in range(5, 10):
            if stripe == 0:
                col = pk[5] if y <= 6 else (pk[4] if y <= 8 else pk[3])
            else:
                col = wh[6] if y <= 7 else cr[5]
            c.set(x, y, col)
        # Cute rounded scalloped valance fringe at y=10..11
        in_scallop = ((x - 3) % 4) in (1, 2)
        vcol = pk[3] if stripe == 0 else cr[4]
        c.set(x, 10, vcol)
        if in_scallop:
            c.set(x, 11, pk[1] if stripe == 0 else cr[2])

    # Main Kiosk Body Frame (x=3..44, y=11..44 — strict vertical sides!)
    c.fill_rect(3, 12, 44, 44, pk[0])
    c.fill_rect(4, 12, 43, 43, kn[5])
    c.vline(4, 12, 43, wh[6])

    # --- 2. Glowing Neon "CREPE" & Boba Fascia Header (x=5..42, y=12..17) ---
    c.fill_rect(5, 12, 42, 17, nv[0])
    c.hline(5, 42, 17, tl[4])
    # Crisp glowing neon lettering "CREPE" (x=7..26, y=13..17 — 3x4 compact neon glyphs!)
    _draw_glyphs(c, 8, 12, "CREPE", pk[5], spacing=1)
    # Cute neon Boba Cup & Strawberry Crepe icons on right of header (x=31..40, y=13..16)
    c.fill_rect(32, 14, 34, 16, cr[5])
    c.set(33, 13, rd[4])  # mini strawberry crepe icon
    c.fill_rect(37, 14, 39, 16, tl[5])
    c.set(38, 13, pk[4])  # mini boba straw icon

    # --- 3. Left Glass Showcase Filled with 6 Iconic Japanese Wax Crepe Samples! (x=5..17, y=18..31) ---
    c.fill_rect(5, 18, 17, 31, pk[1])
    c.fill_rect(6, 19, 16, 30, gl[5])
    c.hline(6, 16, 19, wh[6])
    c.hline(6, 16, 24, cw[4])  # middle glass shelf
    # 2 Rows x 3 Colorful Rolled Golden Crepe Cones on silver sample stands!
    sample_toppings = [
        (7, 20, rd[4]),   # Strawberry Whip Crepe
        (11, 20, gn[4]),  # Matcha Azuki Crepe
        (14, 20, yl[5]),  # Banana Custard Crepe
        (7, 25, pk[4]),   # Berry Cheesecake Crepe
        (11, 25, wd[3]),  # Choco Brownie Crepe
        (14, 25, tl[4]),  # Mint Choc-Chip Crepe
    ]
    for sx, sy, top_c in sample_toppings:
        c.set(sx, sy, wh[6])          # whipped cream rosette
        c.set(sx + 1, sy, top_c)      # colorful fruit/matcha topping!
        c.hline(sx, sx + 1, sy + 1, cr[4])  # golden crepe cone upper
        c.set(sx, sy + 2, yl[4])            # crepe paper wrapper cone tip
        c.set(sx, sy + 3, sl[4])            # chrome stand base

    # --- 4. Center Unmanned Open Takeout Service Window (x=18..34, y=18..31 — ZERO people!) ---
    c.fill_rect(18, 18, 34, 31, wd[1])
    # Warm cream subway-tiled interior back wall (x=19..33, y=19..29)
    for wy in range(19, 30):
        for wx in range(19, 34):
            wcol = cr[5] if ((wx + wy) % 4 != 0) else cr[4]
            c.set(wx, wy, wcol)
    # Interior hanging pastel menu pennants at top of window (y=19..20)
    for px in range(20, 33, 3):
        c.set(px, 19, pk[4] if px % 2 == 0 else tl[4])
    # Round Black Cast-Iron Electric Crepe Griddle + Wooden T-Spreader on left interior counter (x=20..25, y=27..30)
    c.fill_rect(20, 27, 25, 29, kr[1])
    c.hline(21, 24, 27, sl[3])
    c.hline(21, 23, 28, cr[5])  # fresh golden crepe cooking unmanned on griddle!
    # Pastel paper cone dispenser + colorful fruit/boba syrup pump bottles on right interior (x=27..33, y=22..30)
    c.fill_rect(27, 25, 28, 29, pk[4])
    c.set(27, 24, wh[6])
    c.fill_rect(30, 24, 31, 29, rd[4])  # strawberry syrup bottle
    c.set(30, 23, wh[6])
    c.fill_rect(32, 24, 33, 29, yl[4])  # mango boba syrup bottle
    c.set(32, 23, wh[6])
    # Clear sliding glass sneeze-guard pane framing left/top of service opening
    c.line(19, 23, 23, 19, wh[6])

    # --- 5. Right Pillar: Colorful Boba & Crepe Photo Menu Board (x=35..42, y=18..31) ---
    c.fill_rect(35, 18, 42, 31, pk[2])
    c.fill_rect(36, 19, 41, 30, wh[6])
    c.hline(36, 41, 19, tl[4])
    for my, mcol in ((21, pk[4]), (24, yl[4]), (27, tl[4])):
        c.fill_rect(37, my, 38, my + 1, mcol)
        c.hline(39, 40, my, nv[2])

    # --- 6. Projecting 3/4 Wood/Cream Pickup Counter Shelf & Pastel Lower Front Apron (x=3..44, y=31..44) ---
    # 4px deep projecting pickup counter ledge (y=31..34) with straw cup & napkin box
    _draw_top_plane(c, 3, 31, 44, 34, pk[1], cr[3], wh[5], wh[6], wh[6], pk[2])
    # Pink straw cup & menu stand sitting on right end of counter (x=31..34, y=29..32)
    c.fill_rect(32, 30, 33, 32, pk[4])
    c.set(32, 29, tl[5])
    c.set(33, 29, yl[5])

    # Pastel Mint-and-Pink Vertical Striped Wainscot Lower Front Wall (x=4..43, y=35..44)
    for x in range(4, 44):
        band = ((x - 4) // 3) % 2
        for y in range(35, 44):
            c.set(x, y, pk[5] if band == 0 else wh[6])
    c.hline(4, 43, 35, pk[3])
    c.hline(3, 44, 44, pk[1])

    # Center Cute Boba Milk-Tea Poster Emblem on Lower Kiosk Front (x=18..29, y=36..43)
    c.fill_rect(18, 36, 29, 43, pk[2])
    c.fill_rect(19, 37, 28, 42, wh[6])
    # Mini boba cup illustration with dark tapioca pearls at bottom & diagonal pink straw!
    c.fill_rect(22, 38, 25, 41, cr[4])
    c.hline(22, 25, 38, pk[4])  # dome lid
    c.set(24, 37, tl[5])        # fat boba straw
    c.set(22, 41, kr[1])        # tapioca pearl 1
    c.set(24, 41, kr[1])        # tapioca pearl 2
    c.set(25, 40, kr[1])        # tapioca pearl 3

    c.save("jp-j11-boba-crepe-window")


# ==============================================================================
# 8. jp-j11-city-guide-pillar (32x48, 2x3, Class A) — 도쿄 다국어 거리 안내 기둥
# ==============================================================================
def gen_city_guide_pillar() -> None:
    """
    Sleek dark-grey illuminated Tokyo metropolitan sidewalk wayfinding totem
    with glowing district map and directional arrows.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 27, 46, pv[0], pv[1])

    # --- 1. Class A 6px Orthographic 3/4 Brushed Dark-Steel Monolith Top Cap (x=6..25, y=3..8) ---
    _draw_top_plane(c, 6, 3, 25, 8, kr[0], kr[2], sl[2], sl[3], sl[5], kr[1])
    # Sleek cyan architectural LED crown accent line along bevel
    c.hline(8, 23, 6, tl[4])

    # Strict Vertical Dark-Anodized Aluminum Totem Body (x=6..25, y=9..42)
    c.fill_rect(6, 9, 25, 42, kr[0])
    c.fill_rect(7, 9, 24, 41, kr[1])
    c.vline(7, 9, 41, sl[3])
    c.vline(24, 9, 41, kr[0])

    # --- 2. Illuminated Tokyo Wayfinding Header ("渋谷案内 / MAP", x=8..23, y=9..14) ---
    c.fill_rect(8, 9, 23, 14, nv[1])
    c.hline(8, 23, 9, bl[4])
    # Blue/White "[i]" Tourist Information Square on left (x=9..11, y=10..13)
    c.fill_rect(9, 10, 11, 13, tl[4])
    c.set(10, 10, wh[6])
    c.vline(10, 12, 13, wh[6])
    # Crisp white "MAP" / header bars on right (x=13..22, y=11..12)
    for hx in (13, 16, 19, 21):
        c.fill_rect(hx, 11, hx + 1, 12, wh[6])

    # --- 3. Multilingual Directional Arrow Strips (JR / Metro / Scramble, x=8..23, y=15..20) ---
    # Row 1 (y=15..17): Left Arrow + Green JR Line badge
    c.fill_rect(8, 15, 23, 17, kr[2])
    c.set(9, 16, wh[6])
    c.vline(10, 15, 17, wh[6])  # '<-' arrow
    c.fill_rect(12, 15, 14, 17, gn[4])
    c.hline(16, 22, 16, wh[6])
    # Row 2 (y=18..20): Right Arrow + Orange/Blue Metro badges
    c.fill_rect(8, 18, 23, 20, kr[1])
    c.fill_rect(9, 19, 10, 20, or_[4])
    c.fill_rect(12, 19, 13, 20, bl[4])
    c.hline(15, 19, 19, cw[5])
    c.vline(21, 18, 20, yl[5])  # '->' arrow
    c.set(22, 19, yl[5])

    # --- 4. Backlit Illuminated Shibuya District Street Map Lightbox (x=8..23, y=21..36) ---
    c.stroke_rect(8, 21, 23, 36, sl[3])
    c.fill_rect(9, 22, 22, 35, wh[6])
    # Urban blocks: parks (green), department stores (pink/orange), civic blocks (coolwhite/blue)
    c.fill_rect(9, 22, 13, 26, gn[5])    # Miyashita / Yoyogi park green zone
    c.fill_rect(16, 22, 22, 25, pk[5])   # Shibuya 109 / retail block
    c.fill_rect(9, 29, 13, 35, cw[4])    # West plaza block
    c.fill_rect(16, 30, 22, 35, yl[5])   # Station commercial zone
    # Diagonal & orthogonal Scramble arterial avenues in crisp cool-grey & highway gold
    c.vline(14, 22, 35, cw[3])
    c.vline(15, 22, 35, yl[4])
    c.hline(9, 22, 27, cw[3])
    c.hline(9, 22, 28, wh[6])
    c.line(9, 34, 22, 23, tl[4])         # JR / Metro rail line cutting diagonally!
    # Bold Red "YOU ARE HERE (現在地)" Bullseye Pin at Scramble Center (x=14..16, y=27..29)
    c.fill_rect(14, 27, 16, 29, rd[4])
    c.set(15, 28, wh[6])

    # --- 5. Lower Multilingual QR / Legend Strip & Stainless Plinth Base (x=5..26, y=37..44) ---
    # QR Code + EN/KR/ZH/JP color tabs (x=8..23, y=38..40)
    c.fill_rect(9, 38, 11, 40, wh[6])
    c.set(10, 39, kr[0])  # mini QR code square
    for lx, lcol in ((13, bl[4]), (16, rd[4]), (19, yl[4]), (21, tl[4])):
        c.hline(lx, lx + 1, 39, lcol)

    # Brushed Stainless-Steel Flared Plinth Base (x=5..26, y=42..44)
    c.fill_rect(5, 42, 26, 44, kr[0])
    c.hline(6, 25, 42, sl[5])
    c.hline(6, 25, 43, sl[3])

    c.save("jp-j11-city-guide-pillar")


# ==============================================================================
# 9. jp-j11-scramble-zebra-dc (64x32, 4x2, Class C) — 스크램블 교차로 횡단보도 데칼
# ==============================================================================
def gen_scramble_zebra_dc() -> None:
    """
    Walkable ground decal of crisp worn white painted Japanese urban pedestrian
    crosswalk zebra stripes on dark asphalt.
    """
    c = Canvas(64, 32)
    as_ = P["asphalt"]
    tm = P["tarmac"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]

    # --- 1. Flat Walkable Dark Tokyo Asphalt Road Patch with Chamfered Seamless Corners (x=1..62, y=1..30) ---
    for y in range(1, 31):
        for x in range(1, 63):
            # Chamfer outer 2px corners so decal sits organically on street tiles
            if (x + y <= 3) or ((63 - x) + y <= 3) or (x + (31 - y) <= 3) or ((63 - x) + (31 - y) <= 3):
                continue
            # Border feather tone using asphalt dark-mid palette (zero pure black!)
            if x in (1, 62) or y in (1, 30):
                c.set(x, y, as_[1])
                continue
            # Subtle multi-pixel Japanese tarmac aggregate grain + horizontal vehicle wheel-track wear bands
            in_wheel_track = y in (9, 10, 11, 20, 21, 22)
            hval = ((x // 2) * 7 + (y // 2) * 13 + (x ^ y)) % 11
            if in_wheel_track:
                col = as_[1] if hval < 5 else as_[2]
            else:
                col = as_[2] if hval < 5 else (tm[2] if hval < 9 else as_[3])
            c.set(x, y, col)

    # Subtle asphalt expansion joint & small cast-iron street utility seam dot
    c.hline(3, 60, 16, as_[1])

    # --- 2. Six Crisp Worn White Japanese Pedestrian Crosswalk Zebra Bars (x=5..58, y=5..26) ---
    # Authentic Japanese 横断歩道 ladder bars: 6 parallel vertical white stripes (6px wide, 3px asphalt gap)
    bar_starts = [5, 14, 23, 34, 43, 52]
    for bx in bar_starts:
        bx2 = bx + 6
        for y in range(5, 27):
            for x in range(bx, bx2 + 1):
                # 1px painted thermoplastic thickness bevel along bottom/right edge
                if y == 26 or x == bx2:
                    c.set(x, y, cw[2])
                    continue
                # Realistic tire-scuff wear marks across wheel-track rows (y=9..11 and y=20..22)
                scuff = ((x * 5 + y * 9) % 13)
                if y in (10, 21) and scuff in (0, 1, 2):
                    col = pv[4] if scuff == 0 else cw[3]
                elif y in (9, 11, 20, 22) and scuff in (1, 4):
                    col = cw[4]
                elif x == bx or y == 5:
                    col = wh[6]  # crisp top-left sunlit thermoplastic edge
                else:
                    col = wh[5] if ((x + y) % 5 != 0) else cw[5]
                c.set(x, y, col)

    # Center Shibuya Scramble diagonal-crossing small white guide ticks in middle gap (x=31..32, y=4, 15, 27)
    for gy in (4, 15, 27):
        c.hline(31, 32, gy, cw[4])

    # Left & Right Curb-Approach Tactile / Stop-Tick Accents (x=2..3 and x=60..61)
    for ty in (7, 15, 23):
        c.set(3, ty, yl[3])
        c.set(60, ty, yl[3])

    c.save("jp-j11-scramble-zebra-dc")


# ==============================================================================
# 10. jp-j11-bollard-chain-row (48x32, 3x2, Class B) — 시부야 보도 스테인리스 볼라드 열
# ==============================================================================
def gen_bollard_chain_row() -> None:
    """
    Row of three polished stainless-steel Tokyo sidewalk pedestrian bollards
    linked with dark safety chains and reflective red bands.
    """
    c = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    bollard_xs = [5, 20, 35]  # each bollard is 8px wide: 5..12, 20..27, 35..42

    # --- 1. Ground Contact Shadows under 3 Bollards + Projected Chain Drop-Shadow Arcs ---
    for bx in bollard_xs:
        c.shadow_rect(bx - 2, 25, bx + 9, 29, pv[0], pv[1])
    # Projected chain shadow along ground between bollards (y=27..28)
    for sx1, sx2 in ((13, 19), (28, 34)):
        for sx in range(sx1, sx2 + 1):
            sy = 27 if sx in (sx1, sx2) else 28
            c.set_if_empty(sx, sy, pv[1])

    # --- 2. Twin Catenary Dark-Steel Safety Chains Draped Between Bollards (x=13..19 and x=28..34) ---
    # Drawn before bollard eyelets so chain ends tuck cleanly into side rings
    chain_sag = [13, 15, 17, 18, 17, 15, 13]
    chain_sag_low = [18, 20, 21, 22, 21, 20, 18]
    for span_start in (13, 28):
        for i in range(7):
            cx = span_start + i
            cy1 = chain_sag[i]
            cy2 = chain_sag_low[i]
            # Upper heavy chain link (2px thick alternating dark iron & steel glint)
            c.set(cx, cy1, sl[4] if i % 2 == 0 else kr[2])
            c.set(cx, cy1 + 1, kr[0])
            # Lower secondary safety chain
            c.set(cx, cy2, sl[3] if i % 2 == 1 else kr[1])
            c.set(cx, cy2 + 1, kr[0])
        # Small yellow/red reflective pedestrian warning tag hanging from center link (i=3)
        mid_x = span_start + 3
        c.fill_rect(mid_x, 19, mid_x + 1, 20, yl[4])
        c.set(mid_x, 19, yl[5])

    # --- 3. Three Polished Stainless-Steel Cylindrical Tokyo Bollards (8px wide x 23px tall, y=4..27) ---
    for bx in bollard_xs:
        # Bolted Circular Base Flange on Sidewalk (bx-1..bx+8, y=24..27)
        c.fill_rect(bx - 1, 25, bx + 8, 27, sl[0])
        c.hline(bx, bx + 7, 24, sl[4])
        c.hline(bx, bx + 7, 25, cw[4])
        c.hline(bx, bx + 7, 26, sl[2])
        c.set(bx, 25, wh[6])      # left anchor bolt glint
        c.set(bx + 7, 25, sl[4])  # right anchor bolt

        # Vertical Polished Chrome/Stainless Cylinder Shaft (bx..bx+7, y=8..24)
        col_ramp = [sl[0], sl[3], cw[4], wh[6], sl[6], sl[4], sl[2], kr[0]]
        for y in range(8, 25):
            for dx in range(8):
                c.set(bx + dx, y, col_ramp[dx])

        # Upper Reflective Crimson-Red Safety Band (y=10..12) with bright specular highlight!
        red_ramp = [rd[0], rd[2], rd[4], wh[6], rd[5], rd[3], rd[1], kr[0]]
        for y in range(10, 13):
            for dx in range(8):
                rcol = red_ramp[dx]
                if y == 12 and dx in (2, 3, 4):
                    rcol = rd[3]
                c.set(bx + dx, y, rcol)

        # Lower Narrow Reflective Red/Orange Accent Stripe (y=19..20)
        for dx in range(1, 7):
            c.set(bx + dx, 19, or_[4] if dx in (2, 3) else rd[3])
            c.set(bx + dx, 20, rd[2] if dx > 3 else rd[4])

        # Forged Steel Side Chain-Eyelet Rings welded at y=13..14 & y=17..18
        if bx > 5:
            c.fill_rect(bx - 1, 13, bx, 14, sl[3])
            c.set(bx - 1, 13, sl[5])
            c.set(bx - 1, 18, sl[3])
        if bx < 35:
            c.fill_rect(bx + 7, 13, bx + 8, 14, sl[2])
            c.set(bx + 8, 13, sl[4])
            c.set(bx + 8, 18, sl[2])

        # Crisp 4px Elliptical 3/4 Domed Stainless Top Cap (bx..bx+7, y=4..8 — per view34-guide.png!)
        c.hline(bx + 2, bx + 5, 4, sl[0])
        c.hline(bx + 1, bx + 6, 5, sl[0])
        c.hline(bx + 2, bx + 5, 5, wh[6])
        c.fill_rect(bx, 6, bx + 7, 7, sl[0])
        c.hline(bx + 1, bx + 6, 6, wh[6])
        c.hline(bx + 1, bx + 6, 7, cw[4])
        c.set(bx + 2, 6, wh[6])
        c.set(bx + 6, 7, sl[4])
        c.hline(bx + 1, bx + 6, 8, sl[2])  # subtle neck groove under cap

    c.save("jp-j11-bollard-chain-row")


ITEMS = [
    ("jp-j11-shibuya-dog-statue", 2, 3, "A"),
    ("jp-j11-scramble-signal-pl", 2, 4, "A"),
    ("jp-j11-shibuya-led-screen", 4, 3, "A"),
    ("jp-j11-metro-exit-stairs", 4, 3, "A"),
    ("jp-j11-shibuya-smoking-bx", 4, 3, "A"),
    ("jp-j11-street-fashion-rnk", 3, 3, "A"),
    ("jp-j11-boba-crepe-window", 3, 3, "A"),
    ("jp-j11-city-guide-pillar", 2, 3, "A"),
    ("jp-j11-scramble-zebra-dc", 4, 2, "C"),
    ("jp-j11-bollard-chain-row", 3, 2, "B"),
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
        "J11 Shibuya Scramble, Hachiko Statue, Metro Exit & Urban Landmarks - Batch j11_b01 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j11-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_shibuya_dog_statue()
    gen_scramble_signal_pl()
    gen_shibuya_led_screen()
    gen_metro_exit_stairs()
    gen_shibuya_smoking_bx()
    gen_street_fashion_rnk()
    gen_boba_crepe_window()
    gen_city_guide_pillar()
    gen_scramble_zebra_dc()
    gen_bollard_chain_row()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
