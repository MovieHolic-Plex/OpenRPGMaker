#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b09.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b09
Title: 모래폭풍 대피소·감시 초소 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p_cand in (HARNESS_ROOT, HARNESS_ROOT / "src"):
    if p_cand.exists() and str(p_cand) not in sys.path:
        sys.path.insert(0, str(p_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_sandbag(c: Canvas, x0: int, y0: int, w: int = 7, h: int = 4) -> None:
    """Draw a plump 3/4 desert canvas sandbag with top highlight and tie seam."""
    yel = R["yellow"]
    ear = R["earth"]
    soil = R["soil"]
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, soil[1])
    c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, yel[2])
    c.hline(x0 + 1, x0 + w - 3, y0 + 1, yel[4])
    c.px(x0 + 1, y0 + 2, yel[3])
    c.px(x0 + w - 2, y0 + h - 2, ear[1])


# ---------------------------------------------------------------------------
# 1. wl-w03-stm-bus — 64x48px (4x3, Class A)
# 모래 묻힌 벙커 버스 — Half-buried rusted bus shell converted into a sandstorm shelter.
# ---------------------------------------------------------------------------
def make_stm_bus() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    ear = R["earth"]
    soil = R["soil"]
    kur = R["kuro"]

    # Base sandbank shadow
    c.poly([(2, 38), (61, 38), (60, 45), (4, 45)], soil[1])

    # Main half-buried rusted bus hull (x=5..58, y=7..40)
    # 3/4 Cambered Bus Roof (y=7..17)
    c.poly([(7, 7), (55, 7), (58, 16), (4, 16)], ink[0])
    for y in range(8, 16):
        col = yel[4] if y <= 9 else yel[3] if y <= 13 else cha[5]
        c.hline(8 - (y - 8) // 3, 54 + (y - 8) // 3, y, col)
    # Roof transverse stiffening ribs & rust patches
    for rx in (14, 24, 34, 44, 51):
        c.vline(rx, 8, 15, cha[4])
        c.vline(rx + 1, 8, 15, yel[5] if rx < 40 else yel[3])
    c.rect(16, 10, 22, 13, cha[3])
    c.rect(36, 9, 42, 14, aka[3])
    # Bolted steel roof escape hatch (x=25..33, y=9..14)
    c.rect(25, 9, 33, 14, ink[0])
    c.rect(26, 10, 32, 13, stl[4])
    c.hline(26, 32, 10, stl[6])
    # Stove exhaust chimney pipe sticking out of roof on right (x=46..49, y=2..11)
    c.rect(46, 3, 49, 11, ink[0])
    c.vline(47, 4, 10, stl[4])
    c.vline(48, 4, 10, cha[3])
    c.hline(45, 50, 3, ink[0])
    c.hline(46, 49, 2, stl[5])

    # Left angled front windshield/hood nose of bus (x=3..10, y=16..37)
    c.poly([(4, 16), (10, 16), (10, 38), (3, 35)], ink[0])
    c.poly([(5, 17), (9, 17), (9, 37), (4, 34)], cha[4])
    # Armored steel plate over front windshield with lookout slot
    c.rect(5, 18, 9, 24, stl[3])
    c.hline(5, 8, 21, ink[0])
    # Front radiator grille & single cracked headlight above sand
    c.rect(4, 27, 8, 32, kur[2])
    c.px(8, 29, yel[5])

    # Main bus side/front vertical wall (x=10..58, y=16..39)
    c.rect(10, 16, 58, 39, ink[0])
    # Upper faded yellow-ochre window belt (y=17..26)
    c.rect(11, 17, 57, 26, cha[5])
    c.hline(11, 57, 17, yel[4])
    # Lower rusted transit-bus hull belt with black rub-rail (y=27..38)
    c.hline(11, 57, 27, ink[0])
    c.hline(11, 57, 28, kur[3])
    c.rect(11, 29, 57, 38, cha[3])
    c.rect(16, 30, 26, 35, aka[3])
    c.rect(42, 31, 52, 36, cha[2])

    # Armored welded scrap window shutters along bus (4 bays + bunker door!)
    for wx in (13, 22, 41, 50):
        c.rect(wx, 18, wx + 7, 25, ink[0])
        c.rect(wx + 1, 19, wx + 6, 24, stl[3])
        c.hline(wx + 1, wx + 6, 19, stl[5])
        # Narrow horizontal sniper/sandstorm viewing slit with warm interior glow
        c.hline(wx + 2, wx + 5, 21, ink[0])
        if wx in (22, 41):
            c.px(wx + 3, 21, org[5])

    # Fortified central bunker entrance door with scrap awning (x=31..39, y=17..38)
    c.rect(30, 16, 40, 19, ink[0])
    c.hline(31, 39, 17, stl[5])
    c.hline(31, 39, 18, cha[4])
    c.rect(31, 19, 39, 37, ink[0])
    c.rect(32, 20, 38, 36, ibu[3])
    c.vline(32, 20, 36, stl[4])
    c.frame(33, 21, 37, 25, ink[0])
    c.rect(34, 22, 36, 24, org[4])  # warm light inside shelter door window
    c.px(37, 29, cha[6])  # heavy door latch

    # Half-buried rear wheel arch peeking out before sand covers lower rim
    c.ellipse(47, 37, 4.5, 3.5, ink[0])
    c.ellipse(47, 37, 3.2, 2.5, kur[1])

    # Wind-blown desert sandbanks lapping high against left nose, lower hull, and right tail!
    # Left high dune burying front wheel
    c.poly([(1, 39), (5, 32), (14, 34), (25, 38), (29, 43), (2, 43)], soil[2])
    c.poly([(2, 39), (6, 33), (14, 35), (24, 39), (27, 42), (3, 42)], org[4])
    c.line(5, 33, 14, 35, org[5])
    # Right sand drift banking up rear bumper
    c.poly([(38, 41), (48, 36), (57, 33), (62, 39), (61, 44), (39, 44)], soil[2])
    c.poly([(40, 41), (48, 37), (57, 34), (61, 39), (60, 43), (40, 43)], org[4])
    c.line(48, 37, 57, 34, yel[4])
    # Front continuous sand apron with sandbags flanking bunker doorway
    c.rect(4, 41, 59, 44, ear[4])
    c.hline(6, 57, 41, org[4])
    draw_sandbag(c, 23, 38, 7, 4)
    draw_sandbag(c, 39, 38, 7, 4)

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-stm-box — 48x48px (3x3, Class A)
# 모래주머니 감시 초소 — Sandbag-walled sheet-metal lookout box with narrow viewing slit.
# ---------------------------------------------------------------------------
def make_stm_box() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    kur = R["kuro"]
    org = R["orange"]
    yel = R["yellow"]
    soil = R["soil"]

    # Ground contact shadow
    c.rect(4, 42, 43, 45, soil[0])

    # Upper corrugated sheet-metal sentry box (x=9..38, y=13..35)
    c.rect(9, 13, 38, 35, ink[0])
    for x in range(10, 38):
        rib = (x - 10) % 3
        col = stl[4] if rib == 0 else ibu[3] if rib == 1 else ibu[2]
        c.vline(x, 14, 34, col)
    # Rust patches on corrugated walls
    c.rect(12, 22, 16, 27, cha[3])
    c.rect(31, 19, 35, 25, cha[4])

    # Slanted overhanging corrugated metal roof in 3/4 view (x=6..41, y=5..15)
    c.poly([(8, 5), (39, 5), (42, 14), (5, 14)], ink[0])
    for x in range(7, 41):
        rib = x % 3
        col = stl[5] if rib == 0 else ibu[5] if rib == 1 else ibu[3]
        c.vline(x, 6, 13, col)
    c.hline(8, 39, 6, stl[6])
    c.hline(6, 41, 14, cha[3])  # rusted roof drip edge
    # Old rubber tire & sandbag weighing down roof against sandstorms!
    c.ellipse(16, 9.5, 4.5, 2.5, ink[0])
    c.ellipse(16, 9.5, 3.3, 1.7, kur[2])
    c.ellipse(16, 9.5, 1.6, 0.9, stl[4])
    draw_sandbag(c, 27, 8, 8, 4)

    # Armored steel visor hood & narrow horizontal lookout slit (x=13..34, y=16..22)
    c.rect(13, 16, 34, 22, ink[0])
    c.hline(14, 33, 17, stl[5])  # visor top brow
    c.hline(14, 33, 18, cha[4])
    # Dark interior slit with warm lookout lantern & binoculars glint
    c.rect(15, 19, 32, 20, ink[0])
    c.px(21, 19, org[5])
    c.px(22, 19, yel[5])
    c.px(27, 20, R["glass"][5])
    c.hline(14, 33, 21, stl[3])

    # Stacked U-shaped sandbag breastwork wall wrapping lower half of lookout box (y=26..43)
    # Left & right side-depth sandbags (3/4 perspective wings)
    for row, ry in enumerate((26, 30, 34, 38)):
        draw_sandbag(c, 4, ry, 6, 4)
        draw_sandbag(c, 37, ry, 6, 4)

    # Front staggered courses of sandbags (4 courses high!)
    for row, ry in enumerate((28, 32, 36, 40)):
        offset = 3 if row % 2 == 1 else 0
        xs = range(6 + offset, 36, 7)
        for sx in xs:
            draw_sandbag(c, sx, ry, 7, 4)
        if offset > 0:
            draw_sandbag(c, 5, ry, 5, 4)
            draw_sandbag(c, 37, ry, 5, 4)

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-stm-anm — 32x48px (2x3, Class A)
# 풍속계 기상 관측 폴 — Steel mast fitted with spinning cup anemometer and wind vane.
# ---------------------------------------------------------------------------
def make_stm_anm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]
    blu = R["blue"]

    # Concrete block & sandbag anchored tripod base (y=36..45)
    c.rect(5, 42, 26, 45, ink[1])
    c.rect(9, 39, 22, 44, ink[0])
    c.rect(10, 40, 21, 41, con[4])
    c.rect(10, 42, 21, 43, con[2])
    draw_sandbag(c, 5, 40, 7, 4)
    draw_sandbag(c, 19, 40, 7, 4)

    # Diagonal steel tripod strut braces & guy wires
    c.line(14, 29, 7, 40, ink[0])
    c.line(15, 30, 8, 40, stl[4])
    c.line(17, 29, 24, 40, ink[0])
    c.line(16, 30, 23, 40, stl[3])

    # Central galvanized steel weather mast (x=14..17, y=4..40)
    c.rect(14, 4, 17, 40, ink[0])
    c.vline(15, 5, 39, stl[5])
    c.vline(16, 5, 39, stl[3])
    c.px(16, 18, cha[4])
    c.px(16, 33, cha[3])

    # Mid-mast weather data-logger box & small angled blue solar panel (y=21..30)
    c.rect(11, 21, 19, 28, ink[0])
    c.rect(12, 22, 18, 27, ibu[4])
    c.hline(12, 18, 22, stl[6])
    c.px(13, 24, R["green"][4])  # blinking status LED
    c.px(16, 24, red[4])
    # Tiny angled solar trickle panel on right of mast (x=18..25, y=24..29)
    c.poly([(18, 24), (25, 24), (26, 28), (19, 28)], ink[0])
    c.poly([(19, 25), (24, 25), (25, 27), (20, 27)], blu[3])
    c.px(20, 25, blu[5])

    # Upper horizontal instrument cross-arm at y=13..15 (x=5..26)
    c.rect(5, 13, 26, 15, ink[0])
    c.hline(6, 25, 14, stl[5])

    # Left arm: 3-Cup Spinning Anemometer rotor (cx=7, cy=10)
    c.vline(7, 9, 13, ink[0])
    c.hline(3, 11, 9, ink[0])
    # Three hemispherical wind cups (left, right, center-front)
    c.ellipse(3, 9, 2.0, 1.8, ink[0])
    c.ellipse(3, 9, 1.2, 1.0, wht[5])
    c.ellipse(11, 9, 2.0, 1.8, ink[0])
    c.ellipse(11, 9, 1.2, 1.0, stl[4])
    c.ellipse(7, 7, 1.8, 1.6, ink[0])
    c.ellipse(7, 7, 1.1, 0.9, wht[6])

    # Right arm & Mast Peak: Pivoting sheet-metal Arrow Wind Vane (x=18..28, y=5..11)
    c.vline(23, 7, 13, ink[0])
    c.vline(24, 8, 13, stl[4])
    # Horizontal vane shaft
    c.hline(18, 28, 7, ink[0])
    c.hline(19, 27, 8, stl[5])
    # Pointed arrow tip on left (x=18..20) & flared red/rust tail fin on right (x=25..29)
    c.poly([(17, 7), (20, 5), (20, 9)], red[4])
    c.rect(25, 4, 29, 9, ink[0])
    c.rect(26, 5, 28, 8, red[4])
    c.hline(26, 28, 5, red[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-stm-htc — 48x32px (3x2, Class B)
# 방풍 셔터 지하 해치 — Heavy angled steel storm cellar hatch bolted into concrete.
# ---------------------------------------------------------------------------
def make_stm_htc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    ear = R["earth"]

    # Ground shadow & drifted desert sand banking against concrete collar corners
    c.rect(4, 25, 43, 29, ink[1])
    c.poly([(2, 26), (9, 21), (15, 28), (3, 29)], ear[3])
    c.poly([(34, 27), (41, 20), (46, 26), (44, 29)], org[4])

    # Raised 3/4 Concrete Bunker Curb Collar (x=5..42, y=6..27)
    c.poly([(7, 6), (40, 6), (43, 22), (43, 27), (4, 27), (4, 22)], ink[0])
    # Concrete top bevel plane
    c.poly([(8, 7), (39, 7), (42, 21), (5, 21)], con[4])
    c.hline(8, 39, 7, con[5])
    # Concrete front vertical curb face (y=22..26) with heavy anchor bolts
    c.rect(5, 22, 42, 26, con[2])
    c.hline(5, 42, 22, con[3])
    for bx in (8, 16, 31, 39):
        c.px(bx, 24, stl[5])
        c.px(bx, 25, ink[0])

    # Angled Twin Steel Blast-Shutter Hatch Doors (x=8..39, y=8..21)
    c.poly([(10, 8), (37, 8), (39, 21), (8, 21)], ink[0])
    # Left shutter leaf
    c.poly([(11, 9), (23, 9), (23, 20), (9, 20)], ibu[4])
    # Right shutter leaf
    c.poly([(25, 9), (36, 9), (38, 20), (25, 20)], ibu[3])
    # Center overlapping weather-seal seam strip
    c.rect(23, 8, 25, 21, ink[0])
    c.vline(24, 9, 20, stl[5])

    # Ribbed horizontal stiffeners & rust streaks on hatch leaves
    for ry in (11, 14, 17):
        c.hline(11, 22, ry, stl[5])
        c.hline(11, 22, ry + 1, ibu[2])
        c.hline(26, 36, ry, stl[4])
        c.hline(26, 36, ry + 1, ibu[2])
    c.rect(13, 15, 17, 18, cha[3])
    c.rect(31, 12, 35, 16, cha[4])

    # Rear heavy welded barrel hinges along y=7..9
    for hx in (13, 20, 27, 34):
        c.rect(hx, 7, hx + 2, 9, ink[0])
        c.px(hx + 1, 8, cha[5])

    # Central dogging wheel / locking bar & yellow-black hazard stencil across front lip
    c.rect(18, 13, 29, 16, ink[0])
    c.hline(19, 28, 14, red[4])
    c.ellipse(24, 14.5, 2.5, 2.5, ink[0])
    c.ellipse(24, 14.5, 1.6, 1.6, yel[4])
    # Hazard ticks on front edge
    for hx in range(11, 37, 4):
        c.px(hx, 20, yel[4])
        c.px(hx + 1, 20, yel[4])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-stm-flr — 32x32px (2x2, Class C)
# 신호탄 발사 거치대 — Iron tripod launcher rack loaded with orange signal flare tubes.
# ---------------------------------------------------------------------------
def make_stm_flr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    wht = R["white"]
    cha = R["cha"]

    # Ground contact shadow
    c.rect(4, 26, 28, 29, ink[1])

    # Small olive/steel flare reload box sitting beside tripod base (x=19..28, y=21..28)
    c.rect(19, 21, 28, 28, ink[0])
    c.rect(20, 22, 27, 24, R["moss"][3])
    c.hline(20, 27, 22, R["moss"][4])
    c.rect(20, 25, 27, 27, R["moss"][1])
    c.px(23, 25, yel[4])

    # Welded iron tripod base legs (x=4..22, y=17..28)
    # Center pivot post
    c.rect(12, 16, 15, 26, ink[0])
    c.vline(13, 17, 25, stl[4])
    # Splayed front-left, front-right, and back legs
    c.line(12, 19, 4, 28, ink[0])
    c.line(13, 19, 5, 28, stl[4])
    c.line(15, 19, 21, 28, ink[0])
    c.line(14, 19, 20, 28, stl[3])
    c.line(14, 18, 18, 24, kur[3])
    # Foot pads
    c.rect(3, 27, 6, 28, stl[3])
    c.rect(19, 27, 22, 28, stl[3])

    # Angled steel cradle bracket holding 4 bright orange signal flare mortar tubes!
    # Tubes angle from bottom-left (x=7..17, y=19) up-right to muzzles (x=12..24, y=5..9)
    tube_offsets = [0, 4, 8, 12]
    for idx, dx in enumerate(tube_offsets):
        bx, by = 7 + dx, 18 + (idx % 2)
        tx, ty = 11 + dx, 6 + (idx % 2)
        # Outer dark contour of mortar tube
        for off in (-1, 2):
            c.line(bx + off, by, tx + off, ty, ink[0])
        # High-visibility emergency orange-red flare tube body
        c.line(bx, by, tx, ty, red[5])
        c.line(bx + 1, by, tx + 1, ty, red[3])
        # White identification band mid-tube
        mx, my = (bx + tx) // 2, (by + ty) // 2
        c.px(mx, my, wht[5])
        c.px(mx + 1, my, wht[3])
        # Dark open muzzle ring at top-right
        c.rect(tx, ty - 1, tx + 2, ty + 1, ink[0])
        c.px(tx, ty - 1, yel[4])  # loaded flare cap seal!

    # Cross clamping strap & brass lanyard trigger mechanism across middle of rack
    c.line(7, 14, 22, 16, ink[0])
    c.line(7, 15, 22, 17, stl[5])
    c.px(8, 17, cha[6])
    c.px(7, 19, red[4])  # red pull-ring lanyard

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-stm-tet — 48x32px (3x2, Class C)
# 콘크리트 방벽 삼각뿔 — Weathered precast concrete anti-vehicle tetrahedron block.
# ---------------------------------------------------------------------------
def make_stm_tet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    stn = R["stone"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    ear = R["earth"]
    org = R["orange"]

    # Ground shadow & drifted desert sand around dragon's-tooth barrier blocks
    c.poly([(3, 24), (44, 23), (45, 28), (5, 29)], ear[2])
    c.poly([(5, 26), (43, 25), (42, 28), (7, 28)], ink[1])

    def draw_tetra(apex_x: int, apex_y: int, left_x: int, left_y: int, mid_x: int, mid_y: int, right_x: int, right_y: int, stripe: bool) -> None:
        # Outer dark stone contour
        c.poly([(apex_x, apex_y - 1), (right_x + 1, right_y), (mid_x, mid_y + 1), (left_x - 1, left_y)], stn[0])
        # Sunlit top-left triangular concrete facet
        c.poly([(apex_x, apex_y), (mid_x, mid_y), (left_x, left_y)], con[4])
        # Shaded front-right triangular concrete facet
        c.poly([(apex_x, apex_y), (right_x, right_y), (mid_x, mid_y)], con[2])
        # Crisp bright ridge line down front center & top-left edge
        c.line(apex_x, apex_y, left_x, left_y, con[5])
        c.line(apex_x, apex_y, mid_x, mid_y, con[6])
        # Erosion chips & cracks on concrete
        c.px(mid_x - 3, (apex_y + mid_y) // 2 + 2, stn[1])
        c.px(mid_x + 3, (apex_y + mid_y) // 2 + 1, stn[0])
        if stripe:
            # Faded orange-red & white hazard band mid-pyramid
            sy = (apex_y + mid_y) // 2
            c.line(left_x + 4, sy, mid_x, sy + 2, red[4])
            c.line(mid_x, sy + 2, right_x - 4, sy, red[2])
            c.line(left_x + 5, sy - 1, mid_x, sy + 1, yel[5])
        # Rusted iron rebar lifting loop protruding from apex!
        c.frame(apex_x - 1, apex_y - 3, apex_x + 1, apex_y - 1, cha[3])
        c.px(apex_x - 1, apex_y - 3, cha[5])

    # Secondary smaller concrete tetrahedron behind-right (x=25..44, y=7..25)
    draw_tetra(35, 8, 26, 22, 35, 25, 43, 21, stripe=False)

    # Primary large foreground precast concrete tetrahedron (x=5..31, y=5..27)
    draw_tetra(18, 6, 6, 23, 18, 27, 30, 23, stripe=True)

    # Wind-drifted sand lapping at base edges
    c.hline(7, 15, 26, org[4])
    c.hline(10, 17, 27, ear[4])
    c.hline(29, 39, 25, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-stm-sgn — 32x48px (2x3, Class A)
# 황무지 방향 이정표 — Leaning timber post nailed with jagged painted directional arrows.
# ---------------------------------------------------------------------------
def make_stm_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    red = R["red"]
    yel = R["yellow"]
    tel = R["teal"]
    stl = R["steel"]
    stn = R["stone"]
    org = R["orange"]
    ear = R["earth"]

    # Base rock cairn & sand drift bracing the signpost (y=38..45)
    c.rect(6, 42, 25, 45, ink[1])
    c.poly([(7, 44), (10, 39), (22, 39), (25, 44)], ear[3])
    c.hline(10, 20, 40, org[4])
    # Wedged rocks
    c.rect(8, 40, 13, 43, stn[1])
    c.hline(9, 12, 40, stn[4])
    c.rect(18, 41, 23, 44, stn[0])
    c.hline(19, 22, 41, stn[3])

    # Slightly leaning weathered timber post (x=14..18 at bottom -> x=13..17 at top, y=4..42)
    for y in range(4, 43):
        lean = 0 if y > 24 else -1
        px0 = 14 + lean
        c.px(px0, y, dwd[0])
        c.px(px0 + 1, y, ced[4])
        c.px(px0 + 2, y, wod[3])
        c.px(px0 + 3, y, dwd[0])
    c.hline(14, 15, 4, ced[5])

    # Sign 1 (Top, y=7..12): Jagged yellow highway plate pointing RIGHT ->
    c.poly([(7, 7), (24, 7), (28, 9), (24, 12), (7, 12)], dwd[0])
    c.poly([(8, 8), (23, 8), (26, 9), (23, 11), (8, 11)], yel[4])
    c.hline(8, 23, 8, yel[5])
    for gx in (10, 13, 17, 20):
        c.px(gx, 10, ink[0])  # painted letters

    # Sign 2 (Upper-Mid, y=14..19): Faded red scrap metal arrow pointing LEFT <-
    c.poly([(4, 16), (8, 14), (24, 14), (23, 19), (8, 19)], ink[0])
    c.poly([(6, 16), (8, 15), (23, 15), (22, 18), (8, 18)], red[3])
    c.hline(8, 22, 15, red[5])
    for gx in (10, 14, 18):
        c.px(gx, 17, R["white"][5])

    # Sign 3 (Lower-Mid, y=21..26): Bleached wood plank pointing RIGHT ->
    c.poly([(8, 21), (25, 22), (29, 24), (25, 26), (8, 25)], dwd[0])
    c.poly([(9, 22), (24, 23), (27, 24), (24, 25), (9, 24)], flw[4])
    for gx in (11, 15, 19, 22):
        c.px(gx, 23, dwd[1])

    # Sign 4 (Lower, y=28..33): Oxidized teal license-plate arrow pointing LEFT <-
    c.poly([(5, 30), (9, 28), (22, 28), (22, 33), (9, 33)], ink[0])
    c.poly([(7, 30), (9, 29), (21, 29), (21, 32), (9, 32)], tel[3])
    c.hline(9, 21, 29, tel[5])
    for gx in (11, 15, 18):
        c.px(gx, 31, yel[5])

    # Nails on center post & tattered orange wind-ribbon fluttering off right side
    for ny in (9, 16, 23, 30):
        c.px(15, ny, stl[6])
    c.line(17, 34, 23, 36, red[4])
    c.line(17, 35, 25, 37, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-stm-lck — 48x32px (3x2, Class B)
# 비상 보급 철제 보관함 — Padlocked orange weatherproof emergency cache chest.
# ---------------------------------------------------------------------------
def make_stm_lck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    yel = R["yellow"]
    ear = R["earth"]

    # Ground contact shadow & light desert sand drift around skids
    c.rect(4, 26, 43, 29, ink[1])
    c.hline(3, 12, 28, ear[3])
    c.hline(35, 44, 28, ear[4])

    # Steel skid feet under chest
    c.rect(7, 26, 13, 28, ink[0])
    c.hline(8, 12, 27, stl[3])
    c.rect(34, 26, 40, 28, ink[0])
    c.hline(35, 39, 27, stl[3])

    # Side drop-handles on left & right ends
    c.rect(3, 15, 6, 21, ink[0])
    c.vline(4, 16, 20, stl[4])
    c.rect(41, 15, 44, 21, ink[0])
    c.vline(43, 16, 20, stl[3])

    # Main Emergency Cache Chest Body (x=5..42, y=6..26)
    c.rect(5, 6, 42, 26, ink[0])

    # 3/4 Ribbed Weatherproof Lid Top Plane (y=7..15)
    c.rect(6, 7, 41, 15, red[4])
    c.hline(6, 41, 7, red[5])
    c.vline(6, 7, 15, red[5])
    # Raised stamped stiffening ribs on top plane
    for rx in (10, 15, 32, 37):
        c.vline(rx, 8, 14, aka[6])
        c.vline(rx + 1, 8, 14, red[2])
    # White emergency cross / supply emblem painted in center of lid (x=21..26, y=9..13)
    c.rect(20, 8, 27, 14, wht[5])
    c.hline(22, 25, 11, red[3])
    c.vline(23, 9, 13, red[3])
    c.vline(24, 9, 13, red[3])

    # Black rubber weatherproof gasket seam between lid & lower tub (y=16)
    c.hline(5, 42, 16, kur[0])
    c.hline(6, 41, 15, aka[6])

    # Front vertical chest wall (y=17..25)
    c.rect(6, 17, 41, 25, red[3])
    c.hline(6, 41, 17, red[4])
    c.hline(6, 41, 25, red[1])
    # Reinforced dark-steel corner bumpers
    for bx in (6, 39):
        c.rect(bx, 7, bx + 2, 9, stl[3])
        c.rect(bx, 23, bx + 2, 25, stl[2])
    # Twin chrome toggle latches (x=13..15, x=32..34)
    for lx in (13, 32):
        c.rect(lx, 15, lx + 2, 20, ink[0])
        c.vline(lx + 1, 16, 19, stl[5])

    # Heavy brass padlock hanging from central steel hasp (x=22..25, y=16..23)
    c.rect(22, 16, 25, 19, stl[4])
    c.rect(21, 19, 26, 24, ink[0])
    c.rect(22, 20, 25, 23, cha[6])
    c.px(22, 20, yel[5])
    c.px(23, 21, ink[0])  # keyhole

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-stm-wnd — 64x32px (4x2, Class B)
# 천막 방풍 가림막 벽 — Angled scrap-metal and canvas windbreak wall anchored by ropes.
# ---------------------------------------------------------------------------
def make_stm_wnd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    ear = R["earth"]
    strw = R["straw"]

    # Ground shadow & continuous windward sand drift banked along base
    c.rect(5, 25, 58, 28, ink[1])

    # Rear diagonal guy-ropes & rebar ground stakes behind wall (y=8..24)
    for px_post, px_stake in ((12, 6), (27, 23), (42, 46), (53, 59)):
        c.line(px_post, 8, px_stake, 23, yel[2])
        c.rect(px_stake - 1, 22, px_stake + 1, 25, ink[0])
        c.px(px_stake, 22, cha[5])

    # Four angled steel pipe support posts leaning against wind (y=4..27)
    post_xs = [11, 25, 39, 52]
    for px0 in post_xs:
        c.line(px0 + 1, 4, px0 - 1, 26, ink[0])
        c.line(px0 + 2, 4, px0, 26, stl[5])
        c.line(px0 + 3, 4, px0 + 1, 26, ink[0])

    # Panel 1 (Left, x=8..26): Corrugated rusted galvanized iron sheet tilted in 3/4 view
    c.poly([(10, 6), (26, 6), (24, 25), (8, 25)], ink[0])
    for x in range(9, 25):
        rib = x % 3
        col = stl[4] if rib == 0 else ibu[3] if rib == 1 else cha[3]
        c.line(x + 1, 7, x, 24, col)
    c.hline(10, 25, 7, stl[6])  # top 3/4 sheet edge

    # Panel 2 (Center, x=24..43): Sun-bleached patchwork nomad canvas tarp stretched taut!
    c.poly([(25, 7), (43, 6), (41, 25), (23, 25)], ink[0])
    c.poly([(26, 8), (42, 7), (40, 24), (24, 24)], yel[4])
    # Diagonal canvas fold creases & stitched rust-orange patch
    c.line(26, 8, 42, 7, yel[5])
    c.line(27, 13, 39, 17, yel[2])
    c.line(25, 19, 38, 22, yel[3])
    c.rect(32, 10, 38, 15, org[3])
    c.frame(32, 10, 38, 15, yel[2])

    # Panel 3 (Right, x=40..56): Rusted red-brown scrap truck hood / corrugated steel panel
    c.poly([(41, 7), (56, 8), (54, 25), (39, 25)], ink[0])
    c.poly([(42, 8), (55, 9), (53, 24), (40, 24)], cha[3])
    c.line(42, 8, 55, 9, cha[6])
    for ry in (12, 16, 20):
        c.hline(41, 53, ry, aka[4])
        c.hline(41, 53, ry + 1, cha[2])
    # Steel patch plate bolted over panel 3
    c.rect(45, 13, 51, 18, strw[3])
    c.px(46, 14, stl[6])
    c.px(50, 17, stl[5])

    # Front taut guy-ropes anchored to foreground rebar pegs (y=9..29)
    for px_post, px_peg in ((12, 4), (26, 21), (40, 37), (53, 58)):
        c.line(px_post, 9, px_peg, 28, ink[1])
        c.line(px_post, 8, px_peg, 27, yel[3])
        c.rect(px_peg - 1, 26, px_peg + 1, 29, ink[0])
        c.px(px_peg, 26, R["red"][4])  # red safety cloth tied to peg

    # Wind-drifted desert sandbank piled along front base (x=7..56, y=23..28)
    c.poly([(7, 27), (15, 23), (30, 24), (45, 23), (56, 27), (54, 28), (9, 28)], ear[3])
    c.hline(13, 28, 24, org[4])
    c.hline(36, 50, 24, yel[3])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-stm-snd — 48x32px (3x2, Class D decal)
# 바람에 날린 모래 언덕 — Flat wind-rippled desert sand drift decal.
# ---------------------------------------------------------------------------
def make_stm_snd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    org = R["orange"]
    yel = R["yellow"]

    # Flat organic wind-rippled desert sand drift decal (smooth low-contrast desert ground tones, zero harsh outline)
    cx, cy = 24.0, 16.0
    for y in range(4, 28):
        for x in range(3, 45):
            # Asymmetric wind-swept dune footprint tapering right
            dx = (x - cx) / 20.5
            dy = (y - cy + 1.5 * math.sin(x / 7.5)) / 10.8
            dist = dx * dx + dy * dy + 0.08 * math.cos((x + y) / 4.0)
            if dist <= 1.0:
                # Diagonal wind-ripple wave crests (4px wavelength, Beodeul-clean clusters)
                phase = (x * 0.45 + y * 1.15) % 4.0
                if dist > 0.84:
                    col = ear[3]
                elif phase < 1.0:
                    col = yel[3]  # sunlit ripple crest
                elif phase < 2.2:
                    col = org[3]  # warm mid-sand slope
                elif phase < 3.2:
                    col = ear[4]
                else:
                    col = ear[2]  # subtle windward ripple trough
                c.px(x, y, col)

    # Subtle wind-blown trailing sand wisps on leeward right edge & small pebbles
    for wx, wy in ((43, 14), (44, 15), (45, 15), (42, 19), (43, 19), (4, 17), (5, 18)):
        c.px(wx, wy, ear[3])
    for px_g, py_g in ((14, 21), (29, 11), (34, 22)):
        c.px(px_g, py_g, ear[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-stm-bus", 4, 3, "Class A", make_stm_bus),
    ("wl-w03-stm-box", 3, 3, "Class A", make_stm_box),
    ("wl-w03-stm-anm", 2, 3, "Class A", make_stm_anm),
    ("wl-w03-stm-htc", 3, 2, "Class B", make_stm_htc),
    ("wl-w03-stm-flr", 2, 2, "Class C", make_stm_flr),
    ("wl-w03-stm-tet", 3, 2, "Class C", make_stm_tet),
    ("wl-w03-stm-sgn", 2, 3, "Class A", make_stm_sgn),
    ("wl-w03-stm-lck", 3, 2, "Class B", make_stm_lck),
    ("wl-w03-stm-wnd", 4, 2, "Class B", make_stm_wnd),
    ("wl-w03-stm-snd", 3, 2, "Class D (decal)", make_stm_snd),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b09 Sandstorm Shelter & Watchpost (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
