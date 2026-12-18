#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c01_b04
(다이닝 테이블·식탁 의자 10종)
Strict 3/4 orthographic view, Form-Class A/C physical depth, locked to fable-city.json.
"""

from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def outline_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared micro-helpers for appetizing tableware & wood grain
# ---------------------------------------------------------------------------
def draw_oak_plank_top(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm oak horizontal 3/4 rectangular tabletop with plank seams & top-left warmth."""
    w_out = P["wood"][1]
    w_dark = P["wood"][2]
    c_mid = P["cedar"][4]
    c_lit = P["cedar"][5]
    c_hi = P["cedar"][6]
    c_grain = P["cedar"][3]

    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, c_mid)
    for y in range(y0 + 1, y0 + max(2, (y1 - y0) // 2)):
        span = x0 + 1 + int((x1 - x0 - 2) * 0.72) - (y - y0) * 2
        if span >= x0 + 1:
            cv.hline(x0 + 1, min(x1 - 1, span), y, c_lit)
    cv.hline(x0 + 2, x0 + max(3, (x1 - x0) // 3), y0 + 1, c_hi)

    rows = list(range(y0 + 3, y1 - 1, 3))
    for idx, gy in enumerate(rows):
        for gx in range(x0 + 2, x1 - 1):
            if (gx + idx * 5) % 7 in (0, 1, 2):
                cv.set(gx, gy, c_grain)
            elif (gx + idx * 3) % 11 == 0:
                cv.set(gx, gy, c_lit)

    cv.hline(x0 + 1, x1 - 1, y0, w_out)
    cv.vline(x0, y0 + 1, y1, w_out)
    cv.vline(x1, y0 + 1, y1, w_dark)
    cv.hline(x0 + 1, x1 - 1, y1, c_hi)


def draw_small_plate(cv: Canvas, cx: int, cy: int, food_c=None, garnish_c=None) -> None:
    """5x3 crisp 3/4 oval ceramic plate."""
    cv.hline(cx - 1, cx + 2, cy + 2, P["cedar"][3])
    cv.hline(cx - 2, cx + 2, cy, P["white"][5])
    cv.hline(cx - 1, cx + 1, cy - 1, P["white"][6])
    cv.hline(cx - 1, cx + 1, cy + 1, P["white"][4])
    cv.set(cx - 2, cy, P["white"][6])
    cv.set(cx + 2, cy, P["white"][3])
    cv.set(cx, cy, P["white"][3])
    if food_c is not None:
        cv.set(cx, cy, food_c)
        cv.set(cx - 1, cy, food_c)
    if garnish_c is not None:
        cv.set(cx + 1, cy, garnish_c)


# ---------------------------------------------------------------------------
# 1. mo2k-c01-dining-tbl-6p (4x2 = 64x32, Form Class A)
# Generous 6-seat warm oak dining table with deep tabletop, woven table runner,
# fruit bowl, and solid square legs
# ---------------------------------------------------------------------------
def gen_dining_tbl_6p() -> None:
    cv = Canvas(4, 2)  # 64x32
    x0, x1 = 2, 61
    top_y0, top_y1 = 5, 16  # 12px deep parallel tabletop

    # Grounded cast shadow under table & legs
    cv.hline(5, 11, 29, P["pavement"][1])
    cv.hline(54, 60, 29, P["pavement"][1])
    cv.rect(4, 29, 9, 30, P["pavement"][0])
    cv.rect(56, 29, 61, 30, P["pavement"][0])
    cv.rect(9, 25, 13, 26, P["pavement"][0])
    cv.rect(52, 25, 56, 26, P["pavement"][0])
    cv.hline(10, 55, 27, P["pavement"][1])

    # Recessed back legs (darker, ending higher at y=25)
    for lx in (9, 52):
        cv.rect(lx, 20, lx + 2, 25, P["wood"][2])
        cv.vline(lx, 20, 25, P["wood"][3])
        cv.vline(lx + 2, 20, 25, P["wood"][0])
        cv.hline(lx, lx + 2, 25, P["wood"][0])

    # Under-table horizontal stretcher rail hint
    cv.hline(12, 51, 21, P["wood"][1])

    # Solid square front legs (x=4..7 and x=56..59, y=20..29)
    for lx in (4, 56):
        cv.vline(lx, 20, 29, P["wood"][1])
        cv.vline(lx + 1, 20, 28, P["cedar"][5])
        cv.vline(lx + 2, 20, 28, P["cedar"][4])
        cv.vline(lx + 3, 20, 29, P["wood"][1])
        cv.hline(lx, lx + 3, 29, P["wood"][0])
        cv.set(lx + 1, 20, P["wood"][2])
        cv.set(lx + 2, 20, P["wood"][2])

    # Tabletop (12px horizontal plane)
    draw_oak_plank_top(cv, x0, top_y0, x1, top_y1)

    # Front apron / table thickness (y=17..19) + 1px eave shadow (y=20)
    cv.vline(x0, 17, 19, P["wood"][1])
    cv.vline(x1, 17, 19, P["wood"][1])
    cv.hline(x0 + 1, x1 - 1, 17, P["cedar"][4])
    cv.hline(x0 + 1, x1 - 1, 18, P["cedar"][3])
    cv.hline(x0 + 1, x1 - 1, 19, P["wood"][1])
    cv.hline(4, 7, 20, P["wood"][0])
    cv.hline(56, 59, 20, P["wood"][0])

    # Woven cream/kinari table runner across center of tabletop (x=8..55, y=9..13)
    cv.rect(8, 9, 55, 13, P["cream"][5])
    cv.hline(8, 55, 9, P["cream"][6])
    cv.hline(8, 55, 13, P["cream"][3])
    cv.hline(8, 55, 14, P["cedar"][3])
    for rx in range(9, 55):
        if rx % 2 == 0:
            cv.set(rx, 11, P["red"][3] if rx % 4 == 0 else P["navy"][3])
        else:
            cv.set(rx, 10, P["cream"][4])
            cv.set(rx, 12, P["cream"][4])
    for fy in (9, 11, 13):
        cv.set(6, fy, P["cream"][5])
        cv.set(7, fy, P["cream"][4])
        cv.set(56, fy, P["cream"][4])
        cv.set(57, fy, P["cream"][3])

    # Subtle coaster & teacup settings on left and right wings
    for sx in (14, 49):
        cv.hline(sx - 2, sx + 1, 7, P["kinari"][4])
        cv.set(sx - 1, 6, P["white"][6])
        cv.set(sx, 6, P["white"][4])
        cv.hline(sx - 2, sx + 1, 15, P["kinari"][4])
        cv.set(sx - 1, 14, P["white"][6])
        cv.set(sx, 14, P["white"][4])

    # Centerpiece rounded ceramic fruit bowl (x=26..37, y=5..13)
    cv.hline(28, 37, 13, P["cream"][2])
    cv.hline(29, 36, 14, P["cedar"][2])
    # Smooth curved ceramic bowl body
    cv.hline(27, 36, 10, P["white"][5])
    cv.hline(27, 36, 11, P["white"][4])
    cv.hline(28, 35, 12, P["white"][3])
    cv.set(27, 10, P["white"][6])
    cv.set(26, 9, P["stone"][3])
    cv.set(37, 9, P["stone"][3])
    cv.set(27, 11, P["stone"][3])
    cv.set(36, 11, P["stone"][2])
    cv.hline(28, 35, 13, P["stone"][2])
    cv.hline(27, 36, 9, P["white"][6])

    # Colorful heaped fruits inside bowl
    # Red apple (left)
    cv.rect(28, 7, 30, 9, P["red"][3])
    cv.set(28, 7, P["red"][5])
    cv.set(29, 6, P["foliage"][4])
    cv.set(30, 9, P["red"][2])
    # Golden banana arc (top-center)
    cv.hline(30, 33, 6, P["yellow"][4])
    cv.set(31, 5, P["yellow"][5])
    cv.set(32, 5, P["yellow"][5])
    cv.set(34, 7, P["yellow"][3])
    # Bright orange (center-right)
    cv.rect(32, 7, 34, 9, P["orange"][4])
    cv.set(32, 7, P["orange"][5])
    cv.set(34, 9, P["orange"][2])
    # Green grape cluster (right)
    cv.set(35, 6, P["foliage"][6])
    cv.set(34, 7, P["foliage"][5])
    cv.set(35, 7, P["foliage"][4])
    cv.set(36, 8, P["foliage"][4])
    cv.set(35, 8, P["foliage"][5])
    cv.set(35, 9, P["foliage"][3])

    cv.save("mo2k-c01-dining-tbl-6p")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-dining-tbl-4p (3x2 = 48x32, Form Class A)
# Clean 4-seat white ceramic-top dining table with oak trestle legs,
# place mats, and ceramic pitcher
# ---------------------------------------------------------------------------
def gen_dining_tbl_4p() -> None:
    cv = Canvas(3, 2)  # 48x32
    x0, x1 = 2, 45
    top_y0, top_y1 = 5, 15  # 11px deep ceramic tabletop

    # Grounded floor shadows
    cv.rect(5, 29, 10, 30, P["pavement"][0])
    cv.rect(39, 29, 44, 30, P["pavement"][0])
    cv.rect(9, 25, 13, 26, P["pavement"][0])
    cv.rect(36, 25, 40, 26, P["pavement"][0])
    cv.hline(10, 39, 28, P["pavement"][1])

    # Recessed back oak trestle legs (y=19..25)
    for lx in (9, 36):
        cv.rect(lx, 19, lx + 2, 25, P["wood"][2])
        cv.vline(lx, 19, 25, P["wood"][3])
        cv.vline(lx + 2, 19, 25, P["wood"][0])
        cv.hline(lx, lx + 2, 25, P["wood"][0])

    # Oak trestle crossbar connecting left & right leg assemblies (y=23..24)
    cv.hline(8, 39, 23, P["cedar"][4])
    cv.hline(8, 39, 24, P["wood"][2])

    # Front oak trestle legs (x=5..8 and x=39..42, y=19..29)
    for lx in (5, 39):
        cv.vline(lx, 19, 29, P["wood"][1])
        cv.vline(lx + 1, 19, 28, P["cedar"][5])
        cv.vline(lx + 2, 19, 28, P["cedar"][4])
        cv.vline(lx + 3, 19, 29, P["wood"][1])
        cv.hline(lx, lx + 3, 29, P["wood"][0])

    # White ceramic slab tabletop (y=5..15)
    cv.rect(x0 + 1, top_y0 + 1, x1 - 1, top_y1 - 1, P["white"][5])
    for y in range(top_y0 + 1, top_y0 + 5):
        cv.hline(x0 + 1, x1 - 4 - (y - top_y0) * 3, y, P["white"][6])
    for vx, vy in ((12, 8), (13, 8), (28, 7), (35, 12), (36, 12), (18, 13)):
        cv.set(vx, vy, P["coolwhite"][4])

    cv.hline(x0 + 1, x1 - 1, top_y0, P["coolwhite"][1])
    cv.vline(x0, top_y0 + 1, top_y1, P["coolwhite"][1])
    cv.vline(x1, top_y0 + 1, top_y1, P["coolwhite"][1])
    cv.hline(x0 + 1, x1 - 1, top_y1, P["white"][6])

    # 1px white ceramic front thickness (y=16) + 2px warm oak under-frame (y=17..18) + eave (y=19)
    cv.vline(x0, 16, 18, P["wood"][1])
    cv.vline(x1, 16, 18, P["wood"][1])
    cv.hline(x0 + 1, x1 - 1, 16, P["coolwhite"][3])
    cv.set(x0, 16, P["coolwhite"][1])
    cv.set(x1, 16, P["coolwhite"][1])
    cv.hline(x0 + 1, x1 - 1, 17, P["cedar"][4])
    cv.hline(x0 + 1, x1 - 1, 18, P["wood"][2])
    cv.hline(5, 8, 19, P["wood"][0])
    cv.hline(39, 42, 19, P["wood"][0])

    # 4 woven place mats (2 back, 2 front) with neat plates
    mats = [
        (6, 6, 15, 9),    # back-left
        (32, 6, 41, 9),   # back-right
        (6, 11, 15, 14),  # front-left
        (32, 11, 41, 14), # front-right
    ]
    for mx0, my0, mx1, my1 in mats:
        cv.rect(mx0, my0, mx1, my1, P["straw"][4])
        cv.hline(mx0, mx1, my0, P["straw"][5])
        cv.hline(mx0, mx1, my1, P["straw"][2])
        for tx in range(mx0 + 1, mx1, 2):
            cv.set(tx, my0 + 1, P["straw"][3])
        px_c = (mx0 + mx1) // 2
        py_c = my0 + 1
        cv.hline(px_c - 2, px_c + 1, py_c, P["white"][6])
        cv.hline(px_c - 2, px_c + 1, py_c + 1, P["coolwhite"][4])
        cv.set(px_c - 1, py_c, P["teal"][4])
        cv.vline(mx1 - 1, my0 + 1, my1 - 1, P["steel"][4])

    # Graceful tapered ceramic water pitcher (x=20..25, y=4..12) + glass tumbler
    cv.hline(21, 29, 12, P["coolwhite"][3])  # soft tabletop shadow
    # Plump lower ceramic belly (x=20..24, y=7..10)
    cv.rect(21, 6, 23, 11, P["teal"][4])
    cv.vline(20, 7, 10, P["teal"][5])
    cv.vline(21, 6, 10, P["teal"][5])
    cv.vline(24, 7, 10, P["teal"][2])
    cv.hline(21, 23, 11, P["teal"][1])
    # Narrow cream-glazed neck & pouring spout (y=4..5)
    cv.hline(20, 23, 4, P["white"][6])
    cv.set(22, 4, P["teal"][1])   # dark pitcher mouth
    cv.hline(21, 23, 5, P["cream"][5])
    cv.set(20, 5, P["cream"][4])  # delicate left spout lip
    # Delicate curved ceramic handle on right (x=24..25, y=5..9)
    cv.set(24, 5, P["teal"][2])
    cv.vline(25, 6, 8, P["teal"][2])
    cv.set(24, 9, P["teal"][2])
    # Glass water tumbler next to pitcher
    cv.rect(27, 9, 28, 11, P["glass"][5])
    cv.set(27, 9, P["white"][6])
    cv.hline(27, 28, 11, P["glass"][3])

    cv.save("mo2k-c01-dining-tbl-4p")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-dining-tbl-round (2x2 = 32x32, Form Class A)
# Round 4-seat walnut pedestal dining table with small flower vase at center
# ---------------------------------------------------------------------------
def gen_dining_tbl_round() -> None:
    cv = Canvas(2, 2)  # 32x32
    cx = 15.5

    # Grounded elliptical shadow under round pedestal base
    cv.ellipse_fill(16.5, 27.5, 8.2, 2.6, P["pavement"][0])

    # Walnut elliptical pedestal foot (y=24..28)
    cv.ellipse_fill(cx, 26.8, 7.5, 2.3, P["darkwood"][1])
    cv.ellipse_fill(cx, 25.8, 7.2, 2.1, P["wood"][2])
    cv.ellipse_fill(cx - 0.5, 25.4, 5.8, 1.5, P["wood"][4])
    cv.hline(11, 18, 25, P["wood"][5])

    # Turned cylindrical walnut pedestal column (x=13..18, y=18..25)
    for y in range(18, 26):
        cv.set(13, y, P["darkwood"][1])
        cv.set(14, y, P["wood"][4])
        cv.set(15, y, P["wood"][3])
        cv.set(16, y, P["wood"][2])
        cv.set(17, y, P["darkwood"][2])
        cv.set(18, y, P["darkwood"][0])
    cv.hline(12, 19, 22, P["darkwood"][1])
    cv.hline(13, 17, 22, P["wood"][4])
    cv.hline(13, 18, 19, P["darkwood"][0])

    # Clean analytical 3/4 walnut round tabletop (rx=13.4, ry=5.8 centered at cy=10.8)
    # Draw front thickness slab first (shifted down by +2.2px)
    for y in range(4, 20):
        for x in range(1, 31):
            dx = (x - cx) / 13.4
            dy_low = (y - 13.0) / 5.8
            if dx * dx + dy_low * dy_low <= 1.0:
                cv.set(x, y, P["darkwood"][0])
            dy_mid = (y - 12.1) / 5.8
            if dx * dx + dy_mid * dy_mid <= 1.0:
                cv.set(x, y, P["wood"][2] if x < 22 else P["darkwood"][2])

    # Now paint top ellipse cleanly on top
    for y in range(4, 18):
        for x in range(1, 31):
            dx = (x - cx) / 13.4
            dy = (y - 10.8) / 5.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.84:
                    # Smooth outer border: dark on top/sides, warm chamfer highlight on front lip
                    if y >= 13:
                        cv.set(x, y, P["wood"][5] if x <= 23 else P["wood"][4])
                    else:
                        cv.set(x, y, P["darkwood"][1])
                else:
                    # Inner walnut top surface with warm top-left sheen
                    light_d = ((x - (cx - 2.5)) / 9.5) ** 2 + ((y - 9.4) / 3.8) ** 2
                    if light_d <= 0.42:
                        c = P["wood"][5]
                    elif light_d <= 1.05:
                        c = P["wood"][4]
                    else:
                        c = P["wood"][3]
                    if y in (9, 11, 13) and (x + y * 3) % 7 in (0, 1):
                        c = P["wood"][2] if c == P["wood"][3] else P["wood"][3]
                    cv.set(x, y, c)

    # Two cafe cups/coasters on left and right
    cv.hline(7, 9, 11, P["wood"][1])
    cv.hline(7, 9, 10, P["cream"][5])
    cv.set(7, 9, P["white"][6])
    cv.set(8, 9, P["darkwood"][2])
    cv.set(9, 9, P["white"][4])

    cv.hline(22, 24, 12, P["wood"][1])
    cv.hline(22, 24, 11, P["cream"][5])
    cv.set(22, 10, P["white"][6])
    cv.set(23, 10, P["darkwood"][2])
    cv.set(24, 10, P["white"][4])

    # Small round center doily & flower vase (x=13..18, y=2..12)
    cv.hline(13, 18, 12, P["cream"][4])
    cv.hline(14, 17, 11, P["cream"][5])
    cv.hline(15, 19, 12, P["wood"][2])

    cv.rect(14, 8, 17, 11, P["white"][5])
    cv.vline(14, 8, 11, P["white"][6])
    cv.vline(17, 8, 11, P["stone"][3])
    cv.hline(15, 16, 7, P["white"][6])
    cv.hline(14, 17, 11, P["stone"][2])

    # Fresh green leaves & bright blossoms (y=2..6)
    cv.set(15, 6, P["foliage"][3])
    cv.set(16, 6, P["foliage"][4])
    cv.set(13, 6, P["foliage"][5])
    cv.set(14, 5, P["foliage"][5])
    cv.set(17, 5, P["foliage"][4])
    cv.set(18, 6, P["foliage"][3])
    cv.set(14, 3, P["pink"][5])
    cv.set(13, 4, P["pink"][4])
    cv.set(14, 4, P["pink"][3])
    cv.set(16, 2, P["yellow"][5])
    cv.set(15, 3, P["yellow"][4])
    cv.set(16, 3, P["orange"][4])
    cv.set(17, 4, P["pink"][4])
    cv.set(16, 4, P["foliage"][5])

    cv.save("mo2k-c01-dining-tbl-round")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-dining-chair-oak (1x2 = 16x32, Form Class C)
# Scandinavian curved-back oak dining chair with padded cream seat cushion
# and clean 3/4 legs
# ---------------------------------------------------------------------------
def gen_dining_chair_oak() -> None:
    cv = Canvas(1, 2)  # 16x32

    # Grounded shadows for depth-staggered 4 legs
    cv.hline(4, 6, 26, P["pavement"][0])
    cv.hline(10, 12, 26, P["pavement"][0])
    cv.hline(2, 5, 29, P["pavement"][0])
    cv.hline(12, 14, 29, P["pavement"][0])
    cv.hline(5, 11, 28, P["pavement"][1])

    # Recessed back legs (x=4..5 and x=10..11, y=21..25, darker shaded)
    for lx in (4, 10):
        cv.vline(lx, 21, 25, P["wood"][2])
        cv.vline(lx + 1, 21, 25, P["wood"][0])
    cv.hline(5, 10, 23, P["wood"][1])

    # Front oak legs (x=2..3 and x=12..13, y=21..28, bright warm oak)
    for lx in (2, 12):
        cv.vline(lx, 21, 28, P["cedar"][5])
        cv.vline(lx + 1, 21, 28, P["wood"][1])
        cv.hline(lx, lx + 1, 28, P["wood"][0])
        cv.set(lx, 21, P["wood"][2])

    # Curved Scandinavian backrest (y=7..15)
    cv.vline(2, 9, 16, P["wood"][1])
    cv.vline(3, 9, 15, P["cedar"][5])
    cv.vline(12, 9, 15, P["cedar"][4])
    cv.vline(13, 9, 16, P["wood"][1])

    cv.hline(4, 11, 7, P["wood"][1])
    cv.hline(4, 11, 8, P["cedar"][6])
    cv.hline(3, 12, 9, P["cedar"][4])
    cv.hline(4, 11, 10, P["wood"][2])
    cv.set(3, 8, P["wood"][1])
    cv.set(12, 8, P["wood"][1])

    for sx in (6, 9):
        cv.vline(sx, 11, 15, P["cedar"][4])
        cv.set(sx, 11, P["wood"][2])

    # Padded cream seat cushion (5px horizontal 3/4 plane y=15..19 + oak seat rail y=20)
    cv.vline(2, 16, 20, P["wood"][1])
    cv.vline(13, 16, 20, P["wood"][1])
    cv.hline(3, 12, 15, P["cream"][3])
    cv.hline(3, 11, 16, P["cream"][6])
    cv.set(12, 16, P["cream"][4])
    cv.hline(3, 11, 17, P["cream"][6])
    cv.set(12, 17, P["cream"][4])
    cv.hline(3, 12, 18, P["cream"][5])
    cv.hline(3, 12, 19, P["cream"][3])
    cv.hline(3, 12, 20, P["cedar"][4])
    cv.hline(2, 13, 21, P["wood"][1])

    cv.save("mo2k-c01-dining-chair-oak")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-dining-chair-uphol (1x2 = 16x32, Form Class C)
# Modern sage-green upholstered dining chair with slim black steel legs
# ---------------------------------------------------------------------------
def gen_dining_chair_uphol() -> None:
    cv = Canvas(1, 2)  # 16x32

    # Grounded shadow pads
    cv.hline(4, 6, 26, P["pavement"][0])
    cv.hline(10, 12, 26, P["pavement"][0])
    cv.hline(2, 4, 29, P["pavement"][0])
    cv.hline(12, 14, 29, P["pavement"][0])
    cv.hline(5, 11, 28, P["pavement"][1])

    # Slim matte-black steel legs
    for lx in (4, 10):
        cv.vline(lx, 21, 25, P["kuro"][2])
        cv.vline(lx + 1, 21, 25, P["kuro"][0])
    cv.hline(4, 11, 22, P["kuro"][1])

    cv.vline(2, 21, 28, P["steel"][3])
    cv.vline(3, 21, 28, P["kuro"][0])
    cv.vline(12, 21, 28, P["steel"][2])
    cv.vline(13, 21, 28, P["kuro"][0])
    cv.set(2, 28, P["yellow"][3])
    cv.set(12, 28, P["yellow"][3])

    # Sage-green upholstered curved backrest (y=7..15)
    cv.hline(5, 10, 7, P["midori"][1])
    cv.hline(4, 11, 8, P["midori"][6])
    cv.set(3, 8, P["midori"][1])
    cv.set(12, 8, P["midori"][1])
    for y in range(9, 15):
        cv.set(3, y, P["midori"][1])
        cv.hline(4, 11, y, P["midori"][4])
        cv.set(4, y, P["midori"][5])
        cv.set(11, y, P["midori"][3])
        cv.set(12, y, P["midori"][1])
    for tx in (6, 9):
        cv.vline(tx, 9, 14, P["midori"][3])
    cv.hline(3, 12, 15, P["midori"][2])

    # Plush rounded 5px horizontal 3/4 seat cushion (y=16..20)
    for y in range(16, 20):
        cv.set(2, y, P["midori"][1])
        cv.set(13, y, P["midori"][1])
    cv.hline(3, 12, 16, P["midori"][5])
    cv.hline(3, 10, 17, P["midori"][6])
    cv.hline(11, 12, 17, P["midori"][4])
    cv.hline(3, 11, 18, P["midori"][5])
    cv.set(12, 18, P["midori"][4])
    cv.hline(3, 12, 19, P["midori"][3])
    cv.hline(3, 12, 20, P["midori"][2])
    cv.hline(3, 12, 21, P["kuro"][1])

    cv.save("mo2k-c01-dining-chair-uphol")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-dining-bench (3x1 = 48x16, Form Class A)
# Long solid-oak dining bench with 5px top plank, chamfered edge,
# and splayed wooden legs
# ---------------------------------------------------------------------------
def gen_dining_bench() -> None:
    cv = Canvas(3, 1)  # 48x16
    x0, x1 = 3, 44

    # Grounded shadows
    cv.rect(4, 14, 9, 15, P["pavement"][0])
    cv.rect(39, 14, 44, 15, P["pavement"][0])
    cv.hline(8, 12, 12, P["pavement"][0])
    cv.hline(36, 40, 12, P["pavement"][0])
    cv.hline(9, 39, 14, P["pavement"][1])

    # Depth-staggered recessed back legs (y=9..12)
    for lx in (9, 37):
        cv.rect(lx, 9, lx + 1, 12, P["wood"][1])
        cv.vline(lx, 9, 12, P["wood"][2])

    # Under-bench wooden stretcher bar
    cv.hline(7, 40, 11, P["wood"][2])

    # Splayed front wooden legs
    for dy, y in enumerate(range(9, 15)):
        sx = 6 - (1 if dy >= 3 else 0)
        cv.set(sx, y, P["wood"][1])
        cv.set(sx + 1, y, P["cedar"][5])
        cv.set(sx + 2, y, P["cedar"][3])
        cv.set(sx + 3, y, P["wood"][1])
    cv.hline(5, 8, 14, P["wood"][0])

    for dy, y in enumerate(range(9, 15)):
        sx = 38 + (1 if dy >= 3 else 0)
        cv.set(sx, y, P["wood"][1])
        cv.set(sx + 1, y, P["cedar"][4])
        cv.set(sx + 2, y, P["cedar"][3])
        cv.set(sx + 3, y, P["wood"][1])
    cv.hline(39, 42, 14, P["wood"][0])

    # Solid-oak 5px horizontal top plank (y=2..7)
    cv.hline(x0 + 1, x1 - 1, 2, P["wood"][1])
    cv.vline(x0, 3, 8, P["wood"][1])
    cv.vline(x1, 3, 8, P["wood"][1])

    cv.rect(x0 + 1, 3, x1 - 1, 6, P["cedar"][4])
    cv.hline(x0 + 1, x1 - 6, 3, P["cedar"][5])
    cv.hline(x0 + 1, x0 + 22, 4, P["cedar"][5])
    for gx in range(x0 + 4, x1 - 3, 5):
        cv.set(gx, 3, P["cedar"][6] if gx < 24 else P["cedar"][4])
        cv.set(gx + 1, 6, P["cedar"][3])
    cv.hline(x0 + 3, x1 - 3, 5, P["cedar"][3])
    for px_peg in (8, 10, 37, 39):
        cv.set(px_peg, 4, P["wood"][2])

    # Chamfered bright front edge (y=7) + plank thickness (y=8) + eave shadow (y=9)
    cv.hline(x0 + 1, x1 - 1, 7, P["cedar"][6])
    cv.hline(x0 + 1, x1 - 1, 8, P["cedar"][3])
    cv.hline(x0 + 1, x1 - 1, 9, P["wood"][1])

    cv.save("mo2k-c01-dining-bench")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-high-chair-baby (1x2 = 16x32, Form Class C)
# Nordic wooden baby high chair with small white feeding tray, footrest,
# and splayed A-frame legs
# ---------------------------------------------------------------------------
def gen_high_chair_baby() -> None:
    cv = Canvas(1, 2)  # 16x32

    # Grounded shadow pads
    cv.hline(4, 6, 26, P["pavement"][0])
    cv.hline(9, 11, 26, P["pavement"][0])
    cv.hline(2, 4, 29, P["pavement"][0])
    cv.hline(11, 14, 29, P["pavement"][0])
    cv.hline(5, 10, 28, P["pavement"][1])

    # Recessed darker back A-frame legs (y=18..25)
    for lx in (5, 10):
        cv.vline(lx, 18, 25, P["wood"][2])
        cv.set(lx, 25, P["wood"][0])
    cv.hline(5, 10, 20, P["wood"][1])

    # Splayed front A-frame Nordic birch/oak legs (y=18..28)
    for y in range(18, 29):
        shift = 0 if y < 21 else (1 if y < 25 else 2)
        lx = 4 - shift
        rx = 10 + shift
        cv.set(lx, y, P["cedar"][5])
        cv.set(lx + 1, y, P["wood"][1])
        cv.set(rx, y, P["cedar"][4])
        cv.set(rx + 1, y, P["wood"][1])
    cv.hline(2, 3, 28, P["wood"][0])
    cv.hline(12, 13, 28, P["wood"][0])

    # Horizontal wooden footrest plank (x=3..12, y=22..23)
    cv.hline(3, 12, 22, P["cedar"][6])
    cv.hline(3, 12, 23, P["wood"][2])

    # Cozy baby seat bucket & soft sky-blue cushion under tray (x=4..11, y=15..18)
    cv.vline(4, 15, 17, P["wood"][1])
    cv.vline(11, 15, 17, P["wood"][1])
    cv.rect(5, 15, 10, 16, P["blue"][5])
    cv.hline(5, 10, 16, P["blue"][4])
    cv.hline(4, 11, 17, P["cedar"][4])
    cv.hline(4, 11, 18, P["wood"][1])
    # Center wooden safety T-bar post between tray & seat
    cv.vline(7, 15, 16, P["cedar"][5])
    cv.vline(8, 15, 16, P["wood"][2])

    # Curved Nordic wood backrest (x=4..11, y=5..10)
    cv.hline(5, 10, 5, P["wood"][1])
    cv.hline(4, 11, 6, P["cedar"][6])
    cv.set(4, 6, P["wood"][1])
    cv.set(11, 6, P["wood"][1])
    cv.rect(4, 7, 11, 10, P["cedar"][5])
    cv.vline(4, 7, 10, P["wood"][1])
    cv.vline(11, 7, 10, P["wood"][1])
    cv.hline(6, 9, 8, P["wood"][2])

    # Small white 3/4 feeding tray (x=2..13, y=10..14)
    cv.hline(3, 12, 10, P["coolwhite"][2])
    cv.vline(2, 11, 14, P["coolwhite"][2])
    cv.vline(13, 11, 14, P["coolwhite"][2])
    cv.rect(3, 11, 12, 13, P["white"][5])
    cv.hline(3, 11, 11, P["white"][6])
    cv.hline(3, 12, 14, P["coolwhite"][3])
    # Tiny pastel baby bowl & sippy cup on tray
    cv.set(5, 12, P["pink"][4])
    cv.set(6, 12, P["pink"][3])
    cv.set(10, 11, P["teal"][5])
    cv.set(10, 12, P["teal"][3])

    cv.save("mo2k-c01-high-chair-baby")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-dining-set-4p (3x3 = 48x48, Form Class A)
# Complete 4-seat dining table set with neatly tucked chairs,
# steaming stew pot, plates, and chopsticks on top
# ---------------------------------------------------------------------------
def gen_dining_set_4p() -> None:
    cv = Canvas(3, 3)  # 48x48

    # Grounded floor shadow beneath entire set
    cv.rect(8, 37, 39, 42, P["pavement"][1])
    for lx in (4, 39):
        cv.rect(lx, 41, lx + 5, 42, P["pavement"][0])
    for cx0 in (10, 28):
        cv.rect(cx0, 43, cx0 + 10, 44, P["pavement"][0])

    # --- 1) Back 2 neatly tucked oak chairs (peeking behind table, y=3..10) ---
    for cx0 in (10, 28):
        cv.hline(cx0 + 1, cx0 + 8, 3, P["wood"][1])
        cv.hline(cx0 + 1, cx0 + 8, 4, P["cedar"][6])
        cv.hline(cx0, cx0 + 9, 5, P["cedar"][4])
        cv.set(cx0, 4, P["wood"][1])
        cv.set(cx0 + 9, 4, P["wood"][1])
        cv.hline(cx0 + 1, cx0 + 8, 6, P["wood"][2])
        cv.vline(cx0, 5, 10, P["wood"][1])
        cv.vline(cx0 + 1, 6, 10, P["cedar"][5])
        cv.vline(cx0 + 8, 6, 10, P["cedar"][4])
        cv.vline(cx0 + 9, 5, 10, P["wood"][1])
        cv.vline(cx0 + 3, 7, 10, P["cedar"][4])
        cv.vline(cx0 + 6, 7, 10, P["cedar"][4])

    # --- 2) Dining table legs & 16px-deep parallel oak tabletop ---
    tx0, tx1 = 4, 43
    ty0, ty1 = 10, 25  # 16px deep horizontal tabletop!

    # Recessed back table legs (x=8..10, x=37..39, y=29..36)
    for lx in (8, 37):
        cv.rect(lx, 29, lx + 2, 36, P["wood"][2])
        cv.vline(lx + 2, 29, 36, P["wood"][0])

    # Front table corner legs (x=4..7, x=40..43, y=29..41)
    for lx in (4, 40):
        cv.vline(lx, 29, 41, P["wood"][1])
        cv.vline(lx + 1, 29, 40, P["cedar"][5])
        cv.vline(lx + 2, 29, 40, P["cedar"][4])
        cv.vline(lx + 3, 29, 41, P["wood"][1])
        cv.hline(lx, lx + 3, 41, P["wood"][0])

    # Oak tabletop + front apron (y=26..28)
    draw_oak_plank_top(cv, tx0, ty0, tx1, ty1)
    cv.vline(tx0, 26, 28, P["wood"][1])
    cv.vline(tx1, 26, 28, P["wood"][1])
    cv.hline(tx0 + 1, tx1 - 1, 26, P["cedar"][4])
    cv.hline(tx0 + 1, tx1 - 1, 27, P["cedar"][3])
    cv.hline(tx0 + 1, tx1 - 1, 28, P["wood"][1])

    # Cream woven center table runner (x=7..40, y=16..19)
    cv.rect(7, 16, 40, 19, P["cream"][5])
    cv.hline(7, 40, 16, P["cream"][6])
    cv.hline(7, 40, 19, P["cream"][3])

    # --- 3) Appetizing 4-seat dinner setting on tabletop ---
    draw_small_plate(cv, 14, 13, P["cream"][6], P["foliage"][5])
    cv.hline(12, 16, 15, P["darkwood"][3])
    draw_small_plate(cv, 33, 13, P["cream"][6], P["orange"][4])
    cv.hline(31, 35, 15, P["darkwood"][3])
    draw_small_plate(cv, 14, 22, P["cream"][6], P["orange"][4])
    cv.hline(12, 16, 20, P["darkwood"][3])
    draw_small_plate(cv, 33, 22, P["cream"][6], P["foliage"][5])
    cv.hline(31, 35, 20, P["darkwood"][3])

    draw_small_plate(cv, 9, 18, P["red"][4], P["foliage"][5])
    draw_small_plate(cv, 38, 18, P["yellow"][4], P["foliage"][4])

    # Center cast-iron hot stew pot (전골 냄비, x=19..28, y=14..21)
    cv.rect(20, 16, 27, 21, P["wood"][1])
    cv.ellipse_fill(23.5, 18.2, 4.4, 2.8, P["kuro"][0])
    cv.ellipse_fill(23.5, 17.4, 4.2, 2.5, P["kuro"][2])
    cv.set(18, 17, P["kuro"][1])
    cv.set(18, 18, P["kuro"][0])
    cv.set(29, 17, P["kuro"][1])
    cv.set(29, 18, P["kuro"][0])
    cv.ellipse_fill(23.5, 17.2, 3.2, 1.7, P["red"][3])
    cv.hline(22, 25, 17, P["orange"][4])
    cv.set(22, 17, P["cream"][6])
    cv.set(24, 16, P["yellow"][5])
    cv.set(25, 17, P["foliage"][5])
    cv.set(23, 18, P["orange"][5])

    for sx, sy, sc in (
        (22, 14, P["white"][6]),
        (21, 13, P["white"][5]),
        (22, 12, P["white"][6]),
        (22, 11, P["coolwhite"][4]),
        (25, 14, P["white"][5]),
        (26, 13, P["white"][6]),
        (25, 12, P["white"][5]),
        (25, 10, P["coolwhite"][4]),
    ):
        cv.set(sx, sy, sc)

    # --- 4) Front 2 neatly tucked chairs (facing north into table, y=26..43) ---
    # Open backrest shows under-table shadow between spindles; cream cushion sits cleanly at y=33..34!
    for cx0 in (10, 28):
        # Under-table shadow behind open backrest spindles (y=29..32)
        cv.rect(cx0 + 2, 29, cx0 + 7, 32, P["wood"][0])
        # Tucked cream seat pad peeking out at seat height (y=33..34) + oak seat rail (y=35)
        cv.hline(cx0 + 1, cx0 + 8, 33, P["cream"][5])
        cv.hline(cx0 + 1, cx0 + 8, 34, P["cream"][3])
        cv.hline(cx0 + 1, cx0 + 8, 35, P["cedar"][4])
        cv.hline(cx0, cx0 + 9, 36, P["wood"][1])

        # Curved oak top rail (y=26..29)
        cv.hline(cx0 + 1, cx0 + 8, 26, P["wood"][1])
        cv.hline(cx0 + 1, cx0 + 8, 27, P["cedar"][6])
        cv.hline(cx0, cx0 + 9, 28, P["cedar"][4])
        cv.set(cx0, 27, P["wood"][1])
        cv.set(cx0 + 9, 27, P["wood"][1])
        cv.hline(cx0 + 1, cx0 + 8, 29, P["wood"][2])

        # Open backrest spindles (y=30..33)
        cv.vline(cx0 + 3, 30, 33, P["cedar"][4])
        cv.vline(cx0 + 6, 30, 33, P["cedar"][4])

        # Left/right rear stiles continuing cleanly into rear chair legs (y=28..43)
        cv.vline(cx0, 28, 43, P["wood"][1])
        cv.vline(cx0 + 1, 29, 42, P["cedar"][5])
        cv.vline(cx0 + 8, 29, 42, P["cedar"][4])
        cv.vline(cx0 + 9, 28, 43, P["wood"][1])
        cv.hline(cx0, cx0 + 1, 43, P["wood"][0])
        cv.hline(cx0 + 8, cx0 + 9, 43, P["wood"][0])

        # Recessed front legs of chair tucked under table (y=37..40) + rear stretcher (y=39)
        cv.vline(cx0 + 2, 37, 40, P["wood"][2])
        cv.vline(cx0 + 7, 37, 40, P["wood"][1])
        cv.hline(cx0 + 2, cx0 + 7, 39, P["wood"][2])

    cv.save("mo2k-c01-dining-set-4p")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-breakfast-nook (2x2 = 32x32, Form Class A)
# Cozy 2-seat square bistro oak dining table with pancakes, orange juice,
# and warm sunlight highlight
# ---------------------------------------------------------------------------
def gen_breakfast_nook() -> None:
    cv = Canvas(2, 2)  # 32x32
    x0, x1 = 3, 28
    ty0, ty1 = 5, 16  # 12px deep square bistro tabletop

    # Grounded shadows
    cv.rect(4, 29, 8, 30, P["pavement"][0])
    cv.rect(25, 29, 29, 30, P["pavement"][0])
    cv.rect(8, 25, 11, 26, P["pavement"][0])
    cv.rect(22, 25, 25, 26, P["pavement"][0])
    cv.hline(8, 25, 28, P["pavement"][1])

    # Recessed back oak legs (x=8..9 and x=22..23, y=20..25)
    for lx in (8, 22):
        cv.vline(lx, 20, 25, P["wood"][2])
        cv.vline(lx + 1, 20, 25, P["wood"][0])

    # Front tapered oak bistro legs (x=4..6 and x=25..27, y=20..29)
    for lx in (4, 25):
        cv.vline(lx, 20, 29, P["wood"][1])
        cv.vline(lx + 1, 20, 28, P["cedar"][5])
        cv.vline(lx + 2, 20, 29, P["wood"][1])
        cv.hline(lx, lx + 2, 29, P["wood"][0])

    # Oak tabletop (y=5..16) + diagonal warm morning sunlight highlight
    draw_oak_plank_top(cv, x0, ty0, x1, ty1)
    for y in range(ty0 + 1, ty1):
        sx0 = max(x0 + 1, 4 + (y - ty0) // 2)
        sx1 = min(x1 - 1, 15 + (y - ty0) // 2)
        for x in range(sx0, sx1 + 1):
            if (x + y) % 5 != 0:
                cv.set(x, y, P["cedar"][6] if x < sx1 - 2 else P["cedar"][5])
    cv.hline(5, 12, 6, P["cream"][5])

    # Front apron (y=17..18) + eave shadow (y=19)
    cv.vline(x0, 17, 18, P["wood"][1])
    cv.vline(x1, 17, 18, P["wood"][1])
    cv.hline(x0 + 1, x1 - 1, 17, P["cedar"][4])
    cv.hline(x0 + 1, x1 - 1, 18, P["wood"][2])
    cv.hline(4, 6, 19, P["wood"][0])
    cv.hline(25, 27, 19, P["wood"][0])

    # Soft linen brunch placemat on left (x=6..16, y=8..14)
    cv.rect(6, 8, 16, 14, P["kinari"][4])
    cv.hline(6, 16, 8, P["kinari"][5])
    cv.hline(6, 16, 14, P["kinari"][2])

    # White oval brunch plate (x=7..15, y=10..13)
    cv.hline(8, 14, 13, P["white"][4])
    cv.hline(7, 15, 11, P["white"][5])
    cv.hline(7, 15, 12, P["white"][5])
    cv.hline(8, 14, 10, P["white"][6])

    # Golden fluffy 3-pancake stack (x=9..13, y=7..12)
    cv.hline(9, 13, 12, P["orange"][3])
    cv.hline(9, 13, 11, P["orange"][5])
    cv.hline(9, 13, 10, P["orange"][3])
    cv.hline(9, 13, 9, P["yellow"][4])
    cv.hline(10, 12, 8, P["orange"][5])
    # Melting butter pat + amber maple syrup drip + berry
    cv.set(11, 7, P["yellow"][5])
    cv.set(11, 8, P["yellow"][5])
    cv.set(12, 8, P["rooftile"][4])
    cv.set(12, 9, P["rooftile"][4])
    cv.set(12, 10, P["rooftile"][4])
    cv.set(10, 7, P["red"][4])

    # Second small plate on right with warm croissant
    draw_small_plate(cv, 22, 12)
    cv.hline(21, 23, 11, P["orange"][4])
    cv.set(22, 11, P["yellow"][5])
    cv.set(20, 12, P["orange"][3])
    cv.set(24, 12, P["orange"][3])

    # Two glasses of bright orange juice
    for gx, gy in ((18, 5), (23, 6)):
        cv.hline(gx, gx + 2, gy + 4, P["cedar"][3])
        cv.rect(gx, gy + 1, gx + 2, gy + 3, P["orange"][4])
        cv.vline(gx, gy + 1, gy + 3, P["orange"][5])
        cv.set(gx + 2, gy + 2, P["orange"][3])
        cv.hline(gx, gx + 2, gy, P["white"][6])
        cv.set(gx + 1, gy, P["glass"][5])

    cv.save("mo2k-c01-breakfast-nook")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-sideboard-buffet (3x2 = 48x32, Form Class A)
# Wide walnut dining credenza with 3 cabinet doors, deep top displaying
# coffee pot, fruit basket, and framed print
# ---------------------------------------------------------------------------
def gen_sideboard_buffet() -> None:
    cv = Canvas(3, 2)  # 48x32
    x0, x1 = 2, 45

    # Grounded floor shadow
    cv.rect(3, 28, 45, 30, P["pavement"][1])
    for lx in (4, 23, 41):
        cv.rect(lx, 29, lx + 3, 30, P["pavement"][0])

    # Short mid-century walnut legs (y=27..29) + recessed back feet
    for lx in (8, 38):
        cv.rect(lx, 27, lx + 1, 28, P["darkwood"][1])
    for lx in (4, 23, 41):
        cv.vline(lx, 27, 29, P["darkwood"][0])
        cv.vline(lx + 1, 27, 29, P["wood"][4])
        cv.vline(lx + 2, 27, 29, P["darkwood"][1])
        cv.hline(lx, lx + 2, 29, P["darkwood"][0])

    # Deep 8px horizontal walnut top (y=7..14)
    cv.rect(x0 + 1, 8, x1 - 1, 13, P["wood"][3])
    cv.rect(x0 + 1, 8, x1 - 10, 10, P["wood"][4])
    cv.hline(x0 + 2, x0 + 20, 8, P["wood"][5])
    for gx in range(x0 + 3, x1 - 2, 4):
        cv.set(gx, 10, P["wood"][2])
        cv.set(gx + 1, 12, P["wood"][2])
    cv.hline(x0 + 1, x1 - 1, 7, P["darkwood"][0])
    cv.vline(x0, 8, 26, P["darkwood"][0])
    cv.vline(x1, 8, 26, P["darkwood"][0])
    cv.hline(x0 + 1, x1 - 1, 14, P["wood"][5])

    # 1px eave shadow under top lip (y=15)
    cv.hline(x0 + 1, x1 - 1, 15, P["darkwood"][1])

    # Walnut credenza front body (y=16..26, 11px tall)
    cv.rect(x0 + 1, 16, x1 - 1, 25, P["wood"][2])
    cv.hline(x0 + 1, x1 - 1, 26, P["darkwood"][0])

    # 3 recessed-panel walnut cabinet doors
    doors = [(4, 15, 13), (18, 29, 27), (32, 43, 34)]
    for dx0, dx1, knob_x in doors:
        cv.hline(dx0, dx1, 17, P["darkwood"][1])
        cv.vline(dx0, 17, 24, P["darkwood"][1])
        cv.hline(dx0, dx1, 24, P["wood"][4])
        cv.vline(dx1, 17, 24, P["wood"][3])
        cv.rect(dx0 + 1, 18, dx1 - 1, 23, P["wood"][3])
        cv.hline(dx0 + 1, dx1 - 2, 18, P["wood"][4])
        cv.hline(dx0 + 2, dx0 + 5, 21, P["wood"][2])
        cv.set(knob_x, 20, P["yellow"][5])
        cv.set(knob_x, 21, P["yellow"][3])

    # --- Top Display Objects ---
    # 1) Leaning framed print near back-center (x=19..28, y=1..10)
    cv.hline(20, 29, 11, P["darkwood"][2])
    cv.outline_rect(19, 1, 28, 10, P["cream"][5], P["cedar"][4])
    cv.hline(19, 28, 1, P["cedar"][6])
    cv.vline(19, 1, 10, P["cedar"][5])
    cv.vline(28, 1, 10, P["wood"][1])
    cv.hline(19, 28, 10, P["wood"][1])
    cv.rect(21, 3, 26, 8, P["cream"][6])
    cv.rect(22, 4, 23, 5, P["orange"][4])
    cv.hline(21, 26, 8, P["teal"][3])
    cv.hline(22, 25, 7, P["teal"][4])
    cv.set(24, 6, P["teal"][4])

    # 2) Sleek glass & brass coffee pot on left (x=7..12, y=3..12) + cup (x=14..16, y=10..12)
    cv.hline(8, 14, 12, P["darkwood"][2])
    cv.set(7, 6, P["kuro"][1])
    cv.vline(6, 7, 9, P["kuro"][1])
    cv.set(7, 10, P["kuro"][1])
    # Rounded brewed-coffee glass carafe base
    cv.rect(8, 8, 11, 11, P["darkwood"][2])
    cv.vline(8, 8, 11, P["wood"][3])
    cv.set(8, 9, P["white"][6])
    cv.hline(9, 10, 12, P["darkwood"][0])
    # Warm brass collar band
    cv.hline(8, 11, 7, P["yellow"][4])
    cv.set(8, 7, P["yellow"][5])
    # Translucent glass upper funnel & spout
    cv.rect(8, 5, 11, 6, P["glass"][5])
    cv.vline(8, 5, 6, P["glass"][6])
    cv.set(11, 6, P["glass"][3])
    cv.set(12, 5, P["white"][6])
    cv.hline(9, 10, 4, P["kuro"][2])
    cv.set(9, 3, P["yellow"][5])
    # Small white coffee cup beside carafe
    cv.hline(14, 16, 12, P["white"][4])
    cv.rect(14, 10, 16, 11, P["white"][6])
    cv.set(15, 10, P["darkwood"][2])

    # 3) Woven rattan fruit basket on right (x=32..41, y=5..12)
    cv.hline(33, 42, 12, P["darkwood"][2])
    cv.hline(32, 41, 9, P["straw"][5])
    cv.rect(32, 10, 41, 11, P["straw"][3])
    cv.hline(33, 40, 12, P["straw"][1])
    for bx in range(33, 41, 2):
        cv.set(bx, 10, P["straw"][4])
        cv.set(bx + 1, 11, P["straw"][2])
    cv.rect(33, 7, 35, 8, P["red"][4])
    cv.set(33, 7, P["red"][5])
    cv.rect(36, 6, 38, 8, P["orange"][4])
    cv.set(36, 6, P["orange"][5])
    cv.set(37, 5, P["foliage"][4])
    cv.rect(39, 7, 40, 8, P["foliage"][5])
    cv.set(39, 7, P["foliage"][6])

    cv.save("mo2k-c01-sideboard-buffet")


# ---------------------------------------------------------------------------
# Render clean 4x inspection sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c01-dining-tbl-6p", "6p Oak Table (4x2)"),
    ("mo2k-c01-dining-tbl-4p", "4p Ceramic Table (3x2)"),
    ("mo2k-c01-dining-tbl-round", "Round Cafe Table (2x2)"),
    ("mo2k-c01-dining-chair-oak", "Oak Chair (1x2)"),
    ("mo2k-c01-dining-chair-uphol", "Uphol Chair (1x2)"),
    ("mo2k-c01-dining-bench", "Oak Bench (3x1)"),
    ("mo2k-c01-high-chair-baby", "Baby High Chair (1x2)"),
    ("mo2k-c01-dining-set-4p", "4p Dining Set (3x3)"),
    ("mo2k-c01-breakfast-nook", "Breakfast Nook (2x2)"),
    ("mo2k-c01-sideboard-buffet", "Sideboard Buffet (3x2)"),
]


def render_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 64 * scale + 32
    cell_h = 48 * scale + 44
    pad = 16
    rows = 2
    sheet = Image.new(
        "RGBA",
        (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h),
        (42, 40, 56, 255),
    )
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, label) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        draw.rectangle(
            [ox + 4, oy + 4, ox + cell_w - 6, oy + cell_h - 6],
            fill=(58, 56, 72, 255),
            outline=(97, 95, 110, 255),
        )

        sp = Image.open(PIECES_DIR / f"{item_id}.png").convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.NEAREST)

        sx = ox + (cell_w - up.width) // 2
        sy = oy + 12 + (48 * scale - up.height) // 2
        for ty in range(sp.height // 16):
            for tx in range(sp.width // 16):
                c = (70, 68, 86, 255) if (tx + ty) % 2 == 0 else (62, 60, 78, 255)
                gx0 = sx + tx * 16 * scale
                gy0 = sy + ty * 16 * scale
                draw.rectangle([gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1], fill=c)

        sheet.alpha_composite(up, (sx, sy))
        draw.text((ox + 10, oy + cell_h - 24), label, fill=(230, 226, 208, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_dining_tbl_6p()
    gen_dining_tbl_4p()
    gen_dining_tbl_round()
    gen_dining_chair_oak()
    gen_dining_chair_uphol()
    gen_dining_bench()
    gen_high_chair_baby()
    gen_dining_set_4p()
    gen_breakfast_nook()
    gen_sideboard_buffet()
    render_preview_4x()
    print(f"Generated {len(ITEMS)} sprites into {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
