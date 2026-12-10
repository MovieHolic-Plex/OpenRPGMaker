#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b04.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b04
Title: 우주선 브릿지·VIP 럭셔리 스위트 선실 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

Color = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[Color]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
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

    def px(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def rrect(self, x0: int, y0: int, x1: int, y1: int, r: int, col: Color) -> None:
        """Filled rounded rectangle using integer pixel corner cutoffs."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = 0
                if x < x0 + r:
                    dx = (x0 + r) - x
                elif x > x1 - r:
                    dx = x - (x1 - r)
                dy = 0
                if y < y0 + r:
                    dy = (y0 + r) - y
                elif y > y1 - r:
                    dy = y - (y1 - r)
                if dx > 0 and dy > 0:
                    if dx * dx + dy * dy > (r + 0.35) * (r + 0.35):
                        continue
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: Color) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_opaque(self, col_fn: Callable[[int, int], Color]) -> None:
        """Add or tint 4-connected outer boundary of current opaque mask if needed."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.px(x, y, col_fn(x, y))
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-vip-bed (3x3 = 48x48, Class A)
# Luxurious white-and-navy floating king bed with soft cyan base glow and crisp pillows.
# ---------------------------------------------------------------------------
def make_vip_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    stl = R["steel"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Anti-gravity hover glow & ground contact shadow beneath cantilevered bed
    c.rrect(8, 43, 41, 46, 2, asp[0])
    c.rrect(9, 42, 39, 45, 2, gls[1])
    c.rrect(10, 42, 37, 44, 2, gls[3])
    c.hline(12, 35, 42, gls[5])
    c.hline(14, 33, 43, tea[4])
    for gx in (13, 14, 23, 24, 32, 33):
        c.px(gx, 42, gls[6])
        c.px(gx, 43, tea[5])

    # Sculpted wrap-around wingback headboard + integrated floating bedside ledges
    # Left & right floating nightstand wings (x=1..7, x=40..46, y=11..19)
    for wx0, wx1 in ((1, 7), (40, 46)):
        c.rrect(wx0, 11, wx1, 18, 1, stl[1])
        c.rect(wx0 + 1, 12, wx1 - 1, 15, cwh[4])
        c.hline(wx0 + 1, wx1 - 1, 12, whi[6])
        c.hline(wx0 + 1, wx1 - 1, 16, stl[4])
        c.hline(wx0 + 1, wx1 - 1, 17, gls[5])  # cyan edge accent
    # Nightstand micro-props: crystal water tumbler on left, glowing tablet on right
    c.rect(3, 9, 5, 13, gls[4])
    c.px(3, 9, whi[6])
    c.px(4, 10, gls[6])
    c.rect(42, 12, 44, 14, gls[5])
    c.px(43, 13, whi[6])

    # Headboard main structure (x=4..43, y=2..15)
    c.rrect(4, 2, 43, 15, 2, stl[1])
    # 3/4 headboard top crown rail (y=3..5)
    c.rrect(5, 3, 42, 6, 1, cwh[4])
    c.hline(6, 41, 3, whi[6])
    c.hline(6, 41, 5, stl[5])
    # Curved white wing bolsters (x=5..8 and x=39..42) with warm reading sconces
    for bx0, bx1 in ((5, 8), (39, 42)):
        c.rect(bx0, 6, bx1, 14, cwh[3])
        c.vline(bx0, 6, 14, whi[5])
        c.rect(bx0 + 1, 7, bx0 + 2, 9, cha[7])  # warm bedside reading sconce
        c.px(bx0 + 1, 7, whi[6])
        c.px(bx0 + 1, 10, cha[5])

    # Deep-navy velvet tufted headboard upholstery (x=9..38, y=6..14)
    c.rect(9, 6, 38, 14, nav[1])
    for panel_x in (10, 17, 24, 31):
        c.rect(panel_x, 7, panel_x + 5, 13, nav[2])
        c.hline(panel_x, panel_x + 5, 7, nav[4])
        c.vline(panel_x, 7, 13, nav[3])
        c.px(panel_x + 2, 10, nav[0])  # button tuft dimple
        c.px(panel_x + 3, 10, nav[4])

    # Floating cantilevered bed chassis & mattress (x=6..41, y=13..41)
    c.rrect(6, 13, 41, 41, 3, stl[1])
    # White fitted mattress upper sheet zone (y=13..22)
    c.rrect(7, 13, 40, 23, 2, cwh[4])
    c.hline(8, 39, 13, whi[5])

    # Twin crisp luxury king pillows (left x=9..22, right x=25..38, y=12..19)
    for px0, px1 in ((9, 22), (25, 38)):
        c.rrect(px0, 12, px1, 19, 2, nav[2])  # navy piping outline
        c.rrect(px0 + 1, 13, px1 - 1, 18, 1, whi[5])
        c.hline(px0 + 2, px1 - 2, 13, whi[6])
        c.hline(px0 + 2, px1 - 3, 14, whi[6])
        c.hline(px0 + 2, px1 - 2, 18, cwh[3])
        # Soft pillow crease
        mid = (px0 + px1) // 2
        c.px(mid - 1, 16, cwh[3])
        c.px(mid, 16, cwh[4])
        c.px(mid + 1, 15, cwh[4])

    # Center decorative navy-and-gold accent bolster cushion (x=19..28, y=16..20)
    c.rrect(19, 16, 28, 20, 1, nav[0])
    c.rect(20, 17, 27, 19, nav[3])
    c.hline(20, 27, 17, nav[5])
    c.vline(23, 17, 19, cha[6])
    c.vline(24, 17, 19, cha[7])

    # Crisp folded white top-sheet turnover (y=20..22)
    c.rect(7, 20, 40, 22, whi[6])
    c.hline(7, 40, 22, cwh[3])
    c.vline(7, 20, 22, whi[5])
    c.vline(40, 20, 22, cwh[2])

    # Royal-navy quilted luxury duvet top plane (x=7..40, y=23..35)
    c.rect(7, 23, 40, 35, nav[3])
    c.hline(8, 39, 23, nav[4])
    c.vline(7, 23, 35, nav[4])
    c.vline(40, 23, 35, nav[1])
    # Quilted channels & top-left sheen
    for qx in (13, 20, 27, 34):
        c.vline(qx, 24, 34, nav[2])
        c.vline(qx + 1, 24, 34, nav[4])
    c.hline(8, 39, 27, nav[2])
    c.hline(8, 39, 28, nav[4])
    for hx, hy in ((10, 25), (11, 25), (16, 25), (23, 25), (10, 33), (17, 33)):
        c.px(hx, hy, nav[5])

    # Champagne-gold silk bed runner across foot of top plane (y=29..32) + side drape
    c.rect(6, 29, 41, 32, cha[5])
    c.hline(7, 40, 29, cha[7])
    c.hline(7, 40, 30, cha[6])
    c.hline(7, 40, 32, cha[4])
    for rx in range(9, 39, 4):
        c.px(rx, 31, cha[7])

    # Front elevation: duvet overhang bullnose (y=35..37) + floating white/titanium skirt (y=38..40)
    c.hline(8, 39, 35, nav[4])  # front rounded duvet crest
    c.hline(7, 40, 36, nav[2])
    c.hline(7, 40, 37, nav[0])
    # Floating platform front fascia with continuous cyan fiber-optic trim
    c.hline(8, 39, 38, whi[5])
    c.hline(8, 39, 39, gls[6])  # crisp cyan LED line
    c.hline(10, 14, 39, whi[6])
    c.hline(33, 37, 39, gls[5])
    c.hline(9, 38, 40, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-vip-sofa (4x2 = 64x32, Class A)
# Sleek luxury curved white leather spaceship sectional sofa with slate cushions.
# ---------------------------------------------------------------------------
def make_vip_sofa() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    nav = R["navy"]
    stl = R["steel"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow following true L-sectional footprint
    c.rrect(5, 23, 44, 26, 2, asp[0])
    c.rrect(43, 27, 61, 30, 2, asp[0])
    c.hline(6, 42, 26, asp[1])
    c.hline(45, 60, 30, asp[1])

    # Outer sculpted L-sectional shell (main span x=3..43, y=3..24; right chaise x=43..60, y=3..29)
    c.rrect(3, 3, 60, 24, 3, cwh[0])
    c.rrect(43, 14, 60, 29, 3, cwh[0])

    # Wrap-around curved white-leather backrest 3/4 top crest (y=4..7)
    c.rrect(4, 4, 59, 8, 2, cwh[4])
    c.hline(6, 57, 4, whi[6])
    c.hline(5, 58, 5, whi[5])
    c.hline(5, 58, 7, cwh[2])

    # Left curved armrest (x=4..8, y=5..22) & right chaise bolster arm (x=56..59, y=5..26)
    c.rrect(4, 5, 8, 21, 2, cwh[4])
    c.vline(5, 6, 19, whi[6])
    c.vline(8, 7, 20, cwh[2])

    c.rrect(56, 5, 59, 26, 2, cwh[3])
    c.vline(57, 6, 24, whi[5])
    c.vline(56, 7, 24, cwh[2])

    # Plump segmented white-leather back cushions (4 bays across y=8..13)
    bays = [(9, 19), (20, 30), (31, 41), (42, 55)]
    for bx0, bx1 in bays:
        c.rect(bx0, 8, bx1, 13, cwh[3])
        c.hline(bx0 + 1, bx1 - 1, 8, whi[6])
        c.hline(bx0 + 1, bx1 - 1, 9, whi[5])
        c.vline(bx0, 8, 13, cwh[1])
        c.hline(bx0 + 1, bx1 - 1, 13, cwh[1])

    # Deep seat cushions top plane: 3 standard lounge seats (y=14..19) + deep right chaise (y=14..24)
    for bx0, bx1 in bays[:3]:
        c.rect(bx0, 14, bx1, 19, whi[5])
        c.hline(bx0 + 1, bx1 - 1, 14, cwh[4])
        c.hline(bx0 + 1, bx1 - 1, 19, whi[6])  # crisp front bullnose highlight
        c.vline(bx0, 14, 19, cwh[2])
        mid = (bx0 + bx1) // 2
        c.px(mid, 16, cwh[2])  # seat tuft dimple
        c.px(mid + 1, 16, whi[6])

    # Elongated chaise lounge seat top plane (x=42..55, y=14..24)
    c.rect(42, 14, 55, 24, whi[5])
    c.vline(42, 14, 24, cwh[2])
    c.hline(43, 55, 18, cwh[3])
    c.hline(43, 55, 19, whi[6])
    c.hline(43, 55, 24, whi[6])
    c.px(48, 16, cwh[2])
    c.px(49, 16, whi[6])

    # Slate-and-navy luxury accent pillows + folded cashmere throw on chaise
    # Left corner slate pillow (x=9..15, y=10..15)
    c.rrect(9, 10, 15, 15, 1, til[1])
    c.rect(10, 11, 14, 14, til[3])
    c.hline(10, 13, 11, til[5])
    c.px(10, 12, til[5])

    # L-corner double accent pillows (navy + cool slate, x=37..45, y=9..15)
    c.rrect(37, 10, 42, 15, 1, nav[1])
    c.rect(38, 11, 41, 14, nav[3])
    c.hline(38, 41, 11, nav[5])
    c.rrect(42, 9, 47, 14, 1, til[1])
    c.rect(43, 10, 46, 13, til[4])
    c.hline(43, 45, 10, til[6])

    # Right bolster slate cushion (x=50..55, y=10..15)
    c.rrect(50, 10, 55, 15, 1, til[1])
    c.rect(51, 11, 54, 14, til[3])
    c.hline(51, 53, 11, til[5])

    # Draped slate throw blanket across lower chaise (x=44..54, y=20..27)
    c.rect(44, 20, 53, 27, til[2])
    c.rect(45, 20, 52, 24, til[4])
    c.hline(45, 52, 20, til[5])
    c.vline(45, 20, 27, til[5])
    c.hline(45, 52, 25, til[3])
    c.hline(45, 52, 27, til[1])

    # Front elevation: white leather lower fascia + titanium trim + cyan under-LED + chrome sled feet
    # Main span front (x=4..42, y=20..23)
    c.hline(5, 42, 20, cwh[3])
    c.hline(5, 42, 21, cwh[2])
    c.hline(5, 42, 22, stl[4])
    c.hline(7, 41, 23, gls[5])  # subtle cyan cabin accent line
    for fx in (6, 7, 23, 24, 39, 40):
        c.px(fx, 23, stl[6])
        c.px(fx, 24, stl[3])

    # Chaise front (x=43..59, y=25..28)
    for x in range(43, 60):
        if x < 44 or x > 53:
            c.px(x, 25, cwh[3])
            c.px(x, 26, cwh[2])
    c.hline(44, 58, 27, stl[4])
    c.hline(46, 57, 28, gls[5])
    for fx in (45, 46, 56, 57):
        c.px(fx, 28, stl[6])
        c.px(fx, 29, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-vip-desk (3x2 = 48x32, Class A)
# Polished dark-slate executive starship desk with transparent holo-display.
# ---------------------------------------------------------------------------
def make_vip_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    tea = R["teal"]
    whi = R["white"]
    nav = R["navy"]
    cha = R["cha"]
    asp = R["asphalt"]

    # High-back captain's executive chair tucked behind center of desk (x=18..29, y=1..10)
    c.rrect(18, 1, 29, 10, 2, stl[1])
    c.rrect(19, 2, 28, 9, 1, whi[4])
    c.hline(20, 27, 2, whi[6])
    c.rect(20, 4, 27, 8, nav[2])
    c.hline(21, 26, 4, nav[4])
    c.vline(23, 3, 8, stl[5])
    c.vline(24, 3, 8, stl[4])

    # Ground contact shadow under curved boomerang executive desk
    c.rrect(5, 26, 45, 30, 3, asp[0])
    c.hline(16, 31, 29, asp[1])

    # Curved panoramic desk body: left/right pedestals extend 2px deeper (y=28) than center arch (y=26)
    c.rrect(3, 9, 44, 26, 3, kur[0])
    c.rrect(3, 12, 15, 28, 2, kur[0])
    c.rrect(32, 12, 44, 28, 2, kur[0])

    # 3/4 Top plane: polished dark-slate desktop (y=9..18) framed by brushed platinum rim
    c.rrect(4, 9, 43, 18, 2, stl[5])
    c.hline(6, 41, 9, whi[5])
    c.rrect(5, 10, 42, 17, 2, kur[2])
    # Glossy obsidian-slate diagonal specular reflections
    for rx, ry in (
        (7, 11), (8, 11), (9, 12), (10, 12), (11, 13),
        (34, 11), (35, 11), (36, 12), (37, 12),
        (19, 15), (20, 15), (21, 16), (22, 16),
    ):
        c.px(rx, ry, ibu[4])
        c.px(rx + 1, ry, kur[3])

    # Desktop accessories: left touch comm-pad + stylus, right captain's brass/gold plaque
    c.rect(6, 13, 11, 16, gls[2])
    c.rect(7, 14, 10, 15, gls[5])
    c.px(8, 14, whi[6])
    c.hline(12, 13, 15, stl[6])  # silver stylus

    c.rect(36, 14, 41, 16, cha[4])
    c.hline(37, 40, 14, cha[7])
    c.px(38, 15, cha[6])

    # Brushed platinum front desktop bevel (y=18)
    c.hline(5, 42, 18, stl[6])
    c.hline(15, 32, 17, stl[5])
    c.hline(15, 32, 18, kur[1])  # subtle curved center inward recess!

    # Panoramic transparent holo-display arc rising from desktop (x=11..36, y=4..14)
    # Twin chrome projector emitters on desktop (x=13..16, x=31..34, y=13..15)
    for ex in (13, 31):
        c.rect(ex, 13, ex + 3, 15, stl[3])
        c.hline(ex, ex + 3, 13, gls[6])
        c.hline(ex + 1, ex + 2, 14, whi[6])

    # Curved holographic glass screen (slight upward arc in center y=4..12, wings y=5..13)
    for x in range(11, 37):
        arc = 0 if 16 <= x <= 31 else 1
        y_top = 4 + arc
        y_bot = 12 + arc
        c.px(x, y_top, gls[6])  # crisp luminous top bezel
        for y in range(y_top + 1, y_bot):
            # Translucent sapphire-cyan glass gradient
            col = gls[3] if (x + y) % 3 != 0 else blu[3]
            c.px(x, y, col)
        c.px(x, y_bot, gls[5])
    c.vline(11, 5, 13, gls[5])
    c.vline(36, 5, 13, gls[5])

    # Holographic starship schematic & orbital telemetry UI inside screen
    # Left orbital target rings
    c.frame(14, 7, 19, 11, gls[5])
    c.px(16, 9, whi[6])
    c.px(17, 9, tea[5])
    # Center starship vector silhouette & trajectory line
    c.hline(21, 27, 8, whi[6])
    c.hline(22, 25, 7, gls[6])
    c.hline(22, 25, 9, tea[5])
    c.px(28, 8, cha[7])
    # Right telemetry bars
    c.hline(30, 34, 7, tea[5])
    c.hline(30, 33, 9, gls[6])
    c.hline(30, 34, 11, cha[6])

    # Front elevation: left/right titanium drawer pedestals + center recessed emblem fascia
    for px0, px1 in ((4, 14), (33, 43)):
        c.rect(px0, 19, px1, 27, kur[2])
        c.vline(px0, 19, 27, stl[4])
        c.vline(px1, 19, 27, kur[1])
        c.hline(px0 + 1, px1 - 1, 22, kur[1])
        c.hline(px0 + 3, px1 - 3, 20, stl[5])  # upper drawer pull
        c.hline(px0 + 3, px1 - 3, 24, stl[5])  # lower drawer pull
        c.hline(px0 + 1, px1 - 1, 27, stl[3])

    # Center recessed dark-slate modesty panel (x=15..32, y=18..25) with glowing bridge chevron
    c.rect(15, 18, 32, 25, kur[1])
    c.hline(15, 32, 18, gls[5])  # under-top cyan light wash
    c.hline(15, 32, 25, stl[4])
    # Glowing cyan captain's insignia chevron in center
    c.px(23, 20, whi[6])
    c.px(24, 20, whi[6])
    c.px(22, 21, gls[6])
    c.px(25, 21, gls[6])
    c.px(21, 22, gls[5])
    c.px(26, 22, gls[5])
    c.hline(22, 25, 23, tea[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-vip-shelf (3x3 = 48x48, Class A)
# Illuminated luxury recessed wall shelving holding miniature starship models and books.
# ---------------------------------------------------------------------------
def make_vip_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    cha = R["cha"]
    aka = R["aka"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rrect(4, 44, 46, 46, 1, asp[0])
    c.hline(5, 45, 46, asp[1])

    # Upper display cabinet (x=4..43, y=2..32) + stepped wider lower credenza (x=2..45, y=31..44)
    c.rrect(4, 2, 43, 32, 1, kur[0])
    c.rrect(2, 31, 45, 44, 1, kur[0])

    # Upper 3/4 top architectural crown slab (y=2..8 -> 7px deep top plane)
    c.rect(5, 3, 42, 7, ibu[5])
    c.hline(5, 42, 3, ibu[6])
    c.hline(5, 42, 4, ibu[5])
    c.hline(5, 42, 8, whi[5])  # crisp front crown edge
    c.hline(5, 42, 9, kur[1])  # overhang shadow
    # Recessed LED light strip groove on top slab
    c.hline(9, 38, 5, stl[3])
    c.hline(10, 37, 6, gls[5])

    # Brushed titanium side pilasters (x=5..6 and x=41..42, y=9..31)
    c.rect(5, 9, 6, 31, stl[4])
    c.vline(5, 9, 31, stl[5])
    c.rect(41, 9, 42, 31, stl[3])

    # --- Tier 1 Display Alcoves (y=10..20) ---
    # Left Bay (x=7..17): glowing alien turquoise crystal relic
    c.rect(7, 10, 17, 20, gls[0])
    c.hline(8, 16, 10, gls[5])  # LED downlight
    c.px(12, 10, whi[6])
    c.rect(8, 11, 16, 19, gls[1])
    # Brass stand + faceted turquoise crystal cluster
    c.hline(10, 14, 19, cha[6])
    c.vline(12, 14, 17, tea[5])
    c.vline(11, 15, 18, tea[4])
    c.vline(13, 15, 18, gls[6])
    c.px(12, 13, whi[6])

    # Vertical mullion (x=18)
    c.vline(18, 10, 20, stl[4])

    # Right Hero Bay (x=19..40): miniature VIP luxury starship scale model on flight stand!
    c.rect(19, 10, 40, 20, nav[0])
    c.hline(20, 39, 10, cha[7])  # warm gallery LED strip
    c.px(25, 10, whi[6])
    c.px(34, 10, whi[6])
    c.rect(20, 11, 39, 19, nav[1])
    # Flight stand
    c.hline(27, 32, 19, stl[5])
    c.line(29, 19, 30, 16, stl[5])
    # Sleek white-and-gold starship cruiser model pointing right-upward
    c.hline(22, 36, 15, whi[6])  # main fuselage spine
    c.hline(23, 37, 16, cwh[4])
    c.px(38, 15, cha[6])  # golden nose cone
    c.hline(34, 36, 14, gls[6])  # cockpit canopy
    c.hline(25, 31, 14, whi[5])  # upper dorsal fin
    c.hline(24, 30, 17, stl[4])  # lower wing pod
    # Glowing cyan thruster nacelles at stern
    c.px(21, 14, gls[6])
    c.px(21, 15, whi[6])
    c.px(21, 16, tea[5])
    c.px(22, 14, nav[4])

    # Horizontal illuminated glass shelf divider (y=21)
    c.hline(7, 40, 21, stl[5])
    c.hline(8, 39, 22, gls[5])

    # --- Tier 2 Display Alcoves (y=23..31) ---
    c.rect(7, 23, 40, 31, kur[1])
    c.vline(20, 23, 31, stl[3])
    c.vline(31, 23, 31, stl[3])

    # Bay 2A (x=7..19): luxury collector books + chrome bookend
    books = [
        (8, 25, nav[4], nav[5]),
        (10, 24, aka[4], aka[6]),
        (12, 24, cwh[4], whi[6]),
        (14, 25, cha[5], cha[7]),
        (16, 26, tea[3], tea[5]),
    ]
    for bx, by, bcol, bhl in books:
        c.rect(bx, by, bx + 1, 30, bcol)
        c.px(bx, by, bhl)
        c.px(bx, by + 2, cha[7])  # spine foil stamp
    c.vline(18, 27, 30, stl[6])  # chrome bookend

    # Bay 2B (x=21..30): golden armillary orbital globe relic
    c.hline(22, 29, 23, gls[4])
    c.ellipse(25.5, 27.0, 2.6, 2.4, cha[5])
    c.ellipse(25.5, 27.0, 1.6, 1.5, blu[4])
    c.px(25, 26, whi[6])
    c.px(27, 25, cha[7])
    c.hline(24, 27, 30, cha[6])

    # Bay 2C (x=32..40): vertical miniature shuttle + stacked art folios
    c.vline(34, 24, 29, whi[6])
    c.vline(35, 25, 29, cwh[3])
    c.px(34, 24, aka[5])  # red nose tip
    c.px(33, 29, aka[4])
    c.px(36, 29, aka[4])
    c.hline(37, 39, 29, nav[4])
    c.hline(37, 39, 30, cha[6])

    # --- Stepped Lower Credenza 3/4 Counter Ledge (y=32..35 -> 4px deep second top plane) ---
    c.rect(3, 32, 44, 34, ibu[5])
    c.hline(3, 44, 32, ibu[6])
    c.hline(3, 44, 35, whi[5])  # crisp front counter lip
    # Small glowing data-slate resting on counter ledge
    c.rect(9, 33, 14, 34, gls[5])
    c.px(10, 33, whi[6])

    # Lower Credenza Front Doors (y=36..42) + recessed cyan toe-kick (y=43)
    c.rect(3, 36, 44, 42, kur[2])
    c.hline(3, 44, 36, kur[1])
    for dx in (16, 31):
        c.vline(dx, 36, 42, kur[0])
        c.vline(dx + 1, 36, 42, kur[3])
    # Brushed gold/champagne door pulls
    for hx in (13, 18, 29, 33):
        c.vline(hx, 38, 40, cha[6])
    # Continuous recessed cyan toe-kick glow
    c.hline(4, 43, 43, gls[5])
    c.hline(10, 37, 43, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-vip-bar (2x2 = 32x32, Class A)
# Backlit glass luxury drink cabinet displaying frosted decanters and crystal glasses.
# ---------------------------------------------------------------------------
def make_vip_bar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rrect(4, 28, 30, 30, 1, asp[0])
    c.hline(5, 29, 30, asp[1])

    # Cabinet outer chassis (x=2..29, y=4..28)
    c.rrect(2, 4, 29, 28, 1, kur[0])

    # 3/4 Top plane: cool Carrara-white marble countertop (y=4..11 -> 8px = 32% height)
    c.rect(3, 5, 28, 10, cwh[4])
    c.hline(4, 27, 4, whi[6])
    c.hline(3, 28, 5, whi[5])
    # Delicate marble veining
    for vx, vy in ((7, 7), (8, 8), (15, 6), (16, 7), (17, 7), (23, 8), (24, 9)):
        c.px(vx, vy, cwh[2])
    c.hline(3, 28, 11, stl[6])  # brushed chrome front edge bezel

    # Luxury barware arranged on top counter (protruding above y=4 for organic silhouette!)
    # 1) Faceted crystal whiskey/wine decanter on left (x=5..9, y=1..8)
    c.rect(6, 5, 8, 8, cha[5])  # amber vintage spirit
    c.px(6, 5, cha[7])
    c.px(8, 7, aka[4])
    c.vline(5, 5, 8, gls[5])
    c.vline(9, 5, 8, gls[4])
    c.hline(6, 8, 4, gls[6])
    c.vline(7, 2, 3, gls[6])
    c.px(7, 1, whi[6])  # crystal stopper glint

    # 2) Twin crystal stemware glasses in center (x=12..14 and x=16..18, y=3..8)
    for gx in (13, 17):
        c.rect(gx - 1, 3, gx + 1, 5, gls[5])
        c.px(gx - 1, 3, whi[6])
        c.px(gx, 4, aka[5])  # sip of rosé/wine
        c.vline(gx, 6, 7, gls[6])
        c.hline(gx - 1, gx + 1, 8, whi[5])

    # 3) Brushed chrome ice chiller bucket on right (x=21..26, y=4..9)
    c.rect(21, 5, 26, 9, stl[3])
    c.hline(21, 26, 4, gls[6])  # sparkling ice cubes peeking at rim
    c.px(22, 4, whi[6])
    c.px(24, 4, whi[6])
    c.vline(21, 5, 9, stl[5])
    c.hline(22, 25, 9, stl[1])

    # Front elevation (y=12..28): dark-titanium cabinet framing twin backlit glass doors
    c.rect(3, 12, 28, 27, kur[2])
    c.hline(3, 28, 12, kur[1])
    # Tiny cyan digital chill indicator on upper right bezel
    c.px(26, 12, gls[6])
    c.px(27, 12, tea[5])

    # Left & right backlit chiller glass windows (x=4..14 and x=17..27, y=13..26)
    for wx0, wx1 in ((4, 14), (17, 27)):
        c.rect(wx0, 13, wx1, 26, gls[2])
        c.hline(wx0, wx1, 13, gls[5])  # top LED strip inside cabinet
        c.vline(wx0, 13, 26, gls[4])
        c.hline(wx0, wx1, 19, cha[5])  # warm wood/champagne mid wine shelf

    # Upper shelf contents (y=14..18): frosted decanters & crystal glasses
    for gx in (6, 9, 12):
        c.px(gx, 14, whi[6])
        c.vline(gx, 15, 17, gls[6])
        c.px(gx + 1, 16, gls[5])
    # Frosted carafes on right upper shelf
    c.rect(19, 15, 21, 18, gls[6])
    c.px(19, 15, whi[6])
    c.px(20, 14, whi[6])
    c.rect(23, 15, 25, 18, tea[4])
    c.px(23, 15, tea[5])
    c.px(24, 14, whi[6])

    # Lower wine cradle rack (y=20..25): glowing chilled bottles lying horizontally
    bottle_cols = [
        (5, 21, red[4], whi[6]),
        (9, 21, tea[4], cha[7]),
        (12, 21, red[3], whi[6]),
        (6, 24, cha[6], whi[6]),
        (11, 24, red[4], cha[7]),
        (18, 21, tea[4], whi[6]),
        (22, 21, cha[6], whi[6]),
        (25, 21, red[4], cha[7]),
        (19, 24, red[3], whi[6]),
        (24, 24, tea[5], whi[6]),
    ]
    for bx, by, bbody, bneck in bottle_cols:
        c.rect(bx, by, bx + 1, by + 1, bbody)
        c.px(bx, by, bneck)

    # Center French-door mullion & vertical brushed-chrome handles
    c.rect(15, 13, 16, 26, kur[1])
    c.vline(14, 17, 21, stl[6])
    c.vline(17, 17, 21, stl[6])

    # Brushed steel lower rail & corner plinth feet
    c.hline(3, 28, 27, stl[3])
    c.rect(3, 28, 6, 28, stl[4])
    c.rect(25, 28, 28, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-vip-bath (3x2 = 48x32, Class A)
# Modern sunken white circular spa tub filled with glowing turquoise warm water.
# ---------------------------------------------------------------------------
def make_vip_bath() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    tea = R["teal"]
    gls = R["glass"]
    stl = R["steel"]
    til = R["tile"]
    ced = R["cedar"]
    wod = R["wood"]
    asp = R["asphalt"]

    cx, cy = 26.0, 13.5
    rx_out, ry_out = 18.5, 9.5

    # Ground contact shadow under circular tub & left spa steps
    c.ellipse(cx + 1.0, 20.5, rx_out + 0.5, 9.0, asp[0])
    c.rrect(3, 25, 14, 29, 2, asp[0])

    # Curved white fluted exterior spa apron (extruded down from y=13.5 to base y=20.0)
    for y in range(13, 30):
        for x in range(7, 46):
            # Check if inside vertical cylinder projection between top ellipse and bottom ellipse (cy_bot=19.8)
            dx = (x - cx) / rx_out
            if abs(dx) > 1.0:
                continue
            y_top_edge = cy + ry_out * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_bot_edge = 19.8 + 8.8 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y <= y_bot_edge and y >= cy:
                # Outer border vs fluted white body vs glowing cove strip
                dist_bot = y_bot_edge - y
                if abs(dx) > 0.95 or dist_bot < 0.85:
                    c.px(x, y, cwh[0])
                elif 0.85 <= dist_bot < 2.1:
                    # Recessed glowing turquoise-cyan cove light at base!
                    c.px(x, y, tea[5] if dx < 0.2 else gls[5])
                else:
                    # Top-left lit curved white acrylic skirt with subtle vertical ribs
                    if dx < -0.45:
                        col = whi[5] if x % 3 != 0 else cwh[4]
                    elif dx < 0.25:
                        col = cwh[4] if x % 3 != 0 else cwh[3]
                    else:
                        col = cwh[2] if x % 3 != 0 else cwh[1]
                    c.px(x, y, col)

    # Top 3/4 circular rim ellipse
    for y in range(3, 25):
        for x in range(7, 46):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.89:
                    # Soft dark-coolwhite outer rim contour on back/sides, bright lip on front
                    c.px(x, y, cwh[0] if dy < 0.25 else whi[6])
                else:
                    # Glossy white rim deck shaded from top-left
                    shade = dx * 0.5 + dy * 0.5
                    if shade < -0.2:
                        c.px(x, y, whi[6])
                    elif shade < 0.25:
                        c.px(x, y, whi[5])
                    else:
                        c.px(x, y, cwh[4])

    # Inner basin + glowing turquoise warm spa water (rx_in=14.5, ry_in=6.8)
    rx_in, ry_in = 14.5, 6.8
    for y in range(6, 22):
        for x in range(11, 42):
            dx = (x - cx) / rx_in
            dy = (y - cy) / ry_in
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.86:
                    c.px(x, y, cwh[2] if dy < 0 else gls[6])
                elif y < cy - 3.6:
                    # Visible inner back porcelain wall above waterline!
                    c.px(x, y, cwh[3] if dx > 0 else whi[5])
                else:
                    # Luminous warm turquoise jacuzzi water with concentric depth & submerged step
                    wdx = (x - cx) / 13.5
                    wdy = (y - (cy + 0.7)) / 5.8
                    wd = math.sqrt(wdx * wdx + wdy * wdy)
                    if wd > 0.82:
                        col = tea[5]  # glowing underwater LED perimeter
                    elif 0.52 < wd <= 0.62:
                        col = gls[6]  # concentric ripple shimmer
                    elif wd > 0.45:
                        col = tea[4]
                    elif 0.20 < wd <= 0.28:
                        col = tea[5]
                    else:
                        col = gls[4] if (x + y) % 2 == 0 else tea[3]
                    c.px(x, y, col)

    # Bubbly hydro-jet white foam clusters & water sparkles
    for bx, by in (
        (15, 13), (16, 12), (17, 13), (22, 11), (23, 11),
        (34, 12), (35, 13), (36, 13), (28, 16), (29, 16), (20, 16),
    ):
        c.px(bx, by, whi[6])
        c.px(bx + 1, by, gls[6])

    # Ergonomic padded slate headrests on rim (back-left & right)
    c.rrect(14, 5, 20, 7, 1, til[2])
    c.hline(15, 19, 5, til[5])
    c.hline(15, 19, 6, til[4])

    c.rrect(36, 7, 41, 10, 1, til[2])
    c.hline(37, 40, 7, til[5])
    c.hline(37, 40, 8, til[4])

    # Brushed chrome waterfall spout & digital touch panel on back-right rim (x=29..34, y=4..10)
    c.rect(29, 4, 33, 6, stl[2])
    c.hline(30, 32, 4, whi[6])
    c.hline(30, 32, 5, stl[5])
    c.px(34, 6, gls[6])  # glowing touch dial
    # Cascading turquoise-white waterfall stream into tub
    c.rect(30, 7, 31, 10, whi[6])
    c.vline(32, 7, 10, gls[6])
    c.hline(29, 32, 11, whi[6])

    # Asymmetric teak/cedar 2-tier spa step block on front-left (x=2..13, y=17..28)
    c.rrect(2, 18, 13, 28, 1, wod[1])
    # Upper step (x=5..13, y=18..22)
    c.rect(6, 19, 12, 21, ced[5])
    c.hline(6, 12, 19, ced[6])
    c.hline(6, 12, 22, ced[2])
    # Lower step (x=3..11, y=22..27)
    c.rect(3, 22, 10, 25, ced[4])
    c.hline(3, 10, 22, ced[6])
    c.hline(3, 10, 24, ced[3])
    c.hline(3, 10, 26, ced[2])
    c.hline(3, 10, 27, gls[5])  # subtle step safety LED
    # Rolled fluffy white spa towel resting on upper step
    c.rrect(6, 16, 11, 19, 1, cwh[2])
    c.rect(7, 17, 10, 18, whi[6])
    c.px(10, 18, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-vip-table (3x2 = 48x32, Class A)
# Upscale floating-glass dining table set with silver tableware and centerpiece light.
# ---------------------------------------------------------------------------
def make_vip_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    stl = R["steel"]
    til = R["tile"]
    nav = R["navy"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow under central pedestal and 4 chairs
    c.rrect(15, 25, 33, 29, 2, asp[0])
    c.rrect(3, 22, 10, 25, 1, asp[0])
    c.rrect(38, 22, 45, 25, 1, asp[0])

    # Rear pair of white-leather & chrome VIP dining chairs tucked behind table (y=2..9)
    for cx0 in (12, 27):
        c.rrect(cx0, 2, cx0 + 8, 9, 2, stl[1])
        c.rrect(cx0 + 1, 3, cx0 + 7, 8, 1, cwh[3])
        c.hline(cx0 + 2, cx0 + 6, 3, whi[6])
        c.hline(cx0 + 2, cx0 + 6, 4, whi[5])
        c.hline(cx0 + 2, cx0 + 6, 6, til[3])

    # Left & right side-tucked sculptural dining chairs (x=2..9 and x=38..45, y=10..24)
    # Left chair facing right
    c.rrect(2, 10, 9, 23, 2, stl[1])
    c.rect(3, 11, 5, 20, whi[5])  # curved outer/top leather back
    c.vline(3, 11, 19, whi[6])
    c.rect(5, 14, 8, 19, til[4])  # slate seat pad
    c.hline(5, 8, 14, til[5])
    c.hline(3, 8, 21, stl[5])     # chrome cantilevered sled rail
    c.hline(4, 8, 22, stl[3])

    # Right chair facing left
    c.rrect(38, 10, 45, 23, 2, stl[1])
    c.rect(42, 11, 44, 20, cwh[4])
    c.vline(43, 11, 19, whi[6])
    c.rect(39, 14, 42, 19, til[3])
    c.hline(39, 42, 14, til[5])
    c.hline(39, 44, 21, stl[5])
    c.hline(39, 43, 22, stl[3])

    # Sculptural central V-strut brushed-chrome pedestal base (x=15..32, y=19..28)
    c.rrect(15, 24, 32, 28, 2, stl[1])
    c.rrect(16, 25, 31, 27, 1, stl[4])
    c.hline(18, 29, 25, whi[5])
    c.hline(18, 29, 27, gls[5])  # cyan pedestal base ring
    # Twin diagonal brushed-chrome struts rising to tabletop
    for dy in range(6):
        c.rect(18 + dy // 2, 20 + dy, 20 + dy // 2, 20 + dy, stl[5])
        c.px(18 + dy // 2, 20 + dy, whi[6])
        c.rect(27 - dy // 2, 20 + dy, 29 - dy // 2, 20 + dy, stl[3])
        c.px(27 - dy // 2, 20 + dy, stl[5])

    # Floating rounded-stadium frosted glass tabletop (x=8..39, y=7..20 -> 14px deep 3/4 plane!)
    c.rrect(8, 7, 39, 20, 4, gls[1])
    c.rrect(9, 8, 38, 19, 3, gls[4])
    # Subtle refracted central chrome mount visible beneath translucent glass
    c.rrect(19, 12, 28, 16, 1, gls[3])
    # Diagonal skylight specular glass sheen bands
    for sx in range(11, 35):
        for sy in range(8, 19):
            if (sx + sy * 2) in (29, 30, 44, 45):
                c.px(sx, sy, gls[5])
            elif (sx + sy * 2) == 31:
                c.px(sx, sy, cwh[5])
    # Crisp 2px beveled crystal perimeter & front glass edge highlight
    c.hline(12, 35, 7, gls[6])
    c.hline(11, 36, 19, whi[6])
    c.hline(11, 36, 20, gls[5])

    # 4 Silver & Porcelain Place Settings (2 rear, 2 front)
    settings = [(14, 9), (29, 9), (14, 15), (29, 15)]
    for sx, sy in settings:
        # Crisp white porcelain charger plate + navy napkin
        c.rect(sx, sy, sx + 3, sy + 2, cwh[4])
        c.hline(sx, sx + 3, sy, whi[6])
        c.rect(sx + 1, sy + 1, sx + 2, sy + 1, nav[3])
        # Silver cutlery glints left & right of plate
        c.vline(sx - 2, sy, sy + 2, stl[6])
        c.vline(sx + 5, sy, sy + 2, stl[5])
        # Crystal wine glass
        gx = sx + 5 if sx < 24 else sx - 3
        c.px(gx, sy - 1, whi[6])
        c.px(gx, sy, gls[6])

    # Centerpiece ambient chrome-and-amber sculptural lamp (x=21..26, y=11..15)
    c.rrect(21, 11, 26, 15, 1, stl[3])
    c.rect(22, 12, 25, 14, cha[7])
    c.px(23, 12, whi[6])
    c.px(24, 13, cha[6])
    c.px(20, 13, gls[6])
    c.px(27, 13, gls[6])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-vip-lamp (1x3 = 16x48, Class A)
# Minimalist arching brushed-chrome floor lamp emitting soft warm-white glow.
# ---------------------------------------------------------------------------
def make_vip_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    cre = R["cream"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow under weighted circular marble-and-chrome base
    c.ellipse(7.2, 44.2, 5.2, 2.2, asp[0])

    # Weighted circular base disc (cx=5.8, cy=42.5, rx=4.8, ry=2.4)
    c.ellipse(5.8, 43.3, 4.8, 2.3, stl[1])  # front thickness contour
    c.ellipse(5.8, 42.3, 4.6, 2.1, cwh[4])  # 3/4 marble top plane
    c.ellipse(5.5, 42.0, 3.3, 1.4, whi[6])  # top-left highlight
    c.hline(3, 8, 44, stl[4])
    # Warm pool reflection dot on base from lamp head overhead
    c.px(7, 42, cha[7])
    c.px(8, 42, cre[6])

    # Base chrome stem collar (x=2..4, y=38..42)
    c.rect(2, 38, 4, 42, stl[2])
    c.vline(2, 38, 41, whi[6])
    c.vline(3, 38, 42, stl[5])

    # Slender vertical brushed-chrome stem on left (x=2..3, y=14..37)
    c.vline(2, 14, 37, stl[6])
    c.vline(3, 14, 37, stl[2])
    # Minimalist inline touch-dimmer pod (y=27..29)
    c.rect(2, 27, 4, 29, stl[3])
    c.px(2, 27, whi[6])
    c.px(3, 28, gls[6])  # tiny cyan standby LED

    # Graceful anti-jaggy overarching neck curving from (2,14) -> crest (9,3) -> tip (12,7)
    arch_outer = [
        (2, 13), (2, 12), (3, 11), (3, 10), (3, 9), (4, 8), (4, 7),
        (5, 6), (6, 5), (7, 4), (8, 3), (9, 3), (10, 3), (11, 4), (12, 5), (12, 6),
    ]
    arch_inner = [
        (3, 13), (3, 12), (4, 11), (4, 10), (4, 9), (5, 8), (5, 7),
        (6, 6), (7, 5), (8, 4), (9, 4), (10, 4), (11, 5), (11, 6),
    ]
    for ax, ay in arch_inner:
        c.px(ax, ay, stl[2])
    for idx, (ax, ay) in enumerate(arch_outer):
        c.px(ax, ay, whi[6] if idx < 11 else stl[5])

    # Floating brushed-chrome dome & glowing warm-white ring diffuser head (x=7..14, y=7..13)
    # Suspension gimbal stem
    c.px(11, 7, stl[5])
    c.px(12, 7, stl[2])
    # Brushed platinum dome upper shell (y=8..10)
    c.hline(9, 12, 8, whi[6])
    c.hline(8, 13, 9, stl[5])
    c.px(8, 9, whi[6])
    c.px(13, 9, stl[2])
    c.hline(7, 14, 10, stl[3])
    c.px(7, 10, stl[5])
    c.px(14, 10, stl[1])

    # Radiant warm-white LED diffuser underside (y=11..13)
    c.hline(8, 13, 11, whi[6])
    c.hline(8, 13, 12, cha[7])
    c.px(10, 12, whi[6])
    c.px(11, 12, whi[6])
    c.hline(9, 12, 13, aka[7])
    c.px(8, 13, cha[6])
    c.px(13, 13, cha[6])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-vip-art (3x2 = 48x32, Class A, hang=true)
# Frameless illuminated wall art panel depicting a swirling deep-space nebula.
# ---------------------------------------------------------------------------
def make_vip_art() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    brk = R["brick"]
    cha = R["cha"]
    aka = R["aka"]
    whi = R["white"]
    stl = R["steel"]

    # Clean wall-mounted drop shadow + subtle backlit cyan wall-wash glow (no floor base!)
    c.rrect(4, 4, 45, 28, 1, ink[0])
    c.hline(6, 43, 2, gls[2])   # subtle upper wall-wash halo
    c.hline(6, 43, 29, ink[1])  # crisp wall shadow under bottom frame
    c.vline(45, 5, 27, ink[1])

    # Frameless glass-and-titanium panel outer bevel (x=3..44, y=3..27)
    c.rrect(3, 3, 44, 27, 1, stl[2])
    c.hline(4, 43, 3, stl[6])   # 3/4 thin top glass/titanium edge catching ceiling light
    c.hline(4, 43, 4, gls[5])   # luminous inner cyan light guide
    c.vline(3, 4, 26, stl[5])
    c.vline(44, 4, 26, gls[3])
    c.hline(4, 43, 27, stl[3])

    # Deep-space canvas (x=5..42, y=5..26)
    for y in range(5, 27):
        for x in range(5, 43):
            # Normalized coords centered at protostar core (24.5, 15.5)
            nx = (x - 24.5) / 17.5
            ny = (y - 15.5) / 10.5
            r = math.sqrt(nx * nx + ny * ny)
            ang = math.atan2(ny, nx)
            # Swirling spiral arms + diagonal nebula ridge
            arm1 = math.cos(ang * 2.0 - r * 4.2 + 0.5)
            arm2 = math.sin(ang * 1.0 - r * 3.0 - nx * 1.4)
            ridge = math.exp(-((ny + 0.55 * nx - 0.15 * math.sin(nx * 3.1)) ** 2) / 0.16)
            core = math.exp(-(r * r) / 0.11)
            dither = 0.07 if (x + y) % 2 == 0 else -0.07

            if core + dither * 0.5 > 0.72:
                col = whi[6]
            elif core + dither > 0.42:
                col = cha[7] if (x + y) % 2 == 0 else aka[7]
            elif ridge * 0.75 + arm1 * 0.25 + dither > 0.58 and r < 1.05:
                # Ionized turquoise-cyan inner nebula cloud
                if arm2 > 0.2:
                    col = gls[6] if r < 0.55 else tea[4]
                else:
                    col = pnk[4] if (x + y) % 2 == 0 else pnk[3]
            elif ridge * 0.65 + arm2 * 0.35 + dither > 0.34:
                # Swirling sapphire & rose-magenta cosmic dust filaments
                if arm1 > 0.0:
                    col = blu[4] if r < 0.7 else blu[2]
                else:
                    col = brk[4] if r < 0.65 else pnk[1]
            elif r < 0.92 and (arm1 * 0.4 + ridge * 0.5 + dither > 0.08):
                col = nav[2] if arm2 > -0.1 else gls[1]
            else:
                col = nav[0] if (x * 3 + y * 5) % 4 != 0 else ink[0]
            c.px(x, y, col)

    # Crisp twinkling stars & 4-point diffraction star flares
    for sx, sy, scol in (
        (9, 8, whi[6]), (13, 21, gls[6]), (18, 8, blu[5]), (31, 7, whi[6]),
        (38, 10, pnk[5]), (39, 22, whi[6]), (29, 23, gls[6]), (8, 17, blu[4]),
    ):
        c.px(sx, sy, scol)

    # Hero 4-point cross stars
    for cx_s, cy_s, arm_c in ((14, 11, gls[6]), (35, 18, pnk[4])):
        c.px(cx_s, cy_s, whi[6])
        c.px(cx_s - 1, cy_s, arm_c)
        c.px(cx_s + 1, cy_s, arm_c)
        c.px(cx_s, cy_s - 1, arm_c)
        c.px(cx_s, cy_s + 1, arm_c)

    # Subtle diagonal frameless glass reflection glint near top-left
    for d in range(6):
        c.px(8 + d, 6 + d // 2, gls[5])

    # 4 minimalist brushed-chrome corner standoff pins + bottom gallery plaque pill
    for px_s, py_s in ((6, 6), (41, 6), (6, 25), (41, 25)):
        c.px(px_s, py_s, whi[5])
    c.hline(21, 26, 27, stl[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-vip-rug-dc (4x2 = 64x32, Class C, decal=true)
# Walkable plush cream-and-slate modern geometric lounge carpet.
# ---------------------------------------------------------------------------
def make_vip_rug_dc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cre = R["cream"]
    kin = R["kinari"]
    til = R["tile"]
    pav = R["pavement"]
    ced = R["cedar"]
    sto = R["stone"]
    gls = R["glass"]

    # Flat walkable deck carpet footprint (x=2..61, y=2..29, r=3) — ZERO tall wall elevation!
    # Subtle 1px tactile woven hem along bottom edge (y=29)
    c.rrect(2, 2, 61, 29, 3, cre[2])
    c.rrect(2, 2, 61, 28, 3, cre[3])

    # Delicate woven short fringe tassels on left (x=1) and right (x=62) ends
    for fy in range(5, 27, 2):
        c.px(1, fy, kin[4])
        c.px(1, fy + 1, cre[3] if fy % 4 == 1 else None)
        c.px(62, fy, kin[3])
        c.px(62, fy + 1, cre[2] if fy % 4 == 1 else None)

    # Main plush cream/kinari bouclé lounge field (x=3..60, y=3..27)
    c.rrect(3, 3, 60, 27, 2, cre[5])
    for y in range(4, 27):
        for x in range(4, 60):
            # Soft low-contrast bouclé weave micro-texture
            h = (x * 7 + y * 13) % 11
            if h == 0:
                c.px(x, y, kin[4])
            elif h == 3:
                c.px(x, y, cre[4])

    # Inset modern slate-mist border frame (x=5..58, y=5..25)
    c.frame(5, 5, 58, 25, til[5])

    # Bauhaus / Orbital VIP geometric color-block pattern (soft walkable mid-tones)
    # 1) Left dove-slate geometric lounge block (x=8..23, y=7..19)
    c.rrect(8, 7, 23, 19, 1, pav[5])
    for y in range(7, 20):
        for x in range(8, 24):
            if (x + y) % 5 == 0:
                c.px(x, y, pav[4])

    # 2) Right soft stone-blue stepped geometric block (x=40..55, y=11..23)
    c.rrect(40, 11, 55, 23, 1, sto[5])
    for y in range(11, 24):
        for x in range(40, 56):
            if (x * 3 + y) % 6 == 0:
                c.px(x, y, til[5])

    # 3) Overlapping warm taupe-champagne elliptic disc (cx=27, cy=17, rx=9.5, ry=5.5)
    for y in range(11, 24):
        for x in range(17, 38):
            dx = (x - 27.0) / 9.5
            dy = (y - 17.0) / 5.5
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, ced[6] if (x + y) % 4 != 0 else ced[5])

    # 4) Sweeping concentric orbital ring arcs across carpet field (cx=35, cy=14)
    for y in range(6, 25):
        for x in range(6, 58):
            dx = (x - 35.0) / 1.55
            dy = y - 14.0
            dist = math.sqrt(dx * dx + dy * dy)
            if 9.2 <= dist <= 10.1:
                c.px(x, y, til[4])
            elif 6.1 <= dist <= 6.9:
                c.px(x, y, cre[6])

    # 5) Crisp horizontal modern accent bar tying left & right zones (y=15, x=11..52)
    c.hline(11, 52, 15, til[4])
    c.hline(20, 44, 16, gls[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-vip-bed", 3, 3, "Class A", make_vip_bed),
    ("sf-w03-vip-sofa", 4, 2, "Class A", make_vip_sofa),
    ("sf-w03-vip-desk", 3, 2, "Class A", make_vip_desk),
    ("sf-w03-vip-shelf", 3, 3, "Class A", make_vip_shelf),
    ("sf-w03-vip-bar", 2, 2, "Class A", make_vip_bar),
    ("sf-w03-vip-bath", 3, 2, "Class A", make_vip_bath),
    ("sf-w03-vip-table", 3, 2, "Class A", make_vip_table),
    ("sf-w03-vip-lamp", 1, 3, "Class A", make_vip_lamp),
    ("sf-w03-vip-art", 3, 2, "Class A (hang)", make_vip_art),
    ("sf-w03-vip-rug-dc", 4, 2, "Class C (decal)", make_vip_rug_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Industry - Batch sf03_b04 Starship Bridge & VIP Luxury Suite (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
