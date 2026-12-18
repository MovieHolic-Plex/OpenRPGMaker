#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W02 batch w02_b05.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b05
Title: 마법 장난감·폭죽·마술 소품 상점 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_star_glint(
    c: Canvas,
    cx: int,
    cy: int,
    core: tuple[int, int, int, int],
    arm: tuple[int, int, int, int],
) -> None:
    c.px(cx, cy, core)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        c.px(cx + dx, cy + dy, arm)


def draw_shaded_orb(
    c: Canvas,
    cx: int,
    cy: int,
    radius: float,
    ramp: list[tuple[int, int, int, int]],
    spec: tuple[int, int, int, int],
) -> None:
    """Render a crisp pixel-art 3D sphere lit from top-left."""
    r_int = int(radius + 1)
    for dy in range(-r_int, r_int + 1):
        for dx in range(-r_int, r_int + 1):
            d2 = dx * dx + dy * dy
            if d2 <= radius * radius:
                dist_edge = radius * radius - d2
                if dist_edge < radius * 0.85:
                    col = ramp[0] if (dx > 0 or dy > 0) else ramp[1]
                else:
                    light = -dx * 0.55 - dy * 0.65
                    if light > radius * 0.35:
                        col = ramp[-1]
                    elif light > -radius * 0.1:
                        col = ramp[-2]
                    elif light > -radius * 0.45:
                        col = ramp[max(1, len(ramp) - 3)]
                    else:
                        col = ramp[1]
                c.px(cx + dx, cy + dy, col)
    c.px(cx - 1, cy - 1, spec)


# ---------------------------------------------------------------------------
# 1. wz-w02-jk-firework (3x3 = 48x48, Class A)
# Bright purple-and-orange shop shelving bursting with red and gold wizard
# firework rockets.
# ---------------------------------------------------------------------------
def make_jk_firework() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    pnk = R["pink"]
    cre = R["cream"]
    whi = R["white"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.rect(5, 44, 45, 46, asp[0])
    c.hline(7, 44, 47, asp[1])

    # Main shelving unit silhouette (x=3..44, y=6..45) with stepped corbels & feet
    # Side decorative scrolled corbels protruding at y=15..20
    c.rect(2, 15, 3, 19, org[1])
    c.vline(2, 16, 18, org[4])
    c.rect(44, 15, 45, 19, org[0])
    c.vline(44, 16, 18, org[2])

    # Top 3/4 roof/display deck (x=4..43, y=6..16 -> 11px deep 3/4 top plane!)
    c.rect(4, 6, 43, 16, ink[0])
    c.rect(5, 7, 42, 15, nav[2])
    c.hline(5, 42, 7, org[4])       # sunlit rear orange coping rail
    c.hline(5, 42, 8, nav[3])       # inner top bevel
    c.vline(5, 7, 15, org[4])       # sunlit left top trim
    c.vline(42, 7, 15, org[2])      # shaded right top trim
    c.hline(4, 43, 15, org[5])      # crisp front top lip highlight
    c.hline(4, 43, 16, org[2])      # front lip underside

    # Top deck divided firework crate slots
    for dx in (15, 24, 33):
        c.vline(dx, 8, 14, ink[1])
        c.vline(dx + 1, 8, 14, nav[3])

    # Gold corner ball finials at back corners of top deck
    for fx in (4, 42):
        c.rect(fx, 4, fx + 1, 6, yel[2])
        c.px(fx, 4, yel[5])
        c.px(fx + 1, 5, yel[4])

    # Bursting giant firework rockets rising out of the 3/4 top deck (y=1..14)!
    # Rocket A (left, x=7..13, y=1..13): Tall crimson & gold barber-pole dragon rocket
    c.vline(10, 11, 14, wod[5])  # wooden guide stick
    c.rect(8, 5, 12, 12, red[2])
    c.vline(9, 5, 12, red[4])
    c.vline(8, 5, 12, red[1])
    c.vline(12, 5, 12, red[0])
    # Gold diagonal stripes
    for sy in (6, 9, 11):
        c.px(9, sy, yel[5])
        c.px(10, sy + 1, yel[4])
        c.px(11, sy + 1, yel[3])
    # Conical gold nose cone (y=1..4)
    c.hline(7, 13, 4, yel[3])
    c.hline(8, 12, 4, yel[4])
    c.hline(8, 12, 3, yel[4])
    c.hline(9, 11, 2, yel[5])
    c.px(10, 1, whi[6])

    # Rocket B (center-left, x=17..22, y=3..14): Teal & gold starburst mortar cylinder
    c.rect(17, 5, 22, 13, tea[1])
    c.rect(18, 6, 21, 13, tea[3])
    c.vline(18, 6, 13, tea[4])
    c.hline(18, 21, 5, yel[4])   # 3/4 elliptical cylinder top rim
    c.hline(18, 21, 6, ink[1])   # dark tube bore
    c.px(19, 6, yel[5])          # fuse tip emerging from mortar!
    c.px(20, 4, org[4])
    c.px(21, 3, yel[5])          # fizzing gold spark
    c.hline(18, 21, 9, yel[4])
    c.px(19, 11, yel[5])

    # Rocket C (center-right, x=26..32, y=1..14): Giant tilted "Weasley Boom" red-orange rocket
    c.rect(27, 6, 31, 13, org[2])
    c.vline(28, 6, 13, org[4])
    c.vline(29, 6, 13, yel[4])
    c.vline(31, 6, 13, red[1])
    c.hline(27, 31, 8, red[3])
    c.hline(27, 31, 11, red[3])
    # Pointed crimson nose cone leaning slightly right
    c.hline(26, 32, 5, red[2])
    c.hline(27, 31, 4, red[4])
    c.hline(28, 31, 3, red[4])
    c.hline(29, 30, 2, red[5])
    c.px(30, 1, yel[5])

    # Rocket D (right, x=35..40, y=3..14): Cluster of 3 slim whistling rockets (pink, gold, blue)
    for rx, rmp in ((35, pnk), (37, yel), (39, nav)):
        c.vline(rx, 6, 13, rmp[4])
        c.vline(rx + 1, 6, 13, rmp[2])
        c.px(rx, 4, red[4])
        c.px(rx, 5, yel[5])
        c.px(rx + 1, 5, red[2])
    c.hline(35, 40, 10, org[4])  # bundling band

    # Front Elevation Cabinet Body (x=4..43, y=17..43)
    c.rect(4, 17, 43, 43, ink[0])

    # Festive Marquee Header Sign (x=5..42, y=17..20)
    c.rect(5, 17, 42, 20, org[3])
    c.hline(5, 42, 17, org[5])
    c.rect(9, 18, 38, 19, ink[1])
    # Pixel starburst & rocket motif on header banner
    for sx in (12, 20, 27, 35):
        c.px(sx, 18, yel[5])
        c.px(sx + 1, 19, org[4])
    c.hline(22, 25, 18, yel[5])
    c.hline(23, 24, 19, red[4])

    # Orange vertical pilasters (left sunlit, center divider, right shaded)
    c.rect(4, 17, 6, 42, org[2])
    c.vline(5, 17, 42, org[4])
    c.vline(4, 17, 42, ink[0])
    c.rect(41, 17, 43, 42, org[1])
    c.vline(41, 17, 42, org[3])
    c.vline(43, 17, 42, ink[0])
    c.rect(23, 21, 24, 41, nav[2])
    c.vline(23, 21, 41, org[4])
    # Gold star studs on pilasters
    for py in (22, 31, 40):
        c.px(5, py, yel[5])
        c.px(23, py, yel[5])
        c.px(41, py, yel[4])

    # Upper Shelf Interior (y=21..30): deep purple backing
    c.rect(7, 21, 22, 30, ink[0])
    c.hline(7, 22, 21, ink[1])
    c.rect(25, 21, 40, 30, ink[0])
    c.hline(25, 40, 21, ink[1])

    # Upper-Left Bay (x=7..22, y=22..30): Fanned red/gold rockets + Catherine-wheel pinwheel
    # 3 diagonal rockets in wooden notched rack
    c.hline(8, 15, 29, wod[4])
    for off, rcol, ncol in ((0, red, yel), (3, org, red), (6, tea, yel)):
        bx = 8 + off
        c.line(bx, 29, bx + 2, 23, rcol[4])
        c.line(bx + 1, 29, bx + 3, 23, rcol[2])
        c.px(bx + 2, 22, ncol[5])
        c.px(bx + 1, 26, yel[5])
    # Catherine-wheel spiral firework (cx=19, cy=26)
    c.ellipse(19, 26, 2.6, 2.6, pnk[2])
    for wx, wy, wc in (
        (19, 26, yel[5]), (18, 25, org[5]), (20, 25, pnk[4]),
        (21, 26, yel[4]), (20, 28, red[4]), (18, 28, yel[5]), (17, 26, tea[4]),
    ):
        c.px(wx, wy, wc)

    # Upper-Right Bay (x=25..40, y=22..30): Stacked firework boxes + sparkler jar
    # Crimson star firework box
    c.rect(26, 25, 33, 30, red[2])
    c.hline(26, 33, 25, red[4])
    c.rect(27, 23, 32, 24, nav[3])
    c.hline(27, 32, 23, yel[4])
    c.px(29, 27, yel[5])
    c.px(30, 28, yel[4])
    # Brass jar bristling with glowing gold sparklers (x=35..39)
    c.rect(35, 26, 39, 30, org[2])
    c.vline(36, 26, 30, yel[4])
    for sx, sy in ((35, 22), (37, 21), (39, 23), (36, 24), (38, 24)):
        c.vline(sx, sy + 1, 25, cre[4])
        c.px(sx, sy, yel[5])

    # Middle Shelf Plank (x=6..41, y=31..32)
    c.hline(6, 41, 31, org[5])
    c.hline(6, 41, 32, org[2])
    # Price tags clipped to middle shelf
    c.rect(13, 31, 15, 33, cre[5])
    c.px(14, 32, red[3])
    c.rect(31, 31, 33, 33, cre[5])
    c.px(32, 32, red[3])

    # Lower Shelf Interior (y=33..41)
    # Lower-Left Bay (x=7..22, y=33..41): Stout round dragon-shell mortar bombs with fuses
    for bx, rmp in ((9, red), (14, nav), (19, org)):
        draw_shaded_orb(c, bx, 38, 2.3, rmp, yel[5])
        c.px(bx, 35, cre[5])
        c.px(bx + 1, 34, yel[5])

    # Lower-Right Bay (x=25..40, y=33..41): Slanted bin of striped Roman-candle tubes
    for idx, (tx, rmp1, rmp2) in enumerate((
        (26, red, whi), (29, tea, yel), (32, pnk, cre), (35, org, yel), (38, nav, org)
    )):
        top_y = 34 + (idx % 2)
        c.vline(tx, top_y, 40, rmp1[4])
        c.vline(tx + 1, top_y, 40, rmp1[2])
        for sy in range(top_y + 1, 40, 2):
            c.px(tx, sy, rmp2[5])
        c.px(tx, top_y, yel[5])
    # Wooden front retaining bar across lower-right bin
    c.hline(25, 40, 39, org[4])
    c.hline(25, 40, 40, org[2])

    # Stepped Base Molding & Bracket Feet (y=42..45)
    c.hline(4, 43, 42, nav[3])
    c.hline(3, 44, 43, org[3])
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 44, fx1, 45, org[1])
        c.hline(fx0 + 1, fx1 - 1, 44, org[3])
    # Recessed dark kickspace shadow under cabinet
    c.hline(9, 20, 44, ink[0])
    c.hline(27, 38, 44, ink[0])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-jk-jack-box (2x2 = 32x32, Class A)
# Colorful checkered counter displaying spring-loaded wizard gag boxes and
# novelty wands.
# ---------------------------------------------------------------------------
def make_jk_jack_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    pnk = R["pink"]
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[1])

    # Counter 3/4 Top Plane (x=2..29, y=9..17 -> 9px deep top plane!)
    c.rect(2, 9, 29, 17, dkw[1])
    c.rect(3, 10, 28, 16, wod[5])
    c.hline(3, 28, 10, org[4])   # bright painted back rail
    # Pastel harlequin checkerboard inlaid counter surface (x=4..27, y=11..15)
    for ty in range(11, 16):
        for tx in range(4, 28):
            cell = ((tx - 4) // 3 + (ty - 11) // 2) % 2
            c.px(tx, ty, cre[5] if cell == 0 else nav[4])
    c.hline(2, 29, 16, org[5])   # sunlit front counter bullnose
    c.hline(2, 29, 17, dkw[2])   # bullnose shadow lip

    # Item 1 (left, x=3..14, y=1..15): Popped Spring-Loaded Jester Jack-in-the-Box!
    # Open hinged box lid flung left (x=2..5, y=8..13)
    c.rect(2, 9, 5, 13, red[2])
    c.vline(3, 9, 12, yel[4])
    c.px(2, 8, red[1])
    # Gag Box Cube on counter (x=5..12, y=10..15)
    c.rect(5, 10, 12, 15, red[1])
    c.rect(6, 11, 11, 14, red[3])
    c.hline(5, 12, 10, yel[4])   # open box rim
    c.hline(6, 11, 11, ink[0])   # dark box interior
    c.px(8, 13, yel[5])          # gold star emblem on box front
    c.px(9, 13, yel[4])
    # Zig-zag steel coil spring (x=8..10, y=6..10)
    for sy, sx in ((10, 8), (9, 9), (8, 10), (7, 8), (6, 9)):
        c.px(sx, sy, stl[5])
        c.px(sx + 1, sy, stl[2])
    # Jester Puppet Head & Twin-Horned Fool's Cap (x=4..14, y=1..6)
    c.hline(7, 11, 6, yel[4])    # tiny golden ruff collar
    c.rect(7, 3, 11, 5, kin[4])  # grinning puppet face
    c.px(7, 4, pnk[4])           # rosy cheek
    c.px(11, 4, pnk[3])
    c.px(8, 3, ink[0])           # eyes
    c.px(10, 3, ink[0])
    c.px(9, 4, red[4])           # clown nose
    # Twin jester cap horns (purple left, orange right) + gold jingle bells!
    c.hline(6, 8, 2, nav[4])
    c.px(5, 2, nav[3])
    c.px(4, 3, yel[5])           # left bell
    c.px(9, 1, yel[4])           # cap crown seam
    c.px(9, 2, red[4])
    c.hline(10, 12, 2, org[4])
    c.px(13, 2, org[3])
    c.px(14, 3, yel[5])          # right bell

    # Item 2 (center-back, x=14..19, y=6..12): Closed Mystery Gag Cube with crank
    c.rect(14, 6, 19, 12, tea[1])
    c.rect(15, 7, 18, 8, tea[4])   # 3/4 top lid of mystery box
    c.rect(15, 9, 18, 11, tea[3])  # front face
    c.px(16, 10, yel[5])           # gold latch
    c.px(17, 10, yel[4])
    c.px(20, 9, stl[4])            # tiny winding crank
    c.px(20, 8, yel[5])

    # Item 3 (right, x=21..28, y=5..15): Fanned Novelty Trick Wands on display block
    c.rect(22, 12, 27, 15, dkw[2])
    c.hline(22, 27, 12, wod[5])
    # Wand 1: Floppy rubber-flower trick wand leaning left
    c.line(23, 12, 21, 7, wod[5])
    c.px(21, 6, pnk[5])
    c.px(20, 6, yel[5])
    c.px(21, 5, pnk[4])
    # Wand 2: Striped barber-pole spark wand upright
    for wy in range(5, 12):
        c.px(24, wy, red[4] if wy % 2 == 0 else whi[6])
    c.px(24, 4, yel[5])
    c.px(25, 4, org[4])
    # Wand 3: Spiraled spring-star wand leaning right
    c.line(26, 12, 28, 7, tea[4])
    c.px(28, 6, yel[5])

    # Counter Front Elevation (x=3..28, y=18..28)
    c.rect(3, 18, 28, 27, dkw[1])
    c.vline(4, 18, 27, wod[4])
    c.vline(27, 18, 27, wod[2])

    # Vibrant 2x6 Harlequin Checkered Front Panels (x=5..26, y=19..26)
    panel_ramps = [nav, org, red, yel]
    for row in range(2):
        py0 = 19 + row * 4
        for col_i in range(5):
            px0 = 6 + col_i * 4
            rmp = panel_ramps[(col_i + row * 2) % 4]
            c.rect(px0, py0, px0 + 3, py0 + 3, rmp[3])
            c.hline(px0, px0 + 2, py0, rmp[4])      # top-left tile bevel
            c.vline(px0, py0, py0 + 2, rmp[4])
            c.hline(px0 + 1, px0 + 3, py0 + 3, rmp[1])
            c.vline(px0 + 3, py0 + 1, py0 + 3, rmp[1])
    c.frame(5, 18, 26, 26, dkw[2])
    # Brass corner studs
    for sx, sy in ((4, 18), (27, 18), (4, 26), (27, 26)):
        c.px(sx, sy, yel[4])

    # Molded base & bun feet (y=27..29)
    c.hline(3, 28, 27, org[3])
    c.rect(3, 28, 6, 29, dkw[2])
    c.px(4, 28, wod[4])
    c.rect(25, 28, 28, 29, dkw[1])
    c.px(26, 28, wod[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-jk-balloon (2x3 = 32x48, Class A)
# Festive wooden street stand with tethered glowing pastel balloons floating
# overhead.
# ---------------------------------------------------------------------------
def make_jk_balloon() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    tea = R["teal"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    blu = R["blue"]
    grn = R["green"]
    gls = R["glass"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under cart & wheel
    c.rect(6, 44, 28, 46, asp[0])
    c.hline(8, 27, 47, asp[1])

    # Wooden Street Cart (y=24..45)
    # Left push handle (x=2..5, y=26..30)
    c.hline(2, 5, 27, wod[5])
    c.hline(2, 5, 28, wod[2])
    c.px(2, 26, yel[4])
    c.vline(5, 27, 30, dkw[2])

    # Cart 3/4 Top Tray (x=5..28, y=24..32 -> 9px deep top plane!)
    c.rect(5, 24, 28, 32, tea[0])
    c.rect(6, 25, 27, 31, ced[4])
    c.hline(6, 27, 25, tea[4])     # painted pastel-teal back rim
    c.vline(6, 25, 31, tea[4])     # left rim
    c.vline(27, 25, 31, tea[2])    # right rim
    c.rect(7, 26, 26, 30, wod[3])  # recessed wooden tray floor
    c.vline(16, 26, 30, ced[4])    # center tray divider

    # Merchandise inside 3/4 top tray: bubble potion jars, ribbon spools & brass bubble-horn
    # Glowing pink & cyan bubble jars (left compartment)
    c.rect(8, 26, 10, 29, gls[4])
    c.px(8, 26, cwh[5])
    c.px(9, 25, pnk[4])
    c.rect(12, 27, 14, 30, gls[5])
    c.px(13, 26, tea[5])
    # Coiled ribbon spools & brass bubble-blowing horn (right compartment)
    c.rect(18, 27, 20, 29, pnk[4])
    c.px(19, 27, whi[6])
    c.line(22, 29, 25, 26, yel[4])
    c.px(26, 25, yel[5])
    c.px(26, 26, org[4])

    # Front rail of cart tray + festive scalloped carnival valence (y=31..34)
    c.hline(5, 28, 31, ced[6])
    for sx in range(6, 28, 3):
        idx = ((sx - 6) // 3) % 3
        scol = pnk if idx == 0 else (cre if idx == 1 else tea)
        c.rect(sx, 32, min(27, sx + 2), 33, scol[4])
        c.px(min(27, sx + 1), 34, scol[3])
        c.px(sx, 34, scol[1])

    # Cart Front Body Box (x=6..27, y=35..41)
    c.rect(6, 35, 27, 41, wod[1])
    c.rect(7, 35, 26, 40, ced[3])
    c.hline(7, 26, 35, ced[2])     # shadow under scalloped apron
    c.rect(9, 36, 24, 39, tea[2])  # inset painted teal side panel
    c.frame(9, 36, 24, 39, ced[5])
    # Star emblem on cart panel
    c.px(19, 37, yel[5])
    c.px(20, 38, pnk[4])

    # Right wooden support leg (x=23..25, y=41..45)
    c.rect(23, 41, 25, 45, wod[2])
    c.vline(23, 41, 44, ced[4])
    c.hline(23, 25, 45, dkw[1])

    # Spoked wooden cartwheel on front-left (cx=12, cy=41, r=4.3)
    c.ellipse(12, 41, 4.3, 4.3, dkw[1])
    c.ellipse(12, 41, 3.4, 3.4, ced[4])
    c.ellipse(12, 41, 2.3, 2.3, wod[1])
    # Wheel spokes & brass hub
    c.hline(9, 15, 41, ced[5])
    c.vline(12, 38, 44, ced[5])
    c.px(10, 39, ced[4])
    c.px(14, 43, ced[3])
    c.px(14, 39, ced[4])
    c.px(10, 43, ced[3])
    c.rect(11, 40, 13, 42, yel[3])
    c.px(12, 41, yel[5])

    # Brass tether tie-rings on cart rim
    for tx in (9, 16, 23):
        c.px(tx, 24, yel[5])

    # Taut tether strings (drawn BEFORE foreground balloons so knots sit cleanly on top)
    tethers = [
        (9, 23, 8, 15, cre[4]),
        (9, 23, 7, 20, cre[5]),
        (16, 23, 15, 11, cre[5]),
        (16, 23, 15, 18, whi[5]),
        (23, 23, 23, 14, cre[4]),
        (23, 23, 24, 20, cre[5]),
    ]
    for x0, y0, x1, y1, col in tethers:
        c.line(x0, y0, x1, y1, col)

    # Helper for glowing pastel balloons (back-to-front painter's order)
    def draw_balloon(
        cx: int,
        cy: int,
        rx: float,
        ry: float,
        rmp: list[tuple[int, int, int, int]],
        spec: tuple[int, int, int, int],
    ) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(c.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(c.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.74:
                        col = rmp[1] if (dx < 0 and dy < 0) else rmp[0]
                    else:
                        lt = -dx * 0.55 - dy * 0.65
                        if lt > 0.28:
                            col = rmp[-1]
                        elif lt > -0.15:
                            col = rmp[-2]
                        else:
                            col = rmp[max(2, len(rmp) - 3)]
                    c.px(x, y, col)
        # Specular shine window (top-left) + bottom knot
        c.px(cx - int(rx * 0.4), cy - int(ry * 0.4), spec)
        c.px(cx - int(rx * 0.4), cy - int(ry * 0.4) + 1, spec)
        ky = int(cy + ry) + 1
        c.px(cx, ky, rmp[2])
        c.px(cx - 1, ky, rmp[3])

    # Back tier balloons
    draw_balloon(9, 10, 4.0, 4.8, blu, cwh[5])
    draw_balloon(23, 9, 4.0, 4.8, tea, cwh[5])
    draw_balloon(16, 6, 4.3, 5.1, yel, whi[6])
    # Front tier balloons
    draw_balloon(7, 16, 3.7, 4.3, pnk, whi[6])
    draw_balloon(24, 16, 3.7, 4.3, grn, whi[6])
    draw_balloon(15, 14, 3.9, 4.6, org, whi[6])

    # Floating iridescent soap bubbles & magical sparkles around balloons
    for bx, by in ((3, 8), (28, 5), (28, 21)):
        c.frame(bx, by, bx + 2, by + 2, gls[5])
        c.px(bx, by, whi[6])
        c.px(bx + 2, by + 2, pnk[4])
    draw_star_glint(c, 4, 21, whi[6], tea[5])
    draw_star_glint(c, 21, 2, whi[6], yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-jk-puppet-th (3x3 = 48x48, Class A)
# Velvet-curtained miniature wooden puppet theater with painted dragon and
# knight marionettes.
# ---------------------------------------------------------------------------
def make_jk_puppet_th() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    nav = R["navy"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    fol = R["foliage"]
    grn = R["green"]
    blu = R["blue"]
    stl = R["steel"]
    cre = R["cream"]
    whi = R["white"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 45, 46, asp[0])
    c.hline(7, 44, 47, asp[1])

    # Top 3/4 Fly-Loft Canopy & Marionette Rigging Bridge (x=4..43, y=5..14 -> 10px top plane!)
    c.rect(4, 5, 43, 14, dkw[0])
    # Striped velvet & mahogany roof planks across 3/4 canopy
    for rx in range(5, 43):
        band = ((rx - 5) // 4) % 2
        rcol = mpl[3] if band == 0 else wod[4]
        c.vline(rx, 6, 13, rcol)
        c.px(rx, 6, mpl[4] if band == 0 else ced[5])
    c.frame(5, 6, 42, 13, yel[3])

    # Recessed 3/4 marionette rigging slot on top roof showing gears & control crossbars
    c.rect(12, 8, 35, 11, dkw[0])
    c.hline(12, 35, 11, wod[5])
    # Left dragon rigging crossbar & brass wheel
    c.hline(15, 20, 9, ced[5])
    c.vline(17, 8, 10, ced[6])
    c.px(14, 9, yel[4])
    # Right knight rigging crossbar & brass wheel
    c.hline(27, 32, 9, ced[5])
    c.vline(30, 8, 10, ced[6])
    c.px(33, 9, yel[4])

    # Ornate Gilded Proscenium Crest & Ruby Shield (x=17..30, y=1..6 & front frieze y=13..15)
    c.hline(3, 44, 13, yel[4])
    c.hline(3, 44, 14, yel[2])
    c.rect(18, 2, 29, 6, yel[2])
    c.rect(19, 3, 28, 5, yel[4])
    c.hline(21, 26, 1, yel[5])
    c.rect(22, 3, 25, 5, red[3])  # center ruby cabochon
    c.px(22, 3, red[5])
    # Side brass finials on roof corners
    for fx in (4, 43):
        c.vline(fx, 3, 5, yel[4])
        c.px(fx, 2, yel[5])

    # Proscenium Stage Box (x=4..43, y=15..31)
    # Carved wooden side columns with gilded fluting
    c.rect(4, 15, 6, 31, dkw[1])
    c.vline(5, 15, 31, yel[3])
    c.rect(41, 15, 43, 31, dkw[0])
    c.vline(42, 15, 31, yel[2])

    # Painted Midnight Starry Backdrop (x=7..40, y=15..27)
    c.rect(7, 15, 40, 27, nav[0])
    c.rect(13, 18, 34, 26, nav[1])
    # Painted distant castle turret silhouette on backdrop
    c.rect(22, 21, 25, 26, ink[2])
    c.px(22, 20, ink[2])
    c.px(25, 20, ink[2])
    c.px(23, 23, yel[3])
    # Painted stars & crescent moon on backdrop
    for sx, sy in ((15, 19), (19, 21), (27, 19), (32, 20), (20, 24)):
        c.px(sx, sy, yel[5])
    c.px(29, 19, cre[6])
    c.px(30, 20, cre[5])

    # Visible 3/4 Wooden Stage Floorboards (x=7..40, y=27..31)
    c.rect(7, 27, 40, 31, flw[3])
    c.hline(7, 40, 27, flw[2])
    c.hline(7, 40, 29, flw[4])
    c.hline(7, 40, 30, flw[5])
    for px in range(10, 40, 6):
        c.vline(px, 27, 30, flw[2])

    # Marionette 1 (Left, x=14..23, y=19..29): Painted Emerald Toy Dragon!
    # Control strings from fly-loft
    c.vline(16, 18, 22, cre[3])
    c.vline(19, 18, 21, cre[3])
    # Dragon body, wings, tail & horned head
    c.px(14, 27, fol[3])          # curled tail tip
    c.px(15, 28, fol[4])
    c.rect(16, 24, 19, 28, fol[3])
    c.vline(17, 24, 28, fol[5])   # sunlit belly/scale ridge
    c.px(16, 29, fol[2])          # dragon feet on stage
    c.px(19, 29, fol[2])
    # Bat-like painted green wing
    c.line(15, 22, 17, 24, grn[4])
    c.line(14, 23, 16, 25, grn[3])
    c.px(15, 21, yel[4])
    # Horned dragon head facing right (x=18..21, y=21..23)
    c.rect(18, 21, 21, 23, fol[4])
    c.px(18, 20, yel[4])          # horn
    c.px(19, 22, yel[5])          # glowing eye
    # Painted wooden flame puff cutout (x=22..24, y=22..23)
    c.hline(22, 24, 22, org[4])
    c.px(23, 22, yel[5])
    c.px(22, 23, red[4])
    c.px(24, 23, yel[5])

    # Marionette 2 (Right, x=26..33, y=19..29): Painted Silver Toy Knight!
    c.vline(29, 18, 21, cre[3])
    c.vline(31, 18, 23, cre[3])
    # Red feather plume & shining steel helmet
    c.hline(30, 32, 20, red[4])
    c.px(32, 19, red[5])
    c.rect(29, 21, 31, 23, stl[4])
    c.px(29, 21, whi[6])          # visor gleam
    c.px(29, 22, ink[0])          # visor slit
    # Armored torso & legs
    c.rect(29, 24, 31, 27, stl[3])
    c.vline(29, 24, 27, stl[5])
    c.px(29, 28, stl[2])
    c.px(29, 29, dkw[2])
    c.px(31, 28, stl[2])
    c.px(31, 29, dkw[2])
    # Royal blue shield with gold cross + miniature wooden lance
    c.rect(27, 24, 28, 26, blu[3])
    c.px(27, 25, yel[5])
    c.hline(25, 29, 25, ced[5])   # lance pointed at dragon!
    c.px(25, 25, stl[6])

    # Rich Velvet Proscenium Curtains (drawn over backdrop edges & stage corners)
    # Left velvet drape (x=7..13, y=16..30)
    for cx_i, r_idx in ((7, 1), (8, 3), (9, 4), (10, 2), (11, 3), (12, 1)):
        max_y = 30 if cx_i <= 10 else (26 if cx_i == 11 else 22)
        c.vline(cx_i, 16, max_y, red[r_idx])
    c.hline(7, 11, 24, yel[4])    # gold braided curtain tie-back
    c.px(11, 25, yel[5])
    # Right velvet drape (x=35..40, y=16..30)
    for cx_i, r_idx in ((40, 0), (39, 2), (38, 3), (37, 1), (36, 2), (35, 1)):
        max_y = 30 if cx_i >= 37 else (26 if cx_i == 36 else 22)
        c.vline(cx_i, 16, max_y, red[r_idx])
    c.hline(37, 40, 24, yel[4])
    c.px(36, 25, yel[5])

    # Top Scalloped Velvet Valance + Gold Fringe (x=7..40, y=15..18)
    for vx in range(7, 41):
        sway = ((vx - 7) % 6)
        v_bot = 17 if sway in (0, 5) else 18
        c.vline(vx, 15, v_bot - 1, red[3 if sway in (1, 2) else 2])
        c.px(vx, v_bot, yel[4 if vx % 2 == 0 else 3])

    # Brass Footlight Shells along front stage apron (y=31)
    c.hline(4, 43, 31, dkw[2])
    for lx in (11, 18, 24, 30, 36):
        c.px(lx, 31, yel[5])
        c.px(lx + 1, 31, org[4])

    # Lower Clockwork Cabinet Base (x=3..44, y=32..45)
    c.hline(3, 44, 32, ced[5])    # projecting stage apron molding
    c.hline(3, 44, 33, wod[2])
    c.rect(4, 34, 43, 43, dkw[1])
    c.vline(5, 34, 42, wod[4])
    c.vline(42, 34, 42, wod[2])

    # Side crimson/gold theatrical panels
    for px0, px1 in ((7, 16), (31, 40)):
        c.rect(px0, 35, px1, 41, mpl[2])
        c.frame(px0, 35, px1, 41, yel[3])
        mx = (px0 + px1) // 2
        c.px(mx, 38, yel[5])
        c.px(mx - 1, 38, yel[4])
        c.px(mx + 1, 38, yel[4])

    # Center clockwork gear window (x=18..29, y=35..41)
    c.rect(18, 35, 29, 41, ink[0])
    c.frame(18, 35, 29, 41, yel[4])
    # Interlocking miniature brass gears inside window
    c.ellipse(22, 38, 1.8, 1.8, yel[4])
    c.px(22, 38, ink[1])
    c.ellipse(26, 39, 1.5, 1.5, org[4])
    c.px(26, 39, yel[5])

    # Side brass winding hand-crank protruding on right (x=44..46, y=36..39)
    c.hline(44, 45, 38, yel[4])
    c.vline(45, 36, 38, yel[3])
    c.px(46, 36, ced[5])

    # Carved bracket feet (y=43..45)
    c.hline(4, 43, 43, wod[3])
    for fx0, fx1 in ((4, 9), (21, 26), (38, 43)):
        c.rect(fx0, 44, fx1, 45, dkw[1])
        c.hline(fx0 + 1, fx1 - 1, 44, wod[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-jk-mask-rack (2x2 = 32x32, Class A)
# Spinning shop stand hung with whimsical masks, fake spectacles, and trick
# top hats.
# ---------------------------------------------------------------------------
def make_jk_mask_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    tea = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    whi = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under tripod base
    c.rect(7, 28, 26, 29, asp[0])
    c.hline(9, 25, 30, asp[1])

    # 3/4 Cross-Footed Mahogany & Brass Carousel Pedestal (x=7..24, y=25..29)
    c.rect(14, 24, 17, 27, yel[3])     # brass hub collar
    c.vline(15, 24, 27, yel[5])
    # Left & right splayed wooden feet
    c.line(14, 26, 8, 28, wod[4])
    c.line(14, 27, 8, 29, dkw[2])
    c.px(7, 29, yel[4])
    c.line(17, 26, 23, 28, wod[3])
    c.line(17, 27, 23, 29, dkw[1])
    c.px(24, 29, yel[3])
    # Front & back 3/4 perspective legs
    c.rect(14, 27, 17, 29, dkw[2])
    c.px(15, 28, wod[4])
    c.px(15, 29, yel[4])

    # Central Brass Revolving Spindle (x=15..16, y=8..24)
    c.vline(15, 8, 24, yel[5])
    c.vline(16, 8, 24, yel[2])
    c.px(15, 7, yel[5])

    # 3/4 Elliptical Brass Carousel Wire Rings
    c.hline(6, 25, 11, yel[3])
    c.hline(8, 23, 10, yel[2])
    c.hline(7, 24, 19, yel[3])
    c.hline(9, 22, 18, yel[2])

    # TOP TIER (y=1..10): Pair of Tilted Trick Magician Top Hats (with 3/4 oval tops!)
    # Left Trick Top Hat (x=5..14, y=1..10): Royal purple hat with rabbit ears peeking out!
    # Bunny ears popping out of crown (x=8..12, y=1..4)
    c.vline(8, 1, 4, whi[6])
    c.vline(9, 2, 4, pnk[4])
    c.vline(11, 1, 4, whi[5])
    c.vline(12, 2, 4, pnk[3])
    # Hat crown & 3/4 brim
    c.hline(7, 13, 4, nav[4])          # visible 3/4 crown top plane
    c.rect(7, 5, 13, 8, nav[2])
    c.vline(8, 5, 8, nav[4])
    c.hline(7, 13, 8, yel[4])          # gold satin hatband
    c.hline(5, 14, 9, nav[3])          # wide curved brim
    c.hline(6, 13, 10, nav[1])

    # Right Trick Top Hat (x=17..26, y=2..9): Festive crimson-and-orange striped top hat
    c.hline(18, 24, 3, red[4])         # visible 3/4 crown top plane
    c.rect(18, 4, 24, 7, red[2])
    c.vline(19, 4, 7, org[4])
    c.vline(21, 4, 7, red[4])
    c.vline(23, 4, 7, org[3])
    c.hline(18, 24, 7, yel[4])         # gold hatband
    c.px(21, 7, yel[5])                # star buckle
    c.hline(17, 26, 8, red[3])         # brim
    c.hline(18, 25, 9, red[1])

    # MIDDLE TIER (y=12..18): Whimsical Disguise Masks hung from upper carousel ring
    # Left Mask (x=4..10, y=12..17): Emerald Goblin Mask with pointed ears
    c.px(4, 13, fol[4])                # pointed left ear
    c.px(10, 13, fol[2])               # pointed right ear
    c.rect(5, 12, 9, 16, fol[3])
    c.hline(5, 9, 12, fol[5])
    c.px(6, 14, yel[5])                # glowing goblin eyes
    c.px(8, 14, yel[5])
    c.vline(7, 15, 17, fol[4])         # long hooked goblin nose
    c.px(7, 17, fol[2])

    # Center Mask (x=12..19, y=12..17): Gilded Owl / Sun Masquerade Mask
    c.rect(12, 13, 19, 16, yel[4])
    c.hline(13, 18, 12, org[4])        # scalloped sun-ray brow
    c.px(12, 12, yel[5])
    c.px(19, 12, yel[5])
    c.px(14, 14, ink[0])               # eye cutouts
    c.px(17, 14, ink[0])
    c.vline(15, 15, 17, org[3])        # curved beak
    c.px(16, 16, yel[5])

    # Right Mask (x=21..27, y=12..17): Berry-Pink & Teal Feathered Domino Mask
    c.px(26, 11, tea[5])               # teal feather plume
    c.px(27, 12, tea[4])
    c.rect(21, 13, 27, 16, pnk[3])
    c.hline(21, 26, 13, pnk[5])
    c.px(22, 14, ink[0])               # eye slits
    c.px(25, 14, ink[0])
    c.hline(22, 26, 16, pnk[1])

    # LOWER TIER (y=20..24): Fake Novelty Spectacles hung from lower carousel ring
    # Left-Front (x=5..13, y=20..24): Classic Groucho Glasses + Big Pink Nose + Mustache!
    c.frame(5, 20, 8, 22, yel[4])
    c.px(6, 21, gls[5])
    c.frame(10, 20, 13, 22, yel[4])
    c.px(11, 21, gls[5])
    c.rect(8, 21, 10, 23, pnk[4])      # comical bulbous fake nose
    c.px(9, 21, pnk[5])
    c.hline(6, 12, 24, dkw[2])         # bushy fake mustache!
    c.hline(7, 11, 23, wod[2])

    # Right-Front (x=18..26, y=20..23): Sparkling Star-Frame Wizard Glasses
    for gx in (18, 23):
        c.rect(gx, 20, gx + 3, 22, tea[4])
        c.px(gx, 19, pnk[4])           # star frame tips
        c.px(gx + 3, 19, yel[5])
        c.px(gx + 1, 21, cwh[5])       # lens shine
        c.px(gx + 2, 21, gls[4])
    c.px(22, 21, yel[5])               # nose bridge

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-jk-dung-bin (2x2 = 32x32, Class A)
# Bright painted crate overflowing with round trick smoke pellets and striped
# gag packets.
# ---------------------------------------------------------------------------
def make_jk_dung_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    mos = R["moss"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 29, 29, asp[0])
    c.hline(6, 28, 30, asp[1])

    # Open 3/4 Bargain Crate Rim & Deep Top Opening (x=3..28, y=7..17 -> 11px top plane!)
    c.rect(3, 7, 28, 17, ink[0])
    c.rect(4, 8, 27, 16, nav[1])       # dark purple bin interior
    # Painted bright orange & purple 3/4 rim planks
    c.hline(3, 28, 7, org[4])          # back top rail
    c.hline(4, 27, 8, org[2])
    c.vline(3, 7, 17, org[4])          # left side top rail
    c.vline(4, 8, 16, org[3])
    c.vline(27, 8, 16, org[2])         # right side top rail
    c.vline(28, 7, 17, org[1])

    # Overflowing Merchandise Mounded Inside & Above the 3/4 Top Opening (y=2..16)!
    # Striped diagonal gag powder packets sticking out at back-right (x=19..26, y=4..12)
    for px0, r1, r2 in ((19, red, yel), (23, nav, org)):
        c.rect(px0, 5, px0 + 3, 12, r1[3])
        c.hline(px0, px0 + 3, 5, r2[5])
        c.hline(px0, px0 + 3, 7, r2[4])
        c.hline(px0, px0 + 3, 9, r2[4])
        c.vline(px0 + 3, 5, 12, r1[1])

    # Round Trick Smoke Pellets / Dungbombs heaped on left & center (x=5..18, y=5..15)
    pellets = [
        (8, 9, 2.3, stl, cwh[5]),
        (13, 8, 2.4, mos, yel[5]),
        (17, 10, 2.2, nav, cwh[5]),
        (7, 13, 2.3, mos, grn[5]),
        (11, 13, 2.4, ink + [nav[2], nav[3]], cwh[5]),
        (16, 14, 2.3, stl, yel[5]),
    ]
    for cx, cy, rad, rmp, spc in pellets:
        draw_shaded_orb(c, cx, cy, rad, rmp, spc)
        # Tiny twisted yellow rope fuse on top of pellet
        c.px(cx, int(cy - rad), yel[4])
        c.px(cx + 1, int(cy - rad) - 1, yel[5])

    # Playful curly green & pink aroma/smoke wisps rising above pellets (y=1..5)
    c.px(8, 4, grn[4])
    c.px(7, 3, grn[5])
    c.px(8, 2, grn[4])
    c.px(14, 4, pnk[4])
    c.px(15, 3, pnk[5])
    c.px(14, 1, pnk[4])

    # Bright Pink Rubber Whoopee Cushions on front-right of bin (x=19..26, y=10..15)
    c.ellipse(21, 12, 2.6, 1.8, pnk[3])
    c.px(20, 11, pnk[5])
    c.hline(23, 24, 12, pnk[4])        # whoopee cushion nozzle!
    c.ellipse(23, 14, 2.6, 1.7, red[3])
    c.px(22, 13, red[5])
    c.hline(25, 26, 14, red[4])

    # Front rim lip of 3/4 crate (y=16..17)
    c.hline(3, 28, 16, org[5])
    c.hline(3, 28, 17, org[2])

    # Front Crate Elevation (x=3..28, y=18..28): Painted teal slats + hazard stripes + SALE sign
    c.rect(3, 18, 28, 27, tea[0])
    c.rect(4, 18, 27, 26, tea[3])
    # Horizontal crate plank seams & wood highlights
    c.hline(4, 27, 18, tea[4])
    c.hline(4, 27, 21, tea[1])
    c.hline(4, 27, 22, tea[4])
    c.hline(4, 27, 25, tea[1])
    # Orangecorner posts & iron L-brackets
    c.rect(3, 18, 5, 27, org[3])
    c.vline(4, 18, 27, org[4])
    c.rect(26, 18, 28, 27, org[2])
    for by in (18, 26):
        c.hline(3, 6, by, stl[4])
        c.hline(25, 28, by, stl[3])
    # Diagonal yellow/orange hazard stripe band along bottom slat (y=26..27)
    for hx in range(6, 26):
        c.px(hx, 26, yel[4] if (hx % 4) < 2 else org[3])
        c.px(hx, 27, yel[2] if (hx % 4) < 2 else ink[0])

    # Jaunty Cream Bargain Placard ("SALE ★") tacked onto front (x=8..23, y=19..25)
    c.rect(8, 19, 23, 25, wod[2])
    c.rect(9, 20, 22, 24, cre[5])
    c.hline(9, 22, 20, cre[6])
    c.px(9, 20, stl[4])                # corner tacks
    c.px(22, 20, stl[4])
    # Bold pixel "SALE!" lettering strokes & gold star
    c.rect(10, 21, 11, 23, red[3])
    c.rect(13, 21, 14, 23, red[4])
    c.vline(16, 21, 23, red[3])
    c.px(17, 23, red[3])
    # Gold discount star badge on right of placard
    c.rect(19, 21, 21, 23, yel[4])
    c.px(20, 22, whi[6])

    # Crate skids (y=28)
    c.rect(4, 28, 8, 28, wod[2])
    c.rect(23, 28, 27, 28, wod[1])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-jk-music-box (2x2 = 32x32, Class A)
# Glass-front novelty display case holding gilded music boxes, dice, and
# floating cards.
# ---------------------------------------------------------------------------
def make_jk_music_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nav = R["navy"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    tea = R["teal"]
    pnk = R["pink"]
    gls = R["glass"]
    whi = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[1])

    # 3/4 Top Glass-and-Mahogany Showcase Deck (x=2..29, y=6..14 -> 9px deep top plane!)
    c.rect(2, 6, 29, 14, dkw[1])
    c.rect(3, 7, 28, 13, wod[4])
    # Inset beveled top glass panel
    c.rect(5, 8, 26, 12, gls[3])
    c.hline(5, 26, 8, gls[5])
    c.line(15, 8, 19, 12, gls[6])      # top glass specular streak
    # Brass corner L-brackets on top frame
    for bx, by in ((3, 7), (27, 7), (3, 13), (27, 13)):
        c.px(bx, by, yel[5])
    c.hline(2, 29, 13, wod[5])
    c.hline(2, 29, 14, dkw[2])

    # Top Item 1 (left, x=3..14, y=2..12): Open Gilded Wind-Up Music Box!
    # Brass T-key protruding left (x=3..5, y=9..11)
    c.hline(4, 5, 10, yel[4])
    c.vline(3, 9, 11, yel[5])
    # Crimson velvet & gilded music box body (x=6..14, y=8..12)
    c.rect(6, 8, 14, 12, mpl[2])
    c.frame(6, 8, 14, 12, yel[4])
    c.hline(7, 13, 9, yel[5])          # gleaming brass comb & pinned cylinder!
    # Open tilted gilded lid behind (x=6..13, y=2..7)
    c.rect(6, 2, 13, 7, yel[3])
    c.rect(7, 3, 12, 6, mpl[3])
    c.hline(6, 13, 2, yel[5])
    # Miniature spinning figurine dancing inside music box (x=9..10, y=5..8)
    c.px(10, 5, yel[5])                # tiny crown/star
    c.px(10, 6, whi[6])
    c.hline(9, 11, 7, pnk[4])          # tutu / cape
    c.px(10, 8, whi[5])

    # Top Item 2 (right, x=18..26, y=6..12): Pair of Trick Wizard Dice
    # Ivory die (x=18..22, y=6..10)
    c.rect(18, 6, 22, 10, whi[3])
    c.hline(18, 21, 6, whi[6])         # top face of die
    c.rect(18, 7, 21, 10, whi[5])
    c.px(19, 8, red[3])                # red pips
    c.px(21, 10, red[3])
    c.px(20, 6, red[4])
    # Ruby trick die (x=22..26, y=8..12)
    c.rect(22, 8, 26, 12, red[2])
    c.hline(22, 25, 8, red[4])
    c.rect(22, 9, 25, 12, red[3])
    c.px(23, 10, yel[5])               # gold pips
    c.px(25, 11, yel[5])
    c.px(24, 8, yel[5])

    # Front Glass Vitrine Showcase (x=3..28, y=15..26)
    c.rect(3, 15, 28, 26, dkw[1])
    c.vline(4, 15, 26, wod[4])         # left mahogany mullion
    c.vline(27, 15, 26, wod[2])        # right mahogany mullion
    # Illuminated dark-glass & royal-velvet interior (x=5..26, y=15..25)
    c.rect(5, 15, 26, 23, gls[1])
    c.hline(5, 26, 15, gls[0])         # interior overhang shadow
    c.rect(5, 24, 26, 25, mpl[3])      # crimson velvet interior floor
    c.hline(5, 26, 24, mpl[4])

    # Interior Left (x=6..12, y=18..24): Gilded Teal Carousel Music Box
    c.rect(7, 20, 12, 24, tea[3])
    c.vline(7, 20, 24, tea[4])
    c.hline(7, 12, 20, yel[4])
    c.hline(8, 11, 19, yel[4])         # domed gold lid
    c.px(9, 18, yel[5])
    c.px(9, 22, yel[5])

    # Interior Center-Right (x=14..25, y=16..24): Floating Enchanted Playing Cards!
    cards = [
        (14, 19, red[3]),              # Heart card hovering left
        (18, 16, nav[2]),              # Spade card hovering high center
        (22, 18, red[4]),              # Diamond card hovering right
    ]
    for cx_i, cy_i, pip_col in cards:
        c.rect(cx_i, cy_i, cx_i + 2, cy_i + 3, whi[6])
        c.vline(cx_i + 2, cy_i, cy_i + 3, whi[4])
        c.px(cx_i + 1, cy_i + 1, pip_col)
        c.px(cx_i + 1, cy_i + 2, pip_col)
    # Magical cyan & gold levitation sparkles beneath floating cards
    for sx, sy, sc in ((15, 24, tea[5]), (19, 21, yel[5]), (20, 23, tea[4]), (23, 23, yel[5])):
        c.px(sx, sy, sc)

    # Front Glass Window Bevel & Diagonal Specular Reflection Streaks
    c.frame(5, 15, 26, 25, gls[4])
    c.line(6, 17, 9, 20, cwh[5])
    c.line(7, 19, 9, 21, gls[5])
    c.line(23, 21, 25, 23, gls[6])

    # Carved Mahogany Plinth & Brass Claw Feet (y=26..29)
    c.hline(3, 28, 26, wod[4])
    c.hline(2, 29, 27, dkw[2])
    c.rect(3, 28, 6, 29, yel[3])
    c.px(4, 28, yel[5])
    c.rect(25, 28, 28, 29, yel[2])
    c.px(26, 28, yel[4])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-jk-jester-st (2x3 = 32x48, Class A)
# Whimsical painted wooden jester statue juggling glowing spheres outside a
# joke shop.
# ---------------------------------------------------------------------------
def make_jk_jester_st() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    tea = R["teal"]
    pnk = R["pink"]
    kin = R["kinari"]
    stn = R["stone"]
    whi = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 44, 28, 46, asp[0])
    c.hline(8, 27, 47, asp[1])

    # Octagonal 3/4 Painted Wood-and-Stone Plinth (x=5..26, y=35..45)
    # Visible 3/4 octagonal top deck (y=35..39)
    c.hline(8, 23, 35, stn[2])
    c.hline(7, 24, 36, stn[5])
    c.rect(6, 37, 25, 38, stn[4])
    c.hline(7, 24, 39, yel[4])         # gilded front rim of pedestal top
    # Faceted front elevation of pedestal (y=40..45)
    c.rect(6, 40, 9, 43, stn[4])       # sunlit left angled facet
    c.vline(6, 40, 43, stn[1])
    c.rect(10, 40, 21, 43, nav[2])     # royal purple center plaque
    c.frame(10, 40, 21, 43, yel[3])
    c.px(15, 41, yel[5])               # gold star emblem on plaque
    c.px(16, 42, yel[4])
    c.rect(22, 40, 25, 43, stn[2])     # shaded right angled facet
    c.vline(25, 40, 43, stn[0])
    # Molded base step (y=44..45)
    c.hline(5, 26, 44, stn[4])
    c.hline(5, 26, 45, stn[1])

    # Carved Wooden Jester-Wizard Statue (y=7..37)
    # Curled-toe Harlequin Jester Boots standing on pedestal 3/4 deck (y=34..37)
    # Left boot (crimson + gold toe bell)
    c.rect(11, 35, 14, 37, red[2])
    c.hline(9, 13, 36, red[4])
    c.px(8, 35, red[4])                # curled toe
    c.px(8, 34, yel[5])                # toe bell!
    # Right boot (royal purple + gold toe bell)
    c.rect(17, 35, 20, 37, nav[2])
    c.hline(18, 22, 36, nav[3])
    c.px(23, 35, nav[4])               # curled toe
    c.px(23, 34, yel[5])               # toe bell!

    # Striped Hose Legs (y=32..35)
    for ly in range(32, 35):
        c.rect(12, ly, 14, ly, yel[4] if ly % 2 == 0 else red[3])
        c.rect(17, ly, 19, ly, org[4] if ly % 2 == 0 else nav[3])

    # Split Two-Tone Harlequin Wizard Tunic & Dagged Hem (x=10..21, y=21..32)
    # Left half: crimson & orange diamonds
    c.rect(10, 21, 15, 30, red[3])
    c.vline(11, 21, 30, red[4])
    c.px(12, 24, org[5])
    c.px(13, 25, org[4])
    c.px(12, 26, org[4])
    # Right half: royal purple-indigo with gold stars
    c.rect(16, 21, 21, 30, nav[2])
    c.vline(21, 21, 30, nav[0])
    c.px(18, 24, yel[5])
    c.px(19, 27, yel[4])
    # Cinched Gold Wizard Belt & Buckle (y=28..29)
    c.hline(10, 21, 28, yel[4])
    c.rect(15, 28, 16, 29, yel[5])
    # Zig-zag dagged tunic points at y=31..32
    for px_i, pcol in ((10, red[3]), (13, red[4]), (16, nav[3]), (19, nav[2]), (21, nav[1])):
        c.px(px_i, 31, pcol)
        c.px(px_i, 32, yel[4])

    # Outstretched Carved Juggling Arms (x=4..10 and x=21..27, y=17..24)
    # Left arm (purple puff sleeve & carved wooden hand tossing upward)
    c.rect(7, 20, 10, 23, nav[3])
    c.hline(7, 10, 20, nav[4])
    c.rect(5, 18, 7, 21, nav[4])
    c.rect(4, 16, 6, 18, kin[4])       # open wooden palm
    c.px(4, 16, kin[5])
    # Right arm (orange/gold puff sleeve & carved wooden hand catching)
    c.rect(21, 20, 24, 23, org[3])
    c.hline(21, 24, 20, org[4])
    c.rect(24, 18, 26, 21, org[3])
    c.rect(25, 16, 27, 18, kin[3])     # open wooden palm
    c.px(26, 16, kin[4])

    # Golden Scalloped Jester Collar Ruff (x=9..22, y=19..21)
    c.hline(10, 21, 19, yel[5])
    for rx in (9, 12, 15, 18, 21):
        c.px(rx, 20, yel[4])
        c.px(rx + 1, 21, yel[5])

    # Carved Painted Wooden Face (x=12..19, y=13..18)
    c.rect(12, 13, 19, 18, kin[3])
    c.rect(13, 13, 17, 17, kin[4])
    c.vline(13, 14, 16, kin[5])        # top-left wood sheen
    c.px(14, 15, ink[0])               # twinkling eyes
    c.px(17, 15, ink[0])
    c.px(13, 16, pnk[4])               # painted rosy jester cheeks
    c.px(18, 16, pnk[3])
    c.hline(14, 17, 17, red[4])        # jolly painted grin
    c.px(15, 18, wod[3])               # carved wooden goatee chin

    # Three-Horned Jester-Wizard Fool's Cap (y=7..13)
    c.hline(11, 20, 12, yel[4])        # golden brow band
    c.hline(12, 19, 11, nav[3])
    # Left drooping crimson horn + gold jingle bell
    c.rect(8, 10, 12, 12, red[3])
    c.hline(7, 11, 9, red[4])
    c.px(6, 10, red[3])
    c.px(6, 11, yel[5])
    # Center tall indigo-purple wizard peak + gold bell
    c.rect(13, 8, 18, 11, nav[3])
    c.hline(14, 17, 7, nav[4])
    c.px(16, 6, yel[5])
    # Right drooping emerald-teal horn + gold jingle bell
    c.rect(19, 10, 23, 12, tea[3])
    c.hline(20, 24, 9, tea[4])
    c.px(25, 10, tea[2])
    c.px(25, 11, yel[5])

    # Overhead Arc of 4 Glowing Juggled Magical Spheres (y=1..13)!
    draw_shaded_orb(c, 5, 10, 2.2, org, whi[6])
    draw_shaded_orb(c, 10, 4, 2.3, pnk, whi[6])
    draw_shaded_orb(c, 21, 4, 2.3, tea, cwh[5])
    draw_shaded_orb(c, 26, 10, 2.2, yel, whi[6])

    # Dotted magical sparkle trail along the juggling arc
    for sx, sy, sc in (
        (6, 6, yel[5]), (15, 2, whi[6]), (16, 3, yel[5]),
        (25, 6, tea[5]), (4, 13, org[5]), (27, 13, yel[5]),
    ):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-jk-bunting (4x1 = 64x16, Class A, hang=true)
# Festive overhead string of purple, orange, and gold triangular cloth pennants.
# Mounts cleanly on wall (hang=true).
# ---------------------------------------------------------------------------
def make_jk_bunting() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    ink = R["ink"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    pnk = R["pink"]
    cre = R["cream"]

    # Helper for catenary rope y(x) across two graceful spans: x=2..31 and x=32..61
    def rope_y(x: int) -> int:
        if x <= 31:
            t = (x - 16.5) / 14.5
        else:
            t = (x - 46.5) / 14.5
        return int(round(5.2 - 3.2 * (t * t)))

    # 10 Triangular Cloth Pennants (5 per span, drawn before cord & wall brackets)
    pennants = [
        (5, nav, yel[5]),
        (10, org, cre[6]),
        (15, yel, red[4]),
        (20, red, yel[5]),
        (25, tea, cre[6]),
        (35, org, yel[5]),
        (40, nav, yel[5]),
        (45, yel, nav[3]),
        (50, pnk, cre[6]),
        (55, tea, yel[5]),
    ]
    for x0, rmp, motif_col in pennants:
        y_top = rope_y(x0 + 2)
        height = 8 if x0 in (15, 45) else 7
        # 1px subtle wall-cast drop shadow offset (x+1, y+1) — no ground puddle!
        for dy in range(1, height + 1):
            half = max(0, 2 - (dy - 1) // 3)
            cx = x0 + 2
            for fx in range(cx - half, cx + half + 1):
                c.px(fx + 1, y_top + dy + 1, ink[0])

        # Pennant cloth body (5px wide at top tapering cleanly to crisp 1px tip)
        cx = x0 + 2
        for dy in range(1, height + 1):
            if dy <= 2:
                x_l, x_r = cx - 2, cx + 2
            elif dy <= 5:
                x_l, x_r = cx - 1, cx + 1
            else:
                x_l, x_r = cx, cx
            for fx in range(x_l, x_r + 1):
                if fx == x_l and x_l < x_r:
                    col = rmp[4]       # sunlit left cloth fold
                elif fx == x_r and x_l < x_r:
                    col = rmp[1]       # shaded right cloth edge
                elif dy == height:
                    col = rmp[2]
                else:
                    col = rmp[3]
                c.px(fx, y_top + dy, col)
        # Stitched header sleeve & festive center star/diamond motif
        c.hline(cx - 2, cx + 2, y_top + 1, rmp[5])
        c.px(cx, y_top + 3, motif_col)
        if height == 8:
            c.px(cx, y_top + 4, motif_col)

    # Braided Gold-and-Cream Suspension Cord + Tiny Gold Tassel Beads Between Flags
    for x in range(3, 61):
        ry = rope_y(x)
        c.px(x, ry + 1, ink[1] if c.get_a(x, ry + 1) == 0 else yel[2])
        c.px(x, ry, yel[4] if x % 2 == 0 else cre[5])
    for bx in (9, 14, 19, 24, 39, 44, 49, 54):
        by = rope_y(bx)
        c.px(bx, by + 1, yel[5])
        c.px(bx, by + 2, org[4])

    # Clean Wall-Mounting Brass Rosettes & Ribbon Tails at Left (x=1..3), Center (x=31..32), Right (x=60..62)
    for rx, ribbon_rmp in ((2, pnk), (31, red), (61, pnk)):
        # Brass wall plate
        c.rect(rx - 1, 1, rx + 1, 3, yel[2])
        c.px(rx - 1, 1, yel[5])
        c.px(rx, 2, yel[4])
        # Festive ribbon bow & hanging tails beneath wall hook
        c.px(rx - 1, 4, ribbon_rmp[4])
        c.px(rx + 1, 4, ribbon_rmp[3])
        c.px(rx, 4, yel[5])
        c.vline(rx - 1, 5, 7, ribbon_rmp[4])
        c.vline(rx + 1, 5, 8, ribbon_rmp[2])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-jk-confetti (2x2 = 32x32, Class C, decal=true)
# Walkable decal of bright scattered party confetti and magical sparkle dust.
# Lies completely flat on ground (formClass=C).
# ---------------------------------------------------------------------------
def make_jk_confetti() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    blu = R["blue"]
    cre = R["cream"]
    cwh = R["coolwhite"]

    # 1. Three flat curled serpentine paper party streamers lying on floor
    # Upper-left pink streamer ribbon
    pink_ribbon = [
        (5, 6, pnk[4]), (6, 5, pnk[5]), (7, 5, pnk[5]), (8, 6, pnk[4]),
        (9, 7, pnk[3]), (10, 8, pnk[4]), (11, 8, pnk[5]), (12, 7, pnk[5]),
        (13, 6, pnk[4]), (14, 7, pnk[3]),
    ]
    for rx, ry, col in pink_ribbon:
        c.px(rx, ry + 1, pnk[1])       # 1px flat paper edge thickness
        c.px(rx, ry, col)

    # Lower-right bright pumpkin-orange streamer curl
    orange_ribbon = [
        (18, 22, org[3]), (19, 21, org[4]), (20, 21, org[5]), (21, 22, org[4]),
        (22, 23, org[3]), (23, 24, org[4]), (24, 24, org[5]), (25, 23, org[5]),
        (26, 22, org[4]), (27, 23, org[3]),
    ]
    for rx, ry, col in orange_ribbon:
        c.px(rx, ry + 1, org[1])
        c.px(rx, ry, col)

    # Lower-left enchanted mint-teal streamer curl
    teal_ribbon = [
        (4, 21, tea[4]), (5, 22, tea[5]), (6, 23, tea[4]), (7, 23, tea[3]),
        (8, 22, tea[4]), (9, 21, tea[5]), (10, 22, tea[4]), (11, 23, tea[3]),
    ]
    for rx, ry, col in teal_ribbon:
        c.px(rx, ry + 1, tea[1])
        c.px(rx, ry, col)

    # 2. Tiny spent striped mini party-popper tube lying flat at (20..24, 8..10)
    c.hline(21, 24, 10, ink[0])        # 1px floor contact line
    c.px(24, 9, yel[4])                # popper end tip
    c.px(23, 9, red[4])
    c.px(22, 9, yel[5])
    c.px(21, 9, red[3])
    c.vline(20, 8, 9, ink[1])          # open burst mouth facing left
    c.px(21, 8, red[4])
    c.px(22, 8, yel[5])
    c.px(23, 8, red[4])

    # 3. Scattered foreshortened flat paper confetti chips (2x1 & L-chips with 1px dark under-edge)
    confetti_chips = [
        (4, 12, yel[5], yel[2]),
        (8, 11, nav[4], nav[1]),
        (12, 13, red[4], red[1]),
        (16, 6, org[5], org[2]),
        (18, 11, pnk[5], pnk[2]),
        (15, 15, tea[5], tea[2]),
        (10, 17, yel[5], yel[2]),
        (6, 16, blu[4], blu[1]),
        (22, 15, grn[5], grn[2]),
        (26, 13, pnk[4], pnk[1]),
        (27, 17, yel[5], yel[2]),
        (19, 18, nav[4], nav[1]),
        (14, 21, red[4], red[1]),
        (13, 26, yel[5], yel[2]),
        (7, 27, org[5], org[2]),
        (21, 27, tea[5], tea[2]),
        (26, 6, blu[5], blu[2]),
        (11, 3, grn[5], grn[2]),
    ]
    for cx_i, cy_i, top_c, edge_c in confetti_chips:
        c.px(cx_i, cy_i, top_c)
        c.px(cx_i + 1, cy_i, top_c)
        c.px(cx_i, cy_i + 1, edge_c)

    # 4. Magical sparkle dust motes & flat 4-point star glints
    draw_star_glint(c, 16, 11, cwh[5], yel[5])
    draw_star_glint(c, 16, 25, cwh[5], tea[5])
    motes = [
        (3, 9, yel[5]), (9, 4, cre[6]), (18, 4, tea[5]), (28, 9, yel[5]),
        (24, 12, cre[6]), (13, 10, pnk[5]), (20, 14, yel[5]), (8, 14, tea[5]),
        (4, 18, cre[6]), (12, 19, yel[5]), (17, 20, pnk[5]), (24, 19, cwh[5]),
        (28, 20, tea[5]), (5, 25, yel[5]), (10, 25, pnk[5]), (24, 26, yel[5]),
        (18, 28, cre[6]), (28, 26, pnk[5]),
    ]
    for mx, my, mcol in motes:
        c.px(mx, my, mcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-jk-firework", 3, 3, "Class A", make_jk_firework),
    ("wz-w02-jk-jack-box", 2, 2, "Class A", make_jk_jack_box),
    ("wz-w02-jk-balloon", 2, 3, "Class A", make_jk_balloon),
    ("wz-w02-jk-puppet-th", 3, 3, "Class A", make_jk_puppet_th),
    ("wz-w02-jk-mask-rack", 2, 2, "Class A", make_jk_mask_rack),
    ("wz-w02-jk-dung-bin", 2, 2, "Class A", make_jk_dung_bin),
    ("wz-w02-jk-music-box", 2, 2, "Class A", make_jk_music_box),
    ("wz-w02-jk-jester-st", 2, 3, "Class A", make_jk_jester_st),
    ("wz-w02-jk-bunting", 4, 1, "Class A (hang)", make_jk_bunting),
    ("wz-w02-jk-confetti", 2, 2, "Class C (decal)", make_jk_confetti),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon & Hogsmeade Shops - Batch w02_b05 Joke, Firework & Magic Toy Shop (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
