#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM02 batch fm02_b05.

World: farm_valley / Wave: fm02_village_shops_craft / Batch: fm02_b05
Title: 시골 기차역·우체국·버스 정류장·배송 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             warm top-left key light; Class C decal lies flat and walkable on ground).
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

    def border_rect(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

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

    def soft_shadow(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Rounded ground contact shadow under empty pixels."""
        for y in range(y0, y1 + 1):
            inset = 0
            if y == y0 or y == y1:
                inset = 2
            elif y == y0 + 1 or y == y1 - 1:
                inset = 1
            for x in range(x0 + inset, x1 - inset + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_flower_cluster(c: Canvas, cx: int, cy: int, petal: RGBA, hi: RGBA, center: RGBA) -> None:
    """Tiny 3x3 pastoral blossom with leaves."""
    fol = R["foliage"]
    c.px(cx - 1, cy + 1, fol[3])
    c.px(cx + 1, cy + 1, fol[2])
    c.px(cx, cy - 1, hi)
    c.px(cx - 1, cy, hi)
    c.px(cx + 1, cy, petal)
    c.px(cx, cy + 1, petal)
    c.px(cx, cy, center)


# ---------------------------------------------------------------------------
# 1. fm-w02-trn-bus.png — 64x48 (4x3, Class A)
#    시골길 목조 지붕 버스 정류장 쉘터
# ---------------------------------------------------------------------------
def make_trn_bus() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    rft = R["rooftile"]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    crm = R["cream"]
    tel = R["teal"]
    mid = R["midori"]
    fol = R["foliage"]
    yel = R["yellow"]
    red = R["red"]
    kur = R["kuro"]

    # Ground contact shadow for shelter + sign post
    c.soft_shadow(4, 39, 48, 46, wod[0])
    c.soft_shadow(51, 41, 61, 46, wod[0])

    # 3/4 Raised Flagstone Platform Plinth (x=4..46, y=35..44)
    for y in range(35, 45):
        taper = 2 if y == 35 else (1 if y in (36, 44) else 0)
        lx, rx = 4 + taper, 46 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 44:
                col = stn[0]
            elif y == 35:
                col = stn[1]
            elif y >= 42:
                # Front curb face of stone platform
                col = stn[2] if (x // 6) % 2 == 0 else flg[2]
                if x % 6 == 0:
                    col = stn[1]
            elif y == 41:
                # Curb top-front bevel catching sun
                col = stn[5] if x < 28 else stn[4]
            else:
                # Top stone paving slabs
                gx = (x + (3 if ((y - 36) // 3) % 2 else 0)) % 7
                if gx == 0 or (y - 36) % 3 == 0:
                    col = flg[2]
                else:
                    col = stn[4] if (x + y) % 5 != 0 else stn[5]
            c.px(x, y, col)

    # Shelter Back Timber Wall & Wainscoting (x=7..43, y=20..36)
    c.rect(7, 20, 43, 36, ced[2])
    for y in range(21, 36):
        for x in range(8, 43):
            if y >= 31:
                # Lower vertical oak wainscot planks
                col = cha[3] if (x % 3 != 0) else wod[2]
                if y == 31:
                    col = cha[4]
            else:
                # Upper cream/cedar interior wall under roof shadow
                col = ced[3] if y > 23 else wod[2]
                if x % 4 == 0:
                    col = wod[2]
            c.px(x, y, col)
    # Interior shadow under eaves
    c.hline(8, 42, 20, wod[0])
    c.hline(8, 42, 21, wod[1])

    # Two Country Shelter Windows in Back Wall (x=11..19, y=23..29 and x=23..31, y=23..29)
    for wx in (11, 23):
        c.border_rect(wx, 23, wx + 8, 29, gls[2], wod[1])
        c.rect(wx + 1, 24, wx + 7, 28, gls[3])
        # Diagonal sky sheen
        c.line(wx + 1, 26, wx + 3, 24, gls[5])
        c.line(wx + 2, 28, wx + 6, 24, gls[4])
        c.px(wx + 2, 24, gls[6])
        # Wooden mullions & sunlit sill
        c.vline(wx + 4, 24, 28, cha[4])
        c.hline(wx + 1, wx + 7, 26, cha[3])
        c.hline(wx, wx + 8, 29, cha[5])

    # Route Map Poster on Interior Right Wall (x=34..40, y=23..29)
    c.border_rect(34, 23, 40, 29, crm[5], wod[2])
    c.hline(35, 39, 24, tel[3])
    c.line(35, 27, 38, 25, red[3])
    c.px(38, 27, mid[4])
    c.px(36, 28, crm[2])

    # Interior Waiting Bench (x=11..35, y=29..39)
    # Shadow under bench on stone platform
    c.rect(12, 37, 35, 39, flg[0])
    # Backrest slats
    c.hline(12, 34, 29, wod[1])
    c.hline(12, 34, 30, cha[5])
    c.hline(12, 34, 31, cha[4])
    c.hline(12, 34, 32, wod[2])
    # 3/4 Top Seat Plane (y=33..35)
    c.hline(11, 35, 33, cha[6])
    c.hline(11, 35, 34, cha[5])
    c.hline(11, 35, 35, cha[4])
    c.hline(11, 35, 36, wod[1])
    # Armrests & Bench Legs
    for bx in (11, 23, 35):
        if bx in (11, 35):
            c.vline(bx, 31, 35, mid[3])
            c.px(bx, 31, mid[5])
        c.vline(bx, 36, 39, kur[1])
        c.px(bx + (1 if bx < 35 else -1), 37, kur[2])

    # Sturdy Front Timber Posts & Diagonal Knee Braces (left x=6..9, right x=41..44)
    for px0, is_left in ((6, True), (41, False)):
        # Diagonal knee brace under eaves
        if is_left:
            c.line(10, 24, 13, 20, cha[4])
            c.line(10, 25, 14, 20, wod[2])
        else:
            c.line(40, 24, 37, 20, cha[3])
            c.line(40, 25, 36, 20, wod[1])
        # Vertical heavy oak post
        for y in range(19, 41):
            c.px(px0, y, wod[1])
            c.px(px0 + 1, y, cha[5] if is_left else cha[4])
            c.px(px0 + 2, y, cha[4] if is_left else cha[3])
            c.px(px0 + 3, y, wod[0])
        # Stone plinth collar at base of each post
        c.border_rect(px0 - 1, 39, px0 + 4, 42, stn[3], stn[0])
        c.hline(px0, px0 + 3, 39, stn[5])

    # 3/4 Pitched Wood-Shingle Shelter Roof (x=2..48, y=3..20)
    # Ridge cap beam at top (x=6..44, y=3..5)
    c.hline(6, 44, 3, wod[1])
    c.hline(6, 44, 4, cha[6])
    c.hline(5, 45, 5, cha[4])

    # Sloping 3/4 Front Roof Face (y=6..17) flaring slightly from x=5..45 out to x=2..48
    shingle_rows = {8, 11, 14, 17}
    for y in range(6, 18):
        flare = (y - 6) // 4  # 0..2
        lx, rx = 5 - flare, 45 + flare
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = rft[0]
            elif x == lx + 1:
                # Left sunlit bargeboard timber trim
                col = cha[6] if y < 13 else cha[5]
            elif x == rx - 1:
                # Right shaded bargeboard trim
                col = cha[3]
            else:
                # Warm terracotta-cedar wood shingles lit from top-left
                stagger = ((y // 3) * 3)
                seam = ((x + stagger) % 5 == 0)
                if y in shingle_rows:
                    # Scalloped shingle butt line
                    col = rft[1] if ((x + stagger) % 5 != 2) else rft[2]
                elif seam:
                    col = rft[1]
                else:
                    # Top-left key light across roof slope
                    light = (1 if x < 24 else 0) + (1 if y < 11 else 0)
                    if light >= 2:
                        col = rft[4] if (x + y) % 4 != 0 else rft[5]
                    elif light == 1:
                        col = rft[3] if (x * 3 + y) % 5 != 0 else rft[4]
                    else:
                        col = rft[2] if (x + y) % 3 != 0 else rft[3]
            c.px(x, y, col)

    # Moss accent on shaded right shingles
    for mx, my in ((38, 12), (39, 12), (40, 13), (42, 15), (43, 15)):
        c.px(mx, my, R["moss"][3])

    # Eaves Timber Fascia Beam (x=2..48, y=18..19)
    c.hline(2, 48, 18, cha[5])
    c.hline(2, 48, 19, wod[1])
    c.px(2, 18, wod[1])
    c.px(48, 18, wod[0])

    # Small Vintage Bus Stop Eave Plaque (x=20..30, y=15..19)
    c.border_rect(20, 15, 30, 19, crm[5], mid[1])
    c.hline(21, 29, 16, tel[3])
    c.hline(22, 28, 17, tel[4])
    c.px(23, 18, kur[2])
    c.px(27, 18, kur[2])

    # Right-side Freestanding Bus Stop Roundel & Timetable Signpost (x=50..60, y=8..44)
    # Small stone curb & grass tuft at post base
    c.border_rect(52, 41, 58, 44, stn[3], stn[0])
    c.hline(53, 57, 41, stn[5])
    draw_flower_cluster(c, 50, 42, yel[4], yel[5], cha[3])

    # Post shaft (x=54..56, y=16..41)
    for y in range(16, 41):
        c.px(54, y, mid[1])
        c.px(55, y, mid[5])
        c.px(56, y, mid[2])

    # Circular Bus Roundel at top (cx=55, cy=12, r=4.2)
    c.ellipse(55.0, 12.0, 4.3, 4.3, mid[0])
    c.ellipse(55.0, 12.0, 3.4, 3.4, crm[5])
    c.rect(53, 11, 57, 13, tel[3])
    c.hline(53, 57, 10, tel[4])
    c.px(54, 12, crm[6])
    c.px(56, 12, crm[6])

    # Framed Wooden Timetable Board on Post (x=50..60, y=21..31)
    c.hline(50, 60, 21, cha[6])  # 3/4 top frame thickness
    c.border_rect(50, 22, 60, 31, crm[5], wod[1])
    c.hline(51, 59, 23, tel[3])  # Header bar
    for ty in (25, 27, 29):
        c.hline(52, 55, ty, kur[3])
        c.hline(57, 58, ty, red[3] if ty == 25 else kur[4])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-trn-truck.png — 64x32 (4x2, Class A)
#    농산물 배송 민트색 클래식 픽업트럭
# ---------------------------------------------------------------------------
def make_trn_truck() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tel = R["teal"]
    gls = R["glass"]
    crm = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    wod = R["wood"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]

    # Ground shadow under vintage pickup truck
    c.soft_shadow(3, 25, 61, 30, kur[0])

    # Far-side tire hints peeking behind front & rear axles for 3/4 depth
    c.ellipse(10.0, 24.5, 3.2, 2.8, kur[0])
    c.ellipse(44.0, 24.5, 3.2, 2.8, kur[0])

    # --- Open Wooden Stake-Side Pickup Bed & Produce Crates (x=34..60, y=6..24) ---
    # Back stake rail (3/4 far side of truck bed, y=7..11)
    c.hline(35, 58, 8, wod[1])
    c.hline(35, 58, 9, cha[4])
    c.hline(35, 58, 10, wod[2])

    # 3 Overflowing Farm Produce Crates loaded inside the bed (x=35..58, y=6..15)
    # Crate 1 (Left: x=36..42, Red Apples/Tomatoes)
    c.border_rect(36, 8, 42, 15, cha[4], wod[1])
    c.hline(36, 42, 8, cha[6])
    for ax, ay, ac in ((37, 6, red[4]), (38, 6, red[5]), (39, 7, red[3]), (40, 6, red[4]), (41, 7, red[2]), (38, 7, red[4])):
        c.px(ax, ay, ac)
    c.px(39, 5, fol[5])
    c.px(37, 7, red[3])
    c.px(40, 7, red[5])

    # Crate 2 (Middle: x=43..50, Golden Pumpkins & Oranges)
    c.border_rect(43, 8, 50, 15, cha[4], wod[1])
    c.hline(43, 50, 8, cha[6])
    c.ellipse(45.5, 7.0, 2.0, 1.8, ora[4])
    c.px(45, 6, ora[5])
    c.px(46, 5, fol[4])
    c.ellipse(48.5, 7.2, 1.8, 1.6, yel[4])
    c.px(48, 6, yel[5])

    # Crate 3 (Right: x=51..58, Fresh Cabbages & Leafy Greens)
    c.border_rect(51, 9, 58, 15, cha[3], wod[1])
    c.hline(51, 58, 9, cha[5])
    for gx, gy, gc in (
        (52, 7, grn[4]), (53, 6, grn[5]), (54, 7, fol[4]),
        (55, 7, grn[4]), (56, 6, grn[5]), (57, 8, fol[3]),
        (53, 8, fol[5]), (56, 8, grn[3]),
    ):
        c.px(gx, gy, gc)

    # Near-side Wooden Stake Bed Rail (x=35..59, y=12..16)
    c.hline(35, 59, 12, wod[1])
    c.hline(35, 59, 13, cha[6])  # Sunlit top rail plank
    c.hline(35, 59, 14, wod[2])  # Gap shadow
    c.hline(35, 59, 15, cha[5])  # Second slat
    c.hline(35, 59, 16, wod[1])
    # Vertical wooden stakes along near bed side
    for sx in (36, 42, 48, 54, 58):
        c.vline(sx, 12, 16, cha[4])
        c.px(sx, 12, cha[6])

    # Lower Mint-Green Steel Pickup Bed Body (x=35..60, y=16..24)
    for y in range(16, 25):
        for x in range(35, 60):
            if y == 16:
                col = tel[4]
            elif y == 17:
                col = tel[5] if x < 52 else tel[4]
            elif y <= 21:
                col = tel[3]
            elif y <= 23:
                col = tel[2]
            else:
                col = tel[0]
            c.px(x, y, col)
    c.vline(59, 16, 24, tel[0])
    # Tailgate latch, red taillight & rear chrome bumper
    c.vline(58, 17, 22, tel[4])
    c.px(59, 18, red[4])
    c.px(59, 19, red[3])
    c.rect(59, 22, 61, 24, stl[5])
    c.px(61, 22, crm[6])
    c.hline(59, 61, 24, stl[2])

    # --- Rounded Vintage Cab (x=17..35, y=4..24) ---
    # 3/4 Visible Rounded Mint Cab Roof Top Plane (x=19..34, y=4..9)
    for y in range(4, 10):
        inset = 2 if y == 4 else (1 if y in (5, 9) else 0)
        lx, rx = 19 + inset, 34 - inset
        for x in range(lx, rx + 1):
            if y == 4 or x == lx or x == rx:
                col = tel[1] if y == 4 and x < 28 else tel[0]
            elif y <= 6:
                col = tel[5] if x < 30 else tel[4]
            elif y <= 8:
                col = tel[4] if x < 31 else tel[3]
            else:
                col = tel[3]
            c.px(x, y, col)
    # Bright top-left roof crown specular
    c.hline(21, 28, 5, crm[6])

    # Cab Body & Windshield / Side Window (x=17..35, y=9..24)
    for y in range(9, 25):
        slope = max(0, (14 - y) // 2)  # Slanted front A-pillar
        lx = 17 + slope
        rx = 35
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 24:
                col = tel[0]
            elif y <= 14:
                col = tel[3]
            elif y == 15:
                # Beltline trim catching top-left sun
                col = crm[5] if x >= 21 else tel[5]
            elif y <= 20:
                col = tel[3] if x < 33 else tel[2]
            elif y <= 23:
                col = tel[2]
            c.px(x, y, col)

    # Slanted 3/4 Front Windshield (x=17..21, y=9..14)
    for y in range(9, 15):
        wx0 = 18 + max(0, (13 - y) // 2)
        c.hline(wx0, 21, y, gls[3])
        c.px(wx0, y, gls[5])
    c.px(19, 10, gls[6])

    # Side Cab Door Window (x=23..32, y=9..14)
    c.border_rect(23, 9, 32, 14, gls[1], tel[0])
    c.rect(24, 10, 31, 13, gls[2])
    c.line(24, 12, 26, 10, gls[5])
    c.line(26, 13, 29, 10, gls[4])
    c.px(25, 10, gls[6])
    # Steering wheel hint inside cab
    c.px(24, 13, cha[4])

    # Cab Door Seam, Handle, Side Mirror & Farm Crest Emblem
    c.vline(22, 15, 23, tel[1])
    c.vline(33, 9, 23, tel[1])
    c.hline(30, 31, 17, stl[5])  # Chrome door handle
    c.px(21, 13, stl[5])         # Vintage round side mirror
    c.px(21, 14, stl[3])
    # Cute golden-wheat farm emblem on cab door (x=26..29, y=18..20)
    c.rect(26, 18, 28, 20, yel[4])
    c.px(27, 18, yel[5])
    c.px(27, 19, cha[4])

    # --- Sculpted 3/4 Vintage Front Hood, Grille & Headlights (x=2..20, y=12..24) ---
    # Visible 3/4 Hood Top Plane (x=5..19, y=12..16)
    for y in range(12, 17):
        lx = 5 + (1 if y == 12 else 0)
        for x in range(lx, 20):
            if y == 12:
                col = tel[1]
            elif y == 13:
                col = tel[5]
            elif y <= 15:
                col = tel[4] if x > 7 else tel[5]
            else:
                col = tel[5]  # Hood brow highlight
            c.px(x, y, col)
    # Chrome center hood ornament strip
    c.hline(6, 15, 14, crm[6])

    # Front Engine Side Cowling & Rounded Front Grille (x=3..19, y=16..24)
    for y in range(16, 25):
        for x in range(4, 20):
            if y == 24:
                col = tel[0]
            elif x <= 7:
                # 3/4 Front face of truck nose
                col = tel[3] if y < 22 else tel[2]
            else:
                col = tel[3] if y < 21 else tel[2]
            c.px(x, y, col)
    c.vline(3, 15, 23, tel[0])

    # Vintage Cream/Chrome Vertical Slatted Front Grille (x=4..7, y=17..22)
    c.border_rect(4, 17, 7, 22, kur[2], stl[4])
    c.vline(5, 18, 21, crm[5])
    c.vline(6, 18, 21, stl[3])

    # Pair of Cute Round Glowing Headlights (3/4 perspective: far-left x=2..3, near-right x=7..8)
    c.rect(2, 16, 3, 18, stl[4])
    c.px(2, 17, yel[5])
    c.rect(7, 17, 9, 19, stl[5])
    c.px(8, 18, yel[5])
    c.px(7, 18, crm[6])

    # Front Chrome Bumper (x=2..8, y=22..24)
    c.rect(2, 22, 8, 23, stl[5])
    c.hline(2, 7, 22, crm[6])
    c.hline(2, 8, 24, stl[1])

    # --- Sculpted Mint Wheel Arches & Vintage Whitewall/Cream-Hub Wheels ---
    for wcx in (15, 49):
        # Rounded mint fender arch above wheel
        c.ellipse(float(wcx), 23.5, 6.2, 5.2, tel[1])
        c.ellipse(float(wcx), 23.8, 5.4, 4.4, tel[4])
        c.ellipse(float(wcx), 25.0, 4.8, 4.5, kur[0])
        # Chunky dark rubber tire
        c.ellipse(float(wcx), 25.2, 4.2, 4.2, kur[1])
        c.ellipse(float(wcx), 25.2, 3.2, 3.2, kur[2])
        # Classic cream wheel rim & mint hubcap
        c.ellipse(float(wcx), 25.2, 2.2, 2.2, crm[5])
        c.px(wcx - 1, 24, crm[6])
        c.px(wcx, 25, tel[3])

    # Running board step between front and rear fenders (x=21..43, y=23..24)
    c.hline(21, 43, 23, stl[4])
    c.hline(21, 43, 24, kur[1])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-trn-bike.png — 32x32 (2x2, Class A)
#    앞바구니 꽃·바게트 실은 시골 자전거
# ---------------------------------------------------------------------------
def make_trn_bike() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    crm = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]
    wod = R["wood"]
    strw = R["straw"]
    stl = R["steel"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]

    # Ground contact shadow
    c.soft_shadow(3, 27, 29, 30, kur[0])

    # Front Wheel (cx=8.5, cy=22.5, r=5.2) & Rear Wheel (cx=23.5, cy=22.5, r=5.2)
    for wcx in (8.5, 23.5):
        ix = int(wcx)
        # Outer rubber tire ring
        for y in range(17, 29):
            for x in range(ix - 6, ix + 7):
                d = math.hypot(x - wcx, y - 22.5)
                if 4.1 <= d <= 5.4:
                    c.px(x, y, kur[1] if y < 25 else kur[0])
                elif 3.2 <= d < 4.1:
                    c.px(x, y, stl[4] if (x + y) % 2 == 0 else stl[5])
        # Crisp light spokes (cross + diagonal hints)
        c.px(ix, 19, stl[3])
        c.px(ix, 26, stl[3])
        c.px(ix - 3, 22, stl[3])
        c.px(ix + 4, 23, stl[3])
        c.px(ix - 2, 20, stl[4])
        c.px(ix + 3, 25, stl[3])
        # Wheel hub
        c.rect(ix, 22, ix + 1, 23, stl[5])
        c.px(ix, 22, crm[6])

    # Pastel Cream Curved Mudguards / Fenders over wheels
    for fx, fy in ((4, 19), (5, 18), (6, 17), (7, 16), (8, 16), (9, 16), (10, 17), (11, 18), (12, 19), (13, 20)):
        c.px(fx, fy, yel[5])
        c.px(fx, fy - 1, kur[2])
    for fx, fy in ((19, 20), (20, 18), (21, 17), (22, 16), (23, 16), (24, 16), (25, 17), (26, 18), (27, 19), (28, 20)):
        c.px(fx, fy, yel[5])
        c.px(fx, fy - 1, kur[2])

    # Kickstand parked down (x=15..17, y=23..29)
    c.line(17, 23, 15, 29, stl[2])
    c.px(15, 29, kur[1])

    # Pastel Cream Step-Through Vintage Frame
    # Front fork (head tube down to front hub)
    c.line(11, 13, 9, 22, kur[2])
    c.line(12, 13, 9, 22, yel[5])
    # Step-through curved down-tube + top-tube to bottom bracket (x=17, y=22)
    c.line(11, 14, 16, 21, kur[2])
    c.line(12, 14, 17, 22, yel[5])
    c.line(12, 16, 17, 22, crm[6])
    # Seat tube (x=19, y=13..22)
    c.line(19, 13, 17, 22, yel[5])
    c.line(18, 13, 16, 22, kur[2])
    # Rear stays & pastel cream chain guard (x=17..24, y=21..23)
    c.line(19, 15, 23, 22, yel[5])
    c.border_rect(16, 21, 24, 23, yel[5], kur[2])
    c.hline(17, 23, 22, crm[6])

    # Swept-back Chrome Handlebars, Leather Grip & Brass Bell (x=10..15, y=7..12)
    c.vline(11, 9, 13, stl[5])
    c.line(11, 9, 14, 8, stl[6])
    c.rect(13, 8, 15, 9, cha[4])  # Honey leather handlebar grip
    c.px(14, 8, cha[5])
    c.px(10, 8, yel[5])           # Tiny brass bell

    # Honey-Brown Leather Spring Saddle (x=17..22, y=11..13)
    c.hline(18, 21, 11, cha[6])   # 3/4 top leather seat
    c.hline(17, 22, 12, cha[4])
    c.hline(18, 22, 13, wod[1])
    c.px(21, 14, stl[3])          # Saddle spring

    # Rear Luggage Rack with Small Tied Mint Parcel (x=21..28, y=12..16)
    c.hline(20, 27, 15, stl[4])
    c.line(26, 15, 24, 21, stl[3])
    c.border_rect(22, 12, 26, 15, tel[4], tel[1])
    c.hline(23, 25, 12, tel[5])
    c.vline(24, 12, 15, crm[5])   # Twine ribbon around parcel

    # --- Wicker Front Basket with Baguette & Sunflowers (x=2..10, y=5..16) ---
    # Golden Baguette poking diagonally out top-left (x=2..6, y=5..10)
    c.line(3, 5, 6, 10, cha[6])
    c.line(2, 6, 5, 10, cha[5])
    c.line(4, 5, 7, 9, cha[7])
    c.px(2, 5, cha[4])
    c.px(4, 7, cha[3])            # Score mark on crust
    c.px(5, 9, cha[3])

    # Sunflowers & Fresh Leaves overflowing basket top (x=5..10, y=5..10)
    for lx, ly, lc in ((5, 9, fol[4]), (6, 10, fol[3]), (9, 9, grn[4]), (10, 8, fol[5]), (8, 6, fol[4])):
        c.px(lx, ly, lc)
    # Sunflower 1 (cx=6, cy=7)
    draw_flower_cluster(c, 6, 7, yel[4], yel[5], wod[1])
    c.px(5, 6, yel[5])
    c.px(7, 8, yel[4])
    # Sunflower 2 (cx=9, cy=8)
    draw_flower_cluster(c, 9, 8, yel[4], yel[5], wod[1])
    c.px(10, 7, yel[5])

    # Woven Honey-Wicker Basket Body (x=3..10, y=10..15)
    c.hline(3, 10, 10, cha[6])    # 3/4 top woven rim
    for y in range(11, 16):
        lx = 4 if y == 15 else 3
        rx = 9 if y == 15 else 10
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 15:
                col = wod[1]
            else:
                # Cross-woven wicker checker texture lit from top-left
                col = cha[5] if (x + y) % 2 == 0 else strw[3]
                if x <= 5 and y <= 13 and (x + y) % 2 == 0:
                    col = cha[6]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-trn-post.png — 16x32 (1x2, Class A)
#    시골 마을 붉은 원통 우체통
# ---------------------------------------------------------------------------
def make_trn_post() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    red = R["red"]
    aka = R["aka"]
    crm = R["cream"]
    cha = R["cha"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    fol = R["foliage"]
    yel = R["yellow"]
    ink = R["ink"]

    # Ground contact shadow
    c.soft_shadow(2, 28, 14, 30, ink[0])

    # 3/4 Cobblestone Curb Plinth (x=1..14, y=24..29)
    for y in range(24, 30):
        taper = 2 if y in (24, 29) else (1 if y == 25 else 0)
        lx, rx = 1 + taper, 14 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 29:
                col = stn[0]
            elif y == 24:
                col = stn[2]
            elif y <= 26:
                # Top cobblestone surface
                col = stn[5] if (x < 9 and x % 4 != 0) else stn[4]
                if x in (5, 10):
                    col = flg[2]
            elif y == 27:
                col = stn[5] if x < 8 else stn[3]
            else:
                # Vertical curb front face
                col = flg[2] if x % 4 != 0 else stn[1]
            c.px(x, y, col)

    # Small sprout of clover/grass beside curb (x=1..3, y=25..28)
    c.px(2, 26, fol[4])
    c.px(1, 27, fol[3])
    c.px(3, 27, fol[5])
    c.px(2, 25, yel[5])

    # Cast-Iron Octagonal Plinth Base of Pillar Box (x=3..12, y=22..26)
    for y in range(22, 27):
        lx, rx = (4, 11) if y == 26 else (3, 12)
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 26:
                col = kur[0]
            elif y == 22:
                col = kur[4] if x <= 7 else kur[3]
            else:
                col = kur[3] if x <= 6 else (kur[2] if x <= 9 else kur[1])
            c.px(x, y, col)

    # Round Red Cylindrical Pillar Body (x=3..12, y=9..22) — True left-lit cylinder
    for y in range(9, 23):
        for x in range(3, 13):
            if x in (3, 12):
                col = red[0]
            elif y == 10:
                # Cast shadow right beneath the wide cap collar
                col = red[1] if x >= 6 else red[2]
            elif x == 4:
                col = red[3]
            elif x in (5, 6):
                # Left-of-center vertical cylinder highlight band
                col = red[4] if (x == 5 or y < 15) else aka[4]
                if x == 5 and y in (11, 12, 13, 20, 21):
                    col = red[5]
            elif x in (7, 8, 9):
                col = red[3] if x <= 8 else red[2]
            else:
                # Core shadow & subtle rim on right
                col = red[1]
            c.px(x, y, col)

    # Projecting Circular Cap Collar & 3/4 Rounded Red Dome Top (y=3..9)
    # Wide cap brim (x=2..13, y=8..9)
    c.hline(3, 12, 8, red[4])
    c.px(4, 8, red[5])
    c.px(5, 8, red[5])
    c.hline(2, 13, 9, red[2])
    c.px(2, 9, red[0])
    c.px(13, 9, red[0])
    c.px(3, 9, red[4])

    # 3/4 Dome (x=3..12, y=4..7) + top finial knob (x=7..8, y=2..3)
    for y, (lx, rx) in ((7, (3, 12)), (6, (4, 11)), (5, (5, 10)), (4, (6, 9))):
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 4:
                col = red[0]
            elif x <= 7 and y <= 6:
                col = red[5]
            elif x <= 9:
                col = red[3]
            else:
                col = red[2]
            c.px(x, y, col)
    c.px(6, 5, red[5])
    c.rect(7, 2, 8, 3, red[0])
    c.px(7, 3, red[4])

    # Brass-Hooded Mail Slot (x=5..10, y=11..13)
    c.hline(5, 10, 11, cha[6])
    c.px(5, 11, cha[7])
    c.hline(5, 9, 12, ink[0])
    c.hline(5, 10, 13, red[1])

    # White Collection Schedule Card & Royal/Post Horn Emblem (x=5..9, y=15..19)
    c.border_rect(5, 14, 10, 20, crm[5], red[1])
    c.hline(6, 9, 15, cha[6])  # Brass postal horn/emblem bar
    c.px(6, 16, crm[6])
    c.hline(6, 8, 17, kur[3])  # Tiny schedule text pixels
    c.hline(6, 9, 18, kur[4])
    c.px(11, 17, cha[6])       # Small brass door lock keyhole on right

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-trn-bench.png — 48x32 (3x2, Class A)
#    간이역 원목 대합실 긴벤치
# ---------------------------------------------------------------------------
def make_trn_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    mid = R["midori"]
    kur = R["kuro"]
    crm = R["cream"]
    lan = R["lane"]

    # Ground contact shadow under bench
    c.soft_shadow(4, 25, 45, 29, wod[0])

    # Back recessed iron legs (3/4 depth behind front legs)
    for lx in (8, 24, 39):
        c.vline(lx, 22, 26, kur[0])
        c.px(lx + 1, 25, kur[1])

    # Vertical Heritage Sage-Green Frame Stiles behind backrest (x=6..7, x=23..24, x=40..41)
    for sx in (6, 23, 40):
        for y in range(5, 18):
            c.px(sx, y, mid[4] if sx < 40 else mid[3])
            c.px(sx + 1, y, mid[2])

    # Top Heritage Sage-Green Crest Rail with Brass Station Plaque (x=5..42, y=5..7)
    c.hline(5, 42, 5, mid[1])
    c.hline(5, 42, 6, mid[5])  # 3/4 top bevel of crest rail
    c.hline(5, 42, 7, mid[3])
    c.px(5, 6, mid[1])
    c.px(42, 6, mid[0])
    # Decorative finials on crest rail ends
    c.rect(5, 4, 7, 5, mid[4])
    c.px(6, 4, mid[6])
    c.rect(40, 4, 42, 5, mid[3])
    c.px(41, 4, mid[5])
    # Tiny brass station number plaque in center (x=21..26, y=5..7)
    c.rect(21, 5, 26, 7, cha[5])
    c.hline(22, 25, 6, cha[7])

    # Three Weathered Honey-Oak Backrest Slats (y=8..9, y=11..12, y=14..15) with 1px gaps
    for sy in (8, 11, 14):
        for x in range(5, 43):
            if x in (5, 42):
                c.px(x, sy, wod[1])
                c.px(x, sy + 1, wod[1])
            else:
                grain = ((x * 5 + sy) % 7 == 0)
                top_col = cha[6] if (x < 30 and not grain) else cha[5]
                bot_col = cha[4] if not grain else ced[3]
                c.px(x, sy, top_col)
                c.px(x, sy + 1, bot_col)
                # Iron bolt rivets at stile positions
                if x in (7, 24, 40):
                    c.px(x, sy + 1, kur[3])

    # 3/4 Deep Slatted Oak Seat Plane (x=4..43, y=16..22)
    c.hline(4, 43, 16, wod[1])  # Back seat shadow crease under backrest
    for y in range(17, 22):
        for x in range(4, 44):
            if x in (4, 43):
                col = wod[1]
            elif y in (18, 20):
                # Plank seam lines across 3/4 seat top
                col = wod[2] if x % 6 != 0 else cha[4]
            else:
                # Sunlit oak seat planks
                bright = (x < 34) and ((x + y) % 5 != 0)
                if y == 21:
                    col = cha[6] if bright else cha[5]  # Front seat brow highlight
                else:
                    col = cha[5] if bright else ced[4]
            c.px(x, y, col)

    # Front Seat Apron & Dark Under-Seat Shadow (y=22..23)
    c.hline(4, 43, 22, cha[3])
    c.px(4, 22, wod[1])
    c.px(43, 22, wod[0])
    c.hline(5, 42, 23, wod[0])

    # Curved Heritage Green Armrests (Left x=3..6, Center Scroll x=23..24, Right x=41..44)
    for ax0, is_left in ((3, True), (41, False)):
        # 3/4 top armrest rail sloping slightly down-forward (y=13..16)
        c.rect(ax0, 13, ax0 + 3, 15, mid[5] if is_left else mid[4])
        c.hline(ax0, ax0 + 3, 13, mid[1])
        c.px(ax0 + 1, 14, mid[6] if is_left else mid[5])
        # Front scrolled vertical support post down to seat & floor (y=15..28)
        px_front = ax0 + 1 if is_left else ax0 + 1
        for y in range(15, 28):
            c.px(px_front - 1, y, mid[1])
            c.px(px_front, y, mid[4] if y < 22 else kur[3])
            c.px(px_front + 1, y, mid[2] if y < 22 else kur[1])
        # Flared iron foot pad
        c.hline(px_front - 1, px_front + 2, 28, kur[1])
        c.px(px_front, 27, kur[4])

    # Center Cast-Iron Front Leg & Scroll Bracket (x=23..24, y=22..28)
    for y in range(22, 28):
        c.px(23, y, kur[3])
        c.px(24, y, kur[1])
    c.hline(22, 25, 28, kur[1])

    # Storytelling Detail: Folded Morning Newspaper / Timetable resting on right seat (x=31..38, y=17..21)
    c.rect(32, 18, 38, 21, wod[2])  # Tiny contact shadow on slats
    c.border_rect(31, 17, 37, 20, crm[5], lan[1])
    c.hline(32, 36, 18, crm[6])
    c.hline(32, 35, 19, lan[0])     # Tiny printed headline strip
    c.px(36, 19, R["red"][3])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-trn-clock.png — 32x48 (2x3, Class A)
#    시골 역 원목 기둥 양면 시계
# ---------------------------------------------------------------------------
def make_trn_clock() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cha = R["cha"]
    wod = R["wood"]
    rft = R["rooftile"]
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    mid = R["midori"]
    crm = R["cream"]
    yel = R["yellow"]
    fol = R["foliage"]
    pnk = R["pink"]
    ink = R["ink"]

    # Ground contact shadow
    c.soft_shadow(4, 41, 24, 46, wod[0])

    # 3/4 Carved Stone Pedestal Base (x=4..16, y=38..45)
    for y in range(38, 46):
        taper = 1 if y in (38, 45) else 0
        lx, rx = 4 + taper, 16 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 45:
                col = stn[0]
            elif y == 38:
                col = stn[2]
            elif y <= 40:
                # 3/4 Beveled top stone cap
                col = stn[5] if x <= 11 else stn[4]
            elif y == 41:
                col = stn[6] if x <= 10 else stn[4]
            else:
                col = stn[3] if (x <= 11 and x != 9) else flg[2]
            c.px(x, y, col)

    # Cozy Station-Base Flower Tuft & Stones beside Pedestal (x=15..22, y=40..45)
    for gx, gy, gc in (
        (16, 42, fol[3]), (17, 41, fol[4]), (18, 42, fol[5]),
        (19, 43, fol[3]), (17, 43, fol[2]), (20, 43, fol[4]),
        (16, 44, stn[3]), (18, 44, stn[4]), (20, 44, flg[2]), (21, 44, stn[2]),
    ):
        c.px(gx, gy, gc)
    draw_flower_cluster(c, 18, 41, pnk[4], pnk[5], yel[5])
    c.px(20, 42, yel[5])

    # Chamfered Heavy Oak Column Base Collar (x=6..14, y=33..38)
    for y in range(33, 39):
        lx, rx = (7, 13) if y <= 34 else (6, 14)
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = wod[1]
            elif y in (33, 35):
                col = cha[6] if x <= 10 else cha[4]
            else:
                col = cha[5] if x <= 9 else (cha[4] if x <= 11 else cha[2])
            c.px(x, y, col)

    # Tall Sturdy Timber Post Shaft (x=7..13, y=7..33)
    for y in range(7, 34):
        c.px(7, y, wod[1])
        c.px(8, y, cha[6])
        c.px(9, y, cha[5])
        c.px(10, y, cha[4])
        c.px(11, y, cha[3])
        c.px(12, y, cha[2])
        c.px(13, y, wod[0])
    # Wrought-iron post bands with rivets
    for by in (10, 23, 31):
        c.hline(7, 13, by, kur[1])
        c.hline(8, 11, by, kur[3])
        c.px(9, by, kur[5])

    # Cute Mini Shingled Post Cap & Brass Finial Spire (x=5..15, y=2..8)
    c.hline(9, 11, 2, wod[1])
    c.px(10, 2, yel[5])           # Brass weather-ball finial
    c.hline(9, 11, 3, cha[6])
    c.hline(8, 12, 4, rft[4])
    c.hline(7, 13, 5, rft[3])
    c.px(8, 5, rft[5])
    c.hline(6, 14, 6, rft[2])
    c.px(7, 6, rft[4])
    c.hline(5, 15, 7, cha[5])     # Eave trim
    c.hline(6, 14, 8, wod[0])     # Shadow under cap

    # Small Left Platform Direction Arrow Plaque (x=2..7, y=14..17)
    c.hline(3, 7, 14, mid[5])
    c.px(2, 15, mid[1])
    c.px(2, 16, mid[1])
    c.rect(3, 15, 7, 17, mid[3])
    c.hline(3, 7, 17, mid[0])
    c.hline(4, 6, 15, crm[5])

    # Ornate Wrought-Iron Scrollwork Arm Extending Right (x=13..27, y=8..13)
    c.hline(14, 26, 9, kur[3])
    c.hline(14, 27, 10, kur[1])
    c.px(27, 9, kur[2])
    c.px(28, 10, kur[1])
    # Curved iron top & under-scroll curls
    c.line(14, 13, 18, 10, kur[2])
    c.px(15, 12, kur[4])
    c.px(16, 8, kur[2])
    c.px(17, 7, kur[3])
    c.px(18, 7, kur[3])
    c.px(19, 8, kur[2])
    # Brass suspension ring above clock (x=20..22, y=10..11)
    c.rect(20, 10, 22, 11, cha[6])
    c.px(21, 10, yel[5])

    # --- Vintage Double-Sided Circular Station Drum Clock (cx=21, cy=18.5, r=6.8) ---
    # 3/4 Back-Right Cylindrical Drum Depth (shifted +2px right in heritage dark green + back brass rim)
    for y in range(12, 26):
        for x in range(16, 30):
            d_back = math.hypot(x - 22.8, y - 18.5)
            if d_back <= 6.7:
                if d_back >= 5.7:
                    c.px(x, y, cha[3] if y < 19 else wod[1])
                else:
                    c.px(x, y, mid[2] if y < 19 else mid[0])

    # Front Brass Bezel & Cream Dial Face (cx=20.5, cy=18.5, r=6.6)
    for y in range(11, 27):
        for x in range(13, 29):
            d = math.hypot(x - 20.5, y - 18.5)
            if d <= 6.7:
                if d >= 5.8:
                    # Outer dark contour
                    col = wod[0] if (x > 21 or y > 19) else wod[1]
                elif d >= 4.7:
                    # Warm gleaming brass bezel lit from top-left
                    if x + y < 37:
                        col = yel[5] if x + y < 34 else cha[6]
                    elif x + y < 41:
                        col = cha[5]
                    else:
                        col = cha[3]
                else:
                    # Vintage cream clock dial with subtle top bezel shadow
                    if y <= 14 and d >= 3.6:
                        col = crm[3]
                    else:
                        col = crm[6] if (x <= 21 and y <= 19) else crm[5]
                c.px(x, y, col)

    # Crisp 12 / 3 / 6 / 9 Hour Markers & Clock Hands (~10:10)
    c.px(20, 14, ink[1])  # 12 o'clock
    c.px(21, 14, ink[1])
    c.px(24, 18, ink[1])  # 3 o'clock
    c.px(20, 22, ink[1])  # 6 o'clock
    c.px(17, 18, ink[1])  # 9 o'clock

    # Hour hand pointing up-left (10) & Minute hand pointing up-right (2)
    c.line(20, 18, 18, 16, ink[0])
    c.line(21, 18, 23, 15, ink[0])
    c.px(20, 18, cha[5])  # Brass center pin

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-trn-crate.png — 32x32 (2x2, Class A)
#    배송 대기 농산물 나무 궤짝·송장
# ---------------------------------------------------------------------------
def make_trn_crate() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    stl = R["steel"]
    kur = R["kuro"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    blu = R["blue"]
    fol = R["foliage"]

    # Ground contact shadow
    c.soft_shadow(2, 26, 30, 30, wod[0])

    # Low Wooden Shipping Pallet / Duckboard Base (x=2..29, y=25..29)
    c.hline(2, 28, 26, cha[5])
    c.hline(2, 29, 27, ced[3])
    c.hline(2, 29, 28, wod[1])
    for sk in (4, 15, 26):
        c.rect(sk, 28, sk + 2, 29, wod[2])
        c.px(sk, 28, cha[3])

    # --- Crate 1: Bottom-Left Large Closed Slatted Crate (x=2..18, y=13..26) ---
    # 3/4 Top Rim Plane (y=13..16)
    c.border_rect(2, 13, 18, 16, cha[5], wod[1])
    c.hline(3, 17, 14, cha[6])
    c.hline(3, 17, 15, ced[4])
    # Front Slatted Face (y=16..26)
    c.border_rect(2, 16, 18, 26, cha[4], wod[1])
    for y in (18, 21, 24):
        c.hline(4, 16, y, wod[2])
    for y in (17, 19, 22, 25):
        c.hline(4, 16, y, cha[5] if y <= 19 else cha[4])
    # Corner vertical battens
    c.vline(3, 17, 25, cha[5])
    c.vline(17, 17, 25, cha[3])
    c.px(3, 17, kur[3])
    c.px(17, 17, kur[2])
    c.px(3, 25, kur[2])
    c.px(17, 25, kur[2])

    # Crisp Paper Shipping Invoice / Waybill pasted on Crate 1 Front (x=6..12, y=18..23)
    c.border_rect(6, 18, 12, 23, crm[6], ced[2])
    c.hline(7, 11, 19, red[3])  # Red urgent farm header
    c.hline(7, 10, 20, kur[3])
    c.hline(7, 11, 21, kur[4])
    c.px(11, 22, red[4])        # Red stamp seal

    # --- Crate 2: Bottom-Right Open Produce Crate (x=17..29, y=15..27) ---
    # 3/4 Open Top Bin filled with Straw, Apples & Squash (x=17..29, y=14..19)
    c.border_rect(17, 15, 29, 19, wod[2], wod[1])
    # Straw bedding
    for sx, sy in ((18, 17), (19, 18), (23, 18), (27, 17), (28, 18)):
        c.px(sx, sy, strw[4])
    # Fresh produce mounds peeking above crate rim
    c.ellipse(20.5, 16.0, 2.0, 1.8, red[3])
    c.px(20, 15, red[5])
    c.px(21, 14, fol[4])
    c.ellipse(24.0, 16.2, 2.1, 1.8, yel[4])
    c.px(23, 15, yel[5])
    c.ellipse(26.8, 16.5, 1.8, 1.6, ora[4])
    c.px(26, 15, ora[5])
    c.px(22, 17, red[4])

    # Front Wooden Crate Wall of Crate 2 (x=17..29, y=19..27)
    c.border_rect(17, 19, 29, 27, ced[4], wod[1])
    c.hline(18, 28, 19, cha[6])  # Front rim top edge
    c.hline(18, 28, 22, wod[2])  # Slat gap showing dark produce shadow
    c.hline(18, 28, 23, cha[5])
    c.hline(18, 28, 25, wod[2])
    c.vline(18, 20, 26, cha[5])
    c.vline(28, 20, 26, ced[2])

    # Hanging Paper Delivery Tag on Twine on Crate 2 (x=23..26, y=20..25)
    c.px(24, 20, strw[4])
    c.rect(23, 21, 26, 25, crm[5])
    c.hline(23, 26, 21, blu[3])
    c.px(24, 23, kur[3])
    c.px(25, 24, kur[4])

    # --- Crate 3: Top Stacked Parcel Crate with Steel Straps & Manifest (x=4..19, y=3..14) ---
    # Cast shadow on Crate 1 lid
    c.hline(5, 18, 14, wod[1])
    # 3/4 Top Planked Lid (x=4..19, y=3..7)
    for y in range(3, 8):
        for x in range(4, 20):
            if x in (4, 19) or y in (3, 7):
                col = wod[1]
            elif y == 5:
                col = ced[3]  # Plank seam
            else:
                col = cha[6] if x < 15 else cha[5]
                if y == 4 and x < 13:
                    col = cha[7]
            c.px(x, y, col)

    # Front Face of Top Crate (x=4..19, y=7..13)
    for y in range(8, 14):
        for x in range(4, 20):
            if x in (4, 19) or y == 13:
                col = wod[1]
            elif x == 5:
                col = cha[5]
            elif x == 18:
                col = cha[3]
            else:
                col = cha[4] if y != 10 else wod[2]
            c.px(x, y, col)

    # Two Galvanized Steel Shipping Straps wrapping over top & front (x=7 and x=16)
    for sx in (7, 16):
        c.vline(sx, 4, 6, stl[5])
        c.px(sx, 4, crm[6])
        c.vline(sx, 7, 12, stl[3])

    # Manifest Label Pouch on Top Lid + Red Up-Arrow Stencil on Front
    c.rect(9, 4, 14, 6, crm[6])
    c.hline(10, 13, 5, blu[3])
    # Tiny red fragile/up badge on front center (x=10..13, y=9..11)
    c.rect(10, 9, 13, 11, crm[5])
    c.px(11, 9, red[3])
    c.px(12, 9, red[3])
    c.px(11, 10, red[4])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-trn-cart.png — 48x32 (3x2, Class A)
#    역 승강장 목재 수하물 손수레
# ---------------------------------------------------------------------------
def make_trn_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    stl = R["steel"]
    kur = R["kuro"]
    mid = R["midori"]
    crm = R["cream"]
    brk = R["brick"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.soft_shadow(6, 26, 44, 30, kur[0])

    # Far-side pair of iron trolley wheels peeking behind deck (3/4 depth)
    for fwx in (11, 34):
        c.ellipse(float(fwx), 24.5, 3.0, 2.8, kur[1])
        c.px(fwx, 24, cha[3])

    # Back Rail hints of End Racks (behind cargo)
    c.vline(10, 8, 18, mid[2])
    c.vline(40, 8, 18, mid[2])

    # --- Cargo Left: Two Shiny Galvanized Dairy Milk Cans (x=11..24, y=6..19) ---
    # Back-right milk can (x=18..24, y=7..19) & Front-left milk can (x=11..18, y=6..19)
    for mcx0, mcy0, w in ((18, 7, 7), (11, 6, 8)):
        rx1 = mcx0 + w - 1
        # Cylindrical lower can body (y = mcy0+5 .. 19)
        for y in range(mcy0 + 4, 20):
            for x in range(mcx0, rx1 + 1):
                if x == mcx0 or x == rx1:
                    col = stl[0]
                elif x == mcx0 + 1:
                    col = stl[4]
                elif x == mcx0 + 2:
                    col = stl[6] if y < 15 else stl[5]  # Left specular column
                elif x <= rx1 - 2:
                    col = stl[4] if x == mcx0 + 3 else stl[3]
                else:
                    col = stl[2]
                c.px(x, y, col)
        # Dairy blue/cream farm band around belly
        c.hline(mcx0 + 1, rx1 - 1, mcy0 + 7, blu[3])
        c.px(mcx0 + 2, mcy0 + 7, blu[5])
        c.px(mcx0 + 3, mcy0 + 7, crm[6])
        # Tapered shoulder & neck (mcy0+2 .. mcy0+3)
        c.hline(mcx0 + 1, rx1 - 1, mcy0 + 3, stl[5])
        c.px(mcx0 + 2, mcy0 + 3, crm[6])
        c.px(mcx0, mcy0 + 3, stl[1])
        c.px(rx1, mcy0 + 3, stl[0])
        c.hline(mcx0 + 2, rx1 - 2, mcy0 + 2, stl[3])
        c.px(mcx0 + 1, mcy0 + 2, stl[1])
        c.px(rx1 - 1, mcy0 + 2, stl[0])
        # Flared 3/4 Round Lid Top (mcy0 .. mcy0+1)
        c.hline(mcx0 + 1, rx1 - 1, mcy0, stl[1])
        c.hline(mcx0 + 2, rx1 - 2, mcy0, stl[6])
        c.hline(mcx0 + 1, rx1 - 1, mcy0 + 1, stl[5])
        c.px(mcx0 + 1, mcy0 + 1, stl[1])
        c.px(rx1 - 1, mcy0 + 1, stl[0])
        # Tiny side ear handles
        c.px(mcx0, mcy0 + 4, stl[3])
        c.px(rx1, mcy0 + 4, stl[2])

    # --- Cargo Right: Two Stacked Vintage Suitcases (x=25..39, y=6..19) ---
    # Bottom Large Cognac-Leather Trunk (x=25..39, y=12..19)
    # 3/4 Top Plane (y=12..14)
    c.border_rect(25, 12, 39, 14, brk[4], wod[0])
    c.hline(26, 38, 13, brk[5])
    # Front Trunk Face (y=14..19)
    c.border_rect(25, 14, 39, 19, brk[3], wod[0])
    c.hline(26, 38, 15, brk[4])
    # Leather straps & brass corner clasps
    for sx in (28, 36):
        c.vline(sx, 12, 19, wod[1])
        c.px(sx, 16, yel[5])  # Brass buckle
    c.px(25, 14, cha[6])
    c.px(39, 14, cha[5])
    # Travel stickers (mint & cream)
    c.rect(31, 16, 33, 17, tel[4])
    c.px(34, 17, crm[6])

    # Top Smaller Vintage Teal/Navy Valise Suitcase (x=27..37, y=6..12)
    c.border_rect(27, 7, 37, 9, tel[4], tel[0])
    c.hline(28, 36, 8, tel[5])  # 3/4 top lid
    c.border_rect(27, 9, 37, 12, tel[3], tel[0])
    # Leather top handle & brass latches + cream luggage tag
    c.hline(31, 33, 6, cha[4])
    c.px(31, 7, wod[1])
    c.px(33, 7, wod[1])
    c.px(29, 10, yel[5])
    c.px(35, 10, yel[5])
    c.rect(36, 10, 38, 11, crm[5])
    c.px(37, 10, red[4])

    # --- 3/4 Oak Planked Trolley Deck & Iron Undercarriage (x=7..42, y=18..24) ---
    c.hline(8, 41, 18, cha[6])    # Visible 3/4 deck top plane
    c.hline(7, 42, 19, cha[5])
    c.hline(7, 42, 20, ced[4])
    # Heavy side oak beam with iron bolt rivets (y=21..22)
    c.hline(7, 42, 21, cha[4])
    c.hline(7, 42, 22, wod[1])
    for rx in (9, 17, 25, 33, 40):
        c.px(rx, 21, kur[3])
    # Dark iron axle undercarriage (y=23)
    c.hline(10, 39, 23, kur[1])

    # Slatted Heritage-Green & Oak End Racks + Left Pull-Handle (x=3..9 and x=41..44)
    # Left headboard rack (x=7..9, y=8..21)
    for y in range(8, 21):
        c.px(7, y, mid[1])
        c.px(8, y, mid[5] if y < 15 else mid[4])
        c.px(9, y, cha[5] if y in (10, 11, 14, 15) else mid[2])
    c.hline(7, 10, 8, cha[6])
    # Front-left diagonal iron pull tongue & T-handle (x=3..7, y=14..21)
    c.line(3, 15, 7, 20, kur[2])
    c.line(4, 15, 7, 19, kur[4])
    c.vline(3, 13, 16, cha[5])
    c.px(3, 13, cha[7])

    # Right push-bar rack (x=41..44, y=9..21)
    for y in range(9, 21):
        c.px(41, y, cha[4] if y in (11, 12, 15, 16) else mid[3])
        c.px(42, y, mid[5])
        c.px(43, y, mid[1])
    c.hline(40, 44, 9, cha[6])
    c.px(44, 10, cha[5])

    # Near-Side Pair of Spoked Iron Trolley Wheels (cx=14, cy=25.5 and cx=36, cy=25.5, r=3.6)
    for wcx in (14, 36):
        for y in range(22, 30):
            for x in range(wcx - 4, wcx + 5):
                d = math.hypot(x - wcx, y - 25.5)
                if 2.6 <= d <= 3.8:
                    c.px(x, y, kur[2] if y < 27 else kur[0])
                elif d <= 1.3:
                    c.px(x, y, cha[5])
        # Wheel spokes
        c.px(wcx, 23, kur[4])
        c.px(wcx, 28, kur[2])
        c.px(wcx - 2, 25, kur[3])
        c.px(wcx + 2, 26, kur[3])
        c.px(wcx, 25, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-trn-sign.png — 64x48 (4x3, Class A)
#    마을 입구 환영 목재 아치 표지판
# ---------------------------------------------------------------------------
def make_trn_sign() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    rft = R["rooftile"]
    stn = R["stone"]
    flg = R["flagstone"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    ora = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    strw = R["straw"]
    kur = R["kuro"]

    # Ground contact shadows ONLY under left & right pillar bases (center walkway open!)
    c.soft_shadow(3, 41, 21, 46, wod[0])
    c.soft_shadow(43, 41, 61, 46, wod[0])

    # --- Left & Right Timber Pillars, Stone Pedestals & Flower Boxes ---
    for px0, is_left in ((9, True), (49, False)):
        # Diagonal timber knee braces under arch beam (y=12..21)
        if is_left:
            c.line(15, 19, 21, 13, cha[5])
            c.line(15, 20, 22, 13, cha[3])
            c.line(15, 21, 22, 14, wod[1])
            c.line(9, 18, 6, 13, cha[4])
        else:
            c.line(48, 19, 42, 13, cha[4])
            c.line(48, 20, 41, 13, cha[3])
            c.line(48, 21, 41, 14, wod[1])
            c.line(54, 18, 57, 13, cha[3])

        # Heavy Hewn Oak Pillar Post (width 6px: px0 .. px0+5, y=12..34)
        for y in range(12, 35):
            c.px(px0, y, wod[1])
            c.px(px0 + 1, y, cha[6] if is_left else cha[5])
            c.px(px0 + 2, y, cha[5] if is_left else cha[4])
            c.px(px0 + 3, y, cha[4] if is_left else cha[3])
            c.px(px0 + 4, y, cha[3] if is_left else cha[2])
            c.px(px0 + 5, y, wod[0])
            if y == 13:
                c.hline(px0 + 1, px0 + 4, y, wod[1])  # Under-beam shadow

        # 3/4 River-Stone Masonry Pedestal (px0-2 .. px0+7, y=31..42)
        sx0, sx1 = px0 - 2, px0 + 7
        for y in range(31, 43):
            for x in range(sx0, sx1 + 1):
                if x == sx0 or x == sx1 or y == 42:
                    col = stn[0]
                elif y == 31:
                    col = stn[1]
                elif y <= 33:
                    # 3/4 Stone cap ledge
                    col = stn[5] if x < sx0 + 6 else stn[4]
                else:
                    # Rounded river-cobble coursework
                    joint = ((x + (2 if ((y - 34) // 3) % 2 else 0)) % 4 == 0) or ((y - 34) % 3 == 0)
                    if joint:
                        col = flg[1]
                    else:
                        col = stn[4] if (x + y) % 3 != 0 else stn[3]
                c.px(x, y, col)

        # Overflowing Cedar Flower Planter Box in front of Pedestal (px0-5 .. px0+9, y=37..45)
        bx0, bx1 = (4, 19) if is_left else (44, 59)
        # Lush foliage cushion above planter rim (y=34..38)
        for y in range(35, 39):
            for x in range(bx0 + 1, bx1):
                if (x + y) % 5 != 0 or y >= 37:
                    c.px(x, y, fol[4] if (x + y) % 2 == 0 else fol[3])
        # Planter wooden box (y=38..45)
        c.hline(bx0, bx1, 38, cha[6])  # 3/4 planter rim
        for y in range(39, 46):
            for x in range(bx0, bx1 + 1):
                if x == bx0 or x == bx1 or y == 45:
                    col = wod[0]
                elif y == 42:
                    col = wod[2]
                else:
                    col = cha[5] if (x < bx0 + 10 and y < 42) else cha[3]
                c.px(x, y, col)
        # Trailing leaves & colorful cottage blossoms
        c.px(bx0 + 2, 39, fol[4])
        c.px(bx1 - 3, 39, fol[3])
        if is_left:
            draw_flower_cluster(c, 7, 36, yel[4], yel[5], ora[4])
            draw_flower_cluster(c, 12, 35, pnk[4], pnk[5], yel[5])
            draw_flower_cluster(c, 16, 36, red[4], red[5], yel[5])
        else:
            draw_flower_cluster(c, 47, 36, pnk[4], pnk[5], yel[5])
            draw_flower_cluster(c, 52, 35, yel[4], yel[5], ora[4])
            draw_flower_cluster(c, 56, 36, red[4], red[5], yel[5])

    # --- Cute Warm Glowing Hanging Brass Lanterns under Inner Braces (x=18 and x=45) ---
    for lx in (18, 45):
        c.vline(lx, 15, 17, kur[2])       # Chain
        c.hline(lx - 1, lx + 1, 18, kur[2])
        c.rect(lx - 1, 19, lx + 1, 21, yel[4])
        c.px(lx, 19, yel[5])              # Warm lantern glow
        c.px(lx, 20, ora[4])
        c.hline(lx - 1, lx + 1, 22, kur[1])

    # --- Gently Arched 3/4 Shingled Timber Canopy Roof (x=3..60, y=2..14) ---
    for x in range(3, 61):
        # Gentle rustic arch curve peaking in center (x=31.5): 3px higher at center than ends
        dx = abs(x - 31.5) / 28.5
        arch_drop = int(round(dx * dx * 3.2))  # 0 in center .. 3 at eaves ends
        y_top = 2 + arch_drop
        y_bot = 11 + arch_drop
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if x in (3, 60) or dy == 0:
                col = wod[1]
            elif dy == 1:
                # Sunlit curved oak ridge beam
                col = cha[7] if x < 38 else cha[6]
            elif dy == 2:
                col = cha[5]
            elif dy == y_bot - y_top:
                col = wod[0]
            elif dy == y_bot - y_top - 1:
                # Curved lower timber tie-beam fascia
                col = cha[5] if x < 42 else cha[4]
            else:
                # 3/4 Shingled roof slope courses
                course = dy in (5, 7)
                seam = ((x + dy * 2) % 5 == 0)
                if course or seam:
                    col = rft[1] if x > 32 else rft[2]
                else:
                    col = rft[4] if (x < 34 and dy <= 5) else (rft[3] if x < 48 else rft[2])
                    if x < 24 and dy == 3:
                        col = rft[5]
            c.px(x, y, col)

    # --- Hanging Carved Wooden Village Greeting Signboard (x=18..45, y=12..23) ---
    # Two short iron suspension chains under center arch (x=22 and x=41)
    c.vline(22, 11, 13, kur[3])
    c.vline(41, 11, 13, kur[3])

    # Signboard frame with notched rustic corners (x=18..45, y=13..22)
    for y in range(13, 23):
        lx, rx = (19, 44) if y in (13, 22) else (18, 45)
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 22:
                col = wod[0]
            elif y == 13:
                col = cha[6]  # 3/4 top plank thickness
            elif y == 14 or x == lx + 1:
                col = cha[5]
            elif y == 21 or x == rx - 1:
                col = cha[3]
            else:
                # Warm honey-birch carved sign face
                col = strw[5] if (x + y) % 5 != 0 else yel[5]
            c.px(x, y, col)

    # Cute Carved Pine-Tree / Sun Valley Emblem on left of sign (x=21..24, y=16..19)
    c.px(22, 16, grn[4])
    c.hline(21, 23, 17, fol[4])
    c.hline(21, 23, 18, fol[3])
    c.px(22, 19, wod[2])
    c.px(24, 16, ora[4])

    # Crisp Pixel Greeting Lettering ("FARM VALLEY" style 2-row rustic strokes, x=26..42, y=16..19)
    for lx in (26, 27, 29, 31, 32, 34, 36, 37, 39, 41, 42):
        c.px(lx, 16, wod[1])
    for lx in (26, 29, 30, 31, 34, 36, 39, 40, 42):
        c.px(lx, 17, wod[2])
    for lx in (26, 27, 29, 31, 34, 35, 37, 39, 42):
        c.px(lx, 18, wod[1])
    c.hline(27, 41, 20, red[3])  # Warm decorative underline flourish

    # --- Climbing Ivy Vines & Tiny Wildflowers draping Pillars & Canopy ---
    # Left pillar climbing vine (y=14..32) + top-left roof drape
    vine_pts = [
        (10, 31), (11, 30), (11, 29), (12, 28), (13, 27), (12, 26), (11, 25),
        (10, 24), (10, 23), (11, 22), (12, 21), (13, 20), (12, 19), (11, 18),
        (10, 17), (10, 16), (11, 15), (12, 13), (13, 12), (14, 10), (15, 9),
        (16, 9), (17, 8), (18, 9), (13, 9), (11, 10), (9, 11),
        # Right eaves ivy cluster
        (46, 8), (47, 8), (48, 9), (49, 10), (50, 10), (51, 11), (52, 12),
        (51, 15), (52, 16), (53, 17), (52, 18), (51, 19), (50, 25), (51, 26), (52, 27),
    ]
    for idx, (vx, vy) in enumerate(vine_pts):
        c.px(vx, vy, fol[5] if idx % 3 == 0 else (fol[4] if idx % 2 == 0 else fol[2]))
        if idx % 4 == 1:
            c.px(vx + 1, vy, grn[4])
    # Tiny blossom buds in the climbing ivy
    for bx, by, bc in ((11, 27, pnk[5]), (12, 17, yel[5]), (15, 8, pnk[4]), (48, 8, yel[5]), (52, 15, pnk[5])):
        c.px(bx, by, bc)

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-trn-grv-dc.png — 48x16 (3x1, Class C, decal=true)
#     시골길 자갈·흙길 바퀴 흔적(바닥)
# ---------------------------------------------------------------------------
def make_trn_grv_dc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ear = R["earth"]
    sol = R["soil"]
    stn = R["stone"]
    kin = R["kinari"]
    strw = R["straw"]
    mos = R["moss"]

    # Flat Walkable Class C Decal: ZERO vertical wall, ZERO drop shadow, organic tapered ends!
    # Two parallel wagon-wheel rut tracks across x=2..45 (upper rut ~y=3..6, lower rut ~y=10..13)
    for rut_idx, base_y in enumerate((4, 11)):
        x_start = 2 if rut_idx == 0 else 3
        x_end = 45 if rut_idx == 0 else 44
        for x in range(x_start, x_end + 1):
            # Gentle organic country-road meander (0 or 1px shift)
            wy = base_y + (1 if ((x + rut_idx * 9) // 8) % 2 == 1 else 0)
            dist_end = min(x - x_start, x_end - x)

            # Taper softly into scattered crumbs at both left & right ends
            if dist_end == 0 and x % 2 == 1:
                continue
            if dist_end <= 2:
                c.px(x, wy, ear[3] if x % 2 == 0 else strw[3])
                continue

            # Upper shaded edge of pressed wheel rut (away from top-left light -> shadowed groove wall)
            if (x + rut_idx) % 4 != 0:
                c.px(x, wy - 1, ear[1] if x % 3 != 0 else sol[2])
            # Pressed wheel track floor
            c.px(x, wy, sol[2] if (x * 3 + rut_idx) % 5 != 0 else ear[0])
            if dist_end >= 5 and (x + rut_idx * 3) % 2 == 0:
                c.px(x, wy + 1, ear[2] if x % 4 != 0 else sol[3])
            # Sunlit lower rim of pressed rut catching top-left daylight
            if (x + rut_idx * 2) % 3 != 0:
                c.px(x, wy + 2, ear[5] if x % 2 == 0 else strw[4])

    # Soft sandy gravel scatter along middle lane crown (y=7..9) without forming a solid box
    for x in range(5, 43):
        if (x * 7) % 3 == 0:
            py = 7 + (x % 3)
            c.px(x, py, ear[4] if x % 2 == 0 else strw[3])

    # Pale River-Gravel Pebbles (2x2 & 2x1 & 1x1 flat clusters, lit top-left, zero vertical shadow)
    pebbles_2x2 = [
        (7, 7), (14, 1), (21, 7), (28, 8), (35, 2), (40, 7), (12, 13), (31, 13),
    ]
    for px0, py0 in pebbles_2x2:
        c.px(px0, py0, kin[4])
        c.px(px0 + 1, py0, stn[5])
        c.px(px0, py0 + 1, stn[4])
        c.px(px0 + 1, py0 + 1, stn[3])

    pebbles_small = [
        (4, 8, stn[5]), (9, 2, kin[3]), (11, 8, strw[4]), (16, 8, stn[5]),
        (17, 8, stn[4]), (19, 3, kin[4]), (24, 2, stn[4]), (25, 8, kin[4]),
        (26, 8, stn[3]), (33, 7, strw[4]), (37, 8, kin[4]), (43, 8, stn[4]),
        (6, 13, stn[4]), (18, 14, kin[3]), (23, 13, strw[4]), (38, 14, stn[4]),
        (42, 3, kin[3]), (2, 7, ear[4]), (45, 9, ear[4]),
    ]
    for px0, py0, col in pebbles_small:
        c.px(px0, py0, col)

    # Subtle crushed lane moss / clover flecks at organic outer margins
    for mx, my, mc in ((8, 1, mos[3]), (9, 1, mos[4]), (27, 14, mos[3]), (39, 1, mos[4])):
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Verification & 5x2 4x QA Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-trn-bus", 4, 3, "Class A", make_trn_bus),
    ("fm-w02-trn-truck", 4, 2, "Class A", make_trn_truck),
    ("fm-w02-trn-bike", 2, 2, "Class A", make_trn_bike),
    ("fm-w02-trn-post", 1, 2, "Class A", make_trn_post),
    ("fm-w02-trn-bench", 3, 2, "Class A", make_trn_bench),
    ("fm-w02-trn-clock", 2, 3, "Class A", make_trn_clock),
    ("fm-w02-trn-crate", 2, 2, "Class A", make_trn_crate),
    ("fm-w02-trn-cart", 3, 2, "Class A", make_trn_cart),
    ("fm-w02-trn-sign", 4, 3, "Class A", make_trn_sign),
    ("fm-w02-trn-grv-dc", 3, 1, "Class C (decal)", make_trn_grv_dc),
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
    cell_w, cell_h = 310, 306
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b05 Station, Post, Bus & Delivery (4x QA + 1x | farm-valley.json)",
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
        stage_y = y0 + 14 + (204 - sp4.height) // 2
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

        short_id = item_id.replace("fm-w02-", "")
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
