#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b08.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b08
Title: 지하철 게이트 출현 현장 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting;
             formClass D decals lie flat and walkable on ground).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min, y_max = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def auto_outline(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# 1. hg-w02-sub-rft (4x4 = 64x64, A): Swirling vertical glowing cyan-blue dimensional hunter gate portal
def make_sub_rft() -> Canvas:
    c = Canvas(4, 4)
    ink = R["ink"][0]

    # Ground mana pool & cracked subway floor ring in 3/4 perspective (y=49..60)
    c.ellipse(32, 55, 24, 5, R["navy"][1])
    c.ellipse(32, 55, 19, 3.8, R["blue"][2])
    c.ellipse(32, 55, 13, 2.5, R["glass"][5])
    c.hline(24, 40, 55, R["white"][6])

    # Swirling Vertical Elliptical Dimensional Gate Rift (center=(32, 30), rx=19, ry=24)
    cx, cy = 32.0, 29.5
    for y in range(4, 55):
        for x in range(10, 55):
            dx = (x - cx) / 18.5
            dy = (y - cy) / 23.5
            r = np.sqrt(dx * dx + dy * dy)
            ang = np.arctan2(dy, dx)
            # Jagged spatial-tear perturbation along outer boundary
            jag = 0.08 * np.sin(ang * 7.0) + 0.05 * np.cos(ang * 11.0)
            if r <= 1.0 + jag:
                # Spiral phase for swirling vortex arms!
                swirl = np.sin(ang * 3.0 + r * 11.0)
                if r < 0.24:
                    # Deep dimensional abyss core with faint inner star-rift
                    col = R["navy"][0] if r > 0.09 else R["blue"][2]
                elif r < 0.45:
                    col = R["blue"][3] if swirl > 0.2 else R["navy"][2]
                elif r < 0.68:
                    col = R["glass"][5] if swirl > 0.1 else R["blue"][4]
                elif r < 0.86:
                    if swirl > 0.45:
                        col = R["white"][6]
                    elif swirl > -0.1:
                        col = R["glass"][6]
                    else:
                        col = R["blue"][4]
                else:
                    col = R["blue"][3] if swirl < 0 else R["glass"][5]
                c.px(x, y, col)

    # Jagged dimensional lightning tendrils & floating mana crystal/tile sparks around gate!
    tendrils = [
        [(15, 22), (9, 19), (7, 16)],
        [(49, 20), (55, 17), (57, 14)],
        [(16, 38), (10, 41), (8, 44)],
        [(48, 39), (54, 42), (56, 45)],
        [(32, 6), (31, 3)],
    ]
    for path in tendrils:
        for i in range(len(path) - 1):
            c.line(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1], R["glass"][6])
        c.px(path[0][0], path[0][1], R["white"][6])

    # Floating shattered platform rubble pebbles levitating near bottom left & right
    for rx, ry in [(11, 49), (15, 45), (49, 46), (53, 50), (12, 29), (52, 28)]:
        c.rect(rx, ry, rx + 1, ry + 1, R["concrete"][4])
        c.px(rx, ry - 1, R["glass"][5])

    c.auto_outline(ink)
    return c


# 2. hg-w02-sub-psd (4x3 = 64x48, A): Modern subway glass platform screen door cracked by mana shockwave
def make_sub_psd() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(4, 41, 59, 44, R["asphalt"][0])

    # Platform safety sill & yellow tactile edge under screen door
    c.poly([(4, 41), (7, 38), (58, 38), (59, 41)], R["steel"][4])
    c.hline(4, 59, 42, R["orange"][5])
    c.hline(4, 59, 43, R["orange"][3])

    # 3/4 Top Brushed-Aluminum & Seoul-Blue PSD Header Beam (y=6..14, x=5..58)
    c.poly([(5, 10), (8, 6), (58, 6), (57, 10)], R["steel"][5])
    c.hline(8, 58, 6, R["white"][6])
    # Front header fascia with Seoul Metro blue station strip & LED door indicator
    c.rect(5, 10, 57, 15, R["white"][5])
    c.rect(5, 13, 57, 15, R["blue"][3])
    # Station badge & red jammed-door warning strobe in center
    c.rect(25, 11, 37, 14, R["navy"][2])
    c.hline(27, 35, 12, R["white"][6])
    c.rect(30, 10, 32, 11, R["red"][4])

    # 4 Glass Bays: Left Fixed (6..17), Left Sliding Door (18..29), Gap (30..32), Right Sliding (33..44), Right Fixed (45..56)
    # Jammed dark tunnel gap in center with glowing cyan mana mist leaking from tracks!
    c.rect(30, 16, 32, 40, R["navy"][0])
    for gy in range(20, 38, 4):
        c.px(31, gy, R["glass"][5])

    bays = [(6, 17, False), (18, 29, True), (33, 44, True), (45, 56, False)]
    for x0, x1, is_door in bays:
        c.frame(x0, 16, x1, 40, R["steel"][4])
        c.rect(x0 + 1, 17, x1 - 1, 39, R["glass"][2])
        # Safety stripe band across mid-glass
        c.hline(x0 + 1, x1 - 1, 28, R["blue"][4] if is_door else R["orange"][4])
        c.hline(x0 + 1, x1 - 1, 29, R["white"][5])
        # Specular glass sheen
        c.line(x0 + 2, 19, x0 + 5, 25, R["glass"][4])

    # Radial Mana-Shockwave Cracks glowing bright cyan on the two central sliding glass doors!
    c.line(28, 26, 21, 19, R["glass"][6])
    c.line(28, 26, 20, 33, R["glass"][5])
    c.line(24, 23, 25, 36, R["glass"][5])
    c.px(28, 26, R["white"][6])

    c.line(34, 27, 42, 20, R["glass"][6])
    c.line(34, 27, 41, 35, R["glass"][5])
    c.line(38, 24, 37, 37, R["glass"][5])
    c.px(34, 27, R["white"][6])

    c.auto_outline(ink)
    return c


# 3. hg-w02-sub-bnc (3x2 = 48x32, B): Sleek brushed-steel Seoul metro waiting bench
def make_sub_bnc() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(6, 24, 42, 27, R["asphalt"][0])

    # Twin pedestal legs & horizontal support beam under bench
    for lx in (12, 35):
        c.rect(lx, 20, lx + 1, 25, R["steel"][3])
        c.hline(lx - 2, lx + 3, 25, R["steel"][5])
    c.rect(8, 19, 40, 21, R["kuro"][2])

    # 4 Contoured Perforated Brushed-Stainless-Steel Metro Seats (x=7..40)
    seat_xs = (7, 16, 25, 33)
    for sx in seat_xs:
        # 3/4 Backrest top rim + curved backrest face (y=8..15)
        c.hline(sx + 1, sx + 6, 8, R["white"][6])
        c.rect(sx, 9, sx + 7, 15, R["steel"][4])
        c.vline(sx, 9, 15, R["steel"][6])
        # Perforated mesh stipple on steel backrest
        for py_y in (11, 13):
            for px_x in (sx + 2, sx + 4, sx + 6):
                c.px(px_x, py_y, R["steel"][2])

        # 3/4 Seat pan top plane (y=15..18) + curved front lip (y=19)
        c.poly([(sx - 1, 18), (sx, 15), (sx + 7, 15), (sx + 6, 18)], R["steel"][5])
        c.hline(sx - 1, sx + 6, 18, R["white"][6])
        c.hline(sx - 1, sx + 6, 19, R["steel"][3])

    # Curved steel armrest dividers between seats & at ends
    for ax in (6, 15, 24, 32, 40):
        c.vline(ax, 13, 18, R["steel"][2])
        c.px(ax, 13, R["steel"][6])

    c.auto_outline(ink)
    return c


# 4. hg-w02-sub-trn (4x2 = 64x32, B): Modern transit ticket gates glowing faint blue with frost cracks
def make_sub_trn() -> Canvas:
    c = Canvas(4, 2)
    ink = R["ink"][0]

    # 3 Sleek Brushed-Steel Turnstile Pedestals creating 2 Walk-Through Fare Lanes!
    ped_xs = (8, 28, 48)
    # Translucent cyan/red barrier flap paddles between pedestals (lanes at x=16..27 & 36..47)
    # Lane 1: jammed half-open cyan mana-frosted paddles
    c.poly([(16, 16), (20, 14), (20, 22), (16, 24)], R["glass"][5])
    c.poly([(24, 14), (27, 16), (27, 24), (24, 22)], R["glass"][4])
    # Lane 2: closed red emergency-locked paddles
    c.poly([(36, 15), (41, 15), (41, 23), (36, 23)], R["red"][3])
    c.poly([(42, 15), (47, 15), (47, 23), (42, 23)], R["red"][4])
    c.hline(37, 46, 18, R["white"][6])

    for idx, px_x in enumerate(ped_xs):
        c.rect(px_x - 1, 25, px_x + 8, 28, R["asphalt"][0])
        # 3/4 Curved Stainless-Steel Top Deck (y=7..15, depth sloping back-right)
        c.poly([(px_x, 15), (px_x + 3, 7), (px_x + 9, 7), (px_x + 7, 15)], R["steel"][5])
        c.hline(px_x + 3, px_x + 9, 7, R["white"][6])
        # Glowing blue T-money contactless tap reader pad near front of top deck!
        c.rect(px_x + 2, 11, px_x + 5, 13, R["blue"][3])
        c.hline(px_x + 2, px_x + 5, 12, R["glass"][6])

        # Rounded Front Nose Elevation (y=15..26) with dark LED arrow display
        c.rect(px_x, 15, px_x + 7, 26, R["steel"][4])
        c.vline(px_x, 15, 26, R["steel"][6])
        # Right 3/4 side wall
        c.poly([(px_x + 7, 15), (px_x + 9, 7), (px_x + 9, 19), (px_x + 7, 26)], R["steel"][2])

        # Front status display panel (glowing cyan arrow or red X)
        c.rect(px_x + 2, 17, px_x + 5, 22, R["kuro"][1])
        if idx < 2:
            c.vline(px_x + 3, 18, 21, R["glass"][6])
            c.px(px_x + 4, 19, R["white"][6])
        else:
            c.px(px_x + 2, 18, R["red"][4])
            c.px(px_x + 5, 18, R["red"][4])
            c.rect(px_x + 3, 19, px_x + 4, 20, R["red"][5])

        # Glowing cyan mana-frost veins creeping up pedestal base!
        c.line(px_x + 1, 26, px_x + 3, 23, R["glass"][5])
        c.px(px_x + 6, 25, R["glass"][6])

    c.auto_outline(ink)
    return c


# 5. hg-w02-sub-lcd (3x2 = 48x32, B): Suspended dark-frame metro LED arrival monitor showing alert text
def make_sub_lcd() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]

    # Twin ceiling mounting flanges & brushed-steel suspension rods (y=2..10)
    for rx in (13, 34):
        c.rect(rx - 2, 2, rx + 2, 3, R["steel"][4])
        c.hline(rx - 2, rx + 2, 2, R["steel"][6])
        c.rect(rx, 4, rx + 1, 10, R["steel"][4])
        c.vline(rx, 4, 10, R["steel"][6])

    # 3/4 Top Bezel Plane of Wide Metro Dual-Monitor Housing (y=9..12, x=5..42)
    c.poly([(5, 12), (8, 9), (43, 9), (41, 12)], R["kuro"][4])
    c.hline(8, 43, 9, R["steel"][5])

    # Front Dark-Frame Monitor Housing (x=5..41, y=12..26) + Right 3/4 Side Depth
    c.rect(5, 12, 41, 26, R["kuro"][2])
    c.poly([(41, 12), (43, 9), (43, 23), (41, 26)], R["kuro"][1])
    # Seoul Metro blue header trim bar across monitor top
    c.hline(6, 40, 13, R["blue"][4])

    # Left LCD Screen (x=7..22, y=15..24): Red/Amber GATE EMERGENCY ALERT!
    c.rect(7, 15, 22, 24, R["kuro"][0])
    # Warning triangle icon on left
    c.poly([(9, 22), (11, 17), (13, 22)], R["red"][4])
    c.px(11, 19, R["white"][6])
    # Flashing amber & red Korean alert text rows
    c.hline(15, 21, 17, R["red"][4])
    c.hline(15, 20, 20, R["orange"][5])
    c.hline(15, 19, 22, R["white"][5])

    # Right LCD Screen (x=25..39, y=15..24): Flickering Cyan Line-Map & Glitch Scanline
    c.rect(25, 15, 39, 24, R["navy"][0])
    c.hline(27, 37, 18, R["glass"][5])
    for sx in (28, 32, 36):
        c.rect(sx, 17, sx + 1, 19, R["white"][6])
    c.px(32, 18, R["red"][4])  # blinking gate station node!
    c.hline(26, 35, 22, R["glass"][4])

    c.auto_outline(ink)
    return c


# 6. hg-w02-sub-fir (2x3 = 32x48, A): Red wall-mounted emergency subway fire-hose and gas-mask cabinet
def make_sub_fir() -> Canvas:
    c = Canvas(2, 3)
    ink = R["ink"][0]
    c.rect(6, 42, 26, 44, R["asphalt"][0])

    # Red emergency strobe beacon atop cabinet
    c.rect(14, 4, 17, 6, R["red"][4])
    c.px(15, 4, R["white"][6])

    # 3/4 Stainless-Steel Outer Cabinet Top & Body (x=7..24, y=7..42)
    c.poly([(7, 10), (10, 7), (25, 7), (23, 10)], R["steel"][5])
    c.hline(10, 25, 7, R["white"][6])
    c.rect(7, 10, 23, 42, R["steel"][4])
    c.vline(7, 10, 42, R["steel"][6])
    # Right 3/4 depth side
    c.poly([(23, 10), (25, 7), (25, 39), (23, 42)], R["steel"][2])

    # Upper Glass-Windowed Gas-Mask Compartment (x=9..21, y=12..23)
    c.rect(9, 12, 21, 23, R["glass"][1])
    c.frame(9, 12, 21, 23, R["red"][3])
    # 3 Neat Green/Silver Emergency Gas-Mask Canister Boxes visible behind glass!
    for gx in (11, 15, 19):
        c.rect(gx - 1, 16, gx, 21, R["green"][4])
        c.px(gx - 1, 15, R["steel"][6])
    c.line(10, 14, 13, 17, R["glass"][5])  # glass reflection

    # Lower Bright Crimson Fire-Hose Cabinet Door (x=9..21, y=25..40)
    c.rect(9, 25, 21, 40, R["red"][3])
    c.hline(9, 21, 25, R["red"][4])
    c.vline(9, 25, 40, R["red"][4])
    # White fire-hose reel icon & text strip + chrome latch handle
    c.ellipse(15, 33, 3, 3, R["white"][6])
    c.ellipse(15, 33, 1.5, 1.5, R["red"][3])
    c.hline(11, 19, 28, R["white"][5])
    c.rect(20, 32, 20, 35, R["steel"][6])

    c.auto_outline(ink)
    return c


# 7. hg-w02-sub-esc (4x3 = 64x48, A): Metro escalator entrance blocked by yellow Hunter Control tape
def make_sub_esc() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(6, 40, 58, 44, R["asphalt"][0])

    # Brushed-Steel Comb-Plate Landing Floor in foreground (y=34..42, x=11..53)
    c.poly([(11, 41), (14, 34), (50, 34), (53, 41)], R["steel"][4])
    c.hline(12, 52, 40, R["orange"][4])  # yellow safety comb line
    c.hline(11, 53, 42, R["steel"][2])

    # Escalator Descending Step Trough in center (x=18..46, y=10..34)
    c.poly([(17, 34), (21, 10), (43, 10), (47, 34)], R["kuro"][1])
    # Ribbed metallic steps with yellow safety step-demarcation lines!
    for sy in range(13, 34, 4):
        t = (sy - 10) / 24.0
        lx = int(round(21 - 4 * t))
        rx = int(round(43 + 4 * t))
        c.hline(lx + 1, rx - 1, sy, R["orange"][4])
        c.rect(lx + 1, sy + 1, rx - 1, sy + 2, R["steel"][2])

    # Twin Brushed-Steel & Glass Balustrades with Black Moving Handrails (left & right!)
    # Left balustrade (x=9..18)
    c.poly([(9, 38), (16, 8), (20, 8), (16, 38)], R["glass"][3])
    c.poly([(9, 38), (9, 42), (16, 42), (20, 14), (20, 8), (16, 8)], R["steel"][4])
    # Curved black rubber handrail loop on left
    c.line(8, 35, 16, 7, R["kuro"][2])
    c.line(9, 35, 17, 7, R["kuro"][4])
    c.rect(8, 34, 11, 38, R["kuro"][1])

    # Right balustrade (x=46..55)
    c.poly([(48, 38), (44, 8), (48, 8), (55, 38)], R["glass"][3])
    c.poly([(48, 38), (48, 42), (55, 42), (55, 38), (48, 8), (44, 8)], R["steel"][3])
    # Curved black rubber handrail loop on right
    c.line(55, 35, 47, 7, R["kuro"][2])
    c.line(54, 35, 46, 7, R["kuro"][4])
    c.rect(53, 34, 56, 38, R["kuro"][1])

    # Crisscrossing Yellow-and-Black HUNTER CONTROL Barricade Tape across escalator entrance!
    for x in range(10, 55):
        col1 = R["orange"][5] if (x // 3) % 2 == 0 else R["kuro"][1]
        y1 = 27 + ((x - 10) * 6) // 45
        c.px(x, y1, col1)
        c.px(x, y1 + 1, col1)

        col2 = R["orange"][5] if ((x + 2) // 3) % 2 == 0 else R["kuro"][1]
        y2 = 34 - ((x - 10) * 7) // 45
        c.px(x, y2, col2)
        c.px(x, y2 + 1, col2)

    # Small orange warning cone standing at left landing corner
    c.poly([(6, 42), (8, 35), (9, 35), (11, 42)], R["orange"][4])
    c.hline(7, 10, 38, R["white"][6])

    c.auto_outline(ink)
    return c


# 8. hg-w02-sub-lug (2x2 = 32x32, C): Toppled rolling suitcase and commuter briefcase left in panic
def make_sub_lug() -> Canvas:
    c = Canvas(2, 2)
    ink = R["ink"][0]
    c.ellipse(16, 24, 12, 5, R["asphalt"][0])

    # Spilled white commuter document sheet on ground (bottom-left)
    c.poly([(4, 24), (9, 22), (11, 25), (6, 27)], R["white"][6])
    c.px(7, 24, R["steel"][3])

    # Toppled Hardshell Navy Carry-On Rolling Suitcase (x=5..22, y=12..23)
    # Extended chrome telescoping pull-handle sticking left
    c.hline(3, 7, 16, R["steel"][5])
    c.hline(3, 7, 19, R["steel"][4])
    c.vline(3, 16, 19, R["kuro"][2])
    # 3/4 Hardshell Top Face with molded ribs
    c.poly([(7, 17), (10, 12), (22, 12), (20, 17)], R["navy"][4])
    c.hline(10, 22, 12, R["navy"][5])
    for rx in (12, 15, 18):
        c.line(rx, 13, rx - 1, 16, R["navy"][2])
    # Front/Side Clamshell Zipper Thickness + 4 tiny spinner wheels on right!
    c.rect(7, 17, 20, 22, R["navy"][2])
    c.hline(7, 20, 19, R["steel"][5])  # silver zipper track
    c.px(21, 14, R["kuro"][2])
    c.px(21, 21, R["kuro"][2])

    # Tilted Dark Leather Commuter Briefcase leaning in foreground-right (x=17..28, y=13..25)
    c.poly([(18, 17), (20, 15), (28, 15), (27, 17)], R["wood"][4])
    c.rect(18, 17, 27, 25, R["wood"][2])
    c.vline(18, 17, 25, R["wood"][4])
    # Top leather handle & twin silver latches
    c.frame(21, 13, 24, 15, R["wood"][3])
    c.px(20, 19, R["steel"][6])
    c.px(25, 19, R["steel"][6])

    c.auto_outline(ink)
    return c


# 9. hg-w02-sub-tik (2x3 = 32x48, A): Sleek blue-and-silver subway fare kiosk with lit touchscreen
def make_sub_tik() -> Canvas:
    c = Canvas(2, 3)
    ink = R["ink"][0]
    c.rect(6, 42, 26, 44, R["asphalt"][0])

    # Brushed-Steel Base Plinth
    c.rect(7, 40, 24, 42, R["kuro"][2])

    # 3/4 Sleek Seoul-Blue & Silver Fare Kiosk Body (x=8..24, y=6..40)
    # Hooded Top Canopy Cap
    c.poly([(8, 10), (11, 6), (25, 6), (23, 10)], R["blue"][4])
    c.hline(11, 25, 6, R["blue"][5])
    # Front Silver Frame & Seoul-Blue Header
    c.rect(8, 10, 22, 40, R["steel"][4])
    c.vline(8, 10, 40, R["steel"][6])
    c.rect(9, 10, 21, 13, R["blue"][3])
    c.hline(11, 19, 11, R["white"][6])
    # Right 3/4 Side Depth Wall
    c.poly([(22, 10), (25, 6), (25, 37), (22, 40)], R["steel"][2])

    # Lit Cyan-White Touchscreen UI (x=10..20, y=15..23)
    c.rect(10, 15, 20, 23, R["kuro"][1])
    c.rect(11, 16, 19, 22, R["glass"][5])
    c.rect(12, 17, 15, 19, R["white"][6])
    c.rect(16, 17, 18, 19, R["orange"][5])
    c.hline(12, 18, 21, R["blue"][3])

    # Illuminated T-money Transit Card Cradle Slot & Bill/Coin Slots (y=25..32)
    c.rect(10, 25, 20, 31, R["kuro"][2])
    # Glowing cyan T-money card cradle on left
    c.rect(11, 27, 15, 29, R["glass"][6])
    c.px(12, 28, R["white"][6])
    # Bill insertion slot & amber LED on right
    c.hline(17, 19, 27, R["steel"][5])
    c.px(18, 26, R["orange"][5])
    # Lower receipt/coin return pocket
    c.rect(12, 34, 18, 37, R["kuro"][1])
    c.hline(12, 18, 34, R["steel"][5])

    c.auto_outline(ink)
    return c


# 10. hg-w02-sub-til (3x2 = 48x32, D, decal=True): Flat subway tile floor with yellow tactile safety strip decal
def make_sub_til() -> Canvas:
    c = Canvas(3, 2)
    # Walkable flat granite subway platform floor + yellow Braille tactile strip — NO vertical wall, NO shadow!
    c.rect(3, 4, 44, 27, R["concrete"][4])
    # Clean square subway granite tile grout grid
    for gx in range(3, 45, 8):
        c.vline(gx, 4, 27, R["concrete"][2])
    for gy in (4, 12, 20, 27):
        c.hline(3, 44, gy, R["concrete"][2])
    # Subtle stone speckle
    for y in range(5, 27):
        for x in range(4, 44):
            if (x * 9 + y * 5) % 19 == 0:
                c.px(x, y, R["concrete"][5])

    # Raised Yellow Tactile Safety Blister Strip running horizontally across middle (y=13..19)
    c.rect(3, 13, 44, 19, R["orange"][4])
    c.hline(3, 44, 13, R["orange"][5])
    c.hline(3, 44, 19, R["orange"][3])
    # Block seams & tactile blister dots
    for bx in range(3, 45, 7):
        c.vline(bx, 13, 19, R["orange"][2])
    for dy in (15, 17):
        for dx in range(5, 44, 2):
            if (dx - 3) % 7 != 0:
                c.px(dx, dy, R["orange"][5])

    # Diagonal shockwave hairline crack with faint cyan mana glint across tile & tactile strip!
    c.line(17, 6, 26, 25, R["concrete"][1])
    c.line(26, 15, 31, 18, R["concrete"][1])
    for mx, my in [(20, 12), (22, 16), (24, 20)]:
        c.px(mx, my, R["glass"][5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-sub-rft", 4, 4, "formClass A", make_sub_rft),
    ("hg-w02-sub-psd", 4, 3, "formClass A", make_sub_psd),
    ("hg-w02-sub-bnc", 3, 2, "formClass B", make_sub_bnc),
    ("hg-w02-sub-trn", 4, 2, "formClass B", make_sub_trn),
    ("hg-w02-sub-lcd", 3, 2, "formClass B", make_sub_lcd),
    ("hg-w02-sub-fir", 2, 3, "formClass A", make_sub_fir),
    ("hg-w02-sub-esc", 4, 3, "formClass A", make_sub_esc),
    ("hg-w02-sub-lug", 2, 2, "formClass C", make_sub_lug),
    ("hg-w02-sub-tik", 2, 3, "formClass A", make_sub_tik),
    ("hg-w02-sub-til", 3, 2, "formClass D (decal)", make_sub_til),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b08 Seoul Subway Blue Gate Outbreak (4x QA + 1x | hunter-gate.json)",
        fill=(230, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 34, 46, 255),
            outline=(58, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 84, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 84, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 108, 134, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(36, 46, 60, 255),
            outline=(88, 108, 134, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 243, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
