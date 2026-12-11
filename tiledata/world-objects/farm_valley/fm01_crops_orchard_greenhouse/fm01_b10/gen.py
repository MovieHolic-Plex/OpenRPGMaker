#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM01 batch fm01_b10.

World: farm_valley
Wave: fm01_crops_orchard_greenhouse / Batch: fm01_b10
Title: 강가 낚시터·피크닉·숲길 채집·캠핑 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left warm daylight;
             Class C bridge decal lies flat and walkable across creek water).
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Small reusable botanical / rock micro-helpers
# ---------------------------------------------------------------------------
def draw_cobble(c: Canvas, cx: int, cy: int, rx: int, ry: int, warm_lit: bool = False) -> None:
    """3/4 rounded river stone with top highlight, mid body, dark front base & warm rim option."""
    stn = R["stone"]
    aka = R["aka"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(rx, 0.8)
            dy = (y - cy) / max(ry, 0.8)
            d2 = dx * dx + dy * dy
            if d2 > 1.05:
                continue
            if d2 > 0.78 or y == cy + ry:
                col = stn[0] if y >= cy else stn[1]
            elif y <= cy - max(1, ry // 2) and x <= cx + 1:
                col = aka[5] if warm_lit and y >= cy - 1 else stn[5]
                if x == cx - rx // 2 and y == cy - ry // 2:
                    col = stn[6]
            elif y >= cy + max(1, ry // 2) - 1:
                col = stn[2]
            else:
                col = aka[4] if (warm_lit and y < cy) else (stn[4] if (x + y) % 3 != 0 else stn[3])
            c.px(x, y, col)


def draw_grass_tuft(c: Canvas, bx: int, by: int, lush: bool = True) -> None:
    """Crisp pixel grass blades with dark base and sunlit tips."""
    fol = R["foliage"]
    grn = R["green"]
    c.px(bx, by, fol[1])
    c.px(bx - 1, by, fol[2])
    c.px(bx + 1, by, fol[1])
    c.px(bx - 1, by - 1, grn[3] if lush else fol[4])
    c.px(bx, by - 1, grn[4] if lush else fol[5])
    c.px(bx + 1, by - 1, fol[3])
    if lush:
        c.px(bx - 2, by - 2, grn[4])
        c.px(bx, by - 2, grn[5])
        c.px(bx + 2, by - 1, grn[3])


def draw_flower(c: Canvas, cx: int, cy: int, kind: str = "pink") -> None:
    """Tiny 3x3 / 4x4 woodland wildflower blossom with sunlit center."""
    yel = R["yellow"]
    if kind == "pink":
        pal = R["pink"]
        c.px(cx, cy - 1, pal[5])
        c.px(cx - 1, cy, pal[4])
        c.px(cx + 1, cy, pal[3])
        c.px(cx, cy + 1, pal[2])
        c.px(cx, cy, yel[5])
    elif kind == "blue":
        pal = R["blue"]
        c.px(cx, cy - 1, pal[5])
        c.px(cx - 1, cy, pal[4])
        c.px(cx + 1, cy, pal[3])
        c.px(cx, cy + 1, pal[2])
        c.px(cx, cy, yel[5])
    else:
        c.px(cx, cy - 1, yel[5])
        c.px(cx - 1, cy, yel[4])
        c.px(cx + 1, cy, yel[3])
        c.px(cx, cy + 1, R["orange"][3])
        c.px(cx, cy, R["orange"][4])


# ---------------------------------------------------------------------------
# 1. fm-w01-nat-pier.png — 48x32 (3x2, Class A)
# Sunlit plank creekside fishing dock with bamboo rod holder and galvanized fish bucket.
# ---------------------------------------------------------------------------
def make_nat_pier() -> Canvas:
    c = Canvas(3, 2)
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    mos = R["moss"]
    gls = R["glass"]
    tel = R["teal"]
    stl = R["steel"]
    strw = R["straw"]
    yel = R["yellow"]
    red = R["red"]
    wht = R["white"]

    # Shallow creek water ripples under pier pilings & bobber
    for rx, ry, rw in [(7, 28, 7), (18, 29, 8), (29, 28, 8), (38, 29, 7), (13, 25, 6), (25, 25, 6), (42, 27, 5)]:
        c.hline(rx, rx + rw, ry, gls[3])
        c.hline(rx + 1, rx + rw - 1, ry, tel[3])
        c.px(rx + 2, ry, gls[5])
        if rw >= 7:
            c.px(rx + rw - 2, ry - 1, gls[6])

    # Left creekbank stone & mossy earth abutment (x=1..7, y=6..26)
    for y in range(7, 26):
        xr = 7 if y < 22 else (6 if y < 24 else 4)
        xl = 2 if (8 < y < 23) else 3
        for x in range(xl, xr + 1):
            if x == xl or y == 25:
                c.px(x, y, wod[0])
            elif y <= 9:
                c.px(x, y, mos[4] if (x + y) % 2 == 0 else mos[3])
            elif y <= 13:
                c.px(x, y, mos[2] if x % 2 == 0 else R["soil"][3])
            else:
                c.px(x, y, R["soil"][2] if y < 21 else R["soil"][1])
    draw_cobble(c, 4, 21, 2, 2)
    draw_cobble(c, 5, 16, 2, 2)
    draw_grass_tuft(c, 4, 8, lush=True)

    # Four sturdy vertical timber pilings below dock apron (y=21..28)
    for px0 in (8, 19, 30, 39):
        for y in range(21, 29):
            for dx in range(4):
                x = px0 + dx
                if dx == 0 or dx == 3:
                    col = dwd[1] if y < 26 else gls[2]
                elif y >= 26:
                    # Wet mossy waterline
                    col = mos[1] if dx == 2 else mos[2]
                elif y == 21:
                    col = dwd[1]  # Under-deck shadow
                else:
                    col = wod[4] if dx == 1 else wod[2]
                c.px(x, y, col)
        # Waterline foam ring around piling
        c.px(px0 - 1, 28, gls[5])
        c.px(px0 + 4, 28, gls[4])
        c.hline(px0, px0 + 3, 29, gls[3])

    # Back stringer & top edge outline of pier deck (x=5..42, y=5..19)
    c.hline(5, 42, 5, dwd[2])
    c.vline(5, 6, 21, dwd[1])
    c.vline(43, 6, 21, dwd[1])

    # Vertical wooden deck planks (9 planks across x=6..42, each 4px wide with 1px seam)
    for y in range(6, 19):
        for x in range(6, 43):
            plank_idx = (x - 6) // 4
            in_plank = (x - 6) % 4
            if in_plank == 3 and x < 42:
                # Dark seam between planks
                col = wod[1] if y > 7 else wod[2]
            else:
                # Top-left warm sunlight gradient + slight plank-to-plank variation
                var = (plank_idx * 3) % 3
                if y == 6:
                    col = cha[7] if in_plank == 0 else cha[6]
                elif y == 18:
                    col = cha[6] if in_plank < 2 else ced[5]  # Front sunlit brow
                elif in_plank == 0:
                    col = cha[6] if var != 2 else ced[5]
                elif var == 0:
                    col = cha[5] if (y + plank_idx) % 4 != 0 else flw[4]
                elif var == 1:
                    col = ced[4] if (y + x) % 5 != 0 else cha[5]
                else:
                    col = flw[4] if (y % 4 != 0) else flw[3]
            c.px(x, y, col)

            # Nail heads at top and bottom of planks
            if in_plank in (1,) and y in (7, 17):
                c.px(x, y, wod[2])

    # Front 3/4 dock fascia beam & plank end-grain (y=19..21, x=6..42)
    for x in range(6, 43):
        in_plank = (x - 6) % 4
        # Plank end-grain lip at y=19
        c.px(x, 19, wod[1] if in_plank == 3 else (cha[4] if in_plank == 0 else cha[3]))
        # Horizontal timber fascia stringer at y=20..21
        c.px(x, 20, wod[3] if (x % 6 != 0) else wod[4])
        c.px(x, 21, dwd[1])

    # Back-left timber mooring post + coiled hemp rope (x=9..13, y=2..9)
    c.rect(9, 3, 12, 8, wod[3])
    c.vline(9, 3, 8, dwd[1])
    c.vline(12, 3, 8, dwd[1])
    c.hline(9, 12, 2, dwd[2])
    c.hline(10, 11, 3, cha[6])
    c.vline(10, 4, 8, wod[4])
    # Rope wrapped around post & coiled on deck
    c.hline(9, 12, 5, strw[4])
    c.px(9, 6, strw[3])
    c.px(12, 6, strw[2])
    for rx, ry, rc in [
        (12, 8, strw[4]), (13, 8, strw[5]), (14, 8, strw[3]),
        (11, 9, strw[3]), (12, 9, strw[5]), (13, 9, strw[2]), (14, 9, strw[4]),
        (12, 10, wod[1]), (13, 10, strw[2]), (14, 10, wod[1]),
    ]:
        c.px(rx, ry, rc)

    # Small red tackle box on deck (x=15..21, y=11..15)
    c.hline(16, 22, 16, wod[1])  # Contact shadow
    c.rect(15, 11, 21, 15, red[1])
    c.hline(16, 20, 11, red[4])
    c.hline(16, 20, 12, red[3])
    c.hline(16, 20, 13, dwd[1])  # Lid seam
    c.hline(16, 20, 14, red[2])
    c.px(18, 13, stl[5])  # Metal clasp
    c.hline(17, 19, 10, stl[3])  # Top handle

    # Galvanized metal fish bucket filled with creek water & silver fish tail (x=25..32, y=8..16)
    c.hline(26, 33, 17, wod[1])  # Contact shadow
    for y in range(9, 17):
        xl = 25 if y <= 13 else 26
        xr = 32 if y <= 13 else 31
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 16:
                col = stl[1]
            elif x == xl + 1:
                col = stl[5] if y < 14 else stl[4]
            elif x == xl + 2:
                col = stl[6] if y == 11 else stl[4]
            elif x == xr - 1:
                col = stl[2]
            else:
                col = stl[3] if y != 12 else stl[2]  # Ribbed band at y=12
            c.px(x, y, col)
    # Bucket top rim & water interior (y=8..10)
    c.hline(26, 31, 8, stl[2])
    c.px(25, 9, stl[2])
    c.px(32, 9, stl[1])
    c.hline(26, 31, 9, gls[4])
    c.hline(27, 30, 9, gls[5])
    c.hline(26, 31, 10, stl[5])
    # Little fish tail sticking out of bucket water!
    c.px(29, 7, R["blue"][3])
    c.px(30, 7, stl[5])
    c.px(30, 6, R["blue"][4])
    c.px(31, 6, stl[6])
    c.px(29, 8, stl[4])
    # Wire bail handle resting forward-right
    c.px(25, 10, stl[4])
    c.px(32, 10, stl[3])
    c.px(33, 11, stl[4])
    c.px(33, 12, stl[3])

    # Y-forked wooden rod holder mounted near front-right edge (x=36..39, y=10..18)
    c.vline(37, 13, 18, dwd[2])
    c.vline(38, 13, 18, wod[4])
    c.px(36, 11, wod[4])
    c.px(36, 12, wod[3])
    c.px(39, 11, wod[3])
    c.px(39, 12, dwd[2])

    # Warm segmented bamboo fishing rod angled from deck (33,16) through fork up-right to (45,3)
    rod_pts = [
        (33, 16), (34, 15), (35, 14), (36, 13), (37, 12), (38, 11),
        (39, 10), (40, 9), (41, 8), (42, 7), (43, 6), (44, 5), (45, 4), (46, 3),
    ]
    for idx, (rx, ry) in enumerate(rod_pts):
        if idx <= 2:
            # Cork grip & small brass reel
            c.px(rx, ry, cha[4] if idx == 0 else cha[6])
            c.px(rx, ry + 1, dwd[2])
        else:
            is_node = (idx % 3 == 0)
            c.px(rx, ry, cha[3] if is_node else yel[4])
            if idx < 10:
                c.px(rx + 1, ry, dwd[2] if is_node else yel[2])
    # Small spinning reel under grip
    c.px(35, 15, stl[4])
    c.px(36, 15, stl[2])

    # Taut fishing line dropping into water + red-and-white bobber float
    for ly in range(4, 25):
        if ly % 2 == 0:
            c.px(46, ly, wht[4])
        else:
            c.px(46, ly, gls[5])
    # Red & white bobber floating at (45..47, 25..27)
    c.px(46, 24, red[4])
    c.hline(45, 46, 25, red[4])
    c.px(47, 25, red[2])
    c.hline(45, 46, 26, wht[6])
    c.px(47, 26, wht[3])
    c.hline(44, 47, 27, gls[5])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-nat-boat.png — 48x32 (3x2, Class A)
# Charming weathered sky-blue wooden rowboat moored with wooden oars inside.
# ---------------------------------------------------------------------------
def make_nat_boat() -> Canvas:
    c = Canvas(3, 2)
    blu = R["blue"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    strw = R["straw"]
    stl = R["steel"]
    red = R["red"]

    # Gentle water ripples around hull base (y=26..29)
    for rx, ry, rw in [(4, 26, 8), (11, 28, 12), (24, 28, 13), (36, 26, 7), (7, 29, 10), (27, 29, 9)]:
        c.hline(rx, rx + rw, ry, gls[3])
        c.hline(rx + 2, rx + rw - 2, ry, tel[3])
        c.px(rx + 3, ry, gls[5])

    # Compute 3/4 skiff profile per x (x=3..41):
    # Stern transom at left (x=3..6), widest midships at x=21, pointed bow at right (x=41)
    def top_rim_y(x: int) -> int:
        if x <= 6:
            return 8 + (6 - x) // 2
        if x <= 26:
            t = (x - 19) / 14.0
            return int(round(6.0 + 1.5 * t * t))
        # Taper cleanly toward bow tip at (41, 11)
        t = (x - 26) / 15.0
        return int(round(6.5 + 4.5 * (t ** 1.35)))

    def near_rim_y(x: int) -> int:
        if x <= 6:
            return 19 - (6 - x) // 2
        if x <= 25:
            t = (x - 20) / 15.0
            return int(round(20.0 - 1.4 * t * t))
        t = (x - 25) / 16.0
        return int(round(19.6 - 7.6 * (t ** 1.25)))

    def keel_bot_y(x: int) -> int:
        if x <= 6:
            return 24 - (6 - x)
        if x <= 25:
            t = (x - 20) / 16.0
            return int(round(27.0 - 1.5 * t * t))
        t = (x - 25) / 16.0
        return int(round(26.6 - 7.6 * (t ** 1.3)))

    # 1) Interior wooden hull cavity (between top_rim_y and near_rim_y)
    for x in range(4, 41):
        yt = top_rim_y(x)
        yn = near_rim_y(x)
        for y in range(yt, yn + 1):
            if y == yt:
                # Outer dark contour of far gunwale
                c.px(x, y, til[0])
            elif y == yt + 1:
                # Cream-white painted far gunwale rail
                c.px(x, y, crm[6] if x < 32 else crm[5])
            elif y == yt + 2:
                # Inner far hull shadow under gunwale
                c.px(x, y, wod[1] if x % 4 == 0 else wod[2])
            elif y == yt + 3:
                # Far inner cedar plank wall with vertical hull ribs every 4px
                c.px(x, y, ced[4] if x % 4 == 0 else flw[2])
            else:
                # Interior floorboards / ribs
                if x % 4 == 0:
                    c.px(x, y, ced[3] if y < (yt + yn) // 2 + 2 else ced[2])
                elif (y - yt) % 2 == 0:
                    c.px(x, y, flw[3] if x < 33 else flw[2])
                else:
                    c.px(x, y, wod[3] if x < 33 else wod[2])

    # 2) Three wooden thwart seats inside cavity before near gunwale overlaps them!
    # Stern bench (x=6..9), mid bench 1 (x=15..18), mid bench 2 (x=27..30), bow deck triangle (x=36..40)
    for bx0, bx1 in [(6, 9), (15, 18), (27, 30)]:
        for x in range(bx0, bx1 + 1):
            yt = top_rim_y(x) + 2
            yn = near_rim_y(x) - 1
            for y in range(yt, yn + 1):
                if x == bx0:
                    c.px(x, y, cha[6] if y < yn - 1 else cha[5])
                elif x == bx1:
                    c.px(x, y, wod[2])  # Seat thickness edge
                else:
                    c.px(x, y, cha[5] if (x + y) % 3 != 0 else ced[5])
            # Dark shadow cast onto floor to the right of bench
            for y in range(yt + 1, yn + 1):
                if x == bx1 and bx1 + 1 < 39:
                    c.px(bx1 + 1, y, dwd[1])

    # Bow triangular deck cap (x=35..40)
    for x in range(35, 41):
        yt = top_rim_y(x) + 1
        yn = near_rim_y(x)
        for y in range(yt, yn):
            c.px(x, y, cha[6] if x == 35 else (cha[5] if y <= (yt + yn) // 2 else cha[4]))

    # 3) Pair of wooden oars resting lengthwise inside the boat
    # Back oar (y=11..12, blade on left x=9..15, shaft x=16..33, grip x=34..35)
    c.rect(9, 10, 14, 12, cha[6])
    c.hline(9, 14, 10, cha[7])
    c.hline(9, 14, 12, cha[4])
    c.hline(15, 34, 11, cha[5])
    c.hline(15, 34, 12, wod[2])
    c.px(23, 11, red[3])  # Leather oarlock collar
    c.px(24, 11, red[4])
    c.px(35, 11, cha[6])

    # Front oar (y=14..16, grip on left x=11..12, shaft x=13..28, blade on right x=29..35)
    c.px(11, 15, cha[6])
    c.hline(12, 28, 15, cha[6])
    c.hline(12, 28, 16, wod[2])
    c.px(20, 15, red[3])
    c.px(21, 15, red[4])
    c.rect(29, 14, 34, 16, cha[6])
    c.hline(29, 34, 14, cha[7])
    c.hline(29, 34, 16, cha[4])

    # 4) Stern wooden transom face on far left (x=3..6)
    for x in range(3, 7):
        yt = top_rim_y(x)
        yk = keel_bot_y(x)
        for y in range(yt, yk + 1):
            if x == 3 or y == yk:
                c.px(x, y, til[0])
            elif y <= yt + 1:
                c.px(x, y, crm[5])
            else:
                c.px(x, y, blu[2] if y < yk - 2 else blu[1])

    # 5) Exterior sky-blue lapstrake (clinker-built) front hull + cream near gunwale rail
    for x in range(5, 42):
        yn = near_rim_y(x)
        yk = keel_bot_y(x)
        for y in range(yn - 1, yk + 1):
            if y == yn - 1:
                # Inner bevel edge of near gunwale
                c.px(x, y, wod[2])
            elif y == yn:
                # Bright sunlit cream-white near gunwale rail
                c.px(x, y, crm[6] if x < 34 else cwh[5])
            elif y == yn + 1:
                # Lower shadow lip of cream rub-rail
                c.px(x, y, til[2] if x > 30 else til[3])
            elif y == yk:
                # Dark waterline / keel outline
                c.px(x, y, blu[0] if x % 3 != 0 else gls[2])
            else:
                # 3 overlapping sky-blue clinker plank strakes
                dy = y - (yn + 2)
                span = max(1, yk - (yn + 2))
                # Light curves brightly around the rounded right-center bow cheek (x=24..37)
                bow_lit = 14 <= x <= 36
                if dy == 0:
                    col = blu[5] if bow_lit else til[5]
                elif dy == 1:
                    col = blu[4] if bow_lit else blu[3]
                elif dy == 2:
                    # Lapstrake shadow line between upper and mid strake
                    col = blu[2] if (x % 6 != 0) else ced[4]  # Tiny weathered wood fleck
                elif dy == 3 and dy < span - 1:
                    col = til[5] if (18 <= x <= 34) else blu[3]
                elif dy == span - 1:
                    col = blu[1]
                else:
                    col = blu[2]
                c.px(x, y, col)

    # Raised wooden bow stem post at right tip (x=40..42, y=9..19)
    c.vline(41, 9, 18, cha[5])
    c.vline(42, 10, 17, dwd[2])
    c.px(41, 9, crm[6])
    c.px(40, 10, crm[6])
    # Iron oarlock pins on gunwales
    for ox, oy in [(21, 5), (22, 5), (21, 19), (22, 19)]:
        c.px(ox, oy, stl[4])
    c.px(21, 6, stl[2])
    c.px(21, 20, stl[2])

    # Mooring timber post at front-right (x=43..46, y=17..28) + draped rope from bow ring
    for y in range(17, 29):
        for x in range(43, 47):
            if x in (43, 46):
                c.px(x, y, dwd[1] if y < 27 else gls[2])
            elif y == 17:
                c.px(x, y, cha[6])
            elif y >= 26:
                c.px(x, y, R["moss"][2])
            else:
                c.px(x, y, wod[4] if x == 44 else wod[2])
    c.hline(43, 46, 16, dwd[2])
    c.hline(42, 47, 29, gls[4])
    # Rope catenary from bow iron ring (41, 13) to mooring post wrap (43..46, 20..21)
    c.px(41, 13, stl[5])
    for rx, ry in [(41, 14), (42, 16), (42, 18), (43, 19), (43, 20), (44, 20), (45, 20), (46, 20), (44, 21), (45, 21)]:
        c.px(rx, ry, strw[4] if (rx + ry) % 2 == 0 else strw[3])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-nat-picnic.png — 48x32 (3x2, Class A)
# Classic A-frame outdoor wooden picnic table laid with basket, lemonade, and sandwiches.
# ---------------------------------------------------------------------------
def make_nat_picnic() -> Canvas:
    c = Canvas(3, 2)
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    strw = R["straw"]
    red = R["red"]
    pnk = R["pink"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    mos = R["moss"]

    # Soft ground contact shadow under A-frame feet & front bench (y=27..30)
    c.hline(5, 43, 29, dwd[1])
    c.hline(7, 41, 30, mos[0])
    c.hline(8, 39, 28, dwd[0])

    # Back bench visible behind tabletop (x=6..41, y=5..8)
    c.hline(6, 41, 5, dwd[2])
    for x in range(6, 42):
        c.px(x, 6, cha[5] if x % 5 != 0 else ced[4])
        c.px(x, 7, wod[2])
    c.vline(5, 6, 7, dwd[1])
    c.vline(42, 6, 7, dwd[1])

    # Diagonal A-frame legs & horizontal support crossbars (drawn behind front bench, visible below y=19)
    for side_x0, dir_s in [(11, -1), (36, 1)]:
        # Outer diagonal leg sloping outward from under tabletop (y=19..29)
        for dy in range(0, 11):
            y = 19 + dy
            lx = side_x0 + (dir_s * (dy // 2))
            c.px(lx - 1, y, dwd[1])
            c.px(lx, y, cha[4] if dy > 5 else wod[3])
            c.px(lx + 1, y, wod[2])
            c.px(lx + 2, y, dwd[1])
        # Inner diagonal leg sloping inward toward center
        for dy in range(0, 10):
            y = 19 + dy
            ix = side_x0 - (dir_s * (2 + dy // 3))
            c.px(ix - 1, y, dwd[1])
            c.px(ix, y, wod[3])
            c.px(ix + 1, y, dwd[1])
    # Horizontal cross-beam tying back & front benches at y=22..23 (visible on outer ends x=4..9 and x=38..43)
    c.rect(6, 22, 12, 23, wod[2])
    c.rect(35, 22, 41, 23, wod[2])

    # Main 3/4 Tabletop (x=5..42, y=7..18 top plane, y=19..20 front apron thickness)
    c.hline(5, 42, 7, dwd[2])
    c.vline(4, 8, 20, dwd[1])
    c.vline(43, 8, 20, dwd[1])
    for y in range(8, 19):
        plank_seam = y in (11, 15)
        for x in range(5, 43):
            if plank_seam:
                c.px(x, y, wod[2] if x % 7 != 0 else dwd[2])
            elif y in (8, 12, 16):
                # Sunlit leading bevel of each horizontal plank
                c.px(x, y, cha[7] if (x < 28 and x % 6 != 0) else cha[6])
            elif y == 18:
                # Front sunlit brow
                c.px(x, y, cha[6] if x % 4 != 0 else ced[5])
            else:
                c.px(x, y, cha[5] if ((x + y * 3) % 5 != 0) else flw[4])
    # Tabletop front thickness (y=19..20)
    for x in range(5, 43):
        c.px(x, 19, cha[3] if x % 8 != 0 else wod[3])
        c.px(x, 20, dwd[1])

    # Red-and-cream gingham picnic runner cloth draped across center (x=16..32, y=7..21)
    for y in range(7, 22):
        for x in range(16, 33):
            if x in (16, 32) and y >= 19:
                c.px(x, y, red[1])
                continue
            gx = (x - 16) // 2
            gy = (y - 7) // 2
            even_x = (gx % 2 == 0)
            even_y = (gy % 2 == 0)
            if y >= 19:
                # Front vertical overhang shaded 1 step darker
                if even_x and even_y:
                    col = crm[4]
                elif even_x or even_y:
                    col = pnk[3]
                else:
                    col = red[2]
            else:
                if even_x and even_y:
                    col = crm[6]
                elif even_x or even_y:
                    col = pnk[4]
                else:
                    col = red[3]
            c.px(x, y, col)
    # Cloth border & tiny white fringe dots at y=21
    c.vline(15, 8, 20, red[1])
    c.vline(33, 8, 20, red[1])
    for fx in range(17, 32, 2):
        c.px(fx, 21, crm[5])

    # Front attached wooden bench (x=3..44, y=22..25 top plane, y=26..27 front edge)
    c.hline(3, 44, 22, dwd[2])
    c.vline(2, 23, 26, dwd[1])
    c.vline(45, 23, 26, dwd[1])
    for x in range(3, 45):
        c.px(x, 23, cha[7] if x < 32 else cha[6])
        c.px(x, 24, cha[5] if x % 5 != 0 else flw[4])
        c.px(x, 25, cha[6])
        c.px(x, 26, cha[3])
        c.px(x, 27, dwd[1])
        if x in (10, 37):
            c.px(x, 24, wod[2])  # Bolt heads

    # --- Picnic props on tabletop ---
    # 1) Woven wicker picnic basket on left (x=7..14, y=4..14)
    c.hline(8, 15, 15, wod[1])  # Shadow on tabletop
    for y in range(7, 15):
        for x in range(7, 15):
            if x in (7, 14) or y == 14:
                c.px(x, y, wod[1])
            elif y == 7:
                # Split hinged wicker lid
                c.px(x, y, strw[5] if x != 10 else wod[2])
            elif y == 8:
                c.px(x, y, cha[6] if x != 10 else wod[1])
            else:
                # Woven basket lattice texture
                c.px(x, y, cha[6] if (x + y) % 2 == 0 else cha[4])
    # Red napkin corner & arched wicker handle
    c.px(13, 8, red[4])
    c.px(14, 8, pnk[5])
    c.px(14, 9, red[3])
    c.hline(9, 12, 4, wod[2])
    c.hline(9, 12, 5, cha[7])
    c.vline(9, 5, 6, cha[6])
    c.vline(12, 5, 6, wod[3])

    # 2) Ceramic plate with club sandwiches on center cloth (x=18..25, y=10..16)
    c.ellipse(21.5, 13.5, 4.0, 2.5, crm[2])
    c.ellipse(21.5, 13.0, 3.6, 2.2, wht[5])
    c.ellipse(21.5, 12.8, 2.6, 1.5, wht[6])
    # Two stacked triangular sandwiches (golden bread, green lettuce, red tomato)
    c.hline(19, 22, 11, strw[5])
    c.hline(19, 21, 10, cha[6])
    c.px(20, 12, grn[4])
    c.px(21, 12, red[4])
    c.px(19, 12, yel[4])
    c.hline(21, 24, 12, strw[5])
    c.hline(22, 24, 13, grn[4])
    c.px(23, 13, red[4])
    c.hline(21, 24, 14, cha[5])

    # 3) Glass lemonade pitcher + two tumblers on right (x=28..40, y=5..16)
    c.hline(29, 34, 15, wod[1])
    # Pitcher body (x=28..33, y=6..14)
    for y in range(6, 15):
        for x in range(28, 34):
            if x in (28, 33) or y == 14:
                c.px(x, y, gls[3] if x == 28 else gls[2])
            elif y <= 7:
                c.px(x, y, gls[6] if x <= 30 else gls[4])
            elif y == 8:
                c.px(x, y, yel[5])  # Lemonade meniscus
            else:
                c.px(x, y, yel[5] if x == 29 else (yel[4] if y < 12 else org[4]))
    # Pitcher glass specular highlight, spout, lemon slice & handle
    c.vline(29, 7, 12, wht[6])
    c.px(27, 6, gls[5])  # Spout lip
    c.px(31, 9, org[5])  # Floating lemon slice
    c.px(32, 10, yel[5])
    c.px(34, 8, gls[5])  # Glass handle
    c.vline(35, 8, 12, gls[4])
    c.px(34, 12, gls[3])

    # Two small lemonade tumblers (x=36..38, y=11..15) and (x=39..41, y=9..13)
    for gx, gy in [(36, 11), (39, 9)]:
        c.rect(gx, gy, gx + 2, gy + 4, gls[3])
        c.px(gx + 1, gy, gls[6])
        c.hline(gx, gx + 1, gy + 1, yel[5])
        c.hline(gx + 1, gx + 1, gy + 2, yel[4])
        c.px(gx, gy + 2, wht[6])
        c.px(gx + 1, gy + 3, org[4])

    # Grass tufts by table feet
    draw_grass_tuft(c, 5, 29, lush=True)
    draw_grass_tuft(c, 42, 29, lush=True)

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-nat-tent.png — 48x48 (3x3, Class A)
# Cozy pitched cream canvas bell tent with rolled flap, lantern, and sleeping mat.
# ---------------------------------------------------------------------------
def make_nat_tent() -> Canvas:
    c = Canvas(3, 3)
    strw = R["straw"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    aka = R["aka"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    mid = R["midori"]
    fol = R["foliage"]
    mos = R["moss"]
    blu = R["blue"]
    red = R["red"]
    stl = R["steel"]

    # Ground shadow & lush camp meadow base ellipse (y=36..44)
    c.ellipse(24.5, 40.0, 19.5, 4.5, mos[0])
    c.ellipse(24.0, 39.5, 18.0, 4.0, dwd[1])

    # Back guy-lines (drawn behind tent body)
    c.line(8, 25, 3, 35, strw[3])
    c.line(39, 25, 44, 35, strw[2])
    # Wooden tent pegs in grass
    for px, py in [(2, 35), (44, 35), (4, 41), (43, 41)]:
        c.vline(px, py, py + 2, cha[5])
        c.px(px + 1, py + 1, wod[2])
        c.px(px, py, cha[7])

    # 1) Vertical lower bell-tent canvas wall (x=7..40, y=25..39)
    for y in range(25, 41):
        # Curved 3/4 elliptical bottom hem of bell tent
        for x in range(7, 41):
            dx = (x - 23.5) / 17.0
            hem_y = int(round(37.5 + 2.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > hem_y:
                continue
            if x in (7, 40) or y == hem_y:
                col = wod[1] if x < 34 else strw[0]
            elif x < 14:
                col = crm[5] if (x + y) % 4 != 0 else strw[4]
            elif x < 31:
                col = strw[4] if y < hem_y - 1 else strw[3]
            elif x < 37:
                col = kin[3] if y < hem_y - 1 else kin[2]
            else:
                col = strw[2]
            # Subtle warm lantern glow on right-front wall near (34..38, 32..38)
            if 32 <= x <= 38 and 31 <= y <= 38 and x != 40 and y != hem_y:
                if (x - 35) ** 2 + (y - 35) ** 2 <= 10:
                    col = aka[6] if x <= 35 else aka[5]
            c.px(x, y, col)

    # Vertical seam lines on bell wall
    for sx in (12, 35):
        for y in range(27, 39):
            if c.get_a(sx, y) == 255:
                c.px(sx, y, strw[2] if sx == 12 else strw[1])

    # 2) Conical pitched bell-tent roof canopy (peak at (23.5, 6), eaves at x=6..41, y=24..27)
    peak_x, peak_y = 23.5, 6.0
    for y in range(6, 28):
        t = (y - peak_y) / 19.0  # 0 at peak -> 1 at eave
        half_w = 1.2 + 16.8 * (t ** 0.92)
        # Eave droops forward in 3/4 view along elliptical arc
        xl = int(round(peak_x - half_w))
        xr = int(round(peak_x + half_w))
        for x in range(xl, xr + 1):
            dx_norm = (x - peak_x) / max(half_w, 1.0)
            eave_y = int(round(23.8 + 2.8 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
            if y > eave_y + 1:
                continue

            # Scalloped sage-green valance trim at eave_y..eave_y+1
            if y >= eave_y:
                scallop = ((x // 3) % 2 == 0)
                if y == eave_y + 1 and not scallop:
                    continue
                if x == xl or x == xr:
                    col = fol[1]
                elif y == eave_y + 1 or not scallop:
                    col = mid[2]
                else:
                    col = mid[5] if dx_norm < 0.0 else (mid[4] if dx_norm < 0.5 else mid[3])
                c.px(x, y, col)
                continue

            # Outer roof slope contour
            if x == xl or x == xr:
                c.px(x, y, strw[1] if x == xl else strw[0])
                continue

            # Radial canvas panel seams radiating from peak
            angle_slot = dx_norm
            is_seam = (
                abs(angle_slot + 0.58) < 0.045
                or abs(angle_slot + 0.16) < 0.04
                or abs(angle_slot - 0.22) < 0.04
                or abs(angle_slot - 0.60) < 0.045
            ) and y > 8

            if is_seam:
                col = strw[3] if dx_norm < 0 else kin[2]
            elif dx_norm < -0.58:
                # Far-left sunlit facet
                col = crm[6] if (x + y) % 5 != 0 else yel[5]
            elif dx_norm < -0.16:
                # Bright warm sunlit front-left panel
                col = yel[5] if y < 14 else (crm[6] if (x * 3 + y) % 4 != 0 else strw[5])
            elif dx_norm < 0.22:
                # Front-center panel
                col = strw[5] if (x + y) % 3 != 0 else crm[5]
            elif dx_norm < 0.60:
                # Front-right warm mid-tone panel
                col = strw[4] if (x + y) % 4 != 0 else kin[3]
            else:
                # Far-right shaded panel
                col = strw[2] if y > 16 else kin[2]
            c.px(x, y, col)

    # Wooden center pole finial & fluttering red camp pennant at peak (x=22..29, y=2..6)
    c.vline(23, 2, 6, cha[6])
    c.vline(24, 3, 6, wod[3])
    c.px(23, 2, yel[5])
    # Triangular pennant flag pointing right
    c.hline(25, 28, 3, red[4])
    c.hline(25, 29, 4, red[3])
    c.hline(25, 27, 5, red[2])
    c.px(25, 3, red[5])

    # 3) Open A-shaped front entrance doorway (apex at (23.5, 17), base x=17..30, y=40)
    for y in range(17, 41):
        hw = 0.5 + (y - 17) * 0.28
        lx = int(round(23.5 - hw))
        rx = int(round(23.5 + hw))
        for x in range(lx, rx + 1):
            # Cozy dark tent interior + visible center wood pole back inside
            if x == 23 and y < 31:
                c.px(x, y, wod[3])
            elif x == 24 and y < 31:
                c.px(x, y, dwd[2])
            else:
                c.px(x, y, dwd[1] if y < 26 else dwd[2])

    # Cozy quilted sleeping mat, red-striped camp blanket & white pillow inside doorway (y=30..41)
    # Pillow at back of mat (x=21..26, y=30..32)
    c.rect(21, 30, 26, 32, crm[5])
    c.hline(22, 25, 30, crm[6])
    c.hline(21, 26, 32, crm[3])
    # Quilted sky-blue sleeping bag/mat extending slightly across threshold (x=18..29, y=33..41)
    for y in range(33, 42):
        inset = 1 if y <= 34 else 0
        for x in range(18 + inset, 30 - inset):
            if x in (18 + inset, 29 - inset) or y == 41:
                col = blu[1]
            elif y in (34, 35):
                # Warm red camp blanket stripe
                col = red[4] if x < 25 else red[3]
            elif (x + y) % 3 == 0:
                col = blu[3]  # Quilted stitch diamond
            else:
                col = blu[5] if x < 24 else blu[4]
            c.px(x, y, col)

    # Rolled-back canvas door flaps tied on left & right of entrance
    for side in (-1, 1):
        for dy in range(0, 22):
            y = 18 + dy
            cx_flap = int(round(23.5 + side * (0.8 + dy * 0.29)))
            for off in (-1, 0, 1):
                fx = cx_flap + off
                if off == -side:
                    col = wod[2]
                elif off == 0:
                    col = crm[6] if side == -1 else strw[5]
                else:
                    col = strw[4] if side == -1 else strw[3]
                c.px(fx, y, col)
            # Reddish leather tie toggles at dy=8 and dy=15
            if dy in (8, 15):
                c.hline(cx_flap - 1, cx_flap + 1, y, aka[3])
                c.px(cx_flap, y, aka[5])

    # Front guy-lines stretching to bottom-left (4,41) and bottom-right (43,41)
    c.line(8, 27, 4, 41, strw[4])
    c.line(39, 27, 43, 41, strw[3])

    # 4) Glowing brass/iron camp lantern sitting on flat stone by right entrance (x=33..37, y=32..41)
    draw_cobble(c, 35, 41, 3, 2)
    # Lantern base & cap
    c.hline(34, 36, 33, stl[3])
    c.px(35, 32, stl[4])  # Handle ring
    c.hline(33, 37, 34, stl[2])
    c.hline(33, 37, 39, stl[2])
    c.hline(34, 36, 40, stl[1])
    # Warm glowing glass globe (y=35..38)
    for y in range(35, 39):
        c.px(33, y, stl[1])
        c.px(37, y, stl[1])
        c.px(34, y, yel[5] if y <= 37 else aka[6])
        c.px(35, y, crm[6] if y == 36 else yel[5])
        c.px(36, y, aka[6] if y <= 37 else aka[5])

    # Meadow grass tufts & tiny campfire wildflowers around tent perimeter
    for gx, gy in [(6, 40), (12, 42), (31, 42), (41, 40)]:
        draw_grass_tuft(c, gx, gy, lush=True)
    draw_flower(c, 10, 41, "yellow")
    draw_flower(c, 39, 41, "pink")

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-nat-fire.png — 32x32 (2x2, Class A)
# Stone-ringed outdoor campfire roasting fish and marshmallows on wooden skewers.
# ---------------------------------------------------------------------------
def make_nat_fire() -> Canvas:
    c = Canvas(2, 2)
    stn = R["stone"]
    sol = R["soil"]
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    stl = R["steel"]

    # Ground scorched earth & warm ash bed ellipse (cx=15.5, cy=21.5, rx=12, ry=6.5)
    c.ellipse(16.0, 22.0, 12.5, 6.8, dwd[0])
    c.ellipse(15.5, 21.0, 11.0, 5.8, sol[1])
    c.ellipse(15.5, 20.5, 8.5, 4.2, dwd[1])

    # Back-row river cobbles of the fire ring (warm firelight on inner bottom faces)
    for sx, sy, rx, ry in [(8, 17, 3, 2), (13, 15, 3, 2), (19, 15, 3, 2), (24, 17, 3, 2)]:
        draw_cobble(c, sx, sy, rx, ry, warm_lit=True)

    # Rustic forked wooden Y-props on left (x=3..5, y=10..24) & right (x=26..28, y=11..24)
    # Left forked prop
    c.vline(4, 12, 24, wod[3])
    c.vline(5, 13, 24, dwd[2])
    c.px(3, 10, cha[5])
    c.px(3, 11, wod[4])
    c.px(5, 10, wod[4])
    c.px(5, 11, dwd[2])
    # Right forked prop
    c.vline(27, 13, 24, wod[4])
    c.vline(28, 14, 24, dwd[2])
    c.px(26, 11, cha[5])
    c.px(26, 12, wod[3])
    c.px(28, 11, wod[3])
    c.px(28, 12, dwd[2])

    # Charred crossed firewood logs & glowing red/amber coals inside ring (y=17..23)
    c.line(9, 22, 22, 18, dwd[2])
    c.line(9, 23, 22, 19, dwd[1])
    c.line(10, 18, 22, 22, wod[2])
    c.line(10, 19, 22, 23, dwd[1])
    # Log end rings & glowing coal fissures
    for ex, ey, ec in [
        (9, 22, cha[4]), (22, 18, cha[4]), (10, 18, cha[5]), (22, 22, cha[3]),
        (13, 20, red[4]), (14, 21, org[5]), (15, 20, yel[5]), (16, 21, red[4]),
        (17, 20, org[4]), (18, 21, red[3]), (15, 22, mpl[4]), (12, 21, mpl[5]),
    ]:
        c.px(ex, ey, ec)

    # Layered pixel-art campfire flames (x=10..21, y=7..20)
    # Outer crimson / maple flame silhouette
    flame_rows = [
        (7, 15, 15),
        (8, 15, 16),
        (9, 14, 16),
        (10, 12, 18),
        (11, 12, 19),
        (12, 11, 19),
        (13, 11, 20),
        (14, 10, 21),
        (15, 10, 21),
        (16, 10, 21),
        (17, 11, 20),
        (18, 11, 20),
        (19, 12, 19),
        (20, 13, 18),
    ]
    for fy, x0, x1 in flame_rows:
        for fx in range(x0, x1 + 1):
            dist_edge = min(fx - x0, x1 - fx)
            if fy <= 9:
                col = org[4] if dist_edge == 0 else yel[5]
            elif dist_edge == 0:
                col = mpl[4] if fy < 15 else mpl[3]
            elif dist_edge == 1:
                col = red[4] if fy < 13 else org[4]
            elif dist_edge == 2:
                col = org[5] if fy < 14 else aka[6]
            else:
                col = crm[6] if (15 <= fy <= 18 and 14 <= fx <= 16) else yel[5]
            c.px(fx, fy, col)
    # Secondary side flame tongues for lively asymmetric shape
    c.px(11, 11, mpl[4])
    c.px(19, 10, mpl[5])
    c.px(20, 11, org[4])
    c.px(20, 12, org[5])
    # Floating sparks
    c.px(13, 5, org[5])
    c.px(18, 6, yel[5])
    c.px(16, 4, mpl[5])

    # Skewer 1 (left): Wooden spit resting in left fork roasting a plump creek trout (x=4..13, y=6..14)
    c.line(3, 12, 13, 7, cha[5])
    # Plump diagonal roasted fish body centered around (8..12, 7..11)
    fish_px = [
        (6, 9, blu[3]), (7, 8, blu[4]), (8, 8, blu[3]), (9, 7, blu[4]), (10, 7, stl[4]),
        (7, 9, cha[6]), (8, 9, aka[6]), (9, 8, cha[6]), (10, 8, aka[7]), (11, 8, cha[5]),
        (8, 10, cha[4]), (9, 9, cha[3]), (10, 9, cha[5]), (11, 9, dwd[2]),  # Crispy sear marks
        (11, 7, dwd[1]),  # Fish eye
        (5, 9, blu[3]), (5, 10, cha[5]), (6, 11, cha[4]),  # Forked fish tail fin
    ]
    for fx, fy, fc in fish_px:
        c.px(fx, fy, fc)

    # Skewer 2 (right): Angled twig roasting two golden-toasted marshmallows (x=19..28, y=7..13)
    c.line(28, 12, 19, 7, cha[5])
    # Marshmallow 1 at (22..24, 8..10) & Marshmallow 2 at (19..21, 6..8)
    for mx, my in [(22, 8), (19, 6)]:
        c.rect(mx, my, mx + 2, my + 2, wht[6])
        c.px(mx, my, cha[6])      # Golden toasted caramel top-left!
        c.px(mx + 1, my, aka[6])
        c.px(mx + 2, my + 2, crm[3])
        c.px(mx + 2, my + 1, crm[4])

    # Front-row chunky 3D river cobbles closing the 3/4 circle (y=19..28)
    for sx, sy, rx, ry in [
        (5, 21, 3, 2),
        (8, 24, 3, 3),
        (13, 26, 3, 2),
        (18, 26, 3, 2),
        (23, 24, 3, 3),
        (26, 21, 3, 2),
    ]:
        draw_cobble(c, sx, sy, rx, ry, warm_lit=False)
        # Warm inner top rim catching firelight
        if sy >= 24:
            c.px(sx, sy - ry, aka[5])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-nat-sign.png — 32x48 (2x3, Class A)
# Rustic wooden trailhead signpost pointing toward farm, orchard, lake, and village.
# ---------------------------------------------------------------------------
def make_nat_sign() -> Canvas:
    c = Canvas(2, 3)
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    aka = R["aka"]
    blu = R["blue"]
    til = R["tile"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    crm = R["cream"]
    wht = R["white"]
    stl = R["steel"]

    # Ground mossy base shadow (y=40..45)
    c.ellipse(16.0, 42.5, 10.5, 3.0, mos[0])
    c.ellipse(15.5, 42.0, 9.0, 2.4, dwd[1])

    # Central square-hewn timber post (x=13..18, y=5..42)
    for y in range(6, 43):
        c.px(13, y, dwd[1])
        c.px(14, y, ced[5] if y % 7 != 0 else cha[5])  # Sunlit left bevel
        c.px(15, y, wod[5] if (y % 5 != 0) else wod[4])
        c.px(16, y, wod[4] if (y % 6 != 0) else wod[3])
        c.px(17, y, wod[2])  # Right shaded bevel
        c.px(18, y, dwd[1])
    # Chamfered pyramid post finial cap (x=12..19, y=3..6) with mossy patch
    c.hline(15, 16, 2, dwd[2])
    c.hline(14, 17, 3, cha[7])
    c.px(17, 3, cha[4])
    c.hline(13, 18, 4, cha[6])
    c.px(17, 4, cha[3])
    c.px(18, 4, wod[2])
    c.hline(12, 19, 5, dwd[2])
    c.hline(13, 16, 5, cha[5])
    c.hline(17, 18, 5, wod[3])
    # Tiny moss tuft perched on left finial cap
    c.px(13, 4, mos[4])
    c.px(14, 4, mos[5])

    # Helper for directional arrow plank with crisp 3/4 top bevel, wood grain, nail & painted icon
    def draw_arrow_board(
        x0: int,
        x1: int,
        y0: int,
        point_dir: int,  # +1 right, -1 left
        pal_top: RGBA,
        pal_hi: RGBA,
        pal_mid: RGBA,
        pal_sh: RGBA,
        outline: RGBA,
    ) -> None:
        # Board height = 6px (y0 = top 3/4 thickness edge, y0+1..y0+4 = front face, y0+5 = bottom outline)
        for dy in range(6):
            y = y0 + dy
            # Arrow chevron tip taper on pointing end
            tip_trim = abs(dy - 3) if dy >= 1 else 2
            lx = (x0 + tip_trim) if point_dir == -1 else x0
            rx = (x1 - tip_trim) if point_dir == 1 else x1
            for x in range(lx, rx + 1):
                if x == lx or x == rx or dy == 5:
                    col = outline
                elif dy == 0:
                    col = pal_top
                elif dy == 1:
                    col = pal_hi if (x + y) % 5 != 0 else pal_mid
                elif dy == 4:
                    col = pal_sh
                else:
                    col = pal_mid if (x * 3 + dy) % 4 != 0 else pal_sh
                c.px(x, y, col)
        # Cast 1px drop shadow onto central post right below board
        for sx in range(max(13, x0), min(18, x1) + 1):
            if y0 + 6 < 42:
                c.px(sx, y0 + 6, dwd[1])
        # Iron nails fastening board to post
        c.px(15, y0 + 2, stl[5])
        c.px(16, y0 + 3, dwd[1])

    # Sign 1 (y=8..13, pointing RIGHT -> Orchard / Apple icon)
    draw_arrow_board(11, 28, 8, +1, cha[7], cha[6], cha[5], cha[3], dwd[1])
    # Tiny red apple emblem at x=22..24, y=10..12 + faux pixel lettering at x=13..20
    c.rect(22, 10, 23, 11, red[4])
    c.px(23, 9, grn[4])
    for lx in (13, 14, 17, 18, 20):
        c.px(lx, 11, wod[1])

    # Sign 2 (y=15..20, pointing LEFT -> Farm / Sprout icon)
    draw_arrow_board(3, 20, 15, -1, ced[6], ced[5], ced[4], wod[3], dwd[1])
    # Green leaf sprout icon at x=7..8, y=17..18 + faux pixel lettering at x=10..18
    c.px(7, 17, grn[5])
    c.px(8, 18, grn[4])
    c.px(7, 18, fol[3])
    for lx in (10, 12, 13, 17, 18):
        c.px(lx, 18, dwd[2])

    # Sign 3 (y=22..27, pointing RIGHT -> Lake / Sky-blue weathered board with wave)
    draw_arrow_board(12, 29, 22, +1, blu[5], til[6], blu[4], blu[2], blu[0])
    # Tiny white wave crest at x=22..25, y=25 + faux white lettering
    c.px(22, 25, wht[6])
    c.px(23, 24, wht[6])
    c.px(24, 25, wht[5])
    for lx in (14, 17, 18, 20):
        c.px(lx, 25, wht[5])

    # Sign 4 (y=29..34, pointing LEFT -> Village / Warm amber board)
    draw_arrow_board(4, 19, 29, -1, aka[7], aka[6], aka[5], aka[3], dwd[1])
    # Tiny cottage roof triangle icon at x=8..10, y=31..32
    c.px(9, 31, red[4])
    c.hline(8, 10, 32, crm[5])
    for lx in (12, 13, 17):
        c.px(lx, 32, dwd[2])

    # Stone & wildflower trailhead cairn hugging post base (y=37..44)
    draw_cobble(c, 11, 41, 3, 2)
    draw_cobble(c, 20, 41, 3, 2)
    draw_cobble(c, 15, 42, 3, 2)
    draw_grass_tuft(c, 8, 42, lush=True)
    draw_grass_tuft(c, 23, 42, lush=True)
    draw_grass_tuft(c, 13, 40, lush=False)
    draw_flower(c, 7, 40, "yellow")
    draw_flower(c, 24, 40, "pink")
    draw_flower(c, 18, 39, "blue")

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-nat-swing.png — 48x48 (3x3, Class A)
# A-frame timber porch swing bench hung on iron chains with floral cushions.
# ---------------------------------------------------------------------------
def make_nat_swing() -> Canvas:
    c = Canvas(3, 3)
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    crm = R["cream"]
    pnk = R["pink"]
    blu = R["blue"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]

    # Ground shadows under A-frame feet and directly under suspended swing seat!
    c.ellipse(23.5, 41.5, 11.5, 2.2, mos[0])
    c.ellipse(23.5, 41.5, 9.0, 1.5, dwd[1])
    for fx, fy in [(5, 43), (13, 38), (34, 38), (42, 43)]:
        c.ellipse(fx, fy, 3.0, 1.5, dwd[1])

    # 1) Rear A-frame diagonal timber legs (drawn first so bench & chains sit in front!)
    # Left-rear leg: from top beam (10, 9) sloping back-inward to (14, 38)
    for dy in range(0, 30):
        y = 9 + dy
        rx = 10 + (dy * 4) // 29
        c.px(rx - 1, y, dwd[1])
        c.px(rx, y, wod[3])
        c.px(rx + 1, y, wod[2])
        c.px(rx + 2, y, dwd[1])
    # Right-rear leg: from top beam (37, 9) sloping back-inward to (33, 38)
    for dy in range(0, 30):
        y = 9 + dy
        rx = 37 - (dy * 4) // 29
        c.px(rx - 1, y, dwd[1])
        c.px(rx, y, wod[3])
        c.px(rx + 1, y, wod[2])
        c.px(rx + 2, y, dwd[1])

    # Side A-frame horizontal tie-bars connecting front & rear legs (y=26..27)
    c.rect(7, 26, 13, 27, wod[3])
    c.hline(7, 13, 25, dwd[2])
    c.rect(34, 26, 40, 27, wod[3])
    c.hline(34, 40, 25, dwd[2])

    # 2) Iron suspension chains dropping from top beam (x=15 and x=32, y=10..26)
    for cx_ch in (15, 32):
        # Upper vertical chain links (y=10..21)
        for y in range(10, 22):
            if y % 2 == 0:
                c.px(cx_ch, y, stl[5])
                c.px(cx_ch + 1, y, stl[1])
            else:
                c.px(cx_ch, y, stl[2])
                c.px(cx_ch - 1, y, stl[3])
        # Y-split lower chains to backrest corner & front armrest (y=22..28)
        c.line(cx_ch, 21, cx_ch - (2 if cx_ch == 15 else -2), 27, stl[4])
        c.line(cx_ch, 21, cx_ch + (1 if cx_ch == 15 else -1), 24, stl[3])

    # 3) Suspended Slatted Wooden Porch Swing Bench (x=12..35, y=19..34 — clearly hovering above y=41!)
    # Sculpted curved top crest rail of backrest (x=13..34, y=19..21)
    c.hline(14, 33, 19, dwd[2])
    c.hline(17, 30, 18, dwd[2])
    c.hline(17, 30, 19, cha[7])
    for x in range(14, 34):
        c.px(x, 20, cha[6] if x < 28 else cha[5])
    # Vertical slatted wooden backrest (x=14..33, y=21..28)
    c.vline(13, 20, 33, dwd[1])
    c.vline(34, 20, 33, dwd[1])
    for y in range(21, 29):
        for x in range(14, 34):
            slat = (x - 14) % 3
            if slat == 2:
                # Open air gap / dark groove between vertical slats
                c.px(x, y, dwd[2] if y > 21 else dwd[1])
            elif slat == 0:
                c.px(x, y, cha[6] if y < 26 else cha[5])
            else:
                c.px(x, y, flw[4] if y < 26 else flw[3])

    # Bench seat horizontal slats (3/4 top plane: x=14..33, y=29..32) + front apron (y=33..34)
    for x in range(14, 34):
        c.px(x, 29, wod[2])  # Back crease shadow
        c.px(x, 30, cha[6] if x % 4 != 0 else ced[5])
        c.px(x, 31, cha[5] if x % 5 != 0 else flw[4])
        c.px(x, 32, cha[7] if x < 29 else cha[6])  # Sunlit front edge of seat
        c.px(x, 33, cha[3])  # Front apron face
        c.px(x, 34, dwd[1])  # Crisp bottom outline of hovering bench!

    # Two plump cozy floral throw cushions on the swing bench!
    # Left cushion: Cream with rose-pink blossom (x=16..22, y=23..30)
    for y in range(23, 31):
        for x in range(16, 23):
            if (x in (16, 22) and y in (23, 30)):
                continue
            if x == 16 or y == 23:
                col = crm[6]
            elif x == 22 or y == 30:
                col = crm[3]
            else:
                col = crm[5]
            c.px(x, y, col)
    draw_flower(c, 19, 26, "pink")
    c.px(18, 28, grn[4])
    c.px(20, 27, grn[3])

    # Right cushion: Soft sky-blue with sunny yellow blossom (x=25..31, y=23..30)
    for y in range(23, 31):
        for x in range(25, 32):
            if (x in (25, 31) and y in (23, 30)):
                continue
            if x == 25 or y == 23:
                col = blu[5]
            elif x == 31 or y == 30:
                col = blu[2]
            else:
                col = blu[4]
            c.px(x, y, col)
    draw_flower(c, 28, 26, "yellow")
    c.px(27, 28, grn[4])

    # Scrolled wooden armrests on left (x=12..14, y=26..33) & right (x=33..35, y=26..33)
    for ax in (12, 33):
        c.hline(ax, ax + 2, 26, cha[7])
        c.hline(ax, ax + 2, 27, cha[5])
        c.px(ax, 28, stl[4])  # Chain attachment bolt
        c.vline(ax + 1, 28, 32, wod[3])
        c.vline(ax + 2, 28, 32, dwd[1])

    # 4) Front A-frame diagonal timber legs (sloping outward toward viewer!)
    # Left-front leg: from top beam (9, 9) down-outward to (4, 43)
    for dy in range(0, 35):
        y = 9 + dy
        fx = 9 - (dy * 5) // 34
        c.px(fx - 1, y, dwd[1])
        c.px(fx, y, cha[6] if dy % 6 != 0 else ced[5])
        c.px(fx + 1, y, cha[4])
        c.px(fx + 2, y, wod[2])
        c.px(fx + 3, y, dwd[1])
    # Right-front leg: from top beam (38, 9) down-outward to (43, 43)
    for dy in range(0, 35):
        y = 9 + dy
        fx = 38 + (dy * 5) // 34
        c.px(fx - 2, y, dwd[1])
        c.px(fx - 1, y, cha[5])
        c.px(fx, y, cha[4] if dy % 6 != 0 else wod[4])
        c.px(fx + 1, y, wod[2])
        c.px(fx + 2, y, dwd[1])

    # Climbing flowering rose/ivy vine wrapping the right front leg (y=15..39)
    vine_pts = [
        (39, 15), (40, 17), (39, 19), (38, 21), (39, 23), (41, 25),
        (41, 28), (40, 30), (41, 33), (42, 35), (42, 38),
    ]
    for idx, (vx, vy) in enumerate(vine_pts):
        c.px(vx, vy, fol[4])
        c.px(vx + 1, vy + 1, grn[4] if idx % 2 == 0 else fol[3])
        if idx in (1, 4, 7):
            c.px(vx + 1, vy, pnk[5])
            c.px(vx, vy + 1, pnk[3])

    # 5) Heavy overhead timber crossbeam (x=4..43, y=5..10) + iron gusset brackets
    c.hline(4, 43, 4, dwd[2])
    c.vline(3, 5, 9, dwd[1])
    c.vline(44, 5, 9, dwd[1])
    for x in range(4, 44):
        c.px(x, 5, cha[7] if x < 34 else cha[6])  # Top plane sunlit bevel
        c.px(x, 6, cha[6] if x % 7 != 0 else ced[5])
        c.px(x, 7, cha[5])  # Front brow
        c.px(x, 8, cha[4] if x % 5 != 0 else wod[4])  # Vertical front face
        c.px(x, 9, wod[2])
        c.px(x, 10, dwd[1])
    # Iron corner brackets & chain hanger bolts
    for bx in (9, 38):
        c.rect(bx - 1, 6, bx + 1, 10, stl[2])
        c.px(bx, 7, stl[5])
        c.px(bx, 9, stl[4])
    for hx in (15, 32):
        c.px(hx, 9, stl[5])
        c.px(hx, 10, stl[3])

    # Small garden stepping stones & grass tufts at feet
    draw_cobble(c, 20, 43, 2, 1)
    draw_cobble(c, 27, 43, 2, 1)
    draw_grass_tuft(c, 7, 43, lush=True)
    draw_grass_tuft(c, 40, 43, lush=True)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-nat-mush.png — 32x32 (2x2, Class B)
# Mossy tree stump sprouting golden chanterelle mushrooms and wild woodland ferns.
# ---------------------------------------------------------------------------
def make_nat_mush() -> Canvas:
    c = Canvas(2, 2)
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    mpl = R["maple"]
    sol = R["soil"]

    # Organic woodland humus & moss floor shadow (x=3..28, y=20..29)
    c.ellipse(16.0, 24.5, 12.5, 4.5, fol[0])
    c.ellipse(15.5, 24.0, 11.0, 3.8, sol[1])
    c.ellipse(15.0, 23.5, 9.5, 3.0, mos[1])

    # Helper for feathery pinnate woodland fern frond (serrated leaflets along curved rachis, NEVER oval!)
    def draw_fern_frond(x0: int, y0: int, dx_step: float, dy_step: float, length: int, side_flip: int = 1) -> None:
        for i in range(length):
            t = i / max(1, length - 1)
            # Slight downward droop near frond tip
            fx = int(round(x0 + dx_step * i))
            fy = int(round(y0 + dy_step * i + 1.6 * (t * t)))
            c.px(fx, fy, fol[2] if i < 2 else (grn[4] if i > length - 3 else grn[3]))
            # Alternating pinnate leaflets sticking out perpendicular to stem
            if 1 <= i <= length - 2:
                span = 2 if (2 <= i <= length - 4) else 1
                for s in range(1, span + 1):
                    # Upper/outer pinna
                    ux, uy = fx - int(round(dy_step * s)) * side_flip, fy - s
                    lx, ly = fx + int(round(dy_step * s)) * side_flip, fy + s
                    c.px(ux, uy, grn[5] if s == span and i % 2 == 0 else grn[4])
                    c.px(lx, ly, fol[3] if s == span else fol[2])
        # Curled fiddlehead/tip accent
        tx = int(round(x0 + dx_step * (length - 1)))
        ty = int(round(y0 + dy_step * (length - 1) + 1.6))
        c.px(tx, ty - 1, grn[5])

    # Back-left and back-right feathery woodland fern fronds
    draw_fern_frond(10, 15, -0.95, -0.85, 8, side_flip=1)
    draw_fern_frond(9, 18, -1.0, -0.25, 7, side_flip=1)
    draw_fern_frond(21, 15, 0.95, -0.75, 8, side_flip=-1)
    draw_fern_frond(22, 18, 1.0, -0.15, 6, side_flip=-1)

    # Old-growth weathered tree stump body (x=8..23, y=9..26) flaring into gnarled roots
    for y in range(12, 27):
        flare = max(0, (y - 18) // 2)
        xl = 8 - flare
        xr = 23 + flare
        for x in range(xl, xr + 1):
            # Scalloped bottom root toes at y=25..26
            if y >= 25 and ((x - 5) % 5 == 2):
                continue
            if x == xl or x == xr or y == 26:
                col = dwd[0]
            elif (x - 9) in (3, 7, 11):
                # Deep vertical bark furrows
                col = dwd[2] if y < 23 else dwd[1]
            elif x < 13:
                col = wod[4] if (x + y) % 3 != 0 else wod[3]
            elif x < 19:
                col = wod[3] if (x + y) % 4 != 0 else wod[2]
            else:
                col = dwd[2] if y > 17 else wod[2]
            c.px(x, y, col)

    # 3/4 cut top heartwood face of stump (cx=15.5, cy=11.5, rx=7.2, ry=3.3)
    for y in range(8, 16):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.3
            dy = (y - 11.5) / 3.4
            r2 = dx * dx + dy * dy
            if r2 > 1.05:
                continue
            if r2 > 0.78:
                # Bark collar around cut top
                col = wod[2] if y < 12 else dwd[2]
            elif r2 < 0.10:
                col = flw[2]  # Center pith
            elif 0.30 < r2 < 0.44:
                col = cha[4]  # Growth ring
            else:
                col = cha[7] if (x < 16 and y < 12) else (ced[5] if x < 19 else cha[5])
            c.px(x, y, col)
    # Radial age crack in stump top
    c.line(15, 11, 20, 13, dwd[2])

    # Lush cushion of velvety woodland moss draped over top-left rim & front bark (x=8..15, y=8..18)
    moss_blobs = [
        (11, 10, 3.2, 2.0),
        (9, 13, 2.5, 2.5),
        (13, 14, 2.2, 1.8),
        (19, 22, 2.5, 1.8),
    ]
    for mcx, mcy, mrx, mry in moss_blobs:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 2)):
                dx = (x - mcx) / mrx
                dy = (y - mcy) / mry
                if dx * dx + dy * dy <= 1.0:
                    if dy < -0.25 and dx < 0.3:
                        col = mos[5] if (x + y) % 2 == 0 else grn[4]
                    elif dy > 0.45:
                        col = fol[1]
                    else:
                        col = mos[3] if (x + y) % 3 != 0 else fol[3]
                    c.px(x, y, col)

    # Helper for Trumpet/Funnel-shaped Golden Chanterelle Mushroom (wavy flared rim, sunken funnel center, fluted gill ridges — zero lollipop domes!)
    def draw_chanterelle(cx: int, base_y: int, size: str = "lg") -> None:
        if size == "lg":
            # Fluted tapering funnel stem (base_y-4 .. base_y)
            c.vline(cx, base_y - 3, base_y, yel[4])
            c.vline(cx + 1, base_y - 3, base_y, org[3])
            # Flared decurrent gill underside fanning upward into wavy trumpet rim
            c.hline(cx - 1, cx + 2, base_y - 4, org[4])
            c.px(cx - 1, base_y - 4, yel[4])
            c.hline(cx - 2, cx + 3, base_y - 5, yel[4])
            c.px(cx, base_y - 5, org[3])      # Gill ridge line
            c.px(cx + 2, base_y - 5, org[3])  # Gill ridge line
            # Wavy upturned chanterelle trumpet cap (irregular ruffled edges + sunken funnel dip in middle!)
            c.hline(cx - 3, cx + 3, base_y - 6, yel[5])
            c.px(cx - 3, base_y - 7, yel[5])  # Upturned wavy left lobe
            c.px(cx - 2, base_y - 7, yel[5])
            c.px(cx, base_y - 6, org[4])      # Sunken funnel hollow center!
            c.px(cx + 1, base_y - 6, org[3])
            c.px(cx + 2, base_y - 7, yel[4])  # Upturned right lobe
            c.px(cx + 3, base_y - 6, org[4])
        elif size == "md":
            c.vline(cx, base_y - 2, base_y, yel[4])
            c.px(cx + 1, base_y - 1, org[3])
            c.hline(cx - 1, cx + 1, base_y - 3, org[4])
            c.px(cx - 1, base_y - 3, yel[4])
            # Ruffled funnel cap with center dip
            c.hline(cx - 2, cx + 2, base_y - 4, yel[5])
            c.px(cx - 2, base_y - 5, yel[5])
            c.px(cx, base_y - 4, org[4])      # Funnel center dip
            c.px(cx + 2, base_y - 4, org[4])
        else:
            # Tiny chanterelle pin sprout
            c.px(cx, base_y, yel[4])
            c.px(cx, base_y - 1, org[4])
            c.px(cx - 1, base_y - 2, yel[5])
            c.px(cx, base_y - 2, org[4])
            c.px(cx + 1, base_y - 2, yel[4])

    # Cluster 1: Golden chanterelles nestled in left mossy root hollow (x=5..14, y=18..27)
    draw_chanterelle(8, 25, "lg")
    draw_chanterelle(12, 27, "md")
    draw_chanterelle(5, 26, "sm")

    # Cluster 2: Golden chanterelles sprouting on right bark crevice & root (x=19..27, y=16..26)
    draw_chanterelle(22, 21, "md")
    draw_chanterelle(25, 25, "lg")
    draw_chanterelle(19, 26, "sm")

    # Fallen crimson maple leaf & grass blades at front-center base
    c.px(15, 27, mpl[5])
    c.px(16, 27, mpl[4])
    c.px(16, 28, mpl[3])
    draw_grass_tuft(c, 28, 25, lush=False)

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-nat-bridge.png — 48x16 (3x1, Class C, decal=true)
# Walkable smooth rounded river stepping stones laid across shallow creek water.
# ---------------------------------------------------------------------------
def make_nat_bridge() -> Canvas:
    c = Canvas(3, 1)
    stn = R["stone"]
    flg = R["flagstone"]
    cwh = R["coolwhite"]
    ced = R["cedar"]
    gls = R["glass"]
    tel = R["teal"]
    til = R["tile"]
    wht = R["white"]
    mos = R["moss"]

    # Five gently arched river stepping stones spanning x=2..45 across y=1..14
    stones = [
        (6.0, 8.8, 4.4, 3.6, 0),
        (15.0, 7.2, 4.3, 3.7, 1),
        (24.0, 6.4, 4.6, 3.8, 2),
        (33.0, 7.2, 4.3, 3.7, 3),
        (42.0, 8.8, 4.4, 3.6, 4),
    ]

    # 1) Shallow creek water rings, current streaks & submerged pebbles connecting the stones
    for cx, cy, rx, ry, idx in stones:
        # Outer water ripple halo around lower & side edges of each stone
        for y in range(max(1, int(cy - ry - 1)), min(15, int(cy + ry + 3))):
            for x in range(max(1, int(cx - rx - 2)), min(47, int(cx + rx + 3))):
                dx = (x - cx) / (rx + 1.6)
                dy = (y - (cy + 0.6)) / (ry + 1.5)
                d2 = dx * dx + dy * dy
                if 0.82 <= d2 <= 1.12:
                    if (x + y + idx) % 3 != 0:
                        c.px(x, y, gls[4] if y <= cy else tel[3])
                    elif y > cy:
                        c.px(x, y, gls[5])

    # Horizontal creek current sparkle threads between stones
    for sx, sy, sw in [(9, 12, 5), (18, 11, 5), (28, 11, 4), (36, 12, 5), (10, 4, 4), (19, 3, 4), (29, 3, 4), (37, 4, 4)]:
        c.hline(sx, sx + sw, sy, gls[4])
        c.px(sx + 1, sy, gls[6])
        c.px(sx + sw - 1, sy, tel[4])
    # Tiny submerged creek pebbles between main stepping stones
    for px, py in [(11, 9), (19, 8), (29, 8), (37, 9)]:
        c.px(px, py, til[3])
        c.px(px + 1, py, til[4])
        c.px(px, py + 1, til[2])

    # 2) Flat walkable smooth river stepping stones (low-profile Class C decal: broad flat top + 1-2px wet base rim)
    for cx, cy, rx, ry, idx in stones:
        for y in range(max(0, int(cy - ry - 1)), min(16, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(48, int(cx + rx + 2))):
                # Subtle organic stone asymmetry so each river stone feels naturally shaped
                ang_wobble = 0.08 * math.sin((x - cx) * 0.9 + idx * 1.7)
                dx = (x - cx) / rx
                dy = (y - cy) / (ry + ang_wobble)
                d2 = dx * dx + dy * dy
                if d2 > 1.0:
                    continue

                # Wet submerged dark rim at very bottom/outer edge
                if y >= int(round(cy + ry - 0.6)) or (d2 > 0.80 and y > cy):
                    col = til[1] if y >= cy + ry - 0.5 else stn[1]
                elif d2 > 0.78:
                    # Smooth rounded stone upper outline
                    col = stn[2] if x > cx else stn[3]
                elif y >= int(round(cy + ry - 1.5)):
                    # 1px low-profile 3/4 bevel rim above water
                    col = stn[3] if x < cx else flg[2]
                elif dx < -0.15 and dy < -0.15:
                    # Sun-warmed flat walkable upper-left crown
                    col = stn[6] if (x + y + idx) % 4 != 0 else cwh[5]
                else:
                    # Broad smooth walkable top plane with fine mineral grain
                    if (x * 3 + y * 5 + idx) % 11 == 0:
                        col = ced[5]  # Warm river-mineral fleck
                    elif (x + y + idx) % 3 == 0:
                        col = flg[4]
                    else:
                        col = stn[5]
                c.px(x, y, col)

        # Tiny emerald moss accent tucked on one damp side edge + white foam glint at water contact
        mx = int(round(cx - rx + 1)) if idx % 2 == 0 else int(round(cx + rx - 1))
        my = int(round(cy + 1))
        c.px(mx, my, mos[3])
        c.px(mx, my - 1, mos[4])
        c.px(int(round(cx - 1)), int(round(cy + ry + 1)), wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-nat-log.png — 48x32 (3x2, Class B)
# Fallen white-bark birch log bordered by wildflowers and woodland moss.
# ---------------------------------------------------------------------------
def make_nat_log() -> Canvas:
    c = Canvas(3, 2)
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    stn = R["stone"]
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    rft = R["rooftile"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    sol = R["soil"]
    org = R["orange"]
    strw = R["straw"]

    # 1) Organic woodland moss & forest-floor bed underneath the fallen log (x=3..44, y=16..28)
    for y in range(16, 29):
        taper = 0
        if y <= 17:
            taper = 5
        elif y >= 27:
            taper = 6
        elif y == 26:
            taper = 3
        for x in range(3 + taper, 45 - taper):
            if (y == 28 and (x % 5 == 0)) or (y == 16 and (x % 6 == 0)):
                continue
            if y >= 27 or x in (3 + taper, 44 - taper):
                col = fol[0]
            elif y <= 22:
                # Deep contact shadow directly beneath cylinder
                col = dwd[1] if (10 <= x <= 39) else mos[1]
            else:
                col = mos[2] if (x + y) % 3 != 0 else sol[2]
            c.px(x, y, col)

    # Back wildflowers & grass blades peeking behind the birch log (y=4..11)
    for gx in (10, 14, 21, 35, 39):
        draw_grass_tuft(c, gx, 10, lush=True)
    draw_flower(c, 12, 7, "blue")
    draw_flower(c, 15, 8, "pink")
    draw_flower(c, 37, 8, "yellow")

    # Broken birch branch stub jutting up-back around x=28..32, y=5..11
    c.line(28, 11, 31, 6, crm[5])
    c.line(29, 11, 32, 6, crm[3])
    c.line(27, 11, 30, 6, dwd[2])
    c.line(30, 11, 33, 7, dwd[1])
    c.px(31, 5, cha[5])  # Snapped wood tip
    c.px(32, 5, cha[4])

    # 2) Cylindrical fallen white-bark paper birch log (x=6..42, gently sloping y_center 14.5 -> 16.5, radius ~ 5.5)
    for x in range(6, 43):
        yc = 14.5 + (x - 6) * (2.0 / 36.0)
        y_top = int(round(yc - 5.5))
        y_bot = int(round(yc + 5.5))

        # Jagged splintered broken right end taper (x=39..42)
        if x >= 39:
            splinter_trim = x - 38
            y_top += splinter_trim // 2
            y_bot -= (splinter_trim + 1) // 2

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = stn[2] if x < 35 else dwd[2]
            elif y == y_bot:
                col = dwd[1]
            else:
                rel = (y - yc) / 5.5  # -1 top -> +1 bottom
                if x >= 39 and ((y + x) % 2 == 0):
                    # Exposed golden splintered wood at right break
                    col = cha[6] if rel < 0 else cha[4]
                elif rel < -0.45:
                    # Sunlit crisp white birch top crown
                    col = wht[6] if (x + y) % 4 != 0 else crm[6]
                elif rel < 0.05:
                    # Upper-front white bark face
                    col = crm[6] if (x * 3 + y) % 5 != 0 else kin[5]
                elif rel < 0.48:
                    # Mid-lower curved cylinder shade
                    col = kin[3] if (x + y) % 3 != 0 else crm[3]
                else:
                    # Deep cylinder underside shade
                    col = stn[2] if (x % 4 != 0) else crm[1]
                c.px(x, y, col)

    # Characteristic horizontal dark birch lenticel dashes & peeling pinkish-tan bark curls!
    lenticels = [
        (11, 12, 3), (13, 16, 2), (16, 11, 2), (18, 17, 3), (22, 15, 2),
        (26, 13, 3), (28, 18, 2), (31, 14, 3), (34, 12, 2), (35, 17, 3), (38, 15, 2),
    ]
    for lx, ly, lw in lenticels:
        c.hline(lx, lx + lw - 1, ly, dwd[2])
        if lw >= 3:
            c.px(lx + 1, ly + 1, ced[4])
    # Peeling birch bark curl revealing warm cinnamon-pink underbark (x=14..16, y=13..15 and x=32..34, y=15..17)
    c.rect(14, 13, 16, 14, rft[4])
    c.px(16, 12, wht[6])  # Curled white bark flap
    c.rect(32, 15, 33, 16, ced[4])
    c.px(31, 15, wht[6])

    # 3) Left 3/4 elliptical cut/hollow heartwood end-face (cx=6.5, cy=14.5, rx=2.6, ry=5.5)
    for y in range(9, 21):
        for x in range(4, 10):
            dx = (x - 6.5) / 2.6
            dy = (y - 14.5) / 5.4
            r2 = dx * dx + dy * dy
            if r2 > 1.06:
                continue
            if r2 > 0.72:
                # White birch bark rim around end face
                col = dwd[1] if (x == 4 or y >= 19) else crm[5]
            elif r2 < 0.22:
                # Cozy dark hollow log interior!
                col = dwd[0] if x <= 6 else dwd[1]
            elif 0.42 < r2 < 0.56:
                col = cha[4]  # Growth ring
            else:
                col = cha[6] if y < 15 else cha[5]
            c.px(x, y, col)

    # 4) Lush emerald woodland moss blanket draped over center-top of birch log (x=18..26, y=9..15)
    for y in range(9, 16):
        for x in range(18, 27):
            dx = (x - 22.0) / 4.5
            dy = (y - 12.0) / 3.2
            if dx * dx + dy * dy + 0.15 * math.sin(x * 1.3) <= 1.0:
                if y <= 10:
                    col = mos[5] if x % 2 == 0 else grn[4]
                elif y >= 14:
                    col = fol[2]
                else:
                    col = mos[3] if (x + y) % 2 == 0 else fol[4]
                c.px(x, y, col)

    # Tiny orange-and-cream bracket shelf fungi growing on front bark (x=24..27, y=17..19)
    c.hline(24, 26, 17, strw[5])
    c.hline(24, 26, 18, org[4])
    c.hline(26, 28, 18, strw[5])
    c.hline(26, 28, 19, org[3])

    # 5) Foreground wildflowers & clover tufts bordering the mossy base (y=21..27)
    for gx, gy in [(8, 24), (15, 26), (23, 27), (31, 26), (40, 25)]:
        draw_grass_tuft(c, gx, gy, lush=True)
    draw_flower(c, 11, 24, "pink")
    draw_flower(c, 18, 25, "yellow")
    draw_flower(c, 28, 25, "blue")
    draw_flower(c, 35, 25, "pink")
    draw_flower(c, 38, 23, "yellow")

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-nat-pier", 3, 2, "Class A", make_nat_pier),
    ("fm-w01-nat-boat", 3, 2, "Class A", make_nat_boat),
    ("fm-w01-nat-picnic", 3, 2, "Class A", make_nat_picnic),
    ("fm-w01-nat-tent", 3, 3, "Class A", make_nat_tent),
    ("fm-w01-nat-fire", 2, 2, "Class A", make_nat_fire),
    ("fm-w01-nat-sign", 2, 3, "Class A", make_nat_sign),
    ("fm-w01-nat-swing", 3, 3, "Class A", make_nat_swing),
    ("fm-w01-nat-mush", 2, 2, "Class B", make_nat_mush),
    ("fm-w01-nat-bridge", 3, 1, "Class C (decal)", make_nat_bridge),
    ("fm-w01-nat-log", 3, 2, "Class B", make_nat_log),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley Crops, Orchard & Greenhouse - Batch fm01_b10 Riverside, Picnic, Foraging & Camping (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
