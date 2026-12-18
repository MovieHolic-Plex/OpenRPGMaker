#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b09.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b09
Title: 붕괴된 교량·터널 입구 잔해 (10)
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
# 1. wl-w02-brg-grd — 64x48px (4x3, Class A)
# 꺾인 교량 트러스 철골 — Collapsed rusted bridge truss girder jutting from concrete.
# ---------------------------------------------------------------------------
def make_brg_grd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    con = R["concrete"]
    stn = R["stone"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow across base
    c.rect(4, 42, 59, 45, ink[1])

    # Left fractured concrete bridge abutment pier (3/4 top deck + broken right/front wall, x=3..23, y=22..44)
    c.poly([(3, 25), (19, 22), (24, 28), (19, 34), (3, 33)], con[4])
    c.hline(4, 18, 23, con[5])
    # Front & broken right vertical face of concrete pier
    c.poly([(3, 33), (19, 34), (24, 28), (24, 42), (18, 44), (3, 43)], con[2])
    c.poly([(3, 33), (17, 34), (17, 43), (3, 43)], con[3])
    # Cracks & jutting rebar whiskers from broken concrete pier
    c.line(8, 34, 10, 41, con[0])
    c.line(15, 27, 21, 31, con[1])
    for ry in (30, 35, 39):
        c.hline(23, 27, ry, cha[4])
        c.px(27, ry + 1, cha[2])

    # Rear truss parallel chord (depth behind foreground Warren truss, offset (+3, -3))
    def draw_beam(x0: int, y0: int, x1: int, y1: int, hi: RGBA, mid: RGBA, sh: RGBA) -> None:
        c.line(x0, y0 - 1, x1, y1 - 1, hi)
        c.line(x0, y0, x1, y1, mid)
        c.line(x0, y0 + 1, x1, y1 + 1, sh)

    # Back chord + transverse roof tie-bars (gives unmistakable 3/4 box-truss volume!)
    draw_beam(16, 6, 56, 23, stl[3], stl[2], stl[1])
    draw_beam(16, 20, 56, 37, stl[2], stl[1], ink[0])
    for tx, ty in ((16, 9), (26, 13), (36, 18), (46, 22), (55, 26)):
        c.line(tx - 3, ty, tx + 2, ty - 3, stl[4])
        c.line(tx - 3, ty + 1, tx + 2, ty - 2, cha[3])

    # Foreground Warren truss diagonals & verticals (buckled downward from left pier into right rubble)
    nodes_top = [(13, 9), (24, 13), (35, 19), (46, 24), (56, 29)]
    nodes_bot = [(13, 24), (24, 28), (35, 34), (46, 39), (56, 42)]

    for i in range(len(nodes_top) - 1):
        xt0, yt0 = nodes_top[i]
        xt1, yt1 = nodes_top[i + 1]
        xb0, yb0 = nodes_bot[i]
        xb1, yb1 = nodes_bot[i + 1]
        # Vertical web I-beam
        c.line(xt0, yt0, xb0, yb0, cha[3])
        c.line(xt0 + 1, yt0, xb0 + 1, yb0, stl[4])
        # Diagonal strut alternating Warren zig-zag
        if i % 2 == 0:
            draw_beam(xt0, yt0 + 1, xb1, yb1 - 1, stl[4], cha[4], cha[2])
        else:
            draw_beam(xb0, yb0 - 1, xt1, yt1 + 1, stl[4], cha[3], stl[1])

    # Foreground Top & Bottom heavy I-beam chords with wide 3/4 top flange + rusted web
    for i in range(len(nodes_top) - 1):
        xt0, yt0 = nodes_top[i]
        xt1, yt1 = nodes_top[i + 1]
        c.line(xt0, yt0 - 2, xt1, yt1 - 2, stl[5])  # lit top 3/4 flange
        c.line(xt0, yt0 - 1, xt1, yt1 - 1, cha[5])
        c.line(xt0, yt0, xt1, yt1, cha[3])
        c.line(xt0, yt0 + 1, xt1, yt1 + 1, stl[1])

        xb0, yb0 = nodes_bot[i]
        xb1, yb1 = nodes_bot[i + 1]
        c.line(xb0, yb0 - 1, xb1, yb1 - 1, stl[4])
        c.line(xb0, yb0, xb1, yb1, cha[4])
        c.line(xb0, yb0 + 1, xb1, yb1 + 1, aka[2])

    # Riveted gusset plates at every truss joint
    for gx, gy in nodes_top + nodes_bot:
        c.rect(gx - 2, gy - 2, gx + 2, gy + 2, cha[3])
        c.hline(gx - 2, gx + 2, gy - 2, stl[5])
        c.px(gx - 1, gy, cha[6])
        c.px(gx + 1, gy, aka[2])

    # Crushed concrete chunks at right impact point (x=47..60, y=37..44)
    c.poly([(48, 39), (56, 36), (60, 40), (58, 44), (47, 44)], stn[3])
    c.hline(50, 56, 37, con[5])
    c.rect(50, 41, 58, 44, stn[1])
    # Torn bent girder end spikes at x=56..60
    c.line(56, 28, 60, 26, cha[5])
    c.line(56, 29, 61, 28, cha[3])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-brg-slb — 64x32px (4x2, Class B)
# 추락한 콘크리트 상판 — Tilted thick roadway concrete slab with jutting rebar rods.
# ---------------------------------------------------------------------------
def make_brg_slb() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    con = R["concrete"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    yel = R["yellow"]
    cha = R["cha"]
    stl = R["steel"]

    # Ground shadow under tilted slab
    c.poly([(7, 25), (56, 23), (59, 28), (9, 29)], ink[1])

    # Jutting bent rusty rebar rods on left & right fractured ends (drawn before/around slab)
    left_rebars = [((2, 14), (9, 15)), ((1, 18), (9, 18)), ((3, 22), (10, 21)), ((4, 11), (11, 12))]
    for (x0, y0), (x1, y1) in left_rebars:
        c.line(x0, y0, x1, y1, cha[4])
        c.px(x0, y0, cha[6])
        c.px(x0 + 1, y0 + 1, ink[0])

    right_rebars = [((53, 12), (61, 11)), ((54, 16), (62, 17)), ((52, 20), (60, 22)), ((53, 9), (59, 8))]
    for (x0, y0), (x1, y1) in right_rebars:
        c.line(x0, y0, x1, y1, cha[4])
        c.px(x1, y1, stl[4])
        c.px(x1 - 1, y1 + 1, ink[0])

    # Wide 3/4 Top Roadway Asphalt Plane (tilted polygon x=8..55, y=4..19)
    top_pts = [(13, 4), (51, 3), (56, 15), (34, 19), (8, 17)]
    c.poly(top_pts, tar[3])
    # Top-left lit concrete curb lip along back edge
    c.line(13, 4, 51, 3, con[5])
    c.line(12, 5, 51, 4, con[4])
    c.line(8, 16, 13, 4, con[4])

    # Asphalt grit texture & faded yellow dashed highway centerline across 3/4 top deck
    for y in range(6, 17):
        for x in range(11, 54):
            if c.get_alpha(x, y) == 255 and (x * 5 + y * 3) % 7 == 0:
                c.px(x, y, asp[2] if (x + y) % 2 == 0 else tar[4])
    # Faded dashed yellow highway lane markings
    for sx in (15, 26, 39):
        c.poly([(sx, 10), (sx + 7, 10), (sx + 6, 12), (sx - 1, 12)], yel[4])
        c.hline(sx + 1, sx + 5, 10, yel[5])

    # Thick Fractured Concrete Front Cross-Section Face (y=15..27)
    front_pts = [(8, 17), (34, 19), (56, 15), (55, 24), (34, 27), (9, 25)]
    c.poly(front_pts, con[2])
    # Crisp 3/4 front plane upper highlight lip
    c.line(8, 17, 34, 19, con[5])
    c.line(34, 19, 56, 15, con[4])
    # Stratified broken concrete aggregate texture & rebar cross-section dots
    for y in range(18, 26):
        for x in range(10, 55):
            if c.get_alpha(x, y) == 255:
                if y >= 24:
                    c.px(x, y, con[0])
                elif (x * 7 + y * 11) % 9 == 0:
                    c.px(x, y, con[3])
                elif (x * 3 + y * 5) % 13 == 0:
                    c.px(x, y, con[1])
    for rx, ry in ((14, 21), (21, 22), (29, 23), (41, 22), (49, 20)):
        c.px(rx, ry, cha[5])
        c.px(rx, ry + 1, cha[2])

    # Deep diagonal fracture fissure splitting middle of roadway slab
    c.line(31, 4, 34, 19, ink[0])
    c.line(32, 4, 35, 19, con[1])
    c.line(34, 19, 33, 27, ink[0])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-brg-tol — 48x48px (3x3, Class A)
# 파손된 톨게이트 부스 — Weathered toll booth kiosk with bent striped barrier arm.
# ---------------------------------------------------------------------------
def make_brg_tol() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    con = R["concrete"]
    stl = R["steel"]
    til = R["tile"]
    crm = R["cream"]
    gls = R["glass"]
    yel = R["yellow"]
    kur = R["kuro"]
    red = R["red"]
    cha = R["cha"]

    # Raised concrete toll island base (x=3..35, y=38..45)
    c.rect(3, 38, 35, 44, con[3])
    c.hline(3, 35, 38, con[5])
    c.rect(3, 42, 35, 44, con[1])
    # Faded yellow safety curb stripes on island front
    for sx in range(5, 33, 6):
        c.rect(sx, 42, sx + 2, 44, yel[3])

    # Main Toll Booth Kiosk Cabin (x=5..26, y=8..40)
    # Overhanging flat steel roof (3/4 top plane y=6..12 + front fascia y=13..14)
    c.rect(4, 6, 27, 12, stl[4])
    c.hline(4, 27, 6, stl[6])
    c.vline(4, 6, 12, stl[5])
    c.rect(5, 7, 25, 11, stl[3])
    c.rect(4, 13, 27, 14, cha[3])  # rusted roof fascia
    # Roof AC unit & dead amber beacon dome
    c.rect(8, 5, 16, 9, stl[5])
    c.rect(9, 7, 15, 9, stl[2])
    c.rect(20, 4, 23, 8, red[2])
    c.px(21, 5, cha[6])

    # Left 3/4 side wall (x=5..9, y=15..40) + Front wall (x=10..26, y=15..40)
    c.rect(5, 15, 9, 40, crm[3])
    c.vline(5, 15, 40, crm[5])
    c.rect(10, 15, 26, 40, crm[2])

    # Lower municipal blue-steel wainscot panels (y=29..40) with rust streaks
    c.rect(5, 29, 9, 40, til[4])
    c.rect(10, 29, 26, 40, til[3])
    c.hline(5, 26, 29, yel[4])  # faded hazard belt stripe
    c.vline(13, 30, 38, cha[3])
    c.vline(22, 31, 39, cha[4])

    # Smashed Toll Collector Sliding Glass Window (front x=12..24, y=17..27 & side x=6..8, y=17..27)
    c.rect(6, 17, 8, 27, gls[2])
    c.vline(6, 17, 26, gls[4])
    c.rect(11, 17, 24, 27, ink[0])
    c.rect(12, 18, 23, 26, gls[1])
    # Jagged shattered glass shards around frame + dark interior void
    c.poly([(12, 18), (18, 18), (15, 22), (12, 24)], gls[4])
    c.line(12, 18, 16, 21, gls[6])
    c.poly([(20, 26), (23, 21), (23, 26)], gls[3])
    # Jutting stainless cash shelf under front window
    c.rect(11, 27, 25, 28, stl[5])

    # Pivot Gate Pedestal on right side of island (x=28..34, y=27..41)
    c.rect(28, 27, 34, 41, yel[3])
    c.hline(28, 34, 27, yel[5])
    c.rect(28, 27, 34, 30, cha[4])
    c.ellipse(31, 32, 2.2, 2.2, kur[2])
    c.px(31, 32, stl[5])

    # Bent Yellow-and-Black Striped Barrier Arm drooping right-downward (x=32..45, y=31..40)
    for dx in range(0, 14):
        bx = 32 + dx
        by = 32 + (dx * 5) // 13
        stripe_col = red[4] if (dx // 2) % 2 == 0 else crm[5]
        c.px(bx, by - 1, stripe_col)
        c.px(bx, by, stripe_col)
        c.px(bx, by + 1, kur[1])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-brg-trk — 64x48px (4x3, Class A)
# 전복된 배송 트럭 잔해 — Overturned rusted box-truck cab and dented cargo container.
# ---------------------------------------------------------------------------
def make_brg_trk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    ibu = R["ibushi"]
    blu = R["blue"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    gls = R["glass"]
    kur = R["kuro"]

    # Ground wreck shadow
    c.rect(4, 40, 59, 44, ink[1])

    # --- LEFT: Overturned Rusted Red Truck Cab lying on its side (x=4..22, y=17..41) ---
    # 3/4 upward-facing passenger side door & hood plane (y=17..28)
    c.rect(5, 19, 13, 27, aka[5])  # hood side facing up
    c.hline(5, 13, 19, aka[6])
    c.rect(13, 17, 22, 28, aka[5])  # cab side door facing up
    c.hline(13, 22, 17, aka[6])
    # Side window frame on upward plane (shattered glass)
    c.rect(15, 19, 20, 24, gls[1])
    c.line(15, 19, 18, 22, gls[5])
    c.px(19, 23, gls[4])

    # Front-facing vertical cab roof/windshield & dark chassis underside (y=28..40)
    c.rect(5, 28, 12, 39, aka[3])
    # Bent chrome radiator grille on left nose (x=4..6, y=25..37)
    c.rect(4, 24, 6, 37, stl[4])
    for gy in range(26, 36, 2):
        c.px(5, gy, kur[1])
    # Cab front windshield facing viewer-bottom-left (x=12..19, y=28..36)
    c.rect(12, 28, 21, 39, aka[2])
    c.rect(13, 29, 19, 35, gls[2])
    c.line(14, 30, 17, 34, gls[5])
    # Exposed front wheel facing forward at bottom-left of overturned cab
    c.ellipse(10, 38, 3.8, 3.0, kur[1])
    c.ellipse(10, 38, 1.8, 1.4, stl[4])
    # Rust patches on cab
    c.rect(8, 22, 11, 25, cha[4])
    c.px(16, 26, cha[3])

    # --- RIGHT: Large Dented Corrugated Box Cargo Container lying on its side (x=22..59, y=9..42) ---
    # Wide 3/4 Top Plane (the upward-facing side wall of the overturned box container, y=9..26)
    c.rect(22, 9, 58, 26, cwh[4])
    c.hline(22, 58, 9, cwh[5])
    c.vline(22, 9, 26, cwh[5])
    # Horizontal corrugation ribs & faded blue delivery stripe across top-facing wall
    for ry in range(12, 25, 3):
        c.hline(23, 57, ry, cwh[2])
    c.rect(23, 16, 57, 19, blu[4])
    c.hline(23, 57, 16, blu[5])
    # Crushed impact dent & heavy orange-brown rust patch in middle of cargo box
    c.poly([(35, 11), (45, 12), (43, 22), (34, 20)], ibu[2])
    c.poly([(37, 13), (43, 14), (41, 20), (36, 18)], cha[3])
    c.hline(38, 42, 15, cha[5])

    # Front-facing Underside Chassis & Lower Container Wall (y=27..41)
    c.rect(22, 27, 58, 34, ibu[3])
    c.hline(22, 58, 27, stl[5])  # crisp 3/4 corner rail catching top-left light
    # Dark truck frame rails, driveshaft, muffler & overturned dual rear wheels facing viewer!
    c.rect(22, 34, 57, 41, kur[1])
    c.hline(23, 56, 35, kur[3])
    c.hline(23, 56, 39, cha[2])
    # Rusted fuel tank cylinder & dual rear tires along overturned undercarriage
    c.rect(26, 35, 33, 40, cha[3])
    c.hline(26, 33, 35, cha[5])
    for wx in (43, 51):
        c.ellipse(wx, 38, 3.8, 3.2, kur[2])
        c.ellipse(wx, 38, 2.0, 1.6, stl[3])
        c.px(wx, 38, cha[4])

    # Slightly popped rear cargo doors on right end (x=57..60, y=12..36) spilling a wooden crate
    c.rect(57, 11, 60, 35, stl[2])
    c.vline(58, 12, 34, kur[0])
    c.rect(55, 34, 60, 41, cha[5])
    c.frame(55, 34, 60, 41, cha[2])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-brg-chv — 48x32px (3x2, Class B)
# 공사 경고 쉐브론 바리케이드 — Weathered yellow-and-black striped sawhorse roadblock.
# ---------------------------------------------------------------------------
def make_brg_chv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    yel = R["yellow"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    ear = R["earth"]

    # Ground shadow
    c.rect(4, 27, 43, 29, ink[1])

    # Rear A-frame steel legs (visible behind front legs for 3/4 depth)
    for rx in (11, 38):
        c.vline(rx, 11, 26, stl[1])
        c.vline(rx + 1, 11, 26, stl[2])

    # Front steel A-frame uprights & lower tie-bar
    for fx in (7, 35):
        c.rect(fx, 6, fx + 2, 28, stl[3])
        c.vline(fx, 6, 28, stl[5])
    c.rect(8, 21, 36, 23, stl[2])
    c.hline(8, 36, 21, stl[4])

    # Sandbags weighing down left & right legs (y=24..28)
    for sx in (5, 33):
        c.ellipse(sx + 3, 26.5, 4.2, 2.2, ear[2])
        c.hline(sx + 1, sx + 5, 25, ear[4])

    # Upper Wide Chevron Roadblock Plank (3/4 top edge y=7..9 + front chevron face y=10..17)
    c.rect(4, 7, 43, 9, yel[5])
    c.rect(4, 10, 43, 17, yel[4])
    # Crisp Yellow-and-Dark-Slate Chevron hazard stripes (`>>>>` pattern)
    for x in range(5, 43):
        for y in range(10, 18):
            dy = abs(y - 13)
            if ((x - dy) // 3) % 2 == 0:
                c.px(x, y, kur[1])
            else:
                c.px(x, y, yel[4] if y < 16 else yel[3])
    # Weathering rust chips & bullet dent on chevron board
    c.rect(19, 12, 22, 14, cha[3])
    c.px(20, 13, stl[4])
    c.rect(31, 15, 34, 17, cha[4])

    # Twin dead amber hazard flasher lamps mounted on top corners (x=7..11, x=35..39, y=2..7)
    for lx in (7, 35):
        c.rect(lx, 5, lx + 4, 7, stl[3])
        c.ellipse(lx + 2, 3.5, 2.2, 2.0, aka[4])
        c.px(lx + 1, 3, yel[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-brg-cal — 32x48px (2x3, Class A)
# 터널 비상 호출 전화함 — Rusted orange roadside SOS call box post with dead beacon.
# ---------------------------------------------------------------------------
def make_brg_cal() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    con = R["concrete"]
    stl = R["steel"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    wht = R["white"]
    kur = R["kuro"]
    gls = R["glass"]

    # Bolted concrete pedestal base (x=8..23, y=39..45)
    c.rect(7, 43, 24, 45, ink[1])
    c.rect(8, 39, 23, 44, con[3])
    c.hline(8, 23, 39, con[5])
    c.rect(8, 42, 23, 44, con[1])

    # Heavy steel post rising from pedestal (x=13..18, y=9..40)
    c.rect(13, 9, 18, 40, stl[2])
    c.vline(14, 9, 40, stl[4])
    c.vline(15, 9, 40, stl[3])
    c.px(16, 34, cha[3])
    c.px(16, 35, cha[4])

    # Dead emergency strobe beacon at top of post (x=13..18, y=3..9)
    c.rect(13, 7, 18, 9, stl[4])
    c.rect(14, 3, 17, 7, red[2])
    c.px(14, 4, red[4])
    c.px(15, 4, gls[5])

    # Hooded Roadside Orange SOS Call Box Housing (x=7..24, y=12..32)
    # 3/4 sloped rain-hood top plane (y=12..16)
    c.poly([(9, 12), (22, 12), (24, 16), (7, 16)], aka[6])
    c.hline(9, 22, 12, aka[7])
    # Left 3/4 side cheek (x=7..9, y=16..31) & Right hood wall
    c.rect(7, 16, 10, 31, aka[5])
    c.vline(7, 16, 31, aka[6])
    c.rect(10, 16, 24, 31, aka[4])
    # Rust corrosion blotches on orange shell
    c.rect(8, 26, 11, 30, cha[3])
    c.rect(21, 18, 23, 22, cha[3])

    # Recessed dark sheltered phone alcove (x=11..22, y=17..29)
    c.rect(11, 17, 22, 29, kur[1])
    # Chrome push-button panel & white/red SOS badge inside alcove
    c.rect(15, 18, 21, 21, wht[5])
    c.hline(16, 20, 19, red[3])
    c.rect(16, 22, 20, 26, stl[4])
    c.px(17, 23, red[4])
    c.px(19, 23, stl[6])

    # Broken telephone handset dangling below the box on a coiled black cord!
    for cy in range(24, 35, 2):
        c.px(13, cy, kur[0])
        c.px(12, cy + 1, kur[2])
    c.rect(11, 34, 14, 38, kur[2])
    c.px(11, 34, stl[5])
    c.px(11, 38, stl[4])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-brg-lmp — 64x32px (4x2, Class B)
# 쓰러진 가로등 기둥 — Snapped curved steel streetlight pole lying across debris.
# ---------------------------------------------------------------------------
def make_brg_lmp() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    con = R["concrete"]
    stn = R["stone"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    gls = R["glass"]
    yel = R["yellow"]

    # Ground debris & contact shadow
    c.rect(5, 23, 58, 26, ink[1])

    # Concrete rubble chunk in center supporting the snapped pole (x=25..37, y=15..25)
    c.poly([(25, 18), (33, 15), (37, 19), (35, 25), (24, 24)], con[3])
    c.hline(27, 33, 16, con[5])
    c.rect(26, 21, 35, 24, stn[1])

    # Snapped octagonal flange base on left with torn copper/yellow wires (x=4..12, y=15..25)
    c.ellipse(8, 20, 3.5, 4.8, stl[3])
    c.ellipse(7.5, 20, 2.2, 3.5, stl[5])
    c.px(4, 19, cha[5])
    c.px(3, 20, yel[4])
    c.px(4, 22, cha[6])

    # Long tapered galvanized steel pole shaft lying diagonally (x=9..48, y=19..14)
    for x in range(9, 48):
        t = (x - 9) / 38.0
        yc = int(round(20 - t * 6))
        c.px(x, yc - 1, stl[6])
        c.px(x, yc, stl[4])
        c.px(x, yc + 1, ibu[2])
        if x in (17, 29, 39):
            c.px(x, yc, cha[4])
            c.px(x + 1, yc + 1, cha[3])

    # Curved gooseneck arm sweeping forward-right (x=47..55, y=10..17)
    neck_pts = [(47, 14), (49, 12), (51, 11), (53, 11), (55, 12)]
    for nx, ny in neck_pts:
        c.rect(nx, ny, nx + 1, ny + 1, stl[4])
        c.px(nx, ny - 1, stl[6])

    # Cobra-head highway luminaire fixture (x=51..60, y=13..21)
    c.poly([(52, 13), (59, 14), (60, 18), (54, 20), (51, 16)], ibu[4])
    c.hline(53, 58, 14, stl[6])
    # Cracked glass refractor belly & scattered cyan-white glass shards on ground
    c.rect(53, 17, 58, 19, gls[3])
    c.px(54, 18, gls[6])
    for gx, gy in ((49, 24), (52, 26), (56, 25), (59, 23)):
        c.px(gx, gy, gls[5])
        c.px(gx + 1, gy, gls[3])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-brg-rbl — 48x32px (3x2, Class C)
# 콘크리트 잔해 바위 더미 — Jagged mound of broken concrete chunks, bricks, and dust.
# ---------------------------------------------------------------------------
def make_brg_rbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    con = R["concrete"]
    stn = R["stone"]
    pav = R["pavement"]
    brk = R["brick"]
    cha = R["cha"]

    # Dusty gravel base skirt (x=4..43, y=21..28)
    c.ellipse(23.5, 24, 19.5, 4.5, pav[2])
    c.ellipse(23.5, 23, 17.5, 3.8, pav[3])

    # Helper for angular 3/4 fractured concrete blocks (distinct top lit face + shaded front face)
    def block(x0: int, y0: int, w: int, h_top: int, h_fr: int, hi: RGBA, top: RGBA, fr: RGBA, sh: RGBA) -> None:
        c.poly([(x0 + 2, y0), (x0 + w - 1, y0 + 1), (x0 + w, y0 + h_top), (x0, y0 + h_top)], top)
        c.hline(x0 + 2, x0 + w - 2, y0, hi)
        c.poly([(x0, y0 + h_top), (x0 + w, y0 + h_top), (x0 + w - 1, y0 + h_top + h_fr), (x0 + 1, y0 + h_top + h_fr)], fr)
        c.hline(x0 + 1, x0 + w - 1, y0 + h_top + h_fr, sh)

    # Back-center peak concrete chunk + protruding bent rebar
    c.line(25, 4, 29, 9, cha[4])
    c.line(18, 6, 15, 11, cha[3])
    block(15, 7, 17, 5, 7, con[6], con[4], con[2], con[0])
    # Mid-left & mid-right concrete slabs
    block(6, 13, 14, 4, 6, con[5], con[3], stn[2], stn[0])
    block(27, 12, 14, 5, 6, con[5], con[4], con[2], stn[0])
    # Foreground smaller concrete blocks
    block(16, 17, 13, 4, 5, con[6], con[4], con[1], stn[0])

    # Scattered broken red-brown masonry bricks nestled in rubble
    for bx, by in ((10, 21), (29, 21), (21, 13), (36, 20)):
        c.rect(bx, by, bx + 4, by + 2, brk[3])
        c.hline(bx, bx + 4, by, brk[5])
        c.hline(bx, bx + 4, by + 2, brk[1])

    # Fine rubble pebbles & crack lines
    c.line(21, 10, 23, 15, con[0])
    for px_i, py_i in ((7, 25), (14, 26), (25, 26), (34, 25), (40, 24)):
        c.px(px_i, py_i, con[4])
        c.px(px_i + 1, py_i + 1, stn[1])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-brg-sgn — 32x32px (2x2, Class C)
# 삼각 경고 표지판 거치대 — Bent metallic road-closed warning tripod sign.
# ---------------------------------------------------------------------------
def make_brg_sgn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    kur = R["kuro"]
    ear = R["earth"]

    # Contact shadow
    c.rect(5, 27, 26, 29, ink[1])

    # Rear 3/4 tripod prop leg extending back-right + center sandbag weight
    c.line(16, 12, 24, 26, stl[2])
    c.ellipse(16, 25, 3.8, 1.8, ear[2])
    c.hline(14, 18, 24, ear[4])

    # Front splayed rusted steel tripod legs
    c.line(14, 18, 6, 28, stl[4])
    c.line(15, 18, 7, 28, cha[3])
    c.line(17, 18, 25, 28, stl[3])
    c.line(16, 18, 24, 28, cha[3])
    c.hline(9, 22, 22, stl[2])  # horizontal folding brace

    # Triangular metal road-warning sign plate (x=6..25, y=4..20), top-right corner slightly bent
    for y in range(4, 21):
        half = (y - 3) * 9 // 16
        x0 = 15 - half
        x1 = 16 + half
        for x in range(x0, x1 + 1):
            is_border = (x - x0 <= 1) or (x1 - x <= 1) or (y >= 19) or (y <= 5)
            if is_border:
                c.px(x, y, red[4] if x < 16 else red[3])
            else:
                c.px(x, y, yel[5] if (x + y) < 28 else yel[4])

    # Bent dog-eared corner & rust chip on right edge of sign
    c.rect(20, 14, 22, 16, cha[4])
    c.px(10, 18, cha[3])

    # Bold dark exclamation / hazard symbol in center of triangle
    c.rect(15, 9, 16, 14, kur[1])
    c.rect(15, 16, 16, 17, kur[1])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-brg-grv — 48x32px (3x2, Class D, decal=True)
# 부서진 자갈·파편 바닥 — Flat scattered concrete gravel and rebar dust decal.
# ---------------------------------------------------------------------------
def make_brg_grv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    con = R["concrete"]
    asp = R["asphalt"]
    stn = R["stone"]
    cha = R["cha"]

    # Organic multi-lobed pulverized concrete dust silhouette (no straight outer rectangle!)
    lobes = [
        (23, 16, 16.5, 8.2, pav[1]),
        (14, 15, 9.5, 6.5, pav[2]),
        (33, 17, 9.8, 6.2, pav[2]),
        (24, 15, 12.0, 6.0, pav[3]),
        (19, 14, 7.5, 4.2, con[3]),
    ]
    for cx, cy, rx, ry, col in lobes:
        c.ellipse(cx, cy, rx, ry, col)

    # Stochastic concrete dust dither around edges & center
    for y in range(4, 28):
        for x in range(4, 44):
            if c.get_alpha(x, y) == 255:
                h = (x * 17 + y * 31) % 19
                if h == 0:
                    c.px(x, y, asp[2])
                elif h == 3:
                    c.px(x, y, con[4])
                elif h == 7:
                    c.px(x, y, stn[2])

    # Crisp scattered angular concrete pebbles (1px top-left highlight + 1px bottom-right shadow)
    pebbles = [
        (9, 14), (13, 11), (16, 19), (20, 12), (24, 18),
        (28, 11), (31, 16), (36, 14), (38, 19), (12, 21), (26, 22),
    ]
    for px_i, py_i in pebbles:
        c.rect(px_i, py_i, px_i + 2, py_i + 1, con[4])
        c.px(px_i, py_i, con[5])
        c.hline(px_i, px_i + 2, py_i + 2, asp[1])

    # Tiny snapped rusted rebar fragments lying flat in gravel dust
    c.line(15, 15, 20, 16, cha[4])
    c.line(15, 16, 20, 17, asp[0])
    c.line(29, 19, 34, 18, cha[3])
    c.px(30, 18, cha[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-brg-grd", 4, 3, "Class A", make_brg_grd),
    ("wl-w02-brg-slb", 4, 2, "Class B", make_brg_slb),
    ("wl-w02-brg-tol", 3, 3, "Class A", make_brg_tol),
    ("wl-w02-brg-trk", 4, 3, "Class A", make_brg_trk),
    ("wl-w02-brg-chv", 3, 2, "Class B", make_brg_chv),
    ("wl-w02-brg-cal", 2, 3, "Class A", make_brg_cal),
    ("wl-w02-brg-lmp", 4, 2, "Class B", make_brg_lmp),
    ("wl-w02-brg-rbl", 3, 2, "Class C", make_brg_rbl),
    ("wl-w02-brg-sgn", 2, 2, "Class C", make_brg_sgn),
    ("wl-w02-brg-grv", 3, 2, "Class D (decal)", make_brg_grv),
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
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b09 Collapsed Bridge & Tunnel Ruins (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w02-", "")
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
