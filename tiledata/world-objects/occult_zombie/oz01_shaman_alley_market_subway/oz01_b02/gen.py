#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b02.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b02
Title: 한국 낡은 골목길·전봇대·연탄·재활용 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front face, moody overcast top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w01-aly-pole — 32x64px (2x4, Class A)
# 전선·전단지 덕지덕지 붙은 콘크리트 전봇대 — Weathered grey Korean concrete
# utility pole wrapped in tangled cables and flyers.
# ---------------------------------------------------------------------------
def make_aly_pole() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    con = R["concrete"]
    pav = R["pavement"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    gls = R["glass"]
    mos = R["moss"]

    # Grounded elliptical base shadow
    c.ellipse(15.5, 59.5, 11.5, 3.2, ink[0])
    c.ellipse(15.5, 59.5, 8.5, 2.2, kur[0])

    # Concrete base collar & damp alley moss at foot (y=55..61)
    c.ellipse(15.5, 58.0, 6.2, 2.6, ink[0])
    c.rect(10, 55, 21, 58, ink[0])
    for y in range(55, 59):
        c.px(11, y, pav[2])
        c.px(12, y, pav[4])
        c.px(13, y, pav[3])
        c.px(14, y, pav[3])
        c.px(15, y, pav[2])
        c.px(16, y, pav[2])
        c.px(17, y, pav[1])
        c.px(18, y, pav[1])
        c.px(19, y, mos[2] if y >= 56 else pav[1])
        c.px(20, y, mos[1] if y >= 56 else pav[2])
    c.hline(12, 19, 59, ink[0])
    c.px(12, 58, mos[3])
    c.px(13, 58, mos[2])
    c.px(18, 58, mos[1])

    # Fallen wet flyer at foot of pole (x=6..10, y=58..60)
    c.rect(5, 58, 9, 60, ink[0])
    c.rect(6, 58, 8, 59, wht[3])
    c.px(7, 59, red[2])

    # --- Tapered Cylindrical Concrete Utility Pole ---
    # Upper section (y=5..26, x=12..19, width=8)
    for y in range(5, 27):
        c.px(12, y, ink[0])
        c.px(13, y, con[3])
        c.px(14, y, con[5])  # top-left overcast highlight
        c.px(15, y, con[4])
        c.px(16, y, con[3])
        c.px(17, y, con[2])
        c.px(18, y, con[1])  # core shadow
        c.px(19, y, ink[0])
        if y in (12, 20):  # concrete form seam ring
            c.hline(13, 18, y, con[1])
            c.px(14, y, con[3])

    # Lower wider section (y=27..55, x=11..20, width=10)
    for y in range(27, 56):
        c.px(11, y, ink[0])
        c.px(12, y, con[3])
        c.px(13, y, con[5])
        c.px(14, y, con[4])
        c.px(15, y, con[3])
        c.px(16, y, con[3])
        c.px(17, y, con[2])
        c.px(18, y, con[1])
        c.px(19, y, con[2])  # rim bounce
        c.px(20, y, ink[0])
        if y in (27, 37):
            c.hline(12, 19, y, con[1])
            c.px(13, y, con[3])

    # Hairline weather cracks & rust drip on concrete
    c.px(15, 22, con[1])
    c.px(16, 23, con[1])
    c.px(16, 24, aka[3])
    c.px(16, 25, cha[3])

    # 3/4 Elliptical Concrete Pole Top Cap (y=3..6)
    c.ellipse(15.5, 4.5, 4.2, 2.1, ink[0])
    c.ellipse(15.5, 4.5, 3.1, 1.3, con[5])
    c.hline(13, 16, 4, con[6])
    c.px(15, 4, stl[2])  # top grounding cap pin

    # --- Korean Yellow/Black Diagonal Hazard Skirt Sheet (y=46..55) ---
    for y in range(46, 56):
        for x in range(12, 20):
            stripe = ((x + y) // 2) % 2 == 0
            if stripe:
                col = cha[7] if x <= 14 else (cha[6] if x <= 17 else cha[5])
            else:
                col = kur[2] if x <= 14 else (kur[1] if x <= 17 else kur[0])
            c.px(x, y, col)
    # Steel strapping bands top & bottom of hazard wrap
    c.hline(11, 20, 46, stl[2])
    c.px(13, 46, stl[5])
    c.hline(11, 20, 55, stl[1])
    c.px(13, 55, stl[4])

    # --- Upper Galvanized Steel Cross-Arms & Insulators (y=8..16) ---
    # Upper cross-arm (x=3..28, y=10..12)
    c.rect(3, 10, 28, 13, ink[0])
    c.hline(4, 27, 11, stl[5])  # 3/4 top flange
    c.hline(4, 27, 12, stl[2])  # front vertical face
    # Diagonal steel V-brace supporting cross-arm (y=13..18)
    c.line(8, 13, 13, 18, stl[2])
    c.line(23, 13, 18, 18, stl[1])
    c.px(10, 15, stl[4])
    # Pole U-bolt clamp + rust
    c.rect(12, 10, 19, 13, stl[1])
    c.hline(13, 18, 11, stl[4])
    c.px(15, 12, aka[3])

    # 4 upright ceramic/glass pin insulators on top of cross-arm
    for ix in (5, 9, 22, 26):
        c.rect(ix - 1, 7, ix + 1, 10, ink[0])
        c.px(ix, 7, cwh[5])
        c.px(ix, 8, gls[5])
        c.px(ix, 9, gls[3])

    # Secondary lower cable bracket bar (x=6..24, y=17..19)
    c.rect(6, 17, 24, 19, ink[0])
    c.hline(7, 23, 18, stl[4])

    # --- Pole-Mounted Telecom Junction Box on Right (x=19..26, y=21..30) ---
    c.rect(19, 21, 26, 30, ink[0])
    # 3/4 top lid (y=22..23)
    c.rect(20, 22, 25, 23, stl[5])
    c.px(20, 22, stl[6])
    # Front door (y=24..29)
    c.rect(20, 24, 25, 29, stl[3])
    c.vline(25, 24, 29, stl[2])
    c.px(21, 25, cha[6])  # warning sticker
    c.px(22, 25, red[3])
    c.hline(21, 24, 27, stl[1])  # louver vent

    # Vertical steel conduit pipe running down left edge of pole (x=10..11, y=19..54)
    c.vline(10, 19, 54, ink[0])
    for y in range(19, 54):
        c.px(11, y, stl[4] if y % 7 != 0 else stl[1])

    # --- Tangled Black Telecom Cable Coils & Drooping Loops (y=12..34) ---
    # Left messy coiled cable bundle hanging off cross-arm/pole (x=4..12, y=14..31)
    c.ellipse_ring(8.5, 23.0, 4.5, 6.2, 2.3, 4.0, kur[0])
    c.ellipse_ring(9.0, 22.5, 4.0, 5.5, 2.2, 3.6, kur[2])
    c.px(5, 20, kur[4])
    c.px(5, 21, kur[3])
    c.px(6, 18, kur[3])
    # Drooping wires from upper insulators to coil & off-pole stubs
    c.line(5, 10, 9, 17, kur[0])
    c.line(9, 10, 12, 16, kur[1])
    c.line(22, 10, 19, 17, kur[0])
    c.line(26, 10, 23, 21, kur[1])
    # Right lower cable loop beneath telecom box (x=19..27, y=30..36)
    c.line(21, 30, 25, 34, kur[0])
    c.line(25, 34, 22, 36, kur[1])
    c.line(22, 36, 19, 34, kur[0])
    c.px(24, 33, kur[3])

    # --- Plastered Illegal Flyers, Loan Stickers & Duct Tape (y=28..45) ---
    # White flyer top-left (x=12..16, y=29..34)
    c.rect(12, 29, 16, 34, wht[5])
    c.hline(13, 15, 30, red[3])  # bold red header
    c.hline(13, 15, 32, ink[1])
    c.px(16, 34, wht[2])  # curled corner

    # Pink loan sticker overlapping right (x=15..19, y=32..36)
    c.rect(15, 32, 19, 36, pnk[4])
    c.hline(16, 18, 33, red[1])
    c.hline(16, 18, 35, wht[5])

    # Blue flyer lower-left with torn bottom (x=12..17, y=36..42)
    c.rect(12, 36, 17, 41, blu[4])
    c.hline(12, 16, 36, blu[5])
    c.hline(13, 16, 38, wht[5])
    c.hline(13, 15, 40, blu[1])
    c.px(12, 42, blu[3])  # torn flap hanging

    # Yellow quick-service sticker right (x=16..19, y=40..44)
    c.rect(16, 40, 19, 44, cha[7])
    c.hline(17, 18, 41, ink[0])
    c.hline(17, 18, 43, red[2])

    # Grey duct-tape wrap holding flyers & cables at y=35
    c.hline(11, 20, 35, stl[4])
    c.px(11, 35, ink[0])
    c.px(20, 35, ink[0])

    # Pole ID aluminum yellow plate at y=23..26 on pole front
    c.rect(14, 21, 17, 25, ink[0])
    c.rect(15, 22, 16, 24, cha[7])
    c.px(15, 23, ink[0])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-aly-bins — 48x32px (3x2, Class A)
# 종량제 봉투·재활용 박스 쌓인 골목 쓰레기장 — Cluster of tied blue trash bags,
# flattened cardboard boxes, and green recycling crates.
# ---------------------------------------------------------------------------
def make_aly_bins() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    wod = R["wood"]
    red = R["red"]
    mapl = R["maple"]
    stl = R["steel"]

    # Broad grounded contact shadow + wet garbage stain
    c.ellipse(23.5, 26.5, 21.5, 4.0, ink[0])
    c.ellipse(15.0, 27.5, 11.0, 2.8, asp[0])
    c.ellipse(34.0, 27.0, 10.5, 2.8, asp[0])

    # --- Back-Left: Stacked Green Plastic Korean Recycling/Soju Crates (x=3..21, y=4..25) ---
    # Lower green crate visible at base (x=3..20, y=16..25)
    c.rect(3, 16, 20, 25, ink[0])
    c.rect(4, 17, 19, 24, grn[1])
    for gx in range(5, 19, 3):
        c.vline(gx, 18, 23, grn[2])
        c.vline(gx + 1, 18, 23, ink[0])  # lattice slots

    # Upper green crate stacked slightly shifted (x=4..22, y=5..19)
    c.rect(4, 5, 22, 19, ink[0])
    # 3/4 Top hollow rectangular rim (y=6..11)
    c.rect(5, 6, 21, 11, grn[3])
    c.hline(5, 21, 6, grn[4])
    c.vline(5, 6, 11, grn[4])
    # Dark interior hollow packed with glass/PET bottles (x=7..19, y=7..10)
    c.rect(7, 7, 19, 10, ink[0])
    # Green soju bottles & clear PET bottles sticking up from crate
    for bx, col_hi, col_mid in (
        (8, fol[6], fol[4]),
        (11, gls[6], gls[4]),
        (14, fol[5], fol[3]),
        (17, cwh[5], gls[5]),
    ):
        c.rect(bx, 4, bx + 1, 9, ink[0])
        c.px(bx, 4, wht[6])  # bottle cap
        c.px(bx, 5, col_hi)
        c.px(bx, 6, col_mid)
        c.px(bx, 7, col_mid)
        c.px(bx, 8, col_hi)
    # Upper crate front face with molded handles & vertical ribs (y=12..18)
    c.rect(5, 12, 21, 18, grn[2])
    c.hline(5, 21, 12, grn[3])
    c.rect(11, 13, 15, 14, ink[0])  # front hand-grip cutout
    for gx in (6, 9, 17, 19):
        c.vline(gx, 13, 17, grn[3])
        c.vline(gx + 1, 14, 17, grn[1])

    # --- Back-Right: Tied Stack of Flattened Corrugated Cardboard Boxes (x=24..44, y=7..24) ---
    c.rect(24, 7, 44, 24, wod[0])
    # 3/4 Top flattened cardboard sheet (x=25..43, y=8..15)
    c.rect(25, 8, 43, 15, cha[5])
    c.hline(25, 43, 8, cha[6])
    c.vline(25, 8, 15, cha[6])
    # Printed red parcel mark & white shipping sticker on top cardboard
    c.rect(28, 10, 32, 12, wht[5])
    c.px(29, 11, ink[1])
    c.hline(36, 40, 10, mapl[4])
    c.hline(36, 39, 12, cha[3])
    # Fold seam across top cardboard flap
    c.hline(26, 42, 13, cha[3])

    # Front & layered corrugated edges of stacked flattened boxes (y=16..23)
    for y in range(16, 24):
        row_col = cha[4] if y % 2 == 0 else cha[2]
        c.hline(25, 43, y, row_col)
        # Corrugated flute dots
        for x in range(26, 43, 2):
            if y % 2 == 1:
                c.px(x, y, wod[1])
    # White polypropylene binding twine tied crosswise over cardboard stack
    c.vline(30, 8, 23, wht[5])
    c.vline(39, 8, 23, wht[5])
    c.hline(25, 43, 11, wht[6])

    # --- Front-Center: Plump Tied Blue Korean Volume-Rate Garbage Bag (종량제 봉투, x=11..27, y=12..29) ---
    # Tied bunny-ear plastic knot at top (x=17..22, y=10..13)
    c.line(16, 10, 18, 13, ink[0])
    c.line(22, 10, 20, 13, ink[0])
    c.px(17, 11, blu[5])
    c.px(18, 12, blu[4])
    c.px(21, 11, blu[4])
    c.px(20, 12, blu[3])
    c.hline(17, 21, 13, ink[0])  # cinched neck tie

    # Bulging 3/4 plastic bag body
    c.ellipse(19.0, 21.5, 8.2, 7.6, ink[0])
    c.ellipse(19.0, 21.5, 7.2, 6.6, blu[2])
    # 3/4 top-left glossy plastic highlights
    c.ellipse(17.5, 18.5, 4.8, 3.2, blu[3])
    c.ellipse(16.5, 17.5, 2.8, 1.8, blu[4])
    c.hline(15, 18, 17, blu[5])
    # Lower shadow & plastic crease folds
    for x in range(13, 26):
        if c.get_alpha(x, 26) == 255:
            c.px(x, 26, blu[1])
        if c.get_alpha(x, 27) == 255:
            c.px(x, 27, blu[0])
    c.line(14, 21, 16, 24, blu[1])
    c.line(23, 19, 24, 24, blu[1])
    # Iconic printed white municipal 종량제 text panel on front belly
    c.rect(16, 20, 22, 24, wht[5])
    c.hline(17, 21, 21, blu[3])
    c.hline(17, 20, 23, red[3])

    # --- Front-Right: Smaller Translucent White/Cyan Plastic Trash Bag (x=27..39, y=16..29) ---
    # Bunny-ear knot
    c.px(32, 15, ink[0])
    c.px(34, 15, ink[0])
    c.px(32, 16, cwh[5])
    c.px(34, 16, cwh[4])
    c.ellipse(33.0, 23.0, 6.0, 5.6, ink[0])
    c.ellipse(33.0, 23.0, 5.0, 4.6, cwh[3])
    c.ellipse(31.8, 21.0, 3.0, 2.2, cwh[5])
    # Subtle colorful trash shapes visible faintly inside translucent bag
    c.rect(33, 22, 35, 24, red[4])
    c.rect(30, 23, 32, 25, gls[4])
    c.hline(30, 36, 26, cwh[1])

    # Stray crushed beverage can on left foreground (x=6..9, y=26..28)
    c.rect(6, 26, 9, 28, ink[0])
    c.px(7, 27, red[4])
    c.px(8, 27, stl[5])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-aly-ac — 32x32px (2x2, Class A)
# 녹슨 철제 앵글 위 낡은 에어컨 실외기 — Grimy beige outdoor air-conditioner
# unit streaked with rust and dripping hose.
# ---------------------------------------------------------------------------
def make_aly_ac() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    blu = R["blue"]
    red = R["red"]
    gls = R["glass"]

    # Grounded shadow beneath angle-iron stand + wet condensation drip puddle on right
    c.ellipse(14.5, 28.0, 12.0, 2.8, ink[0])
    # Wet cyan-dark condensation puddle (x=21..30, y=27..30)
    c.ellipse(25.5, 28.5, 4.5, 1.8, gls[1])
    c.hline(23, 28, 28, gls[2])
    c.px(25, 28, gls[5])  # water glint
    c.px(27, 29, gls[4])

    # --- Rusted Slotted-Angle Iron Stand (x=3..25, y=21..29) ---
    # Back legs (x=5..6, x=22..23, y=22..27)
    for lx in (5, 22):
        c.rect(lx, 22, lx + 1, 27, ink[0])
        c.px(lx, 23, stl[2])
        c.px(lx, 25, cha[3])

    # Horizontal angle-iron crossbar frame at y=22..24
    c.rect(3, 22, 25, 24, ink[0])
    c.hline(4, 24, 23, stl[3])
    for rx in (7, 12, 17, 21):
        c.px(rx, 23, aka[3])  # rusted bolt holes

    # Front left & front right angle-iron legs with black rubber pads (y=22..29)
    for lx in (3, 23):
        c.rect(lx, 22, lx + 2, 29, ink[0])
        c.vline(lx + 1, 22, 27, stl[3])
        c.px(lx + 1, 24, aka[4])  # rust patch
        c.px(lx + 1, 26, cha[3])
        c.hline(lx, lx + 2, 28, kur[1])  # rubber vibration pad

    # --- Main Grimy Beige Outdoor AC Unit Cabinet (x=3..25, y=4..22) ---
    c.rect(3, 4, 25, 22, ink[0])

    # 3/4 Top Lid Plane (x=4..24, y=5..9)
    c.rect(4, 5, 24, 9, yel[4])
    c.hline(4, 24, 5, yel[5])  # bright top-left highlight edge
    c.vline(4, 5, 9, yel[5])
    # Stamped reinforcing grooves on top sheet metal
    c.hline(6, 22, 7, yel[2])
    c.hline(6, 22, 8, crm[4])
    # Rust pooling around top corner screws
    for sx, sy in ((5, 6), (23, 6), (5, 9), (23, 9)):
        c.px(sx, sy, aka[3])
    c.px(6, 9, cha[4])
    c.px(15, 9, cha[4])
    c.px(22, 8, org[3])

    # Bevel seam between top plane and front vertical face (y=10)
    c.hline(4, 24, 10, crm[5])
    c.px(15, 10, aka[4])
    c.px(22, 10, cha[4])

    # Front Vertical Face (x=4..24, y=11..21)
    c.rect(4, 11, 24, 21, yel[3])
    c.vline(24, 11, 21, yel[1])  # right edge shade
    c.hline(4, 24, 21, yel[1])   # bottom lip shade

    # Vertical panel divider between fan bay and compressor bay (x=18)
    c.vline(18, 11, 21, yel[1])

    # --- Circular Fan Cavity & Wire Guard Grille (cx=11.0, cy=16.0, r=5.0) ---
    c.ellipse(11.0, 16.0, 5.2, 4.8, ink[0])
    c.ellipse(11.0, 16.0, 4.3, 4.0, kur[0])
    # 3 dark grey curved fan blades inside cavity
    c.ellipse(11.0, 16.0, 1.4, 1.4, stl[3])  # center hub
    # Blade 1 (top-left)
    c.rect(8, 13, 10, 14, stl[3])
    c.px(9, 13, stl[4])
    # Blade 2 (top-right)
    c.rect(12, 14, 14, 15, stl[2])
    c.px(13, 14, stl[3])
    # Blade 3 (bottom)
    c.rect(10, 18, 12, 19, stl[2])
    # Fine horizontal wire mesh bars across fan opening
    for gy in (13, 15, 17, 19):
        for gx in range(7, 16):
            dx = (gx - 11.0) / 4.5
            dy = (gy - 16.0) / 4.2
            if dx * dx + dy * dy <= 1.0:
                if (gx + gy) % 2 == 0:
                    c.px(gx, gy, crm[3])
    c.vline(11, 12, 20, crm[2])  # center vertical guard wire
    c.px(11, 16, stl[5])  # center cap nut

    # --- Right Compressor Bay: Faded Logo, Louvers & Rust Streaks (x=19..23, y=12..20) ---
    # Faded Korean brand emblem badge
    c.rect(20, 12, 22, 13, blu[3])
    c.px(22, 12, red[3])
    # Stamped louver slots
    for ly in (15, 17, 19):
        c.hline(20, 23, ly, yel[1])
    # Orange-brown rust streaks dripping from top seam & screws
    c.vline(15, 11, 13, cha[4])
    c.vline(22, 11, 16, cha[4])
    c.px(22, 14, aka[3])
    c.px(5, 11, cha[4])
    c.px(5, 12, org[2])

    # --- Right-Side Refrigerant Pipes & Dripping Drain Hose (x=25..29, y=12..27) ---
    # Side valve cover box (x=25..27, y=13..18)
    c.rect(25, 13, 27, 18, ink[0])
    c.rect(25, 14, 26, 17, yel[2])
    # Insulated foam refrigerant pipe curving up/back (x=27..29, y=9..16)
    c.vline(28, 9, 15, ink[0])
    c.vline(27, 10, 15, kin[3])
    c.px(27, 12, aka[5])  # exposed copper pipe glint inside cracked foam
    # Thin flexible drain hose hanging down to puddle (x=26..28, y=18..26)
    c.line(26, 18, 27, 25, crm[3])
    c.vline(28, 19, 25, ink[0])
    c.px(27, 26, gls[5])  # falling water droplet

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-aly-pot — 48x32px (3x2, Class B)
# 스티로폼 상자·고무대야 골목 텃밭 화분 — Classic Korean alley row of white
# foam boxes and red plastic tubs growing green peppers.
# ---------------------------------------------------------------------------
def make_aly_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    soi = R["soil"]
    mos = R["moss"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]

    # Grounded contact shadows beneath both planters
    c.ellipse(13.0, 27.5, 11.5, 3.0, ink[0])
    c.ellipse(34.5, 27.5, 10.5, 3.0, ink[0])

    # --- Left Container: White Styrofoam Box Planter (스티로폼 상자, x=2..23, y=14..28) ---
    c.rect(2, 14, 23, 28, ink[0])
    # 3/4 Top thick molded foam rim (x=3..22, y=15..19)
    c.rect(3, 15, 22, 19, wht[5])
    c.hline(3, 22, 15, wht[6])
    c.vline(3, 15, 19, wht[6])
    c.hline(3, 22, 19, wht[4])
    # Dark damp potting soil inside rim (x=5..20, y=16..18)
    c.rect(5, 16, 20, 18, soi[0])
    for sx in range(6, 20, 2):
        c.px(sx, 17, soi[1])
        c.px(sx + 1, 16, soi[2])

    # Front vertical molded styrofoam wall (x=3..22, y=20..27)
    c.rect(3, 20, 22, 27, wht[4])
    c.hline(3, 22, 20, wht[5])
    c.vline(22, 20, 27, cwh[2])  # right side shade
    # Vertical molded foam ribs
    for rx in (6, 10, 15, 19):
        c.vline(rx, 21, 26, cwh[2])
        c.vline(rx + 1, 21, 26, wht[5])
    # Brown packing-tape repair strip wrapped around cracked right corner (x=17..22, y=22..24)
    c.rect(17, 22, 22, 23, cha[5])
    c.hline(17, 22, 23, cha[4])
    # Alley mud & green moss staining bottom edge of white foam box
    for mx in range(3, 23):
        c.px(mx, 27, mos[2] if mx % 3 == 0 else wht[2])
        if mx % 4 == 1:
            c.px(mx, 26, mos[3])

    # --- Right Container: Red Round Rubber Tub Planter (빨간 고무대야, x=25..45, y=15..29) ---
    # Tapered cylindrical tub body (y=18..28)
    for y in range(18, 29):
        shrink = 1 if y >= 25 else 0
        x0 = 26 + shrink
        x1 = 44 - shrink
        c.px(x0, y, red[0])
        c.px(x1, y, red[0])
        for x in range(x0 + 1, x1):
            if x <= x0 + 3:
                col = red[3]
            elif x <= x0 + 6:
                col = red[4]  # curved front-left sheen
            elif x <= x1 - 4:
                col = red[2]
            else:
                col = red[1]
            if y >= 27:
                col = red[1]
            c.px(x, y, col)
    c.hline(27, 43, 28, red[0])

    # 3/4 Elliptical Rolled Red Plastic Rim (cx=35.0, cy=18.0, rx=9.8, ry=3.5)
    c.ellipse(35.0, 18.0, 9.8, 3.6, red[0])
    c.ellipse(35.0, 18.0, 8.8, 2.7, red[4])
    c.hline(29, 36, 16, red[5])  # bright specular rolled lip highlight
    # Rich dark soil filling the tub interior
    c.ellipse(35.0, 18.2, 7.3, 1.9, soi[0])
    for sx in range(29, 41, 2):
        c.px(sx, 18, soi[1])
        c.px(sx + 1, 18, soi[2])

    # --- Bamboo/Wood Support Stakes & Lush Chili Pepper Bushes (고추 모종, y=2..18) ---
    # Support stakes rising out of soil
    for stk_x, top_y, bot_y in ((9, 4, 17), (17, 5, 17), (31, 4, 18), (39, 5, 18)):
        c.vline(stk_x, top_y, bot_y, cha[5])
        c.px(stk_x, top_y, cha[7])

    def draw_pepper_bush(cx_b: int, base_y: int, top_y: int, spread: int, ripe_coords: list[tuple[int, int]], green_coords: list[tuple[int, int]]) -> None:
        # Woody green main stem
        c.vline(cx_b, top_y + 3, base_y, fol[1])
        c.vline(cx_b - 1, top_y + 4, base_y, grn[2])
        # Layered foliage clusters (dark outline -> mid green -> bright top leaves)
        clusters = [
            (cx_b, top_y + 5, spread, 3.4),
            (cx_b - 2, top_y + 3, spread - 1.2, 2.6),
            (cx_b + 2, top_y + 4, spread - 1.2, 2.6),
            (cx_b, top_y + 1, spread - 1.8, 2.0),
        ]
        for lx, ly, rx, ry in clusters:
            c.ellipse(lx, ly, rx + 0.8, ry + 0.8, fol[0])
        for lx, ly, rx, ry in clusters:
            c.ellipse(lx, ly, rx, ry, grn[2])
            c.ellipse(lx - 0.6, ly - 0.6, max(1.0, rx - 1.0), max(0.9, ry - 0.8), grn[3])
        # Individual crisp pixel leaf highlights on top crown
        for hx, hy in (
            (cx_b - 2, top_y),
            (cx_b - 1, top_y),
            (cx_b + 1, top_y + 1),
            (cx_b - 3, top_y + 2),
            (cx_b, top_y + 2),
            (cx_b + 2, top_y + 3),
        ):
            c.px(hx, hy, grn[4])
        c.px(cx_b - 1, top_y + 1, grn[5])

        # Hanging red ripe chili peppers (2-3px curved pods)
        for px_r, py_r in ripe_coords:
            c.px(px_r, py_r, red[4])
            c.px(px_r, py_r + 1, red[3])
            c.px(px_r + 1, py_r + 2, mapl[3])
        # Hanging bright green chili peppers
        for px_g, py_g in green_coords:
            c.px(px_g, py_g, lwn[5])
            c.px(px_g, py_g + 1, lwn[4])

    # Two pepper plants in styrofoam box
    draw_pepper_bush(8, 17, 4, 4.0, [(6, 10), (10, 11)], [(8, 12)])
    draw_pepper_bush(16, 17, 3, 4.2, [(14, 9), (18, 11), (15, 13)], [(17, 9)])
    # Two pepper plants in red rubber tub
    draw_pepper_bush(31, 18, 4, 4.0, [(29, 10), (32, 12)], [(30, 13)])
    draw_pepper_bush(38, 18, 5, 3.8, [(37, 11), (40, 12)], [(36, 13), (39, 10)])

    # Red plastic twine tying stems to stakes
    c.px(9, 10, red[5])
    c.px(17, 10, wht[6])
    c.px(31, 11, red[5])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-aly-moped — 48x32px (3x2, Class A)
# 철가방 달린 낡은 배달용 오토바이 — Weathered red-and-grey delivery scooter
# fitted with a dented silver metal food box.
# ---------------------------------------------------------------------------
def make_aly_moped() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    mapl = R["maple"]
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]

    # Grounded contact shadow beneath wheels & center kickstand
    c.ellipse(24.0, 27.5, 19.5, 3.0, ink[0])
    c.hline(8, 40, 28, kur[0])

    # --- Front Wheel (cx=10.5, cy=23.0, r=5.2) & Rear Wheel (cx=35.0, cy=23.0, r=5.2) ---
    for wx in (10.5, 35.0):
        c.ellipse(wx, 23.0, 5.2, 5.2, kur[0])
        c.ellipse(wx, 23.0, 4.2, 4.2, kur[2])
        c.ellipse(wx, 23.0, 2.8, 2.8, stl[3])
        c.ellipse(wx, 23.0, 1.3, 1.3, stl[5])
        c.px(int(wx) - 2, 19, kur[3])  # tire top sheen

    # Center double-leg steel kickstand deployed on ground (x=22..26, y=24..29)
    c.line(24, 23, 22, 29, ink[0])
    c.line(25, 23, 23, 29, stl[3])
    c.hline(21, 24, 29, ink[0])

    # --- Front Mudguard Fender & Telescopic Fork (x=6..15, y=13..23) ---
    # Red curved front fender over front tire
    c.ellipse_ring(10.5, 21.5, 5.6, 4.6, 3.6, 2.8, red[0])
    for fx in range(6, 14):
        c.px(fx, 18, red[3])
        c.px(fx, 17, red[4] if fx <= 10 else red[2])
    c.px(5, 19, red[2])
    # Front fork shock tube leading down to hub
    c.line(14, 13, 11, 23, ink[0])
    c.line(13, 13, 10, 23, stl[4])

    # --- Iconic Off-White/Cream Plastic Leg Shield Fairing (씨티백 다리받이, x=12..19, y=10..23) ---
    c.rect(13, 11, 18, 22, ink[0])
    c.rect(14, 12, 17, 21, crm[4])
    c.vline(14, 12, 20, crm[5])  # front lit fairing curve
    c.vline(17, 13, 21, kin[2])  # inner legwell shade

    # --- Red Front Cowl, Headlight, Handlebars & Mirrors (x=8..19, y=3..13) ---
    # Red steering head cowl
    c.rect(10, 7, 16, 13, red[0])
    c.rect(11, 8, 15, 12, red[3])
    c.hline(11, 14, 8, red[4])
    # Rectangular glass headlight facing left-front (x=9..11, y=8..10)
    c.rect(9, 8, 11, 11, ink[0])
    c.rect(9, 9, 10, 10, yel[5])
    c.px(10, 9, gls[6])
    # Amber turn-signal blinker
    c.px(11, 11, cha[7])

    # 3/4 Handlebars & Black Grips + Chrome Round Mirrors (y=3..9)
    # Back/right mirror & grip
    c.line(15, 6, 17, 4, stl[3])
    c.rect(17, 3, 18, 4, stl[5])
    c.rect(16, 6, 18, 7, kur[1])
    # Speedometer pod (3/4 top visible)
    c.rect(12, 6, 15, 8, kur[1])
    c.px(13, 7, gls[5])
    # Front/left grip & mirror
    c.rect(11, 8, 13, 9, kur[0])
    c.line(12, 7, 10, 4, stl[4])
    c.rect(9, 3, 10, 4, stl[6])

    # --- Underbone Step-Through Frame, Engine & Chrome Exhaust Pipe (x=17..39, y=15..25) ---
    # Lower horizontal 4-stroke engine block & crankcase (x=18..26, y=20..24)
    c.rect(17, 20, 27, 24, ink[0])
    c.rect(18, 21, 25, 23, stl[3])
    c.hline(18, 24, 21, stl[5])
    c.px(21, 22, stl[1])

    # Weathered red body side frame & rear fender body (x=18..38, y=15..20)
    c.rect(18, 16, 37, 20, red[0])
    c.rect(19, 17, 36, 19, red[3])
    c.hline(20, 34, 17, red[4])
    # White/silver model stripe sticker along side cover
    c.hline(23, 30, 18, crm[5])

    # Long horizontal chrome exhaust muffler pipe running back across rear wheel (x=24..41, y=22..24)
    c.rect(24, 22, 41, 24, ink[0])
    c.hline(25, 40, 23, stl[5])
    c.px(26, 23, cha[4])  # heat/rust tint near header
    c.px(40, 23, kur[0])  # exhaust tip hole

    # Rear suspension coil spring (x=33..34, y=18..22)
    c.vline(33, 18, 22, stl[4])
    c.px(33, 19, ink[0])
    c.px(33, 21, ink[0])

    # --- Padded Black Vinyl Rider Seat with Duct-Tape Patch (x=19..29, y=12..16) ---
    c.rect(19, 12, 29, 16, kur[0])
    c.rect(20, 13, 28, 14, kur[3])  # 3/4 top seat plane
    c.hline(21, 27, 13, kur[4])
    c.hline(20, 28, 15, kur[1])     # seat side skirt
    # Silver duct-tape repair strip over torn vinyl seat
    c.vline(25, 13, 15, stl[5])

    # --- Rear Steel Luggage Rack & Iconic Silver Metal Delivery Box (철가방, x=30..44, y=5..17) ---
    # Heavy welded steel carrier rack under box (x=29..43, y=16..18)
    c.rect(29, 16, 43, 18, ink[0])
    c.hline(30, 42, 17, stl[4])

    # Dented Brushed-Aluminum Cheolgabang Chest (x=30..44, y=5..16)
    c.rect(30, 5, 44, 16, stl[0])
    # 3/4 Top Lid Plane of Metal Box (x=31..43, y=6..9)
    c.rect(31, 6, 43, 9, ibu[6])
    c.hline(31, 43, 6, ibu[7])
    c.vline(31, 6, 9, ibu[7])
    c.hline(31, 43, 9, ibu[5])
    # Top metal carrying handle arch in center of lid (x=35..39, y=4..7)
    c.rect(35, 4, 39, 6, stl[0])
    c.hline(36, 38, 5, stl[5])
    c.px(35, 7, stl[2])
    c.px(39, 7, stl[2])

    # Front/Side Vertical Aluminum Face (x=31..43, y=10..15)
    c.rect(31, 10, 43, 15, ibu[4])
    c.vline(39, 10, 15, ibu[2])  # 3/4 right-rear corner crease!
    # Right-rear face of box (x=40..43, y=10..15) shaded darker for crisp 3D box read
    c.rect(40, 10, 43, 15, ibu[3])
    # Stamped horizontal ribs, corner rivets, dent & red restaurant banner stripe
    c.hline(31, 38, 10, ibu[6])  # lid overhang lip
    c.hline(32, 38, 12, red[3])  # red painted Chinese-restaurant delivery stripe ("신속배달")
    c.px(34, 12, wht[5])
    c.px(36, 12, wht[5])
    c.hline(31, 38, 14, ibu[5])  # lower aluminum rib
    # Slight dent shadow on side
    c.px(35, 13, ibu[2])
    c.px(36, 14, ibu[2])
    # Brass/steel latch clasp on rear face
    c.px(41, 11, cha[6])
    c.px(41, 12, stl[5])

    # Rear red taillight & tiny white/blue Korean moped license plate (x=41..44, y=18..21)
    c.rect(41, 18, 43, 19, red[4])
    c.rect(41, 20, 44, 22, ink[0])
    c.rect(42, 20, 43, 21, wht[5])
    c.px(42, 21, blu[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-aly-coal — 32x32px (2x2, Class A)
# 골목 처마 밑 쌓인 검은 구멍 연탄 더미 — Neatly stacked cylindrical black
# Korean coal briquettes under a corrugated awning.
# ---------------------------------------------------------------------------
def make_aly_coal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    soi = R["soil"]

    # Grounded black coal-dust contact shadow
    c.ellipse(15.5, 27.5, 13.5, 3.2, kur[0])
    c.hline(4, 27, 29, ink[0])

    # Rusted rear angle-iron support posts under awning (x=4, x=26, y=8..26)
    c.vline(3, 9, 27, ink[0])
    c.vline(4, 9, 27, stl[2])
    c.vline(27, 9, 22, ink[0])
    c.vline(26, 9, 22, stl[1])

    def draw_briquette_col(cx_b: int, bot_y: int, layers: int, is_ash: bool = False) -> None:
        """Draw a crisp 3/4 cylindrical stack of 22-hole Korean yeontan briquettes."""
        step_h = 5
        top_cy = bot_y - layers * step_h
        x0, x1 = cx_b - 3, cx_b + 3

        # Cylinder body
        for y in range(top_cy, bot_y + 1):
            c.px(x0, y, soi[0] if is_ash else kur[0])
            c.px(x1, y, soi[0] if is_ash else kur[0])
            is_seam = ((y - top_cy) % step_h == 0) and (y != top_cy)
            for x in range(x0 + 1, x1):
                if is_ash:
                    if is_seam:
                        col = soi[2]
                    elif x == x0 + 1:
                        col = org[5]
                    elif x <= cx_b:
                        col = org[4]
                    elif x == cx_b + 1:
                        col = org[3]
                    else:
                        col = soi[2]
                else:
                    if is_seam:
                        col = kur[0]
                    elif x == x0 + 1:
                        col = kur[3]
                    elif x == x0 + 2:
                        col = kur[4]  # matte coal highlight strip
                    elif x <= cx_b + 1:
                        col = kur[2]
                    else:
                        col = kur[1]
                c.px(x, y, col)
        # Rounded cylinder bottom edge
        c.hline(x0 + 1, x1 - 1, bot_y + 1, soi[0] if is_ash else kur[0])

        # 3/4 Elliptical Top Face with Iconic Airway Holes!
        c.ellipse(float(cx_b), float(top_cy), 3.3, 2.2, soi[0] if is_ash else kur[0])
        top_fill = crm[4] if is_ash else kur[3]
        top_hi = org[5] if is_ash else kur[4]
        hole_col = soi[1] if is_ash else kur[0]
        c.ellipse(float(cx_b), float(top_cy), 2.5, 1.5, top_fill)
        c.hline(cx_b - 2, cx_b, top_cy - 1, top_hi)
        # Iconic symmetric airway hole punctures across the 3/4 circular top face
        for hx, hy in (
            (cx_b - 2, top_cy),
            (cx_b, top_cy),
            (cx_b + 2, top_cy),
            (cx_b - 1, top_cy - 1),
            (cx_b + 1, top_cy - 1),
            (cx_b - 1, top_cy + 1),
            (cx_b + 1, top_cy + 1),
        ):
            c.px(hx, hy, hole_col)

    # Back row of stacked black yeontan briquettes peeking under awning (y=11..25)
    draw_briquette_col(9, 24, 3, is_ash=False)
    draw_briquette_col(15, 24, 3, is_ash=False)
    draw_briquette_col(21, 24, 3, is_ash=False)

    # Front row of stacked black yeontan briquettes (3 neat columns, y=13..28)
    draw_briquette_col(7, 27, 3, is_ash=False)
    draw_briquette_col(14, 28, 3, is_ash=False)
    draw_briquette_col(20, 27, 2, is_ash=False)

    # Front-right: 1 spent pinkish-beige burnt ash briquette (연탄재, cx=26, bot=28)
    draw_briquette_col(26, 28, 1, is_ash=True)

    # Silver metal yeontan tongs (연탄집게) leaning against right stack (x=22..25, y=15..27)
    c.line(22, 16, 24, 26, stl[5])
    c.line(23, 16, 25, 26, stl[2])
    c.px(22, 15, stl[6])  # ring handle

    # --- Overhead Sloped Rusted Corrugated Tin Awning (처마, x=2..29, y=2..10) ---
    c.rect(2, 2, 29, 9, ink[0])
    # Sloped 3/4 corrugated roof plane (y=3..8)
    for x in range(3, 29):
        wave = x % 3
        for y in range(3, 9):
            if wave == 0:
                col = til[4] if y <= 5 else til[3]
            elif wave == 1:
                col = stl[5] if y <= 4 else stl[4]
            else:
                col = til[2] if y >= 6 else til[3]
            # Weathering & rust patches across corrugated tin
            if (x in (8, 9, 10) and y in (5, 6, 7)) or (x in (20, 21, 22) and y in (4, 5, 6)):
                col = cha[4] if wave == 1 else aka[3]
            c.px(x, y, col)
    # Top wall flashing strip (y=3)
    c.hline(3, 28, 3, stl[5])
    # Front scalloped corrugated overhang lip & cast shadow (y=9..10)
    for x in range(2, 30):
        if x % 3 == 1:
            c.px(x, 9, stl[4])
            c.px(x, 10, ink[0])
        else:
            c.px(x, 9, ink[0])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-aly-meter — 32x48px (2x3, Class A)
# 벽부형 도시가스 배관·전기 계량기함 — Yellow-painted Korean city gas pipes
# running beside rusted grey electric meter boxes.
# ---------------------------------------------------------------------------
def make_aly_meter() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    wht = R["white"]
    mos = R["moss"]

    # Grounded contact shadow along base of wall plinth & pipes
    c.ellipse(15.5, 44.5, 13.5, 2.5, ink[0])

    # --- Weathered Concrete Alley Wall Backing Slab with 3/4 Top Ledge (x=3..28, y=4..44) ---
    c.rect(3, 4, 28, 44, ink[0])
    # 3/4 Top concrete coping ledge (y=5..7)
    c.rect(4, 5, 27, 7, con[5])
    c.hline(4, 27, 5, con[6])
    c.hline(4, 27, 8, con[2])  # lip shadow under coping
    # Concrete front wall surface (y=9..43)
    c.rect(4, 9, 27, 43, con[3])
    for y in range(10, 43):
        c.px(4, y, con[4])   # left lit edge
        c.px(27, y, con[1])  # right shadow edge
        if y in (18, 28, 38):
            c.hline(5, 26, y, con[2])  # mortar/form joints
    # Lower concrete dampness & green alley moss (y=39..43)
    for x in range(4, 28):
        c.px(x, 43, pav[1])
        if x % 3 == 0:
            c.px(x, 42, mos[1])
            c.px(x, 41, mos[2])

    # --- Left Side: Yellow-Painted Korean City Gas Pipes & Gas Meter (x=5..15, y=2..45) ---
    def draw_vpipe_yellow(px_l: int, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            c.px(px_l - 1, y, ink[0])
            c.px(px_l, y, yel[5] if y % 9 != 0 else stl[4])  # bright highlight + clamp
            c.px(px_l + 1, y, cha[7] if y % 9 != 0 else stl[2])
            c.px(px_l + 2, y, cha[5])
            c.px(px_l + 3, y, ink[0])

    def draw_hpipe_yellow(x0: int, x1: int, py_t: int) -> None:
        for x in range(x0, x1 + 1):
            c.px(x, py_t - 1, ink[0])
            c.px(x, py_t, yel[5])
            c.px(x, py_t + 1, cha[7])
            c.px(x, py_t + 2, cha[5])
            c.px(x, py_t + 3, ink[0])

    # Main vertical gas riser pipe from ground to over roof coping (x=6..8, y=2..45)
    draw_vpipe_yellow(6, 2, 45)
    # 3/4 top pipe cap / elbow turning back over wall top
    c.rect(6, 2, 9, 4, cha[7])
    c.hline(6, 8, 2, yel[5])

    # Branching horizontal yellow gas pipe loop feeding gas meter (y=11..19)
    draw_hpipe_yellow(7, 13, 11)
    draw_vpipe_yellow(12, 12, 19)
    # Red butterfly shut-off valve handle on riser at y=15..17
    c.rect(5, 15, 9, 17, red[0])
    c.hline(5, 9, 16, red[4])
    c.px(7, 16, wht[5])

    # Suspended Korean Mechanical Gas Meter Box (가스계량기, x=6..15, y=19..28)
    c.rect(6, 19, 15, 28, ink[0])
    # 3/4 top cast-aluminum manifold cap (y=20..21)
    c.rect(7, 20, 14, 21, stl[5])
    # Meter body front (y=22..27)
    c.rect(7, 22, 14, 27, stl[3])
    # Odometer glass window & red index dial
    c.rect(8, 23, 13, 25, kur[0])
    c.hline(9, 11, 24, wht[6])
    c.px(12, 24, red[4])
    # Outlet pipe dropping from meter & rejoining or feeding interior wall port (y=28..35)
    draw_vpipe_yellow(11, 28, 34)
    c.rect(10, 34, 14, 36, stl[2])  # wall entry flange

    # Yellow/black "도시가스" warning sticker on wall pipe
    c.rect(6, 31, 8, 34, cha[7])
    c.px(7, 32, red[3])

    # --- Right Side: Rusted Grey Korean Electric Meter Boxes & Conduits (x=16..27, y=8..44) ---
    # Rigid electrical conduits entering top & exiting bottom
    c.vline(20, 4, 10, kur[1])
    c.vline(21, 4, 10, stl[4])
    c.vline(23, 4, 10, kur[1])
    c.vline(21, 39, 45, kur[0])
    c.vline(22, 39, 45, stl[3])

    # Upper Watt-Hour Electric Meter Box (전기 계량기함, x=16..26, y=10..27)
    c.rect(16, 10, 26, 27, ink[0])
    # 3/4 Sloped Rain-Hood Top Plane (y=11..13)
    c.rect(17, 11, 25, 13, stl[5])
    c.hline(17, 25, 11, stl[6])
    c.px(24, 12, aka[3])  # rust spot on hood
    # Front Steel Door with Rust Streaks (y=14..26)
    c.rect(17, 14, 25, 26, stl[3])
    c.hline(17, 25, 14, stl[2])  # hood overhang shadow
    c.vline(25, 14, 26, stl[2])
    # Round glass inspection window showing rotating silver watt-hour disc
    c.ellipse(21.0, 19.0, 3.3, 3.3, ink[0])
    c.ellipse(21.0, 19.0, 2.3, 2.3, gls[1])
    c.hline(20, 22, 19, wht[5])  # spinning aluminum rotor disc
    c.px(21, 19, red[3])         # rotor mark
    c.px(20, 18, gls[6])         # glass reflection glint
    # Yellow high-voltage bolt sticker & rust streaks below window
    c.px(18, 24, cha[7])
    c.px(19, 24, red[3])
    c.vline(23, 22, 26, cha[4])
    c.px(23, 23, aka[3])

    # Connecting short conduit between upper & lower box (y=27..30)
    c.rect(20, 27, 22, 30, stl[2])

    # Lower Smaller Breaker / Fuse Box (두꺼비집/단자함, x=17..26, y=30..39)
    c.rect(17, 30, 26, 39, ink[0])
    c.hline(18, 25, 31, stl[5])  # 3/4 top lip
    c.rect(18, 32, 25, 38, stl[2])
    c.vline(18, 32, 38, stl[4])
    c.px(24, 35, cha[6])  # brass padlock
    c.px(24, 36, cha[5])
    c.vline(20, 34, 38, cha[3])  # rust drip

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-aly-bench — 48x32px (3x2, Class A)
# 낡은 플라스틱 의자·평상 골목 쉼터 — Weathered wooden Korean pyeongsang
# alley platform with faded plastic stools.
# ---------------------------------------------------------------------------
def make_aly_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    mos = R["moss"]
    blu = R["blue"]
    red = R["red"]
    pnk = R["pink"]
    wht = R["white"]
    stl = R["steel"]
    grn = R["green"]
    cha = R["cha"]

    # Grounded contact shadows beneath pyeongsang & plastic stools
    c.ellipse(19.0, 25.5, 17.5, 3.5, ink[0])
    c.ellipse(40.5, 26.5, 5.5, 2.2, ink[0])
    c.ellipse(14.5, 28.5, 5.2, 2.0, ink[0])

    # --- Korean Wooden Pyeongsang Platform (평상, x=2..35, y=7..27) ---
    # Back legs peeking in shadow (x=5..7, x=31..33, y=20..23)
    for lx in (5, 18, 31):
        c.rect(lx, 20, lx + 2, 23, dwd[0])
        c.px(lx + 1, 21, wod[1])

    # 3 Sturdy Front Square Timber Legs (x=3..6, x=17..20, x=31..34, y=20..26)
    for lx in (3, 17, 31):
        c.rect(lx, 20, lx + 3, 26, dwd[0])
        c.vline(lx + 1, 21, 25, wod[3])
        c.vline(lx + 2, 21, 25, wod[2])

    # Front Horizontal Apron Rail & Cross Stretcher (x=3..34, y=19..22)
    c.rect(3, 19, 34, 22, dwd[0])
    c.hline(4, 33, 20, wod[3])
    c.hline(4, 33, 21, wod[2])

    # Broad 3/4 Slatted Wooden Deck Top Plane (x=2..35, y=7..19)
    c.rect(2, 7, 35, 19, dwd[0])
    # Perimeter timber frame border
    c.hline(3, 34, 8, flw[4])
    c.hline(3, 34, 18, flw[3])
    c.vline(3, 8, 18, flw[4])
    c.vline(34, 8, 18, wod[2])

    # Horizontal weathered wood planks inside deck (y=9..17) with dark gaps & wood grain
    for py_idx, y in enumerate(range(9, 18)):
        if py_idx % 2 == 1:
            # Plank gap / shadow groove + plank top
            for x in range(4, 34):
                col = dwd[2] if x % 7 != 0 else dwd[1]
                c.px(x, y, col)
        else:
            for x in range(4, 34):
                # Worn lighter sitting area in middle, slightly mossy damp corner back-left
                if x <= 7 and y <= 11:
                    col = mos[2] if (x + y) % 2 == 0 else ced[2]
                elif 12 <= x <= 25 and 11 <= y <= 15:
                    col = ced[5] if (x + y) % 3 != 0 else flw[4]
                else:
                    col = flw[3] if (x + py_idx) % 4 != 0 else ced[4]
                c.px(x, y, col)
            # Iron nail head dots at both ends of planks
            c.px(5, y, dwd[1])
            c.px(32, y, dwd[1])

    # Casual Korean alley props resting on pyeongsang corner:
    # Folded newspaper / fan & green soju bottle + tin ashtray on back-right (x=26..32, y=9..14)
    c.rect(25, 10, 29, 13, wht[4])
    c.hline(26, 28, 11, stl[2])
    c.px(27, 12, red[3])
    # Green glass bottle standing on deck (x=31..32, y=6..11)
    c.rect(30, 6, 32, 11, ink[0])
    c.px(31, 6, wht[5])
    c.vline(31, 7, 10, grn[4])

    # --- Right Stool: Faded Blue Molded Plastic Alley Stool (파란 플라스틱 의자, x=36..45, y=14..27) ---
    # 3/4 Square-rounded molded plastic seat top (x=36..45, y=14..18)
    c.rect(36, 14, 45, 19, ink[0])
    c.px(36, 14, None)
    c.px(45, 14, None)
    c.rect(37, 15, 44, 18, blu[4])
    c.hline(37, 43, 15, blu[5])  # sun-bleached plastic top highlight
    # Classic oval center carry-hole in plastic stool top
    c.hline(40, 41, 16, ink[0])

    # Flared 4-legged molded plastic stool body with arched side cutouts (y=19..27)
    c.rect(36, 19, 45, 27, ink[0])
    c.rect(37, 19, 44, 26, blu[3])
    c.vline(37, 19, 26, blu[4])  # front-left lit leg
    c.vline(44, 19, 26, blu[1])  # front-right shaded leg
    # Open arch cutout between front legs showing dark ground shadow under stool (x=39..42, y=22..27)
    c.rect(39, 22, 42, 27, ink[0])
    c.rect(40, 23, 41, 27, None)  # transparent gap between legs!
    c.hline(39, 42, 22, ink[0])

    # --- Foreground Stool: Sun-Bleached Red/Pink Plastic Stool tucked in front (x=10..19, y=17..29) ---
    c.rect(10, 17, 19, 22, red[0])
    c.px(10, 17, None)
    c.px(19, 17, None)
    c.rect(11, 18, 18, 21, pnk[4])
    c.hline(11, 17, 18, pnk[5])
    c.hline(14, 15, 19, red[0])  # center finger hole

    # Molded legs with front arch cutout (y=22..29)
    c.rect(10, 22, 19, 29, red[0])
    c.rect(11, 22, 18, 28, red[3])
    c.vline(11, 22, 28, pnk[3])
    c.vline(18, 22, 28, red[1])
    c.rect(13, 25, 16, 29, red[0])
    c.rect(14, 26, 15, 29, None)

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-aly-sign — 32x48px (2x3, Class A)
# 깜빡이는 깨진 세로 네온 간판 잔해 — Flickering weathered Korean vertical
# alley signboard with cracked acrylic face.
# ---------------------------------------------------------------------------
def make_aly_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    gls = R["glass"]

    # Grounded contact shadow beneath H-frame stand & broken acrylic shards
    c.ellipse(15.5, 43.5, 12.5, 3.0, ink[0])

    # --- Heavy Rusted Steel H-Stand Base + Concrete Weight Block (x=4..27, y=37..45) ---
    # Left & right horizontal stabilizer feet extending in 3/4 depth
    for fx in (5, 22):
        c.rect(fx, 38, fx + 4, 45, ink[0])
        c.rect(fx + 1, 39, fx + 3, 42, stl[3])  # 3/4 top face of angle-iron foot
        c.hline(fx + 1, fx + 3, 39, stl[4])
        c.rect(fx + 1, 43, fx + 3, 44, cha[3])  # rusted front end

    # Cross steel bar & grey concrete ballast block weighing down base (x=9..22, y=38..43)
    c.rect(8, 39, 23, 42, ink[0])
    c.hline(9, 22, 40, stl[2])
    # Concrete cinderblock weight sitting across center base (x=11..20, y=37..43)
    c.rect(11, 37, 20, 43, ink[0])
    c.rect(12, 38, 19, 40, con[4])  # 3/4 top of concrete block
    c.px(14, 39, ink[0])            # cinderblock core hole 1
    c.px(17, 39, ink[0])            # cinderblock core hole 2
    c.rect(12, 41, 19, 42, con[2])  # front of concrete block

    # Trailing severed black rubber power cord & plug on left floor (x=2..7, y=42..45)
    c.line(7, 41, 3, 43, kur[0])
    c.line(3, 43, 5, 45, kur[1])
    c.px(6, 45, stl[4])  # prongs

    # Fallen broken white acrylic shards on right base (x=23..27, y=43..45)
    c.px(24, 43, crm[5])
    c.px(25, 44, wht[6])
    c.px(27, 43, crm[4])

    # --- Tall 3/4 Vertical Metal Lightbox Frame (x=7..24, y=4..38) ---
    c.rect(7, 4, 24, 38, ink[0])

    # 3/4 Top Sheet-Metal Hood Cap (x=8..23, y=5..8)
    c.rect(8, 5, 23, 8, stl[4])
    c.hline(8, 23, 5, stl[5])
    c.vline(8, 5, 8, stl[5])
    # Rust patches & bolted handle bracket on top hood
    c.rect(18, 6, 21, 7, cha[4])
    c.px(19, 6, aka[3])
    c.rect(14, 3, 17, 5, ink[0])  # top mounting bracket ear
    c.hline(15, 16, 4, stl[4])

    # Left 3D depth side wall of metal sign casing (x=8..9, y=8..37)
    c.vline(8, 8, 37, stl[4])
    c.vline(9, 8, 37, stl[2])
    c.px(8, 15, cha[4])
    c.px(8, 28, aka[3])
    # Right bezel rim (x=23, y=8..37) & bottom rim (y=37)
    c.vline(23, 8, 37, stl[1])
    c.hline(8, 23, 37, stl[2])

    # --- Cracked Flickering Acrylic Signboard Face (x=10..22, y=9..36) ---
    # Base dirty cream acrylic face with eerie cool-pink/cyan neon backlight glow
    for y in range(9, 37):
        for x in range(10, 23):
            if 12 <= x <= 15 and y <= 24:
                col = cwh[5]  # bright internal tube glow column
            elif 17 <= x <= 20 and y <= 21:
                col = pnk[5]  # warm pink neon halo
            else:
                col = crm[4] if (x + y) % 5 != 0 else crm[3]
            c.px(x, y, col)

    # Top red/blue header banner inside acrylic ("점집 / 심야" occult/night-shop vibe, y=9..12)
    c.rect(10, 9, 22, 12, red[2])
    c.hline(11, 21, 10, pnk[5])
    c.px(13, 11, wht[6])
    c.px(16, 11, wht[6])
    c.px(19, 11, wht[6])

    # Stylized Bold Vertical Korean Pixel Hangul Glyphs down center (x=12..19, y=14..29)
    # Glyph 1 (y=14..17)
    c.hline(12, 16, 14, red[2])
    c.vline(12, 14, 17, red[2])
    c.hline(12, 16, 17, red[2])
    c.vline(18, 14, 17, blu[2])
    c.px(19, 15, blu[2])
    # Glyph 2 (y=19..22)
    c.hline(12, 15, 19, red[2])
    c.px(13, 20, red[2])
    c.px(12, 21, red[2])
    c.px(15, 21, red[2])
    c.vline(17, 19, 22, blu[2])

    # --- Jagged Broken Hole in Lower-Right Acrylic Face Exposing Neon Tubes (x=15..22, y=22..33) ---
    hole_mask = [
        (17, 22, 22),
        (16, 23, 22),
        (15, 24, 22),
        (14, 25, 22),
        (15, 26, 22),
        (14, 27, 22),
        (15, 28, 22),
        (16, 29, 22),
        (15, 30, 22),
        (17, 31, 22),
        (18, 32, 21),
    ]
    for x0_h, hy, x1_h in hole_mask:
        c.hline(x0_h, x1_h, hy, kur[0])
        c.px(x0_h - 1, hy, crm[5])  # bright broken acrylic thickness edge!

    # Exposed vertical fluorescent/neon tubes inside dark cavity!
    # Tube 1 (x=17, y=23..31): dead flickering cyan-white tube sparking at top
    c.vline(17, 23, 30, gls[5])
    c.px(17, 24, wht[6])  # bright electric arc spark
    c.px(16, 24, gls[4])
    c.px(17, 28, stl[2])  # dark burnt phosphor band
    # Tube 2 (x=20, y=23..31): glowing pink-red neon tube
    c.vline(20, 23, 31, pnk[4])
    c.px(20, 26, pnk[5])
    c.px(20, 27, red[3])

    # Dark hairline cracks radiating from hole across intact left acrylic
    c.line(15, 24, 11, 21, crm[1])
    c.line(14, 27, 11, 30, ink[2])
    c.px(12, 22, crm[5])

    # Bottom faded blue phone band on remaining bottom-left acrylic (y=34..36)
    c.rect(10, 34, 17, 36, blu[2])
    c.hline(11, 16, 35, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-aly-man — 32x32px (2x2, Class C, decal)
# 빗물 고인 골목 아스팔트 맨홀·균열(바닥) — Walkable cracked wet dark asphalt
# with iron storm drain and scattered flyers.
# ---------------------------------------------------------------------------
def make_aly_man() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    gls = R["glass"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    crm = R["cream"]
    wht = R["white"]
    mos = R["moss"]

    # --- Flat Walkable Irregular Cracked Asphalt Patch (binary alpha, zero drop shadow) ---
    for y in range(1, 31):
        for x in range(1, 31):
            # Organic jagged asphalt decal boundary (no rectangular tile cut)
            dx = (x - 15.5) / 14.5
            dy = (y - 15.5) / 14.2
            wobble = (
                0.10 * math.sin(x * 0.9 + y * 0.4)
                + 0.08 * math.cos(y * 1.1 - x * 0.5)
            )
            dist = dx * dx + dy * dy + wobble
            if dist <= 1.02:
                if dist >= 0.86:
                    col = asp[1]  # dark feathered-by-dither irregular asphalt border
                else:
                    # Subtle speckled wet aggregate texture
                    h = (x * 17 + y * 31) % 11
                    if h == 0:
                        col = asp[4]
                    elif h in (1, 2):
                        col = tar[3]
                    elif h in (3, 4, 5):
                        col = asp[2]
                    else:
                        col = asp[1]
                c.px(x, y, col)

    # --- Branched Pavement Cracks & Tiny Damp Moss Tuft ---
    # Crack 1: top-left to manhole rim
    c.line(4, 6, 9, 11, ink[0])
    c.line(3, 12, 7, 10, asp[0])
    c.px(5, 6, asp[4])  # chipped crack lip highlight
    c.px(7, 8, asp[4])
    # Crack 2: bottom-left fork
    c.line(9, 20, 4, 26, ink[0])
    c.line(6, 23, 9, 27, asp[0])
    c.px(7, 21, mos[2])  # damp moss sprouting in crack
    c.px(6, 22, mos[3])
    # Crack 3: top-right hairline
    c.line(20, 9, 26, 4, ink[0])
    c.px(23, 7, asp[4])

    # --- Recessed Cast-Iron Korean Circular Manhole Cover (3/4 foreshortened, cx=13.5, cy=14.5) ---
    # Outer iron bezel collar
    c.ellipse(13.5, 14.5, 8.2, 6.8, ink[0])
    c.ellipse(13.5, 14.5, 7.3, 6.0, stl[2])
    c.ellipse_ring(13.5, 14.5, 7.3, 6.0, 6.2, 5.0, stl[3])
    # Inner dark expansion gap around lid
    c.ellipse(13.5, 14.5, 6.2, 5.0, ink[0])
    # Cast-iron lid plate
    c.ellipse(13.5, 14.5, 5.4, 4.3, kur[2])

    # Authentic Korean manhole waffle-stud & radial rib embossing
    for my in range(11, 19):
        for mx in range(9, 19):
            dx = (mx - 13.5) / 4.8
            dy = (my - 14.5) / 3.7
            if dx * dx + dy * dy <= 1.0:
                if (mx + my) % 2 == 0:
                    c.px(mx, my, stl[3] if mx + my <= 27 else kur[3])
                else:
                    c.px(mx, my, kur[1])
    # Center cast utility emblem ring & pry notches
    c.rect(12, 14, 15, 15, stl[4])
    c.px(13, 14, kur[1])
    c.px(14, 15, cha[4])  # touch of rust in center emblem
    c.px(8, 14, ink[0])   # left pry slot
    c.px(19, 14, ink[0])  # right pry slot
    # Rust weathering along top-right rim
    c.px(17, 10, cha[3])
    c.px(18, 11, cha[4])

    # --- Wet Rainwater Puddle & Small Iron Storm-Drain Grate (x=16..28, y=17..28) ---
    # Standing dark rainwater puddle lapping over lower-right manhole edge
    c.ellipse(21.5, 22.0, 6.5, 4.8, nav[0])
    c.ellipse(21.5, 22.0, 5.4, 3.8, gls[1])
    c.ellipse(20.5, 21.2, 3.4, 2.2, gls[2])
    # Eerie overcast & distant neon reflection glints on flat water surface
    c.hline(19, 21, 20, gls[5])
    c.px(22, 21, pnk[4])
    c.px(23, 23, gls[4])

    # Recessed iron storm-drain grate partially submerged at puddle edge (x=21..27, y=22..27)
    c.rect(21, 23, 27, 27, ink[0])
    c.frame(21, 23, 27, 27, stl[2])
    for gx in (22, 24, 26):
        c.vline(gx, 24, 26, ink[0])  # dark drain slots
    for gx in (23, 25):
        c.vline(gx, 24, 26, stl[3])  # wet iron grate bars
    c.px(23, 24, gls[5])             # wet water sheen on iron bar

    # --- Two Sodden Alley Flyers Plastered Flat to Wet Asphalt ---
    # Top-right damp pink loan flyer (x=21..26, y=6..9)
    c.rect(21, 6, 25, 9, pnk[3])
    c.hline(22, 24, 7, red[1])
    c.hline(22, 24, 8, wht[4])
    c.px(25, 9, asp[1])  # torn wet corner

    # Bottom-left wet yellow/cream flyer (x=5..10, y=23..26)
    c.rect(5, 23, 9, 26, crm[3])
    c.hline(6, 8, 24, cha[6])
    c.px(7, 25, red[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-aly-pole", 2, 4, "Class A", make_aly_pole),
    ("oz-w01-aly-bins", 3, 2, "Class A", make_aly_bins),
    ("oz-w01-aly-ac", 2, 2, "Class A", make_aly_ac),
    ("oz-w01-aly-pot", 3, 2, "Class B", make_aly_pot),
    ("oz-w01-aly-moped", 3, 2, "Class A", make_aly_moped),
    ("oz-w01-aly-coal", 2, 2, "Class A", make_aly_coal),
    ("oz-w01-aly-meter", 2, 3, "Class A", make_aly_meter),
    ("oz-w01-aly-bench", 3, 2, "Class A", make_aly_bench),
    ("oz-w01-aly-sign", 2, 3, "Class A", make_aly_sign),
    ("oz-w01-aly-man", 2, 2, "Class C (decal)", make_aly_man),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b02 Korean Back-Alley Props (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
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
