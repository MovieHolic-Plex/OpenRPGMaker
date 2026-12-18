#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b01.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b01
Title: 유목민 캐러밴·사막 야영지 (10)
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, col)

    def outline_opaque(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w03-nom-tnt — 64x48px (4x3, Class A)
# 누더기 유목민 사막 텐트 — Patchwork canvas-and-tarp nomad shelter propped by scrap poles.
# ---------------------------------------------------------------------------
def make_nom_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    yel = R["yellow"]
    crm = R["cream"]
    cha = R["cha"]
    rft = R["rooftile"]
    til = R["tile"]
    wod = R["wood"]
    stl = R["steel"]
    strw = R["straw"]
    stn = R["stone"]

    # Ground shadow & guy-rope anchor stones on left and right
    c.rect(7, 41, 56, 44, ink[1])
    c.rect(3, 39, 5, 41, stn[3])
    c.rect(58, 39, 60, 41, stn[2])

    # Guy-ropes taut from eaves to stone pegs
    c.line(10, 25, 4, 39, strw[3])
    c.line(53, 25, 59, 39, strw[2])

    # Sloping 3/4 Upper Roof Plane of Nomad Tent (x=9..54, y=8..26)
    c.poly([(16, 9), (47, 9), (55, 25), (8, 25)], yel[4])
    # Top-left lit ridge & left roof slope
    c.poly([(16, 9), (31, 8), (24, 25), (8, 25)], yel[5])
    c.hline(16, 47, 9, crm[5])

    # Sewn Patchwork Panels on 3/4 Roof: salvaged blue tarp square + woven crimson rug patch!
    c.poly([(34, 11), (45, 11), (49, 21), (36, 21)], til[4])
    c.hline(34, 45, 11, til[5])
    # Cross-stitch marks along blue tarp seam
    for sx in range(35, 48, 3):
        c.px(sx, 21, wod[1])
    c.poly([(14, 13), (23, 13), (21, 21), (11, 21)], rft[4])
    c.hline(14, 23, 13, rft[5])
    for sy in (15, 17, 19):
        c.px(22, sy, wod[1])

    # Lower Front Tent Curtains & Open Shaded Entrance Flap (x=9..54, y=25..42)
    c.poly([(8, 25), (22, 25), (20, 42), (9, 41)], yel[3])
    c.poly([(41, 25), (55, 25), (54, 41), (43, 42)], cha[5])
    # Scalloped desert cloth trim along eaves line y=25..26
    for x in range(8, 56):
        c.px(x, 25, rft[3] if (x // 3) % 2 == 0 else cha[6])
        if x % 2 == 0:
            c.px(x, 26, rft[2])

    # Dark Tent Interior Opening (x=20..43, y=26..42) with patterned nomad floor rug & brass kettle
    c.poly([(22, 26), (41, 26), (43, 42), (20, 42)], wod[0])
    # Woven desert carpet protruding onto threshold (y=36..43)
    c.poly([(22, 36), (41, 36), (43, 43), (20, 43)], rft[3])
    c.hline(23, 40, 38, cha[6])
    c.hline(22, 41, 40, yel[4])
    c.hline(21, 42, 42, rft[4])
    # Tiny brass kettle gleaming inside tent shade
    c.rect(28, 33, 31, 36, cha[6])
    c.px(29, 32, cha[7])

    # Scrap-pipe & timber ridge poles poking above tent peaks (x=16, 31, 47) + front entrance pole
    for px_p, py_p in ((16, 5), (31, 4), (47, 5)):
        c.rect(px_p, py_p, px_p + 1, py_p + 4, stl[4])
        c.px(px_p, py_p, cha[5])
    c.vline(21, 24, 43, wod[3])
    c.vline(42, 24, 43, stl[3])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-nom-sld — 48x32px (3x2, Class B)
# 사막 화물 썰매·수레 — Heavy wooden cargo cart strapped with water jugs and rolled carpets.
# ---------------------------------------------------------------------------
def make_nom_sld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    gls = R["glass"]
    rft = R["rooftile"]
    yel = R["yellow"]
    tel = R["teal"]
    strw = R["straw"]
    stl = R["steel"]

    # Ground shadow
    c.rect(7, 27, 43, 29, ink[1])

    # Pull-shaft tongue & curved desert front skid runner on left (x=2..11, y=20..26)
    c.line(2, 20, 10, 22, wod[4])
    c.line(2, 21, 10, 23, wod[2])
    c.px(2, 19, stl[4])  # hitch ring

    # Heavy Timber Cart Deck (3/4 top rim y=17..20 + side rail y=21..24, x=9..43)
    c.rect(9, 17, 43, 21, ced[4])
    c.hline(9, 43, 17, ced[5])
    c.rect(9, 21, 43, 24, wod[3])
    c.hline(9, 43, 24, wod[1])

    # Packed Caravan Cargo piled on 3/4 deck (y=6..19):
    # 1) Wooden supply crate on rear-left (x=11..20, y=9..18)
    c.rect(11, 9, 20, 13, cha[6])
    c.hline(11, 20, 9, cha[7])
    c.rect(11, 13, 20, 18, cha[4])
    # 2) Two blue-teal salvaged water jugs in center (x=21..31, y=8..19)
    for jx in (21, 27):
        c.rect(jx, 9, jx + 4, 18, gls[3])
        c.vline(jx, 10, 17, gls[5])
        c.rect(jx + 1, 7, jx + 3, 9, R["red"][4])  # red screw cap
    # 3) Rolled patterned nomad carpets stacked on right (x=32..42, y=8..19)
    c.rect(32, 12, 42, 18, rft[3])
    c.hline(32, 42, 12, rft[5])
    c.vline(35, 12, 18, yel[4])
    c.vline(39, 12, 18, tel[4])
    c.ellipse(42, 15, 1.5, 3.0, cha[6])  # spiral rolled end
    # Upper smaller rolled rug on top
    c.rect(31, 7, 40, 12, tel[3])
    c.hline(31, 40, 7, tel[4])
    c.vline(35, 7, 12, cha[6])
    c.ellipse(40, 9.5, 1.4, 2.4, yel[4])

    # Criss-crossing hemp lashing ropes strapping all cargo down to deck hooks!
    c.line(13, 19, 24, 8, strw[4])
    c.line(24, 8, 37, 19, strw[4])
    c.line(18, 19, 34, 8, strw[3])

    # Twin Iron-Banded Solid Wooden Desert Wheels in foreground (cx=16, cy=25 and cx=35, cy=25)
    for wx in (16, 35):
        c.ellipse(wx, 25, 3.8, 3.8, stl[2])
        c.ellipse(wx, 25, 2.8, 2.8, wod[3])
        c.px(wx - 1, 24, ced[4])
        c.px(wx, 25, stl[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-nom-awn — 64x48px (4x3, Class A)
# 천막 그늘막 차양 — Sun-bleached canvas shade canopy stretched over four steel stakes.
# ---------------------------------------------------------------------------
def make_nom_awn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    crm = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]
    rft = R["rooftile"]
    stl = R["steel"]
    strw = R["straw"]

    # Shaded cool zone & small woven nomad resting mat underneath open canopy (x=14..49, y=33..43)
    c.poly([(16, 33), (48, 33), (53, 42), (10, 42)], ink[1])
    c.poly([(20, 35), (43, 35), (46, 41), (17, 41)], rft[3])
    c.hline(21, 42, 36, cha[6])
    c.hline(19, 44, 39, yel[4])
    # Small round leather bolster cushion on mat
    c.ellipse(26, 37, 3.5, 1.8, cha[5])
    c.px(25, 36, cha[7])

    # Rear-left & Rear-right salvaged steel stakes (drawn behind canopy/front, x=13 & x=50, y=7..35)
    for rx in (13, 50):
        c.vline(rx, 7, 34, stl[2])
        c.vline(rx + 1, 7, 34, cha[3])

    # Wide Sun-Bleached Canvas Canopy stretched in 3/4 view with catenary sag (x=7..56, y=6..21)
    canopy_pts = [(13, 7), (50, 7), (56, 18), (7, 18)]
    c.poly(canopy_pts, yel[4])
    # Sunlit top-left canvas sheen & woven ochre caravan bands
    c.poly([(13, 7), (34, 7), (30, 18), (7, 18)], yel[5])
    c.hline(13, 50, 7, crm[6])
    # Two horizontal desert-ochre & faded-red woven stripes across top plane
    c.poly([(11, 10), (52, 10), (53, 12), (10, 12)], cha[5])
    c.poly([(9, 15), (54, 15), (55, 16), (8, 16)], rft[4])
    # Stitched canvas repair patch on right half
    c.rect(37, 9, 44, 14, crm[3])
    c.frame(37, 9, 44, 14, cha[3])

    # Hanging front valance flap with tattered desert fringe (y=18..22)
    for x in range(7, 57):
        sag = 1 if (18 <= x <= 45) else 0
        c.px(x, 18 + sag, yel[3])
        c.px(x, 19 + sag, cha[4] if (x // 3) % 2 == 0 else yel[2])
        if x % 2 == 0:
            c.px(x, 20 + sag, strw[3])

    # Front-left & Front-right taller steel pipe stakes + taut guy-lines (x=7 & x=55, y=16..44)
    for fx, peg_x in ((7, 3), (55, 60)):
        c.vline(fx, 16, 44, stl[4])
        c.vline(fx + 1, 16, 44, cha[3])
        c.px(fx, 16, cha[6])
        c.line(fx, 18, peg_x, 41, strw[3])
        c.rect(peg_x - 1, 41, peg_x + 1, 42, cha[4])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-nom-pot — 32x32px (2x2, Class C)
# 삼각대 야영 솥 화덕 — Iron tripod suspending a blackened cooking pot over glowing coals.
# ---------------------------------------------------------------------------
def make_nom_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    cha = R["cha"]

    # Ring of scorched hearth stones & glowing red-amber coals at base (x=6..25, y=22..29)
    c.ellipse(15.5, 25.5, 9.5, 3.5, stn[1])
    c.ellipse(15.5, 25.0, 6.8, 2.2, red[2])
    c.ellipse(15.5, 25.0, 4.8, 1.5, red[4])
    c.hline(13, 18, 25, aka[7])
    c.px(15, 24, yel[5])
    for sx, sy in ((7, 25), (10, 27), (15, 28), (20, 27), (23, 25), (9, 23), (21, 23)):
        c.rect(sx, sy, sx + 2, sy + 1, stn[3])
        c.px(sx, sy, stn[4])

    # Rear third iron tripod leg (center-back, y=5..24)
    c.vline(16, 5, 23, kur[2])

    # Suspended Round-Bellied Blackened Cast-Iron Cooking Pot (x=10..21, y=13..22)
    c.ellipse(15.5, 18.0, 5.5, 4.2, kur[2])
    c.ellipse(14.5, 17.5, 3.8, 3.0, kur[3])
    # Warm orange firelight reflection along pot belly bottom!
    c.hline(13, 18, 21, aka[4])
    # 3/4 Open Pot Rim & Simmering Golden-Amber Nomad Stew inside (y=13..15)
    c.ellipse(15.5, 14.0, 4.8, 1.8, kur[4])
    c.ellipse(15.5, 14.0, 3.6, 1.1, cha[6])
    c.px(14, 14, yel[5])

    # Iron pot bail handle & vertical suspension chain from tripod apex (y=5..13)
    c.vline(15, 6, 12, stl[4])
    c.line(11, 14, 15, 10, kur[4])
    c.line(20, 14, 16, 10, kur[3])

    # Front Left & Right Crossed Iron Tripod Legs (apex at x=15..16, y=3..6)
    c.line(16, 3, 5, 28, kur[4])
    c.line(17, 4, 6, 28, kur[2])
    c.line(15, 3, 26, 28, kur[3])
    c.line(14, 4, 25, 28, kur[1])
    c.rect(14, 5, 17, 6, cha[5])  # lashed brass/iron collar ring

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-nom-wtr — 32x48px (2x3, Class A)
# 가죽 물주머니 거치대 — Wooden tripod rack hanging leather water skins and tin canteens.
# ---------------------------------------------------------------------------
def make_nom_wtr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    til = R["tile"]
    stl = R["steel"]
    soil = R["soil"]

    # Ground shadow & small dark damp water-drip patch on desert dirt
    c.rect(5, 42, 26, 44, ink[1])
    c.ellipse(14, 42, 3.2, 1.3, soil[0])

    # Rear timber tripod brace pole (x=17, y=8..41)
    c.vline(17, 8, 41, wod[2])

    # Left & Right Lashed Desert Timber A-Frame Poles + Crossbars (y=5..44)
    c.line(11, 5, 5, 43, ced[4])
    c.line(12, 5, 6, 43, wod[3])
    c.line(20, 5, 26, 43, ced[3])
    c.line(19, 5, 25, 43, wod[2])

    # Upper & middle horizontal hanging crossbars bound with rawhide thongs
    for by, x0, x1 in ((11, 8, 23), (26, 6, 25)):
        c.hline(x0, x1, by, ced[5])
        c.hline(x0, x1, by + 1, wod[3])
        c.rect(x0 + 1, by, x0 + 2, by + 2, cha[4])
        c.rect(x1 - 2, by, x1 - 1, by + 2, cha[4])

    # Hanging Item 1 (Upper-Left): Plump Stitched Goat-Leather Waterskin (x=10..15, y=13..24)
    c.vline(12, 12, 14, cha[3])  # strap
    c.rect(12, 14, 13, 15, ced[5])  # wooden cork plug
    c.ellipse(12.5, 19.5, 3.0, 4.2, cha[5])
    c.ellipse(11.8, 19.0, 1.8, 3.0, cha[6])
    for sy in (17, 19, 21):
        c.px(14, sy, cha[2])  # side leather seam stitches

    # Hanging Item 2 (Upper-Right): Round Salvaged Blue-Gray Tin Canteen (x=17..22, y=13..22)
    c.vline(19, 12, 14, org[3])
    c.rect(19, 14, 20, 15, stl[5])
    c.ellipse(19.5, 18.5, 2.8, 3.2, til[4])
    c.ellipse(19.0, 18.0, 1.6, 2.0, til[5])
    c.hline(17, 22, 19, org[4])  # canvas belly band

    # Hanging Item 3 (Lower-Center): Large Ochre Leather Caravan Water Bag + Tin Cup (y=28..39)
    c.vline(13, 27, 29, cha[3])
    c.ellipse(13.5, 34.0, 3.6, 4.5, org[3])
    c.ellipse(12.5, 33.5, 2.2, 3.2, org[4])
    c.px(13, 29, ced[5])
    # Hanging tin drinking mug on lower right
    c.vline(21, 27, 30, cha[4])
    c.rect(19, 30, 22, 34, stl[4])
    c.vline(19, 30, 34, stl[6])
    c.px(23, 32, stl[3])  # cup handle

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-nom-bat — 48x32px (3x2, Class B)
# 휴대용 태양광 축전지함 — Rugged metal camp battery box wired to a folded solar strip.
# ---------------------------------------------------------------------------
def make_nom_bat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    grn = R["green"]
    nvy = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    wht = R["white"]

    # Ground shadows under battery case & solar mat
    c.rect(4, 25, 22, 27, ink[1])
    c.poly([(24, 26), (44, 24), (45, 28), (25, 29)], ink[1])

    # --- LEFT: Rugged Olive-Steel Camp Battery Box in 3/4 view (x=4..21, y=8..25) ---
    # 3/4 Top Lid Plane (y=8..13) with steel carry handle & brass +/- terminals
    c.rect(4, 9, 21, 13, mid[4])
    c.hline(4, 21, 9, mid[5])
    # Folded top grip handle
    c.rect(10, 7, 15, 9, stl[4])
    c.hline(10, 15, 7, stl[6])
    # Red (+) and Dark (-) terminal posts on top-right of lid
    c.rect(17, 10, 18, 12, red[4])
    c.rect(19, 10, 20, 12, kur[2])

    # Front Vertical Face of Battery Box (y=14..25)
    c.rect(4, 14, 21, 25, mid[2])
    c.hline(4, 21, 14, mid[3])
    c.rect(5, 22, 9, 24, cha[3])  # desert rust scuff
    # Analog charge dial & bright green status LED on front panel
    c.rect(7, 16, 12, 20, wht[5])
    c.px(9, 18, red[3])
    c.px(10, 17, red[3])
    c.rect(15, 16, 16, 17, grn[5])  # glowing green charge LED
    c.rect(15, 19, 19, 22, stl[3])  # metal latch plate

    # --- RIGHT: Unfolded Two-Panel Portable Solar Strip propped in 3/4 sun angle (x=25..44, y=12..27) ---
    # Rear prop stand strut
    c.line(41, 14, 44, 23, stl[3])
    # Tilted solar array frame (silver/canvas border enclosing deep navy-blue PV cells)
    frame_pts = [(28, 12), (43, 12), (41, 26), (25, 26)]
    c.poly(frame_pts, stl[4])
    cell_pts = [(29, 13), (42, 13), (40, 25), (26, 25)]
    c.poly(cell_pts, nvy[2])
    # PV cell specular sheen & silver busbar grid lines + fold seam down middle
    c.line(29, 14, 34, 14, blu[4])
    c.line(28, 16, 33, 16, blu[5])
    c.line(35, 12, 33, 26, stl[2])  # center hinge fold between the 2 panels
    for gy in (17, 21):
        c.hline(28, 40, gy, blu[3])

    # Insulated Red & Dark Power Cable snaking from solar mat to battery terminals (x=18..26)
    c.line(18, 11, 23, 16, red[4])
    c.line(23, 16, 25, 23, red[3])
    c.line(20, 12, 24, 24, kur[1])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-nom-wnd — 32x48px (2x3, Class A)
# 소형 풍력 충전기 폴 — Tall salvaged pipe mast topped with a three-blade camp turbine.
# ---------------------------------------------------------------------------
def make_nom_wnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    kur = R["kuro"]
    ear = R["earth"]
    cwh = R["coolwhite"]
    red = R["red"]

    # Weighted Scrap-Tire & Sandbag Tripod Base (x=6..25, y=38..45)
    c.ellipse(15.5, 43, 9.5, 2.5, ink[1])
    c.ellipse(15.5, 41.5, 6.8, 2.8, kur[2])
    c.ellipse(15.5, 41.0, 5.5, 2.0, kur[3])
    # Sandbag weight tucked against mast foot
    c.ellipse(19, 42, 3.8, 1.8, ear[3])
    c.hline(17, 21, 41, ear[4])
    # Three short angled steel tripod braces
    c.line(15, 34, 8, 43, stl[3])
    c.line(16, 34, 23, 43, stl[3])

    # Tall Salvaged Pipe Mast (x=14..16, y=13..41) with spiraling red charge wire
    c.rect(14, 13, 16, 41, stl[3])
    c.vline(14, 13, 41, stl[5])
    c.rect(14, 25, 16, 27, cha[4])  # rusted pipe coupling sleeve
    for wy in range(16, 39, 4):
        c.px(15, wy, red[4])
        c.px(16, wy + 1, red[3])
    # Small charge junction box strapped near bottom
    c.rect(16, 30, 19, 34, cha[4])
    c.px(17, 31, R["green"][5])

    # Top Generator Nacelle & Sheet-Metal Tail Vane (x=11..27, y=9..14)
    c.poly([(20, 11), (27, 8), (27, 14), (20, 13)], aka[4])
    c.line(20, 11, 27, 8, aka[6])
    c.rect(12, 10, 20, 14, stl[4])
    c.hline(12, 20, 10, stl[6])

    # Hub Spinner at (cx=12, cy=12) & Three Crisp Salvaged Aluminum Rotor Blades!
    # Blade 1: pointing up-left (to x=8, y=2)
    c.line(12, 11, 8, 2, cwh[5])
    c.line(13, 11, 9, 2, stl[4])
    c.px(8, 2, red[4])  # painted red warning blade tip!
    # Blade 2: pointing down-left (to x=3, y=19)
    c.line(11, 12, 3, 19, cwh[5])
    c.line(11, 13, 4, 19, stl[3])
    c.px(3, 19, red[4])
    # Blade 3: pointing down-right (to x=21, y=21)
    c.line(13, 13, 21, 21, cwh[4])
    c.line(12, 13, 20, 21, stl[3])
    c.px(21, 21, red[4])

    # Nose cone hub
    c.ellipse(12, 12, 2.0, 2.0, aka[5])
    c.px(11, 11, aka[7])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-nom-bed — 48x32px (3x2, Class C)
# 말아놓은 침낭·배낭 더미 — Stacked dusty canvas bedrolls, saddlebags, and rope coils.
# ---------------------------------------------------------------------------
def make_nom_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    cha = R["cha"]
    wod = R["wood"]
    mid = R["midori"]
    rft = R["rooftile"]
    yel = R["yellow"]
    strw = R["straw"]
    stl = R["steel"]

    # Ground shadow
    c.ellipse(23.5, 26.5, 19.0, 3.2, ink[1])

    # Bottom-Left: Bulky Leather Saddlebag Pack with Brass Buckles (x=5..22, y=15..27)
    c.rect(5, 15, 22, 26, cha[4])
    c.rect(5, 15, 22, 20, cha[5])  # top flap
    c.hline(6, 21, 15, cha[6])
    # Twin vertical leather buckle straps
    for sx in (9, 17):
        c.vline(sx, 16, 25, wod[2])
        c.px(sx, 21, cha[7])

    # Bottom-Right: Coiled Hemp Caravan Rope + Tin Camp Mug (x=31..43, y=18..27)
    c.ellipse(36, 23, 6.2, 3.8, strw[2])
    c.ellipse(36, 22.5, 5.2, 3.0, strw[4])
    c.ellipse(36, 22.5, 2.6, 1.4, ink[0])  # center hole of rope coil
    c.hline(33, 39, 20, strw[5])
    # Small tin cup sitting in front of pack (x=25..29, y=22..27)
    c.rect(25, 22, 28, 27, stl[4])
    c.vline(25, 22, 27, stl[6])
    c.px(29, 24, stl[3])

    # Upper-Back Olive Canvas Bedroll Cylinder (x=14..34, y=11..19)
    c.rect(15, 11, 33, 18, mid[3])
    c.hline(15, 33, 11, mid[5])
    c.hline(15, 33, 12, mid[4])
    c.ellipse(33, 14.5, 2.2, 3.5, mid[2])
    c.px(33, 14, yel[4])  # inner blanket spiral core
    for bx in (19, 29):
        c.vline(bx, 11, 18, cha[3])

    # Top-Center Striped Desert Wool Blanket Roll perched at slight angle (x=11..29, y=6..13)
    c.rect(12, 6, 28, 12, rft[4])
    c.hline(12, 28, 6, rft[5])
    for vx in (15, 20, 25):
        c.vline(vx, 6, 12, yel[4])
    c.ellipse(28, 9, 2.0, 3.0, cha[6])
    c.px(28, 9, rft[3])
    # Leather tie-straps around top blanket roll
    c.vline(16, 6, 12, wod[1])
    c.vline(24, 6, 12, wod[1])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-nom-lnt — 16x48px (1x3, Class A)
# 야영지 등불 기둥 — Crooked metal stake hanging a warm glowing oil storm lantern.
# ---------------------------------------------------------------------------
def make_nom_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48 (narrow 1-tile footprint: keep all pixels inside x=1..14!)
    ink = R["ink"]
    stn = R["stone"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]

    # Wedged desert stones anchoring the stake foot (x=2..11, y=40..45)
    c.rect(2, 43, 12, 45, ink[1])
    c.rect(3, 40, 10, 44, stn[3])
    c.hline(3, 9, 40, stn[5])
    c.rect(7, 41, 11, 44, stn[2])

    # Crooked Wrought-Iron Shepherd's Crook Post rising along left (x=4..6, y=6..41)
    for y in range(7, 41):
        sx = 5 if (16 <= y <= 31) else 4
        c.px(sx, y, kur[4])
        c.px(sx + 1, y, cha[3] if (y % 5 == 0) else kur[2])

    # Top Shepherd's Crook Arch curving right to hanging hook at (x=10, y=4..10)
    c.hline(5, 10, 4, kur[4])
    c.hline(5, 11, 5, kur[2])
    c.px(4, 6, kur[4])
    c.vline(11, 5, 9, kur[3])
    c.px(10, 9, cha[5])  # hook tip

    # Suspended Warm Glowing Brass Hurricane Oil Lantern (x=8..13, y=10..24)
    c.px(10, 10, cha[6])  # wire bail ring
    # Brass chimney vent cap (y=11..13)
    c.rect(9, 11, 12, 13, cha[5])
    c.hline(9, 12, 11, cha[7])
    # Glowing glass globe (x=8..13, y=14..20)
    c.rect(8, 14, 13, 20, aka[6])
    c.rect(9, 15, 12, 19, yel[5])
    c.rect(10, 17, 11, 19, red[4])  # bright oil flame core!
    # Lower brass oil reservoir fount (x=8..13, y=21..23)
    c.rect(8, 21, 13, 23, cha[4])
    c.hline(8, 13, 21, cha[6])

    # Subtle warm lantern glint on iron post beside globe (binary opaque!)
    c.vline(6, 15, 20, cha[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-nom-fir — 32x32px (2x2, Class D, decal=True)
# 모닥불 돌무더기 화덕 — Flat ring of scorched stones and glowing campfire ash decal.
# ---------------------------------------------------------------------------
def make_nom_fir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pav = R["pavement"]
    stn = R["stone"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    cha = R["cha"]

    # Outer soot-darkened ash & scorched sand halo (organic ellipse, NO rectangular border!)
    c.ellipse(15.5, 16.0, 12.2, 9.5, kur[1])
    c.ellipse(15.5, 16.0, 9.5, 7.2, pav[2])
    c.ellipse(15.5, 16.0, 7.2, 5.2, pav[4])  # pale grey wood ash bed

    # Crossed charred firewood stick stubs inside ash bed
    c.line(10, 14, 21, 18, dwd[1])
    c.line(11, 19, 20, 13, dwd[2])

    # Glowing Red-Orange-Gold Ember Core in center of hearth
    c.ellipse(15.5, 16.0, 4.2, 2.8, red[3])
    c.ellipse(15.5, 16.0, 2.6, 1.8, aka[6])
    c.px(15, 16, yel[5])
    c.px(16, 15, aka[7])

    # Ring of 10 Scorched Desert Hearth Stones around perimeter (lit inner ember rim + cool outer face)
    for i in range(10):
        ang = (2.0 * math.pi * i) / 10.0
        sx = int(round(15.5 + 9.8 * math.cos(ang)))
        sy = int(round(16.0 + 7.2 * math.sin(ang)))
        c.ellipse(sx, sy, 2.4, 1.9, kur[0])
        c.ellipse(sx, sy - 0.3, 1.8, 1.3, stn[3])
        c.px(sx - 1, sy - 1, stn[4])
        # Warm inner ember-lit pixel facing center (15.5, 16.0)
        ix = sx + (1 if sx < 15 else (-1 if sx > 16 else 0))
        iy = sy + (1 if sy < 15 else (-1 if sy > 17 else 0))
        c.px(ix, iy, cha[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-nom-tnt", 4, 3, "Class A", make_nom_tnt),
    ("wl-w03-nom-sld", 3, 2, "Class B", make_nom_sld),
    ("wl-w03-nom-awn", 4, 3, "Class A", make_nom_awn),
    ("wl-w03-nom-pot", 2, 2, "Class C", make_nom_pot),
    ("wl-w03-nom-wtr", 2, 3, "Class A", make_nom_wtr),
    ("wl-w03-nom-bat", 3, 2, "Class B", make_nom_bat),
    ("wl-w03-nom-wnd", 2, 3, "Class A", make_nom_wnd),
    ("wl-w03-nom-bed", 3, 2, "Class C", make_nom_bed),
    ("wl-w03-nom-lnt", 1, 3, "Class A", make_nom_lnt),
    ("wl-w03-nom-fir", 2, 2, "Class D (decal)", make_nom_fir),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, np.ndarray]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b01 Nomad Caravan & Desert Camp (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, buf) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.fromarray(buf, mode="RGBA")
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
    generated: list[tuple[str, int, int, str, np.ndarray]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, canvas.buf))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
