#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b09.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b09
Title: 객잔 밖 거리·성문 검문·방범 초소 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def auto_outline_mask(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Outline any opaque pixel bordering transparent space inside bounding box."""
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w02-st-bar — 48x32px (3x2, Class A)
# 성문 검문 나무 거마(바리케이드)·창 — Spiked timber cheval-de-frise street
# barricade flanked by guard halberds.
# ---------------------------------------------------------------------------
def make_st_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    red = R["red"]
    org = R["orange"]
    aka = R["aka"]

    # Ground contact shadows beneath barricade legs & halberd stone bases
    c.ellipse(23.5, 28.0, 15.5, 2.4, kur[0])
    c.ellipse(5.5, 29.0, 4.2, 1.8, kur[0])
    c.ellipse(42.0, 29.0, 4.2, 1.8, kur[0])
    c.hline(10, 37, 29, kur[1])

    # --- Rear-pointing diagonal stakes (behind central beam, y=9..27) ---
    rear_stakes = [13, 18, 23, 28, 33]
    for sx in rear_stakes:
        # Upper-back pointed end (y=8..16)
        c.line(sx - 2, 9, sx + 1, 16, dwd[0])
        c.line(sx - 1, 9, sx + 2, 16, dwd[0])
        c.line(sx - 1, 10, sx + 1, 16, wod[3])
        c.px(sx - 2, 8, stl[3])
        c.px(sx - 2, 9, ced[5])
        c.px(sx - 1, 9, ced[4])
        # Lower-front foot resting on ground (y=19..27)
        c.line(sx + 1, 19, sx + 4, 27, dwd[0])
        c.line(sx + 2, 19, sx + 5, 27, dwd[0])
        c.line(sx + 2, 20, sx + 4, 26, cha[3])
        c.px(sx + 4, 27, dwd[1])

    # --- Heavy X-frame end legs at left (x=10..15) and right (x=32..37) ---
    for lx in (11, 33):
        # Back-to-front support leg
        c.line(lx + 3, 12, lx - 2, 28, dwd[0])
        c.line(lx + 5, 12, lx, 28, dwd[0])
        c.line(lx + 4, 12, lx - 1, 27, cha[4])
        # Front-to-back support leg
        c.line(lx - 2, 12, lx + 3, 28, dwd[0])
        c.line(lx, 12, lx + 5, 28, dwd[0])
        c.line(lx - 1, 12, lx + 4, 27, cha[5])

    # Lower horizontal stretcher tie bar for structural solidity
    c.rect(11, 23, 36, 25, dwd[0])
    c.hline(12, 35, 24, wod[3])

    # --- Central Spanning Hardwood Spine Beam (x=9..38, y=15..20) ---
    c.rect(9, 15, 38, 20, dwd[0])
    # 3/4 Top plane of spine beam (y=16..17)
    c.hline(10, 37, 16, cha[6])
    c.hline(10, 37, 17, cha[5])
    # Front face of spine beam (y=18..19)
    c.hline(10, 37, 18, cha[3])
    c.hline(10, 37, 19, cha[2])
    # Left 3/4 end-grain cap (x=9..11)
    c.rect(9, 16, 10, 19, dwd[0])
    c.px(10, 16, ced[5])
    c.px(10, 17, ced[4])
    c.px(10, 18, cha[3])
    # Right end cap
    c.px(37, 16, cha[4])
    c.px(37, 18, dwd[2])

    # Crimson checkpoint warning bands & forged iron collars on spine beam
    for bx in (12, 23, 34):
        c.rect(bx, 15, bx + 2, 20, kur[0])
        c.hline(bx, bx + 2, 16, stl[4])
        c.px(bx + 1, 16, stl[5])
        c.hline(bx, bx + 2, 17, stl[3])
        c.hline(bx, bx + 2, 18, kur[2])
        c.px(bx + 1, 18, org[4])  # brass rivet
    for rx in (16, 20, 27, 31):
        c.vline(rx, 16, 17, red[3])
        c.vline(rx, 18, 19, red[1])

    # --- Forward-jutting Sharpened Stakes (cheval-de-frise spikes, 3/4 front) ---
    front_stakes = [14, 19, 24, 29, 34]
    for sx in front_stakes:
        # Lower rear butt extending down-back (y=20..27)
        c.line(sx - 2, 20, sx - 4, 27, dwd[0])
        c.line(sx, 20, sx - 2, 27, dwd[0])
        c.line(sx - 1, 20, sx - 3, 26, wod[2])
        # Rope lashing over central beam
        c.rect(sx - 1, 16, sx + 1, 19, cha[6])
        c.px(sx, 18, cha[4])
        c.px(sx - 1, 19, cha[3])
        # Upper-forward projecting spike (y=7..16)
        c.line(sx - 1, 16, sx + 2, 8, dwd[0])
        c.line(sx + 1, 16, sx + 4, 8, dwd[0])
        c.line(sx, 16, sx + 3, 8, cha[5])
        c.line(sx, 15, sx + 2, 9, cha[6])
        # Freshly shaved pale wood bevel + iron-tipped point
        c.px(sx + 3, 8, ced[5])
        c.px(sx + 3, 7, ced[6])
        c.px(sx + 4, 7, dwd[0])
        c.px(sx + 4, 6, stl[5])
        c.px(sx + 3, 6, stl[6])

    # Central crimson checkpoint command seal plaque hung on middle of beam
    c.rect(21, 18, 26, 25, dwd[0])
    c.rect(22, 19, 25, 24, red[2])
    c.hline(22, 25, 19, red[3])
    c.px(23, 21, org[5])
    c.px(24, 22, org[4])
    c.px(23, 23, org[4])

    # --- Flanking Guard Halberds (극/창) in Carved Stone Sockets ---
    for hx, crescent_dir in ((5, -1), (42, 1)):
        # Heavy carved stone socket block (y=24..29)
        c.rect(hx - 3, 24, hx + 3, 29, stn[0])
        c.px(hx - 3, 24, None)
        c.px(hx + 3, 24, None)
        # 3/4 top face of socket stone
        c.hline(hx - 2, hx + 2, 25, stn[5])
        c.px(hx - 2, 25, stn[6])
        c.hline(hx - 2, hx + 2, 26, stn[4])
        # Front stone face
        c.rect(hx - 2, 27, hx + 2, 28, stn[2])
        c.px(hx - 2, 27, stn[3])

        # Vertical red-lacquered halberd pole (y=9..25)
        c.vline(hx - 1, 9, 25, dwd[0])
        c.vline(hx + 1, 9, 25, dwd[0])
        c.vline(hx, 9, 25, aka[3])
        for gy in range(11, 25, 4):
            c.px(hx, gy, aka[5])

        # Brass collar & fluttering crimson horsehair tassel (y=9..15)
        c.rect(hx - 1, 9, hx + 1, 10, org[4])
        c.px(hx, 9, org[5])
        td = crescent_dir
        c.px(hx + td, 10, red[3])
        c.px(hx + td, 11, red[4])
        c.px(hx + td * 2, 11, red[2])
        c.px(hx + td * 2, 12, red[3])
        c.px(hx + td * 2, 13, red[1])
        c.px(hx + td, 12, red[2])

        # Gleaming steel spearhead (y=1..8)
        c.vline(hx, 1, 8, stl[5])
        c.vline(hx - 1, 3, 8, kur[1])
        c.vline(hx + 1, 3, 8, kur[1])
        c.px(hx, 2, R["white"][6])
        c.px(hx, 3, stl[6])
        c.px(hx - 1, 5, stl[4])
        c.px(hx + 1, 5, stl[2])
        c.px(hx, 1, kur[1])
        c.px(hx, 2, R["white"][6])

        # Crescent moon axe-blade (월아극) on outer side (y=4..9)
        cx0 = hx + crescent_dir * 2
        cx1 = hx + crescent_dir * 3
        c.vline(cx0, 5, 8, stl[4])
        c.px(hx + crescent_dir, 6, org[3])  # cross-mount
        c.px(cx1, 4, stl[6])
        c.px(cx1, 5, R["white"][5])
        c.px(cx1, 6, stl[5])
        c.px(cx1, 7, stl[5])
        c.px(cx1, 8, stl[6])
        c.px(cx0, 4, kur[1])
        c.px(cx0, 9, kur[1])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-st-arch — 64x48px (4x3, Class A)
# 저잣거리 홍등 줄 매단 나무 가로 아치 — Spanning timber street beam strung
# with five glowing vermilion festival lanterns.
# ---------------------------------------------------------------------------
def make_st_arch() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    kaw = R["kawara"]
    stn = R["stone"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadows ONLY under left & right pillar bases (open street center)
    c.ellipse(8.0, 44.5, 6.8, 2.5, kur[0])
    c.ellipse(55.5, 44.5, 6.8, 2.5, kur[0])

    # --- Left & Right Carved Stone Drum Plinths (주춧돌) + Side Struts ---
    for px0, is_left in ((5, True), (54, False)):
        # Stone plinth base (x=px0-3 .. px0+7, y=38..45)
        bx0 = px0 - 3
        bx1 = px0 + 7
        c.rect(bx0, 39, bx1, 45, stn[0])
        c.px(bx0, 39, None)
        c.px(bx1, 39, None)
        c.px(bx0, 45, None)
        c.px(bx1, 45, None)
        # 3/4 Top stone platform (y=39..41)
        c.hline(bx0 + 1, bx1 - 1, 39, stn[5])
        c.hline(bx0 + 1, bx1 - 1, 40, stn[4])
        c.px(bx0 + 1, 39, stn[6])
        c.px(bx0 + 2, 39, stn[6])
        # Front carved relief stone face (y=41..44)
        c.rect(bx0 + 1, 41, bx1 - 1, 44, stn[2])
        c.hline(bx0 + 2, bx1 - 2, 41, stn[3])
        c.rect(bx0 + 3, 42, bx1 - 3, 43, stn[1])
        c.px(bx0 + 3, 42, stn[3])

        # Slanted wooden buttress brace on outer side (y=26..39)
        if is_left:
            c.line(3, 39, 5, 25, dwd[0])
            c.line(4, 39, 6, 25, aka[3])
            c.line(2, 39, 5, 26, dwd[0])
        else:
            c.line(60, 39, 58, 25, dwd[0])
            c.line(59, 39, 57, 25, aka[2])
            c.line(61, 39, 58, 26, dwd[0])

        # Main vertical lacquered timber pillar (x=px0..px0+4, y=10..40)
        c.rect(px0, 10, px0 + 4, 40, dwd[0])
        for y in range(11, 40):
            c.px(px0 + 1, y, aka[4])
            c.px(px0 + 2, y, aka[3])
            c.px(px0 + 3, y, aka[1])
        # Gold/iron pillar bands near base and top
        for by in (14, 36):
            c.hline(px0 + 1, px0 + 3, by, org[4])
            c.px(px0 + 1, by, org[5])

        # Inner Dougong corbel bracket (공포) supporting main beam (y=11..18)
        if is_left:
            c.rect(px0 + 4, 11, px0 + 9, 14, dwd[0])
            c.hline(px0 + 5, px0 + 8, 12, cha[5])
            c.hline(px0 + 5, px0 + 8, 13, cha[3])
            c.rect(px0 + 4, 14, px0 + 7, 16, dwd[0])
            c.hline(px0 + 5, px0 + 6, 15, aka[4])
        else:
            c.rect(px0 - 5, 11, px0, 14, dwd[0])
            c.hline(px0 - 4, px0 - 1, 12, cha[5])
            c.hline(px0 - 4, px0 - 1, 13, cha[3])
            c.rect(px0 - 3, 14, px0, 16, dwd[0])
            c.hline(px0 - 2, px0 - 1, 15, aka[3])

    # --- Spanning Main Timber Crossbeam & Tie-Beam (x=3..60, y=8..13) ---
    c.rect(3, 8, 60, 13, dwd[0])
    # Top highlight strip under eaves
    c.hline(4, 59, 9, aka[4])
    # Front beam face with carved lattice rhythm
    c.hline(4, 59, 10, aka[3])
    c.hline(4, 59, 11, aka[2])
    c.hline(4, 59, 12, dwd[1])
    for gx in range(8, 56, 4):
        c.px(gx, 10, org[4])
        c.px(gx + 1, 11, aka[4])

    # --- Curved Kawara Blue-Grey Tiled Canopy Roof Cap (x=0..63, y=1..9) ---
    # Main tiled roof slope (y=3..8, x=2..61)
    c.rect(2, 3, 61, 8, kaw[0])
    # Upturned flying eaves corners at x=0..3 and x=60..63
    c.rect(0, 2, 3, 6, kaw[0])
    c.px(0, 1, kaw[1])
    c.px(1, 2, kaw[6])
    c.px(2, 3, kaw[5])
    c.rect(60, 2, 63, 6, kaw[0])
    c.px(63, 1, kaw[1])
    c.px(62, 2, kaw[5])
    c.px(61, 3, kaw[4])

    # Main roof ridge (용마루) at y=2..3
    c.rect(4, 2, 59, 3, kaw[1])
    c.hline(5, 58, 2, kaw[6])
    c.hline(5, 58, 3, kaw[4])
    # Ornamental ridge end finials (망와)
    for fx in (4, 59):
        c.rect(fx, 1, fx + (1 if fx == 4 else -1), 3, kaw[2])
        c.px(fx, 1, kaw[7])

    # Vertical corrugated tile ribs (기와 골, y=4..7)
    for tx in range(3, 61):
        if tx % 3 == 0:
            c.px(tx, 4, kaw[5])
            c.px(tx, 5, kaw[4])
            c.px(tx, 6, kaw[3])
            c.px(tx, 7, kaw[5])  # drip-tile tip (막새)
        elif tx % 3 == 1:
            c.px(tx, 4, kaw[3])
            c.px(tx, 5, kaw[2])
            c.px(tx, 6, kaw[1])
            c.px(tx, 7, kaw[2])
        else:
            c.px(tx, 4, kaw[2])
            c.px(tx, 5, kaw[1])
            c.px(tx, 6, kaw[0])
            c.px(tx, 7, kaw[1])

    # Exposed rafter tails (서까래) under eaves at y=8
    for rx in range(5, 59, 3):
        c.px(rx, 8, cha[6])
        c.px(rx + 1, 8, cha[4])

    # Central Carved Street Gate Plaque (현판, x=25..38, y=7..13)
    c.rect(25, 7, 38, 13, dwd[0])
    c.frame(26, 8, 37, 12, org[3])
    c.hline(26, 37, 8, org[5])
    c.rect(27, 9, 36, 11, dwd[1])
    # Gold calligraphic glyphs (3 characters)
    for gx in (28, 31, 34):
        c.px(gx, 9, org[5])
        c.px(gx + 1, 10, org[4])
        c.px(gx, 11, org[4])

    # --- Catenary Red-Silk Festoon Cord across the span ---
    def cord_y(x: int) -> int:
        t = (x - 31.5) / 23.0
        return int(round(16.5 - 3.5 * (t * t)))

    for x in range(10, 54):
        cy = cord_y(x)
        c.px(x, cy, red[1])
        if x % 2 == 0:
            c.px(x, cy - 1, cha[4])

    # --- Five Glowing Vermilion Festival Lanterns (홍등 5개) ---
    lantern_specs = [
        (14, 15, 3, 4),   # 1. far-left
        (22, 17, 3, 4),   # 2. mid-left
        (31, 18, 4, 5),   # 3. central large lantern
        (41, 17, 3, 4),   # 4. mid-right
        (49, 15, 3, 4),   # 5. far-right
    ]
    for lcx, top_y, rx, ry in lantern_specs:
        # Hanging string from beam/cord
        c.vline(lcx, 13, top_y, dwd[1])
        cy = top_y + ry + 1
        # Outer dark crimson outline ellipse
        c.ellipse(lcx + 0.5, cy, rx + 1.0, ry + 0.8, red[0])
        # Main glowing vermilion silk body
        c.ellipse(lcx + 0.5, cy, rx + 0.1, ry, red[2])
        c.ellipse(lcx + 0.2, cy - 0.3, rx - 0.7, ry - 0.8, red[3])
        # Warm inner candle glow (orange -> cream)
        c.ellipse(lcx + 0.2, cy - 0.2, max(1.3, rx - 1.5), max(1.5, ry - 1.7), org[4])
        c.px(lcx, int(cy), org[5])
        c.px(lcx, int(cy) - 1, crm[6])
        if rx >= 4:
            c.px(lcx + 1, int(cy), org[5])
            c.px(lcx + 1, int(cy) - 1, org[5])
        # Subtle horizontal silk rib line
        c.hline(lcx - rx + 1, lcx + rx, int(cy) + 1, red[2])
        c.px(lcx, int(cy) + 1, org[4])

        # Top & bottom lacquered wood/gold rims
        c.rect(lcx - 1, top_y, lcx + 2, top_y + 1, dwd[0])
        c.hline(lcx, lcx + 1, top_y, org[4])
        bot_y = int(cy + ry)
        c.rect(lcx - 1, bot_y, lcx + 2, bot_y + 1, dwd[0])
        c.hline(lcx, lcx + 1, bot_y, org[4])

        # Hanging gold bead & crimson silk tassel
        c.px(lcx, bot_y + 2, org[5])
        c.vline(lcx, bot_y + 3, bot_y + 5, red[3])
        c.vline(lcx + 1, bot_y + 3, bot_y + 4, red[2])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-st-well — 48x48px (3x3, Class A)
# 마을 광장 팔각 돌우물·나무 지붕 — Carved octagonal granite village well
# under a curved tiled wooden roof with bucket.
# ---------------------------------------------------------------------------
def make_st_well() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    mos = R["moss"]
    gls = R["glass"]
    ink = R["ink"]
    dwd = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]

    # Ground contact shadow around octagonal stone apron
    c.ellipse(23.5, 43.0, 20.5, 4.2, kur[0])

    # --- Octagonal Granite Apron Step Base (x=4..43, y=38..46) ---
    apron_pts = [
        (13, 37), (34, 37),
        (42, 40), (42, 43),
        (34, 46), (13, 46),
        (5, 43), (5, 40),
    ]
    c.poly(apron_pts, flg[0])
    inner_apron = [
        (13, 38), (34, 38),
        (41, 40), (41, 42),
        (34, 45), (13, 45),
        (6, 42), (6, 40),
    ]
    c.poly(inner_apron, flg[3])
    # Front vertical edge of flagstone step (y=44..45)
    c.hline(13, 34, 45, flg[1])
    c.hline(7, 12, 43, flg[2])
    c.hline(35, 40, 43, flg[1])
    # Radial mortar lines & damp water splash around right side
    c.line(16, 42, 13, 45, flg[1])
    c.line(31, 42, 34, 45, flg[1])
    c.ellipse(36.0, 42.5, 4.0, 1.5, pav[1])  # spilled water dampness

    # --- Carved Octagonal Granite Well Curb (팔각 우물 난간, x=9..38, y=27..43) ---
    # 1) Front vertical faces of octagon (3 visible panels: left angled, center flat, right angled)
    # Left angled facet (x=9..15, y=31..41)
    c.poly([(9, 31), (16, 34), (16, 43), (9, 40)], stn[0])
    c.poly([(10, 32), (15, 34), (15, 42), (10, 39)], stn[3])
    c.poly([(11, 34), (14, 35), (14, 40), (11, 38)], stn[2])
    # Center front facet (x=16..31, y=34..43)
    c.rect(16, 34, 31, 43, stn[0])
    c.rect(17, 35, 30, 42, stn[2])
    c.hline(17, 30, 35, stn[4])
    # Carved recessed relief panel on front face
    c.frame(19, 37, 28, 41, stn[1])
    c.rect(20, 38, 27, 40, stn[3])
    c.px(20, 38, stn[4])
    # Moss tufts in lower masonry joints
    c.px(15, 41, mos[2])
    c.px(16, 42, mos[3])
    c.px(17, 42, mos[2])
    c.px(30, 42, mos[1])
    c.px(31, 41, mos[2])

    # Right angled facet (x=31..38, y=31..41, shaded away from top-left sun)
    c.poly([(31, 34), (38, 31), (38, 40), (31, 43)], stn[0])
    c.poly([(32, 34), (37, 32), (37, 39), (32, 42)], stn[1])
    c.poly([(33, 35), (36, 34), (36, 38), (33, 40)], flg[1])

    # 2) 3/4 Octagonal Top Rim Plane & Deep Water Interior (y=26..34)
    top_outer = [
        (16, 26), (31, 26),
        (38, 29), (38, 31),
        (31, 34), (16, 34),
        (9, 31), (9, 29),
    ]
    c.poly(top_outer, stn[0])
    top_rim = [
        (16, 27), (31, 27),
        (37, 29), (37, 31),
        (31, 33), (16, 33),
        (10, 31), (10, 29),
    ]
    c.poly(top_rim, stn[5])
    # Top-left bright granite highlight on rim
    c.hline(16, 28, 27, stn[6])
    c.line(10, 29, 16, 27, stn[6])
    c.hline(17, 30, 33, stn[4])

    # Inner dark well shaft & shimmering deep water surface
    well_hole = [
        (17, 28), (30, 28),
        (34, 30), (30, 32),
        (17, 32), (13, 30),
    ]
    c.poly(well_hole, ink[0])
    # Inner shaded stone wall at back of shaft (y=28..29)
    c.hline(17, 30, 29, stn[1])
    # Deep cool water glint at y=30..31
    c.hline(15, 32, 30, gls[1])
    c.hline(17, 29, 31, gls[2])
    c.hline(19, 23, 30, gls[4])
    c.px(20, 30, gls[5])
    c.px(26, 31, gls[3])

    # --- Timber Roof Posts & Windlass Roller with Hanging Bucket ---
    for px0, is_left in ((11, True), (34, False)):
        c.rect(px0, 14, px0 + 2, 31, dwd[0])
        c.vline(px0 + 1, 14, 30, cha[5] if is_left else cha[3])
        c.px(px0 + 1, 31, stn[2])  # mortised into stone rim

    # Horizontal windlass axle & rope coil (y=20..22, x=13..34)
    c.rect(13, 20, 34, 22, dwd[0])
    c.hline(14, 33, 21, cha[4])
    # Coiled hemp rope drum around center (x=19..27, y=19..23)
    c.rect(19, 19, 27, 23, dwd[0])
    for rx in range(20, 27):
        c.px(rx, 20, cha[7] if rx % 2 == 0 else cha[5])
        c.px(rx, 21, cha[6] if rx % 2 == 0 else cha[4])
        c.px(rx, 22, cha[4] if rx % 2 == 0 else cha[3])

    # Iron hand crank on right side (x=37..41, y=19..24)
    c.hline(37, 39, 21, kur[1])
    c.vline(39, 21, 24, kur[1])
    c.px(39, 22, stl[4])
    c.hline(39, 41, 24, cha[5])
    c.px(41, 24, dwd[0])

    # Hanging wooden bucket suspended over well mouth (x=20..26, y=23..31)
    c.vline(23, 23, 25, cha[6])  # taut rope
    c.rect(20, 25, 26, 31, dwd[0])
    # Bucket open 3/4 rim & water inside
    c.hline(21, 25, 25, cha[6])
    c.hline(21, 25, 26, gls[3])
    c.px(22, 26, gls[5])
    # Wooden stave body + iron hoop
    c.rect(21, 27, 25, 30, cha[4])
    c.vline(21, 27, 30, cha[6])
    c.vline(25, 27, 30, wod[2])
    c.hline(21, 25, 28, stl[3])
    c.px(22, 28, stl[5])

    # Extra resting water bucket on stone apron at right (x=37..43, y=36..43)
    c.rect(37, 36, 43, 43, dwd[0])
    c.hline(38, 42, 37, cha[5])
    c.hline(38, 42, 38, gls[4])
    c.px(39, 38, gls[6])
    c.rect(38, 39, 42, 42, cha[4])
    c.vline(38, 39, 42, cha[5])
    c.vline(42, 39, 42, wod[1])
    c.hline(38, 42, 40, kur[2])
    c.px(39, 40, stl[4])

    # --- Curved Kawara Tiled Well Canopy Roof (우물 기와지붕, x=3..44, y=1..16) ---
    # Under-eave timber tie beam & rafter shadow (y=13..16)
    c.rect(8, 13, 39, 16, dwd[0])
    c.hline(9, 38, 14, cha[4])
    c.hline(9, 38, 15, dwd[1])
    for rx in range(9, 39, 3):
        c.px(rx, 13, cha[6])

    # Sweeping curved hip-gable roof polygon (y=3..13)
    roof_pts = [
        (14, 3), (33, 3),
        (41, 9), (44, 11),
        (43, 13), (4, 13),
        (3, 11), (6, 9),
    ]
    c.poly(roof_pts, kaw[0])
    # Upturned eaves corners (처마 치켜올림)
    c.px(2, 10, kaw[1])
    c.px(3, 10, kaw[6])
    c.px(45, 10, kaw[1])
    c.px(44, 10, kaw[5])

    # Top ridge beam (용마루) & finials (y=1..4)
    c.rect(14, 2, 33, 4, kaw[1])
    c.hline(15, 32, 2, kaw[7])
    c.hline(15, 32, 3, kaw[5])
    c.rect(13, 1, 14, 3, kaw[2])
    c.px(13, 1, kaw[7])
    c.rect(33, 1, 34, 3, kaw[2])
    c.px(34, 1, kaw[6])
    # Central bronze/ceramic lotus finial
    c.rect(23, 1, 24, 2, org[4])
    c.px(23, 0, org[5])

    # Curved blue-grey kawara tile courses (y=5..12)
    for y in range(5, 13):
        t = (y - 4) / 8.0
        half_w = int(round(9 + t * 11))
        lx = 23 - half_w
        rx = 24 + half_w
        for x in range(lx, rx + 1):
            is_left_slope = x < 24
            rib = (x + (0 if y < 9 else 1)) % 3
            if y == 12:
                # Round eave end-tiles (수막새)
                col = kaw[6] if rib == 0 else kaw[2]
            else:
                if rib == 0:
                    col = kaw[5] if is_left_slope else kaw[4]
                elif rib == 1:
                    col = kaw[3] if is_left_slope else kaw[2]
                else:
                    col = kaw[1]
            c.px(x, y, col)

    # Diagonal hip ridges
    c.line(14, 4, 5, 11, kaw[6])
    c.line(33, 4, 42, 11, kaw[4])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-st-sedan — 64x48px (4x3, Class A)
# 붉은 비단 4인용 가마(꽃가마/관가마) — Ornate crimson-and-gold curtained
# wooden sedan chair resting on long carrying poles.
# ---------------------------------------------------------------------------
def make_st_sedan() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    kaw = R["kawara"]
    kur = R["kuro"]
    tel = R["teal"]

    # Ground contact shadow beneath sedan cabin trestles and pole rests
    c.ellipse(31.5, 43.0, 18.0, 3.2, kur[0])
    c.hline(17, 45, 44, kur[1])

    # --- Rear Carrying Pole (뒤쪽 가마채, x=4..60, y=28..30) ---
    c.rect(4, 28, 60, 30, dwd[0])
    c.hline(5, 59, 29, cha[5])
    # Brass dragon-ferrule pole tips
    c.rect(3, 28, 5, 30, org[3])
    c.px(4, 28, org[5])
    c.rect(59, 28, 61, 30, org[3])
    c.px(60, 28, org[4])

    # Transverse bearer spreader bars (4인용 횡목, connecting rear & front poles)
    for sx in (9, 53):
        c.line(sx + 2, 28, sx - 1, 36, dwd[0])
        c.line(sx + 4, 28, sx + 1, 36, dwd[0])
        c.line(sx + 3, 29, sx, 35, cha[5])
        # Red cord lashing at joints
        c.px(sx + 3, 29, red[3])
        c.px(sx, 35, red[3])

    # Short carved resting trestle feet beneath cabin floor (y=39..44)
    for fx in (19, 33, 43):
        c.rect(fx, 39, fx + 3, 44, dwd[0])
        c.vline(fx + 1, 40, 43, cha[4])
        c.vline(fx + 2, 40, 43, wod[2])
        c.px(fx + 1, 43, org[4])

    # --- Palanquin Cabin 3/4 Box (side face x=17..35, angled front face x=36..46, y=15..40) ---
    # Lower carved hardwood chassis platform (y=37..40)
    c.rect(16, 37, 47, 40, dwd[0])
    c.hline(17, 35, 38, cha[5])
    c.hline(17, 35, 39, aka[2])
    c.hline(36, 46, 38, cha[4])
    c.hline(36, 46, 39, dwd[2])

    # 1) Left/Wide Side Face of Cabin (x=17..35, y=15..37)
    c.rect(17, 15, 35, 37, dwd[0])
    # Lacquered corner & middle pillars
    c.rect(18, 16, 19, 36, aka[3])
    c.vline(18, 16, 36, aka[5])
    c.rect(34, 16, 35, 36, aka[3])
    c.vline(34, 16, 36, aka[4])

    # Lower crimson brocade wainscot panel (y=28..36, x=20..33)
    c.rect(20, 28, 33, 36, red[1])
    c.frame(20, 28, 33, 36, org[3])
    c.hline(21, 32, 28, org[5])
    # Embroidered gold medallion & pleated silk folds
    for vx in range(21, 33):
        c.vline(vx, 29, 35, red[3] if vx % 2 == 0 else mpl[2])
    c.rect(25, 31, 28, 33, org[4])
    c.px(26, 31, org[5])
    c.px(27, 32, red[2])

    # Upper side silk-draped fretwork window (x=20..33, y=16..27)
    c.rect(20, 16, 33, 27, dwd[1])
    # Fine golden wooden lattice screen inside window
    for wx in range(22, 32, 2):
        c.vline(wx, 18, 26, cha[5])
    for wy in range(19, 26, 2):
        c.hline(22, 31, wy, cha[4])
    # Warm interior lantern glow behind lattice
    c.rect(25, 20, 28, 24, org[4])
    c.px(26, 21, org[5])
    c.px(26, 22, crm[6])
    # Parted crimson silk window curtains tied back left & right with gold cords
    c.poly([(20, 16), (25, 16), (22, 22), (21, 27), (20, 27)], red[3])
    c.vline(20, 17, 26, red[4])
    c.px(21, 22, org[5])
    c.poly([(28, 16), (33, 16), (33, 27), (32, 27), (31, 22)], red[2])
    c.px(32, 22, org[4])
    # Top crimson valance strip under eaves
    c.hline(20, 33, 16, red[4])
    c.hline(20, 33, 17, org[4])

    # 2) Right-Angled 3/4 Front Entrance Face of Cabin (x=36..46, y=15..37)
    c.rect(36, 15, 46, 37, dwd[0])
    c.vline(45, 16, 36, aka[2])
    # Full-height ceremonial front door curtain (주렴/비단 발, x=37..44, y=16..36)
    c.rect(37, 16, 44, 36, mpl[2])
    for vx in range(38, 44):
        c.vline(vx, 18, 35, red[2] if vx % 2 == 0 else mpl[3])
    # Gold embroidered border & central auspicious crest on door curtain
    c.frame(37, 17, 44, 35, org[3])
    c.hline(37, 44, 16, red[3])
    c.rect(39, 21, 42, 25, org[4])
    c.px(40, 22, org[5])
    c.px(40, 23, red[2])
    c.px(41, 23, org[5])
    # Teal jade tassel hanging from front lintel
    c.px(40, 18, tel[4])
    c.px(40, 19, tel[3])

    # --- Front Carrying Pole (앞쪽 가마채, x=2..58, y=35..37 — passes IN FRONT of side cabin!) ---
    c.rect(2, 35, 58, 37, dwd[0])
    c.hline(3, 57, 35, dwd[0])
    c.hline(3, 57, 36, cha[6])  # bright top-lit hardwood pole
    c.hline(3, 57, 37, dwd[0])
    # Brass pole brackets attaching cabin to front pole
    for bx in (18, 34):
        c.rect(bx, 34, bx + 2, 37, org[3])
        c.px(bx + 1, 35, org[5])
    # Brass dragon-ferrule pole tips
    c.rect(1, 35, 3, 37, org[3])
    c.px(2, 35, org[5])
    c.px(2, 36, org[4])
    c.rect(57, 35, 59, 37, org[3])
    c.px(58, 35, org[5])
    c.px(58, 36, org[4])

    # --- Ornate Domed Double-Eave Palanquin Roof (교자 지붕, x=13..50, y=2..16) ---
    # Sweeping upturned lower eaves (y=11..15, x=13..50)
    eave_pts = [
        (19, 8), (44, 8),
        (48, 12), (50, 13),
        (49, 15), (14, 15),
        (13, 13), (15, 12),
    ]
    c.poly(eave_pts, dwd[0])
    # Upturned phoenix corner tips with hanging gold/crimson silk tassels (유소)
    for tx, ty in ((13, 12), (50, 12)):
        c.px(tx, ty - 1, org[5])
        c.px(tx, ty, org[4])
        c.px(tx, ty + 3, org[4])
        c.vline(tx, ty + 4, ty + 7, red[3])
    # Middle tassel at front-side corner (x=35)
    c.px(35, 15, org[5])
    c.vline(35, 16, 19, red[4])

    # Domed crimson-and-indigo lacquered palanquin crown (y=5..14)
    dome_pts = [
        (24, 5), (39, 5),
        (45, 9), (48, 13),
        (15, 13), (18, 9),
    ]
    c.poly(dome_pts, kaw[1])
    # Rich lacquered ribs & vermilion/gold trim bands on roof
    for y in range(6, 14):
        t = (y - 5) / 8.0
        lx = int(round(23 - t * 8))
        rx = int(round(40 + t * 8))
        for x in range(lx, rx + 1):
            if x < 35:
                col = kaw[4] if (x + y) % 3 == 0 else kaw[2]
                if x < 24 and y < 11:
                    col = kaw[5]  # top-left sheen
            else:
                col = kaw[2] if (x + y) % 3 == 0 else kaw[1]
            c.px(x, y, col)
    # Gold & crimson ornamental roof trim molding along eave & hip lines
    c.hline(15, 48, 14, red[3])
    c.hline(16, 47, 13, org[4])
    c.line(24, 5, 16, 13, org[4])
    c.line(35, 5, 35, 13, org[5])
    c.line(39, 5, 47, 13, org[3])

    # Golden Lotus Treasure Finial (보주) crowning the apex (x=29..34, y=1..6)
    c.rect(28, 4, 35, 5, org[3])
    c.hline(29, 34, 4, org[5])
    c.rect(30, 2, 33, 4, org[4])
    c.px(31, 2, crm[6])
    c.px(31, 3, org[5])
    c.px(32, 3, org[5])
    c.px(31, 1, org[5])
    c.px(32, 1, org[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-st-horse — 48x32px (3x2, Class A)
# 안장 얹힌 갈색 강호 준마(대기) — Well-groomed chestnut martial-world steed
# saddled with brocade blanket and bridle.
# ---------------------------------------------------------------------------
def make_st_horse() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    tel = R["teal"]
    crm = R["cream"]

    # Ground contact shadow beneath all four hooves
    c.ellipse(24.5, 28.5, 16.5, 2.2, kur[0])
    c.hline(10, 38, 29, kur[1])

    # --- Far-Side Legs (drawn first, darker tone for clear depth separation) ---
    # Far foreleg (x=15..17, y=19..28)
    c.rect(15, 19, 16, 27, wod[1])
    c.vline(15, 19, 26, cha[2])
    c.rect(14, 27, 16, 28, kur[1])  # far front hoof

    # Far hindleg (x=31..33, y=19..28)
    c.line(32, 19, 33, 23, wod[1])
    c.line(33, 19, 34, 23, wod[1])
    c.rect(32, 23, 33, 27, wod[1])
    c.rect(31, 27, 33, 28, kur[1])  # far hind hoof

    # --- Sweeping Dark Mahogany Tail (x=39..45, y=11..25) ---
    tail_pts = [
        (38, 11), (41, 11),
        (44, 15), (45, 21),
        (43, 25), (41, 23),
        (41, 17), (38, 14),
    ]
    c.poly(tail_pts, dwd[1])
    c.line(40, 12, 43, 18, dwd[3])
    c.line(41, 13, 44, 21, wod[2])

    # --- Muscular Chestnut Barrel Torso, Chest & Hindquarters (x=10..39, y=10..20) ---
    # Main barrel body
    c.ellipse(24.5, 15.5, 13.0, 5.2, cha[3])
    # Broad muscular chest (left-front, cx=14.5, cy=15.0)
    c.ellipse(14.5, 15.2, 4.8, 4.8, cha[4])
    # Rounded powerful hindquarters / croup (right-back, cx=34.5, cy=14.5)
    c.ellipse(34.5, 14.5, 5.2, 4.8, cha[4])

    # Sculpted 3/4 chestnut coat shading (glossy top-left sheen + warm belly shade)
    for y in range(10, 21):
        for x in range(10, 40):
            if c.get_alpha(x, y) == 255 and (x < 39):
                if y <= 12:
                    c.px(x, y, cha[5] if x < 36 else cha[4])
                elif y <= 14:
                    c.px(x, y, brk[5] if x < 17 or (31 <= x <= 36) else cha[4])
                elif y >= 19:
                    c.px(x, y, wod[2])
                elif y == 18:
                    c.px(x, y, cha[2])
    # Specular glossy coat highlights on shoulder & croup
    c.hline(12, 15, 13, cha[6])
    c.hline(32, 36, 11, cha[6])
    c.hline(33, 36, 12, brk[5])

    # --- Near-Side Sculpted Legs (front-left & hind-right, y=18..29) ---
    # Near foreleg (x=11..13, y=18..29)
    c.rect(11, 18, 13, 23, cha[4])
    c.vline(11, 18, 23, cha[5])
    c.rect(11, 23, 12, 27, cha[3])
    c.px(11, 24, cha[5])  # knee highlight
    c.rect(10, 28, 12, 29, kur[1])  # near front hoof
    c.px(10, 28, stl[3])

    # Near hindleg with anatomical gaskin & hock angle (x=35..39, y=17..29)
    c.poly([(34, 17), (38, 17), (39, 22), (36, 22)], cha[3])
    c.vline(35, 18, 21, cha[5])
    c.rect(36, 22, 38, 27, cha[2])
    c.vline(36, 22, 27, cha[4])
    c.rect(35, 28, 37, 29, kur[1])  # near hind hoof
    c.px(35, 28, stl[3])

    # --- Arched Noble Neck & Sculpted Equine Head (facing left-forward, x=3..16, y=2..16) ---
    neck_pts = [
        (9, 5), (14, 5),
        (17, 12), (16, 16),
        (10, 16), (8, 10),
    ]
    c.poly(neck_pts, cha[4])
    c.line(9, 6, 11, 14, cha[5])
    c.line(10, 6, 12, 14, brk[5])

    # Flowing dark mahogany mane along neck crest (x=11..17, y=4..12)
    for my in range(4, 13):
        mx = 12 + (my - 4) // 2
        c.hline(mx, mx + 2, my, dwd[1])
        c.px(mx + 1, my, dwd[2])

    # Equine head & tapered muzzle (x=3..12, y=4..12)
    head_pts = [
        (7, 4), (12, 4),
        (12, 9), (7, 12),
        (3, 11), (3, 9),
    ]
    c.poly(head_pts, cha[4])
    # Bridge of nose highlight
    c.line(4, 9, 8, 5, cha[6])
    # Soft velvety grey-brown muzzle & nostril
    c.rect(3, 9, 5, 11, wod[4])
    c.px(4, 10, dwd[1])  # nostril
    # Alert pricked ears (y=2..4)
    c.vline(9, 2, 4, cha[5])
    c.vline(11, 2, 4, dwd[2])
    c.px(9, 2, dwd[1])
    # Expressive dark eye with tiny life glint
    c.px(8, 6, R["ink"][0])
    c.px(8, 5, crm[5])

    # --- Outline horse body cleanly in darkwood[0] before tack overlays ---
    c.auto_outline_mask(1, 1, 46, 29, dwd[0])
    # Restore crisp ground shadow underneath hooves
    c.hline(10, 12, 29, kur[1])
    c.hline(35, 37, 29, kur[1])

    # --- Ornate Wuxia Saddle, Crimson Brocade Blanket, Bridle & Bedroll ---
    # 1) Crimson & Gold Brocade Saddle Blanket (안장보, x=18..31, y=10..18)
    c.rect(18, 11, 31, 18, dwd[0])
    c.rect(19, 11, 30, 17, red[2])
    c.hline(19, 30, 17, org[4])  # gold embroidered bottom border
    c.vline(19, 12, 17, org[5])
    c.vline(30, 12, 17, org[3])
    c.px(20, 16, tel[3])
    c.px(29, 16, tel[3])
    c.hline(20, 29, 15, red[3])

    # 2) Rolled teal travel bedroll tied behind cantle (x=29..33, y=9..12)
    c.rect(29, 9, 33, 12, dwd[0])
    c.rect(30, 10, 32, 11, tel[3])
    c.px(30, 10, tel[5])
    c.px(31, 10, org[4])  # tie strap

    # 3) Sculpted Dark Leather Martial Saddle (pommel + seat + cantle, x=19..29, y=8..14)
    c.rect(20, 10, 28, 14, dwd[1])
    c.hline(21, 27, 11, wod[3])
    c.hline(21, 27, 12, dwd[2])
    # Raised front pommel (전교, x=19..21, y=8..12)
    c.rect(19, 8, 21, 12, dwd[0])
    c.px(20, 9, cha[5])
    c.px(20, 10, org[4])  # brass boss
    # Raised rear cantle (후교, x=27..29, y=8..12)
    c.rect(27, 8, 29, 12, dwd[0])
    c.px(28, 9, cha[4])

    # 4) Leather girth strap & gleaming iron stirrup (등자, x=23..25, y=14..22)
    c.vline(24, 14, 20, dwd[1])
    c.frame(23, 20, 25, 22, stl[4])
    c.px(23, 20, stl[6])
    c.px(24, 21, None)  # open stirrup loop over belly/air

    # 5) Brass-studded leather bridle, crimson throat-tassel & draped reins
    c.line(5, 10, 10, 5, dwd[1])   # cheekpiece
    c.hline(5, 8, 9, dwd[1])       # noseband
    c.px(6, 9, org[5])             # brass bit ring
    # Looping rein from bit to saddle pommel
    c.line(6, 11, 12, 13, aka[3])
    c.line(12, 13, 19, 10, aka[3])
    # Red martial throat-plume tassel under jaw (홍영)
    c.px(9, 12, org[4])
    c.vline(9, 13, 15, red[3])
    c.px(8, 14, red[4])
    # Decorative breastplate strap across chest with brass medallion
    c.hline(11, 18, 15, dwd[1])
    c.px(13, 15, org[5])
    c.px(13, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-st-drum — 32x32px (2x2, Class A)
# 야경꾼 순찰 딱따기·등롱 초소대 — Small street nightwatchman stand with
# wooden clapper, bronze gong, and lantern.
# ---------------------------------------------------------------------------
def make_st_drum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 11.5, 2.2, kur[0])

    # --- Base Timber Sleepers & Stone Foot Weights (y=25..29) ---
    for sx in (6, 22):
        c.rect(sx, 25, sx + 4, 29, stn[0])
        c.hline(sx + 1, sx + 3, 26, stn[5])
        c.rect(sx + 1, 27, sx + 3, 28, stn[2])

    # Lower wooden shelf rail between posts (x=8..24, y=22..25)
    c.rect(8, 22, 24, 25, dwd[0])
    c.hline(9, 23, 23, cha[5])  # 3/4 shelf top surface
    c.hline(9, 23, 24, cha[3])

    # --- Vertical Hardwood Stand Posts (x=8..10 and x=22..24, y=4..26) ---
    for px0, is_left in ((8, True), (22, False)):
        c.rect(px0, 4, px0 + 2, 26, dwd[0])
        c.vline(px0 + 1, 5, 25, cha[5] if is_left else cha[3])

    # --- Overhanging Carved Top Crossbeam with Cantilevered Lantern Arm (x=2..28, y=3..6) ---
    c.rect(2, 3, 28, 6, dwd[0])
    c.px(2, 2, dwd[0])
    c.px(3, 2, cha[6])
    c.px(28, 2, dwd[0])
    c.px(27, 2, cha[5])
    c.hline(3, 27, 4, cha[6])  # bright top plane
    c.hline(3, 27, 5, cha[3])  # front face
    # Diagonal wooden brace supporting left lantern arm
    c.line(5, 6, 8, 9, dwd[0])
    c.line(6, 6, 8, 8, cha[4])

    # --- Glowing Paper/Vermilion Nightwatch Lantern on Left Hook (x=1..7, y=6..18) ---
    c.vline(4, 6, 8, dwd[1])
    c.ellipse(4.0, 12.0, 3.2, 4.0, red[0])
    c.ellipse(4.0, 12.0, 2.3, 3.2, org[3])
    c.rect(3, 10, 5, 13, org[4])
    c.px(4, 11, crm[6])
    c.px(4, 12, org[5])
    c.px(3, 11, org[5])
    # Top & bottom lantern caps + red tassel
    c.rect(3, 8, 5, 9, dwd[0])
    c.px(4, 8, red[3])
    c.rect(3, 15, 5, 16, dwd[0])
    c.px(4, 15, org[4])
    c.vline(4, 17, 19, red[3])

    # --- Hammered Bronze Night-Watch Gong (동징) in Center Frame (cx=16.0, cy=14.0) ---
    # Two red suspension cords
    c.vline(14, 6, 9, red[3])
    c.vline(18, 6, 9, red[2])
    # Outer dark rim & hammered bronze disc
    c.ellipse(16.0, 14.0, 5.2, 5.2, dwd[0])
    c.ellipse(16.0, 14.0, 4.2, 4.2, org[2])
    c.ellipse(15.7, 13.7, 3.3, 3.3, org[4])
    # Specular top-left bronze sheen
    c.px(14, 11, crm[5])
    c.px(15, 11, org[5])
    c.px(13, 12, org[5])
    c.px(14, 12, org[5])
    # Raised central striking boss (징 배꼽)
    c.rect(15, 13, 17, 15, org[3])
    c.px(15, 13, crm[6])
    c.px(16, 13, org[5])
    c.px(15, 14, org[5])
    c.px(17, 15, org[1])

    # --- Padded Mallet (징채) Hung on Right Post (x=25..28, y=10..19) ---
    c.px(25, 10, cha[5])  # wooden peg
    c.vline(26, 10, 17, dwd[0])
    c.vline(27, 11, 17, cha[5])
    c.rect(25, 17, 28, 20, red[1])
    c.rect(26, 17, 27, 19, red[3])
    c.px(26, 17, red[4])

    # --- Bamboo & Hardwood Patrol Clapper (딱따기 / 방자) on Bottom Shelf (x=11..21, y=20..23) ---
    # Hollow slotted bamboo clapper cylinder
    c.rect(11, 20, 18, 23, dwd[0])
    c.hline(12, 17, 21, cha[7])  # pale seasoned bamboo highlight
    c.hline(12, 17, 22, cha[5])
    c.hline(13, 16, 22, dwd[0])  # dark acoustic slit along side!
    # Red braided lanyard + hardwood striker stick resting beside it
    c.px(18, 21, red[3])
    c.px(19, 22, red[4])
    c.hline(17, 21, 20, ced[5])
    c.px(21, 21, wod[3])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-st-tree — 64x64px (4x4, Class B)
# 거리 모퉁이 큰 느티나무·돌화단(클러스터) — Ancient village zelkova shade tree
# with rich multi-lobed canopy in a stone curb.
# CRITICAL: overlapping organic multi-lobed leaf clusters with dappled
# highlights/shadows and gnarled roots/trunk, NEVER a smooth oval.
# ---------------------------------------------------------------------------
def make_st_tree() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    stn = R["stone"]
    flg = R["flagstone"]
    sol = R["soil"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow around stone planter curb + soft canopy ground shade
    c.ellipse(31.5, 58.0, 23.0, 4.5, kur[0])
    c.ellipse(30.0, 55.5, 24.5, 5.0, kur[1])

    # --- 3/4 Carved Granite Street Planter Curb (돌화단, x=11..52, y=47..60) ---
    # Back & side stone curb rim (y=47..55)
    curb_outer = [
        (17, 47), (46, 47),
        (52, 51), (52, 57),
        (46, 60), (17, 60),
        (11, 57), (11, 51),
    ]
    c.poly(curb_outer, stn[0])
    # Top 3/4 bevel rim of stone planter (y=48..55)
    curb_top = [
        (17, 48), (46, 48),
        (51, 51), (51, 54),
        (45, 56), (18, 56),
        (12, 54), (12, 51),
    ]
    c.poly(curb_top, stn[5])
    c.hline(18, 44, 48, stn[6])
    c.line(12, 51, 17, 48, stn[6])

    # Rich dark soil bed inside planter curb (y=49..55, x=15..48)
    soil_pts = [
        (19, 49), (44, 49),
        (48, 52), (44, 55),
        (19, 55), (15, 52),
    ]
    c.poly(soil_pts, sol[1])
    for sy in range(50, 55):
        for sx in range(17, 47):
            if (sx * 7 + sy * 13) % 5 == 0 and c.get_alpha(sx, sy) == 255:
                c.px(sx, sy, sol[2] if sx < 32 else sol[0])
    # Small grass/moss sprouts & fallen autumn leaf in planter bed
    for gx, gy in ((18, 52), (19, 53), (43, 52), (41, 54), (22, 54)):
        c.px(gx, gy, grn[3])
        c.px(gx, gy - 1, grn[4])
    c.px(38, 53, org[4])

    # Front vertical carved granite curb slabs (y=55..59)
    # Left angled curb block
    c.poly([(12, 53), (18, 56), (18, 59), (12, 56)], stn[3])
    # Front central curb blocks (3 carved blocks with mortar joints at x=27, 36)
    c.rect(18, 56, 45, 59, stn[2])
    c.hline(18, 45, 55, stn[5])  # front rim top highlight
    c.hline(18, 36, 56, stn[4])
    for jx in (18, 27, 36, 45):
        c.vline(jx, 55, 59, flg[0])
    # Right angled curb block (shaded)
    c.poly([(45, 56), (51, 53), (51, 56), (45, 59)], stn[1])
    # Weathered moss patches on stone curb joints
    for mx, my in ((18, 58), (19, 59), (27, 57), (28, 58), (36, 59), (44, 58)):
        c.px(mx, my, mos[2])
    c.px(27, 58, mos[3])

    # --- Ancient Gnarled Zelkova Roots, Trunk & Spreading Primary Boughs ---
    # Flaring surface roots gripping the soil (y=48..55, x=20..43)
    root_paths = [
        [(27, 48), (22, 52), (19, 53)],
        [(29, 49), (25, 54), (24, 55)],
        [(32, 49), (32, 54), (33, 55)],
        [(35, 48), (39, 53), (42, 54)],
        [(36, 47), (41, 50), (44, 51)],
    ]
    for rp in root_paths:
        for i in range(len(rp) - 1):
            x0, y0 = rp[i]
            x1, y1 = rp[i + 1]
            c.line(x0, y0, x1, y1, dwd[0])
            c.line(x0, y0 - 1, x1, y1 - 1, wod[3] if x0 <= 32 else wod[2])
            c.line(x0 + 1, y0, x1 + 1, y1, dwd[1])

    # Main crooked gnarled trunk (x=25..38, y=32..51)
    trunk_pts = [
        (24, 32), (38, 32),
        (37, 41), (39, 50),
        (24, 50), (26, 41),
    ]
    c.poly(trunk_pts, dwd[0])
    for y in range(33, 51):
        shift = 0 if y < 40 else (1 if y < 45 else 0)
        lx = 26 - shift
        rx = 36 + (1 if y > 45 else 0)
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, (rx - lx))
            # Diagonal twisting bark ridges
            grain = (x + y // 2) % 4
            if rel < 0.22:
                col = ced[4] if grain != 0 else wod[3]
            elif rel < 0.48:
                col = wod[4] if grain == 1 else wod[3]
            elif rel < 0.75:
                col = wod[2] if grain != 2 else dwd[2]
            else:
                col = dwd[1] if (y % 3 != 0) else mos[1]
            # Deep canopy cast shadow directly under boughs (y=33..38)
            if y < 38:
                col = dwd[1] if rel > 0.35 else wod[2]
            c.px(x, y, col)

    # Ancient hollow bark knot (옹이) at (30, 43)
    c.rect(29, 42, 31, 44, dwd[0])
    c.px(29, 42, wod[4])
    c.px(28, 43, ced[4])

    # Crimson village prayer/wish ribbon tied around trunk (홍색 기원 천, y=40..44)
    c.hline(26, 36, 40, red[2])
    c.hline(26, 33, 41, red[3])
    c.px(27, 40, red[4])
    # Fluttering knot & tails on left side of trunk
    c.px(25, 41, red[3])
    c.px(24, 42, red[4])
    c.px(23, 43, red[3])
    c.px(25, 43, red[2])
    c.px(24, 44, red[2])

    # Primary spreading boughs reaching out into upper canopy (visible through leaf gaps!)
    boughs = [
        (28, 35, 13, 25, 3),   # thick lower-left bough
        (29, 32, 18, 16, 2),   # upper-left bough
        (32, 31, 31, 13, 2),   # central crown bough
        (34, 34, 49, 23, 3),   # thick lower-right bough
        (33, 31, 43, 15, 2),   # upper-right bough
    ]
    for x0, y0, x1, y1, th in boughs:
        for dt in range(-th // 2, th // 2 + 1):
            col = dwd[0] if abs(dt) == th // 2 else (wod[3] if dt < 0 else dwd[2])
            c.line(x0 + dt, y0, x1 + dt, y1, col)

    # --- Multi-Lobed Overlapping Organic Leaf Clusters (ZERO smooth oval!) ---
    def stamp_leaf_tuft(cx: int, cy: int, r: int, col: RGBA) -> None:
        """Irregular scalloped leaf-clump stamp (jagged botanical edges, never smooth circle)."""
        offsets_small = [
            (-1, -2), (0, -2),
            (-2, -1), (-1, -1), (0, -1), (1, -1),
            (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
            (-1, 1), (0, 1), (1, 1),
        ]
        offsets_med = offsets_small + [
            (-2, -2), (1, -2), (-3, 0), (2, -1),
            (-2, 1), (2, 1), (-1, 2), (0, 2),
        ]
        pts = offsets_med if r >= 3 else offsets_small
        for dx, dy in pts:
            c.px(cx + dx, cy + dy, col)

    def paint_bough_cluster(
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        seed: int,
        is_sunlit_side: bool,
        is_rear: bool = False,
    ) -> None:
        """Build one multi-lobed organic bough from scalloped sub-tufts with deep crevices."""
        # Generate 11 irregular sub-tuft nodes around and inside the lobe
        nodes: list[tuple[int, int, int]] = [(cx, cy, 3)]
        for k in range(10):
            ang = (k / 10.0) * math.tau + (seed * 0.37)
            wobble = 0.68 + 0.34 * (((k * 7 + seed * 3) % 5) / 4.0)
            nx = int(round(cx + math.cos(ang) * (rx - 2) * wobble))
            ny = int(round(cy + math.sin(ang) * (ry - 2) * wobble))
            nr = 3 if (k + seed) % 2 == 0 else 2
            nodes.append((nx, ny, nr))

        if is_rear:
            # Deep background foliage mass
            for nx, ny, nr in nodes:
                stamp_leaf_tuft(nx, ny, nr, fol[0])
            for nx, ny, nr in nodes:
                if ny <= cy:
                    stamp_leaf_tuft(nx, ny - 1, max(2, nr - 1), fol[1])
            return

        # 1) Deep dark underside & crevice base silhouette (fol[0..1])
        for nx, ny, nr in nodes:
            stamp_leaf_tuft(nx, ny + 1, nr, fol[0])
        for nx, ny, nr in nodes:
            stamp_leaf_tuft(nx, ny, nr, fol[1])

        # 2) Mid-tone emerald/zelkova leaf volume shifted toward top-left light
        for idx_n, (nx, ny, nr) in enumerate(nodes):
            if ny <= cy + ry // 3:
                mcol = fol[3] if (idx_n + seed) % 2 == 0 else grn[2]
                if not is_sunlit_side and nx > cx + 2:
                    mcol = fol[2]
                stamp_leaf_tuft(nx - 1, ny - 1, max(2, nr - 1), mcol)

        # 3) Sunlit upper-left scalloped leaf clusters & dappled highlights
        for idx_n, (nx, ny, nr) in enumerate(nodes):
            is_upper_left = (ny <= cy) and (nx <= cx + rx // 3)
            if is_upper_left:
                hcol = grn[3] if is_sunlit_side else fol[4]
                stamp_leaf_tuft(nx - 1, ny - 1, 2, hcol)
                # Crisp individual sunlit leaf tips (dappled canopy texture)
                if is_sunlit_side or idx_n % 2 == 0:
                    c.px(nx - 2, ny - 2, grn[4] if is_sunlit_side else mid[5])
                    c.px(nx - 1, ny - 2, fol[5])
                    if is_sunlit_side and idx_n % 3 == 0:
                        c.px(nx - 2, ny - 3, grn[5])
            # Deep internal leaf-gap crevices so overlapping clusters stay distinct
            if idx_n % 3 == 1 and ny >= cy:
                c.px(nx + 1, ny + 1, fol[0])
                c.px(nx, ny + 2, fol[0])

    # Layer A: Rear dark silhouette boughs (creating notched outer profile & depth behind trunk)
    paint_bough_cluster(18, 28, 12, 8, seed=1, is_sunlit_side=False, is_rear=True)
    paint_bough_cluster(46, 28, 12, 8, seed=2, is_sunlit_side=False, is_rear=True)
    paint_bough_cluster(32, 11, 13, 7, seed=3, is_sunlit_side=True, is_rear=True)
    paint_bough_cluster(14, 17, 10, 7, seed=4, is_sunlit_side=True, is_rear=True)
    paint_bough_cluster(49, 17, 10, 7, seed=5, is_sunlit_side=False, is_rear=True)

    # Re-expose peek-through gnarled branch forks inside deep canopy pockets!
    c.line(23, 27, 17, 22, dwd[1])
    c.line(23, 26, 17, 21, wod[3])
    c.line(39, 27, 45, 22, dwd[1])
    c.line(39, 26, 45, 21, wod[2])

    # Layer B: Mid-tier spreading lateral & lower bough clusters (asymmetric wide reach)
    paint_bough_cluster(11, 25, 8, 7, seed=6, is_sunlit_side=True)    # far-left overhanging bough
    paint_bough_cluster(52, 26, 8, 7, seed=7, is_sunlit_side=False)   # far-right shaded bough
    paint_bough_cluster(44, 15, 10, 7, seed=8, is_sunlit_side=False)  # upper-right bough
    paint_bough_cluster(39, 29, 9, 6, seed=9, is_sunlit_side=False)   # lower-right front bough
    paint_bough_cluster(22, 29, 9, 6, seed=10, is_sunlit_side=True)   # lower-left front bough

    # Layer C: Prominent upper-left & crown sunlit bough clusters + central front overhang
    paint_bough_cluster(18, 15, 10, 7, seed=11, is_sunlit_side=True)  # upper-left sunlit limb
    paint_bough_cluster(35, 9, 10, 6, seed=12, is_sunlit_side=True)   # upper-right crown peak
    paint_bough_cluster(26, 8, 10, 6, seed=13, is_sunlit_side=True)   # highest sunlit crown apex
    paint_bough_cluster(31, 21, 10, 7, seed=14, is_sunlit_side=True)  # central forward bough

    # Re-carve a crisp branch peek-through window at (24..26, 23..25) & (37..39, 24..26)
    c.px(25, 24, dwd[0])
    c.px(25, 25, wod[3])
    c.px(26, 25, dwd[1])
    c.px(38, 25, dwd[0])
    c.px(38, 26, wod[2])

    # Ensure crisp dark green-teal colored outer outline on upper canopy without sealing root/curb
    c.auto_outline_mask(1, 0, 62, 37, fol[0])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-st-sign — 32x48px (2x3, Class A)
# 성내 갈림길 나무 방향 이정표 기둥 — Carved timber crossroads post with
# hanging direction plaques pointing to town districts.
# ---------------------------------------------------------------------------
def make_st_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    mos = R["moss"]

    # Ground contact shadow beneath stone socket base
    c.ellipse(15.5, 44.5, 9.5, 2.3, kur[0])

    # --- Carved Granite Socket Plinth Base (주춧돌, x=8..23, y=38..45) ---
    c.rect(8, 39, 23, 45, stn[0])
    c.px(8, 39, None)
    c.px(23, 39, None)
    # 3/4 Top beveled stone surface (y=39..41)
    c.hline(9, 22, 39, stn[6])
    c.hline(9, 22, 40, stn[5])
    c.hline(9, 22, 41, stn[4])
    # Front carved stone face (y=42..44)
    c.rect(9, 42, 22, 44, stn[2])
    c.hline(10, 20, 42, stn[3])
    c.rect(11, 43, 20, 44, stn[1])
    # Tiny roadside moss & grass sprout beside base
    c.px(9, 44, mos[2])
    c.px(10, 44, mos[3])
    c.px(7, 43, R["green"][3])
    c.px(7, 42, R["green"][4])

    # Wooden stabilizing wedges & iron collar where post enters stone (y=36..40)
    c.rect(12, 37, 19, 40, dwd[0])
    c.hline(13, 18, 38, stl[4])
    c.px(14, 38, stl[5])
    c.hline(13, 18, 39, cha[4])

    # --- Tall Carved Hardwood Signpost Shaft (x=13..18, y=7..38) ---
    c.rect(13, 7, 18, 38, dwd[0])
    for y in range(8, 38):
        c.px(14, y, cha[6])  # top-left lit bevel
        c.px(15, y, cha[5])
        c.px(16, y, cha[4])
        c.px(17, y, wod[2])  # right shaded bevel
        if y % 6 == 0:
            c.px(15, y, cha[3])

    # --- 1) Upper Left-Pointing Arrow Direction Board (객잔 방향, x=2..16, y=10..16) ---
    arrow_left = [
        (5, 10), (16, 10),
        (16, 16), (5, 16),
        (2, 13),
    ]
    c.poly(arrow_left, dwd[0])
    arrow_left_in = [
        (5, 11), (15, 11),
        (15, 15), (5, 15),
        (3, 13),
    ]
    c.poly(arrow_left_in, cha[5])
    c.hline(5, 15, 11, cha[7])  # top edge highlight
    c.hline(5, 15, 15, cha[3])
    # Vermilion painted arrow tip
    c.px(3, 13, red[3])
    c.px(4, 12, red[4])
    c.px(4, 13, red[3])
    c.px(4, 14, red[2])
    # Crisp dark ink calligraphic strokes (2 characters)
    c.px(7, 12, dwd[0])
    c.px(8, 12, dwd[0])
    c.px(7, 13, dwd[1])
    c.px(8, 14, dwd[0])
    c.px(11, 12, dwd[0])
    c.px(12, 13, dwd[0])
    c.px(11, 14, dwd[1])
    c.px(13, 14, dwd[0])
    # Iron bolt fastening board to post
    c.px(15, 13, org[4])

    # --- 2) Mid Right-Side Bracket Arm + Swinging Hanging District Plaque (x=17..30, y=16..27) ---
    # Horizontal notched support arm (y=16..18, x=17..29)
    c.rect(17, 16, 29, 18, dwd[0])
    c.hline(18, 28, 17, cha[5])
    c.px(29, 16, org[4])  # upturned brass tip
    # Small diagonal corbel brace
    c.line(18, 19, 20, 18, dwd[0])
    # Two iron suspension rings (y=19..20)
    c.px(20, 19, stl[4])
    c.px(26, 19, stl[4])
    # Swinging vermilion-framed wooden district plaque (x=18..29, y=20..26)
    c.rect(18, 20, 29, 26, dwd[0])
    c.frame(19, 21, 28, 25, red[2])
    c.hline(19, 28, 21, red[3])
    c.rect(20, 22, 27, 24, ced[5])
    # Calligraphic ink strokes
    c.px(21, 22, dwd[0])
    c.px(22, 23, dwd[0])
    c.px(21, 24, dwd[1])
    c.px(25, 22, dwd[0])
    c.px(25, 23, dwd[1])
    c.px(26, 24, dwd[0])
    # Tiny red silk tassel below plaque
    c.px(23, 27, org[4])
    c.vline(23, 28, 29, red[3])

    # --- 3) Lower Left-Pointing Weathered Direction Board (성문 방향, x=4..16, y=26..31) ---
    lower_pts = [
        (7, 26), (16, 26),
        (16, 31), (7, 31),
        (4, 28), (4, 29),
    ]
    c.poly(lower_pts, dwd[0])
    c.rect(7, 27, 15, 30, flw[2])
    c.hline(7, 15, 27, flw[4])
    c.px(5, 28, org[4])
    c.px(6, 28, org[5])
    c.px(6, 29, org[3])
    # Pale gold/white painted characters on dark board
    c.px(9, 28, crm[5])
    c.px(10, 29, crm[4])
    c.px(12, 28, crm[5])
    c.px(13, 28, crm[4])
    c.px(13, 29, crm[5])
    c.px(15, 28, stl[4])

    # --- Mini Kawara Tiled Rain-Cap Rooflet at Top of Post (x=8..23, y=2..9) ---
    roof_pts = [
        (14, 3), (17, 3),
        (23, 7), (23, 8),
        (8, 8), (8, 7),
    ]
    c.poly(roof_pts, kaw[0])
    # Upturned eave tips
    c.px(7, 7, kaw[5])
    c.px(24, 7, kaw[4])
    for y in range(4, 8):
        half = 2 + (y - 3) * 2
        for x in range(15 - half, 17 + half):
            if 8 <= x <= 23:
                rib = x % 2
                col = (kaw[5] if x < 16 else kaw[4]) if rib == 0 else kaw[2]
                c.px(x, y, col)
    # Ridge & brass finial knob
    c.hline(14, 17, 3, kaw[6])
    c.rect(15, 1, 16, 2, org[4])
    c.px(15, 1, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-st-braz — 32x48px (2x3, Class A)
# 야시장 모퉁이 철제 횃불 화로 — Tall cast-iron street torch tripod crackling
# with bright warm orange flames.
# ---------------------------------------------------------------------------
def make_st_braz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    dwd = R["darkwood"]

    # Ground contact shadow with subtle warm firelight bounce at center
    c.ellipse(15.5, 44.0, 11.0, 2.6, kur[0])
    c.ellipse(15.5, 44.0, 6.5, 1.5, org[0])
    c.hline(13, 18, 44, kur[1])

    # --- Splayed Forged Wrought-Iron Tripod Legs (y=25..45) ---
    # Rear-center stabilizing leg (x=15..16, y=26..42)
    c.rect(15, 26, 16, 42, kur[0])
    c.vline(15, 27, 41, kur[2])

    # Two horizontal wrought-iron stabilizer hoops binding tripod legs (y=31..33 and y=38..40)
    c.ellipse(15.5, 32.0, 6.2, 1.8, kur[0])
    c.ellipse(15.5, 32.0, 5.2, 1.0, stl[2])
    c.hline(11, 16, 31, stl[4])

    c.ellipse(15.5, 39.0, 8.5, 2.1, kur[0])
    c.ellipse(15.5, 39.0, 7.5, 1.2, stl[2])
    c.hline(9, 16, 38, stl[3])

    # Front-left splayed iron leg with curled scroll foot (x=5..13, y=26..44)
    c.line(12, 26, 7, 43, kur[0])
    c.line(14, 26, 9, 43, kur[0])
    c.line(13, 26, 8, 43, stl[3])
    c.line(12, 27, 7, 42, stl[4])  # top-left metallic sheen
    # Curled scroll foot left
    c.rect(5, 42, 8, 44, kur[0])
    c.px(6, 42, stl[4])
    c.px(5, 43, stl[3])

    # Front-right splayed iron leg with curled scroll foot (x=18..26, y=26..44)
    c.line(17, 26, 22, 43, kur[0])
    c.line(19, 26, 24, 43, kur[0])
    c.line(18, 26, 23, 43, kur[2])
    c.line(18, 27, 22, 41, stl[2])
    # Curled scroll foot right
    c.rect(23, 42, 26, 44, kur[0])
    c.px(24, 42, stl[3])
    c.px(25, 43, kur[2])

    # Front central forged leg coming forward (x=14..17, y=26..45)
    c.rect(14, 26, 17, 45, kur[0])
    c.vline(15, 27, 44, stl[4])
    c.vline(16, 27, 44, kur[2])
    c.px(15, 32, org[3])  # rivet catching warm firelight
    c.px(15, 39, org[2])

    # --- Cast-Iron Fire Basket / Ribbed Cresset Cage (x=6..25, y=15..27) ---
    # Lower cast-iron bowl base (x=10..21, y=24..27)
    c.poly([(10, 24), (21, 24), (19, 27), (12, 27)], kur[0])
    c.hline(11, 20, 25, stl[2])
    c.hline(12, 16, 25, stl[4])

    # Flared iron cage basket filled with glowing red-orange coals (y=16..24)
    cage_pts = [
        (6, 16), (25, 16),
        (22, 24), (9, 24),
    ]
    c.poly(cage_pts, kur[0])
    # Glowing bed of burning charcoal & pine-resin wood visible inside cage (y=17..23)
    coal_pts = [
        (8, 17), (23, 17),
        (20, 23), (11, 23),
    ]
    c.poly(coal_pts, red[2])
    for cy in range(18, 23):
        for cx in range(10, 22):
            if c.get_alpha(cx, cy) == 255:
                v = (cx * 5 + cy * 3) % 4
                if v == 0:
                    c.px(cx, cy, org[4])
                elif v == 1:
                    c.px(cx, cy, org[3])
                elif v == 2:
                    c.px(cx, cy, red[3])
    # Crossed charred resinous logs sticking slightly above rim
    c.line(10, 18, 19, 15, dwd[1])
    c.line(21, 18, 12, 15, dwd[0])

    # Vertical wrought-iron cage bars wrapping IN FRONT of the glowing coals!
    bar_specs = [
        (7, 16, 10, 24, True),
        (11, 16, 12, 24, True),
        (15, 16, 15, 24, True),
        (19, 16, 18, 24, False),
        (24, 16, 21, 24, False),
    ]
    for x0, y0, x1, y1, lit in bar_specs:
        c.line(x0, y0, x1, y1, kur[0])
        c.line(x0 + (1 if x0 < 16 else 0), y0 + 1, x1 + (1 if x0 < 16 else 0), y1 - 1, stl[3] if lit else kur[2])

    # Upper iron rim hoop with spiked corner finials & warm firelight reflection (y=15..17)
    c.hline(6, 25, 16, kur[0])
    c.hline(7, 24, 17, stl[3])
    c.hline(8, 16, 16, org[3])  # warm orange rim reflection on inner lip
    c.hline(7, 13, 17, stl[4])
    # Corner iron spikes on cresset rim
    for sx in (6, 15, 25):
        c.px(sx, 14, stl[4] if sx <= 15 else stl[3])
        c.px(sx, 15, kur[1])

    # --- Dynamic Multi-Tongued Crackling Flame Plume (x=8..23, y=1..17) ---
    # 1) Outer crimson / deep amber flame aura
    flame_outer = [
        (15, 3), (18, 6), (21, 5),
        (23, 10), (22, 16),
        (9, 16), (8, 11),
        (10, 6), (13, 8),
    ]
    c.poly(flame_outer, org[1])
    c.auto_outline_mask(7, 2, 24, 15, red[1])

    # 2) Mid bright vermilion-orange dancing tongues
    flame_mid = [
        (15, 4), (18, 8), (20, 7),
        (21, 12), (20, 16),
        (11, 16), (10, 11),
        (11, 8), (13, 9),
    ]
    c.poly(flame_mid, org[3])

    # 3) Brilliant golden-amber inner flame tongues
    flame_gold = [
        (15, 6), (17, 10), (19, 9),
        (19, 15), (12, 15),
        (12, 10), (14, 10),
    ]
    c.poly(flame_gold, org[4])
    c.vline(15, 5, 15, org[5])
    c.vline(16, 7, 15, org[5])
    c.vline(13, 10, 15, org[5])
    c.vline(18, 10, 15, org[5])

    # 4) White-hot roaring core at base of flame (y=12..16)
    c.ellipse(15.5, 14.2, 3.2, 2.0, org[5])
    c.rect(14, 13, 17, 15, crm[6])
    c.px(15, 12, crm[6])
    c.px(16, 12, org[5])

    # 5) Crackling rising sparks & detached flame wisps
    c.px(15, 1, org[4])
    c.px(14, 2, org[5])
    c.px(10, 4, org[4])
    c.px(11, 3, red[3])
    c.px(21, 3, org[5])
    c.px(22, 4, red[2])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-st-drain — 48x16px (3x1, Class C, decal)
# 석조 거리 빗물 배수로 석판(바닥) — Walkable carved granite street drainage
# channel slab with slotted water grates. (Flat ground decal, zero drop shadow)
# ---------------------------------------------------------------------------
def make_st_drain() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    gls = R["glass"]
    ink = R["ink"]
    mos = R["moss"]

    # Flush irregular stone-joint outer slab footprint (x=0..47, y=1..14)
    c.rect(0, 1, 47, 14, flg[0])
    # Subtle stepped masonry edge notches at y=0 and y=15 so it keys into street flagstones
    for bx0, bx1 in ((1, 14), (17, 30), (33, 46)):
        c.hline(bx0, bx1, 0, flg[1])
        c.hline(bx0, bx1, 15, flg[0])
    # Trim 4 outer corners by 1px for crisp fitted masonry look
    for cx, cy in ((0, 0), (47, 0), (0, 15), (47, 15)):
        c.px(cx, cy, None)

    # --- Top & Bottom Carved Granite Curb Rails (3 fitted blocks: 0..15, 16..31, 32..47) ---
    for seg in range(3):
        x0 = seg * 16
        x1 = x0 + 15
        # Upper stone curb border (y=1..3)
        c.rect(x0 + 1, 1, x1 - 1, 3, stn[4])
        c.hline(x0 + 1, x1 - 1, 1, stn[6])  # top-left bevel highlight
        c.px(x0 + 1, 2, stn[5])
        c.hline(x0 + 1, x1 - 1, 3, stn[2])  # inner step-down bevel

        # Lower stone curb border (y=12..14)
        c.rect(x0 + 1, 12, x1 - 1, 14, stn[3])
        c.hline(x0 + 1, x1 - 1, 12, stn[5])  # inner lip catching top-left light!
        c.hline(x0 + 1, x1 - 1, 14, flg[1])

        # Vertical stone block mortar joints between the 3 tiles
        c.vline(x0, 1, 14, flg[0])
        c.vline(x1, 1, 14, flg[1])

    # --- Sunken Inner Drainage Trough & Three Slotted Stone/Iron Grate Panels (y=4..11) ---
    c.rect(1, 4, 46, 11, ink[0])

    # Heavy granite cross-bridge dividers at x=15..16 and x=31..32
    for dx in (15, 31):
        c.rect(dx, 3, dx + 1, 12, flg[1])
        c.vline(dx, 4, 11, stn[4])
        c.vline(dx + 1, 4, 11, stn[2])

    # Three recessed slotted drainage grates: (2..14), (17..30), (33..45)
    grate_ranges = [(2, 14), (17, 30), (33, 45)]
    for gx0, gx1 in grate_ranges:
        # Recessed grate frame
        c.rect(gx0, 4, gx1, 11, pav[2])
        c.hline(gx0, gx1, 4, flg[0])   # cast inner lip shadow from top curb!
        c.hline(gx0, gx1, 5, pav[3])
        c.hline(gx0, gx1, 11, pav[1])
        # Central horizontal stone/iron spine rib across the grate (y=7..8)
        c.hline(gx0, gx1, 7, stn[4])
        c.hline(gx0, gx1, 8, pav[2])

        # Parallel vertical drainage slots with dark wet water shimmer inside
        for sx in range(gx0 + 1, gx1, 2):
            # Upper slot (y=5..6)
            c.px(sx, 5, ink[0])
            c.px(sx, 6, gls[1] if (sx % 4 == 1) else ink[0])
            # Lower slot (y=9..10)
            c.px(sx, 9, ink[0])
            c.px(sx, 10, gls[2] if (sx % 6 == 3) else gls[0])
            # Bevel highlight on adjacent grate bar (sx + 1)
            if sx + 1 <= gx1 - 1:
                c.px(sx + 1, 5, stn[4])
                c.px(sx + 1, 6, pav[3])
                c.px(sx + 1, 9, stn[4])
                c.px(sx + 1, 10, pav[3])

        # Subtle water glints & damp moss in recessed corners
        c.px(gx0 + 3, 6, gls[4])
        c.px(gx1 - 3, 10, gls[3])
        c.px(gx0, 11, mos[1])
        c.px(gx0 + 1, 11, mos[2])

    # Extra damp moss specks on mortar joints
    c.px(15, 3, mos[2])
    c.px(16, 12, mos[3])
    c.px(31, 12, mos[2])
    c.px(32, 3, mos[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-st-bar", 3, 2, "Class A", make_st_bar),
    ("mu-w02-st-arch", 4, 3, "Class A", make_st_arch),
    ("mu-w02-st-well", 3, 3, "Class A", make_st_well),
    ("mu-w02-st-sedan", 4, 3, "Class A", make_st_sedan),
    ("mu-w02-st-horse", 3, 2, "Class A", make_st_horse),
    ("mu-w02-st-drum", 2, 2, "Class A", make_st_drum),
    ("mu-w02-st-tree", 4, 4, "Class B", make_st_tree),
    ("mu-w02-st-sign", 2, 3, "Class A", make_st_sign),
    ("mu-w02-st-braz", 2, 3, "Class A", make_st_braz),
    ("mu-w02-st-drain", 3, 1, "Class C (decal)", make_st_drain),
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
    cell_w, cell_h = 316, 352
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b09 Street, Checkpoint & Nightwatch (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
