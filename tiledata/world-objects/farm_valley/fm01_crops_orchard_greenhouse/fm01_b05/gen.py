#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM01 batch fm01_b05.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b05
Title: 농기구·트랙터·관개·퇴비 시설 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_ratio: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        r2_in = inner_ratio * inner_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if r2_in <= d2 <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. fm-w01-eq-tractor (4x3 = 64x48, Class A)
# Cheerful vintage red farm tractor with big ribbed rear tires, steering wheel,
# headlights, silver grille, pan seat, and upright exhaust muffler.
# ---------------------------------------------------------------------------
def make_tractor() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    mpl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    yel = R["yellow"]
    cre = R["cream"]
    cha = R["cha"]
    gls = R["glass"]

    # Soft bottom-right ground contact shadow
    c.ellipse(34.0, 41.5, 25.0, 4.2, asp[1])
    c.ellipse(15.5, 42.0, 9.5, 3.0, asp[0])
    c.ellipse(48.5, 42.0, 12.0, 3.8, asp[0])

    # Far-side rear tire & far-side front tire peeking in 3/4 depth
    c.ellipse(44.0, 17.5, 9.5, 8.5, kur[0])
    c.ellipse(44.0, 17.5, 8.2, 7.2, kur[2])
    for ang_d in range(-150, -25, 22):
        rad = math.radians(ang_d)
        tx = int(round(44.0 + 8.8 * math.cos(rad)))
        ty = int(round(17.5 + 7.8 * math.sin(rad)))
        c.px(tx, ty, kur[3])

    c.ellipse(11.5, 28.5, 5.5, 5.5, kur[0])
    c.ellipse(11.5, 28.5, 4.3, 4.3, kur[2])
    c.ellipse(11.0, 28.5, 2.2, 2.2, yel[3])

    # Far-side headlamp behind nose
    c.rect(4, 15, 6, 18, stl[2])
    c.px(4, 16, gls[6])
    c.px(4, 17, yel[5])

    # Exposed cast-iron engine block, transmission belly & rear axle housing
    c.rect(15, 25, 42, 35, kur[1])
    c.rect(16, 26, 40, 34, stl[2])
    c.hline(17, 38, 27, stl[3])
    c.hline(18, 36, 31, kur[2])
    # Cylinder fins & pipes
    for ex in range(19, 31, 3):
        c.vline(ex, 27, 32, kur[1])
        c.vline(ex + 1, 27, 31, stl[4])
    c.hline(19, 32, 33, cha[5])  # brass fuel line
    # Front axle tie-rod
    c.rect(10, 33, 18, 35, kur[1])
    c.hline(11, 17, 34, stl[3])

    # Rear drawbar hitch on right
    c.rect(57, 31, 61, 34, stl[1])
    c.hline(58, 60, 32, stl[4])
    c.px(60, 31, stl[5])

    # Rounded vintage red engine hood + nose grille (x=6..34, y=13..28)
    # Outer dark-crimson outline
    c.rect(7, 14, 34, 27, mpl[0])
    c.rect(6, 16, 8, 26, mpl[0])
    c.hline(9, 33, 13, mpl[0])

    # Visible 3/4 TOP PLANE of tractor hood (y=14..19 -> broad sunlit curved metal top)
    c.rect(8, 14, 33, 19, mpl[4])
    c.hline(9, 33, 14, red[4])
    c.hline(9, 32, 15, red[5])  # crisp top-left sunlit ridge specular
    c.hline(8, 33, 18, mpl[3])  # center-front hood curve transition
    c.hline(8, 33, 19, aka[6])  # bright 3/4 shoulder bevel highlight
    # Hood panel seam & radiator cap
    c.vline(24, 14, 19, mpl[2])
    c.rect(10, 12, 12, 14, stl[2])
    c.px(11, 12, stl[6])
    c.px(11, 13, stl[4])

    # Front slightly angled nose grille (x=6..10, y=16..26)
    c.rect(7, 16, 10, 26, cre[4])
    c.vline(6, 17, 25, mpl[1])
    for gy in (18, 20, 22, 24):
        c.hline(7, 9, gy, stl[1])
        c.px(8, gy - 1, cre[6])
    # Golden emblem badge on nose top
    c.px(8, 16, yel[5])
    c.px(9, 16, cha[6])

    # Hood front/side elevation (x=11..33, y=20..26)
    c.rect(11, 20, 33, 26, mpl[3])
    # Cream & brass vintage racing stripe with lettering dots
    c.hline(11, 33, 21, cre[5])
    c.hline(11, 20, 22, yel[4])
    # Louvered engine vents
    for vx in range(22, 32, 2):
        c.vline(vx, 22, 25, mpl[1])
        c.px(vx + 1, 23, mpl[4])
    c.hline(11, 33, 26, mpl[1])

    # Near-side front headlamp jutting out on bracket
    c.rect(8, 20, 11, 23, mpl[1])
    c.px(8, 21, gls[6])
    c.px(8, 22, yel[5])
    c.px(9, 20, stl[5])

    # Tall vertical exhaust stack + muffler rising from hood (x=16..20, y=3..17)
    c.vline(18, 4, 16, kur[1])
    c.vline(17, 4, 16, stl[3])
    c.rect(16, 7, 20, 13, kur[1])
    c.rect(17, 8, 19, 12, kur[3])
    c.vline(17, 8, 12, stl[4])  # sunlit left edge of muffler
    # Tilted weather flap cap at top
    c.hline(16, 19, 3, stl[4])
    c.px(16, 2, stl[6])
    c.px(17, 2, stl[5])

    # Cockpit: dashboard cowling, steering column & 3/4 oval steering wheel (x=33..41)
    c.rect(33, 16, 37, 27, mpl[2])
    c.vline(34, 16, 25, mpl[4])
    c.px(35, 18, cre[6])  # gauge dial
    c.px(36, 19, red[4])
    # Angled steering shaft & wheel
    c.line(35, 17, 38, 11, kur[1])
    c.line(34, 17, 37, 11, stl[3])
    c.ellipse_ring(37.5, 10.5, 4.2, 2.4, 0.52, kur[1])
    c.hline(35, 39, 9, kur[3])
    c.px(34, 10, stl[4])
    c.px(37, 10, stl[5])  # center steering hub

    # Driver footplate & clutch pedal (x=34..42, y=33..36)
    c.rect(33, 34, 41, 36, stl[1])
    c.hline(34, 40, 34, stl[4])
    c.rect(35, 31, 36, 33, kur[2])

    # Classic curved spring-mounted pan seat (3/4 top scoop visible! x=42..50, y=13..19)
    c.vline(45, 18, 23, stl[2])
    c.vline(46, 18, 23, kur[1])
    c.ellipse(46.0, 15.5, 4.5, 2.8, cha[2])
    c.ellipse(46.0, 15.0, 3.6, 2.0, cha[5])
    c.hline(44, 48, 14, yel[4])  # sunlit seat rim
    c.hline(44, 47, 16, cha[3])  # recessed pan hollow

    # Curved red rear fender shell arching over big rear wheel (3/4 top + side arch)
    for x in range(38, 59):
        dx = (x - 48.5) / 10.8
        if abs(dx) <= 1.0:
            arc_y = int(round(27.0 - 11.5 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            # 4px thick 3/4 top fender surface above wheel
            c.vline(x, arc_y - 3, arc_y + 1, mpl[0])
            c.vline(x, arc_y - 2, arc_y, mpl[4])
            if x <= 51:
                c.px(x, arc_y - 2, red[5])  # sunlit top fender surface
            c.px(x, arc_y, aka[5])  # fender lip highlight
    # Rear tail-lamp on back of fender
    c.px(58, 21, yel[5])
    c.px(58, 22, red[4])

    # Front steered wheel (cx=15.5, cy=36.0, r=7.2)
    c.ellipse(15.5, 36.0, 7.2, 7.2, kur[0])
    c.ellipse(15.5, 36.0, 6.2, 6.2, kur[2])
    # Tire tread notches & top-left rubber highlight
    for ang_d in range(0, 360, 36):
        rad = math.radians(ang_d)
        tx = int(round(15.5 + 6.5 * math.cos(rad)))
        ty = int(round(36.0 + 6.5 * math.sin(rad)))
        c.px(tx, ty, kur[3] if ang_d > 150 else kur[0])
    # Vintage cream-yellow wheel rim & red hubcap
    c.ellipse(15.5, 36.0, 3.8, 3.8, yel[2])
    c.ellipse(15.5, 36.0, 3.1, 3.1, yel[5])
    c.ellipse(15.5, 36.0, 1.4, 1.4, mpl[3])
    c.px(15, 35, red[5])

    # Massive ribbed rear farm tire (cx=48.0, cy=31.0, rx=11.2, ry=11.5)
    c.ellipse(48.0, 31.0, 11.2, 11.5, kur[0])
    c.ellipse(48.0, 31.0, 10.1, 10.4, kur[2])
    # Sculpted 3/4 wide chevron tread shoulder on top-left & perimeter lugs
    for ang_d in range(0, 360, 24):
        rad = math.radians(ang_d)
        ox = int(round(48.0 + 10.6 * math.cos(rad)))
        oy = int(round(31.0 + 10.9 * math.sin(rad)))
        ix = int(round(48.0 + 8.6 * math.cos(rad)))
        iy = int(round(31.0 + 8.9 * math.sin(rad)))
        lug_col = kur[4] if 165 <= ang_d <= 300 else kur[3]
        c.line(ix, iy, ox, oy, lug_col)
        # Dark groove beside lug
        rad2 = math.radians(ang_d + 11)
        gx = int(round(48.0 + 9.6 * math.cos(rad2)))
        gy = int(round(31.0 + 9.9 * math.sin(rad2)))
        c.px(gx, gy, kur[0])

    # Deep-dish vintage cream-gold rear wheel rim + 6 lug bolts + red axle hub
    c.ellipse(48.0, 31.0, 6.8, 7.0, cha[3])
    c.ellipse(48.0, 31.0, 5.9, 6.1, yel[4])
    c.ellipse(48.5, 31.3, 4.7, 4.9, yel[5])
    for ang_d in range(0, 360, 60):
        rad = math.radians(ang_d)
        bx = int(round(48.0 + 3.8 * math.cos(rad)))
        by = int(round(31.0 + 3.9 * math.sin(rad)))
        c.px(bx, by, stl[2])
    c.ellipse(48.0, 31.0, 2.2, 2.2, mpl[2])
    c.ellipse(47.8, 30.8, 1.4, 1.4, mpl[4])
    c.px(47, 30, red[5])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-eq-trailer (4x2 = 64x32, Class A)
# Timber-sided farm flatbed wagon trailer stacked high with golden hay bales
# and a small crate of fresh red farm apples.
# ---------------------------------------------------------------------------
def draw_hay_bale(c: Canvas, x0: int, y0: int, w: int, h: int, top_h: int) -> None:
    """Draw a 3/4 twine-tied rectangular golden hay bale with crisp top & front planes."""
    yel = R["yellow"]
    cha = R["cha"]
    strw = R["straw"]
    wod = R["wood"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    yt = y0 + top_h

    # Warm brown-gold outline (never flat box — rounded corners!)
    c.rect(x0 + 1, y0, x1 - 1, y1, cha[2])
    c.rect(x0, y0 + 1, x1, y1 - 1, cha[2])

    # Visible 3/4 sunlit top plane
    c.rect(x0 + 1, y0 + 1, x1 - 1, yt, yel[4])
    c.hline(x0 + 2, x1 - 2, y0 + 1, yel[5])
    # Textured straw wisps on top
    for sx in range(x0 + 2, x1 - 1, 3):
        c.px(sx, y0 + 2, yel[5])
        if sx + 1 < x1 - 1 and y0 + 3 <= yt:
            c.px(sx + 1, y0 + 3, cha[6])
    c.hline(x0 + 1, x1 - 1, yt, yel[5])  # front top edge catchlight

    # Shaded front face + darker right end face (3/4 block volume)
    split_x = x1 - max(3, w // 4)
    c.rect(x0 + 1, yt + 1, split_x, y1 - 1, cha[6])
    c.rect(split_x + 1, yt + 1, x1 - 1, y1 - 1, cha[4])
    c.vline(split_x, yt + 1, y1 - 1, cha[5])
    # Horizontal compressed hay fibers
    for fy in range(yt + 2, y1 - 1, 2):
        for fx in range(x0 + 2, split_x, 4):
            c.px(fx, fy, yel[4])
            c.px(fx + 1, fy, cha[5])
        for fx in range(split_x + 1, x1 - 1, 2):
            c.px(fx, fy, strw[2])

    # Twin sisal twine straps wrapping over top & down front
    t1 = x0 + max(3, w // 3)
    t2 = x0 + max(5, (2 * w) // 3 - 1)
    for tx in (t1, t2):
        if x0 + 1 < tx < split_x:
            c.vline(tx, y0 + 1, yt, cha[3])
            c.vline(tx, yt + 1, y1 - 1, wod[3])


def make_trailer() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    mpl = R["maple"]
    red = R["red"]
    grn = R["green"]
    cre = R["cream"]

    # Ground contact shadow under wagon & tow bar
    c.ellipse(36.0, 28.5, 24.5, 2.6, asp[0])
    c.hline(4, 14, 26, asp[1])

    # Far-side wheels peeking slightly higher behind wagon chassis
    for wx in (19, 48):
        c.ellipse(wx, 22.0, 4.2, 4.0, kur[0])
        c.ellipse(wx, 22.0, 3.0, 2.8, kur[2])

    # Back slatted timber side rail (3/4 rear edge of trailer bed, y=6..12)
    c.rect(12, 6, 58, 12, wod[1])
    c.hline(13, 57, 7, ced[4])
    c.hline(13, 57, 10, ced[3])
    # Wagon deck floor visible at edges (y=11..18)
    c.rect(11, 11, 60, 20, wod[3])
    c.hline(12, 59, 12, cha[4])

    # Bottom tier of golden hay bales (3 plump bales across wagon bed)
    draw_hay_bale(c, 13, 7, 14, 11, 4)
    draw_hay_bale(c, 27, 7, 15, 11, 4)
    draw_hay_bale(c, 42, 8, 12, 10, 4)

    # Small harvest apple crate tucked on rear-right corner of trailer (x=52..59, y=9..17)
    c.rect(52, 9, 59, 17, wod[1])
    c.rect(53, 10, 58, 13, mpl[3])
    for ax, ay, ac in [(53, 10, red[4]), (55, 9, red[5]), (57, 10, mpl[4]), (54, 11, grn[4]), (56, 11, red[4])]:
        c.px(ax, ay, ac)
    c.rect(53, 13, 58, 16, cha[5])
    c.hline(53, 58, 14, wod[3])

    # Upper tier of golden hay bales (2 bales stacked high in pyramid, y=1..11)
    draw_hay_bale(c, 18, 2, 15, 9, 4)
    draw_hay_bale(c, 33, 2, 15, 9, 4)
    # Loose golden straw wisps spilling cheerfully
    for sx, sy in [(16, 6), (17, 5), (48, 6), (49, 7), (32, 1)]:
        c.px(sx, sy, yel[5])

    # Near-side slatted timber side racks + iron stake brackets (x=11..60, y=13..22)
    # Two horizontal oak rails with gap showing golden hay inside!
    c.rect(11, 13, 60, 15, wod[1])
    c.hline(12, 59, 13, ced[6])  # sunlit top of near rail
    c.hline(12, 59, 14, cha[5])

    c.rect(11, 17, 60, 19, wod[1])
    c.hline(12, 59, 18, cha[5])

    # Heavy timber chassis sill & red reflector trim (y=20..23)
    c.rect(10, 20, 61, 23, dkw[1])
    c.hline(11, 60, 21, wod[4])
    c.hline(11, 60, 22, wod[2])
    c.px(59, 21, red[4])  # rear red reflector
    c.px(12, 21, yel[5])  # front amber marker

    # Vertical iron-strapped timber stake posts along trailer side
    for px_x in (12, 24, 36, 48, 59):
        c.rect(px_x, 12, px_x + 1, 22, stl[1])
        c.vline(px_x, 13, 21, stl[4])
        c.px(px_x, 12, ced[5])
        c.px(px_x, 21, stl[5])

    # Steel A-frame tow tongue & hitch ring on left (x=2..11, y=20..25)
    c.line(4, 22, 11, 20, stl[3])
    c.line(4, 23, 11, 23, stl[2])
    c.hline(4, 11, 22, stl[4])
    # Hitch eye ring & drop-leg jack stand
    c.frame(2, 21, 4, 23, stl[2])
    c.px(2, 21, stl[5])
    c.vline(8, 23, 26, stl[1])
    c.px(8, 24, stl[4])
    c.hline(7, 9, 26, stl[2])

    # Near-side twin pneumatic farm wagon wheels (cx=21 and cx=50, cy=25, r=5.2)
    for wx in (21, 50):
        # Leaf spring bracket
        c.hline(wx - 5, wx + 5, 23, stl[2])
        c.ellipse(wx, 25.0, 5.2, 5.2, kur[0])
        c.ellipse(wx, 25.0, 4.2, 4.2, kur[2])
        for ang_d in range(0, 360, 45):
            rad = math.radians(ang_d)
            tx = int(round(wx + 4.5 * math.cos(rad)))
            ty = int(round(25.0 + 4.5 * math.sin(rad)))
            c.px(tx, ty, kur[3] if ang_d >= 180 else kur[1])
        c.ellipse(wx, 25.0, 2.4, 2.4, cre[3])
        c.ellipse(wx, 25.0, 1.7, 1.7, yel[5])
        c.px(wx, 25, mpl[3])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-eq-rack (2x2 = 32x32, Class A)
# Free-standing timber tool rack holding iron hoe, spade, rake, and pitchfork.
# ---------------------------------------------------------------------------
def make_tool_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    stl = R["steel"]
    asp = R["asphalt"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(16.5, 28.5, 13.0, 2.2, asp[0])

    # 3/4 Bottom timber base skid & tool trough (x=3..28, y=22..28)
    c.rect(3, 22, 28, 28, dkw[1])
    # Visible 3/4 top floor of base trough (y=23..25)
    c.rect(4, 23, 27, 25, wod[4])
    c.hline(4, 27, 23, ced[5])
    # Front baseboard lip (y=26..27)
    c.hline(4, 27, 26, cha[5])
    c.hline(4, 27, 27, wod[2])
    # Side skid feet protruding forward-left and forward-right
    c.rect(3, 22, 5, 28, wod[1])
    c.rect(4, 23, 4, 27, cha[5])
    c.rect(26, 22, 28, 28, wod[1])
    c.rect(27, 23, 27, 27, cha[4])

    # Vertical end posts rising to mid-height slotted crossbar (x=4..5 and x=26..27, y=10..27)
    for px_x in (4, 26):
        c.rect(px_x, 10, px_x + 1, 26, wod[1])
        c.vline(px_x, 11, 25, cha[5])
        c.px(px_x, 10, ced[6])  # 3/4 post top cap

    # Back slotted crossbar (y=11..13)
    c.rect(5, 11, 26, 14, wod[1])
    c.hline(5, 26, 11, ced[6])  # sunlit 3/4 top surface of rack bar
    c.hline(5, 26, 12, cha[5])

    # --- 4 Farm Tools standing clearly in the rack ---
    # Tool 1 (x=7..8): Forged Iron Hoe (괭이) - bent horizontal blade at top
    c.vline(8, 6, 25, wod[2])
    c.vline(7, 6, 25, ced[5])
    # Hoe neck & angled flat iron blade (x=5..10, y=4..7)
    c.rect(5, 4, 10, 6, stl[1])
    c.hline(6, 9, 4, stl[6])
    c.hline(5, 9, 5, stl[4])
    c.px(8, 7, stl[3])

    # Tool 2 (x=12..14): D-Handle Garden Spade (삽) - D-grip top, steel blade in trough
    # Red/wood D-grip at top (y=5..9)
    c.frame(11, 5, 15, 8, red[1])
    c.hline(12, 14, 5, red[4])
    c.px(11, 6, red[3])
    c.px(15, 6, red[2])
    # Ash shaft
    c.vline(13, 9, 19, ced[5])
    c.vline(14, 9, 19, wod[2])
    # Pointed steel spade blade at bottom (x=11..15, y=19..26)
    c.rect(11, 19, 15, 24, stl[1])
    c.rect(12, 20, 14, 24, stl[4])
    c.vline(12, 20, 23, stl[5])
    c.hline(12, 14, 25, stl[3])
    c.px(13, 26, stl[5])

    # Tool 3 (x=18..19): Iron Comb Rake (갈퀴) - wide 5-tooth comb head at top
    c.vline(18, 7, 25, ced[5])
    c.vline(19, 7, 25, wod[2])
    # Comb bar (x=15..22, y=6..7) + 5 upward/downward teeth (y=3..6)
    c.hline(15, 22, 6, stl[2])
    c.hline(15, 22, 5, stl[5])
    for tx in (15, 17, 19, 21, 22):
        c.vline(tx, 3, 5, stl[4] if tx < 21 else stl[3])
        c.px(tx, 3, stl[6])

    # Tool 4 (x=23..24): 4-Prong Hay Pitchfork (쇠스랑) - gleaming curved tines at top
    c.vline(23, 10, 25, ced[5])
    c.vline(24, 10, 25, wod[2])
    c.hline(21, 26, 9, stl[2])
    c.hline(22, 25, 8, stl[4])
    for tx in (21, 23, 24, 26):
        c.vline(tx, 3, 8, stl[3])
        c.vline(tx, 3, 6, stl[5])
        c.px(tx, 2, stl[6])

    # Front retaining rail of tool rack crossing in front of shafts (y=14..16)
    c.hline(5, 26, 14, ced[5])
    c.hline(5, 26, 15, cha[4])
    c.hline(5, 26, 16, wod[1])
    # Small hank of golden garden twine hanging on right post
    c.vline(28, 14, 18, yel[3])
    c.vline(27, 15, 18, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-eq-compost (3x2 = 48x32, Class A)
# Slatted timber triple-bin farm compost box brimming with 3 stages of organic
# compost: fresh straw/greens, mulched mid-compost, and rich dark humus.
# ---------------------------------------------------------------------------
def make_compost_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    sol = R["soil"]
    strw = R["straw"]
    yel = R["yellow"]
    fol = R["foliage"]
    mos = R["moss"]
    org = R["orange"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 45, 29, asp[0])
    c.hline(5, 44, 30, asp[1])

    # Outer timber crib bounding frame (x=2..45, y=3..28)
    c.rect(2, 3, 45, 28, dkw[1])

    # Back top wall rail & 3/4 rear plank thickness (y=3..6)
    c.hline(3, 44, 3, wod[1])
    c.hline(3, 44, 4, ced[5])
    c.hline(3, 44, 5, cha[4])

    # --- 3 Distinct Compost Bays (Visible 3/4 Top Plane y=6..15) ---
    # Bay 1 (Left, x=5..15): Fresh golden straw, green leaves & veggie clippings
    c.rect(5, 6, 15, 15, strw[2])
    c.ellipse(10.0, 10.5, 5.2, 4.2, yel[3])
    c.ellipse(9.5, 10.0, 4.0, 3.2, yel[4])
    for px_x, px_y, col in [
        (6, 8, fol[4]), (7, 9, fol[5]), (8, 7, yel[5]), (10, 8, fol[4]),
        (11, 9, org[4]), (12, 8, yel[5]), (13, 10, fol[3]), (7, 11, yel[5]),
        (9, 12, fol[5]), (11, 11, cha[6]), (13, 12, yel[4]), (8, 13, mos[4]),
        (12, 13, org[3]), (14, 9, strw[4]),
    ]:
        c.px(px_x, px_y, col)

    # Bay 2 (Center, x=19..29): Warm decomposing brown mulch & straw fibers
    c.rect(19, 6, 29, 15, sol[1])
    c.ellipse(24.0, 10.5, 5.2, 4.3, cha[2])
    c.ellipse(23.5, 10.0, 4.2, 3.2, cha[3])
    for px_x, px_y, col in [
        (20, 8, cha[4]), (22, 7, strw[3]), (23, 9, cha[5]), (25, 8, sol[3]),
        (27, 9, strw[2]), (21, 11, cha[4]), (24, 11, yel[3]), (26, 12, cha[3]),
        (22, 13, sol[2]), (25, 13, cha[4]), (28, 11, sol[3]), (20, 13, mos[2]),
    ]:
        c.px(px_x, px_y, col)

    # Bay 3 (Right, x=33..42): Finished rich dark crumbly organic humus
    c.rect(33, 6, 42, 15, dkw[0])
    c.ellipse(37.5, 10.5, 4.8, 4.3, sol[0])
    c.ellipse(37.2, 10.0, 3.8, 3.2, sol[1])
    for px_x, px_y, col in [
        (34, 8, sol[2]), (36, 7, sol[3]), (38, 9, sol[2]), (40, 8, sol[1]),
        (35, 11, sol[3]), (37, 10, sol[2]), (39, 11, sol[3]), (36, 13, sol[2]),
        (40, 12, sol[2]), (34, 12, dkw[2]), (41, 10, sol[1]),
    ]:
        c.px(px_x, px_y, col)

    # Internal wooden divider walls running front-to-back in 3/4 perspective
    for dx in (16, 30):
        c.rect(dx, 4, dx + 2, 15, wod[2])
        c.vline(dx + 1, 4, 15, ced[5])  # sunlit top of divider plank

    # --- Slatted Front Elevation (y=15..27) ---
    # 4 removable horizontal cedar slats per bay with dark 1px aeration gaps
    bays = [
        (5, 15, yel[3], fol[3]),
        (19, 29, cha[3], sol[2]),
        (33, 42, sol[1], sol[0]),
    ]
    for bx0, bx1, peek_a, peek_b in bays:
        for sy_idx, sy in enumerate((15, 18, 21, 24)):
            # Top slat of Bay 3 removed to showcase rich dark humus ready to scoop!
            if bx0 == 33 and sy_idx == 0:
                c.hline(bx0, bx1, sy, sol[1])
                c.hline(bx0, bx1, sy + 1, sol[2])
                c.hline(bx0, bx1, sy + 2, dkw[0])
                continue
            c.hline(bx0, bx1, sy, ced[5] if sy_idx == 0 else cha[5])
            c.hline(bx0, bx1, sy + 1, wod[3])
            # 1px aeration gap revealing organic compost texture inside
            c.hline(bx0, bx1, sy + 2, dkw[0])
            for gx in range(bx0 + 1, bx1, 3):
                c.px(gx, sy + 2, peek_a if (gx + sy) % 2 == 0 else peek_b)

    # 4 Sturdy Square Corner/Divider Timber Posts (x=2..4, 16..18, 30..32, 43..45)
    for px0 in (2, 16, 30, 43):
        # 3/4 square post top cap (y=3..5) and front face (y=13..27)
        c.rect(px0, 3, px0 + 2, 5, wod[1])
        c.px(px0 + 1, 4, ced[6])
        c.px(px0, 4, ced[5])
        c.rect(px0, 14, px0 + 2, 27, wod[1])
        c.vline(px0 + 1, 14, 26, cha[5])
        c.px(px0 + 1, 14, ced[6])
        # Galvanized steel bracket bolts
        c.px(px0 + 1, 16, stl[4])
        c.px(px0 + 1, 25, stl[4])

    # Creeping damp moss at base of compost slats
    for mx, my in [(6, 27), (7, 26), (20, 27), (27, 27), (35, 27), (36, 26), (41, 27)]:
        c.px(mx, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-eq-barrel (2x2 = 32x32, Class A)
# Weathered oak rain-catchment barrel with gleaming rainwater, brass tap,
# and painted green metal watering can beside it.
# ---------------------------------------------------------------------------
def make_rain_barrel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    stl = R["steel"]
    stn = R["stone"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow under barrel stand & watering can
    c.ellipse(12.5, 28.0, 9.5, 2.5, asp[0])
    c.ellipse(24.0, 28.5, 6.0, 2.0, asp[0])

    # Low stone pedestal blocks elevating rain barrel (x=4..20, y=24..28)
    c.rect(4, 24, 20, 28, stn[0])
    c.rect(5, 25, 9, 27, stn[4])
    c.px(5, 25, stn[5])
    c.rect(15, 25, 19, 27, stn[3])
    c.rect(10, 25, 14, 27, stn[1])  # recessed gap under tap

    # --- Weathered Oak Rain Barrel (x=3..21, y=3..25) ---
    # Cylindrical oak stave body with rounded bottom curve
    for y in range(8, 25):
        bulge = 1 if 12 <= y <= 20 else 0
        x_left = 4 - bulge
        x_right = 20 + bulge
        c.px(x_left, y, dkw[1])
        c.px(x_right, y, dkw[0])
        for x in range(x_left + 1, x_right):
            # Cylindrical top-left lighting across vertical oak staves
            rel = (x - x_left) / max(1, (x_right - x_left))
            if rel < 0.25:
                col = cha[6]
            elif rel < 0.55:
                col = cha[5]
            elif rel < 0.80:
                col = cha[3]
            else:
                col = wod[2]
            # Vertical stave groove lines every 3px
            if x in (7, 10, 13, 16, 19):
                col = wod[2] if rel < 0.6 else dkw[2]
            c.px(x, y, col)
    # Curved bottom barrel chime (y=24..25)
    c.hline(5, 19, 24, wod[2])
    c.hline(6, 18, 25, dkw[1])

    # Two curved galvanized iron barrel hoops (y=13..14 and y=20..21)
    for hy in (13, 20):
        bx0 = 3 if hy == 13 else 3
        bx1 = 21 if hy == 13 else 21
        for x in range(bx0, bx1 + 1):
            drop = 1 if 7 <= x <= 17 else 0
            c.px(x, hy + drop, stl[4] if x < 13 else stl[2])
            c.px(x, hy + drop + 1, stl[1])
        c.px(9, hy + 1, stl[6])  # iron rivet glint
        c.px(15, hy + 1, stl[5])

    # 3/4 Elliptical Open Barrel Top brimming with cool blue rainwater (cx=12.0, cy=7.5)
    c.ellipse(12.0, 7.5, 8.8, 4.5, dkw[1])
    c.ellipse(12.0, 7.5, 7.8, 3.7, ced[5])  # wooden stave rim thickness
    c.ellipse(12.0, 7.7, 6.8, 2.9, gls[2])  # deep water near back wall
    c.ellipse(12.2, 8.0, 6.0, 2.3, gls[4])  # sunlit clear water
    # Concentric water ripple highlights
    c.hline(9, 14, 7, gls[5])
    c.hline(10, 13, 9, gls[6])
    c.px(8, 8, cwh[5])
    # Top-left wooden chime rim highlight
    c.hline(7, 16, 4, ced[6])

    # Gleaming Brass Spigot Tap on lower front of barrel (x=11..14, y=19..24)
    c.rect(11, 20, 13, 22, yel[2])
    c.px(12, 19, yel[5])  # T-handle top
    c.hline(11, 13, 19, cha[7])
    c.px(12, 21, cha[6])
    c.px(12, 22, yel[4])
    c.px(12, 24, gls[6])  # sparkling water drop!

    # --- Painted Green Metal Watering Can (x=16..30, y=15..29) ---
    # Angled spout with brass sprinkling rose reaching toward barrel tap (x=16..20, y=19..24)
    c.line(17, 20, 21, 25, grn[1])
    c.line(18, 20, 21, 24, grn[4])
    # Brass watering rose nozzle at tip (x=15..17, y=18..20)
    c.rect(15, 18, 17, 20, cha[4])
    c.px(15, 18, yel[5])
    c.px(16, 19, cha[7])

    # Arched carry handle & rear grip handle
    c.frame(21, 15, 27, 19, grn[1])
    c.hline(22, 26, 15, grn[5])
    c.rect(28, 20, 30, 25, grn[1])
    c.vline(29, 21, 24, grn[3])

    # Cylindrical green watering can body (x=20..28, y=18..28)
    c.rect(20, 19, 28, 28, grn[0])
    for y in range(19, 28):
        c.px(21, y, grn[4])
        c.px(22, y, grn[5])  # sunlit left highlight
        c.px(23, y, grn[3])
        c.px(24, y, grn[3])
        c.px(25, y, grn[2])
        c.px(26, y, grn[1])
        c.px(27, y, mid[1])
    c.hline(21, 27, 28, grn[0])
    # 3/4 oval top opening of watering can (half-covered hood + water glint)
    c.ellipse(24.0, 18.8, 3.8, 1.8, grn[1])
    c.hline(22, 24, 18, mid[5])  # front splash shield
    c.px(25, 19, gls[5])  # water inside opening
    c.px(26, 19, gls[3])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-eq-pump (2x2 = 32x32, Class A)
# Classic painted green-and-iron hand water pump over a wet cobblestone
# splash basin with pouring water stream.
# ---------------------------------------------------------------------------
def make_water_pump() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    grn = R["green"]
    mid = R["midori"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow around cobblestone basin
    c.ellipse(16.5, 24.5, 13.8, 6.2, asp[0])

    # --- 3/4 Wet Cobblestone Splash Basin (x=3..29, y=15..29) ---
    c.ellipse(16.0, 22.5, 13.0, 6.2, stn[0])
    c.ellipse(16.0, 22.2, 12.0, 5.4, stn[3])
    # Individual sculpted cobblestones around the 3/4 rim
    cobbles = [
        (5, 21, 3, 2), (8, 18, 4, 2), (13, 17, 4, 2), (18, 17, 4, 2), (23, 18, 4, 2),
        (26, 21, 3, 2), (24, 24, 4, 3), (19, 26, 4, 2), (14, 26, 4, 2), (9, 25, 4, 2), (5, 23, 3, 2),
    ]
    for cx0, cy0, cw, ch in cobbles:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, stn[1])
        c.rect(cx0, cy0, cx0 + cw - 2, cy0 + ch - 2, stn[4])
        c.px(cx0, cy0, stn[6] if cy0 < 23 else stn[5])

    # Damp moss tucked between wet stones
    for mx, my in [(8, 26), (13, 27), (23, 26), (27, 23), (6, 20)]:
        c.px(mx, my, mos[3])

    # Recessed wet basin floor filled with shimmering pooled water (cx=17.5, cy=22.2)
    c.ellipse(17.5, 22.2, 8.2, 3.3, gls[1])
    c.ellipse(17.5, 22.3, 7.2, 2.6, gls[3])
    c.ellipse(19.0, 22.3, 4.8, 1.8, tel[3])
    # Iron drain grate shadow on left-center of basin
    c.rect(14, 22, 16, 23, stl[1])
    c.px(15, 22, gls[4])

    # Stone mounting plinth on left edge of basin (x=8..16, y=16..22)
    c.rect(8, 17, 15, 22, flg[1])
    c.rect(9, 17, 14, 19, stn[5])
    c.hline(9, 14, 20, flg[3])

    # --- Painted Green-and-Iron Hand Pitcher Pump (x=5..22, y=2..20) ---
    # Bolted cast-iron flange base (x=9..15, y=15..18)
    c.rect(9, 16, 15, 18, grn[0])
    c.hline(10, 14, 16, grn[3])
    c.px(10, 17, stl[5])  # anchor bolt
    c.px(14, 17, stl[4])

    # Cylindrical vintage emerald-green pump barrel (x=10..14, y=7..16)
    c.rect(10, 7, 14, 16, grn[0])
    for y in range(7, 16):
        c.px(11, y, grn[4])  # sunlit left cylinder highlight
        c.px(12, y, grn[3])
        c.px(13, y, grn[2])
    # Decorative cast-iron collar rings
    for ry in (9, 14):
        c.hline(10, 14, ry, grn[1])
        c.px(11, ry, grn[5])
        c.px(12, ry, grn[4])

    # Flared bell-shaped pitcher head + 3/4 elliptical top cap (x=9..15, y=3..7)
    c.rect(9, 4, 15, 7, grn[0])
    c.rect(10, 4, 14, 6, grn[3])
    c.vline(10, 4, 6, grn[5])
    c.hline(10, 14, 3, mid[5])  # sunlit 3/4 top cap disc
    # Vertical steel piston plunger rod in center of cap
    c.vline(12, 2, 4, stl[5])
    c.px(13, 3, stl[2])

    # Curved cast-iron pump lever handle arcing down on the left (x=4..11, y=2..14)
    c.hline(9, 12, 2, stl[4])  # pivot clevis at top
    c.line(9, 3, 6, 8, stl[1])
    c.line(10, 3, 7, 8, stl[4])
    c.line(6, 8, 5, 13, stl[1])
    c.line(7, 8, 6, 13, stl[3])
    # Weighted iron ball tip on pump handle
    c.rect(4, 12, 6, 14, stl[1])
    c.px(5, 12, stl[5])
    c.px(5, 13, stl[3])

    # Downward-angled cast-iron spout on right (x=14..20, y=10..13)
    c.rect(14, 10, 19, 12, grn[0])
    c.hline(15, 18, 10, grn[4])
    c.hline(15, 19, 11, grn[2])
    c.rect(18, 11, 20, 13, stl[1])
    c.px(19, 11, stl[4])

    # Sparkling water stream pouring from spout into cobblestone splash basin!
    c.vline(20, 14, 21, gls[5])
    c.vline(19, 15, 22, cwh[5])
    c.px(21, 18, gls[6])
    # Concentric splash rings in basin around x=20, y=22
    c.hline(18, 22, 21, cwh[5])
    c.hline(17, 23, 23, gls[6])
    c.px(16, 22, gls[5])
    c.px(23, 22, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-eq-canal (3x2 = 48x32, Class A)
# Small timber farm irrigation sluice gate with iron screw wheel spanning
# a shallow stone-lined ditch with flowing blue-teal water.
# ---------------------------------------------------------------------------
def make_sluice_canal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    ert = R["earth"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    stl = R["steel"]
    mpl = R["maple"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft ground contact shadow along front stone curb
    c.hline(2, 46, 29, asp[0])
    c.hline(4, 45, 30, asp[1])

    # Earth & mossy grass shoulders bordering the ditch (x=1..46, y=9..28)
    c.rect(1, 9, 46, 11, ert[1])
    c.hline(2, 45, 9, ert[3])
    c.rect(1, 27, 46, 28, ert[0])

    # --- Back Stone-Lined Canal Wall (3/4 top curb + inner vertical stone face, y=10..16) ---
    c.rect(1, 10, 46, 16, stn[0])
    for sx in range(2, 45, 6):
        sw = min(5, 45 - sx)
        # Visible sunlit 3/4 top face of stone coping (y=10..12)
        c.rect(sx, 10, sx + sw - 1, 12, stn[4])
        c.hline(sx, sx + sw - 1, 10, stn[5])
        c.px(sx, 11, stn[6])
        # Inner wet vertical stone face above water (y=13..15)
        c.rect(sx, 13, sx + sw - 1, 15, flg[2])
        c.hline(sx, sx + sw - 1, 15, mos[2])

    # --- Flowing Irrigation Water Channel (x=1..46, y=15..23) ---
    # Upstream left (x=1..22): higher calm deep blue-teal water backed up behind gate
    c.rect(1, 15, 22, 23, gls[2])
    c.rect(1, 16, 21, 22, gls[3])
    c.hline(2, 20, 15, gls[1])  # bank shadow
    for rx, ry, rc in [
        (4, 17, gls[5]), (5, 17, gls[5]), (9, 19, tel[4]), (10, 19, gls[5]),
        (14, 17, gls[5]), (15, 18, tel[4]), (6, 21, gls[4]), (17, 20, gls[5]),
    ]:
        c.px(rx, ry, rc)

    # Downstream right (x=24..46): turbulent foaming spillway water rushing under sluice gate!
    c.rect(24, 16, 46, 23, gls[3])
    c.rect(25, 17, 46, 22, tel[3])
    # White-water foam & fast current streaks emerging from under gate (x=25..34)
    c.rect(25, 17, 29, 22, gls[6])
    for fx, fy, fc in [
        (26, 18, cwh[5]), (27, 17, cwh[5]), (28, 20, cwh[5]), (26, 21, cwh[5]),
        (30, 18, gls[6]), (31, 18, cwh[5]), (32, 20, gls[6]), (34, 19, gls[5]),
        (36, 18, tel[4]), (38, 21, gls[6]), (41, 19, gls[5]), (43, 18, gls[6]),
    ]:
        c.px(fx, fy, fc)

    # --- Timber & Iron Sluice Gate Spanning the Ditch in 3/4 Stagger (x=18..29, y=2..26) ---
    # Back gatepost anchored in rear stone pier (x=19..22, y=3..16)
    c.rect(18, 9, 23, 15, stn[1])
    c.rect(19, 10, 22, 12, stn[5])
    c.rect(19, 4, 22, 15, dkw[1])
    c.vline(20, 5, 14, cha[5])
    c.vline(21, 5, 14, wod[3])

    # Sliding oak sluice gate board seated diagonally/orthographically across channel (x=21..26, y=8..22)
    c.rect(21, 8, 26, 21, dkw[1])
    for py in (9, 12, 15, 18):
        c.hline(22, 25, py, cha[5])
        c.hline(22, 25, py + 1, wod[3])
    # Wet dark water-line on lower gate plank + iron side guide straps
    c.hline(22, 25, 20, wod[1])
    c.vline(22, 9, 20, stl[3])
    c.vline(25, 9, 20, stl[2])

    # Threaded steel lifting spindle & painted red cast-iron handwheel on top!
    c.vline(23, 2, 11, stl[2])
    c.vline(24, 2, 11, stl[5])
    # 3/4 Top Timber Header Beam bridging back post to front post (x=18..29, y=4..8)
    c.rect(18, 4, 29, 8, dkw[1])
    c.rect(19, 4, 28, 6, ced[5])  # sunlit 3/4 top face of header beam
    c.hline(19, 27, 4, ced[6])
    c.hline(19, 28, 7, cha[4])
    # Round red handwheel mounted flat in 3/4 on top of header beam (cx=23.5, cy=3.0)
    c.ellipse(23.5, 3.0, 4.2, 1.8, mpl[1])
    c.ellipse_ring(23.5, 3.0, 3.8, 1.5, 0.45, red[4])
    c.hline(21, 25, 2, red[5])
    c.px(23, 3, stl[6])
    c.px(24, 3, stl[4])

    # Front gatepost anchored in near stone pier (x=25..28, y=6..26)
    c.rect(25, 6, 28, 25, dkw[1])
    c.px(26, 6, ced[6])
    c.px(27, 6, ced[5])
    c.vline(26, 7, 24, cha[5])
    c.vline(27, 7, 24, wod[3])
    c.px(26, 9, stl[5])  # iron bolt
    c.px(26, 21, stl[5])

    # --- Front Stone-Lined Canal Curb (3/4 top coping + outer front stone face, y=22..28) ---
    for sx in range(2, 45, 6):
        if 24 <= sx <= 28:
            # Stone abutment block around front sluice post
            c.rect(24, 22, 30, 28, stn[0])
            c.rect(25, 22, 29, 24, stn[5])
            c.rect(25, 25, 29, 27, flg[3])
            continue
        sw = min(5, 45 - sx)
        c.rect(sx, 22, sx + sw, 28, stn[0])
        c.rect(sx, 22, sx + sw - 1, 24, stn[5])  # sunlit 3/4 top curb
        c.px(sx, 22, stn[6])
        c.rect(sx, 25, sx + sw - 1, 27, stn[3])  # front elevation of stone curb
    # Lush moss & tiny creekside grass tufts
    for mx, my, mc in [(5, 27, mos[3]), (13, 26, mos[4]), (14, 27, fol[3]), (35, 27, mos[3]), (36, 26, mos[4]), (42, 10, mos[3])]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-eq-fertil (2x2 = 32x32, Class A)
# Wooden pallet stacked with plump sewn cream burlap sacks of seeds & fertilizer.
# ---------------------------------------------------------------------------
def draw_burlap_sack(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    tone: str,
    emblem: str | None = None,
) -> None:
    """Draw a plump, pillowy 3/4 burlap/canvas sack with pinched sewn ears & crease folds."""
    cre = R["cream"]
    yel = R["yellow"]
    strw = R["straw"]
    cha = R["cha"]
    wod = R["wood"]
    grn = R["green"]
    fol = R["foliage"]
    mpl = R["maple"]
    red = R["red"]

    if tone == "cream":
        out_c, shd_c, mid_c, lit_c, hi_c = cre[0], cre[2], cre[4], cre[5], cre[6]
    elif tone == "oat":
        out_c, shd_c, mid_c, lit_c, hi_c = strw[1], strw[2], yel[3], yel[4], yel[5]
    else:  # golden burlap
        out_c, shd_c, mid_c, lit_c, hi_c = wod[2], cha[4], cha[5], cha[6], cha[7]

    cx = x0 + (w - 1) / 2.0
    cy = y0 + (h - 1) / 2.0
    rx = w / 2.0
    ry = h / 2.0

    # Pillowy rounded body + pinched corner "ears" characteristic of sewn farm sacks
    c.ellipse(cx, cy, rx, ry, out_c)
    for ex, ey in [(x0, y0 + 1), (x0 + w - 1, y0 + 1), (x0, y0 + h - 2), (x0 + w - 1, y0 + h - 2)]:
        c.px(ex, ey, out_c)
    c.px(x0 + 1, y0 + 1, lit_c)
    c.px(x0 + w - 2, y0 + 1, mid_c)

    # Interior shading: top-left sunlit 3/4 belly + soft bottom-right plump fold shadow
    c.ellipse(cx, cy + 0.3, rx - 1.0, ry - 1.0, shd_c)
    c.ellipse(cx - 0.4, cy - 0.3, rx - 1.2, ry - 1.3, mid_c)
    c.ellipse(cx - 0.8, cy - 1.0, rx - 2.0, ry - 2.0, lit_c)
    c.hline(x0 + 3, x0 + w - 4, y0 + 2, hi_c)

    # Stitched end seam with red/green twine dots along left or right ear
    for sx in range(x0 + 2, x0 + w - 2, 2):
        c.px(sx, y0 + 1, red[3] if tone == "cream" else wod[3])

    # Printed farm emblem on upper sacks
    imx = int(round(cx))
    imy = int(round(cy - 0.5))
    if emblem == "seed":
        # Green sprout leaf emblem
        c.px(imx - 1, imy, grn[3])
        c.px(imx, imy, fol[4])
        c.px(imx, imy - 1, grn[4])
        c.px(imx + 1, imy - 1, grn[3])
        c.hline(imx - 1, imx + 1, imy + 2, cre[2])
    elif emblem == "fertil":
        # Warm crimson organic stamp label
        c.rect(imx - 2, imy - 1, imx + 1, imy + 1, mpl[3])
        c.px(imx - 1, imy - 1, red[4])
        c.px(imx, imy, yel[5])


def make_fertilizer_pallet() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 30, 29, asp[0])
    c.hline(5, 29, 30, asp[1])

    # --- 3/4 Wooden Slatted Farm Pallet (x=2..29, y=18..28) ---
    c.rect(2, 18, 29, 28, dkw[1])
    # Visible 3/4 slatted pine deck boards (y=19..23)
    for py in (19, 21, 23):
        c.hline(3, 28, py, ced[5] if py == 19 else cha[5])
    c.hline(3, 28, 24, cha[6])  # crisp front deck board lip
    # Front elevation of pallet: 3 solid runner blocks + 2 dark forklift slots (y=25..27)
    c.hline(3, 28, 27, wod[3])  # bottom stringer board
    for bx0, bx1 in [(3, 6), (14, 17), (25, 28)]:
        c.rect(bx0, 25, bx1, 27, cha[4])
        c.vline(bx0, 25, 26, ced[5])
    # Dark forklift cavities
    c.rect(7, 25, 13, 26, dkw[0])
    c.rect(18, 25, 24, 26, dkw[0])

    # --- Stacked Plump Cream & Burlap Sacks (3 layers, x=4..28, y=3..23) ---
    # Layer 1 (Bottom pair resting on pallet, y=13..23)
    draw_burlap_sack(c, 3, 13, 14, 10, "oat")
    draw_burlap_sack(c, 15, 13, 14, 10, "burlap")

    # Layer 2 (Middle offset pair, y=8..18)
    draw_burlap_sack(c, 5, 8, 13, 9, "cream", emblem="seed")
    draw_burlap_sack(c, 15, 8, 13, 9, "oat", emblem="fertil")

    # Layer 3 (Top crowning plump seed sack + tied upright grain bag neck, y=3..12)
    draw_burlap_sack(c, 8, 4, 14, 8, "cream", emblem="seed")
    # Tied sack cinch knot on right side of top sack (x=21..24, y=4..7)
    c.vline(21, 5, 8, wod[2])
    c.px(22, 4, cha[6])
    c.px(23, 4, cre[5])
    c.px(22, 5, cre[4])
    c.px(23, 6, cre[3])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-eq-scare (2x3 = 32x48, Class A)
# Friendly straw farm scarecrow wearing a wide straw sunhat, red plaid shirt,
# and patched blue denim overalls on a wooden cross-stake.
# ---------------------------------------------------------------------------
def make_scarecrow() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    strw = R["straw"]
    mpl = R["maple"]
    red = R["red"]
    cre = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    sol = R["soil"]
    stn = R["stone"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Soft ground contact shadow & small earthen/stone mound around stake base
    c.ellipse(16.5, 44.5, 9.5, 2.8, asp[0])
    c.ellipse(16.0, 43.5, 7.5, 2.5, sol[0])
    c.ellipse(15.8, 43.2, 6.2, 1.9, sol[2])
    # River stones & grass tuft propping the stake
    c.rect(10, 42, 13, 44, stn[1])
    c.px(11, 42, stn[5])
    c.rect(19, 43, 21, 44, stn[2])
    c.px(19, 43, stn[4])
    c.px(9, 43, fol[4])
    c.px(22, 42, fol[3])

    # Central vertical wooden mounting stake (x=14..17, y=34..44)
    c.rect(14, 34, 17, 44, dkw[1])
    c.vline(15, 35, 43, cha[5])
    c.vline(16, 35, 43, wod[3])

    # Horizontal wooden cross-arm bar extending out both sleeves (x=1..30, y=19..21)
    c.rect(1, 19, 30, 21, dkw[1])
    c.hline(2, 29, 19, ced[5])
    c.hline(2, 29, 20, wod[3])

    # Golden straw tufts bursting cheerfully from left & right sleeve cuffs!
    for sx, sy, sc in [
        (1, 18, yel[5]), (2, 17, cha[6]), (3, 18, yel[4]), (2, 22, yel[5]), (3, 23, cha[6]),
        (30, 18, yel[5]), (29, 17, cha[6]), (28, 18, yel[4]), (29, 22, yel[5]), (28, 23, cha[5]),
    ]:
        c.px(sx, sy, sc)

    # --- Patched Blue Denim Overalls / Stuffed Legs (x=10..21, y=27..38) ---
    # Left leg (x=10..15, y=28..37) & right leg (x=16..21, y=28..37)
    c.rect(10, 28, 15, 37, nav[1])
    c.rect(11, 28, 14, 36, blu[3])
    c.vline(11, 29, 35, blu[4])
    c.rect(16, 28, 21, 37, nav[1])
    c.rect(17, 28, 20, 36, blu[2])
    c.vline(17, 29, 35, blu[3])
    # Twine ties at bottom of trouser cuffs + straw poking out!
    c.hline(11, 14, 36, cha[5])
    c.hline(17, 20, 36, cha[4])
    for sx in (11, 13, 18, 20):
        c.px(sx, 38, yel[5])
        c.px(sx, 37, cha[6])
    # Stitched tan burlap patch on left knee (x=11..13, y=31..33)
    c.rect(11, 31, 13, 33, cha[5])
    c.px(11, 31, yel[4])

    # --- Red Plaid Flannel Shirt & Outstretched Sleeves (x=4..27, y=17..29) ---
    # Silhouette mask for sleeves (x=4..27, y=18..23) + torso (x=10..21, y=17..29)
    for y in range(17, 30):
        for x in range(4, 28):
            in_sleeve = (18 <= y <= 23) and (4 <= x <= 27)
            in_torso = (17 <= y <= 29) and (10 <= x <= 21)
            if not (in_sleeve or in_torso):
                continue
            # Border check for soft dark-crimson outline
            is_border = (
                (in_sleeve and not in_torso and (y in (18, 23) or x in (4, 27)))
                or (in_torso and not in_sleeve and (x in (10, 21) or y == 29))
                or (y == 17 and 10 <= x <= 21)
            )
            if is_border:
                c.px(x, y, mpl[0])
            else:
                # Crisp tartan red-and-cream plaid weave with top-left lighting!
                lit = x < 18 and y < 25
                gx = x % 3
                gy = y % 3
                if gx == 0 and gy == 0:
                    col = cre[5] if lit else cre[3]
                elif gx == 0 or gy == 0:
                    col = mpl[2] if lit else mpl[1]
                else:
                    col = red[4] if lit else mpl[3]
                c.px(x, y, col)

    # Denim overall bib & shoulder straps with brass buttons over the plaid shirt!
    c.rect(12, 23, 19, 28, blu[2])
    c.rect(12, 23, 17, 27, blu[3])
    c.vline(12, 18, 23, blu[3])
    c.vline(19, 18, 23, blu[2])
    c.px(12, 23, yel[5])  # brass bib button left
    c.px(19, 23, yel[4])  # brass bib button right
    # Navy bandana neckerchief at collar (y=17..19)
    c.hline(13, 18, 18, nav[2])
    c.px(15, 19, nav[3])
    c.px(16, 19, nav[2])

    # --- Friendly Stitched Burlap Sack Head (x=11..20, y=11..17) ---
    c.ellipse(15.5, 14.2, 4.8, 3.6, wod[1])
    c.ellipse(15.5, 14.2, 3.9, 2.9, strw[4])
    c.ellipse(14.8, 13.8, 2.8, 2.0, yel[4])
    # Button eyes, rosy cheeks & cheerful stitched smile
    c.px(14, 14, dkw[1])
    c.px(17, 14, dkw[1])
    c.px(13, 15, red[4])
    c.px(18, 15, red[4])
    c.hline(15, 16, 16, wod[2])
    # Golden straw hair wisps peeking under hat brim
    for hx in (10, 11, 20, 21):
        c.px(hx, 12, yel[5])
        c.px(hx, 13, cha[6])

    # --- Wide-Brimmed Straw Sunhat in True 3/4 Top View (x=5..26, y=3..12) ---
    # Wide oval straw brim (visible 3/4 top disc! cx=15.5, cy=8.8, rx=10.5, ry=3.5)
    c.ellipse(15.5, 8.8, 10.5, 3.5, cha[2])
    c.ellipse(15.5, 8.6, 9.6, 2.8, cha[6])
    c.ellipse(15.0, 8.3, 8.4, 2.2, yel[4])
    # Frayed straw brim highlights
    for bx in range(7, 25, 3):
        c.px(bx, 9, yel[5])
    c.px(5, 8, yel[4])
    c.px(26, 9, cha[5])

    # Red ribbon hatband wrapping base of crown (y=7..8)
    c.ellipse(15.5, 7.2, 5.8, 2.0, mpl[1])
    c.hline(11, 20, 7, red[4])
    c.px(20, 8, red[3])  # ribbon tail

    # Rounded woven straw hat crown top (cx=15.5, cy=5.2, rx=5.2, ry=2.5)
    c.ellipse(15.5, 5.2, 5.2, 2.5, cha[2])
    c.ellipse(15.5, 5.1, 4.3, 1.8, yel[4])
    c.ellipse(14.8, 4.7, 3.0, 1.2, yel[5])
    c.px(15, 4, cha[6])  # crown dimple texture

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-eq-rut-dc (3x2 = 48x32, Class C, decal=True)
# Walkable dirt farm road decal showing twin curved tractor tire treads.
# Lies 100% flat on the ground with soft organic mud edges & chevron lugs.
# ---------------------------------------------------------------------------
def make_tractor_rut_decal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    ert = R["earth"]
    stn = R["stone"]
    strw = R["straw"]

    # Twin gently S-curved parallel tractor tire tracks sweeping across x=2..45
    # Track 1 center ~ y=9.5, Track 2 center ~ y=21.5
    for base_y in (9.5, 21.5):
        for x in range(2, 46):
            # Gentle organic farm-lane curve
            curve = 2.0 * math.sin((x - 4) * math.pi / 24.0)
            cy = base_y + curve
            # Taper track width softly at left/right ends so there is zero rectangular cutoff
            edge_dist = min(x - 2, 45 - x)
            if edge_dist == 0:
                half_w = 1.2
            elif edge_dist == 1:
                half_w = 2.2
            elif edge_dist == 2:
                half_w = 2.9
            else:
                half_w = 3.3

            y_top = int(round(cy - half_w))
            y_bot = int(round(cy + half_w))

            # Fill depressed earthen tire rut
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    # Upper inner rim casts slight shadow from top-left daylight
                    c.px(x, y, sol[1] if edge_dist >= 2 else ert[2])
                elif y == y_bot:
                    # Lower extruded mud lip catches top-left sunlight
                    c.px(x, y, ert[4] if edge_dist >= 1 else ert[3])
                else:
                    c.px(x, y, sol[2] if edge_dist >= 2 else ert[1])

            # Soft outer displaced soil crumbs along track shoulders
            if edge_dist >= 3 and x % 3 != 1:
                c.px(x, y_top - 1, ert[3])
            if edge_dist >= 3 and x % 4 != 2:
                c.px(x, y_bot + 1, ert[2])

        # Stamp authentic chevron V-lug tractor tire tread imprints every 4px!
        for lx in range(5, 43, 4):
            curve = 2.0 * math.sin((lx - 4) * math.pi / 24.0)
            cy_i = int(round(base_y + curve))
            # V-chevron pointing left (matching left-driving tractor!)
            c.px(lx - 1, cy_i, sol[0])
            c.px(lx, cy_i - 1, sol[0])
            c.px(lx, cy_i + 1, sol[0])
            c.px(lx + 1, cy_i - 2, sol[1])
            c.px(lx + 1, cy_i + 2, sol[1])
            # Raised sunlit mud rib right behind each pressed lug
            c.px(lx + 1, cy_i, ert[4])
            c.px(lx + 2, cy_i - 1, ert[3])
            c.px(lx + 2, cy_i + 1, ert[3])

    # Scattered small farm road pebbles & pressed golden straw wisps between ruts
    accents = [
        (8, 15, stn[3]), (15, 16, strw[3]), (16, 16, strw[4]), (23, 14, ert[2]),
        (24, 15, stn[4]), (31, 17, strw[3]), (32, 16, strw[4]), (39, 15, stn[3]),
        (12, 3, ert[3]), (28, 28, stn[3]), (36, 4, strw[3]),
    ]
    for ax, ay, ac in accents:
        c.px(ax, ay, ac)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-eq-tractor", 4, 3, "Class A", make_tractor),
    ("fm-w01-eq-trailer", 4, 2, "Class A", make_trailer),
    ("fm-w01-eq-rack", 2, 2, "Class A", make_tool_rack),
    ("fm-w01-eq-compost", 3, 2, "Class A", make_compost_box),
    ("fm-w01-eq-barrel", 2, 2, "Class A", make_rain_barrel),
    ("fm-w01-eq-pump", 2, 2, "Class A", make_water_pump),
    ("fm-w01-eq-canal", 3, 2, "Class A", make_sluice_canal),
    ("fm-w01-eq-fertil", 2, 2, "Class A", make_fertilizer_pallet),
    ("fm-w01-eq-scare", 2, 3, "Class A", make_scarecrow),
    ("fm-w01-eq-rut-dc", 3, 2, "Class C (decal)", make_tractor_rut_decal),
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
        "FM01 Farm Valley - Batch fm01_b05 Farm Tools, Tractor, Irrigation & Compost (4x QA + 1x | farm-valley.json)",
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

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("fm-w01-", "")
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
