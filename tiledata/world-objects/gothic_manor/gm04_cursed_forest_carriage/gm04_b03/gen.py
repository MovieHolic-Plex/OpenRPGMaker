#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM04 batch gm04_b03.

Slug: gm04_cursed_forest_carriage / Batch: gm04_b03
Title: 빅토리아 검은 마차·영구차·마구간·가로등·철제 문주 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible roof/top planes + front/side elevations,
top-left moonlight speculars + warm amber gaslamp glows drawn AFTER outlining).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "gm04_b03"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to gothic-manor.json RGBA tuples."""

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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Victorian Carriage, Ironwork & Gaslamp Helpers
# ---------------------------------------------------------------------------
def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    for y in range(max(0, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 1)) + 1):
        for x in range(max(0, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 1)) + 1):
            if c.buf[y, x, 3] != 0:
                continue
            d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if d <= 0.78:
                c.px(x, y, ink[0])
            elif d <= 1.0:
                c.px(x, y, asp[0])


def draw_spoked_wheel(
    c: Canvas,
    cx: int,
    cy: int,
    rad: int,
    rim_hi: RGBA,
    spoke_col: RGBA,
    hub_col: RGBA,
    is_back_depth: bool = False,
) -> None:
    """Crisp pixel-art spoked Victorian carriage wheel."""
    ink = R["ink"]
    kr = R["kuro"]
    if is_back_depth:
        # Far-side 3/4 wheel peeking slightly behind undercarriage
        for ang_d in range(0, 360, 45):
            ar = math.radians(ang_d)
            c.line(cx, cy, int(round(cx + (rad - 1) * math.cos(ar))), int(round(cy + (rad - 1) * math.sin(ar))), kr[1])
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                d = math.hypot(x - cx, y - cy)
                if rad - 1.1 <= d <= rad + 0.35:
                    c.px(x, y, kr[0])
        c.px(cx, cy, kr[2])
        return

    # 8 thin radial spokes first
    for ang_d in (0, 45, 90, 135, 180, 225, 270, 315):
        ar = math.radians(ang_d)
        sx = int(round(cx + (rad - 1.2) * math.cos(ar)))
        sy = int(round(cy + (rad - 1.2) * math.sin(ar)))
        c.line(cx, cy, sx, sy, spoke_col)

    # Iron tire outer ring + painted felloe inner ring
    for y in range(cy - rad - 1, cy + rad + 2):
        for x in range(cx - rad - 1, cx + rad + 2):
            d = math.hypot(x - cx, y - cy)
            if rad - 0.55 <= d <= rad + 0.45:
                c.px(x, y, kr[3] if (x - cx + y - cy < -rad * 0.4) else ink[0])
            elif rad - 1.45 <= d < rad - 0.55:
                c.px(x, y, rim_hi if (x - cx + y - cy < 0) else kr[1])

    # Hub cap
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, ink[0])
    c.px(cx, cy, hub_col)
    c.px(cx - 1, cy - 1, kr[2])


def draw_brass_lamp(c: Canvas, lx: int, ly: int) -> None:
    """Small carriage side-lamp with warm amber flame drawn AFTER outlining."""
    kr = R["kuro"]
    ch = R["cha"]
    org = R["orange"]
    c.px(lx, ly - 2, ch[6])  # top brass finial
    c.hline(lx - 1, lx + 1, ly - 1, kr[1])
    c.rect(lx - 1, ly, lx + 1, ly + 2, kr[0])
    c.px(lx, ly + 3, ch[5])  # bottom brass tail
    # Warm glow core drawn AFTER frame!
    c.px(lx, ly, org[5])
    c.px(lx, ly + 1, org[4])
    c.px(lx - 1, ly + 1, org[3])


# ---------------------------------------------------------------------------
# 10 Victorian Carriage, Stable & Manor Driveway Generators (gm04_b03)
# ---------------------------------------------------------------------------
def make_veh_crg() -> Canvas:
    """gm-w04-veh-crg (5x3 = 80x48): Glossy black Victorian noble coach with crimson curtains & gold trim."""
    c = Canvas(5, 3)
    draw_ground_shadow(c, 43.0, 43.0, 32.0, 3.5)

    ink = R["ink"]
    kr = R["kuro"]
    ch = R["cha"]
    rd = R["red"]
    st = R["steel"]
    gl = R["glass"]

    # Far-side 3/4 depth wheels peeking behind undercarriage
    draw_spoked_wheel(c, 19, 35, 5, kr[2], kr[2], kr[3], is_back_depth=True)
    draw_spoked_wheel(c, 58, 33, 7, kr[2], kr[2], kr[3], is_back_depth=True)

    # Horse hitch shafts extending left (x=3..18, y=28..33)
    c.line(4, 30, 18, 32, kr[2])
    c.line(4, 31, 18, 33, ink[0])
    c.line(6, 27, 18, 30, kr[3])  # upper 3/4 far shaft
    c.px(3, 30, ch[6])  # brass shaft tip

    # Steel C-springs & undercarriage chassis bar
    c.hline(17, 65, 33, ink[0])
    c.hline(18, 64, 32, kr[2])
    # Curved rear & front leaf springs
    for sx, sy in [(16, 30), (15, 31), (16, 32), (65, 29), (66, 30), (66, 31), (65, 32)]:
        c.px(sx, sy, st[3])

    # Elevated front driver's box seat (x=14..25, y=15..29) + tufted crimson cushion
    c.polygon([(13, 24), (16, 29), (26, 29), (26, 17), (18, 17), (17, 23)], ink[0])
    c.rect(18, 18, 25, 28, kr[1])
    c.hline(19, 25, 16, rd[3])  # crimson velvet driver seat top plane
    c.hline(19, 25, 17, rd[1])
    c.line(13, 23, 17, 28, kr[3])  # driver slanted footboard

    # Rear footman luggage perch (x=65..72, y=24..30) + strapped leather trunk
    c.rect(66, 21, 73, 29, ink[0])
    c.rect(67, 22, 72, 28, R["wood"][2])
    c.hline(67, 72, 22, R["wood"][4])  # trunk 3/4 top plane
    c.vline(69, 22, 28, ch[5])  # brass trunk strap

    # Main Glossy Black Victorian Coach Cabin:
    # 1) Visible 3/4 Curved Roof Plane (x=25..66, y=8..14) catching cool moonlight!
    c.polygon([(27, 8), (63, 8), (66, 14), (25, 14)], ink[0])
    c.hline(28, 62, 9, kr[5])   # bright moonlight specular edge along roof crown
    c.hline(27, 63, 10, kr[4])
    c.rect(26, 11, 65, 13, kr[2])
    c.hline(25, 66, 14, ch[6])  # gilded cornice molding strip!
    # Ornate brass luggage rail on roof top
    for rx in range(29, 62, 4):
        c.px(rx, 7, ch[5])
    c.hline(29, 61, 7, kr[3])
    c.px(29, 7, ch[6])
    c.px(61, 7, ch[6])

    # 2) Curved Boat-Shaped Coach Body Elevation (x=25..66, y=15..32)
    c.polygon([(25, 15), (66, 15), (64, 29), (58, 32), (32, 32), (26, 29)], ink[0])
    for y in range(15, 32):
        inset = 0 if y < 27 else (y - 26)
        x0, x1 = 26 + inset, 65 - inset
        for x in range(x0, x1 + 1):
            # Glossy black lacquer reflection band at y=25..26
            if y == 25:
                col = kr[4]
            elif y == 26:
                col = kr[2]
            elif y < 25:
                col = kr[1]
            else:
                col = kr[0]
            c.px(x, y, col)

    # Golden filigree scroll waist-trim & central door outline (x=41..50, y=16..30)
    c.hline(26, 65, 24, ch[5])
    c.vline(40, 15, 31, ink[0])
    c.vline(51, 15, 31, ink[0])
    c.px(49, 25, ch[7])  # golden door handle
    # Golden royal heraldic crest on center door panel (x=44..47, y=26..29)
    c.rect(44, 26, 47, 28, ch[5])
    c.px(45, 26, ch[7])
    c.px(45, 27, rd[3])
    c.px(46, 27, ch[6])
    c.hline(45, 46, 29, ch[5])
    # Gold scroll corners on lower quarter panels
    for gx, gy in [(30, 27), (31, 28), (32, 28), (59, 28), (60, 28), (61, 27)]:
        c.px(gx, gy, ch[5])

    # 3) Three Arched Coach Windows with Gathered Crimson Velvet Curtains (drawn cleanly inside panels)
    win_boxes = [(29, 17, 37, 22), (42, 17, 49, 22), (54, 17, 62, 22)]
    for wx0, wy0, wx1, wy1 in win_boxes:
        c.rect(wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1, ink[0])
        # Dark nocturnal glass center
        c.rect(wx0, wy0, wx1, wy1, gl[1])
        c.px(wx0 + 3, wy0 + 1, gl[4])  # glass reflection slash
        c.px(wx0 + 2, wy0 + 2, gl[3])
        # Lush crimson velvet swagged curtains draped left & right of each window!
        c.vline(wx0, wy0, wy1, rd[3])
        c.vline(wx0 + 1, wy0, wy1 - 1, rd[4])
        c.px(wx0 + 2, wy0, rd[2])
        c.vline(wx1, wy0, wy1, rd[1])
        c.vline(wx1 - 1, wy0, wy1 - 1, rd[2])
        c.px(wx1 - 2, wy0, rd[1])

    # Folding iron carriage step below door
    c.hline(44, 47, 34, st[3])
    c.vline(45, 32, 34, ink[0])

    # Foreground spoked wheels (front smaller r=6 at x=21,y=37; rear tall r=8 at x=56,y=35)
    draw_spoked_wheel(c, 21, 37, 6, rd[2], ch[5], ch[7])
    draw_spoked_wheel(c, 56, 35, 8, rd[2], ch[5], ch[7])

    # Glowing warm amber brass carriage lamp mounted at front pillar (x=25, y=17) AFTER outlining!
    draw_brass_lamp(c, 25, 17)
    return c


def make_veh_hrs() -> Canvas:
    """gm-w04-veh-hrs (5x3 = 80x48): Ornate black-and-silver Victorian funerary hearse with ostrich plumes."""
    c = Canvas(5, 3)
    draw_ground_shadow(c, 44.0, 43.0, 32.5, 3.5)

    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wd = R["wood"]
    mp = R["maple"]

    # Far-side depth wheels
    draw_spoked_wheel(c, 19, 35, 5, kr[2], kr[2], st[4], is_back_depth=True)
    draw_spoked_wheel(c, 60, 33, 7, kr[2], kr[2], st[4], is_back_depth=True)

    # Black horse shafts extending left
    c.line(4, 30, 18, 32, kr[2])
    c.line(4, 31, 18, 33, ink[0])
    c.line(6, 27, 18, 30, st[3])
    c.px(3, 30, st[5])

    # Undercarriage & silver-trimmed funerary chassis
    c.hline(17, 69, 32, ink[0])
    c.hline(18, 68, 31, st[3])

    # Front driver's box (x=14..24, y=16..29)
    c.polygon([(13, 24), (16, 29), (25, 29), (25, 17), (18, 17), (17, 23)], ink[0])
    c.rect(18, 18, 24, 28, kr[1])
    c.hline(19, 24, 16, mp[2])  # dark purple-burgundy mourning seat cushion
    c.hline(19, 24, 17, mp[0])

    # Ornate 3/4 Hearse Roof Deck (x=25..70, y=9..15) + Silver Gothic Cresting
    c.polygon([(27, 9), (68, 9), (70, 15), (25, 15)], ink[0])
    c.hline(28, 67, 10, st[5])  # silver roof rail highlight
    c.rect(27, 11, 69, 13, kr[2])
    c.hline(26, 69, 12, kr[4])  # glossy roof moonlight sheen
    c.hline(25, 70, 14, st[4])  # silver cornice frieze
    c.hline(25, 70, 15, ink[0])

    # 6 Dark Victorian Ostrich Plumes crowning roof corners & center!
    for px_c, py_b in [(27, 9), (41, 8), (55, 8), (68, 9), (34, 8), (61, 8)]:
        # Feathery curved plume tuft
        c.rect(px_c - 1, py_b - 4, px_c + 1, py_b - 1, ink[0])
        c.vline(px_c, py_b - 5, py_b - 1, kr[2])
        c.px(px_c - 1, py_b - 4, kr[4])  # moonlight feather tip sheen
        c.px(px_c - 1, py_b - 3, kr[3])
        c.px(px_c + 1, py_b - 5, kr[2])
        c.px(px_c, py_b, st[5])  # silver plume holder finial

    # Crystal-Glass Coffin Gallery Body (x=25..70, y=16..31)
    c.rect(25, 16, 70, 31, ink[0])
    # Lower carved black-and-silver scalloped drapery skirt (y=27..30)
    c.rect(26, 27, 69, 30, kr[1])
    c.hline(26, 69, 27, st[4])
    for sx in range(28, 68, 5):
        c.px(sx, 29, st[5])
        c.px(sx + 1, 29, st[3])

    # Wide Beveled Crystal Viewing Gallery (x=27..68, y=16..26) showing Coffin inside!
    c.rect(27, 16, 68, 26, gl[1])
    # 3/4 Mahogany & Silver Casket resting inside the glass hearse!
    c.polygon([(31, 22), (34, 19), (62, 19), (65, 22), (65, 25), (31, 25)], ink[0])
    c.hline(34, 62, 20, wd[4])  # casket 3/4 lid top plane
    c.hline(33, 63, 21, wd[3])
    c.rect(32, 22, 64, 25, wd[1])
    # Purple-crimson velvet pall & silver cross on coffin lid
    c.rect(42, 20, 53, 24, mp[2])
    c.hline(43, 52, 20, mp[4])
    c.hline(45, 50, 21, st[6])  # silver cross bar
    c.vline(47, 20, 23, st[6])

    # Carved Silver- & Ebony Gothic Colonnettes & Arched Spandrels over the glass gallery
    for col_x in (26, 40, 54, 68):
        c.vline(col_x, 16, 26, st[4])
        c.vline(col_x + 1, 16, 26, kr[0])
    # Gothic arch spandrel corners at top of each glass bay + diagonal glass sheen
    for bay_x0, bay_x1 in [(28, 39), (42, 53), (56, 67)]:
        c.hline(bay_x0, bay_x1, 16, st[3])
        c.px(bay_x0, 17, kr[1])
        c.px(bay_x1, 17, kr[1])
        c.line(bay_x0 + 2, 24, bay_x0 + 6, 18, gl[5])  # crystal glass glint

    # Silver-rimmed funerary spoked wheels
    draw_spoked_wheel(c, 21, 37, 6, st[4], st[3], st[6])
    draw_spoked_wheel(c, 58, 35, 8, st[4], st[3], st[6])

    # Silver funerary carriage lamp with cool-amber candle glow (AFTER outlining)
    c.px(25, 15, st[6])
    c.rect(24, 16, 26, 19, ink[0])
    c.px(25, 17, R["orange"][5])
    c.px(25, 18, R["orange"][3])
    return c


def make_veh_cab() -> Canvas:
    """gm-w04-veh-cab (4x3 = 64x48): Compact 2-wheeled black Victorian hansom cab."""
    c = Canvas(4, 3)
    draw_ground_shadow(c, 36.0, 43.0, 23.0, 3.4)

    ink = R["ink"]
    kr = R["kuro"]
    ch = R["cha"]
    rd = R["red"]
    gl = R["glass"]
    st = R["steel"]

    # Far-side tall wheel peeking behind cab (cx=33, cy=31, r=9)
    draw_spoked_wheel(c, 33, 31, 9, kr[2], kr[2], kr[3], is_back_depth=True)

    # Long curved hansom horse shafts extending left (x=4..25, y=26..33)
    c.line(4, 28, 16, 31, kr[3])
    c.line(16, 31, 25, 31, kr[2])
    c.line(4, 29, 16, 32, ink[0])
    c.line(16, 32, 25, 32, ink[0])
    c.line(7, 25, 24, 28, kr[2])  # far 3/4 shaft
    c.px(3, 28, ch[6])

    # Signature Rear High Cabbie's Perch Seat behind roof (x=47..58, y=7..26)!
    c.polygon([(47, 13), (56, 13), (58, 25), (47, 25)], ink[0])
    c.rect(48, 14, 56, 24, kr[1])
    c.hline(49, 55, 12, rd[3])  # high driver seat cushion
    c.hline(49, 55, 13, rd[1])
    c.vline(57, 16, 27, st[3])  # iron rear stay bar
    # Reins rail arching from high seat over roof
    c.line(49, 11, 36, 7, kr[3])

    # Compact Tall Glossy-Black Hansom Passenger Hood (x=23..49, y=8..33)
    # 1) Visible 3/4 curved roof top plane (y=8..13)
    c.polygon([(25, 8), (47, 8), (49, 13), (23, 13)], ink[0])
    c.hline(26, 46, 9, kr[5])
    c.hline(25, 47, 10, kr[4])
    c.rect(24, 11, 48, 12, kr[2])
    c.hline(23, 49, 13, ch[5])  # brass roof drip rail

    # 2) Cabin side & curved front apron doors (x=22..49, y=14..33)
    c.polygon([(23, 14), (49, 14), (48, 31), (43, 33), (24, 33), (21, 24)], ink[0])
    for y in range(14, 33):
        x0 = 24 if y < 22 else 22
        x1 = 48 if y < 30 else 45
        for x in range(x0, x1 + 1):
            c.px(x, y, kr[3] if y == 23 else (kr[1] if y < 23 else kr[0]))

    # Curved folding wooden front apron dashboard (x=21..27, y=22..31)
    c.rect(22, 23, 27, 31, R["wood"][2])
    c.vline(22, 23, 31, R["wood"][4])
    c.hline(22, 27, 23, ch[6])  # brass apron rail

    # Side curved hansom window with crimson curtain & glass gleam (x=29..43, y=15..22)
    c.rect(29, 15, 43, 22, ink[0])
    c.rect(30, 16, 42, 21, gl[1])
    c.line(32, 20, 36, 16, gl[4])
    c.vline(41, 16, 21, rd[2])
    c.vline(42, 16, 21, rd[3])
    c.vline(30, 16, 21, rd[3])

    # Signature Large Tall 2-Wheeled Hansom Spoked Wheel (cx=39, cy=33, rad=10)
    draw_spoked_wheel(c, 39, 33, 10, ch[5], ch[5], ch[7])

    # Glowing warm amber side carriage lamp at front pillar (x=24, y=17) AFTER outlining!
    draw_brass_lamp(c, 24, 17)
    return c


def make_veh_trp() -> Canvas:
    """gm-w04-veh-trp (5x4 = 80x64): Grand wrought-iron manor driveway entrance pillars & gargoyle lamps."""
    c = Canvas(5, 4)
    draw_ground_shadow(c, 13.0, 59.0, 10.0, 2.8)
    draw_ground_shadow(c, 66.0, 59.0, 10.0, 2.8)
    draw_ground_shadow(c, 40.0, 58.0, 22.0, 2.2)

    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    rd = R["red"]
    org = R["orange"]
    ms = R["moss"]

    def draw_gate_pier(px0: int) -> None:
        """Monumental 3/4 ashlar stone driveway pillar (width 15px: px0..px0+14) + gargoyle & lantern."""
        # Stepped mossy plinth base (y=51..59)
        c.rect(px0 - 1, 52, px0 + 15, 59, ink[0])
        c.hline(px0, px0 + 14, 52, st[4])  # 3/4 plinth top bevel
        c.rect(px0, 53, px0 + 14, 58, st[2])
        c.vline(px0, 53, 58, st[3])
        c.vline(px0 + 14, 53, 58, st[1])
        c.px(px0 + 2, 57, ms[2])
        c.px(px0 + 3, 58, ms[3])

        # Ashlar stone shaft (y=22..51) with recessed gothic lancet panel
        c.rect(px0 + 1, 22, px0 + 13, 51, ink[0])
        for y in range(22, 52):
            for x in range(px0 + 2, px0 + 13):
                u = (x - (px0 + 2)) / 10.0
                joint = (y % 6 == 0)
                if joint:
                    col = st[1]
                elif u < 0.25:
                    col = st[4]
                elif u < 0.75:
                    col = st[3]
                else:
                    col = st[1]
                c.px(x, y, col)
        # Recessed gothic pointed arch niche on front face
        c.rect(px0 + 4, 27, px0 + 10, 47, ink[0])
        c.rect(px0 + 5, 28, px0 + 9, 46, st[1])
        c.vline(px0 + 9, 28, 46, st[3])
        c.hline(px0 + 6, px0 + 8, 26, ink[0])
        c.px(px0 + 7, 27, st[1])

        # 3/4 Stepped Limestone Cornice Cap (y=16..21) showing clear top plane!
        c.rect(px0 - 1, 16, px0 + 15, 21, ink[0])
        c.rect(px0, 17, px0 + 14, 18, st[5])  # moonlit 3/4 top cap surface
        c.hline(px0, px0 + 14, 19, st[4])
        c.hline(px0, px0 + 14, 20, st[2])

        # Perched stone gargoyle crouching below lantern (y=11..16)
        gx = px0 + 7
        c.rect(gx - 3, 12, gx + 3, 16, ink[0])
        c.rect(gx - 2, 13, gx + 2, 15, st[3])
        # Gargoyle bat wings jutting left & right
        c.line(gx - 2, 13, gx - 5, 10, ink[0])
        c.line(gx - 2, 14, gx - 4, 11, st[4])
        c.line(gx + 2, 13, gx + 5, 10, ink[0])
        c.line(gx + 2, 14, gx + 4, 11, st[2])
        c.px(gx - 1, 13, rd[3])  # eerie ruby gargoyle eyes
        c.px(gx + 1, 13, rd[3])

        # Crown Wrought-Iron Pier Lantern (y=3..11) with warm amber glow AFTER outline
        c.px(gx, 2, kr[5])
        c.hline(gx - 2, gx + 2, 3, kr[2])
        c.rect(gx - 3, 4, gx + 3, 10, kr[0])
        c.hline(gx - 2, gx + 2, 11, kr[1])
        # Warm flickering gas glow core
        c.rect(gx - 2, 5, gx + 2, 9, org[3])
        c.rect(gx - 1, 6, gx + 1, 8, org[4])
        c.px(gx, 7, org[5])
        c.vline(gx, 4, 10, kr[1])  # central mullion bar

    # Left & Right Grand Stone Pillars
    draw_gate_pier(5)
    draw_gate_pier(60)

    # Double Wrought-Iron Manor Driveway Gates between piers (x=20..59, y=10..56)
    # Horizontal top/mid/bottom iron rails
    for ry in (26, 44, 54):
        c.hline(20, 59, ry, kr[2])
        c.hline(20, 59, ry + 1, ink[0])

    # Soaring Ogee Gothic Arch Overthrow spanning x=20..59, rising to y=11 at center x=39..40
    for x in range(20, 60):
        u = abs(x - 39.5) / 19.5  # 0 at center, 1 at piers
        arch_y = int(round(12.0 + 14.0 * (u ** 1.55)))
        c.px(x, arch_y, kr[4] if x < 40 else kr[2])
        c.px(x, arch_y + 1, ink[0])
        # Lower secondary arch rib
        arch2_y = int(round(17.0 + 9.0 * (u ** 1.4)))
        if arch2_y > arch_y + 1:
            c.px(x, arch2_y, kr[2])

    # Vertical wrought-iron spear pickets + gilded fleur-de-lis spear tips!
    for vx in range(22, 59, 3):
        u = abs(vx - 39.5) / 19.5
        top_y = int(round(12.0 + 14.0 * (u ** 1.55)))
        c.vline(vx, top_y, 55, kr[2] if vx < 40 else kr[1])
        c.vline(vx + 1, top_y + 1, 55, ink[0])
        # Gilded spearhead finial above arch!
        c.px(vx, top_y - 1, ch[5])
        c.px(vx, top_y - 2, ch[7])

    # Central double-leaf meeting stile & Heraldic Manor Shield Crest (x=36..43, y=16..26)
    c.vline(39, 10, 56, kr[3])
    c.vline(40, 10, 56, ink[0])
    c.px(39, 8, ch[7])  # central spire finial
    c.px(39, 9, ch[5])
    # Ornate gilded & crimson gothic crest medallion
    c.polygon([(36, 17), (43, 17), (43, 22), (39.5, 26), (36, 22)], ink[0])
    c.polygon([(37, 18), (42, 18), (42, 22), (39.5, 25), (37, 22)], ch[5])
    c.rect(38, 19, 41, 22, rd[2])
    c.px(38, 19, rd[4])
    c.px(39, 20, ch[7])
    c.px(40, 21, ch[6])
    return c


def make_veh_lmp() -> Canvas:
    """gm-w04-veh-lmp (2x4 = 32x64): Twin-globe black wrought-iron Victorian street gaslight."""
    c = Canvas(2, 4)
    draw_ground_shadow(c, 16.0, 59.0, 9.5, 3.0)
    # Warm amber gaslight reflection pool on ground!
    for gx, gy, gcol in [(9, 59, R["orange"][2]), (10, 59, R["orange"][3]), (21, 59, R["orange"][2]), (22, 59, R["orange"][3])]:
        c.px(gx, gy, gcol)

    ink = R["ink"]
    kr = R["kuro"]
    ch = R["cha"]
    org = R["orange"]

    # 3/4 Molded Octagonal Cast-Iron Plinth Base (x=11..20, y=49..59)
    c.rect(10, 56, 21, 59, ink[0])
    c.hline(11, 20, 56, kr[4])  # 3/4 base top lip
    c.rect(11, 57, 20, 58, kr[2])
    c.rect(12, 50, 19, 55, ink[0])
    for y in range(50, 56):
        c.px(13, y, kr[4])
        c.px(14, y, kr[3])
        c.px(15, y, kr[2])
        c.px(16, y, kr[2])
        c.px(17, y, kr[1])
        c.px(18, y, kr[0])
    c.hline(11, 20, 49, kr[4])

    # Slender Fluted Cast-Iron Column (x=14..17, y=14..48) + Lamplighter Ladder Rest Bar
    for y in range(14, 49):
        c.px(14, y, ink[0])
        c.px(15, y, kr[4] if y % 6 != 0 else ch[5])
        c.px(16, y, kr[2] if y % 6 != 0 else ch[4])
        c.px(17, y, ink[0])
    # Horizontal lamplighter ladder cross-arm at y=28
    c.hline(10, 21, 28, kr[3])
    c.hline(10, 21, 29, ink[0])
    c.px(10, 28, ch[6])
    c.px(21, 28, ch[5])

    # Central Spire Finial at top (x=15..16, y=6..13)
    c.vline(15, 8, 13, kr[4])
    c.vline(16, 8, 13, ink[0])
    c.px(15, 6, ch[7])
    c.px(15, 7, ch[5])

    # S-Scrolled Wrought-Iron Twin Bracket Arms branching to x=6 and x=25
    c.line(14, 21, 7, 19, kr[3])
    c.line(14, 22, 7, 20, ink[0])
    c.line(14, 25, 9, 21, kr[2])  # lower scroll brace
    c.px(10, 24, kr[3])

    c.line(17, 21, 24, 19, kr[2])
    c.line(17, 22, 24, 20, ink[0])
    c.line(17, 25, 22, 21, kr[1])
    c.px(21, 24, kr[2])

    # Twin Hexagonal Glass Gas-Globes (left cx=6, right cx=25, y=10..20)
    for lx in (6, 25):
        c.px(lx, 9, ch[6])  # brass crown finial
        c.hline(lx - 2, lx + 2, 10, kr[3])
        c.hline(lx - 3, lx + 3, 11, kr[1])
        c.rect(lx - 3, 12, lx + 3, 17, ink[0])
        c.hline(lx - 2, lx + 2, 18, kr[2])
        c.px(lx, 19, kr[1])
        # Warm glowing gas mantle & amber glass drawn AFTER iron frame!
        c.rect(lx - 2, 12, lx + 2, 17, org[3])
        c.rect(lx - 1, 13, lx + 1, 16, org[4])
        c.px(lx, 14, org[5])
        c.px(lx, 15, org[5])
        # Crisp center vertical iron rib
        c.vline(lx - 3, 12, 17, kr[2])
        c.vline(lx + 3, 12, 17, ink[0])
    return c


def make_veh_hit() -> Canvas:
    """gm-w04-veh-hit (1x2 = 16x32): Black cast-iron horse-head hitching post with tether ring."""
    c = Canvas(1, 2)
    draw_ground_shadow(c, 8.0, 28.5, 5.5, 2.0)

    ink = R["ink"]
    kr = R["kuro"]
    ch = R["cha"]

    # Stepped 3/4 Octagonal Cast-Iron Base (x=4..11, y=24..29)
    c.rect(4, 26, 11, 29, ink[0])
    c.hline(5, 10, 26, kr[4])
    c.rect(5, 27, 10, 28, kr[2])
    c.hline(5, 10, 24, kr[3])
    c.hline(5, 10, 25, kr[1])

    # Fluted Black Cast-Iron Column (x=6..9, y=13..23)
    for y in range(13, 24):
        c.px(6, y, ink[0])
        c.px(7, y, kr[4] if y != 15 else ch[5])
        c.px(8, y, kr[2] if y != 15 else ch[4])
        c.px(9, y, ink[0])

    # Sculpted Cast-Iron Horse-Head Finial (y=4..12, facing left!)
    # Pricked ears at (8,4) and (9,4)
    c.px(8, 4, kr[4])
    c.px(9, 4, ink[0])
    # Arched crest & mane (x=6..10, y=5..12)
    c.polygon([(6, 6), (10, 5), (11, 9), (9, 12), (6, 12), (4, 9)], ink[0])
    # Snout jutting left to x=3..5, y=8..10
    c.rect(3, 8, 6, 10, ink[0])
    c.px(4, 8, kr[4])
    c.px(5, 8, kr[4])
    c.px(4, 9, kr[2])
    # Sculpted cheek, forehead & neck highlights
    c.px(7, 5, kr[5])
    c.px(7, 6, kr[4])
    c.px(8, 6, kr[3])
    c.px(7, 7, kr[2])  # dark horse eye socket at (6,7)
    c.px(6, 7, ink[0])
    c.px(8, 7, kr[3])
    c.vline(8, 8, 12, kr[3])
    c.vline(9, 7, 12, kr[2])
    c.vline(7, 9, 12, kr[2])

    # Hanging Brass/Iron Tether Ring dangling from bit at x=3..5, y=10..14 (drawn AFTER outline)
    for rx, ry, rcol in [
        (4, 11, ch[6]), (3, 12, ch[6]), (5, 12, ch[4]),
        (3, 13, ch[5]), (5, 13, ch[4]), (4, 14, ch[5]),
    ]:
        c.px(rx, ry, rcol)
    return c


def make_veh_trh() -> Canvas:
    """gm-w04-veh-trh (3x2 = 48x32): Moss-edged granite horse trough beside golden hay bale & wooden bucket."""
    c = Canvas(3, 2)
    draw_ground_shadow(c, 24.0, 27.0, 20.5, 3.6)

    ink = R["ink"]
    st = R["stone"]
    gl = R["glass"]
    ms = R["moss"]
    ch = R["cha"]
    wd = R["wood"]
    stl = R["steel"]

    # 1) Golden Bound Hay Bale on right-back (x=29..43, y=9..24)
    c.polygon([(30, 9), (41, 9), (44, 13), (44, 23), (31, 24), (29, 20)], ink[0])
    # 3/4 Top plane of hay bale (y=10..13)
    for y in range(10, 14):
        for x in range(31, 43):
            wisp = ((x * 17 + y * 11) % 5)
            c.px(x, y, ch[7] if wisp == 0 else (ch[6] if wisp < 3 else ch[5]))
    # Front/side textured straw elevation (y=14..23)
    for y in range(14, 24):
        for x in range(30, 44):
            if x == 30 or x == 43 or y == 23:
                continue
            wisp = ((x * 23 + y * 7) % 6)
            c.px(x, y, ch[6] if (wisp == 0 and x < 39) else (ch[5] if x < 39 else ch[4]))
    # Dark binding twine ropes around hay bale
    c.vline(34, 10, 23, wd[2])
    c.vline(40, 10, 23, wd[2])
    # Loose straw wisps sticking out
    for sx, sy in [(29, 11), (44, 11), (45, 22), (43, 25)]:
        c.px(sx, sy, ch[6])

    # 2) True 3/4 Carved Mossy Granite Water Trough (x=4..31, y=12..26)
    c.polygon([(6, 12), (29, 12), (31, 16), (31, 26), (4, 26), (4, 16)], ink[0])
    # Thick 3/4 stone rim walls framing water basin (y=13..17)
    c.rect(6, 13, 29, 17, st[4])
    c.hline(5, 30, 16, st[5])  # front rim top highlight
    c.hline(5, 30, 17, ink[0])
    # Moonlight-tinted shimmering water inside trough basin (x=7..28, y=14..16)
    c.rect(7, 14, 28, 16, gl[2])
    c.hline(8, 26, 14, gl[1])  # inner back-wall shadow on water
    c.hline(9, 15, 15, gl[5])  # cool moonlight water ripple
    c.hline(20, 24, 15, gl[4])
    c.px(12, 15, gl[6])

    # Chiseled granite front elevation of trough (x=5..30, y=18..25)
    for y in range(18, 26):
        for x in range(5, 30):
            block_seam = (x in (13, 22)) or (y == 22)
            if block_seam:
                col = st[1]
            elif y < 22:
                col = st[3] if x < 24 else st[2]
            else:
                col = st[2] if x < 20 else st[1]
            c.px(x, y, col)
    # Recessed gothic panel & moss clumps along granite trough corners
    for mx, my in [(5, 18), (6, 18), (6, 19), (5, 24), (6, 25), (7, 25), (28, 17), (29, 18), (23, 25), (24, 25)]:
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[2])

    # 3) Iron-Hooped Wooden Stable Bucket in foreground right (x=28..36, y=18..28)
    c.polygon([(28, 19), (36, 19), (35, 28), (29, 28)], ink[0])
    for y in range(20, 28):
        for x in range(29, 36):
            if (y > 25 and (x == 29 or x == 35)):
                continue
            if y in (22, 26):
                c.px(x, y, stl[4] if x < 33 else stl[2])  # iron hoops
            else:
                c.px(x, y, wd[4] if x <= 31 else (wd[3] if x <= 33 else wd[1]))
    # Bucket 3/4 oval water top + iron bail handle
    c.hline(29, 35, 18, wd[4])
    c.hline(29, 35, 19, gl[4])
    c.px(30, 19, gl[5])
    c.line(28, 20, 31, 16, stl[4])
    c.line(36, 20, 33, 16, stl[3])
    c.hline(31, 33, 16, stl[5])
    return c


def make_veh_whl() -> Canvas:
    """gm-w04-veh-whl (2x2 = 32x32): Tall iron-rimmed spoked carriage wheel leaning against wooden axle jack."""
    c = Canvas(2, 2)
    draw_ground_shadow(c, 16.0, 27.5, 12.5, 3.0)

    ink = R["ink"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    rd = R["red"]
    ch = R["cha"]
    stl = R["steel"]

    # 1) Sturdy Wooden Wheelwright Axle Jack & Timber Chock behind/left (x=5..26, y=9..27)
    # Heavy horizontal base beam
    c.rect(5, 24, 26, 27, ink[0])
    c.hline(6, 25, 24, wd[4])
    c.rect(6, 25, 25, 26, wd[2])
    # A-frame vertical jack post & notched iron ratchet bar at x=9..13, y=8..24
    c.rect(9, 9, 13, 24, ink[0])
    c.vline(10, 10, 23, wd[4])
    c.vline(11, 10, 23, wd[2])
    c.vline(12, 10, 23, dw[1])
    # Iron ratchet teeth & crank lever sticking out left!
    c.vline(11, 6, 10, stl[4])
    c.hline(9, 12, 6, stl[5])
    c.line(9, 15, 4, 12, stl[4])
    c.line(9, 16, 4, 13, ink[0])
    c.px(4, 12, wd[4])  # wooden crank handle knob

    # 2) Large 3/4 Iron-Rimmed Victorian Spoked Wheel leaning in front (cx=18, cy=17, rx=9.5, ry=10.2)
    cx, cy = 18, 17
    rx, ry = 9.2, 10.0
    # 10 crisp radial wooden spokes first
    for i in range(10):
        ang = math.radians(i * 36 + 12)
        sx = int(round(cx + (rx - 1.4) * math.cos(ang)))
        sy = int(round(cy + (ry - 1.4) * math.sin(ang)))
        c.line(cx, cy, sx, sy, ch[5] if math.cos(ang) + math.sin(ang) < 0.2 else wd[3])
        c.px(sx, sy, ink[0])

    # Outer forged iron tire + crimson-lacquered wooden felloe rim
    for y in range(5, 29):
        for x in range(7, 29):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if 0.91 <= d <= 1.05:
                # Forged steel/iron outer tire
                c.px(x, y, stl[4] if (x - cx + y - cy < -3) else (kr[2] if (x - cx < 2) else ink[0]))
            elif 0.78 <= d < 0.91:
                # Crimson-and-ebony painted Victorian felloe ring
                c.px(x, y, rd[3] if (x - cx + y - cy < -2) else (rd[1] if (x - cx < 4) else ink[0]))

    # Heavy protruding 3/4 brass & iron axle hub at center
    c.rect(cx - 2, cy - 2, cx + 2, cy + 2, ink[0])
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, ch[5])
    c.px(cx - 1, cy - 1, ch[7])
    c.px(cx, cy, ink[0])  # axle bore hole

    # Small iron wrench resting on timber base at right (x=23..27, y=26..28)
    c.line(23, 28, 27, 26, stl[5])
    c.px(27, 25, stl[4])
    return c


def make_veh_box() -> Canvas:
    """gm-w04-veh-box (1x3 = 16x48): Crimson-and-black fluted Victorian pillar postbox with crown finial."""
    c = Canvas(1, 3)
    draw_ground_shadow(c, 8.0, 44.0, 6.2, 2.2)

    ink = R["ink"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    kn = R["kinari"]

    # Black Cast-Iron Octagonal Plinth Base (x=3..12, y=38..44)
    c.rect(3, 38, 12, 44, ink[0])
    c.hline(4, 11, 38, kr[4])  # 3/4 base collar highlight
    for y in range(39, 44):
        c.px(4, y, kr[3])
        c.px(5, y, kr[2])
        c.hline(6, 9, y, kr[1])
        c.px(10, y, kr[0])
        c.px(11, y, ink[0])

    # Fluted Crimson Cylindrical Postbox Body (x=3..12, y=15..37)
    c.rect(3, 15, 12, 37, ink[0])
    for y in range(15, 38):
        # Horizontal raised collar moldings at y=16, y=24, y=37
        is_molding = y in (16, 24, 37)
        for x in range(4, 12):
            u = (x - 4) / 7.0
            flute = (y > 24) and (x % 2 == 1)
            if is_molding:
                col = rd[4] if u < 0.35 else (rd[2] if u < 0.75 else mp[0])
            elif u < 0.22:
                col = rd[3]
            elif u < 0.50:
                col = rd[4] if not flute else rd[3]
            elif u < 0.78:
                col = rd[2] if not flute else mp[1]
            else:
                col = mp[0]
            c.px(x, y, col)

    # Black-hooded Mail Aperture Slot (x=5..10, y=18..20) + Cream Collection Notice Card (y=21..23)
    c.hline(5, 10, 18, kr[3])
    c.hline(5, 10, 19, ink[0])  # dark mail slot opening
    c.rect(6, 21, 9, 22, kn[4])  # pale collection plate
    c.px(8, 22, kr[2])

    # Gilded Royal "VR" Cypher & Crown Emblem on front cylinder (x=6..9, y=27..31)
    c.px(7, 27, ch[7])
    c.px(8, 27, ch[6])
    c.px(6, 29, ch[6])
    c.px(7, 30, ch[7])
    c.px(9, 29, ch[5])
    c.px(8, 30, ch[6])
    # Tiny brass keyhole at x=10, y=29
    c.px(10, 29, ch[6])

    # Overhanging 3/4 Domed Cap & Crown Acorn Finial (x=2..13, y=6..15)
    c.rect(2, 13, 13, 15, ink[0])
    c.hline(3, 12, 13, rd[4])
    c.hline(3, 12, 14, rd[2])
    c.polygon([(3, 13), (5, 10), (10, 10), (12, 13)], ink[0])
    c.hline(5, 10, 11, rd[4])
    c.hline(4, 11, 12, rd[3])
    c.px(5, 11, rd[5])  # glossy dome moonlight highlight
    c.px(10, 12, mp[1])
    # Gilded/crimson crown finial on apex (y=6..9)
    c.rect(7, 7, 8, 9, ink[0])
    c.px(7, 7, ch[7])
    c.px(8, 8, ch[5])
    c.px(7, 9, rd[3])
    return c


def make_veh_sgn() -> Canvas:
    """gm-w04-veh-sgn (2x3 = 32x48): Filigree black wrought-iron village street signpost."""
    c = Canvas(2, 3)
    draw_ground_shadow(c, 16.0, 44.0, 9.0, 2.6)

    ink = R["ink"]
    kr = R["kuro"]
    st = R["stone"]
    ch = R["cha"]
    wd = R["wood"]
    mp = R["maple"]
    kn = R["kinari"]
    org = R["orange"]

    # Weathered 3/4 Stone & Cast-Iron Pedestal Base (x=11..20, y=38..44)
    c.rect(11, 41, 20, 44, ink[0])
    c.hline(12, 19, 41, st[4])
    c.rect(12, 42, 19, 43, st[2])
    c.px(12, 43, R["moss"][3])
    c.rect(13, 36, 18, 40, ink[0])
    c.vline(14, 37, 40, kr[4])
    c.vline(15, 37, 40, kr[2])
    c.vline(16, 37, 40, kr[1])
    c.hline(13, 18, 36, kr[4])

    # Tall Wrought-Iron Signpost Shaft (x=15..16, y=5..36) + Gothic Spearhead Finial
    c.vline(15, 6, 36, kr[4])
    c.vline(16, 6, 36, ink[0])
    c.px(15, 3, ch[7])
    c.hline(14, 16, 4, ch[6])
    c.px(15, 5, ch[5])
    # Decorative iron collar rings
    for ry in (15, 22, 29):
        c.hline(14, 17, ry, ch[5])

    # Blade 1 (Top, pointing LEFT toward Manor: x=3..14, y=9..13)
    c.polygon([(3, 11), (6, 9), (14, 9), (14, 13), (6, 13)], ink[0])
    c.hline(6, 13, 10, mp[3])  # burgundy painted wooden board
    c.hline(5, 13, 11, mp[2])
    c.hline(6, 13, 12, mp[1])
    c.px(4, 11, ch[6])  # brass arrow tip
    # Crisp pale rune/letter ticks ("MANOR")
    for lx in (7, 9, 11, 12):
        c.px(lx, 11, kn[4])
    # Filigree S-scroll iron bracket under Blade 1
    c.px(13, 14, kr[3])
    c.px(12, 14, kr[4])
    c.px(14, 15, kr[2])

    # Blade 2 (Middle, pointing RIGHT toward Abbey: x=17..29, y=15..19)
    c.polygon([(17, 15), (26, 15), (29, 17), (26, 19), (17, 19)], ink[0])
    c.hline(17, 26, 16, kr[3])  # dark iron-slate board with gold trim
    c.hline(17, 27, 17, kr[2])
    c.hline(17, 26, 18, kr[1])
    c.px(28, 17, ch[6])
    for lx in (19, 21, 23, 25):
        c.px(lx, 17, ch[7])
    # Scroll iron bracket under Blade 2
    c.px(18, 20, kr[3])
    c.px(19, 20, kr[2])
    c.px(17, 21, kr[2])

    # Blade 3 (Lower, angled 3/4 front-left toward Crypt: x=5..14, y=22..26)
    c.polygon([(5, 24), (8, 22), (14, 22), (14, 26), (8, 26)], ink[0])
    c.hline(8, 13, 23, wd[4])
    c.hline(7, 13, 24, wd[3])
    c.hline(8, 13, 25, wd[2])
    for lx in (9, 11, 12):
        c.px(lx, 24, kn[3])

    # Tiny hanging wrought-iron wayside mini-lantern under right scroll (x=22..24, y=20..26)
    c.px(23, 20, kr[3])
    c.hline(22, 24, 21, kr[2])
    c.rect(22, 22, 24, 25, ink[0])
    c.px(23, 26, kr[1])
    # Warm amber lantern glow AFTER outline!
    c.px(23, 23, org[5])
    c.px(23, 24, org[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w04-veh-crg", 5, 3, "Class A", make_veh_crg),
    ("gm-w04-veh-hrs", 5, 3, "Class A", make_veh_hrs),
    ("gm-w04-veh-cab", 4, 3, "Class A", make_veh_cab),
    ("gm-w04-veh-trp", 5, 4, "Class A", make_veh_trp),
    ("gm-w04-veh-lmp", 2, 4, "Class A", make_veh_lmp),
    ("gm-w04-veh-hit", 1, 2, "Class A", make_veh_hit),
    ("gm-w04-veh-trh", 3, 2, "Class B", make_veh_trh),
    ("gm-w04-veh-whl", 2, 2, "Class B", make_veh_whl),
    ("gm-w04-veh-box", 1, 3, "Class A", make_veh_box),
    ("gm-w04-veh-sgn", 2, 3, "Class A", make_veh_sgn),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM04 Cursed Forest & Carriage - Batch gm04_b03 Victorian Coach, Hearse, Hansom Cab, Manor Gate & Gaslight (4x QA)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 31, 44, 255),
            outline=(58, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 56, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(38, 44, 58, 255),
            outline=(90, 100, 124, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(236, 240, 248, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 168, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
