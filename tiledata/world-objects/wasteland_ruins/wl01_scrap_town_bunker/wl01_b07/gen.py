#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b07.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b07
Title: 수경재배실·정수 플랜트 (10)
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
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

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

    def outline_opaque(self, col: RGBA) -> None:
        """Add a 4-connected 1px non-black colored outline around existing opaque pixels."""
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
# 1. wl-w01-hyd-rck — 64x48px (4x3, Class A)
# 다단 수경재배 파이프 랙 — Three-tier PVC hydroponic pipe rack sprouting green leafy crops.
# ---------------------------------------------------------------------------
def make_hyd_rck() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]

    # Ground contact shadow & steel foot pads
    c.rect(4, 43, 59, 45, ink[1])
    c.rect(5, 44, 11, 46, ink[0])
    c.rect(52, 44, 58, 46, ink[0])

    # Bottom nutrient reservoir trough (3/4 view at y=36..44)
    c.rect(11, 36, 52, 44, ink[0])
    # Reservoir top rim & dark nutrient water interior
    c.rect(12, 37, 51, 39, stl[4])
    c.hline(12, 51, 37, stl[5])
    c.rect(14, 38, 49, 39, gls[2])
    c.hline(15, 34, 38, gls[4])
    # Reservoir front steel wall with rust rivets
    c.rect(12, 40, 51, 43, stl[2])
    c.hline(12, 51, 40, stl[3])
    c.hline(12, 51, 43, stl[1])
    for rx in (16, 26, 37, 47):
        c.px(rx, 41, cha[4])
        c.px(rx, 42, cha[2])

    # Rear & front vertical welded steel uprights (left, center, right)
    for ux in (7, 31, 55):
        c.rect(ux, 6, ux + 2, 45, ink[0])
        c.vline(ux + 1, 7, 44, stl[3])
        c.px(ux + 1, 7, stl[5])
    # Left & right 3/4 side depth trusses
    for sx in (5, 57):
        c.rect(sx, 9, sx + 2, 45, ink[0])
        c.vline(sx + 1, 10, 44, stl[4])
        c.px(sx + 1, 9, stl[6])
    # Rust patches on steel frame
    for rx, ry in ((6, 20), (6, 33), (58, 17), (58, 35), (32, 28)):
        c.px(rx, ry, cha[3])
        c.px(rx, ry + 1, cha[4])

    # Three horizontal PVC hydroponic pipe tiers (each has back pipe + front pipe in 3/4 view!)
    tiers = [
        (9, 13),   # Top tier: back pipe y=9, front pipe y=13
        (20, 24),  # Mid tier: back pipe y=20, front pipe y=24
        (30, 34),  # Low tier: back pipe y=30, front pipe y=34
    ]

    for idx, (yb, yf) in enumerate(tiers):
        # Cross support brackets on left & right frames
        c.rect(5, yb, 10, yf + 3, stl[2])
        c.hline(5, 10, yb, stl[4])
        c.rect(53, yb, 58, yf + 3, stl[2])
        c.hline(53, 58, yb, stl[4])

        # Back PVC pipe (slightly shaded by crops)
        c.rect(8, yb - 1, 55, yb + 3, ink[0])
        c.hline(9, 54, yb, cwh[4])
        c.hline(9, 54, yb + 1, cwh[3])
        c.hline(9, 54, yb + 2, cwh[1])

        # Front PVC pipe (bright top plane + shaded front curve)
        c.rect(7, yf - 1, 56, yf + 4, ink[0])
        c.hline(8, 55, yf, wht[5])
        c.hline(8, 55, yf + 1, cwh[4])
        c.hline(8, 55, yf + 2, cwh[2])
        c.hline(8, 55, yf + 3, cwh[0])
        # PVC end-caps with blue pipe collars
        c.rect(7, yf, 9, yf + 3, blu[3])
        c.vline(8, yf, yf + 2, blu[4])
        c.rect(54, yf, 56, yf + 3, blu[2])
        c.vline(55, yf, yf + 2, blu[3])
        # Rust/algae drip marks
        c.px(21 + idx * 5, yf + 2, fol[2])
        c.px(41 - idx * 3, yf + 2, cha[4])

        # Leafy green crops sprouting from net-pots along both back & front pipes
        pot_xs_back = [13, 21, 29, 37, 45, 51]
        for px_c in pot_xs_back:
            c.rect(px_c - 1, yb - 1, px_c + 1, yb, ink[1])
            c.ellipse(px_c, yb - 3, 2.4, 2.0, fol[2])
            c.px(px_c - 1, yb - 4, grn[3])
            c.px(px_c, yb - 4, grn[4])
            c.px(px_c + 1, yb - 3, fol[4])

        pot_xs_front = [11, 18, 25, 33, 40, 47]
        for j, px_c in enumerate(pot_xs_front):
            # Dark net-pot rim sitting in PVC top plane
            c.hline(px_c - 1, px_c + 1, yf, ink[1])
            # Lush lettuce/herb rosette
            c.ellipse(px_c, yf - 3, 3.0, 2.3, ink[0])
            c.ellipse(px_c, yf - 3, 2.3, 1.8, grn[2])
            c.px(px_c - 1, yf - 4, lwn[4])
            c.px(px_c, yf - 4, grn[4])
            c.px(px_c - 2, yf - 3, grn[3])
            c.px(px_c + 1, yf - 3, fol[4])
            if (j + idx) % 2 == 0:
                c.px(px_c, yf - 5, grn[5])
                c.px(px_c - 1, yf - 3, lwn[5])

    # Clear blue-teal nutrient circulation downpipes connecting tiers into reservoir
    c.vline(3, 14, 32, ink[0])
    c.vline(4, 14, 33, gls[4])
    c.vline(5, 14, 33, ink[0])
    c.hline(4, 7, 15, gls[4])
    c.hline(4, 7, 25, gls[3])
    c.hline(4, 12, 34, gls[3])

    c.vline(59, 15, 39, ink[0])
    c.vline(60, 15, 39, gls[3])
    c.vline(61, 15, 39, ink[0])
    c.hline(56, 60, 15, gls[4])
    c.hline(56, 60, 35, gls[3])
    c.hline(51, 60, 39, gls[2])
    # Brass shutoff valve on right manifold
    c.rect(59, 26, 61, 28, cha[5])
    c.px(59, 26, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-hyd-lmp — 48x48px (3x3, Class A)
# 자외선 생장등 프레임 — Suspended magenta-tinted UV grow lamp frame over planter tray.
# ---------------------------------------------------------------------------
def make_hyd_lmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    pnk = R["pink"]
    soil = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]
    grn = R["green"]
    fol = R["foliage"]

    # Base contact shadow
    c.rect(4, 43, 43, 45, ink[1])

    # Lower wooden/galvanized planter tray (3/4 top soil bed + front wall, y=28..44)
    c.rect(5, 28, 42, 44, ink[0])
    # Tray top rim (3/4 plane y=29..36)
    c.rect(6, 29, 41, 36, ced[3])
    c.hline(6, 41, 29, ced[5])
    c.vline(6, 29, 36, ced[4])
    # Dark damp soil inside planter bed
    c.rect(8, 30, 39, 35, soil[0])
    for sy in range(30, 36):
        for sx in range(8, 40):
            if (sx * 3 + sy * 5) % 4 == 0:
                c.px(sx, sy, soil[1])
            elif (sx + sy) % 7 == 0:
                c.px(sx, sy, soil[2])
    # Planter front wooden planks & galvanized corner brackets
    c.rect(6, 37, 41, 43, wod[3])
    c.hline(6, 41, 37, ced[3])
    c.hline(6, 41, 40, wod[1])
    c.hline(6, 41, 43, wod[1])
    c.rect(6, 37, 9, 43, stl[3])
    c.vline(7, 37, 43, stl[4])
    c.rect(38, 37, 41, 43, stl[2])
    c.vline(39, 37, 43, stl[3])

    # Two rows of sprouting crops bathed in magenta UV glow
    for row_y in (31, 34):
        for sx in range(11, 38, 5):
            c.ellipse(sx, row_y, 2.1, 1.5, fol[2])
            c.px(sx - 1, row_y - 1, grn[4])
            c.px(sx, row_y - 1, grn[5])
            c.px(sx + 1, row_y - 1, pnk[4])  # UV magenta reflection on leaf tips!
            c.px(sx, row_y - 2, pnk[5])

    # Gantry side uprights rising from floor/tray sides up to y=4
    for ux in (4, 41):
        c.rect(ux, 4, ux + 2, 44, ink[0])
        c.vline(ux + 1, 5, 43, stl[3])
        c.px(ux + 1, 5, stl[5])
    # Top horizontal crossbar & suspension chains
    c.rect(4, 3, 43, 6, ink[0])
    c.hline(5, 42, 4, stl[5])
    c.hline(5, 42, 5, stl[3])
    # Corner gussets with rust bolts
    c.rect(6, 6, 8, 8, cha[3])
    c.px(7, 7, cha[5])
    c.rect(39, 6, 41, 8, cha[3])
    c.px(40, 7, cha[5])

    # Suspension chains holding the lamp hood
    for cx_p in (13, 34):
        c.vline(cx_p, 6, 9, ink[0])
        c.px(cx_p, 7, stl[4])
        c.px(cx_p, 9, stl[4])

    # Suspended Trapezoidal UV Lamp Reflector Hood (y=9..18)
    # Distinct top metal plane (y=9..13) + angled front skirt + glowing underside (y=15..18)
    c.rect(10, 9, 37, 13, ink[0])
    c.rect(11, 10, 36, 12, ibu[4])
    c.hline(11, 36, 10, ibu[6])
    # Ballast transformer box on top plane
    c.rect(19, 8, 28, 11, ink[0])
    c.rect(20, 9, 27, 10, stl[3])
    c.hline(20, 27, 9, stl[5])
    c.px(22, 10, pnk[4])

    # Front flared hood skirt & glowing UV dual-tube underside
    c.rect(8, 13, 39, 18, ink[0])
    c.hline(9, 38, 14, stl[3])
    # Bright magenta-pink UV tubes visible under hood lip
    c.rect(10, 15, 37, 17, pnk[2])
    c.hline(11, 36, 15, pnk[4])
    c.hline(12, 35, 16, pnk[5])
    c.hline(11, 36, 17, pnk[3])

    # Subtle magenta light ticks on inner uprights (binary alpha 255!)
    for ly in (18, 21, 24):
        c.px(6, ly, pnk[3])
        c.px(41, ly, pnk[3])

    # Coiled black power cord looping down right upright to small junction box
    for cy_c in range(11, 27, 3):
        c.px(40, cy_c, ink[0])
        c.px(43, cy_c + 1, ink[0])
    c.rect(40, 25, 44, 29, ink[0])
    c.rect(41, 26, 43, 28, cha[4])
    c.px(42, 27, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-hyd-cis — 48x48px (3x3, Class A)
# 빗물 집수 대형 탱크 — Ribbed galvanized rainwater cistern with funnel gutter pipe.
# ---------------------------------------------------------------------------
def make_hyd_cis() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    mos = R["moss"]

    # Heavy concrete foundation pad (3/4 slab at bottom y=39..46)
    c.rect(5, 39, 42, 45, ink[0])
    c.rect(6, 40, 41, 42, con[3])
    c.hline(6, 41, 40, con[4])
    c.rect(6, 43, 41, 44, con[1])
    c.px(9, 44, mos[2])
    c.px(10, 44, mos[3])
    c.px(38, 43, mos[2])

    # Cylindrical corrugated cistern body (x=9..37, y=13..41)
    cx = 23.0
    rx = 14.0
    for y in range(14, 41):
        is_rib_hi = (y - 14) % 4 == 0
        is_rib_sh = (y - 14) % 4 == 3
        for x in range(9, 38):
            nx = (x - cx) / rx  # -1..1
            if abs(nx) <= 1.0:
                if abs(nx) > 0.91:
                    col = ink[0]
                else:
                    # Top-left directional cylindrical shading
                    if nx < -0.55:
                        lvl = 4
                    elif nx < -0.15:
                        lvl = 6
                    elif nx < 0.35:
                        lvl = 4
                    elif nx < 0.7:
                        lvl = 2
                    else:
                        lvl = 1
                    if is_rib_hi:
                        lvl = min(7, lvl + 1)
                    elif is_rib_sh:
                        lvl = max(1, lvl - 1)
                    col = ibu[lvl]
                c.px(x, y, col)

    # Bottom curved rim of cylinder sitting on concrete slab
    c.ellipse(23, 40, 14.0, 3.2, ink[0])
    c.ellipse(23, 39.5, 13.0, 2.4, ibu[2])

    # Distinct 3/4 elliptical top plane lid of the cistern (y=9..17)
    c.ellipse(23, 13, 14.2, 4.5, ink[0])
    c.ellipse(23, 13, 13.2, 3.6, ibu[5])
    c.ellipse(22.5, 12.7, 11.2, 2.6, stl[5])
    c.ellipse(23, 13, 9.5, 2.0, ibu[4])

    # Raised bolted inspection hatch on top right of lid
    c.ellipse(27, 13, 4.0, 1.8, ink[0])
    c.ellipse(27, 12.6, 3.2, 1.2, stl[6])

    # Weathering rust streaks & patched metal plate on front wall
    c.rect(17, 24, 23, 30, ink[0])
    c.rect(18, 25, 22, 29, cha[3])
    c.hline(18, 22, 25, cha[5])
    c.vline(20, 30, 35, aka[3])
    c.vline(14, 17, 25, cha[3])

    # Rainwater collector funnel & gutter downspout feeding into top-left lid!
    # Wide funnel mouth at top-left (x=4..14, y=2..8)
    c.ellipse(9, 4, 5.2, 2.2, ink[0])
    c.ellipse(9, 4, 4.2, 1.4, gls[2])  # dark rainwater inside funnel mouth
    for fy in range(5, 9):
        shrink = (fy - 4)
        c.hline(5 + shrink, 13 - shrink, fy, stl[4])
        c.px(5 + shrink, fy, ink[0])
        c.px(13 - shrink, fy, ink[0])
        if 6 + shrink <= 12 - shrink:
            c.px(6 + shrink, fy, stl[6])
    # Angled elbow pipe from funnel into cistern top plane
    c.rect(8, 8, 11, 13, ink[0])
    c.vline(9, 8, 12, stl[5])
    c.vline(10, 8, 12, stl[3])
    c.hline(9, 16, 12, ink[0])
    c.hline(9, 16, 13, stl[5])
    c.hline(10, 16, 14, stl[3])
    # Pipe support bracket strapped to left side of tank
    c.rect(7, 18, 10, 20, cha[4])

    # Vertical transparent water-level sight glass on right front (x=32..34, y=19..36)
    c.rect(31, 18, 34, 37, ink[0])
    c.vline(32, 19, 24, ibu[5])
    c.vline(33, 19, 24, ibu[3])
    # Blue-teal water column inside sight tube (75% full!)
    c.vline(32, 24, 36, gls[5])
    c.vline(33, 24, 36, gls[3])
    c.px(32, 24, gls[6])

    # Front brass spigot tap & catch bucket on concrete pad
    c.rect(21, 35, 24, 38, ink[0])
    c.rect(22, 35, 23, 37, cha[5])
    c.hline(21, 24, 34, aka[5])  # small red tap handle
    # Small galvanized catch pail under spigot
    c.rect(20, 39, 25, 44, ink[0])
    c.hline(21, 24, 40, gls[4])
    c.rect(21, 41, 24, 43, stl[4])
    c.vline(21, 41, 43, stl[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-hyd-flt — 48x48px (3x3, Class A)
# 역삼투 정수 필터 탱크 — Twin blue-gray filtration cylinders connected by brass manifolds.
# ---------------------------------------------------------------------------
def make_hyd_flt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    til = R["tile"]
    blu = R["blue"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]
    gls = R["glass"]

    # Heavy steel skid mounting base (y=38..45)
    c.rect(4, 38, 43, 45, ink[0])
    c.rect(5, 39, 42, 41, stl[4])
    c.hline(5, 42, 39, stl[5])
    c.rect(5, 42, 42, 44, stl[2])
    for bx in (8, 18, 29, 39):
        c.px(bx, 43, stl[5])

    # Helper to draw a tall pressurized blue-gray RO vessel in 3/4 view
    def draw_vessel(cx_i: int, rx_i: int, y_top: int, y_bot: int) -> None:
        # Main vertical cylindrical wall
        for y in range(y_top, y_bot + 1):
            for x in range(cx_i - rx_i, cx_i + rx_i + 1):
                nx = (x - cx_i) / max(rx_i, 1)
                if abs(nx) >= 0.88:
                    col = ink[0]
                elif nx < -0.45:
                    col = til[4]
                elif nx < -0.05:
                    col = til[6]
                elif nx < 0.35:
                    col = blu[3]
                elif nx < 0.68:
                    col = til[2]
                else:
                    col = til[1]
                c.px(x, y, col)
        # Stainless clamp bands around cylinder
        for by in (y_top + 6, y_bot - 6):
            c.hline(cx_i - rx_i + 1, cx_i + rx_i - 1, by, stl[4])
            c.hline(cx_i - rx_i + 1, cx_i - 1, by, stl[6])
            c.hline(cx_i - rx_i + 1, cx_i + rx_i - 1, by + 1, ink[1])
        # 3/4 domed top cap plane
        c.ellipse(cx_i, y_top, rx_i, 3.0, ink[0])
        c.ellipse(cx_i, y_top, rx_i - 1, 2.2, til[5])
        c.ellipse(cx_i - 1, y_top - 0.3, rx_i - 2.5, 1.3, til[6])
        # Bottom flange collar on skid
        c.rect(cx_i - rx_i + 1, y_bot, cx_i + rx_i - 1, y_bot + 2, ink[0])
        c.hline(cx_i - rx_i + 2, cx_i + rx_i - 2, y_bot + 1, stl[3])

    # Left & Center-Right twin blue-gray RO tanks
    draw_vessel(13, 6, 13, 38)
    draw_vessel(28, 6, 13, 38)

    # White technical data decals on front of each cylinder
    for cx_d in (13, 28):
        c.rect(cx_d - 3, 23, cx_d + 2, 27, wht[4])
        c.hline(cx_d - 2, cx_d + 1, 24, blu[2])
        c.hline(cx_d - 2, cx_d, 26, red[3])

    # Brass manifold bridge connecting both cylinder heads across y=6..12
    # Vertical brass necks from domes
    for cx_n in (13, 28):
        c.rect(cx_n - 2, 7, cx_n + 2, 13, ink[0])
        c.vline(cx_n - 1, 8, 12, cha[6])
        c.vline(cx_n, 8, 12, cha[5])
        c.vline(cx_n + 1, 8, 12, cha[3])
    # Horizontal brass overhead manifold pipe
    c.rect(11, 6, 39, 9, ink[0])
    c.hline(12, 38, 7, cha[7])
    c.hline(12, 38, 8, cha[5])

    # Central circular pressure gauge dial above manifold (cx=21, cy=5)
    c.ellipse(21, 6, 3.4, 3.4, ink[0])
    c.ellipse(21, 6, 2.4, 2.4, wht[5])
    c.px(21, 6, red[3])
    c.px(22, 5, red[3])

    # Third auxiliary transparent pre-filter sediment housing on right (x=36..42, y=17..35)
    c.rect(36, 9, 41, 17, ink[0])
    c.rect(37, 10, 40, 16, blu[2])
    c.hline(37, 40, 10, blu[4])
    c.rect(36, 17, 41, 34, ink[0])
    for y in range(18, 34):
        c.px(37, y, gls[5])
        c.px(38, y, wht[4])  # white pleated sediment cartridge visible inside glass
        c.px(39, y, gls[4])
        c.px(40, y, gls[2])
    # Brass pipe down from pre-filter to skid outlet
    c.rect(37, 34, 40, 39, ink[0])
    c.vline(38, 34, 38, cha[6])
    c.vline(39, 34, 38, cha[4])

    # Lower brass cross-pipe & red quarter-turn shutoff valve in front
    c.rect(12, 33, 30, 36, ink[0])
    c.hline(13, 29, 34, cha[6])
    c.hline(13, 29, 35, cha[4])
    c.rect(19, 31, 23, 33, red[3])
    c.hline(19, 23, 31, red[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-hyd-cmp — 32x32px (2x2, Class C)
# 회전 퇴비 드럼통 — Horizontal mounted barrel composter on a welded iron stand.
# ---------------------------------------------------------------------------
def make_hyd_cmp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    soil = R["soil"]

    # Ground shadow & spilled dark compost crumbs under barrel
    c.rect(3, 27, 28, 29, ink[1])
    for sx, sy in ((12, 28), (15, 29), (18, 28), (21, 29), (16, 27)):
        c.px(sx, sy, soil[1])
        c.px(sx + 1, sy, soil[2])

    # Back leg of right A-frame stand
    c.line(25, 15, 28, 28, ink[0])
    c.line(25, 16, 27, 28, stl[2])

    # Horizontal 55-gallon barrel body in 3/4 view (x=6..26, y=6..21)
    # Barrel top-to-bottom curvature shading + vertical stiffening ribs
    for x in range(7, 26):
        is_rib = x in (11, 21)
        for y in range(6, 22):
            ny = (y - 13.5) / 7.5  # -1 (top) .. +1 (bottom)
            if y in (6, 21):
                col = ink[0]
            else:
                if ny < -0.55:
                    lvl = 5
                elif ny < -0.1:
                    lvl = 6
                elif ny < 0.35:
                    lvl = 4
                elif ny < 0.7:
                    lvl = 2
                else:
                    lvl = 1
                if is_rib:
                    lvl = min(7, lvl + 1) if ny < 0 else max(1, lvl - 1)
                col = mid[lvl]
            c.px(x, y, col)

    # Right curved end-cap edge
    c.ellipse(25, 13.5, 2.2, 7.5, ink[0])
    c.ellipse(24.5, 13.5, 1.5, 6.5, mid[3])

    # Left circular end-face visible in 3/4 perspective (cx=7, cy=13.5, rx=3, ry=7.5)
    c.ellipse(7, 13.5, 3.2, 7.6, ink[0])
    c.ellipse(7, 13.5, 2.2, 6.5, mos[3])
    c.ellipse(6.7, 13.0, 1.3, 4.5, mos[4])

    # Hinged loading hatch door on the upper-front plane of the barrel (x=13..19, y=8..15)
    c.frame(13, 8, 19, 15, ink[0])
    c.rect(14, 9, 18, 14, cha[3])
    c.hline(14, 18, 9, cha[5])
    # Steel hinges & latch handle
    c.px(14, 8, stl[5])
    c.px(18, 8, stl[5])
    c.rect(15, 14, 17, 15, stl[5])
    # Rust patches & aeration holes
    for hx in (10, 23):
        for hy in (10, 14, 17):
            c.px(hx, hy, ink[0])
    c.px(22, 12, cha[4])
    c.px(23, 13, cha[3])

    # Left & Right A-frame welded iron stands in foreground + bottom crossbar
    c.rect(4, 26, 27, 28, ink[0])
    c.hline(5, 26, 27, kur[4])
    # Left front A-frame + axle bearing
    c.line(6, 14, 3, 28, ink[0])
    c.line(7, 14, 4, 28, stl[4])
    c.line(7, 14, 10, 28, ink[0])
    c.line(6, 15, 9, 28, stl[3])
    # Right front support post
    c.line(25, 14, 23, 28, ink[0])
    c.line(26, 14, 24, 28, stl[3])

    # Hand-crank axle & wooden grip on left end
    c.rect(2, 12, 7, 15, ink[0])
    c.hline(3, 6, 13, stl[5])
    c.rect(1, 13, 3, 19, ink[0])
    c.vline(2, 14, 18, stl[4])
    c.rect(0, 17, 3, 20, ink[0])
    c.rect(1, 18, 2, 19, cha[6])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-hyd-sde — 48x32px (3x2, Class B)
# 모종 트레이 작업대 — Wooden bench lined with soil trays and small green sprouts.
# ---------------------------------------------------------------------------
def make_hyd_sde() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    soil = R["soil"]
    grn = R["green"]
    lwn = R["lawn"]
    cha = R["cha"]
    gls = R["glass"]

    # Floor contact shadow
    c.rect(3, 28, 44, 30, ink[1])

    # Back legs & lower storage slat shelf (y=21..28)
    for lx in (5, 40):
        c.rect(lx, 17, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 18, 27, wod[2])
    c.rect(5, 22, 42, 26, dwd[0])
    c.rect(6, 23, 41, 25, wod[3])
    c.hline(6, 41, 23, flw[3])
    # Stacked terracotta pots & soil bag on lower shelf
    c.rect(10, 19, 15, 24, dwd[0])
    c.rect(11, 20, 14, 23, cha[5])
    c.hline(11, 14, 20, cha[6])
    c.rect(16, 20, 20, 24, dwd[0])
    c.rect(17, 21, 19, 23, cha[4])
    c.rect(26, 20, 36, 24, dwd[0])
    c.rect(27, 21, 35, 23, soil[3])
    c.hline(28, 34, 21, soil[4])

    # Front sturdy timber legs
    for lx in (3, 42):
        c.rect(lx, 16, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 17, 28, ced[4])
        c.vline(lx + 2, 17, 28, wod[3])

    # Wooden bench tabletop: distinct 3/4 top plane (y=5..15) + front apron (y=16..19)
    c.rect(2, 5, 45, 19, dwd[0])
    c.rect(3, 6, 44, 15, flw[4])
    c.hline(3, 44, 6, ced[5])
    c.vline(3, 6, 15, ced[5])
    # Horizontal plank seams on top plane
    c.hline(3, 44, 9, wod[3])
    c.hline(3, 44, 12, wod[3])
    # Front vertical apron skirt
    c.rect(3, 16, 44, 18, wod[3])
    c.hline(3, 44, 16, flw[3])
    c.hline(3, 44, 18, wod[1])

    # Three black plastic seedling cell-trays on top plane (x=5..15, 17..27, 29..38)
    for tx in (5, 17, 29):
        c.rect(tx, 4, tx + 10, 14, ink[0])
        c.rect(tx + 1, 5, tx + 9, 12, kur[3])
        c.hline(tx + 1, tx + 9, 13, kur[1])  # front lip of tray
        # 3x2 grid of dark soil cells with tiny bright green cotyledon sprouts!
        for cy_i in (6, 10):
            for cx_i in (tx + 2, tx + 5, tx + 8):
                c.rect(cx_i - 1, cy_i, cx_i, cy_i + 1, soil[1])
                c.px(cx_i - 1, cy_i - 1, lwn[4])
                c.px(cx_i, cy_i - 1, grn[5])
                if (cx_i + cy_i) % 2 == 0:
                    c.px(cx_i, cy_i - 2, grn[4])

    # Small blue-glass spray mister bottle & hand trowel on right end of bench (x=40..44)
    c.rect(40, 7, 43, 13, ink[0])
    c.rect(41, 9, 42, 12, gls[5])
    c.px(41, 8, R["white"][5])
    c.px(40, 8, R["red"][4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-hyd-pmp — 48x32px (3x2, Class B)
# 양수 펌프 매니폴드 — Cast-iron electric water pump with red valve wheel and pipes.
# ---------------------------------------------------------------------------
def make_hyd_pmp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    con = R["concrete"]
    red = R["red"]
    cha = R["cha"]
    wht = R["white"]

    # Bolted concrete & steel skid plinth (y=23..30)
    c.rect(3, 23, 44, 30, ink[0])
    c.rect(4, 24, 43, 26, con[4])
    c.hline(4, 43, 24, con[5])
    c.rect(4, 27, 43, 29, con[2])
    for bx in (7, 17, 30, 40):
        c.rect(bx, 25, bx + 1, 26, stl[2])
        c.px(bx, 25, stl[5])

    # Left: Finned cast-iron electric motor block (x=5..20, y=12..24)
    c.rect(5, 12, 20, 24, ink[0])
    c.rect(6, 13, 19, 23, til[2])
    # Top plane of motor with cooling ribs & electrical junction box
    c.rect(6, 13, 19, 16, til[4])
    c.hline(6, 19, 13, til[5])
    for ry in (15, 17, 19, 21):
        c.hline(7, 18, ry, til[4] if ry < 18 else til[3])
        c.hline(7, 18, ry + 1, til[1])
    # Left fan cowling end-cap
    c.ellipse(6, 18, 2.0, 5.5, ink[0])
    c.ellipse(6, 18, 1.2, 4.5, ibu[4])
    # Motor top junction box
    c.rect(10, 9, 16, 13, ink[0])
    c.rect(11, 10, 15, 12, stl[4])
    c.hline(11, 15, 10, stl[5])
    c.px(13, 11, cha[5])

    # Center: Drive shaft coupling guard (x=20..25, y=16..23)
    c.rect(20, 16, 25, 23, ink[0])
    c.rect(21, 17, 24, 19, cha[5])
    c.rect(21, 20, 24, 22, cha[3])

    # Right: Cast-iron centrifugal volute pump casing & pipe manifold (x=25..38, y=11..24)
    c.ellipse(31, 18, 6.2, 6.2, ink[0])
    c.ellipse(31, 18, 5.2, 5.2, ibu[3])
    c.ellipse(30.5, 17, 3.8, 3.8, ibu[5])
    c.ellipse(31, 18, 2.0, 2.0, stl[2])

    # Horizontal suction intake pipe extending right (x=35..45, y=16..21)
    c.rect(35, 16, 45, 21, ink[0])
    c.hline(36, 44, 17, stl[5])
    c.hline(36, 44, 18, stl[4])
    c.hline(36, 44, 19, stl[2])
    c.hline(36, 44, 20, stl[1])
    # Bolted pipe flange at right end
    c.rect(43, 14, 46, 23, ink[0])
    c.vline(44, 15, 22, stl[5])
    c.vline(45, 15, 22, stl[3])

    # Overhead discharge manifold pipe & brass pressure gauge (y=5..13)
    c.rect(28, 6, 34, 13, ink[0])
    c.vline(29, 7, 12, stl[5])
    c.vline(30, 7, 12, stl[4])
    c.vline(31, 7, 12, stl[3])
    c.vline(32, 7, 12, stl[2])
    # Horizontal top manifold header going left & right
    c.rect(22, 4, 42, 8, ink[0])
    c.hline(23, 41, 5, stl[5])
    c.hline(23, 41, 6, stl[4])
    c.hline(23, 41, 7, stl[2])
    # Brass gauge on left end of top manifold
    c.ellipse(22, 5, 2.8, 2.8, ink[0])
    c.ellipse(22, 5, 1.8, 1.8, wht[5])
    c.px(22, 5, red[3])

    # Prominent 3/4 circular RED cast-iron valve wheel on front-top of manifold (cx=35, cy=5)
    c.ellipse(35, 5, 4.4, 3.4, ink[0])
    c.ellipse(35, 5, 3.4, 2.4, red[3])
    c.ellipse(35, 4.7, 2.6, 1.6, red[5])
    c.ellipse(35, 5, 1.4, 0.9, ink[0])
    c.px(35, 5, cha[6])  # brass center nut

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-hyd-hos — 32x32px (2x2, Class C)
# 고무 호스 릴 거치대 — Steel reel cart wound with patched green irrigation hose.
# ---------------------------------------------------------------------------
def make_hyd_hos() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    fol = R["foliage"]
    aka = R["aka"]
    cha = R["cha"]

    # Ground shadow & trailing front hose end with brass nozzle
    c.rect(4, 26, 27, 29, ink[1])
    # Trailing green hose curve on floor in front (y=26..30)
    c.rect(10, 27, 24, 30, ink[0])
    c.hline(11, 23, 28, grn[4])
    c.hline(11, 23, 29, fol[2])
    # Brass spray nozzle tip
    c.rect(23, 27, 27, 30, ink[0])
    c.hline(24, 26, 28, cha[7])
    c.hline(24, 25, 29, cha[5])

    # Tubular steel push-handle frame rising at back (x=7..24, y=2..14)
    c.rect(7, 2, 24, 5, ink[0])
    c.hline(8, 23, 3, stl[5])
    c.hline(8, 23, 4, aka[4])  # red/orange rubber grip wrap in center
    c.hline(11, 20, 3, aka[5])
    for sx in (7, 22):
        c.rect(sx, 4, sx + 2, 26, ink[0])
        c.vline(sx + 1, 5, 25, stl[4])

    # Left & right circular steel reel flanges + wound coils of green hose (y=8..23)
    # Coiled green hose drum (x=9..22, y=8..23) — 5 distinct vertical hose wraps
    c.rect(9, 8, 22, 23, ink[0])
    coil_xs = [10, 12, 15, 18, 20]
    for idx_c, cx_h in enumerate(coil_xs):
        w_c = 2 if idx_c in (0, 4) else 3
        for dx in range(w_c):
            hx = cx_h + dx
            for hy in range(9, 23):
                if hy < 12:
                    col = grn[5] if dx == 0 else grn[4]
                elif hy < 18:
                    col = grn[4] if dx == 0 else grn[3]
                else:
                    col = fol[2] if dx > 0 else grn[2]
                c.px(hx, hy, col)
        # Groove shadow between hose coils
        if cx_h + w_c < 22:
            c.vline(cx_h + w_c, 9, 22, fol[0])

    # Duct-tape / orange rubber patches wrapped around two coils!
    c.rect(12, 12, 14, 15, aka[5])
    c.hline(12, 14, 12, aka[6])
    c.rect(18, 16, 20, 18, cha[5])

    # Left reel side disc & crank handle in 3/4 view
    c.ellipse(8, 15.5, 2.5, 7.5, ink[0])
    c.ellipse(8, 15.5, 1.6, 6.5, stl[4])
    c.ellipse(23, 15.5, 2.2, 7.5, ink[0])
    c.ellipse(23, 15.5, 1.3, 6.5, stl[3])

    # Right hand-crank arm
    c.rect(24, 14, 29, 17, ink[0])
    c.hline(25, 28, 15, stl[5])
    c.rect(27, 16, 30, 20, ink[0])
    c.rect(28, 17, 29, 19, cha[5])

    # Two solid rubber cart wheels at bottom left & right (y=21..28)
    for wx in (6, 23):
        c.ellipse(wx, 24.5, 3.0, 3.8, ink[0])
        c.ellipse(wx, 24.5, 2.0, 2.8, kur[2])
        c.px(wx, 24, stl[5])
        c.px(wx, 25, stl[3])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-hyd-can — 32x32px (2x2, Class C)
# 물뿌리개·비료 상자 — Crate with galvanized watering cans and burlap fertilizer sacks.
# ---------------------------------------------------------------------------
def make_hyd_can() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ert = R["earth"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]

    # Ground contact shadow
    c.rect(2, 27, 29, 29, ink[1])

    # Back-left: Slatted wooden supply crate (x=2..17, y=7..24) in 3/4 view
    c.rect(2, 7, 17, 24, dwd[0])
    # Top plane of crate (open top showing small green bottle & soil packets)
    c.rect(3, 8, 16, 13, ced[4])
    c.hline(3, 16, 8, ced[5])
    c.rect(5, 9, 14, 12, wod[1])
    c.rect(6, 7, 9, 11, grn[3])
    c.px(7, 7, grn[5])
    c.rect(11, 9, 14, 11, cha[5])
    # Crate front slatted planks
    c.rect(3, 14, 16, 23, wod[4])
    c.hline(3, 16, 14, ced[4])
    c.hline(3, 16, 17, dwd[1])
    c.hline(3, 16, 20, dwd[1])
    c.vline(4, 14, 23, ced[4])
    c.vline(15, 14, 23, wod[3])

    # Right: Plump tied burlap fertilizer sack leaning against crate (x=15..29, y=9..28)
    # Tied sack neck knot at top (x=19..25, y=7..11)
    c.ellipse(22, 9, 3.2, 2.2, ink[0])
    c.ellipse(22, 8.5, 2.3, 1.4, yel[4])
    c.hline(20, 24, 11, red[3])  # red twine tie!
    # Plump sack body
    c.ellipse(22, 19.5, 7.2, 8.8, ink[0])
    for sy in range(12, 28):
        for sx in range(16, 29):
            dx = (sx - 22.0) / 6.2
            dy = (sy - 19.5) / 7.8
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.45:
                    col = yel[4]
                elif dx + dy < 0.25:
                    col = yel[3] if (sx + sy) % 3 != 0 else ert[3]
                else:
                    col = yel[2] if (sx + sy) % 2 == 0 else yel[1]
                c.px(sx, sy, col)
    # Stenciled green leaf/band emblem on burlap sack front
    c.hline(18, 26, 18, grn[2])
    c.hline(19, 25, 19, grn[3])
    c.px(22, 17, grn[4])
    c.px(21, 20, red[3])
    c.px(23, 20, red[3])

    # Foreground-left: Classic galvanized steel watering can (x=3..20, y=15..29)
    # Top arched carry handle & rear D-handle
    c.ellipse(9, 17, 4.2, 3.2, ink[0])
    c.ellipse(9, 17, 3.0, 2.0, None)
    c.hline(7, 11, 14, stl[5])
    # Re-restore crate pixels inside handle hole
    c.rect(7, 15, 11, 18, wod[3])
    c.hline(7, 11, 17, dwd[1])
    # Rear loop handle on left
    c.rect(2, 19, 5, 25, ink[0])
    c.px(3, 20, stl[5])
    c.vline(3, 21, 24, stl[4])

    # Cylindrical galvanized can body (x=4..14, y=18..29)
    c.rect(4, 18, 14, 29, ink[0])
    for y in range(19, 29):
        c.px(5, y, ibu[4])
        c.px(6, y, stl[6])
        c.px(7, y, stl[5])
        c.px(8, y, ibu[5])
        c.px(9, y, ibu[4])
        c.px(10, y, ibu[3])
        c.px(11, y, ibu[2])
        c.px(12, y, ibu[2])
        c.px(13, y, ibu[1])
    # Elliptical 3/4 top opening of watering can showing half-shield & water
    c.ellipse(9, 18.5, 5.0, 2.2, ink[0])
    c.ellipse(9, 18.5, 4.0, 1.4, stl[5])
    c.rect(9, 18, 12, 19, gls[3])

    # Angled watering spout extending up-right to a brass sprinkler rose!
    c.line(13, 25, 19, 18, ink[0])
    c.line(13, 27, 20, 19, ink[0])
    c.line(14, 25, 19, 19, stl[5])
    c.line(14, 26, 19, 20, ibu[3])
    # Brass perforated sprinkler rose head at (20, 18)
    c.ellipse(20, 18, 2.3, 2.5, ink[0])
    c.ellipse(20, 18, 1.5, 1.7, cha[6])
    c.px(21, 18, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-hyd-wet — 48x32px (3x2, Class D, decal=True)
# 습기 찬 배수 바닥 격자 — Damp rusted floor drain grate decal with mossy edge.
# ---------------------------------------------------------------------------
def make_hyd_wet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    cha = R["cha"]
    gls = R["glass"]
    mos = R["moss"]
    fol = R["foliage"]

    # Organic damp concrete & puddle apron footprint (ground-flush, NO box border)
    for y in range(2, 30):
        for x in range(3, 45):
            dx = (x - 23.5) / 20.5
            dy = (y - 15.5) / 13.5
            wobble = 0.08 * math.sin(x * 0.7 + y * 0.5) + 0.06 * math.cos(x * 0.4 - y * 0.9)
            dist = dx * dx + dy * dy + wobble
            if dist <= 0.95:
                if dist > 0.76:
                    col = pav[2] if (x + y) % 2 == 0 else pav[1]
                elif dist > 0.52:
                    col = asp[2] if (x * 3 + y) % 4 != 0 else cha[2]
                else:
                    col = asp[1]
                c.px(x, y, col)

    # Sunken rusted steel drain frame flush with floor (x=11..36, y=7..24)
    c.rect(11, 7, 36, 24, asp[0])
    c.frame(11, 7, 36, 24, cha[2])
    c.hline(12, 35, 24, stl[3])  # inner bottom edge catching top-left light
    c.vline(36, 8, 23, stl[3])
    c.frame(12, 8, 35, 23, stl[2])

    # Dark standing water visible inside drain sump
    c.rect(13, 9, 34, 22, gls[0])
    # Subtle water sheen streaks inside sump
    c.hline(15, 22, 12, gls[2])
    c.hline(25, 31, 18, gls[2])
    c.px(17, 12, gls[4])
    c.px(28, 18, gls[3])

    # Rusted iron drain grate bars running vertically across sump
    for gx in range(15, 34, 3):
        c.vline(gx, 9, 22, stl[3])
        c.vline(gx + 1, 9, 22, asp[0])
        # Rust corrosion spots on bars
        if gx % 2 == 1:
            c.px(gx, 11 + (gx % 5), cha[4])
            c.px(gx, 17 - (gx % 4), cha[3])
        else:
            c.px(gx, 9, stl[4])
            c.px(gx, 15, stl[4])
    # Center horizontal tie bar across grate
    c.hline(13, 34, 15, cha[3])
    c.hline(13, 34, 16, asp[0])

    # Creeping damp moss tufts around grate corners and concrete cracks
    moss_clusters = [
        (10, 7), (11, 6), (12, 7), (9, 8),
        (35, 7), (36, 8), (37, 9),
        (10, 23), (11, 24), (13, 25), (14, 24),
        (33, 24), (35, 24), (36, 23), (34, 25),
        (21, 6), (22, 7), (27, 24),
    ]
    for mx, my in moss_clusters:
        c.px(mx, my, mos[2])
        if (mx + my) % 2 == 0:
            c.px(mx, my - 1, mos[3])
        else:
            c.px(mx + 1, my, fol[3])

    # Shallow wet puddle glints on concrete outside grate
    for wx, wy in ((7, 14), (8, 15), (39, 16), (40, 17), (20, 26), (21, 26)):
        c.px(wx, wy, gls[2])
    c.px(8, 14, gls[4])
    c.px(39, 16, gls[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-hyd-rck", 4, 3, "Class A", make_hyd_rck),
    ("wl-w01-hyd-lmp", 3, 3, "Class A", make_hyd_lmp),
    ("wl-w01-hyd-cis", 3, 3, "Class A", make_hyd_cis),
    ("wl-w01-hyd-flt", 3, 3, "Class A", make_hyd_flt),
    ("wl-w01-hyd-cmp", 2, 2, "Class C", make_hyd_cmp),
    ("wl-w01-hyd-sde", 3, 2, "Class B", make_hyd_sde),
    ("wl-w01-hyd-pmp", 3, 2, "Class B", make_hyd_pmp),
    ("wl-w01-hyd-hos", 2, 2, "Class C", make_hyd_hos),
    ("wl-w01-hyd-can", 2, 2, "Class C", make_hyd_can),
    ("wl-w01-hyd-wet", 3, 2, "Class D (decal)", make_hyd_wet),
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
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b07 Hydroponics & Water Plant (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w01-", "")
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
