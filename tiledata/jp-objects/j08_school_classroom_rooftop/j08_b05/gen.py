#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b05
(옥상(오쿠조)·철망·급수탑·옥상 출입문 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow;
    rooftop-drain-pdl is a flat walkable ground decal)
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
# 1. jp-j08-rooftop-fence-wire (64x48, 4x3, Class A)
# Iconic tall anime school rooftop chain-link wire safety fence mounted on low
# concrete parapet ledge with galvanized steel posts and slight rust patina.
# ==============================================================================
def gen_rooftop_fence_wire() -> None:
    c = Canvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    or_ = P["orange"]

    # --- 1. Ground Contact Shadow along Concrete Parapet Base ---
    c.fill_rect(1, 44, 62, 46, pv[0])

    # --- 2. Low Concrete Parapet Wall (x=1..62, y=31..44, Class A 3/4 Ledge) ---
    # 6px 3/4 parapet coping top (y=31..36) + 1px front bevel (y=37) + 1px drip overhang shadow (y=38)
    _draw_top_plane(
        c,
        1,
        31,
        62,
        38,
        out=cn[0],
        dk=cn[3],
        md=cn[4],
        lt=cn[5],
        hi=cn[6],
        eave=cn[1],
    )
    # Concrete parapet vertical front wall (y=39..44)
    c.fill_rect(1, 39, 62, 44, cn[3])
    c.vline(1, 39, 44, cn[0])
    c.vline(62, 39, 44, cn[0])
    c.hline(2, 61, 44, cn[0])
    c.hline(2, 61, 43, cn[2])
    c.vline(2, 39, 42, cn[4])
    # Expansion joints & subtle rain/rust drip streaks beneath fence posts
    for jx in (21, 42):
        c.vline(jx, 32, 36, cn[3])
        c.vline(jx, 39, 43, cn[1])
        c.vline(jx + 1, 39, 42, cn[4])
    # Slight rust patina streaks dripping from post anchor plates onto concrete front
    for rx in (4, 23, 41, 59):
        c.set(rx, 39, ch[4])
        c.set(rx, 40, cn[2])
    c.set(24, 39, or_[2])
    c.set(41, 41, ch[3])
    # Concrete weathering speckles
    for sx, sy, col in ((10, 40, cn[2]), (14, 41, cn[4]), (31, 40, cn[4]), (35, 42, cn[2]), (50, 40, cn[2]), (54, 41, cn[4])):
        c.set(sx, sy, col)

    # --- 3. Open-Air Diamond Chain-Link Wire Mesh (x=4..59, y=6..32) ---
    # Crisp 1px diagonal lattice with transparent interior openings so rooftop sky/map shows through!
    for y in range(6, 33):
        for x in range(5, 59):
            # Diamond chain-link weave: (x + y) % 4 == 0 or (x - y) % 4 == 0
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 or d2:
                if d1 and d2:
                    # Knuckle twist intersection
                    col = st[5] if (x + y) % 8 == 0 else st[3]
                elif d1:
                    col = st[4] if y < 22 else st[3]
                else:
                    col = ib[4] if y < 20 else st[2]
                # Subtle rust patina clusters on aged wire mesh near lower corners
                if (11 <= x <= 14 and 27 <= y <= 31) or (46 <= x <= 49 and 25 <= y <= 29) or (29 <= x <= 31 and 12 <= y <= 14):
                    col = ch[4] if (x + y) % 2 == 0 else or_[2]
                c.set(x, y, col)

    # --- 4. Horizontal Galvanized Pipe Frame Rails (Top Overhang Bar, Mid Tension Bar, Lower Bar) ---
    # Top angled anti-climb safety rail overhang (y=2..3, slightly set forward/up in 3/4)
    c.hline(3, 60, 2, st[1])
    c.hline(3, 60, 3, st[6])
    c.hline(3, 60, 4, st[3])
    # Main upper horizontal frame pipe (y=5..6)
    c.hline(3, 60, 5, st[5])
    c.hline(3, 60, 6, st[1])
    # Mid horizontal tension pipe (y=18..19)
    c.hline(3, 60, 18, st[5])
    c.hline(3, 60, 19, st[2])
    # Rust spots along mid & lower rail
    for rx in (12, 13, 38, 47, 48):
        c.set(rx, 19, ch[4])
    # Bottom tension wire bar just above concrete parapet ledge (y=32..33)
    c.hline(4, 59, 32, st[4])
    c.hline(4, 59, 33, st[1])
    for rx in (11, 12, 13, 25, 46, 47):
        c.set(rx, 32, ch[4])

    # --- 5. Four Vertical Galvanized Steel Fence Posts Anchored onto Parapet Top Ledge ---
    post_xs = (3, 22, 40, 58)
    for px in post_xs:
        # Angled top bracket arm (y=2..5)
        c.fill_rect(px, 2, px + 2, 5, st[4])
        c.set(px, 2, st[1])
        c.set(px + 1, 2, st[6])
        c.set(px + 2, 2, st[1])
        # Cylindrical 3px vertical post shaft (y=5..34)
        c.vline(px, 5, 34, st[1])      # dark outline/left edge
        c.vline(px + 1, 5, 34, st[6])  # bright galvanized cylinder highlight
        c.vline(px + 2, 5, 34, st[2])  # shaded cylinder right side
        # Clamp collars at top, mid & lower rails
        for cy in (5, 18, 32):
            c.hline(px, px + 2, cy, st[5])
            c.set(px + 2, cy, st[1])
        # Slight rust patina near post collar/base
        c.set(px + 1, 31, ch[5])
        c.set(px + 2, 32, ch[3])
        # Bolted 3/4 steel base flange plate sitting squarely in middle of concrete parapet top (y=33..35)
        c.fill_rect(px - 1, 34, px + 3, 35, st[2])
        c.hline(px - 1, px + 3, 33, st[5])
        c.set(px - 1, 34, st[0])
        c.set(px + 3, 34, st[0])
        c.set(px, 34, st[6])      # left anchor bolt
        c.set(px + 2, 34, st[6])  # right anchor bolt

    c.save("jp-j08-rooftop-fence-wire")


# ==============================================================================
# 2. jp-j08-rooftop-door-lock (48x48, 3x3, Class A)
# Heavy weathered pale-blue steel school rooftop access door set in concrete
# stairwell bulkhead with padlock chain and red 'Keep Out' warning plate.
# ==============================================================================
def gen_rooftop_door_lock() -> None:
    c = Canvas(48, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    tl = P["tile"]
    bl = P["blue"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    ch = P["cha"]
    ku = P["kuro"]
    cr = P["cream"]

    # --- 1. Ground Contact Shadow under Stairwell Bulkhead & Concrete Step ---
    c.fill_rect(4, 44, 44, 46, pv[0])
    c.fill_rect(10, 45, 37, 46, pv[0])

    # --- 2. Concrete Stairwell Pent-Roof Bulkhead (塔屋 / ペントハウス, x=3..44, y=2..44) ---
    # Class A 3/4 waterproofed concrete roof slab (x=2..45, y=2..11):
    # 8px flat roof top surface (y=2..9) + 1px coping front bevel (y=10) + 1px overhang shadow (y=11)
    _draw_top_plane(
        c,
        2,
        2,
        45,
        11,
        out=cn[0],
        dk=cn[3],
        md=cn[4],
        lt=cn[5],
        hi=cn[6],
        eave=cn[1],
    )
    # Recessed tar/urethan waterproof roof deck pad inside concrete coping rim (x=5..42, y=4..8)
    c.fill_rect(5, 4, 42, 8, pv[3])
    c.hline(5, 42, 4, cn[2])
    c.hline(5, 42, 8, cn[5])
    c.vline(23, 4, 7, pv[2])  # roof waterproof seam

    # Concrete bulkhead front facade wall (x=3..44, y=12..43)
    c.fill_rect(3, 12, 44, 43, cn[4])
    c.vline(3, 12, 43, cn[0])
    c.vline(44, 12, 43, cn[0])
    c.hline(3, 44, 43, cn[0])
    c.vline(4, 12, 42, cn[5])
    c.vline(43, 12, 42, cn[2])
    # Formwork concrete tie-rod dimples & subtle weather stains on left/right concrete piers
    for dy in (17, 27, 37):
        c.set(6, dy, cn[2])
        c.set(7, dy, cn[5])
        c.set(40, dy, cn[2])
        c.set(41, dy, cn[5])
    c.vline(8, 12, 16, cn[3])
    c.vline(39, 12, 18, cn[3])
    # Lower concrete splash plinth band (y=40..42)
    c.fill_rect(4, 40, 10, 42, cn[2])
    c.fill_rect(37, 40, 43, 42, cn[2])

    # Caged bulkhead exterior utility lamp centered over doorway (x=21..26, y=12..15)
    c.fill_rect(21, 12, 26, 15, st[2])
    c.fill_rect(22, 13, 25, 14, cr[6])
    c.set(23, 13, yl[5])
    c.vline(23, 12, 15, st[3])  # wire cage rib

    # --- 3. Recessed Heavy Weathered Pale-Blue Steel Access Doorway (x=11..36, y=16..42) ---
    # Deep concrete & dark steel reveal frame
    c.fill_rect(11, 16, 36, 42, st[0])
    c.hline(12, 35, 16, st[3])
    c.vline(11, 16, 42, cn[1])
    c.vline(36, 16, 42, cn[5])
    # Inner steel doorframe jamb (x=12..35, y=17..41)
    c.fill_rect(12, 17, 35, 41, tl[2])

    # Double unequal pale-blue painted steel door leaves:
    # Left main door leaf (x=13..26, y=18..41) + Right narrow bolted leaf (x=28..34, y=18..41)
    c.fill_rect(13, 18, 26, 41, tl[5])
    c.fill_rect(28, 18, 34, 41, tl[4])
    # Top-left sunlit highlights & right-bottom shaded bevels on pale-blue steel panels
    c.hline(13, 26, 18, tl[6])
    c.vline(13, 18, 40, tl[6])
    c.hline(28, 34, 18, tl[5])
    # Center vertical astragal seam between doors (x=27)
    c.vline(27, 17, 41, st[0])
    c.vline(26, 18, 41, tl[3])

    # Heavy external steel barrel hinges along left & right edges
    for hy in (21, 30, 38):
        c.fill_rect(12, hy, 13, hy + 2, st[3])
        c.set(12, hy, st[5])
        c.fill_rect(34, hy, 35, hy + 2, st[2])
        c.set(34, hy, st[4])

    # Lower stamped ventilation louver slats & weathered rust chips near door kickplate
    for ly in (36, 38):
        c.hline(15, 23, ly, tl[2])
        c.hline(15, 23, ly + 1, tl[6])
    # Rust patina & chipped blue paint at bottom corners of weathered steel door
    for rx, ry, col in (
        (13, 40, ch[3]), (14, 41, ch[4]), (15, 41, ch[3]),
        (25, 40, ch[4]), (26, 41, ch[2]), (28, 41, ch[3]),
        (33, 40, ch[4]), (34, 41, ch[3]),
    ):
        c.set(rx, ry, col)

    # Small upper wire-glass observation window on right leaf (x=29..33, y=20..25)
    c.fill_rect(29, 20, 33, 25, st[1])
    c.fill_rect(30, 21, 32, 24, P["glass"][2])
    c.set(30, 21, P["glass"][5])
    c.set(31, 22, P["glass"][4])

    # --- 4. Red 'KEEP OUT / 立入禁止' Warning Sign Plate (x=15..25, y=20..25) ---
    c.fill_rect(15, 20, 25, 25, wh[6])
    c.fill_rect(16, 21, 24, 24, rd[2])
    c.hline(16, 24, 21, rd[3])
    # Crisp white pixel-kanji strokes ('立入禁止' 4-character micro-glyphs)
    for kx in (17, 19, 21, 23):
        c.set(kx, 22, wh[6])
        c.set(kx, 23, wh[5])
    c.set(18, 23, rd[1])
    c.set(22, 22, wh[6])

    # --- 5. Heavy Galvanized Padlock Chain Wrapped Across Center Handles (x=22..30, y=28..34) ---
    # Door vertical pull handles on both leaves (x=24 and x=29, y=28..32)
    c.vline(24, 28, 32, st[2])
    c.vline(29, 28, 32, st[2])
    # Heavy silver-grey iron link chain looped tightly around both handles!
    chain_pts = [
        (23, 29, st[6]), (24, 29, st[4]), (25, 30, st[6]), (26, 30, st[3]),
        (27, 30, st[6]), (28, 30, st[4]), (29, 29, st[6]), (30, 29, st[3]),
        (24, 31, st[3]), (25, 31, st[5]), (28, 31, st[5]), (29, 31, st[2]),
        (26, 31, st[6]), (27, 31, st[4]),
    ]
    for cx, cy, col in chain_pts:
        c.set(cx, cy, col)
    # Chunky brass padlock hanging in center at x=26..27, y=32..34 (with 1px drop shadow)
    c.fill_rect(26, 32, 28, 35, ku[1])  # shadow behind padlock
    c.hline(26, 27, 31, st[5])          # shackle loop
    c.fill_rect(25, 32, 27, 34, yl[3])  # brass padlock body
    c.set(25, 32, yl[5])                # bright brass glint
    c.set(26, 33, ku[1])                # keyhole dot

    # --- 6. Projecting Concrete Door Threshold Step (x=10..37, y=42..45) ---
    c.fill_rect(10, 42, 37, 43, cn[5])  # 2px 3/4 step tread top
    c.hline(10, 37, 42, cn[6])
    c.fill_rect(10, 44, 37, 45, cn[2])  # 2px step riser front
    c.stroke_rect(10, 42, 37, 45, cn[0])
    c.hline(11, 36, 42, cn[6])
    c.hline(11, 36, 43, cn[4])

    c.save("jp-j08-rooftop-door-lock")


# ==============================================================================
# 3. jp-j08-rooftop-bench-view (48x32, 3x2, Class B)
# Sun-bleached slatted wooden rooftop bench with steel frame holding a forgotten
# soda can and open paperback manga on the seat. NO people.
# ==============================================================================
def gen_rooftop_bench_view() -> None:
    c = Canvas(48, 32)
    kn = P["kinari"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    ch = P["cha"]
    pv = P["pavement"]
    bl = P["blue"]
    wh = P["white"]
    pk = P["pink"]
    yl = P["yellow"]
    ku = P["kuro"]

    # --- 1. Ground Contact Shadow under Steel Bench Frame ---
    c.fill_rect(4, 26, 43, 28, pv[0])
    c.hline(5, 42, 25, pv[1])

    # --- 2. Steel Frame Rear Legs (Depth-offset higher & darker: y=21..25) ---
    for lx in (8, 24, 40):
        c.fill_rect(lx, 21, lx + 1, 25, st[1])
        c.set(lx, 25, ch[2])  # slight rooftop rust at foot

    # --- 3. Sun-Bleached Slatted Wooden Backrest & Steel Uprights (x=4..43, y=4..14) ---
    # Three vertical steel backrest posts peeking behind/between slats
    for px in (7, 23, 39):
        c.fill_rect(px, 4, px + 1, 14, st[2])
        c.set(px, 4, st[5])

    # Upper sun-bleached wood backrest slat (x=4..43, y=5..8)
    c.fill_rect(4, 5, 43, 8, kn[3])
    c.stroke_rect(4, 5, 43, 8, wd[1])
    c.hline(5, 42, 5, kn[5])  # top-edge sun-bleached highlight
    c.hline(5, 42, 6, kn[4])
    c.hline(5, 42, 7, cd[4])
    # Weathered wood grain flecks & carriage bolts
    for gx in (11, 16, 28, 34):
        c.set(gx, 6, kn[2])
        c.set(gx + 1, 7, cd[3])
    for bx in (7, 23, 39):
        c.set(bx, 6, st[5])

    # Lower sun-bleached wood backrest slat (x=4..43, y=10..13)
    c.fill_rect(4, 10, 43, 13, kn[3])
    c.stroke_rect(4, 10, 43, 13, wd[1])
    c.hline(5, 42, 10, kn[4])
    c.hline(5, 42, 11, cd[5])
    c.hline(5, 42, 12, cd[3])
    for bx in (7, 23, 39):
        c.set(bx, 11, st[4])

    # --- 4. 3/4 Slatted Sun-Bleached Wooden Bench Seat (x=3..44, y=14..21) ---
    # 6px deep 3/4 horizontal seat plane made of 3 parallel weathered planks + 1px front bevel + 1px steel apron
    c.fill_rect(3, 14, 44, 21, wd[1])
    # Rear seat plank (y=15..16)
    c.hline(4, 43, 15, kn[4])
    c.hline(4, 43, 16, cd[4])
    # Middle seat plank (y=17..18, 1px slat shadow line simulated by darker top grain spots)
    c.hline(4, 43, 17, kn[2])  # plank gap groove
    c.hline(4, 43, 18, kn[4])
    # Front seat plank + 1px crisp sunlit front edge bevel (y=19..20)
    c.hline(4, 43, 19, cd[5])
    c.hline(4, 43, 20, kn[5])
    # Sun-bleached driftwood grain streaks across seat planks
    for gx, gy in ((9, 15), (17, 16), (20, 18), (22, 19), (37, 15), (41, 18)):
        c.set(gx, gy, cd[3])
    # Under-seat dark steel horizontal frame apron (y=21)
    c.hline(4, 43, 21, st[1])

    # --- 5. Front Steel Bench Legs & Depth Stretcher Bars (y=22..28) ---
    # Horizontal under-seat stretcher tie bar
    c.hline(7, 40, 24, st[2])
    for lx in (6, 22, 38):
        # Diagonal depth brace connecting front leg to rear leg
        c.set(lx + 2, 23, st[2])
        # Front vertical steel leg (y=22..27)
        c.vline(lx, 22, 27, st[0])
        c.vline(lx + 1, 22, 27, st[5])
        c.vline(lx + 2, 22, 27, st[2])
        # Slight orange-brown rust patina + bolted flange foot at y=27..28
        c.set(lx + 1, 26, ch[4])
        c.hline(lx, lx + 2, 28, st[1])

    # --- 6. Forgotten Rooftop Props on Seat: Soda Can & Open Paperback Manga (NO people!) ---
    # (A) Forgotten chilled blue-and-white aluminum soda can (x=11..14, y=11..17)
    c.fill_rect(12, 16, 15, 17, wd[1])  # tiny contact shadow on bench slats
    c.fill_rect(11, 12, 13, 16, bl[4])
    c.vline(11, 12, 16, bl[5])          # bright left cylindrical sheen
    c.vline(13, 12, 16, bl[2])          # right cylinder shade
    c.hline(11, 13, 14, wh[6])          # crisp white soda label stripe
    c.set(13, 14, wh[4])
    c.hline(11, 13, 11, st[6])          # silver aluminum pull-tab top ellipse
    c.set(12, 11, st[3])                # drink opening tab dot

    # (B) Open thick paperback shonen manga resting face-up on right seat (x=26..37, y=13..19)
    # Contact shadow & colorful manga cover edges peeking underneath
    c.fill_rect(26, 18, 38, 19, wd[1])
    c.hline(26, 31, 18, pk[3])          # left cover spine peek
    c.hline(32, 37, 18, yl[4])          # right cover edge peek
    # Thick paper page-block front edge (y=17)
    c.hline(26, 31, 17, wh[3])
    c.set(32, 17, wh[1])                # center binding spine dip
    c.hline(33, 37, 17, wh[3])
    # Open left & right manga pages in 3/4 view (y=13..16)
    c.fill_rect(26, 13, 31, 16, wh[6])  # sunlit left page
    c.vline(32, 13, 16, wh[2])          # center gutter crease
    c.fill_rect(33, 13, 37, 16, wh[5])  # slightly shaded right page
    # Crisp tiny comic-panel ink boxes on open pages!
    c.fill_rect(27, 14, 28, 15, ku[3])
    c.hline(29, 30, 14, ku[2])
    c.set(30, 15, pk[3])                # tiny color splash / bookmark ribbon
    c.hline(34, 36, 14, ku[3])
    c.fill_rect(34, 15, 35, 16, ku[2])

    c.save("jp-j08-rooftop-bench-view")


# ==============================================================================
# 4. jp-j08-rooftop-water-tank (64x64, 4x4, Class A)
# Large elevated ivory-grey fiberglass cylindrical school rooftop water tank
# resting on steel girder frame with vertical iron maintenance ladder and pipes.
# ==============================================================================
def gen_rooftop_water_tank() -> None:
    c = Canvas(64, 64)
    wh = P["white"]
    cr = P["cream"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    tl = P["tile"]
    rd = P["red"]
    ch = P["cha"]
    ku = P["kuro"]

    # --- 1. Ground Contact Shadow under Steel Tower Frame, Pipes & Ladder ---
    c.fill_rect(8, 58, 57, 61, pv[0])
    c.fill_rect(12, 55, 51, 58, pv[1])

    # --- 2. Elevated Structural Steel Girder Support Frame (y=38..60) ---
    # Rear steel girder legs (depth-offset higher & darker: x=17..19 & x=41..43, y=40..55)
    for rlx in (17, 41):
        # Concrete rear footing block (y=53..55)
        c.fill_rect(rlx - 1, 53, rlx + 3, 55, cn[2])
        c.hline(rlx - 1, rlx + 3, 53, cn[4])
        # Rear steel H-beam column
        c.fill_rect(rlx, 40, rlx + 2, 53, tl[1])
        c.vline(rlx + 1, 40, 53, tl[2])

    # Rear diagonal steel X-bracing struts
    c.line(19, 42, 41, 52, st[1])
    c.line(41, 42, 19, 52, st[1])

    # Central vertical insulated supply & riser pipes descending beneath tank (x=25..35, y=39..59)
    # Concrete rooftop pipe curb collar (x=23..37, y=56..59)
    c.fill_rect(23, 56, 37, 59, cn[3])
    c.stroke_rect(23, 56, 37, 59, cn[0])
    c.hline(24, 36, 56, cn[5])
    # Left slender drain/overflow pipe (x=25..27, y=40..57)
    c.vline(25, 40, 57, st[1])
    c.vline(26, 40, 57, st[5])
    c.vline(27, 40, 57, st[2])
    # Main thick insulated water riser pipe (x=31..34, y=39..57)
    c.vline(31, 39, 57, st[1])
    c.vline(32, 39, 57, wh[5])
    c.vline(33, 39, 57, wh[3])
    c.vline(34, 39, 57, st[2])
    # Pipe flange rings
    for fy in (44, 52):
        c.hline(30, 35, fy, st[4])
    # Red cast-iron gate valve handwheel on main riser (x=28..31, y=47..50)
    c.hline(30, 31, 48, st[3])
    c.fill_rect(28, 47, 29, 50, rd[2])
    c.set(28, 47, rd[4])
    c.set(28, 50, rd[1])

    # Front diagonal steel X-bracing angle-irons between front girder columns (x=13..46, y=42..57)
    c.line(13, 43, 46, 56, tl[3])
    c.line(13, 44, 46, 57, tl[1])
    c.line(46, 43, 13, 56, tl[3])
    c.line(46, 44, 13, 57, tl[1])
    # Center gusset plate where X-braces cross (x=28..31, y=49..51)
    c.fill_rect(29, 49, 31, 51, tl[4])
    c.set(29, 49, st[6])

    # Steel Girder Platform Ring Frame under Tank Base (x=9..51, y=38..42)
    c.fill_rect(9, 38, 51, 42, tl[2])
    c.stroke_rect(9, 38, 51, 42, st[0])
    c.hline(10, 50, 38, st[5])  # 3/4 top girder flange highlight
    c.hline(10, 50, 39, tl[4])
    c.hline(10, 50, 41, tl[1])
    # Bolted girder splice rivets
    for rx in range(14, 49, 6):
        c.set(rx, 40, st[5])

    # Front heavy painted blue-grey steel H-beam legs + concrete footing pads (x=10..13 & x=46..49, y=42..61)
    for flx in (10, 46):
        # Concrete rooftop foundation pad (x=flx-1..flx+4, y=57..61)
        c.fill_rect(flx - 1, 57, flx + 4, 61, cn[3])
        c.stroke_rect(flx - 1, 57, flx + 4, 61, cn[0])
        c.hline(flx, flx + 3, 57, cn[6])
        c.hline(flx, flx + 3, 58, cn[5])
        # Front H-beam steel column (y=42..57)
        c.vline(flx, 42, 57, st[0])
        c.vline(flx + 1, 42, 57, tl[5])
        c.vline(flx + 2, 42, 57, tl[3])
        c.vline(flx + 3, 42, 57, st[0])
        # Steel anchor baseplate & slight rust spot
        c.hline(flx, flx + 3, 56, st[4])
        c.set(flx + 2, 55, ch[4])

    # --- 3. Large Cylindrical Ivory-Grey FRP Rooftop Water Tank (x=10..50, y=4..39) ---
    cx = 30.0
    rx = 20.0
    # Cylindrical vertical shell + curved elliptical bottom skirt (y=10..39)
    # For each column x in 10..50, compute elliptical bottom y_bot and cylindrical lateral shading!
    for x in range(10, 51):
        nx = (x - cx) / rx  # -1.0 .. +1.0
        if abs(nx) > 1.0:
            continue
        # Elliptical bottom curve centered at y=34.5 with ry_bot=4.2
        dy_bot = (max(0.0, 1.0 - nx * nx) ** 0.5) * 4.2
        y_bot = int(round(34.5 + dy_bot))

        # True cylindrical FRP ivory-grey lateral ramp (sunlit from top-left):
        if x in (10, 50):
            col = cn[0]      # outer silhouette contour
        elif nx < -0.72:
            col = wh[4]      # left rounded edge
        elif nx < -0.25:
            col = cr[6]      # bright sunlit ivory-cream FRP highlight band
        elif nx < 0.22:
            col = wh[5]      # clean warm-white mid-left face
        elif nx < 0.58:
            col = wh[3]      # cool ivory-grey mid-right shade
        elif nx < 0.85:
            col = cn[3]      # cylindrical core shadow
        else:
            col = wh[2]      # subtle right rim reflected light

        for y in range(10, y_bot + 1):
            c.set(x, y, col)
        # Crisp curved bottom outline sitting in the steel cradle
        c.set(x, y_bot, cn[0])
        if 11 <= x <= 49:
            c.set(x, y_bot - 1, cn[2] if nx > 0 else wh[3])

    # Curved horizontal FRP reinforcing flange ribs wrapping around cylinder (at y_base=18.5 & 26.5)
    for y_rib_c in (18.5, 26.5):
        for x in range(11, 50):
            nx = (x - cx) / rx
            dy = (max(0.0, 1.0 - nx * nx) ** 0.5) * 3.8
            ry_px = int(round(y_rib_c + dy))
            c.set(x, ry_px, cn[2] if nx > 0.2 else wh[2])
            c.set(x, ry_px + 1, cr[6] if nx < 0.35 else wh[4])
    # Vertical bolted FRP panel seam lines
    for sx, scol in ((21, wh[3]), (38, cn[2])):
        c.vline(sx, 15, 36, scol)

    # --- 4. Unmistakable 12px-Tall 3/4 Elliptical Domed Tank Top Cap (cx=30, cy=10, rx=20, ry=6.0) ---
    # Check view34-guide.png: wide ellipse top cap (>=4px, here 12px!) with molded inner ring & manhole hatch
    c.fill_ellipse(cx, 10.0, rx, 6.0, wh[5])
    c.fill_ellipse(cx - 2.0, 9.2, rx - 3.5, 4.4, cr[6])  # top-left sunlit dome highlight
    c.stroke_ellipse(cx, 10.0, rx, 6.0, cn[0])
    # Front rim highlight + 1px under-lip shadow along front half of top ellipse (y >= 10)
    for x in range(11, 50):
        nx = (x - cx) / rx
        dy = (max(0.0, 1.0 - nx * nx) ** 0.5) * 6.0
        y_front = int(round(10.0 + dy))
        c.set(x, y_front - 1, cr[6] if nx < 0.4 else wh[4])
        c.set(x, y_front, cn[2])
        c.set(x, y_front + 1, wh[2] if nx < 0.2 else cn[3])

    # Raised Circular Inspection Manhole Hatch on Tank Roof (cx=27, cy=8.5, rx=5.0, ry=2.4)
    c.fill_ellipse(27.0, 9.2, 5.0, 2.3, cn[2])  # manhole neck collar
    c.fill_ellipse(27.0, 8.0, 5.0, 2.3, wh[6])  # bolted hatch lid top
    c.stroke_ellipse(27.0, 8.0, 5.0, 2.3, st[2])
    c.hline(25, 29, 8, cr[6])
    # Gooseneck air-vent breather pipe on right side of tank dome (x=37..41, y=2..8)
    c.vline(38, 3, 8, st[5])
    c.vline(39, 3, 8, st[2])
    c.hline(38, 41, 2, st[5])
    c.hline(38, 41, 3, st[2])
    c.fill_rect(40, 3, 41, 5, st[1])  # downward vent hood mouth

    # External Water-Level Sight Gauge & Warning Label Plate on Tank Front (x=17..26, y=17..33)
    # Vertical sight-gauge pipe + red float marker (x=17..18, y=16..33)
    c.hline(15, 17, 16, st[3])
    c.hline(15, 17, 33, st[3])
    c.vline(17, 16, 33, wh[6])
    c.vline(18, 16, 33, st[3])
    c.fill_rect(17, 22, 18, 23, rd[3])  # red water-level indicator float!
    # Tiny blue/white '飲料水 / WATER' plate (x=25..31, y=22..25)
    c.fill_rect(25, 22, 31, 25, wh[6])
    c.stroke_rect(25, 22, 31, 25, tl[3])
    c.hline(26, 30, 23, P["blue"][3])

    # --- 5. Vertical Iron Maintenance Ladder & Safety Hoop Cage on Right (x=49..57, y=7..59) ---
    # Stand-off mounting brackets bolting ladder to tank & steel frame
    for by in (14, 26, 39, 50):
        c.hline(48, 52, by, st[2])
    # Left & right vertical iron ladder rails (x=51 and x=55, y=7..59)
    c.vline(51, 8, 59, st[1])
    c.vline(52, 8, 59, st[5])
    c.vline(55, 8, 59, st[1])
    c.vline(56, 8, 59, st[4])
    # Top curved handrail gooseneck looping onto tank roof (y=6..8)
    c.hline(48, 52, 6, st[5])
    c.hline(52, 56, 7, st[4])
    # Horizontal iron rungs every 4px
    for ry in range(11, 58, 4):
        c.hline(52, 55, ry, st[5])
        c.hline(52, 55, ry + 1, st[1])
    # Curved safety cage hoops around upper half of ladder (y=12..34)
    for hy in (12, 19, 26, 33):
        c.hline(52, 57, hy, st[4])
        c.set(57, hy + 1, st[2])
    c.vline(57, 12, 34, st[3])  # outer safety cage vertical strap

    c.save("jp-j08-rooftop-water-tank")


# ==============================================================================
# 5. jp-j08-rooftop-ac-cluster (48x32, 3x2, Class B)
# Cluster of two boxy commercial school rooftop HVAC outdoor fan units joined
# by galvanized sheet-metal air ducts.
# ==============================================================================
def gen_rooftop_ac_cluster() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ib = P["ibushi"]
    ku = P["kuro"]
    bl = P["blue"]
    rd = P["red"]
    ch = P["cha"]

    # --- 1. Ground Contact Shadow & Concrete/Rubber Sleeper Curbs ---
    c.fill_rect(2, 27, 45, 29, pv[0])
    # Concrete equipment mounting pads under left & right HVAC units
    c.fill_rect(3, 26, 22, 28, cn[2])
    c.hline(3, 22, 26, cn[4])
    c.fill_rect(24, 26, 44, 28, cn[2])
    c.hline(24, 44, 26, cn[4])
    # Black rubber anti-vibration blocks
    for bx in (5, 19, 26, 38):
        c.fill_rect(bx, 26, bx + 1, 27, ku[1])

    # --- 2. Overhead Galvanized Sheet-Metal Joining Air Duct & Roof Intake Hood ---
    # Rear/Right galvanized roof duct riser curbed into rooftop slab (x=40..45, y=13..26)
    _draw_top_plane(
        c,
        39,
        11,
        45,
        16,
        out=st[0],
        dk=st[3],
        md=st[4],
        lt=st[5],
        hi=st[6],
        eave=st[1],
    )
    c.fill_rect(40, 17, 45, 26, st[3])
    c.stroke_rect(40, 17, 45, 26, st[0])
    c.vline(41, 17, 25, st[5])
    c.hline(40, 45, 21, st[5])  # galvanized standing-seam flange

    # Overhead horizontal galvanized bridge air duct joining Unit 1 -> Unit 2 -> Roof riser (x=16..42, y=3..9)
    _draw_top_plane(
        c,
        16,
        3,
        41,
        8,
        out=st[0],
        dk=st[3],
        md=st[4],
        lt=st[5],
        hi=st[6],
        eave=st[1],
    )
    # Vertical duct elbow collars dropping into Unit 1 (x=16..20, y=8..10) & Unit 2 (x=33..37, y=8..11)
    c.fill_rect(16, 8, 20, 9, st[3])
    c.vline(16, 8, 9, st[0])
    c.vline(20, 8, 9, st[0])
    c.fill_rect(34, 8, 38, 10, st[3])
    c.vline(34, 8, 10, st[0])
    c.vline(38, 8, 10, st[0])
    # Vertical duct drop down into right roof-curb riser (x=39..43, y=7..12)
    c.fill_rect(39, 7, 43, 12, st[4])
    c.vline(43, 7, 12, st[0])
    c.hline(39, 43, 9, st[6])
    # Galvanized duct flange seams along top bridge
    for fx in (22, 28, 34):
        c.vline(fx, 4, 6, st[6])
        c.vline(fx + 1, 4, 6, st[2])

    # --- 3. Left Commercial School HVAC Outdoor Unit #1 (Larger Unit, x=3..22, y=7..26) ---
    # 6px 3/4 sheet-metal top lid (y=7..12): 4px flat top + 1px bevel + 1px overhang shadow
    _draw_top_plane(
        c,
        3,
        7,
        22,
        12,
        out=st[0],
        dk=cw[2],
        md=cw[3],
        lt=cw[4],
        hi=wh[6],
        eave=st[1],
    )
    # Recessed top exhaust louver strip on Unit 1 lid (x=6..14, y=8..9)
    c.fill_rect(6, 8, 14, 9, st[2])
    for gx in range(7, 14, 2):
        c.set(gx, 8, st[4])

    # Unit 1 front cabinet body (x=3..22, y=13..26)
    c.fill_rect(3, 13, 22, 26, cw[3])
    c.stroke_rect(3, 13, 22, 26, st[0])
    c.vline(4, 13, 25, wh[5])   # sunlit left bevel
    c.vline(16, 13, 25, st[1])  # vertical panel seam separating fan bay & compressor bay

    # Large circular condenser fan cavity & wire mesh guard (cx=10, cy=19.5, r=5.0)
    c.fill_ellipse(10.0, 19.5, 5.0, 5.0, ku[1])
    # 3-blade condenser fan silhouette inside dark housing
    c.fill_rect(9, 19, 11, 20, st[3])   # hub
    c.set(10, 19, st[5])
    for bx, by in ((7, 17), (8, 18), (12, 17), (13, 18), (9, 22), (10, 23), (11, 22)):
        c.set(bx, by, ku[4])
    # Concentric & crosshair wire fan guard grille
    c.stroke_ellipse(10.0, 19.5, 5.0, 5.0, st[2])
    c.hline(6, 14, 19, st[3])
    c.vline(10, 15, 24, st[3])
    for wx in (8, 12):
        for wy in (17, 22):
            c.set(wx, wy, st[4])

    # Right service panel on Unit 1 (x=17..21, y=14..25)
    c.fill_rect(18, 14, 20, 15, bl[3])  # blue commercial HVAC brand badge
    c.set(18, 14, wh[6])
    c.set(19, 17, rd[3])                # tiny warning sticker
    for ly in (20, 22, 24):
        c.hline(18, 20, ly, st[2])      # lower compressor vents

    # --- 4. Right Companion HVAC Outdoor Unit #2 (x=25..40, y=9..26) ---
    # 6px 3/4 sheet-metal top lid (y=9..14)
    _draw_top_plane(
        c,
        25,
        9,
        40,
        14,
        out=st[0],
        dk=cw[2],
        md=cw[3],
        lt=cw[4],
        hi=wh[6],
        eave=st[1],
    )
    # Unit 2 front cabinet body (x=25..40, y=15..26)
    c.fill_rect(25, 15, 40, 26, cw[3])
    c.stroke_rect(25, 15, 40, 26, st[0])
    c.vline(26, 15, 25, wh[5])
    c.vline(36, 15, 25, st[1])

    # Circular condenser fan guard on Unit 2 (cx=31.0, cy=20.5, r=4.2)
    c.fill_ellipse(31.0, 20.5, 4.2, 4.2, ku[1])
    c.fill_rect(30, 20, 31, 21, st[4])
    for bx, by in ((29, 18), (33, 19), (31, 23), (29, 22)):
        c.set(bx, by, ku[4])
    c.stroke_ellipse(31.0, 20.5, 4.2, 4.2, st[2])
    c.hline(27, 35, 20, st[3])
    c.vline(31, 17, 24, st[3])

    # Service panel & green power LED / badge on Unit 2 (x=37..39)
    c.fill_rect(37, 16, 39, 17, bl[3])
    c.set(38, 19, P["green"][4])
    c.hline(37, 39, 22, st[2])
    c.hline(37, 39, 24, st[2])

    # --- 5. Lower Insulated Refrigerant Conduit & Drain Hose Linking Both Units (x=21..26, y=22..26) ---
    c.hline(22, 25, 22, ib[6])   # cream foam-wrapped refrigerant pipe
    c.hline(22, 25, 23, ku[2])   # black electrical conduit
    c.vline(23, 23, 26, ib[5])   # condensate drip line
    c.set(21, 25, ch[4])         # tiny weathered rust spot at valve fitting

    c.save("jp-j08-rooftop-ac-cluster")


# ==============================================================================
# 6. jp-j08-rooftop-antenna-tv (32x48, 2x3, Class A)
# Galvanized roof mast bearing Yagi television antenna elements, lightning rod
# finial and spinning metal anemometer weather cups.
# ==============================================================================
def gen_rooftop_antenna_tv() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    ku = P["kuro"]

    # --- 1. Ground Contact Shadow under Concrete Plinth & Tripod Foot Pads ---
    c.fill_rect(4, 43, 27, 45, pv[0])
    c.fill_rect(9, 44, 22, 46, pv[0])

    # --- 2. Concrete Rooftop Anchor Block (Class A 3/4 Plinth, x=9..22, y=35..44) ---
    # 5px 3/4 concrete top surface (y=35..39) + 1px front bevel + front concrete riser (y=40..44)
    _draw_top_plane(
        c,
        9,
        35,
        22,
        40,
        out=cn[0],
        dk=cn[3],
        md=cn[4],
        lt=cn[5],
        hi=cn[6],
        eave=cn[1],
    )
    c.fill_rect(9, 41, 22, 44, cn[3])
    c.vline(9, 41, 44, cn[0])
    c.vline(22, 41, 44, cn[0])
    c.hline(9, 22, 44, cn[0])
    c.vline(10, 41, 43, cn[4])
    c.hline(10, 21, 43, cn[2])

    # Left & Right Concrete Outrigger Foot Blocks for Tripod Legs (x=4..7 & x=24..27, y=41..44)
    for px in (4, 24):
        c.fill_rect(px, 41, px + 3, 44, cn[3])
        c.stroke_rect(px, 41, px + 3, 44, cn[0])
        c.hline(px + 1, px + 2, 41, cn[5])

    # --- 3. Galvanized Steel Tripod Stay Struts & Weatherproof Coax Box ---
    # Rear center brace leg onto concrete plinth back
    c.vline(15, 29, 36, st[2])
    # Left & Right diagonal galvanized tripod stay struts (y=29..41)
    c.line(14, 29, 5, 41, st[5])
    c.line(14, 30, 6, 41, st[2])
    c.line(17, 29, 26, 41, st[4])
    c.line(17, 30, 25, 41, st[1])

    # Central mast base flange bolted in middle of concrete block 3/4 top (x=13..18, y=36..38)
    c.fill_rect(13, 36, 18, 38, st[2])
    c.hline(13, 18, 36, st[5])
    c.set(14, 37, st[6])
    c.set(17, 37, st[6])

    # Central Vertical Galvanized Steel Mast Pole (x=15..16, y=5..37)
    c.vline(14, 24, 36, st[1])  # lower thicker mast sleeve
    c.vline(15, 5, 37, st[6])   # bright sunlit galvanized shaft
    c.vline(16, 5, 37, st[2])   # shaded right shaft

    # Small grey weatherproof VHF/UHF booster & coax junction box clamped to mast (x=17..21, y=30..34)
    c.fill_rect(17, 30, 21, 34, cw[3])
    c.stroke_rect(17, 30, 21, 34, st[1])
    c.hline(18, 20, 30, wh[6])
    # Black coaxial cable looping down from antenna boom into booster box & down mast
    c.vline(19, 23, 29, ku[1])
    c.vline(13, 33, 38, ku[1])

    # --- 4. Top Copper/Brass Lightning Rod Finial (避雷針, x=15..16, y=1..6) ---
    c.set(15, 1, yl[5])
    c.set(15, 2, yl[4])
    c.set(16, 2, or_[3])
    c.fill_rect(15, 3, 16, 5, or_[4])
    c.set(15, 3, yl[5])
    c.hline(14, 17, 5, st[5])  # insulator collar

    # --- 5. Weather-Club Spinning Anemometer Cups & Wind Vane (風향風속계, y=8..13) ---
    # Horizontal cross-arm (x=6..26, y=10)
    c.hline(6, 26, 10, st[4])
    c.hline(6, 26, 11, st[1])
    c.fill_rect(14, 9, 17, 11, st[5])  # mast clamp

    # Left arm: directional wind-vane arrow & red tail fin (x=4..12, y=8..12)
    c.fill_rect(4, 8, 6, 11, rd[3])    # crisp red tail fin!
    c.set(4, 8, rd[4])
    c.hline(7, 12, 10, st[5])
    c.set(12, 9, st[6])                # arrow pointer tip
    c.set(12, 11, st[3])

    # Right arm: 3-cup spinning metal anemometer rotor (x=19..28, y=7..12)
    c.vline(23, 8, 11, st[5])          # rotor spindle
    c.hline(20, 27, 9, st[3])
    # Left hemisphere cup (x=19..20, y=8..10)
    c.fill_rect(19, 8, 20, 10, cw[5])
    c.set(20, 9, st[2])                # concave cup hollow
    # Center-top hemisphere cup (x=23..24, y=7..8)
    c.fill_rect(23, 7, 24, 8, wh[6])
    c.set(24, 8, st[3])
    # Right hemisphere cup (x=26..28, y=8..10)
    c.fill_rect(26, 8, 27, 10, st[2])  # dark concave cup mouth facing viewer
    c.vline(28, 8, 10, cw[5])          # bright convex outer shell

    # --- 6. Yagi-Uda Rooftop Television Antenna Array (八木アンテナ, x=3..29, y=15..27) ---
    # Rear H-shaped reflector element at left (x=3..6, y=15..26)
    c.vline(4, 15, 26, st[4])
    c.vline(5, 15, 26, st[1])
    c.hline(3, 6, 15, st[6])
    c.hline(3, 6, 26, st[3])

    # Slanted 3/4 horizontal Yagi boom bar pointing slightly forward-right (x=4..28, y=20..22)
    c.hline(4, 17, 20, st[5])
    c.hline(4, 17, 21, st[1])
    c.hline(16, 28, 21, st[5])
    c.hline(16, 28, 22, st[1])
    # Mast mounting U-bolt bracket at center (x=14..17, y=19..22)
    c.fill_rect(14, 19, 17, 22, st[3])
    c.set(15, 19, st[6])

    # Parallel transverse aluminum dipole & director elements (tapering slightly toward front-right tip)
    elements = [
        (8, 16, 25),   # folded dipole (with black balun box)
        (12, 16, 25),  # director 1
        (18, 17, 25),  # director 2
        (22, 17, 25),  # director 3
        (26, 18, 24),  # director 4 (front tip)
    ]
    for ex, ey1, ey2 in elements:
        # 3/4 slanted cross-dipole element (2px wide diagonal feel via top-left offset)
        c.vline(ex, ey1, ey2, st[6])
        c.vline(ex + 1, ey1, ey2, st[2])
        c.set(ex, ey1, wh[6])
    # Folded dipole loop & black weatherproof balun feeder cap at x=8..9
    c.vline(9, 16, 25, st[4])
    c.fill_rect(8, 20, 9, 21, ku[1])

    c.save("jp-j08-rooftop-antenna-tv")


# ==============================================================================
# 7. jp-j08-rooftop-planter-bx (48x32, 3x2, Class B)
# Long terracotta-brown plastic school gardening club planter trough growing
# bright yellow sunflowers and climbing morning glory trellises.
# ==============================================================================
def gen_rooftop_planter_bx() -> None:
    c = Canvas(48, 32)
    br = P["brick"]
    rt = P["rooftile"]
    sl = P["soil"]
    fl = P["foliage"]
    gr = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    pk = P["pink"]
    wh = P["white"]
    sw = P["straw"]
    wd = P["wood"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Long Planter Trough ---
    c.fill_rect(4, 27, 44, 29, pv[0])
    c.hline(5, 43, 26, pv[1])

    # --- 2. Back Trellis & Tall Plants Behind Front Planter Rim ---
    # Right side: Classic Japanese school gardening bamboo/green-stake lattice trellis (x=25..41, y=3..19)
    for sx in (27, 33, 39):
        c.vline(sx, 3, 19, sw[3])
        c.set(sx, 3, sw[5])
    for hy in (6, 11, 15):
        c.hline(26, 40, hy, sw[4])
        c.hline(26, 40, hy + 1, sw[1])
    # Diagonal cross-ties on trellis
    c.line(27, 15, 33, 6, sw[2])
    c.line(33, 15, 39, 6, sw[2])

    # --- 3. Long Terracotta-Brown Plastic Planter Trough (x=5..42, y=17..28, Class B) ---
    # 5px deep 3/4 rectangular top rim & dark potting soil bed (y=17..21)
    c.fill_rect(5, 17, 42, 21, br[1])
    c.hline(6, 41, 17, br[4])           # back terracotta rim lip
    c.vline(5, 17, 21, br[1])
    c.vline(42, 17, 21, br[1])
    c.vline(6, 18, 20, br[5])           # left rim highlight
    c.vline(41, 18, 20, br[3])          # right rim
    # Rich dark potting soil inside trough (x=7..40, y=18..20)
    c.fill_rect(7, 18, 40, 20, sl[1])
    for sx, sy, col in (
        (9, 19, sl[2]), (13, 18, sl[0]), (17, 19, sl[3]), (22, 20, sl[2]),
        (26, 19, sl[0]), (30, 18, sl[2]), (35, 19, sl[3]), (38, 20, sl[0]),
    ):
        c.set(sx, sy, col)
    # Front 3/4 terracotta collar lip highlight (y=21) & overhang shadow (y=22)
    c.hline(5, 42, 21, br[5])
    c.set(5, 21, br[1])
    c.set(42, 21, br[1])
    c.hline(5, 42, 22, br[1])

    # Ribbed terracotta front trough body (x=6..41, y=23..27) + drip tray saucer (y=28)
    c.fill_rect(6, 23, 41, 27, br[3])
    c.vline(6, 23, 27, br[0])
    c.vline(41, 23, 27, br[0])
    c.vline(7, 23, 26, br[5])           # left sunlit terracotta edge
    c.hline(7, 40, 23, rt[3])
    # Molded vertical plastic planter ribs
    for rx in (13, 20, 27, 34):
        c.vline(rx, 23, 26, br[2])
        c.vline(rx + 1, 23, 26, br[4])
    # Bottom terracotta drainage saucer tray (x=5..42, y=27..28)
    c.hline(5, 42, 27, br[4])
    c.hline(5, 42, 28, br[0])
    c.set(5, 27, br[0])
    c.set(42, 27, br[0])

    # Tiny white plastic gardening-club name tag ('園芸部') stuck into right soil corner (x=37..39, y=15..19)
    c.vline(38, 17, 19, wh[3])
    c.fill_rect(37, 15, 39, 17, wh[6])
    c.set(38, 16, bl[3])

    # --- 4. Left Half: Three Bright Yellow Sunflowers & Lush Broad Leaves (x=5..24, y=2..21) ---
    # Sturdy green sunflower stalks rising out of potting soil
    for stx, top_y in ((10, 7), (16, 4), (22, 9)):
        c.vline(stx, top_y, 19, fl[2])
        c.vline(stx - 1, top_y + 2, 19, fl[4])

    # Broad serrated sunflower leaves overlapping soil & draping slightly over front rim!
    leaf_clusters = [
        # Lower foliage bed & draping front leaves
        (6, 17, fl[4]), (7, 17, fl[5]), (8, 18, fl[3]), (8, 21, fl[4]), (9, 22, fl[2]),
        (11, 16, fl[5]), (12, 17, fl[4]), (13, 18, fl[2]), (14, 20, fl[4]), (15, 21, fl[3]),
        (18, 16, fl[4]), (19, 17, fl[5]), (20, 18, fl[3]), (23, 17, fl[4]), (24, 18, fl[2]),
        # Mid-stalk broad leaves
        (6, 12, fl[5]), (7, 12, fl[6]), (7, 13, fl[4]), (8, 13, fl[3]),
        (12, 11, fl[4]), (13, 11, fl[5]), (13, 12, fl[3]),
        (18, 11, fl[5]), (19, 12, fl[4]), (19, 13, fl[2]),
        (23, 13, fl[5]), (24, 14, fl[3]),
    ]
    for lx, ly, col in leaf_clusters:
        c.set(lx, ly, col)

    def draw_sunflower(cx: int, cy: int, big: bool = True) -> None:
        if big:
            # 7x7 radiant golden sunflower head
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    dist2 = dx * dx + dy * dy
                    if 3 <= dist2 <= 10:
                        col = yl[5] if (dx + dy < 0) else (yl[4] if dx + dy <= 1 else or_[4])
                        c.set(cx + dx, cy + dy, col)
            # Dark brown seed disc center (3x3)
            c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, wd[2])
            c.set(cx - 1, cy - 1, wd[4])
            c.set(cx + 1, cy + 1, wd[0])
        else:
            # 5x5 medium sunflower head
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    dist2 = dx * dx + dy * dy
                    if 2 <= dist2 <= 5:
                        col = yl[5] if (dx + dy <= 0) else yl[3]
                        c.set(cx + dx, cy + dy, col)
            c.fill_rect(cx - 1, cy, cx, cy + 1, wd[2])
            c.set(cx, cy, wd[1])

    # Three staggered cheerful sunflowers: tall center-left (16, 5), mid left (9, 8), lower right (22, 10)
    draw_sunflower(16, 5, big=True)
    draw_sunflower(9, 8, big=False)
    draw_sunflower(22, 10, big=False)

    # --- 5. Right Half: Climbing Morning Glory Vines & Trumpet Blossoms on Trellis (x=25..41, y=4..20) ---
    # Twining heart-leaf vines wrapping up the bamboo stakes
    vine_pts = [
        (26, 17, fl[4]), (27, 16, fl[3]), (28, 15, fl[5]), (29, 14, fl[3]), (28, 12, fl[4]),
        (27, 10, fl[5]), (28, 8, fl[3]), (29, 7, fl[5]),
        (31, 18, fl[3]), (32, 17, fl[5]), (33, 15, fl[4]), (34, 13, fl[3]), (32, 11, fl[5]),
        (33, 9, fl[4]), (34, 7, fl[5]), (35, 5, fl[3]),
        (36, 17, fl[4]), (37, 15, fl[3]), (38, 13, fl[5]), (39, 11, fl[3]), (40, 9, fl[4]),
        (30, 19, fl[4]), (34, 20, gr[3]), (31, 21, fl[3]),
    ]
    for vx, vy, col in vine_pts:
        c.set(vx, vy, col)

    def draw_asagao(cx: int, cy: int, ramp: list[RGBA]) -> None:
        # Classic morning glory 3x3 / 4x3 trumpet bloom with crisp white star center!
        c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, ramp[4])
        c.set(cx - 1, cy - 1, ramp[5])
        c.set(cx + 1, cy + 1, ramp[3])
        c.set(cx, cy, wh[6])  # iconic white star throat

    # Four vivid blue & pink morning glory flowers blooming across the trellis
    draw_asagao(28, 9, bl)
    draw_asagao(35, 6, pk)
    draw_asagao(33, 13, bl)
    draw_asagao(39, 10, pk)

    c.save("jp-j08-rooftop-planter-bx")


# ==============================================================================
# 8. jp-j08-rooftop-desk-pile (48x32, 3x2, Class B)
# Disordered corner pile of retired weathered wooden student desks and
# upside-down steel chairs stacked against rooftop concrete.
# ==============================================================================
def gen_rooftop_desk_pile() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    kn = P["kinari"]
    wd = P["wood"]
    st = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Disordered Desk & Chair Pile ---
    c.fill_rect(3, 26, 44, 29, pv[0])
    c.fill_rect(6, 24, 41, 26, pv[1])

    # --- 2. Back Layer: Tilted/Stacked Spare Student Desk Frame in Rear Center (x=17..33, y=7..22) ---
    # Rear desk steel legs & grey under-desk book cubby peeking behind front pile
    c.vline(19, 13, 24, st[1])
    c.vline(31, 13, 24, st[1])
    # 5px 3/4 weathered wood desktop of rear stacked desk (x=17..33, y=7..12)
    _draw_top_plane(
        c,
        17,
        7,
        33,
        12,
        out=wd[0],
        dk=cd[3],
        md=cd[4],
        lt=kn[3],
        hi=kn[4],
        eave=wd[1],
        grain=True,
    )
    # Grey steel book-box apron under rear desktop (y=13..14)
    c.fill_rect(18, 13, 32, 14, ib[3])
    c.hline(18, 32, 14, st[1])

    # --- 3. Left Foreground Stack: Upright Retired Student Desk + Upside-Down Chair on Top! ---
    # (A) Lower Left Upright Student Desk (x=4..21, y=14..28)
    # Rear legs of left desk (depth-offset higher: y=20..26)
    c.vline(6, 20, 26, st[1])
    c.vline(19, 20, 26, st[1])
    c.hline(6, 19, 24, st[1])
    # Grey steel under-desk open book cubby (x=5..20, y=20..22)
    c.fill_rect(5, 20, 20, 22, ib[4])
    c.stroke_rect(5, 20, 20, 22, st[1])
    c.fill_rect(7, 21, 18, 21, ku[1])  # dark hollow book slot
    # Front grey tubular steel legs with rubber feet & slight rust (x=5..6 & x=19..20, y=22..28)
    for lx in (5, 19):
        c.vline(lx, 22, 27, st[1])
        c.vline(lx + 1, 22, 27, st[5])
        c.set(lx + 1, 26, ch[4])       # rooftop rust fleck
        c.hline(lx, lx + 1, 28, ku[1]) # black rubber ferrule
    # Side bag hook on left desk leg (matching j08_b01 student desk!)
    c.set(4, 21, st[4])
    c.set(4, 22, st[2])

    # 6px 3/4 Weathered Scratched Wooden Desktop (x=4..21, y=14..19)
    _draw_top_plane(
        c,
        4,
        14,
        21,
        19,
        out=wd[0],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=kn[4],
        eave=wd[1],
        grain=True,
    )
    # Scratched chalk/graffiti gouge on retired desktop
    c.hline(8, 10, 16, kn[5])
    c.set(15, 15, wd[2])

    # (B) Upside-Down Student Steel-and-Wood Chair Stacked Atop Left Desk! (x=6..18, y=2..16)
    # Inverted wooden seat resting face-down on desktop at y=11..15 (3/4 seat slab + steel under-frame)
    c.fill_rect(7, 12, 17, 15, wd[2])
    c.stroke_rect(7, 12, 17, 15, wd[0])
    c.hline(8, 16, 12, st[3])          # steel under-seat frame bars facing UP!
    c.hline(8, 16, 13, cd[4])
    # Overturned chair backrest hanging down behind/right side (x=8..16, y=15..16 / rear slat y=8..10)
    c.fill_rect(9, 9, 15, 11, cd[3])
    c.stroke_rect(9, 9, 15, 11, wd[1])
    # Four tubular steel chair legs sticking straight UP into the air! (3/4 depth offset: rear legs y=2..10, front legs y=4..12)
    for rcx in (9, 15):
        c.vline(rcx, 2, 10, st[3])
        c.set(rcx, 2, ku[1])           # upturned rubber foot cap!
    for fcx in (7, 16):
        c.vline(fcx, 4, 12, st[1])
        c.vline(fcx + 1, 4, 12, st[6]) # sunlit inverted steel leg!
        c.hline(fcx, fcx + 1, 3, ku[1])

    # --- 4. Right Foreground Stack: Second Retired Desk + Tilted Leaning Chair on Right! ---
    # (A) Right Student Desk (shifted slightly forward/lower: x=22..38, y=16..28)
    c.vline(24, 22, 27, st[1])
    c.vline(36, 22, 27, st[1])
    c.fill_rect(23, 22, 37, 24, ib[3])
    c.stroke_rect(23, 22, 37, 24, st[0])
    c.hline(25, 35, 23, ku[1])         # open book cubby hollow
    for lx in (23, 36):
        c.vline(lx, 24, 27, st[0])
        c.vline(lx + 1, 24, 27, st[4])
        c.set(lx, 26, ch[3])
        c.hline(lx, lx + 1, 28, ku[1])
    # 6px 3/4 Sun-faded wood desktop (x=22..38, y=16..21)
    _draw_top_plane(
        c,
        22,
        16,
        38,
        21,
        out=wd[0],
        dk=cd[2],
        md=cd[3],
        lt=kn[3],
        hi=kn[4],
        eave=wd[1],
        grain=True,
    )
    # Resting askew on right desktop: detached/broken wooden chair backrest board & dusty rag/book (x=25..33, y=13..18)
    c.fill_rect(25, 14, 33, 17, cd[5])
    c.stroke_rect(25, 14, 33, 17, wd[1])
    c.hline(26, 32, 15, kn[4])
    c.set(27, 15, st[4])               # rivet hole
    c.set(31, 15, st[4])

    # (B) Far-Right Leaning Upright/Tilted Student Chair Tucked Beside Pile (x=37..44, y=10..27)
    # Steel backrest uprights & wooden backrest slat (y=10..16)
    c.vline(38, 10, 18, st[4])
    c.vline(43, 11, 19, st[2])
    c.fill_rect(38, 11, 43, 14, cd[4])
    c.stroke_rect(38, 11, 43, 14, wd[1])
    c.hline(39, 42, 12, cd[5])
    # 4px 3/4 wooden chair seat (x=37..44, y=18..21)
    c.fill_rect(37, 18, 44, 21, cd[4])
    c.stroke_rect(37, 18, 44, 21, wd[0])
    c.hline(38, 43, 19, kn[4])
    # Chair legs (y=22..27)
    c.vline(38, 22, 27, st[4])
    c.vline(43, 22, 27, st[2])
    c.vline(40, 22, 25, st[1])
    c.set(38, 27, ku[1])
    c.set(43, 27, ku[1])

    c.save("jp-j08-rooftop-desk-pile")


# ==============================================================================
# 9. jp-j08-rooftop-vending-c (32x48, 2x3, Class A)
# Compact white-and-blue school drink vending machine with glowing display rows
# beside a narrow plastic can recycling bin.
# ==============================================================================
def gen_rooftop_vending_c() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    gl = P["glass"]
    ku = P["kuro"]
    rd = P["red"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    pk = P["pink"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Vending Machine & Recycling Bin ---
    c.fill_rect(2, 43, 30, 45, pv[0])
    # Leveling feet under vending cabinet
    c.fill_rect(3, 43, 5, 44, ku[1])
    c.fill_rect(18, 43, 20, 44, ku[1])

    # --- 2. Compact White-and-Blue School Drink Vending Machine (x=2..21, y=4..43, Class A) ---
    # 8px Class A 3/4 top roof (y=4..11): 6px flat steel roof plane (y=4..9) + 1px front bevel (y=10) + 1px shadow (y=11)
    _draw_top_plane(
        c,
        2,
        4,
        21,
        11,
        out=nv[0],
        dk=cw[2],
        md=cw[4],
        lt=cw[5],
        hi=wh[6],
        eave=bl[1],
    )

    # Front cabinet shell: crisp white upper body (y=12..29) + refreshing school-blue lower skirt (y=30..43)
    c.fill_rect(2, 12, 21, 29, wh[5])
    c.fill_rect(2, 30, 21, 43, bl[3])
    c.stroke_rect(2, 12, 21, 43, nv[0])
    # Sunlit left vertical cabinet highlight & shaded right edge
    c.vline(3, 12, 29, wh[6])
    c.vline(3, 30, 42, bl[4])
    c.vline(20, 12, 29, cw[2])
    c.vline(20, 30, 42, bl[2])
    # Refreshing blue diagonal/wave stripe accent at transition band (y=29..30)
    c.hline(3, 20, 29, bl[5])
    c.hline(3, 14, 30, bl[4])

    # --- 3. Glowing Illuminated Drink Sample Display Window (x=4..19, y=13..26) ---
    c.fill_rect(4, 13, 19, 26, st[1])
    # Warm-cool backlit interior glass chamber (x=5..18, y=14..25)
    c.fill_rect(5, 14, 18, 25, gl[6])
    c.hline(5, 18, 14, wh[6])  # top fluorescent tube glow!

    # Upper display row of miniature drinks (y=15..18) + red/blue price strip (y=19)
    upper_drinks = [
        (6, gr[3], gr[5]),    # green tea bottle
        (8, bl[4], wh[6]),    # sports drink bottle
        (10, rd[3], wh[6]),   # cola can
        (12, or_[4], yl[5]),  # orange juice
        (14, cr[4], wh[6]),   # milk tea
        (16, bl[3], bl[5]),   # mineral water
    ]
    for dx, c_main, c_lbl in upper_drinks:
        c.vline(dx, 15, 18, c_main)
        c.set(dx, 16, c_lbl)
        c.set(dx, 15, wh[6])  # cap/top glint
    # Shelf #1 price & COLD/HOT bar (y=19)
    c.hline(5, 18, 19, st[2])
    for bx in range(6, 17, 2):
        c.set(bx, 19, bl[4])

    # Lower display row of miniature cans (y=21..24) + COLD/HOT button bar (y=25)
    lower_drinks = [
        (6, P["wood"][3], cr[5]),  # canned coffee
        (8, yl[4], wh[6]),         # lemon vitamin C
        (10, pk[3], wh[6]),        # peach/strawberry drink
        (12, gr[4], wh[6]),        # melon soda
        (14, bl[4], gl[6]),        # ramune / cider
        (16, rd[2], cr[5]),        # hot oshiruko / tea
    ]
    for dx, c_main, c_lbl in lower_drinks:
        c.vline(dx, 21, 24, c_main)
        c.set(dx, 22, c_lbl)
        c.set(dx, 21, st[6])  # aluminum can rim
    # Shelf #2 price & blue COLD / red HOT indicator bar (y=25)
    c.hline(5, 14, 25, bl[4])
    c.hline(15, 18, 25, rd[3])

    # Subtle diagonal glass sheen highlight on display window
    c.set(6, 14, wh[6])
    c.set(5, 15, wh[6])

    # --- 4. Push-Button Row, Coin Mechanism & Delivery Chute (y=27..41) ---
    # Glowing selection button bar (x=5..13, y=27..28)
    c.fill_rect(5, 27, 13, 28, st[2])
    for bx in range(6, 13, 2):
        c.set(bx, 27, gl[6])
    # Right-side coin slot, digital red LED price readout & bill acceptor (x=15..19, y=28..35)
    c.fill_rect(15, 28, 19, 35, st[1])
    c.fill_rect(16, 29, 18, 30, ku[0])
    c.set(17, 29, rd[4])      # glowing red LED '130' digits
    c.set(16, 31, st[6])      # chrome coin slot
    c.set(18, 32, yl[4])      # coin return lever
    c.hline(16, 18, 34, ku[0])  # coin return cup

    # White brand emblem / refreshing blue wave graphic on lower-left blue apron (x=5..12, y=31..34)
    c.hline(5, 11, 32, wh[6])
    c.hline(6, 12, 33, gl[5])

    # Recessed dark drink retrieval chute flap at bottom (x=5..17, y=37..41)
    c.fill_rect(5, 37, 17, 41, nv[0])
    c.fill_rect(6, 38, 16, 40, ku[2])
    c.hline(6, 16, 38, st[3])  # top hinge bar of translucent push flap

    # --- 5. Narrow Plastic Can & PET Bottle Recycling Bin on Right (x=22..30, y=22..43) ---
    # Class A 3/4 blue hooded bin lid (x=22..30, y=22..28):
    # 5px top hood surface (y=22..26) + 1px front bevel (y=27) + 1px overhang shadow (y=28)
    _draw_top_plane(
        c,
        22,
        22,
        30,
        28,
        out=nv[0],
        dk=bl[2],
        md=bl[3],
        lt=bl[4],
        hi=bl[5],
        eave=nv[1],
    )
    # Twin dark circular bottle/can drop-in ports on front-sloped hood face (y=25..26)
    c.fill_rect(24, 25, 25, 26, ku[0])
    c.fill_rect(27, 25, 28, 26, ku[0])

    # Narrow grey plastic recycling bin lower body (x=22..30, y=29..43)
    c.fill_rect(22, 29, 30, 43, cw[3])
    c.stroke_rect(22, 29, 30, 43, st[0])
    c.vline(23, 29, 42, cw[5])
    c.vline(29, 29, 42, cw[1])
    # Blue & white recycling symbol sticker on front (x=24..28, y=32..36)
    c.fill_rect(24, 32, 28, 36, wh[6])
    c.fill_rect(25, 33, 27, 35, bl[4])
    c.set(26, 34, wh[6])  # recycling loop dot

    c.save("jp-j08-rooftop-vending-c")


# ==============================================================================
# 10. jp-j08-rooftop-drain-pdl (48x32, 3x2, Class C)
# Walkable ground decal of a concrete rooftop floor iron grate drain surrounded
# by a shallow sky-reflecting rainwater puddle and stray green leaf.
# ==============================================================================
def gen_rooftop_drain_pdl() -> None:
    c = Canvas(48, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    ch = P["cha"]
    fl = P["foliage"]
    gr = P["green"]
    yl = P["yellow"]

    # --- 1. Organic 3/4 Foreshortened Damp Concrete Wet-Halo Rim (Binary Alpha 255!) ---
    # Build puddle field from overlapping 3/4 horizontal lobes so silhouette is natural & smooth, not a single oval
    lobes = [
        (25.0, 16.5, 18.5, 9.2),   # main wide shallow rooftop puddle basin
        (14.0, 15.5, 10.5, 7.5),   # left drain depression lobe
        (35.5, 18.0, 9.5, 6.2),    # right trailing rainwater tongue
        (23.0, 11.0, 11.0, 4.8),   # upper-center wet bulge
        (28.0, 22.0, 10.0, 4.5),   # lower-center lobe
    ]

    def puddle_field(x: int, y: int) -> float:
        # Smooth metaball-like sum of inverse-ellipse weights for organic puddle contour
        val = 0.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 < 2.2:
                val += max(0.0, 1.0 - d2) ** 2
        return val

    # Pass 1: Outer damp darkened concrete wet halo (0.10 <= f < 0.24)
    # and shallow sky-reflecting water film (f >= 0.24)
    for y in range(3, 29):
        for x in range(2, 46):
            f = puddle_field(x, y)
            if f < 0.10:
                continue
            elif f < 0.17:
                # Outer damp concrete edge (low-contrast concrete/pavement transition)
                c.set(x, y, pv[3] if (x + y) % 3 != 0 else cn[2])
            elif f < 0.25:
                # Wet dark concrete shoreline rim right around water meniscus
                c.set(x, y, pv[1] if y < 16 else pv[2])
            else:
                # Shallow rainwater surface reflecting blue sky & drifting white clouds!
                # North/inner rim reflects deeper slate-blue rooftop parapet/sky; center reflects bright sky & clouds
                if f < 0.36:
                    col = tl[3] if y < 15 else tl[4]
                elif f < 0.55:
                    col = gl[4] if (y < 14) else gl[5]
                else:
                    col = gl[5]
                # Soft horizontal sky-cloud reflection bands drifting across puddle surface
                cloud_band1 = (12 <= y <= 14 and 23 <= x <= 35) or (13 == y and 20 <= x <= 37)
                cloud_band2 = (18 <= y <= 19 and 25 <= x <= 38) or (17 == y and 27 <= x <= 34)
                if cloud_band1 and f >= 0.34:
                    col = cw[5] if (13 == y and 25 <= x <= 32) else gl[6]
                elif cloud_band2 and f >= 0.34:
                    col = gl[6]
                c.set(x, y, col)

    # Crisp 1px specular water meniscus glints along sunlit southern/bottom-right puddle edge
    for x in range(8, 43):
        for y in range(6, 27):
            cur = c.get(x, y)
            below = c.get(x, y + 1)
            if cur in (tl[4], gl[4], gl[5]) and below in (pv[1], pv[2]):
                if x % 4 != 0:
                    c.set(x, y, gl[6])

    # --- 2. Recessed Concrete & Cast-Iron Rooftop Floor Drain Grate (x=11..22, y=12..20) ---
    # Surrounded & partially lapped on right edge by the rainwater puddle!
    # Concrete drain collar curb flush with rooftop slab (x=11..22, y=12..20)
    c.fill_rect(11, 12, 22, 20, pv[2])
    c.hline(11, 21, 12, pv[1])
    c.vline(11, 12, 20, pv[1])
    c.hline(12, 22, 20, cn[3])  # sunlit bottom inner concrete bevel

    # Sunken dark drain sump pit (x=12..21, y=13..19)
    c.fill_rect(12, 13, 21, 19, ku[0])
    c.hline(12, 21, 13, st[1])  # 1px 3/4 sunken top inner iron rim wall

    # Cast-iron parallel grate bars running vertically in 3/4 foreshortened frame (x=13, 15, 17, 19, 21)
    for gx in (13, 15, 17, 19):
        c.vline(gx, 14, 18, st[3])
        c.set(gx, 14, st[4])
    # Horizontal cross-rib across middle of iron grate + slight rust patina
    c.hline(12, 21, 16, st[2])
    c.set(14, 16, ch[3])
    c.set(15, 17, ch[4])
    c.set(19, 15, ch[3])
    # Shallow puddle water lapping slightly over the right corner of the iron grate!
    c.set(20, 15, gl[4])
    c.set(21, 15, gl[5])
    c.set(21, 16, tl[4])
    c.set(20, 17, gl[4])
    c.set(22, 15, gl[5])
    c.set(22, 16, gl[5])

    # --- 3. Stray Fallen Green Leaf Floating on Puddle + Tiny Damp Leaf by Curb ---
    # Primary green leaf floating at x=31..35, y=15..17 with delicate water-ripple ring
    c.set(30, 16, wh[6])   # tiny surface-tension water ripple highlight!
    c.set(36, 17, wh[6])
    c.set(33, 18, gl[3])   # leaf shadow in shallow water
    c.set(34, 18, gl[3])
    # Leaf blade pixels
    c.set(31, 16, fl[3])
    c.set(32, 15, fl[5])
    c.set(32, 16, gr[4])
    c.set(33, 15, fl[6])
    c.set(33, 16, fl[4])
    c.set(34, 16, fl[5])
    c.set(34, 17, fl[3])
    c.set(35, 16, yl[4])   # slightly sun-yellowed leaf tip

    # Second tiny wet leaf stuck to damp concrete near lower-left puddle edge (x=8..10, y=20..21)
    c.set(8, 21, fl[2])
    c.set(9, 20, fl[4])
    c.set(9, 21, fl[3])
    c.set(10, 20, fl[5])

    c.save("jp-j08-rooftop-drain-pdl")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-rooftop-fence-wire", 4, 3, "A"),
    ("jp-j08-rooftop-door-lock", 3, 3, "A"),
    ("jp-j08-rooftop-bench-view", 3, 2, "B"),
    ("jp-j08-rooftop-water-tank", 4, 4, "A"),
    ("jp-j08-rooftop-ac-cluster", 3, 2, "B"),
    ("jp-j08-rooftop-antenna-tv", 2, 3, "A"),
    ("jp-j08-rooftop-planter-bx", 3, 2, "B"),
    ("jp-j08-rooftop-desk-pile", 3, 2, "B"),
    ("jp-j08-rooftop-vending-c", 2, 3, "A"),
    ("jp-j08-rooftop-drain-pdl", 3, 2, "C"),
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
        "J08 Japanese School Rooftop (Okujo), Wire Fence, Water Tank & Door - Batch j08_b05 (4x Nearest-Neighbor QA + 1x | fable-city.json)",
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
    gen_rooftop_fence_wire()
    gen_rooftop_door_lock()
    gen_rooftop_bench_view()
    gen_rooftop_water_tank()
    gen_rooftop_ac_cluster()
    gen_rooftop_antenna_tv()
    gen_rooftop_planter_bx()
    gen_rooftop_desk_pile()
    gen_rooftop_vending_c()
    gen_rooftop_drain_pdl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
