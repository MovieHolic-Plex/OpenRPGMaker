#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b10.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b10
Title: 지하철·하수도·방공호 대피 터널 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult civil-defense bunker RPG top-down (distinct top plane + front face, moody underground top-left lighting)
"""
from __future__ import annotations

import json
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
# 1. oz-w02-shl-door — 48x48px (3x3, Class A)
# 민방위 지하 방공호 육중한 철제 방폭문 — Thick grey civil-defense blast door
# with heavy wheel latch and yellow shelter emblem.
# ---------------------------------------------------------------------------
def make_shl_door() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    red = R["red"]
    wht = R["white"]
    mos = R["moss"]

    # Grounded bunker floor contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.2, ink[0])
    c.rect(3, 44, 44, 46, kur[0])

    # --- Reinforced Concrete Bulkhead Portal Frame (x=3..44, y=2..45) ---
    # 3/4 Top horizontal lintel plane (y=2..8)
    c.rect(4, 2, 43, 8, ink[0])
    c.rect(5, 3, 42, 7, con[3])
    c.hline(5, 42, 3, con[5])
    c.hline(5, 41, 4, con[4])
    c.hline(5, 42, 7, con[2])
    # Expansion joints & damp cracks on concrete top plane
    c.vline(15, 3, 7, con[2])
    c.vline(32, 3, 7, con[2])
    c.px(9, 5, mos[2])
    c.px(38, 6, mos[1])

    # Front concrete piers & header face (x=3..44, y=8..44)
    c.rect(3, 8, 44, 44, ink[0])
    # Left pier (x=4..9) & right pier (x=38..43)
    for y in range(9, 43):
        c.px(4, y, con[4] if y < 26 else con[3])
        c.px(5, y, con[3])
        c.px(6, y, con[3] if (y % 7) else con[2])
        c.px(7, y, con[2])
        c.px(8, y, pav[1])
        c.px(39, y, pav[2])
        c.px(40, y, con[2])
        c.px(41, y, con[2] if (y % 6) else con[1])
        c.px(42, y, con[1])
        c.px(43, y, pav[0])
    # Damp tunnel moss & seepage near concrete base
    c.rect(4, 39, 6, 42, mos[1])
    c.px(5, 41, mos[2])
    c.rect(41, 40, 43, 42, mos[1])

    # Concrete header beam (x=8..39, y=8..12) with yellow/black hazard chevron band
    c.rect(8, 8, 39, 10, con[2])
    c.hline(4, 43, 8, con[5])
    for x in range(8, 40):
        stripe = ((x + 1) // 3) % 2 == 0
        c.px(x, 10, cha[6] if stripe else kur[1])
        c.px(x, 11, cha[7] if stripe else kur[0])

    # Caged red bulkhead lockdown beacon centered on top header (x=21..26, y=4..9)
    c.rect(21, 4, 26, 8, ink[0])
    c.rect(22, 5, 25, 7, red[3])
    c.px(22, 5, red[5])
    c.px(23, 5, wht[5])
    c.px(24, 6, red[4])
    c.hline(21, 26, 8, stl[3])

    # Deep recessed steel door jamb shadow pocket (x=9..38, y=12..42)
    c.rect(9, 12, 38, 42, ink[0])
    c.vline(9, 12, 41, stl[1])
    c.vline(38, 12, 41, kur[0])

    # --- Thick Armored Steel Blast Door Leaf (x=11..36, y=13..41) ---
    # 3/4 visible top armor plate thickness (y=13..15) with chamfered top corners
    c.hline(13, 34, 13, stl[5])
    c.hline(12, 35, 14, stl[4])
    # Main heavy steel plate body
    c.rect(11, 15, 36, 40, stl[2])
    c.rect(12, 15, 35, 39, stl[3])
    # Chamfered blast corners
    c.px(11, 15, ink[0])
    c.px(36, 15, ink[0])
    c.px(11, 40, ink[0])
    c.px(36, 40, ink[0])

    # Top-left lit bevel & right/bottom shadow bevel on blast door plate
    c.hline(13, 34, 15, ibu[6])
    c.vline(12, 16, 38, stl[4])
    c.vline(35, 16, 39, stl[1])
    c.hline(12, 35, 39, stl[1])

    # Recessed structural armor panels & perimeter rivets
    c.frame(14, 17, 33, 37, stl[2])
    c.hline(14, 33, 27, stl[1])
    c.hline(14, 33, 28, stl[4])
    for rx in (13, 18, 23, 28, 34):
        c.px(rx, 16, ibu[6])
        c.px(rx, 38, stl[4])
    for ry in (20, 25, 31, 35):
        c.px(13, ry, ibu[5])
        c.px(34, ry, stl[2])

    # --- Three Massive Cylindrical Blast Hinges on Left (x=8..13) ---
    for hy in (16, 25, 33):
        c.rect(8, hy, 12, hy + 4, ink[0])
        c.vline(9, hy + 1, hy + 3, stl[3])
        c.vline(10, hy + 1, hy + 3, ibu[6])
        c.vline(11, hy + 1, hy + 3, stl[2])
        # Hinge strap bolted across door face
        c.rect(12, hy + 1, 15, hy + 3, stl[4])
        c.hline(12, 15, hy + 3, stl[1])
        c.px(14, hy + 2, ibu[7])

    # --- Three Sliding Steel Locking Dogs on Right Edge (x=34..38) ---
    for dy in (18, 27, 35):
        c.rect(34, dy, 38, dy + 2, ink[0])
        c.hline(34, 37, dy + 1, ibu[5])
        c.px(35, dy, cha[4])  # slight grease/rust stain

    # --- Yellow Korean Civil-Defense ('민방위') Shelter Emblem (x=15..22, y=18..25) ---
    # Yellow circular/octagonal civil-defense badge
    c.ellipse(18.5, 21.5, 3.8, 3.8, ink[0])
    c.ellipse(18.5, 21.5, 3.1, 3.1, cha[6])
    c.ellipse(18.2, 21.2, 2.4, 2.4, yel[4])
    c.px(17, 19, yel[5])
    # Blue civil-defense triangle & wing mark in center
    c.px(18, 20, blu[3])
    c.px(19, 20, blu[3])
    c.hline(17, 20, 21, blu[2])
    c.hline(17, 20, 22, blu[3])
    c.px(18, 21, blu[4])
    # Stencil warning placard below emblem (x=15..22, y=30..35)
    c.rect(15, 30, 22, 35, stl[1])
    c.rect(16, 31, 21, 34, cha[6])
    c.hline(17, 20, 32, kur[0])
    c.hline(17, 19, 33, red[2])
    # Subtle rust streak under lower plate
    c.vline(16, 35, 37, cha[3])

    # --- Heavy Submarine/Bunker Wheel Latch on Right-Center (cx=28.5, cy=27.5) ---
    # Cast shadow of raised wheel onto steel plate
    c.ellipse(29.5, 29.0, 5.0, 5.0, stl[0])
    # Outer handwheel ring
    c.ellipse_ring(28.5, 27.5, 4.8, 4.8, 3.0, 3.0, ink[0])
    c.ellipse_ring(28.5, 27.5, 4.3, 4.3, 3.2, 3.2, ibu[5])
    # Top-left bright specular arc on wheel rim
    c.px(26, 24, ibu[7])
    c.px(27, 23, ibu[7])
    c.px(28, 23, ibu[7])
    c.px(25, 25, ibu[6])
    c.px(24, 26, ibu[6])
    # Spokes (cross + X)
    c.hline(25, 32, 27, stl[4])
    c.vline(28, 24, 31, stl[4])
    c.line(26, 25, 31, 30, stl[3])
    c.line(26, 30, 31, 25, stl[3])
    # Central spindle hub & yellow brass lock cap
    c.ellipse(28.5, 27.5, 2.0, 2.0, ink[0])
    c.rect(28, 27, 29, 28, cha[7])
    c.px(28, 27, yel[5])

    # --- Raised Steel & Hazard-Striped Blast Sill Threshold (x=6..41, y=41..45) ---
    c.rect(6, 41, 41, 45, ink[0])
    c.hline(7, 40, 41, ibu[5])  # 3/4 top step plate of threshold
    c.hline(7, 40, 42, stl[3])
    for x in range(7, 41):
        stripe = (x // 3) % 2 == 0
        c.px(x, 43, cha[6] if stripe else kur[1])
        c.px(x, 44, cha[5] if stripe else kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-shl-bunk — 32x48px (2x3, Class A)
# 대피소 2층 철제 간이 침대·담요 — Spartan steel double-decker shelter bunk
# bed dressed in folded grey wool blankets.
# ---------------------------------------------------------------------------
def make_shl_bunk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    mid = R["midori"]

    # Grounded contact shadows beneath 4 legs + under-bed floor shadow
    c.ellipse(15.5, 44.0, 13.5, 2.4, kur[0])
    c.ellipse(4.5, 45.0, 2.5, 1.3, ink[0])
    c.ellipse(27.0, 45.0, 2.5, 1.3, ink[0])

    # Tucked survival gear under lower bunk (pair of blue shelter slippers + olive ration bag)
    c.rect(8, 42, 11, 44, ink[0])
    c.rect(9, 42, 10, 43, blu[3])
    c.rect(12, 42, 15, 44, ink[0])
    c.rect(13, 42, 14, 43, blu[4])
    c.rect(17, 41, 21, 44, ink[0])
    c.rect(18, 41, 20, 43, mid[3])
    c.px(19, 41, cha[6])

    # --- Rear Steel Corner Posts & Headboard/Footboard Crossbars (3/4 depth) ---
    # Back-left post (x=4..5, y=2..40) & back-right post (x=25..26, y=2..40)
    c.rect(4, 2, 6, 40, ink[0])
    c.vline(5, 3, 39, stl[3])
    c.px(5, 2, ibu[6])
    c.rect(25, 2, 27, 40, ink[0])
    c.vline(26, 3, 39, stl[2])
    c.px(26, 2, ibu[5])
    # Top rear guardrail bar (y=4..5)
    c.rect(6, 4, 25, 5, ink[0])
    c.hline(6, 25, 4, stl[3])

    # =======================================================================
    # LOWER BUNK (y=26..40) — shaded under upper bunk overhang
    # =======================================================================
    # Lower mattress 3/4 top plane (x=4..27, y=26..37)
    c.rect(4, 26, 27, 39, ink[0])
    c.rect(5, 27, 26, 36, pav[1])
    c.hline(5, 26, 27, pav[2])
    c.hline(5, 26, 28, pav[2])

    # Lower bunk cream pillow on left (x=6..11, y=28..33)
    c.rect(5, 28, 11, 34, ink[0])
    c.rect(6, 28, 10, 33, crm[2])
    c.hline(6, 10, 28, crm[4])
    c.hline(6, 9, 29, crm[3])
    c.px(8, 31, crm[1])

    # Lower bunk rumpled grey wool blanket (x=12..25, y=27..38, draping slightly over rail)
    c.rect(12, 27, 25, 37, kur[2])
    c.rect(13, 28, 24, 35, kur[3])
    c.hline(13, 24, 28, kur[4])
    # Relief wool blanket crimson/ochre woven stripe
    c.vline(15, 28, 36, red[2])
    c.vline(16, 28, 36, cha[5])
    c.vline(22, 28, 36, kur[2])  # fold crease
    c.vline(23, 28, 36, kur[4])

    # Lower steel bed frame rail (x=4..27, y=37..39)
    c.rect(4, 37, 27, 39, ink[0])
    c.hline(5, 26, 37, stl[3])
    c.hline(5, 26, 38, stl[1])
    # Blanket corner overhanging lower front rail (x=14..19, y=36..39)
    c.rect(14, 36, 19, 39, ink[0])
    c.rect(15, 36, 18, 38, kur[3])
    c.px(15, 37, red[2])
    c.px(16, 37, cha[5])

    # =======================================================================
    # UPPER BUNK (y=7..22) — lit from moody overhead bunker light
    # =======================================================================
    # Upper mattress 3/4 top plane (x=4..27, y=7..19)
    c.rect(4, 7, 27, 21, ink[0])
    c.rect(5, 8, 26, 18, pav[3])
    c.hline(5, 26, 8, pav[5])
    c.hline(5, 25, 9, pav[4])
    # Quilted mattress seam dots
    for mx in (12, 16, 20):
        c.px(mx, 12, pav[2])
        c.px(mx, 15, pav[2])

    # Upper bunk crisp pillow on left (x=5..11, y=9..15)
    c.rect(5, 9, 11, 15, ink[0])
    c.rect(6, 9, 10, 14, crm[4])
    c.hline(6, 10, 9, wht[6])
    c.hline(6, 9, 10, crm[5])
    c.px(8, 12, crm[3])

    # Neatly folded double-layer grey wool relief blanket on right (x=14..25, y=8..17)
    c.rect(14, 8, 26, 18, ink[0])
    c.rect(15, 9, 25, 16, kur[4])
    c.hline(15, 25, 9, kur[6])
    c.hline(15, 24, 10, kur[5])
    # Folded layered front edge of wool blanket (y=16..17)
    c.hline(15, 25, 16, kur[2])
    c.hline(15, 25, 17, kur[5])
    # Civil-defense relief blanket stripe (red + yellow-ochre band)
    c.vline(17, 9, 17, red[3])
    c.vline(18, 9, 17, cha[6])
    c.px(18, 9, yel[5])
    # White civil tag sewn on blanket corner
    c.rect(22, 13, 24, 15, wht[5])
    c.px(23, 14, red[3])

    # Upper front steel bed rail & safety guardrail (y=16..21)
    c.rect(4, 19, 27, 21, ink[0])
    c.hline(5, 26, 19, ibu[5])
    c.hline(5, 26, 20, stl[2])
    # Cast shadow from upper bunk onto lower bunk top
    c.hline(6, 25, 22, ink[0])

    # Front safety guardrail on left half of upper bunk (x=5..19, y=15..19)
    c.rect(5, 15, 19, 16, ink[0])
    c.hline(6, 18, 15, ibu[6])
    c.vline(12, 16, 19, stl[3])
    c.vline(18, 16, 19, stl[3])

    # --- Front Vertical Steel Corner Posts (x=2..4 and x=27..29, y=6..45) ---
    for px0 in (2, 27):
        c.rect(px0, 6, px0 + 2, 45, ink[0])
        c.vline(px0 + 1, 7, 44, ibu[5] if px0 == 2 else stl[3])
        c.px(px0 + 1, 6, ibu[7])  # top rubber/steel post cap
        c.px(px0 + 1, 44, kur[1])  # rubber foot pad

    # Left headboard vertical slats between posts
    c.vline(3, 8, 19, stl[2])
    c.vline(3, 27, 38, stl[1])

    # --- Hook-On Steel Bunk Ladder on Front-Right (x=20..26, y=18..44) ---
    # Left & right ladder rails
    c.rect(20, 18, 22, 44, ink[0])
    c.vline(21, 18, 43, ibu[6])
    c.px(21, 17, ibu[7])  # curved top hook over rail
    c.rect(24, 18, 26, 44, ink[0])
    c.vline(25, 18, 43, stl[4])
    c.px(25, 17, ibu[6])
    # 4 horizontal anti-slip steel rungs
    for ry in (23, 28, 33, 38):
        c.hline(21, 25, ry - 1, ink[0])
        c.hline(21, 25, ry, ibu[6])
        c.hline(21, 25, ry + 1, ink[0])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-shl-wtr — 32x32px (2x2, Class A)
# 비상 음용수 대형 파란 물통·종이컵대 — Stacked blue 20L emergency water
# jerrycans beside a hand pump and cups.
# ---------------------------------------------------------------------------
def make_shl_wtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    cha = R["cha"]
    flw = R["floorwood"]

    # Grounded contact shadow
    c.ellipse(15.5, 28.5, 13.5, 2.2, ink[0])

    # Low wooden/plastic moisture duckboard slat tray on tunnel floor (x=2..29, y=25..29)
    c.rect(2, 25, 29, 29, ink[0])
    c.hline(3, 28, 26, flw[3])
    c.hline(3, 28, 27, flw[2])
    for sx in (6, 11, 16, 21, 25):
        c.px(sx, 28, ink[0])
        c.px(sx + 1, 28, flw[1])

    def draw_jerrycan(x0: int, y0: int, w: int, h: int, shaded: bool = False) -> None:
        """Draw a molded 3/4 blue 20L polycarbonate water jerrycan."""
        x1, y1 = x0 + w - 1, y0 + h - 1
        c.rect(x0, y0, x1, y1, ink[0])
        # 3/4 top molded plane (y0+1..y0+3)
        top_c = blu[3] if shaded else blu[5]
        mid_c = blu[2] if shaded else blu[3]
        drk_c = blu[1] if shaded else blu[2]
        c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 3, top_c)
        # Molded carry handle recess on top
        c.rect(x0 + 3, y0 + 1, x0 + 6, y0 + 2, drk_c)
        c.hline(x0 + 3, x0 + 6, y0 + 1, ibu[6] if not shaded else blu[4])
        # Front face body
        c.rect(x0 + 1, y0 + 4, x1 - 1, y1 - 1, mid_c)
        # Left highlight edge & right shadow edge
        c.vline(x0 + 1, y0 + 3, y1 - 2, blu[4] if not shaded else blu[3])
        c.vline(x1 - 1, y0 + 4, y1 - 1, blu[1])
        c.hline(x0 + 1, x1 - 1, y1 - 1, blu[1])
        # Translucent water level sheen & vertical stiffening ribs
        for rx in (x0 + 3, x0 + 6, x1 - 3):
            if rx < x1 - 1:
                c.vline(rx, y0 + 5, y1 - 2, gls[4] if not shaded else blu[3])
                c.vline(rx + 1, y0 + 5, y1 - 2, drk_c)
        # White waterproof '비상급수 20L' label band across center
        ly = y0 + (h // 2)
        c.rect(x0 + 2, ly, x1 - 2, ly + 2, wht[5] if not shaded else wht[3])
        c.px(x0 + 3, ly + 1, red[3])  # red cross/drop mark
        c.hline(x0 + 5, x1 - 3, ly + 1, blu[2])

    # --- 1. Bottom-Left 20L Jerrycan (x=2..13, y=14..27) ---
    draw_jerrycan(2, 14, 11, 13, shaded=True)

    # --- 2. Stacked Top-Left 20L Jerrycan (x=3..14, y=3..16) ---
    draw_jerrycan(3, 4, 11, 12, shaded=False)
    # White screw cap on top-right of upper jerrycan
    c.rect(10, 2, 13, 5, ink[0])
    c.rect(11, 3, 12, 4, wht[6])
    c.px(11, 4, cwh[3])

    # --- 3. Front-Center 20L Jerrycan with Hand Siphon Pump (x=12..23, y=12..28) ---
    draw_jerrycan(12, 13, 11, 15, shaded=False)

    # Manual Hand-Press Siphon Pump mounted in neck (x=15..20, y=3..14)
    # Threaded white locking collar
    c.rect(15, 10, 20, 13, ink[0])
    c.rect(16, 11, 19, 12, wht[5])
    # Corrugated blue bellows cylinder (y=5..10)
    c.rect(15, 5, 20, 10, ink[0])
    for py in range(6, 10):
        c.hline(16, 19, py, blu[5] if py % 2 == 0 else blu[3])
    # Wide white press crown button on top (x=15..20, y=3..5)
    c.rect(15, 3, 20, 5, ink[0])
    c.hline(16, 19, 4, wht[6])
    # Angled dispensing spout extending right toward paper cup (x=19..24, y=8..12)
    c.line(19, 8, 23, 10, ink[0])
    c.line(19, 10, 23, 12, ink[0])
    c.line(19, 9, 23, 11, wht[5])
    c.px(23, 12, ink[0])
    # Falling water droplet under spout!
    c.px(23, 14, gls[6])
    c.px(23, 15, gls[4])

    # --- 4. Right Side Paper Cup Dispenser Stand & Catch Tray (x=22..29, y=6..28) ---
    # Steel upright stand bracket & blue drip bucket at bottom (x=22..29, y=21..28)
    c.rect(22, 21, 29, 28, ink[0])
    c.rect(23, 22, 28, 27, stl[2])
    c.hline(23, 28, 22, ibu[5])
    # Ready white paper cup sitting on catch grate directly under pump spout (x=22..25, y=17..21)
    c.rect(21, 17, 25, 21, ink[0])
    c.rect(22, 18, 24, 20, wht[5])
    c.hline(22, 24, 18, wht[6])
    c.px(23, 18, gls[5])  # water inside cup

    # Vertical cylindrical frosted-glass paper cup dispenser tube (x=25..29, y=6..21)
    c.rect(25, 6, 29, 21, ink[0])
    # Blue flip-top dust cap
    c.hline(26, 28, 7, blu[4])
    c.px(26, 6, blu[5])
    # Frosted tube showing nested white paper cup rims inside
    for cy in range(8, 20):
        rim = (cy % 2 == 0)
        c.px(26, cy, wht[6] if rim else gls[5])
        c.px(27, cy, cwh[4] if rim else gls[4])
        c.px(28, cy, cwh[2] if rim else gls[3])
    # Yellow '식수 / DRINKING WATER' tag on stand
    c.rect(24, 23, 27, 25, cha[6])
    c.px(25, 24, kur[0])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-shl-food — 48x32px (3x2, Class A)
# 구호품 라면·생수·전투식량 박스 더미 — Pallet piled high with red-cross
# stamped disaster relief boxes and bottled water.
# ---------------------------------------------------------------------------
def make_shl_food() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    flw = R["floorwood"]
    ced = R["cedar"]
    wd = R["wood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    mid = R["midori"]

    # Grounded pallet shadow
    c.ellipse(23.5, 28.8, 22.0, 2.2, ink[0])
    c.rect(3, 28, 44, 29, kur[0])

    # --- 3/4 Slatted Wooden Warehouse Pallet (x=2..45, y=23..29) ---
    c.rect(2, 23, 45, 29, ink[0])
    # Visible 3/4 top deck boards around perimeter
    c.rect(3, 24, 44, 25, flw[4])
    for gx in (10, 18, 26, 34, 40):
        c.px(gx, 24, wd[2])
    # Front vertical pallet stringer face & 3 fork pockets (y=26..28)
    c.rect(3, 26, 44, 28, flw[2])
    c.hline(3, 44, 26, flw[3])
    for fx0, fx1 in ((8, 15), (20, 27), (32, 39)):
        c.rect(fx0, 26, fx1, 28, ink[0])
        c.hline(fx0, fx1, 28, wd[1])

    def draw_red_cross(cx: int, cy: int) -> None:
        """Crisp 3x3 red cross inside 5x5 white relief patch."""
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, wht[5])
        c.hline(cx - 1, cx + 1, cy, red[3])
        c.vline(cx, cy - 1, cy + 1, red[3])
        c.px(cx, cy, red[2])

    # --- 1. Bottom-Left Large Disaster Relief Carton (x=3..20, y=12..25) ---
    c.rect(3, 12, 20, 25, ink[0])
    # 3/4 top plane (y=13..15)
    c.rect(4, 13, 19, 15, cha[6])
    # Front carton face (y=16..24)
    c.rect(4, 16, 19, 24, cha[5])
    c.vline(4, 14, 24, cha[7])
    c.vline(19, 16, 24, cha[4])
    c.hline(4, 19, 24, cha[3])
    # Red-cross relief patch & shipping lines on front
    draw_red_cross(9, 20)
    c.hline(13, 17, 19, kur[1])
    c.hline(13, 16, 21, red[2])
    c.rect(13, 22, 17, 23, wht[4])

    # --- 2. Top-Left Stacked Relief Carton (x=5..20, y=2..15) ---
    c.rect(5, 2, 20, 15, ink[0])
    # 3/4 top flaps + packing tape strip (y=3..7)
    c.rect(6, 3, 19, 7, cha[7])
    c.hline(6, 19, 3, yel[5])
    c.rect(6, 5, 19, 5, crm[4])  # buff packing tape across top seam
    # Front carton face (y=8..14)
    c.rect(6, 8, 19, 14, cha[5])
    c.hline(6, 19, 8, cha[6])
    c.vline(12, 8, 10, crm[4])  # tape flap overhang
    draw_red_cross(10, 11)
    c.hline(14, 18, 10, kur[1])
    c.hline(14, 17, 12, kur[2])
    # Yellow poly strapping band around stacked boxes
    c.vline(16, 3, 14, yel[4])

    # --- 3. Center-Back Olive-Drab Combat Ration ('전투식량' MRE) Case & Pouches (x=20..34, y=4..14) ---
    c.rect(20, 4, 34, 14, ink[0])
    # 3/4 top plane of MRE crate
    c.rect(21, 5, 33, 8, mid[4])
    c.hline(21, 33, 5, mid[6])
    # Front olive face
    c.rect(21, 9, 33, 13, mid[2])
    c.hline(21, 33, 9, mid[3])
    # Stenciled yellow MRE / K-ration band & strapping
    c.hline(23, 31, 11, yel[4])
    c.vline(24, 5, 13, kur[1])
    c.vline(30, 5, 13, kur[1])
    # Loose individual foil MRE pouch leaning on top (x=25..29, y=2..6)
    c.rect(25, 2, 30, 6, ink[0])
    c.rect(26, 3, 29, 5, mid[5])
    c.px(27, 4, yel[5])

    # --- 4. Center-Front Korean Instant Ramen Box ('신/비상 라면') (x=19..32, y=13..25) ---
    c.rect(19, 13, 32, 25, ink[0])
    # 3/4 cardboard top with red/orange brand print (y=14..17)
    c.rect(20, 14, 31, 17, cha[6])
    c.hline(20, 31, 14, cha[7])
    c.hline(21, 30, 15, red[3])
    c.rect(25, 14, 26, 17, crm[5])  # center tape
    # Vivid red-and-white Korean ramen box front face (y=18..24)
    c.rect(20, 18, 31, 24, red[3])
    c.hline(20, 31, 18, aka[6])
    c.rect(21, 19, 25, 23, wht[5])
    c.px(22, 20, red[2])
    c.px(23, 21, kur[0])
    c.px(24, 20, red[3])
    # Bowl graphic & white Hangul strokes on right half
    c.hline(27, 30, 20, yel[5])
    c.hline(27, 29, 22, wht[5])
    c.hline(20, 31, 24, red[1])

    # --- 5. Right Side Stacked Shrink-Wrapped 2L Bottled Water 6-Packs (x=32..44, y=7..25) ---
    # Lower 6-pack tier (y=16..25)
    c.rect(32, 16, 44, 25, ink[0])
    c.rect(33, 17, 43, 24, gls[3])
    for bx in (34, 37, 40):
        c.vline(bx, 18, 23, gls[5])
        c.vline(bx + 1, 18, 23, blu[3])
        c.px(bx, 20, wht[5])  # bottle label band
        c.px(bx + 1, 20, blu[4])
    # Upper 6-pack tier (y=7..17) with 2x3 grid of blue bottle caps visible in 3/4 top view!
    c.rect(32, 7, 44, 17, ink[0])
    # Top 3/4 bottle shoulders & 2 rows of 3 blue caps (y=8..11)
    c.rect(33, 8, 43, 11, gls[5])
    for cx_cap in (34, 38, 41):
        c.px(cx_cap, 8, blu[4])
        c.px(cx_cap + 1, 8, blu[3])
        c.px(cx_cap, 10, blu[5])
        c.px(cx_cap + 1, 10, blu[3])
    # Front plastic shrink-wrap & water bottle cylinders (y=12..16)
    c.rect(33, 12, 43, 16, gls[4])
    for bx in (34, 38, 41):
        c.vline(bx, 12, 16, gls[6])
        c.vline(bx + 1, 12, 16, blu[3])
    # Shrink-wrap white/pink carry band across front
    c.hline(33, 43, 14, wht[5])
    c.hline(35, 41, 14, red[4])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-shl-med — 48x32px (3x2, Class A)
# 대피소 간이 의무대·응급 키트 테이블 — Folding table laid with first-aid kits,
# antiseptic bottles, and blood-pressure cuff.
# ---------------------------------------------------------------------------
def make_shl_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    mid = R["midori"]

    # Grounded contact shadows under folding table legs & under-table crate
    c.ellipse(23.5, 29.0, 20.5, 2.0, kur[0])
    c.ellipse(6.5, 29.2, 3.0, 1.2, ink[0])
    c.ellipse(40.5, 29.2, 3.0, 1.2, ink[0])

    # --- Under-Table Steel Legs & Yellow Medical Supply Bin (y=20..29) ---
    # Back inner legs (x=8, x=39)
    c.rect(8, 21, 10, 27, ink[0])
    c.vline(9, 21, 26, stl[2])
    c.rect(37, 21, 39, 27, ink[0])
    c.vline(38, 21, 26, stl[2])
    # Front tubular steel folding legs (x=5..7 and x=40..42, y=21..29)
    c.rect(5, 21, 7, 29, ink[0])
    c.vline(6, 21, 28, ibu[5])
    c.rect(40, 21, 42, 29, ink[0])
    c.vline(41, 21, 28, stl[4])
    # Diagonal folding wishbone struts
    c.line(7, 25, 11, 21, stl[3])
    c.line(40, 25, 36, 21, stl[3])

    # Under-table yellow medical waste / spare bandages bin (x=18..29, y=22..29)
    c.rect(18, 22, 29, 29, ink[0])
    c.rect(19, 23, 28, 28, cha[6])
    c.hline(19, 28, 23, yel[4])
    c.rect(22, 25, 25, 27, red[3])
    c.px(23, 26, wht[5])

    # --- Folding Shelter Triage Tabletop (x=2..45, y=10..21) ---
    c.rect(2, 10, 45, 21, ink[0])
    # 3/4 clean cool-white laminate top surface (y=11..18)
    c.rect(3, 11, 44, 18, cwh[4])
    c.hline(3, 44, 11, wht[6])
    c.hline(3, 43, 12, cwh[5])
    c.vline(3, 11, 18, wht[5])
    c.vline(44, 11, 18, cwh[3])
    # Center folding table seam
    c.vline(24, 11, 18, cwh[2])
    # Aluminum/steel front apron edge of folding table (y=19..20)
    c.hline(3, 44, 19, ibu[6])
    c.hline(3, 44, 20, stl[3])

    # Draped white medical triage cloth runner on left side with red cross flap (x=5..17, y=11..24)
    c.rect(5, 11, 17, 18, wht[5])
    c.vline(5, 11, 18, cwh[3])
    c.vline(17, 11, 18, cwh[3])
    # Front overhanging cloth banner (x=6..16, y=19..24)
    c.rect(5, 19, 17, 25, ink[0])
    c.rect(6, 19, 16, 24, wht[5])
    c.hline(6, 16, 19, wht[6])
    c.hline(6, 16, 24, cwh[3])
    # Bold Red Cross emblem on hanging triage cloth
    c.hline(9, 13, 21, red[3])
    c.hline(9, 13, 22, red[3])
    c.vline(11, 20, 23, red[3])

    # --- Prop 1: Open Hard-Shell First-Aid Kit Case on Left (x=6..17, y=3..16) ---
    # Propped-open vertical lid (x=6..16, y=3..10)
    c.rect(6, 3, 16, 10, ink[0])
    c.rect(7, 4, 15, 9, wht[5])
    c.hline(7, 15, 4, wht[6])
    # Red cross on inside/front of lid
    c.hline(10, 12, 6, red[3])
    c.vline(11, 5, 7, red[3])
    # Open lower tray compartment (x=6..17, y=10..16)
    c.rect(6, 10, 17, 16, ink[0])
    c.rect(7, 11, 16, 13, cwh[3])
    # Gauze rolls, red ointment tube & scissors inside open tray
    c.rect(8, 11, 10, 13, wht[6])   # white gauze roll
    c.rect(11, 11, 13, 13, red[4])  # red antiseptic tube
    c.rect(14, 11, 15, 13, ibu[7])  # surgical scissors glint
    # Front red-and-white lower box face (y=14..15)
    c.hline(7, 16, 14, red[3])
    c.hline(7, 16, 15, wht[4])
    c.px(11, 14, ibu[7])  # metal latch clasp

    # --- Prop 2: Antiseptic Povidone-Iodine & Alcohol Spray + Kidney Dish (x=19..28, y=5..18) ---
    # Dark amber povidone-iodine bottle (x=19..22, y=5..13)
    c.rect(19, 5, 23, 13, ink[0])
    c.rect(20, 5, 22, 6, cha[6])    # orange cap
    c.rect(20, 8, 22, 12, cha[2])   # dark brown bottle glass
    c.vline(20, 8, 12, cha[4])      # amber highlight
    c.rect(20, 9, 22, 11, wht[5])   # white medical label
    c.px(21, 10, cha[5])

    # Blue/clear ethanol disinfectant pump bottle (x=24..27, y=6..14)
    c.rect(24, 6, 28, 14, ink[0])
    c.px(26, 5, wht[6])             # pump nozzle
    c.hline(25, 26, 6, wht[5])
    c.rect(25, 8, 27, 13, gls[4])
    c.vline(25, 8, 13, gls[6])
    c.hline(25, 27, 10, wht[6])     # label band
    c.px(26, 10, blu[3])

    # Stainless steel surgical kidney tray with cotton swabs & tweezers (x=18..26, y=14..17)
    c.rect(18, 14, 26, 17, ink[0])
    c.rect(19, 15, 25, 16, ibu[5])
    c.px(20, 15, wht[6])
    c.px(21, 15, wht[6])
    c.px(23, 15, red[4])            # bloodied/iodine swab
    c.px(24, 16, ibu[7])

    # --- Prop 3: Blood-Pressure Monitor, Coiled Tubing & Arm Cuff on Right (x=29..43, y=6..18) ---
    # Tilted sphygmomanometer console (x=29..36, y=6..14)
    c.rect(29, 6, 36, 14, ink[0])
    c.rect(30, 7, 35, 13, cwh[4])
    c.hline(30, 35, 7, wht[6])
    # Backlit LCD readout screen (x=31..34, y=8..11)
    c.rect(31, 8, 34, 11, gls[5])
    c.px(32, 9, ink[0])
    c.px(33, 10, ink[0])
    c.px(31, 12, grn[4])            # green start button
    c.px(34, 12, red[3])            # red memory/stop button

    # Rolled dark-navy nylon blood-pressure arm cuff (x=37..43, y=10..16)
    c.rect(37, 10, 43, 16, ink[0])
    c.rect(38, 11, 42, 15, nav[2])
    c.hline(38, 42, 11, nav[4])
    c.ellipse(40.0, 12.0, 1.5, 0.8, kur[0])  # hollow center of rolled cuff
    c.px(39, 14, ibu[6])            # metal D-ring on cuff

    # Coiled black rubber air hose & squeeze inflation bulb (x=31..38, y=14..18)
    c.line(33, 14, 37, 15, kur[1])
    c.rect(30, 15, 34, 18, ink[0])
    c.rect(31, 16, 33, 17, kur[2])
    c.px(30, 16, ibu[6])            # chrome air-release valve

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-shl-air — 48x48px (3x3, Class A)
# 방공호 화생방 공기 정화 필터 유닛 — Industrial green-and-grey NBC bunker
# air-filtration machine with pressure gauges.
# ---------------------------------------------------------------------------
def make_shl_air() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded bunker floor contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.3, ink[0])
    c.rect(3, 44, 44, 46, kur[0])

    # --- Heavy Bolted Anti-Vibration Steel Skid Base (x=3..43, y=40..45) ---
    c.rect(3, 40, 43, 45, ink[0])
    c.hline(4, 42, 41, ibu[5])  # 3/4 top flange of skid frame
    c.rect(4, 42, 42, 44, stl[2])
    # Yellow/black hazard corner blocks & anchor bolts
    for hx in range(4, 11):
        c.px(hx, 43, cha[6] if (hx % 2 == 0) else kur[1])
    for hx in range(36, 43):
        c.px(hx, 43, cha[6] if (hx % 2 == 0) else kur[1])
    for bx in (13, 23, 33):
        c.rect(bx, 42, bx + 1, 43, ibu[6])

    # --- Overhead Galvanized Duct Intake Manifold Pipe (x=8..28, y=2..12) ---
    # Top intake flange collar entering from bunker ceiling/wall (x=8..15, y=1..5)
    c.rect(8, 1, 15, 4, ink[0])
    c.hline(9, 14, 2, ibu[6])
    c.hline(9, 14, 3, stl[3])
    # Vertical drop pipe into NBC filter drum (x=9..14, y=4..11)
    c.rect(9, 4, 14, 11, ink[0])
    for y in range(4, 11):
        c.px(10, y, stl[4])
        c.px(11, y, ibu[6])
        c.px(12, y, stl[3])
        c.px(13, y, stl[2])
    # Horizontal ribbed crossover elbow pipe from filter drum to blower cabinet (x=15..27, y=5..9)
    c.rect(14, 5, 27, 9, ink[0])
    for x in range(15, 27):
        rib = (x % 2 == 0)
        c.px(x, 6, ibu[6] if rib else stl[4])
        c.px(x, 7, stl[4] if rib else stl[3])
        c.px(x, 8, stl[2] if rib else stl[1])
    # Elbow vertical drop into cabinet top (x=23..27, y=8..11)
    c.rect(23, 8, 27, 11, ink[0])
    c.rect(24, 8, 26, 10, stl[4])

    # =======================================================================
    # LEFT: Cylindrical Military Olive-Green NBC HEPA/Carbon Filter Drum (x=4..18, y=9..41)
    # =======================================================================
    c.rect(4, 11, 18, 41, ink[0])
    # 3/4 elliptical domed top cap of filter drum (cx=11, cy=11.5)
    c.ellipse(11.0, 11.5, 7.0, 3.0, ink[0])
    c.ellipse(11.0, 11.5, 6.0, 2.2, mid[4])
    c.ellipse(10.2, 11.0, 3.8, 1.3, mid[6])
    # Cylindrical olive-green body shading (y=13..40)
    for y in range(13, 41):
        c.px(5, y, mid[2])
        c.px(6, y, mid[4])
        c.px(7, y, mid[5])   # top-left vertical specular strip
        c.px(8, y, mid[5])
        c.px(9, y, mid[4])
        c.px(10, y, mid[3])
        c.px(11, y, mid[3])
        c.px(12, y, mid[3])
        c.px(13, y, mid[2])
        c.px(14, y, mid[2])
        c.px(15, y, mid[1])
        c.px(16, y, mid[1])
        c.px(17, y, mid[0])

    # Three heavy steel clamping rings with tension bolts around filter drum
    for ry in (17, 27, 36):
        c.rect(4, ry, 18, ry + 2, ink[0])
        c.hline(5, 17, ry + 1, stl[4])
        c.px(7, ry + 1, ibu[7])
        c.px(8, ry + 1, ibu[6])
        c.px(15, ry + 1, stl[2])
        # Clamp latch lug on right
        c.rect(16, ry, 19, ry + 2, stl[3])
        c.px(17, ry + 1, ibu[6])

    # Yellow-and-black NBC Trefoil / Bio-Chemical Filter Warning Decal (x=7..14, y=20..25)
    c.rect(7, 20, 14, 25, ink[0])
    c.rect(8, 21, 13, 24, cha[6])
    c.hline(8, 13, 21, yel[5])
    # Dark NBC trefoil pixel motif
    c.px(9, 22, kur[0])
    c.px(12, 22, kur[0])
    c.px(10, 23, red[3])
    c.px(11, 23, kur[0])
    c.px(10, 24, kur[0])

    # Filter Cartridge Service Date Tag on lower section (x=8..13, y=30..34)
    c.rect(8, 30, 13, 34, wht[4])
    c.hline(9, 12, 31, red[3])
    c.hline(9, 11, 33, kur[1])

    # =======================================================================
    # CENTER-RIGHT: Industrial Grey Control & Filtration Cabinet (x=19..37, y=9..41)
    # =======================================================================
    c.rect(19, 9, 37, 41, ink[0])
    # 3/4 Top plane of steel cabinet (y=10..14)
    c.rect(20, 10, 36, 14, stl[4])
    c.hline(20, 36, 10, ibu[6])
    c.hline(20, 35, 11, stl[5])
    # Bolted top inspection hatch
    c.rect(28, 11, 34, 13, stl[3])
    c.px(29, 12, ibu[7])
    c.px(33, 12, ibu[7])

    # Front vertical control cabinet face (y=15..40)
    c.rect(20, 15, 36, 40, stl[2])
    c.hline(20, 36, 15, ibu[6])
    c.vline(20, 15, 39, stl[4])
    c.vline(36, 16, 40, stl[1])

    # Recessed upper instrument panel (x=21..35, y=17..29)
    c.rect(21, 17, 35, 29, stl[1])
    c.frame(21, 17, 35, 29, stl[3])

    # Twin Circular Pressure Differential Gauges (left cx=25, cy=21; right cx=31, cy=21)
    for gx, needle_col in ((25, grn[4]), (31, red[3])):
        c.rect(gx - 2, 19, gx + 2, 23, ink[0])
        c.rect(gx - 1, 20, gx + 1, 22, wht[6])
        c.px(gx - 1, 20, gls[6])
        c.px(gx, 21, kur[1])       # gauge center pin
        c.px(gx + 1, 20, needle_col)  # pressure zone / needle

    # Status LEDs, rotary selector switch & nameplate (y=25..28)
    c.px(23, 26, grn[5])  # NORMAL green LED
    c.px(25, 26, cha[7])  # FILTER amber LED
    c.px(27, 26, red[2])  # ALARM dim red LED
    # Rotary switch knob
    c.rect(30, 25, 33, 28, ink[0])
    c.rect(31, 26, 32, 27, ibu[5])
    c.px(31, 26, yel[5])

    # Lower purified-air supply louvered grille (x=22..34, y=31..38)
    c.rect(22, 31, 34, 38, ink[0])
    for ly in range(32, 38, 2):
        c.hline(23, 33, ly, stl[4])
        c.hline(23, 33, ly + 1, stl[0])

    # =======================================================================
    # FAR RIGHT: Olive Centrifugal Snail Blower & Manual Hand-Crank Backup (x=36..45, y=17..39)
    # =======================================================================
    # Round snail-volute blower housing bolted to right side of cabinet
    c.ellipse(39.5, 27.5, 4.5, 6.5, ink[0])
    c.ellipse(39.5, 27.5, 3.6, 5.5, mid[3])
    c.ellipse(39.0, 26.5, 2.3, 3.8, mid[5])
    # Top blower discharge chute into cabinet (x=36..41, y=18..23)
    c.rect(36, 18, 41, 22, ink[0])
    c.rect(37, 19, 40, 21, mid[4])
    c.hline(37, 40, 19, mid[6])

    # Emergency manual hand-crank shaft & red grip handle (power-failure NBC backup!)
    c.rect(39, 26, 42, 29, ink[0])
    c.rect(40, 27, 41, 28, ibu[6])          # central crank hub
    c.vline(41, 28, 34, ink[0])
    c.vline(42, 28, 34, ibu[6])             # steel crank arm
    c.rect(42, 33, 46, 36, ink[0])
    c.rect(43, 34, 45, 35, red[3])          # red hand-crank grip
    c.px(43, 34, red[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-shl-lnt — 32x32px (2x2, Class A)
# 비상 충전식 LED 작업등·배터리 뱅크 — Portable yellow emergency work-light
# lantern wired to a car battery charger.
# ---------------------------------------------------------------------------
def make_shl_lnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Grounded contact shadows + subtle LED floor bounce highlight on right
    c.ellipse(15.5, 28.5, 13.5, 2.3, kur[0])
    c.ellipse(9.5, 28.5, 7.0, 1.8, ink[0])
    c.hline(20, 28, 29, stl[2])  # cool LED light spill on floor edge

    # --- 1. Left-Rear: 12V Car / Deep-Cycle Lead-Acid Battery (x=2..15, y=13..28) ---
    c.rect(2, 13, 15, 28, ink[0])
    # 3/4 Blue molded battery top cover (y=14..17)
    c.rect(3, 14, 14, 17, blu[3])
    c.hline(3, 14, 14, blu[5])
    # Six raised cell vent caps along center of top plane
    for cx_cell in (4, 6, 8, 10, 12):
        c.px(cx_cell, 16, kur[1])
    # Dark charcoal battery casing front face (y=18..27)
    c.rect(3, 18, 14, 27, kur[2])
    c.vline(3, 18, 26, kur[3])
    c.vline(14, 18, 27, kur[1])
    # White/yellow battery spec sticker ('12V 100Ah') on front
    c.rect(5, 20, 12, 25, wht[5])
    c.hline(5, 12, 20, red[3])
    c.hline(6, 11, 22, blu[2])
    c.hline(6, 9, 24, cha[6])

    # Alligator Terminal Clamps on Battery Posts: Blue/Black (-) left, Red (+) right
    c.rect(4, 12, 6, 15, ink[0])
    c.rect(4, 13, 5, 14, ibu[6])   # (-) lead post & black/blue clamp
    c.px(5, 12, blu[4])

    c.rect(11, 12, 14, 15, ink[0])
    c.rect(12, 13, 13, 14, red[4])  # (+) red alligator clamp
    c.px(12, 12, red[5])

    # --- 2. Compact DC Battery Charger / Inverter Unit Behind Battery (x=3..12, y=7..13) ---
    c.rect(3, 7, 12, 13, ink[0])
    c.rect(4, 8, 11, 9, stl[5])     # 3/4 top face
    c.rect(4, 10, 11, 12, stl[2])   # front panel
    c.px(5, 11, grn[5])             # green FULL/CHG LED
    c.px(7, 11, cha[7])             # amber trickle LED
    c.rect(9, 10, 10, 11, red[4])   # tiny 12.8V 7-seg readout

    # --- 3. Snaking Red & Black Jumper/Power Leads Across Floor (x=11..19, y=15..28) ---
    c.line(13, 15, 16, 22, red[3])
    c.line(15, 22, 18, 25, red[4])
    c.line(5, 15, 15, 25, ink[0])
    c.hline(14, 18, 26, kur[2])
    c.hline(15, 18, 27, red[2])

    # --- 4. Right-Front: Portable Yellow Cage LED Work Floodlight (x=15..29, y=4..28) ---
    # Yellow H-base tubular floor stand (x=15..29, y=23..28)
    c.rect(15, 24, 29, 28, ink[0])
    c.hline(16, 28, 25, cha[7])
    c.hline(16, 28, 27, cha[6])
    c.px(16, 27, kur[1])  # rubber corner bumper feet
    c.px(28, 27, kur[1])
    c.px(16, 25, kur[1])
    c.px(28, 25, kur[1])

    # Top carry handle with black foam cushion grip (x=19..25, y=4..7)
    c.rect(19, 4, 25, 7, ink[0])
    c.hline(20, 24, 4, kur[2])   # black foam top grip
    c.hline(20, 24, 5, kur[1])
    c.px(20, 6, cha[7])          # yellow tubular uprights
    c.px(24, 6, cha[6])

    # Die-cast yellow & finned-black floodlight head (x=16..28, y=7..23)
    c.rect(16, 7, 28, 23, ink[0])
    # 3/4 top heatsink fins + yellow frame bezel (y=8..10)
    c.rect(17, 8, 27, 10, cha[7])
    for hx in (19, 21, 23, 25):
        c.vline(hx, 8, 9, kur[2])
    # Outer yellow work-light bezel (y=10..22)
    c.rect(17, 10, 27, 22, cha[6])
    c.vline(17, 9, 21, yel[4])
    c.hline(17, 27, 10, yel[5])
    # Side tilt-lock knobs
    c.px(15, 16, red[3])
    c.px(29, 16, red[3])

    # Silver reflector dish & intense 3x2 COB LED emitter array (x=18..26, y=11..21)
    c.rect(18, 11, 26, 21, ibu[5])
    c.frame(18, 11, 26, 21, kur[1])
    c.rect(19, 12, 25, 20, cwh[5])
    # Bright glowing LED emitters + cool-white/yellow light core
    for lx in (20, 22, 24):
        for ly in (13, 16, 18):
            c.px(lx, ly, wht[6])
            c.px(lx, ly + 1, yel[5])
    # Thin protective wire mesh bar across lens center
    c.hline(19, 25, 16, ibu[4])
    c.vline(22, 12, 20, ibu[4])
    c.px(20, 13, gls[6])  # crisp lens glint

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-shl-sign — 32x32px (2x2, Class A)
# 노란 '민방위 대피소' 화살표 안내 표지 — Illuminated yellow-and-black Korean
# civil-defense shelter wall sign with arrow.
# ---------------------------------------------------------------------------
def make_shl_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    wht = R["white"]

    # Grounded wall/pedestal shadow beneath lightbox sign
    c.ellipse(15.5, 29.0, 12.5, 1.8, ink[0])

    # Top galvanized electrical conduit pipe & emergency battery pack (y=1..6)
    c.rect(14, 1, 17, 6, ink[0])
    c.vline(15, 1, 5, ibu[6])
    c.vline(16, 1, 5, stl[3])
    # Emergency backup battery box & green charge indicator on top-right (x=20..26, y=3..6)
    c.rect(20, 3, 26, 6, ink[0])
    c.rect(21, 4, 25, 5, stl[3])
    c.px(22, 4, grn[5])  # green AC/BAT status LED
    c.px(24, 4, red[4])  # test button

    # --- Heavy Steel Illuminated Lightbox Enclosure (x=2..29, y=6..28) ---
    c.rect(2, 6, 29, 28, ink[0])
    # 3/4 Top steel hood / housing plane (y=7..9)
    c.rect(3, 7, 28, 9, stl[4])
    c.hline(3, 28, 7, ibu[6])
    c.hline(3, 27, 8, stl[5])
    # Bolted wall-mounting brackets on bottom (x=6..9 and x=22..25, y=27..29)
    for bx in (6, 23):
        c.rect(bx, 27, bx + 2, 29, ink[0])
        c.px(bx + 1, 28, stl[4])

    # Outer steel bezel & dark inner gasket frame (x=3..28, y=10..27)
    c.rect(3, 10, 28, 27, stl[2])
    c.vline(3, 8, 26, stl[4])
    c.vline(28, 10, 27, stl[1])
    c.frame(4, 11, 27, 26, kur[0])

    # --- Backlit Civil-Defense Yellow Acrylic Sign Face (x=5..26, y=12..25) ---
    # Upper yellow banner section (x=5..26, y=12..19)
    c.rect(5, 12, 26, 19, cha[7])
    c.rect(6, 13, 25, 18, yel[4])
    c.hline(6, 24, 13, yel[5])  # hot fluorescent tube center glow

    # Left: Korean Civil-Defense Emblem (blue triangle inside circular badge, x=6..12, y=13..18)
    c.rect(6, 13, 11, 18, cha[6])
    c.frame(6, 13, 11, 18, kur[1])
    c.rect(7, 14, 10, 17, yel[5])
    # Blue civil-defense triangle motif
    c.px(8, 14, blu[3])
    c.px(9, 14, blu[3])
    c.hline(7, 10, 15, blu[3])
    c.hline(7, 10, 16, blu[2])
    c.px(8, 15, blu[4])

    # Right: Bold pixel-art Korean '민방위 대피소' strokes + red emergency badge (x=13..25, y=13..18)
    # Red '비상 / SHELTER' header pill (x=13..18, y=13..14)
    c.rect(13, 13, 18, 14, red[3])
    c.px(14, 13, wht[6])
    c.px(16, 13, wht[6])
    # Crisp dark Hangul character blocks ('대 피 소') on bright yellow field (y=15..18)
    # '대'
    c.vline(13, 16, 18, kur[0])
    c.px(14, 16, kur[0])
    c.px(14, 18, kur[0])
    c.vline(15, 15, 18, kur[0])
    # '피'
    c.hline(17, 19, 16, kur[0])
    c.px(17, 17, kur[0])
    c.hline(17, 19, 18, kur[0])
    c.vline(20, 15, 18, kur[0])
    # '소'
    c.px(23, 15, kur[0])
    c.px(22, 16, kur[0])
    c.px(24, 16, kur[0])
    c.hline(22, 25, 18, kur[0])

    # Lower High-Contrast Black Directional Band with Glowing Yellow-White Arrow (x=5..26, y=20..25)
    c.rect(5, 20, 26, 25, kur[0])
    c.hline(5, 26, 20, kur[1])
    # Bold right-pointing shelter arrow (x=8..23, y=21..24)
    c.rect(8, 22, 20, 23, yel[5])
    c.hline(9, 19, 22, wht[6])  # bright backlit center core
    # Arrowhead chevron (x=19..23, y=21..24)
    c.vline(19, 21, 24, yel[5])
    c.vline(20, 21, 24, wht[6])
    c.vline(21, 22, 23, wht[6])
    c.px(22, 22, yel[5])
    c.px(22, 23, yel[4])
    # Small distance indicator dots ('50m') on left of arrow
    c.px(6, 22, cha[7])
    c.px(6, 23, cha[6])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-shl-wc — 32x48px (2x3, Class A)
# 대피소 간이 이동식 화장실 부스 — Compact blue-and-grey portable emergency
# shelter toilet cabin.
# ---------------------------------------------------------------------------
def make_shl_wc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]

    # Grounded contact shadow beneath portable toilet skid
    c.ellipse(15.5, 45.2, 13.5, 2.2, ink[0])
    c.rect(3, 44, 28, 46, kur[0])

    # --- Dark Grey PVC Odor Vent Stack Pipe Rising at Rear-Left (x=5..8, y=1..9) ---
    c.rect(5, 1, 8, 9, ink[0])
    c.hline(5, 8, 1, stl[5])  # rain cap on vent pipe
    c.vline(6, 2, 8, stl[4])
    c.vline(7, 2, 8, stl[2])

    # --- Translucent White/Cool-Grey Molded 3/4 Skylight Roof (x=4..27, y=4..13) ---
    c.rect(5, 4, 26, 13, ink[0])
    c.rect(4, 6, 27, 13, ink[0])
    # 3/4 Domed top roof plane (y=5..10)
    c.rect(6, 5, 25, 10, cwh[4])
    c.rect(5, 7, 26, 10, cwh[4])
    c.hline(6, 25, 5, wht[6])
    c.hline(5, 25, 6, cwh[5])
    # Molded structural roof drainage channels across 3/4 top
    for rx in (10, 15, 21):
        c.vline(rx, 6, 10, cwh[2])
        c.vline(rx + 1, 6, 10, wht[5])
    # Front roof overhang eave lip (y=11..12)
    c.hline(5, 26, 11, wht[6])
    c.hline(5, 26, 12, cwh[2])

    # --- Blue-and-Grey Molded HDPE Cabin Body (x=4..27, y=13..42) ---
    c.rect(4, 13, 27, 42, ink[0])

    # Grey fluted structural corner pilasters (left x=5..7, right x=24..26)
    for y in range(13, 41):
        c.px(5, y, ibu[5])
        c.px(6, y, stl[4])
        c.px(7, y, stl[2])
        c.px(24, y, stl[3])
        c.px(25, y, stl[2])
        c.px(26, y, stl[1])
    # Cast shadow right under roof overhang
    c.hline(5, 26, 13, stl[1])

    # Royal-Blue upper transom header with dark ventilation louvers (x=8..23, y=14..17)
    c.rect(8, 14, 23, 17, blu[2])
    for vx in range(9, 22, 2):
        c.px(vx, 15, ink[0])
        c.px(vx, 16, blu[4])

    # Recessed Molded Blue Cabin Door (x=8..23, y=18..40)
    c.frame(8, 18, 23, 40, blu[0])
    c.rect(9, 19, 22, 39, blu[3])
    c.hline(9, 22, 19, blu[5])
    c.vline(9, 19, 39, blu[4])
    c.vline(22, 19, 39, blu[1])

    # Upper molded panel & White WC Restroom Pictogram Plate (x=11..20, y=20..27)
    c.frame(11, 20, 20, 27, blu[2])
    c.rect(13, 21, 18, 26, wht[6])
    # Male (blue) & Female (red) tiny pixel restroom icons on white plate
    c.px(14, 22, blu[3])
    c.vline(14, 24, 25, blu[3])
    c.px(17, 22, red[3])
    c.vline(17, 24, 25, red[3])
    c.px(16, 25, red[4])

    # Lower molded vertical ribbing panel on door (x=11..20, y=31..38)
    c.frame(11, 31, 20, 38, blu[2])
    for rx in (13, 15, 17, 19):
        c.vline(rx, 32, 37, blu[4])
        c.vline(rx - 1, 32, 37, blu[2])

    # Heavy black door grab handle & vacant/occupied rotary latch on right (x=19..22, y=27..31)
    c.rect(19, 27, 22, 31, ink[0])
    c.px(20, 28, grn[5])  # green '사용가능 / VACANT' indicator window!
    c.px(21, 28, red[3])
    c.vline(20, 29, 30, kur[3])

    # Two spring-loaded steel door hinges on left jamb (x=7..9, y=21..23 & y=34..36)
    for hy in (21, 34):
        c.rect(7, hy, 9, hy + 2, ink[0])
        c.vline(8, hy, hy + 2, ibu[6])

    # Yellow civil-defense property inventory sticker on grey right pilaster
    c.rect(24, 19, 26, 21, cha[6])
    c.px(25, 20, kur[0])

    # --- Heavy Dark Skid Base & Ribbed Anti-Slip Step Threshold (x=3..28, y=41..45) ---
    c.rect(3, 41, 28, 45, ink[0])
    c.hline(4, 27, 41, stl[4])  # 3/4 step top plane
    c.hline(4, 27, 42, kur[2])
    for sx in range(6, 26, 2):
        c.px(sx, 42, ibu[5])    # diamond-plate anti-slip tread glints
    c.hline(4, 27, 43, kur[1])
    # Forklift / tow slots in skid base
    c.rect(6, 43, 10, 44, ink[0])
    c.rect(21, 43, 25, 44, ink[0])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-shl-mat — 48x32px (3x2, Class C, decal)
# 대피소 바닥 깐 은박 돗자리·침낭(바닥) — Walkable metallic silver emergency
# thermal mat laid out with a dark sleeping bag.
# ---------------------------------------------------------------------------
def make_shl_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]

    # Class C walkable flat floor decal: NO tall vertical blocking mass, NO floating drop shadow.
    # Crisp 1px dark edge contact outline around flat thermal mat on tunnel concrete (x=2..45, y=3..28).
    c.rect(2, 3, 45, 28, ink[0])
    # Slight dog-eared / curled top-right corner for organic floor realism
    c.rect(43, 3, 45, 5, None)
    c.line(42, 3, 45, 6, ink[0])

    # Blue woven bias-tape edge binding around Korean silver foil mat ('은박 돗자리')
    c.rect(3, 4, 44, 27, blu[2])
    c.hline(3, 41, 4, blu[4])
    c.vline(3, 4, 26, blu[3])
    c.hline(3, 44, 27, blu[1])
    c.vline(44, 7, 27, blu[1])

    # --- Embossed Metallic Silver Thermal Foil Surface (x=4..43, y=5..26) ---
    for y in range(5, 27):
        for x in range(4, 44):
            if x >= 42 and y <= 5:
                continue
            # Quilted diamond foil embossing + diagonal metallic sheen bands
            sheen = (x + y * 2) % 13
            grid = ((x % 3 == 0) or (y % 3 == 0))
            if sheen in (0, 1):
                col = cwh[5] if not grid else ibu[6]
            elif sheen in (2, 3, 4):
                col = ibu[6] if not grid else ibu[5]
            elif sheen in (5, 6, 7, 8):
                col = ibu[5] if not grid else stl[3]
            else:
                col = stl[4] if not grid else stl[2]
            c.px(x, y, col)

    # Fold-crease lines across the unfolded tri-fold thermal mat (x=16 and x=31)
    for fx in (16, 31):
        c.vline(fx, 5, 26, stl[2])
        c.vline(fx + 1, 5, 26, ibu[7])

    # Curled dog-ear flap at top-right corner showing foam underside (x=41..44, y=4..7)
    c.px(42, 4, ibu[7])
    c.px(42, 5, cwh[5])
    c.px(43, 5, ibu[6])
    c.px(43, 6, blu[3])

    # Strip of grey duct tape anchoring mat corners flat to bunker floor
    c.rect(2, 5, 4, 7, stl[4])
    c.rect(2, 24, 4, 26, stl[3])
    c.rect(43, 24, 45, 26, stl[3])

    # Small flat emergency survival leaflet & pocket flashlight resting on upper-right foil (x=34..41, y=6..9)
    c.rect(34, 6, 40, 9, ink[0])
    c.rect(35, 7, 39, 8, yel[4])
    c.px(36, 7, red[3])
    c.px(38, 8, kur[1])

    # --- Flat Quilted Dark Sleeping Bag Laid Horizontally on Mat (x=7..42, y=10..25) ---
    # Rounded drawstring mummy hood on left (x=7..15, y=11..24)
    c.rect(8, 10, 41, 25, ink[0])
    c.rect(7, 12, 15, 23, ink[0])
    # Hood outer rim in dark navy-charcoal ripstop nylon
    c.rect(8, 12, 14, 23, nav[1])
    c.hline(8, 14, 11, nav[3])
    c.vline(8, 12, 22, nav[2])
    # Warm ochre/grey inner hood lining & small travel pillow nestled inside (x=9..14, y=13..22)
    c.rect(9, 13, 14, 22, cha[4])
    c.rect(10, 14, 13, 21, crm[4])  # flat camp pillow
    c.hline(10, 13, 14, wht[5])
    c.vline(10, 14, 20, crm[5])
    c.px(12, 17, crm[2])            # pillow dimple

    # Main Quilted Dark Charcoal-Navy Sleeping Bag Body (x=14..41, y=11..24)
    for y in range(11, 25):
        for x in range(14, 41):
            # Subtle curved quilt puff shading from top-left to bottom-right
            if y <= 12:
                base = kur[4]
            elif y <= 16:
                base = kur[3]
            elif y <= 21:
                base = kur[2]
            else:
                base = kur[1]
            c.px(x, y, base)

    # Vertical quilted baffle seams every 5px with puffy highlights
    for bx in (19, 24, 29, 34, 38):
        c.vline(bx, 11, 24, kur[0])
        c.vline(bx + 1, 12, 21, kur[4])
    # Horizontal center stitch seam
    c.hline(16, 40, 17, kur[1])
    c.hline(16, 40, 18, kur[3])

    # Turned-back open top-left collar flap revealing warm amber-ochre inner lining (x=14..20, y=11..16)
    c.rect(14, 11, 20, 16, ink[0])
    c.rect(15, 12, 19, 15, cha[6])
    c.hline(15, 19, 12, yel[4])
    c.px(19, 16, ibu[7])  # metallic zipper slider pull!

    # Side zipper track running along upper edge of sleeping bag
    for zx in range(20, 40, 2):
        c.px(zx, 11, ibu[5])

    # Boxed foot-end seam at right of sleeping bag (x=39..41, y=11..24)
    c.vline(40, 11, 24, nav[2])
    c.vline(41, 12, 23, ink[0])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-shl-door", 3, 3, "Class A", make_shl_door),
    ("oz-w02-shl-bunk", 2, 3, "Class A", make_shl_bunk),
    ("oz-w02-shl-wtr", 2, 2, "Class A", make_shl_wtr),
    ("oz-w02-shl-food", 3, 2, "Class A", make_shl_food),
    ("oz-w02-shl-med", 3, 2, "Class A", make_shl_med),
    ("oz-w02-shl-air", 3, 3, "Class A", make_shl_air),
    ("oz-w02-shl-lnt", 2, 2, "Class A", make_shl_lnt),
    ("oz-w02-shl-sign", 2, 2, "Class A", make_shl_sign),
    ("oz-w02-shl-wc", 2, 3, "Class A", make_shl_wc),
    ("oz-w02-shl-mat", 3, 2, "Class C (decal)", make_shl_mat),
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
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b10 Civil-Defense Bunker Tunnel (4x QA + 1x | occult-zombie.json)",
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

        short_id = item_id.replace("oz-w02-", "")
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
