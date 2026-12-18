#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b07.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b07
Title: 승무원 숙소·캡슐 침대·사물함·개인책상 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        """Filled rectangle with 45-degree chamfered corners."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                dy = min(y - y0, y1 - y)
                if dx + dy >= cut:
                    self.px(x, y, col)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-qtr-capsule (3x2 = 48x32, Class A)
# Enclosed white molded-polymer crew sleeping pod with recessed blue reading
# light, ergonomic pillow, navy bedding, and partial tambour shutter.
# ---------------------------------------------------------------------------
def make_qtr_capsule() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tea = R["teal"]
    ora = R["orange"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right deck contact shadow
    c.chamfer_rect(4, 26, 46, 30, 3, asp[0])
    c.hline(6, 44, 30, asp[1])

    # Molded white-polymer outer capsule shell (x=1..45, y=3..28, chamfered aero ends)
    c.chamfer_rect(1, 3, 45, 28, 3, cwh[0])
    c.chamfer_rect(2, 4, 44, 27, 2, cwh[3])

    # Top 3/4 polymer roof plane (y=4..11 -> ~32% of pod body height)
    c.chamfer_rect(2, 4, 44, 11, 2, whi[5])
    c.hline(5, 41, 4, cwh[3])    # back bevel
    c.hline(4, 42, 5, whi[4])
    c.hline(3, 43, 10, whi[6])   # sunlit front top crown
    c.hline(3, 43, 11, cwh[2])   # brow lip above alcove

    # Raised environmental air-scrubber blister on top-left roof (breaks upper silhouette)
    c.chamfer_rect(6, 1, 18, 6, 1, cwh[0])
    c.rect(7, 2, 17, 5, whi[5])
    c.hline(7, 17, 2, whi[6])
    for vx in (9, 11, 13):
        c.hline(vx, vx, 4, stl[2])
    c.px(15, 3, tea[5])          # active life-support LED
    c.px(16, 3, gls[6])

    # Top polymer expansion seams
    for sx in (24, 35):
        c.vline(sx, 4, 10, cwh[2])
        c.vline(sx + 1, 5, 9, whi[6])

    # Left & right curved front shell cheeks (x=2..6, x=40..44)
    c.rect(2, 12, 6, 25, whi[4])
    c.vline(2, 12, 24, whi[5])   # top-left light catch
    c.hline(2, 6, 19, cwh[2])    # horizontal polymer mold seam
    c.hline(2, 6, 20, whi[5])
    # Pod unit indicator badge on left cheek
    c.rect(3, 14, 5, 16, kur[1])
    c.px(4, 15, gls[6])
    c.px(5, 15, blu[4])

    c.rect(40, 12, 44, 25, cwh[2])
    c.vline(44, 12, 24, cwh[1])
    c.hline(40, 44, 19, cwh[0])
    c.hline(40, 44, 20, cwh[3])

    # Brushed-titanium alcove gasket ring (x=6..40, y=12..24)
    c.chamfer_rect(6, 12, 40, 24, 2, stl[1])
    c.chamfer_rect(7, 13, 39, 23, 1, stl[4])
    c.hline(8, 38, 12, stl[2])
    c.hline(8, 38, 24, stl[5])   # sunlit lower sill

    # Recessed sleeping alcove interior (x=8..33, y=13..23)
    c.rect(8, 13, 33, 22, ink[0])
    c.rect(8, 14, 33, 19, nav[0])
    # Recessed blue-cyan reading strip light under upper hood
    c.hline(10, 26, 13, gls[6])
    c.hline(9, 27, 14, blu[5])
    c.hline(10, 25, 15, gls[3])  # ambient blue wall wash
    c.hline(11, 22, 16, nav[1])
    # Interior cabin control touchpad on back wall
    c.rect(28, 15, 31, 17, kur[2])
    c.px(29, 16, tea[5])
    c.px(30, 16, ora[4])

    # Ergonomic white crew pillow on head end (left, x=8..14, y=18..22)
    c.chamfer_rect(8, 18, 14, 22, 1, whi[4])
    c.rect(9, 18, 13, 20, whi[6])
    c.hline(9, 13, 21, cwh[2])
    # Turned-down crisp white sheet collar
    c.rect(14, 19, 16, 22, whi[5])
    c.vline(14, 19, 21, whi[6])

    # Neatly tucked navy-blue crew thermal quilt (x=17..33, y=19..22)
    c.rect(17, 19, 33, 22, nav[3])
    c.hline(17, 32, 19, blu[4])  # blue reading-light sheen on blanket top
    c.hline(17, 33, 22, nav[1])
    for qx in (21, 26, 30):
        c.vline(qx, 20, 22, nav[2])
        c.px(qx + 1, 20, nav[4])
    # Cyan blanket trim stripe
    c.vline(18, 19, 22, gls[5])

    # Partially retracted tambour privacy shutter on right (x=34..39, y=13..23)
    c.rect(34, 13, 39, 23, cwh[2])
    for tx in (35, 37, 39):
        c.vline(tx, 13, 23, cwh[4])
        c.vline(tx - 1, 13, 23, stl[2])
    c.vline(34, 13, 23, stl[1])
    c.vline(35, 16, 20, whi[6])  # chrome shutter pull bar

    # Lower titanium base skirt & non-slip entry step (y=25..28)
    c.chamfer_rect(3, 25, 43, 28, 1, stl[1])
    c.rect(4, 25, 42, 27, stl[3])
    c.hline(5, 41, 25, stl[4])
    # Center rubberized step tread plate
    c.rect(15, 25, 29, 27, kur[1])
    for gx in range(17, 29, 2):
        c.px(gx, 26, stl[4])
    # Deck anchor bolts
    for ax in (7, 39):
        c.rect(ax, 26, ax + 1, 27, stl[5])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-qtr-bunk (2x3 = 32x48, Class A)
# Compact titanium double-decker crew bunk with neat navy blankets, white
# pillows, under-bunk gear drawers, and bolted side ladder.
# ---------------------------------------------------------------------------
def make_qtr_bunk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    til = R["tile"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadows under posts, drawer hull, and ladder feet
    c.rect(3, 44, 30, 46, asp[0])
    c.hline(5, 29, 46, asp[1])

    # Rear titanium corner posts & upper headboard bar (y=2..8)
    for px0 in (2, 27):
        c.rect(px0, 2, px0 + 2, 16, stl[1])
        c.vline(px0 + 1, 2, 15, stl[5])
        c.px(px0 + 1, 2, whi[6])
    c.rect(5, 3, 26, 5, stl[2])
    c.hline(5, 26, 3, stl[5])

    # --- UPPER BUNK 3/4 TOP PLANE (y=5..14, 10px deep mattress) ---
    c.rect(4, 5, 27, 14, stl[1])
    # White sheet head zone & pillow (left)
    c.rect(5, 5, 11, 13, whi[4])
    c.rect(5, 6, 9, 11, whi[6])   # plump white pillow
    c.hline(5, 9, 12, cwh[2])     # pillow shadow
    c.vline(10, 5, 13, whi[5])    # crisp sheet fold
    c.vline(11, 5, 13, cwh[2])
    # Neat navy-blue crew blanket (x=12..26, y=5..13)
    c.rect(12, 5, 26, 13, nav[3])
    c.rect(12, 5, 25, 8, nav[4])  # sunlit top-left blanket surface
    c.hline(12, 25, 6, blu[4])
    c.hline(12, 26, 13, nav[1])
    for fx in (16, 21):
        c.vline(fx, 6, 12, nav[2])
        c.vline(fx + 1, 6, 11, nav[4])
    c.vline(13, 5, 13, gls[5])    # cyan trim piping

    # Upper front safety guardrail (x=5..20, y=11..14; gap at x=21..26 for ladder)
    c.hline(5, 20, 11, stl[6])
    c.hline(5, 20, 12, stl[2])
    c.vline(12, 12, 14, stl[4])
    c.vline(20, 11, 14, stl[5])

    # Upper titanium bed-frame side girder (y=15..17) + cast shadow (y=18)
    c.rect(4, 15, 27, 17, stl[3])
    c.hline(4, 27, 15, stl[5])
    c.hline(4, 27, 17, stl[1])
    # Bunk number stencil badge
    c.rect(6, 16, 8, 16, gls[5])
    c.hline(5, 26, 18, ink[0])

    # --- LOWER BUNK (y=19..36) ---
    # Recessed dark back wall & personal reading light
    c.rect(5, 19, 26, 25, ink[1])
    c.rect(5, 20, 26, 24, til[0])
    c.hline(6, 9, 20, gls[6])     # warm-cyan lower berth reading lamp
    c.hline(6, 10, 21, blu[3])
    # Small wall storage pouch
    c.rect(14, 20, 19, 22, til[2])
    c.hline(14, 19, 20, til[4])

    # Lower mattress 3/4 top surface (x=5..26, y=25..33)
    c.rect(5, 25, 11, 33, cwh[3])
    c.rect(5, 26, 9, 31, whi[5])  # lower pillow
    c.hline(5, 9, 32, cwh[1])
    c.vline(10, 25, 33, whi[4])
    c.rect(11, 25, 26, 33, nav[2])
    c.rect(11, 29, 26, 32, nav[3])  # brighter front half catching cabin light
    c.hline(11, 25, 31, blu[3])
    c.hline(11, 26, 33, nav[1])
    c.vline(12, 25, 33, gls[4])
    c.vline(17, 26, 32, nav[1])

    # Lower titanium bed-frame girder (y=34..36)
    c.rect(4, 34, 27, 36, stl[3])
    c.hline(4, 27, 34, stl[5])
    c.hline(4, 27, 36, stl[1])

    # Under-bunk twin titanium footlocker drawers (x=5..26, y=37..42)
    c.rect(5, 37, 26, 42, stl[1])
    for dx0, dx1 in ((6, 15), (16, 25)):
        c.rect(dx0, 38, dx1, 41, ibu[3])
        c.hline(dx0, dx1, 38, ibu[5])
        c.hline(dx0 + 2, dx1 - 2, 39, stl[1])  # recessed drawer grip
        c.hline(dx0 + 2, dx1 - 2, 40, ibu[6])
        c.px(dx0 + 1, 39, tea[4])
    # Clear floor gap at y=43..44 between front posts (authentic bed leg silhouette!)
    c.rect(0, 43, 31, 43, (0, 0, 0, 0))
    c.shadow_under(5, 26, 43, 45, asp[0])

    # Front left & right full-height titanium corner posts (x=2..4, x=27..29, y=10..45)
    for px0, hi, mid in ((2, stl[6], stl[4]), (27, stl[5], stl[3])):
        c.rect(px0, 10, px0 + 2, 45, stl[1])
        c.vline(px0 + 1, 11, 44, mid)
        c.vline(px0, 11, 44, stl[2])
        c.px(px0 + 1, 10, hi)
        c.hline(px0, px0 + 2, 45, stl[2])  # deck foot pad

    # Right-front bolted titanium ladder (x=21..26, y=13..45)
    for lx in (21, 26):
        c.vline(lx, 13, 45, stl[1])
        c.vline(lx, 14, 44, stl[5])
        c.px(lx, 13, whi[6])
        c.px(lx, 45, stl[2])
    # Outer dark outline on ladder rails for crisp separation
    c.vline(20, 14, 42, stl[1])
    for ry in (18, 24, 30, 36, 41):
        c.hline(21, 26, ry, stl[6])
        c.hline(21, 26, ry + 1, stl[1])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-qtr-locker (2x3 = 32x48, Class A)
# Row of 3 brushed-steel crew gear lockers with keypad locks, ventilation
# louvers, raised exhaust manifold, and stowed EVA gear case on top.
# ---------------------------------------------------------------------------
def make_qtr_locker() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    con = R["concrete"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 30, 46, asp[0])
    c.hline(5, 29, 46, asp[1])

    # Main locker bank body with chamfered top shoulders (x=2..29, y=4..43)
    c.chamfer_rect(2, 4, 29, 14, 2, stl[1])
    c.rect(2, 12, 29, 43, stl[1])

    # --- TOP 3/4 PLANE (y=2..13, 12px high) ---
    c.chamfer_rect(3, 5, 28, 12, 1, stl[4])
    c.hline(4, 27, 5, stl[3])
    c.hline(3, 28, 11, stl[5])
    c.hline(3, 28, 12, whi[5])    # crisp front roof highlight
    c.hline(3, 28, 13, stl[1])    # eave shadow line
    # Bay seam lines on roof
    for sx in (11, 20):
        c.vline(sx, 5, 11, stl[2])
        c.vline(sx + 1, 6, 10, stl[5])

    # Raised rear ventilation duct manifold (x=13..26, y=2..5)
    c.rect(13, 2, 26, 5, ibu[1])
    c.rect(14, 3, 25, 4, ibu[5])
    c.hline(14, 25, 2, ibu[6])
    for vx in (16, 19, 22):
        c.px(vx, 4, ibu[1])

    # Compact orange EVA hard-shell gear case stowed on top-left bay (x=4..11, y=3..9)
    c.chamfer_rect(4, 3, 11, 9, 1, ora[0])
    c.rect(5, 4, 10, 6, ora[4])   # sunlit case lid
    c.hline(5, 10, 4, ora[5])
    c.rect(5, 7, 10, 8, ora[2])   # case front side
    c.px(6, 7, whi[5])            # metal clasps
    c.px(9, 7, whi[5])
    c.hline(5, 11, 10, stl[2])    # case shadow on locker roof

    # --- FRONT ELEVATION: 3 BRUSHED-STEEL LOCKER DOORS (y=14..41) ---
    bays = [(3, 10, tea[5]), (12, 19, tea[5]), (21, 28, ora[4])]
    for bx0, bx1, led_col in bays:
        c.rect(bx0, 14, bx1, 41, stl[3])
        # Top & left inner door bevel highlights
        c.hline(bx0, bx1, 14, stl[5])
        c.vline(bx0, 14, 40, stl[4])
        c.vline(bx1, 15, 41, stl[2])
        c.hline(bx0, bx1, 41, stl[2])

        # Subtle diagonal brushed-steel sheen
        for d in range(5):
            c.px(bx0 + 1 + d, 22 + d, stl[4])
            c.px(bx0 + 2 + d, 22 + d, cwh[3])

        # Crew ID nameplate slot (y=16..17)
        c.rect(bx0 + 2, 16, bx1 - 2, 17, stl[1])
        c.hline(bx0 + 2, bx1 - 3, 16, whi[5])
        c.px(bx1 - 2, 16, gls[5])

        # Upper 3-slit ventilation louvers (y=19, 21, 23)
        for ly in (19, 21, 23):
            c.hline(bx0 + 2, bx1 - 2, ly, stl[1])
            c.hline(bx0 + 2, bx1 - 2, ly + 1, stl[5])

        # Digital keypad lock & recessed handle on right side of each door (y=26..31)
        kx = bx1 - 3
        c.rect(kx, 26, kx + 2, 30, kur[1])
        c.px(kx + 1, 26, led_col)   # status LED (green-teal / amber)
        c.px(kx, 28, con[5])        # keypad buttons
        c.px(kx + 2, 28, con[5])
        c.px(kx, 29, con[4])
        c.px(kx + 2, 29, con[4])
        # Recessed vertical finger pull
        c.vline(bx1 - 1, 31, 33, stl[1])

        # Lower 3-slit ventilation louvers (y=35, 37, 39)
        for ly in (35, 37, 39):
            c.hline(bx0 + 2, bx1 - 2, ly, stl[1])
            c.hline(bx0 + 2, bx1 - 2, ly + 1, stl[4])

    # Recessed dark kickplate plinth & 4 steel leveling feet (y=42..45)
    c.rect(3, 42, 28, 43, kur[1])
    c.hline(3, 28, 42, kur[0])
    for fx in (3, 11, 19, 26):
        c.rect(fx, 44, fx + 2, 45, stl[1])
        c.hline(fx, fx + 1, 44, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-qtr-desk (2x2 = 32x32, Class A)
# Minimalist white-and-slate cabin workstation with glowing cyan holo-screen,
# touch keyboard, orange coffee mug, side drawer unit, and cyan swivel stool.
# ---------------------------------------------------------------------------
def make_qtr_desk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    ora = R["orange"]
    wod = R["wood"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadows under desk leg, drawer pedestal, and stool spider base
    c.rect(3, 24, 29, 27, asp[0])
    c.ellipse(12.5, 28.5, 6.0, 2.0, asp[0])
    c.hline(9, 17, 30, asp[1])

    # --- DESK LEGS & RIGHT DRAWER PEDESTAL (y=15..25) ---
    # Left A-frame titanium leg
    c.rect(3, 15, 5, 25, stl[1])
    c.vline(4, 16, 24, stl[5])
    c.hline(3, 6, 25, stl[3])
    # Dark recessed modesty back-panel in knee-well
    c.rect(6, 15, 19, 19, til[0])
    c.hline(6, 19, 19, til[1])
    # Right 2-drawer slate storage pedestal (x=20..28, y=15..25)
    c.rect(20, 15, 28, 25, stl[1])
    c.rect(21, 16, 27, 24, til[2])
    c.vline(21, 16, 24, til[3])
    c.hline(21, 27, 20, stl[1])   # drawer split seam
    for hy in (18, 22):
        c.hline(23, 25, hy, gls[5])

    # --- DESK 3/4 TOP SURFACE (x=2..29, y=7..15 -> 9px deep!) ---
    c.chamfer_rect(2, 7, 29, 15, 2, cwh[0])
    c.chamfer_rect(3, 8, 28, 14, 1, whi[5])
    c.hline(4, 27, 8, cwh[4])
    c.hline(3, 28, 14, whi[6])    # sunlit front lip
    c.hline(3, 28, 15, cwh[2])    # beveled front fascia
    c.hline(21, 27, 15, gls[5])   # cyan accent bar over drawer bay

    # Inset slate capacitive keyboard mat (x=9..19, y=11..13)
    c.rect(9, 11, 19, 13, kur[1])
    for kx in range(10, 19, 2):
        c.px(kx, 12, gls[5])
        c.px(kx + 1, 12, tea[3])

    # Small angled datapad on left of desk (x=4..7, y=10..12)
    c.rect(4, 10, 7, 12, stl[2])
    c.rect(5, 10, 6, 11, gls[5])

    # Crew ceramic coffee mug on right of desk (x=23..26, y=9..12)
    c.rect(23, 9, 25, 12, ora[2])
    c.vline(23, 9, 11, ora[4])
    c.hline(23, 25, 9, whi[6])    # mug rim
    c.px(24, 9, wod[1])           # dark coffee inside!
    c.px(26, 10, ora[3])          # mug handle
    c.px(26, 11, ora[2])

    # --- FLOATING CYAN HOLO-MONITOR (x=7..21, y=1..9) ---
    # Brushed-titanium neck mount
    c.rect(13, 8, 15, 10, stl[2])
    c.vline(14, 8, 10, stl[5])
    # Holographic screen frame & glowing cyan UI
    c.chamfer_rect(7, 1, 21, 8, 1, gls[2])
    c.rect(8, 2, 20, 7, blu[1])
    c.frame(8, 2, 20, 7, gls[4])
    c.hline(9, 19, 8, gls[6])     # bright holo-emitter bottom bar
    # Crisp UI telemetry bars & waveform
    c.hline(10, 15, 3, whi[6])
    c.hline(10, 13, 5, tea[5])
    c.hline(10, 17, 6, gls[5])
    c.rect(16, 3, 18, 5, tea[4])
    c.px(17, 4, whi[6])

    # --- CYAN-PADDED SWIVEL STOOL IN FRONT (x=7..17, y=17..29) ---
    # 4-spoke brushed-steel spider base & casters
    c.hline(8, 16, 28, stl[2])
    c.hline(9, 15, 27, stl[5])
    c.px(8, 29, kur[1])
    c.px(16, 29, kur[1])
    c.px(12, 29, kur[1])
    # Central pneumatic chrome column
    c.rect(11, 23, 13, 27, stl[2])
    c.vline(12, 23, 27, stl[6])
    # 3/4 elliptical molded cyan cushion seat (y=17..22)
    c.ellipse(12.0, 20.0, 5.2, 2.7, til[1])
    c.ellipse(12.0, 19.5, 4.5, 2.2, tea[3])
    c.ellipse(11.5, 19.0, 3.2, 1.4, tea[5])
    c.px(10, 18, gls[6])          # top-left cushion specular highlight

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-qtr-sofa (3x2 = 48x32, Class A)
# Sleek modern slate-and-cyan padded spaceship crew lounge sofa with curved
# wrap-around armrests, cyan piping, throw pillow, and brushed metal legs.
# ---------------------------------------------------------------------------
def make_qtr_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    til = R["tile"]
    kaw = R["kawara"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    stl = R["steel"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath legs & frame
    c.chamfer_rect(4, 26, 45, 30, 3, asp[0])
    c.hline(7, 43, 30, asp[1])

    # Clear under-sofa gap before drawing splayed titanium legs
    # Four angled brushed-steel legs (y=24..28)
    for lx0, lx1 in ((5, 7), (16, 17), (30, 31), (40, 42)):
        c.rect(lx0, 24, lx1, 28, stl[1])
        c.vline(lx0, 25, 27, stl[5])
        c.px(lx0, 28, stl[3])

    # Curved modular sofa outer shell (x=2..45, y=3..24)
    c.chamfer_rect(2, 3, 45, 24, 4, til[0])

    # --- CURVED BACKREST 3/4 TOP ROLL (y=3..9) ---
    c.chamfer_rect(3, 4, 44, 10, 3, til[3])
    c.hline(6, 41, 4, til[4])
    c.hline(5, 42, 5, gls[6])     # signature cyan accent piping along backrest crest!
    c.hline(5, 42, 6, tea[4])
    c.hline(6, 41, 7, til[4])
    c.hline(8, 39, 9, til[1])     # inner backrest shadow crease
    # Modular backrest cushion seams
    for sx in (18, 29):
        c.vline(sx, 4, 9, til[1])
        c.vline(sx + 1, 4, 8, til[5])

    # --- WRAP-AROUND CURVED ARMRESTS (x=2..9, x=38..45, y=6..23) ---
    # Left armrest (sunlit top-left)
    c.chamfer_rect(2, 6, 9, 23, 2, til[0])
    c.chamfer_rect(3, 7, 8, 17, 1, til[4])
    c.rect(4, 7, 7, 13, til[5])   # 3/4 top bolster surface
    c.vline(4, 7, 15, gls[5])     # curved cyan piping down arm
    c.rect(4, 14, 7, 16, stl[5])  # brushed-metal armrest cup inlay
    c.px(5, 15, stl[2])
    c.rect(3, 18, 8, 22, til[2])  # front rounded arm fascia

    # Right armrest (shaded side)
    c.chamfer_rect(38, 6, 45, 23, 2, til[0])
    c.chamfer_rect(39, 7, 44, 17, 1, til[3])
    c.rect(40, 7, 43, 13, til[4])
    c.vline(43, 7, 15, tea[4])
    c.rect(40, 14, 43, 16, stl[4])
    c.px(41, 15, stl[2])
    c.rect(39, 18, 44, 22, til[1])

    # --- DEEP 3/4 SEAT CUSHIONS (x=9..38, y=10..20 -> 11px deep!) ---
    cushions = [(9, 18), (19, 28), (29, 38)]
    for cx0, cx1 in cushions:
        c.rect(cx0, 10, cx1, 19, kaw[3])
        c.rect(cx0, 11, cx1 - 1, 18, til[4])
        c.hline(cx0, cx1, 10, til[1])      # deep tuck shadow under backrest
        c.hline(cx0 + 1, cx1 - 1, 12, til[5])
        c.hline(cx0, cx1, 18, blu[4])      # sunlit front seat roll
        c.hline(cx0, cx1, 19, til[2])
        c.vline(cx1, 10, 19, til[1])       # cushion gap seam
        # Subtle tufted cushion dimple
        mx = (cx0 + cx1) // 2
        c.px(mx, 14, til[2])
        c.px(mx + 1, 14, til[5])

    # Angled cyan-teal throw pillow nestled in left corner (x=10..15, y=9..14)
    c.chamfer_rect(10, 9, 15, 14, 1, tea[1])
    c.rect(11, 10, 14, 13, tea[4])
    c.hline(11, 13, 10, gls[6])
    c.px(11, 11, whi[6])

    # Front upholstered bolster & brushed-titanium under-chassis rail (y=20..25)
    c.rect(9, 20, 38, 22, til[2])
    c.hline(9, 38, 20, til[3])
    c.chamfer_rect(4, 23, 43, 25, 1, stl[1])
    c.hline(5, 42, 24, stl[5])
    c.hline(17, 30, 24, gls[5])   # subtle cyan lounge under-glow bar

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-qtr-table (2x2 = 32x32, Class A)
# Low rounded metallic lounge coffee table with smoked-sapphire glass top,
# glowing cyan holo-coaster, two beverage tumblers, and lower magazine shelf.
# ---------------------------------------------------------------------------
def make_qtr_table() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    ora = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Elliptical ground contact shadow
    c.ellipse(16.0, 26.5, 13.0, 3.2, asp[0])
    c.ellipse(16.5, 27.2, 11.5, 2.2, asp[1])

    # Lower floating dark-titanium utility shelf (x=7..24, y=21..25)
    c.chamfer_rect(7, 21, 24, 25, 2, ibu[1])
    c.chamfer_rect(8, 22, 23, 24, 1, ibu[3])
    # Lounge tablet/magazine stacked on lower shelf
    c.rect(11, 22, 17, 24, blu[3])
    c.hline(11, 16, 22, whi[5])

    # Curved titanium cantilever sled legs at 4 rounded corners
    for lx in (4, 25):
        c.rect(lx, 18, lx + 2, 27, stl[1])
        c.vline(lx + 1, 19, 26, stl[5])
        c.hline(lx, lx + 2, 27, stl[3])

    # --- ROUNDED STADIUM-OVAL 3/4 TABLETOP (x=2..29, y=5..20) ---
    # Front titanium rim thickness (y=7..20)
    c.chamfer_rect(2, 7, 29, 20, 5, stl[1])
    c.chamfer_rect(3, 8, 28, 19, 4, stl[3])
    # Top brushed-titanium bezel plane (y=5..18 -> 14px deep top!)
    c.chamfer_rect(2, 5, 29, 18, 5, stl[1])
    c.chamfer_rect(3, 6, 28, 17, 4, stl[5])
    c.hline(8, 22, 6, whi[6])     # top-left metallic glint
    c.hline(8, 23, 18, stl[4])    # front metallic apron highlight
    c.hline(11, 20, 19, gls[4])   # subtle cyan front rim accent

    # Inset smoked-sapphire tempered glass surface (x=5..26, y=7..16)
    c.chamfer_rect(5, 7, 26, 16, 3, gls[1])
    c.chamfer_rect(6, 8, 25, 15, 2, gls[2])
    # Crisp diagonal glass reflection streaks
    for d in range(6):
        c.px(7 + d, 13 - d, gls[4])
        c.px(8 + d, 13 - d, gls[3])
        c.px(18 + (d // 2), 14 - (d // 2), gls[3])

    # Center glowing cyan holo-coaster pad (cx=15, cy=12)
    c.ellipse(15.0, 12.2, 3.2, 1.8, tea[3])
    c.ellipse(15.0, 12.0, 2.2, 1.1, gls[6])
    c.px(15, 12, tea[5])

    # Beverage tumbler 1: Tall frosted-cyan synth drink (x=10..12, y=7..11)
    c.rect(10, 7, 12, 11, gls[4])
    c.vline(10, 7, 11, gls[6])
    c.hline(10, 12, 7, whi[6])
    c.px(13, 11, gls[0])          # tiny tabletop contact shadow

    # Beverage tumbler 2: Warm amber-orange juice tumbler (x=20..22, y=9..12)
    c.rect(20, 9, 22, 12, ora[3])
    c.vline(20, 9, 12, ora[5])
    c.hline(20, 22, 9, whi[6])
    c.px(23, 12, gls[0])

    # Sleek small crew pocket-pad on front-left of glass (x=7..9, y=13..14)
    c.rect(7, 13, 9, 14, cwh[4])
    c.px(8, 13, blu[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-qtr-shower (2x3 = 32x48, Class A)
# Clean curved D-cylinder white modular spaceship sonic-shower & hygiene pod
# with sonic dome emitter and translucent frosted-cyan sliding glass door.
# ---------------------------------------------------------------------------
def make_qtr_shower() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Curved bottom-right deck contact shadow
    c.chamfer_rect(5, 42, 29, 46, 4, asp[0])
    c.hline(8, 27, 46, asp[1])

    # Curved cylindrical pod outer body (x=3..28, y=2..45, rounded crown & pan)
    c.chamfer_rect(3, 2, 28, 15, 4, cwh[0])
    c.rect(3, 10, 28, 41, cwh[0])
    c.chamfer_rect(3, 38, 28, 45, 3, cwh[0])

    # --- 3/4 DOME ROOF TOP PLANE (y=2..13, 12px = ~28% height) ---
    c.chamfer_rect(4, 3, 27, 13, 3, whi[5])
    c.chamfer_rect(5, 3, 20, 11, 2, whi[6])  # top-left sunlit polymer dome
    c.hline(6, 25, 12, whi[6])               # rounded front crown highlight
    c.hline(5, 26, 13, cwh[2])               # crown overhang lip

    # Central circular sonic-wave transducer & steam extractor on roof (cx=15.5, cy=7.5)
    c.ellipse(15.5, 7.5, 6.2, 2.8, stl[2])
    c.ellipse(15.5, 7.5, 5.0, 2.0, stl[5])
    c.ellipse(15.5, 7.5, 3.4, 1.3, tea[4])
    c.hline(14, 17, 7, gls[6])

    # --- CURVED WHITE POLYMER SIDE PILLARS (x=4..7, x=24..27, y=12..41) ---
    # Left sunlit curved column
    c.rect(4, 12, 7, 41, whi[5])
    c.vline(4, 12, 41, whi[6])
    c.vline(7, 13, 41, cwh[2])
    for sy in (20, 33):
        c.hline(4, 7, sy, cwh[2])
        c.hline(4, 7, sy + 1, whi[6])
    # Exterior digital hygiene/temp control panel on left pillar
    c.rect(5, 23, 6, 28, kur[1])
    c.px(5, 24, tea[5])
    c.px(6, 24, gls[6])
    c.px(5, 26, blu[4])
    c.px(5, 27, blu[5])

    # Right shaded curved column
    c.rect(24, 12, 27, 41, cwh[3])
    c.vline(24, 13, 41, whi[4])
    c.vline(27, 12, 41, cwh[1])
    for sy in (20, 33):
        c.hline(24, 27, sy, cwh[1])
        c.hline(24, 27, sy + 1, cwh[4])

    # --- CURVED FROSTED-CYAN GLASS SLIDING DOOR (x=8..23, y=14..40) ---
    c.rect(8, 14, 23, 40, stl[2])
    c.hline(8, 23, 14, stl[4])
    c.hline(8, 23, 40, stl[5])

    # Upper tinted glass zone (y=15..21) showing interior sonic mist ring
    c.rect(9, 15, 22, 21, gls[2])
    c.hline(12, 19, 16, stl[5])   # interior overhead sonic shower ring
    c.hline(13, 18, 17, gls[6])   # active cyan sonic mist glow
    c.vline(15, 18, 21, tea[4])   # rear sonic emitter column hint

    # Mid frosted privacy band (y=22..33) with translucent frosted stripes
    c.rect(9, 22, 22, 33, gls[4])
    for fy in (23, 25, 27, 29, 31):
        c.hline(9, 22, fy, gls[5])
    for fy in (24, 28, 32):
        c.hline(10, 21, fy, cwh[4])

    # Lower tinted glass zone (y=34..39)
    c.rect(9, 34, 22, 39, gls[3])
    c.rect(9, 34, 14, 36, gls[4])  # subtle interior wash ledge silhouette

    # Crisp diagonal specular reflections across curved glass door
    for d in range(8):
        c.px(10 + d, 25 - d, gls[6])
        if 22 <= 25 - d <= 33:
            c.px(11 + d, 25 - d, whi[6])
    for d in range(6):
        c.px(13 + d, 37 - d, gls[5])

    # Vertical chrome sliding-door handle on right (x=20..21, y=23..31)
    c.rect(20, 23, 21, 31, stl[1])
    c.vline(20, 24, 30, whi[6])
    c.vline(21, 24, 30, stl[4])

    # --- WATERTIGHT MOLDED BASE TRAY (y=41..45) ---
    c.chamfer_rect(4, 41, 27, 44, 2, cwh[3])
    c.hline(5, 26, 41, whi[6])    # sunlit threshold step lip
    c.hline(5, 26, 42, whi[4])
    c.hline(6, 25, 44, stl[2])    # deck seal gasket

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-qtr-ward (2x3 = 32x48, Class A)
# Sleek paneled built-in crew automatic wardrobe with chamfered bulkhead frame,
# backlit sapphire-blue status strips, uniform viewport, and sliding doors.
# ---------------------------------------------------------------------------
def make_qtr_ward() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 30, 46, asp[0])
    c.hline(6, 29, 46, asp[1])

    # Chamfered bulkhead cabinet body (x=2..29, y=3..44)
    c.chamfer_rect(2, 3, 29, 15, 3, cwh[0])
    c.rect(2, 12, 29, 42, cwh[0])
    c.chamfer_rect(3, 40, 28, 44, 2, stl[1])

    # --- 3/4 TOP PLANE (y=3..13, 11px = ~26% height) ---
    c.chamfer_rect(3, 4, 28, 12, 2, cwh[4])
    c.hline(5, 26, 4, cwh[3])
    c.hline(4, 27, 11, whi[6])    # sunlit front header edge
    # Stepped top garment-carousel drive housing (x=7..24, y=4..9)
    c.chamfer_rect(7, 4, 24, 9, 1, stl[2])
    c.rect(8, 5, 23, 8, til[3])
    c.hline(8, 23, 5, stl[5])
    c.px(10, 7, blu[5])           # drive status LED
    c.px(11, 7, gls[6])

    # Overhanging header brow with backlit sapphire-blue status strip (y=12..13)
    c.hline(4, 27, 12, stl[2])
    c.hline(6, 25, 13, blu[5])
    c.hline(9, 22, 13, gls[6])    # bright backlit center core

    # --- OUTER CHAMFERED BULKHEAD SIDE CHEEKS (x=3..5, x=26..28) ---
    c.rect(3, 12, 5, 41, whi[4])
    c.vline(3, 12, 41, whi[5])
    c.rect(26, 12, 28, 41, cwh[2])
    c.vline(28, 12, 41, cwh[1])
    for sy in (22, 34):
        c.hline(3, 5, sy, cwh[2])
        c.hline(26, 28, sy, cwh[0])

    # --- RECESSED TWIN SLIDING DOORS (x=6..25, y=14..38) ---
    c.rect(6, 14, 25, 38, stl[1])

    # Left sliding door (x=6..14) + Right sliding door (x=17..25)
    for dx0, dx1, is_left in ((6, 14, True), (17, 25, False)):
        base_hi = whi[5] if is_left else cwh[4]
        base_mid = cwh[4] if is_left else cwh[3]
        c.rect(dx0, 14, dx1, 38, base_mid)
        c.hline(dx0, dx1, 14, base_hi)
        c.vline(dx0, 14, 38, base_hi)
        # Sleek slate-navy mid accent band (y=24..29)
        c.rect(dx0, 24, dx1, 29, til[2])
        c.hline(dx0, dx1, 24, blu[4])
        c.hline(dx0, dx1, 29, til[4])

    # Vertical tinted glass uniform-inspection slit on left door (x=8..11, y=16..27)
    c.rect(8, 16, 11, 27, stl[1])
    c.rect(9, 17, 10, 26, gls[1])
    # Hanging crew uniform jackets visible inside!
    c.vline(9, 18, 25, nav[4])    # navy fleet jacket 1
    c.px(9, 18, whi[6])           # crisp white shoulder stripe
    c.px(9, 19, ora[4])           # officer rank pip
    c.vline(10, 19, 26, blu[3])   # blue science tunic 2
    c.px(10, 17, gls[5])          # glass reflection pixel

    # Center vertical backlit sapphire-blue status channel (x=15..16, y=14..38)
    c.rect(15, 14, 16, 38, nav[1])
    c.vline(15, 15, 37, blu[5])
    c.vline(16, 15, 37, blu[4])
    c.vline(15, 20, 31, gls[6])

    # Biometric touch-open pad on right door (x=18..20, y=25..28)
    c.rect(18, 25, 20, 28, kur[1])
    c.px(19, 26, gls[6])
    c.px(19, 27, blu[5])

    # Lower vacuum boot-storage drawer & beveled titanium plinth (y=39..44)
    c.rect(6, 39, 25, 42, stl[3])
    c.hline(6, 25, 39, stl[5])
    c.hline(12, 19, 40, stl[1])   # recessed toe-drawer pull
    c.hline(12, 19, 41, stl[5])
    c.rect(4, 43, 27, 44, stl[2])
    c.hline(5, 26, 43, stl[3])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-qtr-plant (1x2 = 16x32, Class A)
# Tiny illuminated glass bio-lamp bonsai terrarium bringing lush greenery to
# a spaceship crew cabin.
# ---------------------------------------------------------------------------
def make_qtr_plant() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    ced = R["cedar"]
    soi = R["soil"]
    asp = R["asphalt"]

    # Elliptical ground contact shadow
    c.ellipse(8.0, 28.5, 5.5, 2.0, asp[0])
    c.hline(5, 12, 30, asp[1])

    # --- 3/4 TOP HALO GROW-LAMP HOOD (y=3..9) ---
    c.ellipse(7.5, 5.5, 5.2, 2.6, cwh[0])
    c.ellipse(7.5, 5.2, 4.3, 1.9, whi[5])
    c.hline(5, 9, 4, whi[6])      # sunlit dome crown
    c.px(5, 5, tea[5])            # tiny bio-lamp status LED
    # Glowing full-spectrum grow-light ring underneath hood (y=8..9)
    c.hline(4, 11, 8, whi[6])
    c.hline(5, 10, 9, gls[6])

    # Brushed-titanium rear-left C-spine arm connecting hood to base (x=2..3, y=6..22)
    c.vline(2, 7, 22, stl[1])
    c.vline(3, 6, 22, stl[5])

    # --- CLEAR GLASS TERRARIUM DOME & MINIATURE BONSAI (y=9..21) ---
    # Subtle dark-glass back depth & curved glass side walls
    c.rect(4, 9, 12, 20, gls[1])
    c.vline(4, 9, 20, gls[4])
    c.vline(12, 9, 20, gls[3])
    c.vline(13, 10, 20, gls[2])

    # Sculpted miniature bonsai tree inside glass
    # Twisted cedar trunk & two branches (y=14..19)
    for tx, ty, tc in [
        (7, 19, ced[2]), (8, 19, ced[1]),
        (7, 18, ced[3]), (8, 18, ced[2]),
        (6, 17, ced[3]), (7, 17, ced[2]),
        (6, 16, ced[4]), (8, 16, ced[2]), (9, 16, ced[3]),
        (5, 15, ced[4]),
    ]:
        c.px(tx, ty, tc)

    # Lush emerald bonsai canopy pads bathed in overhead grow-light (y=10..16)
    # Main upper-left crown pad
    c.ellipse(6.8, 12.2, 3.2, 2.1, fol[2])
    c.ellipse(6.5, 11.7, 2.5, 1.5, fol[4])
    c.hline(5, 8, 10, grn[5])     # bright grow-lamp lit top leaves!
    c.hline(5, 7, 11, fol[6])
    # Secondary right bonsai pad
    c.ellipse(9.5, 14.8, 2.3, 1.4, fol[1])
    c.hline(8, 11, 14, fol[4])
    c.hline(9, 10, 13, grn[4])

    # Mossy soil bed & tiny river stone inside glass (y=19..21)
    c.hline(4, 12, 20, soi[2])
    c.hline(5, 11, 21, soi[1])
    c.hline(5, 7, 19, mos[4])
    c.px(9, 19, mos[3])
    c.px(10, 19, whi[5])          # miniature zen accent pebble

    # Crisp glass dome specular highlights (drawn over chamber edges)
    c.px(4, 10, whi[6])
    c.px(4, 11, gls[6])
    c.px(12, 11, gls[5])
    c.px(12, 12, gls[5])

    # --- 3/4 MOLDED WHITE POLYMER BIO-POT BASE (y=21..29) ---
    c.chamfer_rect(2, 21, 13, 28, 2, cwh[0])
    c.rect(3, 22, 12, 27, whi[4])
    c.hline(3, 12, 21, whi[6])    # sunlit 3/4 pot rim
    c.rect(3, 22, 6, 27, whi[5])  # cylindrical left highlight
    c.vline(12, 22, 27, cwh[2])   # cylindrical right shade
    # Recessed glowing cyan bio-hydration ring (y=25)
    c.hline(3, 12, 25, tea[4])
    c.hline(4, 8, 25, gls[6])
    # Dark titanium foot ring (y=28..29)
    c.rect(4, 28, 11, 29, stl[1])
    c.hline(5, 10, 28, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-qtr-rug-dc (3x2 = 48x32, Class C, decal=True)
# Walkable modern slate-blue cabin floor mat with chamfered octagonal corners,
# fine woven textile texture, and crisp silver-and-cyan geometric trim.
# ---------------------------------------------------------------------------
def make_qtr_rug_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    til = R["tile"]
    kaw = R["kawara"]
    con = R["concrete"]
    pav = R["pavement"]
    gls = R["glass"]
    blu = R["blue"]

    # Flat octagonal-chamfered floor mat silhouette (x=2..45, y=2..29, cut=4)
    # 1px low-profile outer binding (zero drop shadow — lies completely flat on deck!)
    c.chamfer_rect(2, 2, 45, 29, 4, pav[1])
    # Top/left subtle binding bevel
    for x in range(6, 42):
        c.px(x, 2, til[2])
    for y in range(6, 26):
        c.px(2, y, til[2])

    # Crisp 1px silver outer binding trim
    c.chamfer_rect(3, 3, 44, 28, 4, con[4])
    # Main slate-blue woven rug body
    c.chamfer_rect(4, 4, 43, 27, 3, til[2])

    # Gentle walkable horizontal micro-weave textile grain (low contrast)
    for y in range(5, 27):
        for x in range(5, 43):
            if c.get_a(x, y) == 0:
                continue
            dx = min(x - 4, 43 - x)
            dy = min(y - 4, 27 - y)
            if dx + dy < 3:
                continue
            if y % 2 == 0:
                col = til[3] if ((x + y // 2) % 4 != 0) else kaw[3]
            else:
                col = til[2] if ((x + y) % 3 != 0) else kaw[2]
            c.px(x, y, col)

    # Inner recessed geometric silver-and-cyan border track (x=7..40, y=7..24)
    c.hline(10, 37, 7, til[5])
    c.hline(10, 37, 24, con[3])
    c.vline(7, 10, 21, til[5])
    c.vline(40, 10, 21, con[3])
    # 45-degree chamfered inner frame corners + subtle cyan corner chevrons
    for d in range(3):
        c.px(7 + d, 9 - d, til[5])
        c.px(40 - d, 9 - d, til[4])
        c.px(7 + d, 22 + d, til[4])
        c.px(40 - d, 22 + d, con[3])
    for cx, cy in ((9, 9), (38, 9), (9, 22), (38, 22)):
        c.px(cx, cy, gls[4])

    # Side geometric accent ticks at mid-height (y=15..16)
    c.hline(8, 12, 15, til[5])
    c.hline(8, 12, 16, gls[3])
    c.hline(35, 39, 15, til[5])
    c.hline(35, 39, 16, gls[3])

    # Central foreshortened 3/4 geometric starfleet hexagon-lozenge motif (x=16..31, y=11..20)
    c.chamfer_rect(16, 11, 31, 20, 3, til[4])
    c.chamfer_rect(17, 12, 30, 19, 3, blu[2])
    c.chamfer_rect(19, 13, 28, 18, 2, til[5])
    c.chamfer_rect(20, 14, 27, 17, 1, gls[3])
    c.hline(22, 25, 15, til[6])
    c.hline(22, 25, 16, gls[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-qtr-capsule", 3, 2, "Class A", make_qtr_capsule),
    ("sf-w01-qtr-bunk", 2, 3, "Class A", make_qtr_bunk),
    ("sf-w01-qtr-locker", 2, 3, "Class A", make_qtr_locker),
    ("sf-w01-qtr-desk", 2, 2, "Class A", make_qtr_desk),
    ("sf-w01-qtr-sofa", 3, 2, "Class A", make_qtr_sofa),
    ("sf-w01-qtr-table", 2, 2, "Class A", make_qtr_table),
    ("sf-w01-qtr-shower", 2, 3, "Class A", make_qtr_shower),
    ("sf-w01-qtr-ward", 2, 3, "Class A", make_qtr_ward),
    ("sf-w01-qtr-plant", 1, 2, "Class A", make_qtr_plant),
    ("sf-w01-qtr-rug-dc", 3, 2, "Class C", make_qtr_rug_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Bridge, Medbay & Lab - Batch sf01_b07 Crew Quarters, Capsule Beds, Lockers & Desk (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 35, 49, 255), outline=(56, 68, 90, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 60, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 76, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 76, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 98, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 48, 64, 255), outline=(88, 102, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 192, 255))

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
