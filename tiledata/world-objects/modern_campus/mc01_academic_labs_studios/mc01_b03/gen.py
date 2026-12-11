#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b03.

Slug: mc01_academic_labs_studios / Batch: mc01_b03
Title: 컴퓨터·로봇공학실 워크스테이션·3D프린터·서버랙 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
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
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mc-w01-cmp-dsk (3x2 = 48x32, Class B)
# Modern computer-lab desk with dual dark-bezel monitors showing code,
# mechanical keyboard, and tower PC.
# ---------------------------------------------------------------------------
def make_cmp_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    ib = R["ibushi"]
    nv = R["navy"]
    gn = R["green"]
    tl = R["teal"]
    og = R["orange"]
    pk = R["pink"]
    gl = R["glass"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear steel legs & cable management tray (y=18..26)
    c.rect(7, 21, 8, 25, ku[1])
    c.rect(10, 18, 32, 21, ku[2])
    c.hline(10, 32, 18, ku[1])

    # Front left steel A-frame leg (x=4..6, y=17..28)
    c.rect(4, 17, 6, 28, ku[2])
    c.vline(4, 17, 28, ku[4])
    c.hline(3, 7, 28, st[3])

    # Right Under-Desk Mid-Tower PC Workstation Case (x=34..42, y=17..28)
    c.rect(34, 17, 42, 28, ku[2])
    c.vline(34, 17, 28, ku[4])
    c.rect(35, 18, 41, 27, ku[1])  # front mesh intake fascia
    c.hline(36, 40, 19, st[4])     # front USB/power header

    # 3/4 Light-Gray Laminate Computer Desk Top (x=3..44, y=10..16)
    c.rect(3, 10, 44, 15, cw[4])
    c.hline(3, 44, 10, cw[5])
    c.vline(3, 10, 15, cw[5])
    c.hline(3, 44, 15, ib[4])
    c.hline(3, 44, 16, ku[2])  # dark PVC impact edge banding

    # Extended charcoal deskmat + compact mechanical keyboard & mouse (x=8..31, y=12..14)
    c.rect(8, 11, 31, 14, ku[2])
    c.rect(10, 12, 23, 13, ku[1])  # mechanical keyboard frame
    for kx in range(11, 22, 2):
        c.px(kx, 12, cw[4])
        c.px(kx + 1, 13, st[4])
    c.px(11, 12, og[4])  # custom orange ESC keycap!
    # Ergonomic mouse on right of mat
    c.rect(27, 12, 28, 13, ku[1])

    # Dual Monitor V-Mount Arm & Two Widescreen Dark-Bezel Monitors (y=2..11)
    c.rect(19, 8, 20, 11, ku[3])  # center clamp post
    # Left Monitor (x=5..18, y=3..9)
    c.rect(5, 3, 18, 9, ku[1])
    c.hline(5, 18, 3, ku[4])
    c.rect(6, 4, 17, 8, nv[0])
    # Right Monitor (x=20..33, y=3..9)
    c.rect(20, 3, 33, 9, ku[1])
    c.hline(20, 33, 3, ku[3])
    c.rect(21, 4, 32, 8, nv[0])

    # Small desktop tower top peeking on far right of desk or mug/headphones (x=36..41, y=7..12)
    c.rect(36, 8, 41, 12, ku[2])  # USB audio DAC / mini hub
    c.hline(36, 41, 8, ku[4])

    c.outline_silhouette(ku[0], 2, 2, 45, 29)
    c.shadow_under(4, 44, 29, 30, sh)

    # Glowing IDE syntax-highlighted code lines & PC RGB fan ring drawn AFTER outline
    # Left monitor code
    c.hline(7, 11, 5, pk[4])
    c.hline(8, 15, 6, tl[5])
    c.hline(8, 13, 7, gn[4])
    c.px(15, 7, wh[6])
    # Right monitor terminal / plots
    c.hline(22, 27, 5, og[4])
    c.hline(23, 30, 6, gn[5])
    c.hline(22, 28, 7, gl[6])
    # PC Tower front RGB fan & power LED + DAC indicator
    c.px(38, 23, tl[5])
    c.px(37, 24, gl[6])
    c.px(39, 24, tl[4])
    c.px(38, 25, tl[5])
    c.px(36, 18, gn[4])
    c.px(37, 10, gn[5])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-cmp-srv (2x3 = 32x48, Class B)
# Tall perforated dark-slate 19-inch server cabinet rack with glowing green
# and cyan status LEDs.
# ---------------------------------------------------------------------------
def make_cmp_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    ap = R["asphalt"]
    st = R["steel"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    sh = ap[0]

    # 3/4 Dark-Slate Rack Roof Panel with twin exhaust fan grilles (x=4..27, y=2..8)
    c.rect(4, 2, 27, 8, ku[3])
    c.hline(4, 27, 2, ku[5])
    c.vline(4, 2, 8, ku[4])
    c.ellipse(11.0, 5.0, 3.2, 1.6, ku[1])
    c.ellipse(20.0, 5.0, 3.2, 1.6, ku[1])
    # Overhead yellow fiber-optic cable bundle entering top brush grommet
    c.hline(14, 17, 3, yl[4])

    # Main 42U Server Cabinet Chassis (x=4..27, y=9..44)
    c.rect(4, 9, 27, 44, ku[2])
    c.vline(4, 9, 44, ku[4])   # lit left frame post
    c.vline(27, 9, 44, ku[1])  # shaded right post
    c.hline(4, 27, 9, ku[4])

    # Recessed 19-inch Rack Bay behind perforated front mesh door (x=6..25, y=11..41)
    c.rect(6, 11, 25, 41, ku[0])
    # Silver 19-inch EIA mounting rails at x=7 and x=24
    c.vline(7, 11, 41, st[3])
    c.vline(24, 11, 41, st[2])

    # Top 2U Network Switch & Patch Panel with colorful Cat6 cables (y=12..15)
    c.rect(8, 12, 23, 15, ku[2])
    for cx_p, ccol in ((9, bl[4]), (11, bl[3]), (13, yl[4]), (15, og[4]), (17, bl[4]), (19, tl[3])):
        c.vline(cx_p, 13, 15, ccol)

    # Stacked 2U Compute Blade Servers (y=17..33)
    for sy in (17, 21, 25, 29):
        c.rect(8, sy, 23, sy + 2, ku[2])
        c.hline(8, 23, sy, ap[3])
        # Hot-swap drive caddy bays
        for dx in range(9, 19, 3):
            c.rect(dx, sy + 1, dx + 1, sy + 2, ku[1])

    # Lower 4U Storage SAN & UPS Battery Unit at bottom of rack (y=34..40)
    c.rect(8, 34, 23, 40, ku[1])
    c.rect(9, 35, 22, 37, ap[2])
    c.hline(9, 22, 39, st[3])

    # Subtle diagonal smoked-glass / mesh door sheen & swing handle on right
    c.line(8, 24, 15, 17, ku[3])
    c.rect(25, 23, 26, 28, st[4])

    # Heavy leveling feet & casters (y=43..45)
    c.rect(5, 43, 8, 45, ku[1])
    c.rect(23, 43, 26, 45, ku[1])

    c.outline_silhouette(ku[0], 3, 1, 28, 46)
    c.shadow_under(5, 29, 45, 46, sh)

    # Blinking Green, Cyan & Amber Status LEDs drawn AFTER outline!
    c.px(21, 13, gn[5])
    c.px(22, 13, tl[5])
    for idx_s, sy in enumerate((17, 21, 25, 29)):
        c.px(20, sy + 1, gn[5])
        c.px(22, sy + 1, tl[5] if idx_s % 2 == 0 else gl[6])
        if idx_s == 2:
            c.px(19, sy + 1, yl[5])
    # UPS LCD & power status bar at bottom
    c.hline(11, 14, 36, tl[5])
    c.px(20, 36, gn[4])
    c.px(21, 36, rd[4])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-cmp-3dp (2x2 = 32x32, Class B)
# Enclosed desktop 3D printer on bench with orange filament spool and
# glowing print bed.
# ---------------------------------------------------------------------------
def make_cmp_3dp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    st = R["steel"]
    og = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Compact Steel Lab Bench Pedestal underneath printer (x=4..26, y=21..28)
    c.rect(4, 21, 26, 28, ib[4])
    c.hline(4, 26, 21, cw[4])
    c.rect(6, 23, 24, 26, ib[3])
    c.hline(13, 17, 24, st[2])  # filament drawer pull
    c.rect(5, 27, 25, 28, ku[1])

    # Enclosed CoreXY Cube 3D Printer Frame (x=6..23, y=5..21)
    # 3/4 Top Lid & Extruder Bowden Tube Entry (y=5..8)
    c.rect(6, 5, 23, 8, ku[3])
    c.hline(6, 23, 5, ku[5])
    c.rect(8, 6, 21, 7, gl[2])  # clear top lid view

    # Front Printer Chassis Pillars & Lower Controller Base (y=9..21)
    c.rect(6, 9, 23, 21, ku[2])
    c.vline(6, 9, 21, ku[4])
    c.rect(6, 18, 23, 21, ku[1])  # bottom electronics bay

    # Illuminated Acrylic Build Chamber Window (x=8..21, y=9..17)
    c.rect(8, 9, 21, 17, gl[1])
    # X-Y gantry steel rod & hotend printhead at y=11
    c.hline(8, 21, 11, st[4])
    c.rect(13, 10, 15, 12, ku[3])
    c.px(14, 13, yl[4])  # brass nozzle tip
    # Half-printed bright orange 3D prototype part on heated build plate!
    c.hline(9, 20, 16, st[5])  # heated print bed plate
    c.rect(12, 14, 16, 15, og[4])
    c.px(13, 13, og[5])

    # Side-mounted Round Orange PLA Filament Spool on right bracket (x=24..28, y=7..14)
    c.hline(23, 25, 11, ku[3])
    c.ellipse(26.0, 10.5, 2.4, 3.2, og[3])
    c.ellipse(25.8, 10.2, 1.8, 2.5, og[4])
    c.px(26, 10, ku[1])  # spool hub hole
    # PTFE filament feed tube arcing into top of printer
    c.line(25, 7, 19, 3, cw[4])
    c.line(19, 3, 14, 6, og[4])

    c.outline_silhouette(ku[0], 3, 2, 29, 29)
    c.shadow_under(5, 27, 29, 30, sh)

    # Glowing heated print bed, chamber LED strip & cyan LCD screen AFTER outline
    c.hline(9, 20, 10, wh[6])     # internal top LED bar
    c.hline(10, 19, 16, og[5])    # warm glowing heated build plate edge
    c.rect(15, 19, 19, 20, tl[5])  # front LCD status screen
    c.px(21, 19, wh[6])           # rotary encoder knob glint
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-cmp-rob (3x2 = 48x32, Class B)
# Engineering workbench mounted with a yellow-and-steel articulated robotic
# arm and calibration grid.
# ---------------------------------------------------------------------------
def make_cmp_rob() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    ib = R["ibushi"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]
    gn = R["green"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy Steel Engineering Testbench Legs & Lower Tool Shelf (x=4..43, y=18..28)
    c.rect(6, 23, 41, 25, st[2])
    c.hline(6, 41, 23, st[4])
    for lx in (4, 41):
        c.rect(lx, 17, lx + 2, 28, st[3])
        c.vline(lx, 17, 28, st[5])

    # 3/4 Steel-Edged Engineering Benchtop (x=3..44, y=11..17)
    c.rect(3, 11, 44, 15, cw[4])
    c.hline(3, 44, 11, cw[5])
    c.hline(3, 44, 16, st[4])
    c.hline(3, 44, 17, ku[2])

    # Left: Black Servo Motion Controller Box (x=5..11, y=9..14)
    c.rect(5, 9, 11, 14, ku[2])
    c.hline(5, 11, 9, ku[4])

    # Right: Dark Optical Calibration Grid Mat & Test Blocks (x=24..38, y=12..15)
    c.rect(24, 12, 38, 15, ku[1])
    for gx in range(26, 38, 3):
        c.vline(gx, 12, 15, st[3])
    c.hline(24, 38, 13, st[3])
    # Colored calibration payload cubes on grid
    c.rect(34, 12, 35, 13, bl[4])
    c.rect(27, 13, 28, 14, rd[4])

    # Far Right: Yellow-Collared Red Mushroom E-STOP Safety Button (x=40..42, y=11..14)
    c.rect(40, 12, 42, 14, yl[4])
    c.hline(40, 42, 11, rd[3])
    c.px(41, 11, rd[4])

    # Bolted Rotary Turret Base of 6-Axis Industrial Robot Arm (x=14..21, y=10..14)
    c.ellipse(17.5, 13.5, 4.0, 1.6, ku[2])
    c.rect(15, 10, 20, 13, ku[3])
    c.hline(15, 20, 10, st[5])

    # Articulated Yellow-and-Steel Robotic Arm!
    # Shoulder joint & lower vertical boom rising top-left (x=14..18, y=4..10)
    c.line(17, 10, 15, 4, yl[4])
    c.line(18, 10, 16, 4, yl[5])
    c.line(19, 10, 17, 4, og[3])
    c.rect(14, 3, 17, 5, ku[2])  # elbow harmonic servo drive
    c.px(15, 4, st[5])

    # Upper forearm boom reaching right toward calibration grid (x=17..29, y=3..6)
    c.poly([(17, 3), (28, 4), (28, 6), (17, 5)], yl[4])
    c.hline(18, 27, 3, yl[5])
    c.hline(18, 27, 6, og[3])

    # Wrist pitch joint & twin chrome parallel pneumatic gripper fingers (x=28..31, y=5..10)
    c.rect(28, 5, 30, 7, ku[2])
    c.vline(28, 8, 10, st[5])  # left gripper claw
    c.vline(30, 8, 10, st[4])  # right gripper claw
    c.px(29, 10, gn[4])        # gripped green target block / laser spot

    c.outline_silhouette(ku[0], 2, 1, 45, 29)
    c.shadow_under(4, 44, 29, 30, sh)

    # Glowing servo status & controller telemetry LEDs AFTER outline
    c.px(7, 11, gn[5])
    c.px(9, 11, tl[5])
    c.px(16, 11, gn[4])
    c.px(29, 13, rd[4])  # red laser alignment dot on calibration grid!
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-cmp-osc (3x2 = 48x32, Class B)
# Electronics bench fitted with oscilloscope glowing green wave, soldering
# iron station, and breadboards.
# ---------------------------------------------------------------------------
def make_cmp_osc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    st = R["steel"]
    md = R["midori"]
    gn = R["green"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Steel workbench legs & lower component bin rail (x=4..43, y=17..28)
    c.rect(6, 22, 41, 24, ib[3])
    for bx, bcol in ((9, bl[3]), (14, rd[3]), (19, yl[3]), (24, bl[3])):
        c.rect(bx, 20, bx + 3, 22, bcol)  # parts storage bins under desk
    for lx in (4, 41):
        c.rect(lx, 17, lx + 2, 28, ib[4])
        c.vline(lx, 17, 28, cw[4])

    # 3/4 Benchtop with Dark-Green ESD Soldering Mat (x=3..44, y=10..16)
    c.rect(3, 10, 44, 15, cw[3])
    c.hline(3, 44, 10, cw[5])
    c.rect(6, 11, 41, 14, md[2])  # green anti-static soldering mat
    c.hline(3, 44, 15, ib[3])
    c.hline(3, 44, 16, ku[2])

    # Left: Digital Storage Oscilloscope (x=6..20, y=4..12)
    c.rect(6, 4, 20, 12, cw[4])
    c.hline(6, 20, 4, wh[6])
    c.vline(6, 4, 12, cw[5])
    # Dark graticule CRT/LCD viewport (x=7..15, y=6..11)
    c.rect(7, 6, 15, 11, gn[0])
    # Rotary encoder knobs & BNC probe jacks on right panel (x=16..19)
    c.px(17, 6, st[5])
    c.px(19, 6, st[5])
    c.px(17, 8, st[4])
    c.px(19, 8, yl[4])
    c.px(17, 10, bl[4])  # CH1 BNC jack
    c.px(19, 10, rd[4])  # CH2 BNC jack

    # Center: White Solderless Breadboard & Colorful Jumper Wires (x=22..31, y=11..14)
    c.rect(22, 11, 31, 14, wh[6])
    c.hline(23, 30, 12, ku[2])  # DIP IC chip straddling center channel
    c.line(19, 11, 23, 12, rd[3])  # oscilloscope probe lead clipped to circuit!
    c.px(25, 11, yl[4])
    c.px(28, 11, bl[4])
    c.px(29, 13, gn[4])

    # Right: Digital Soldering Iron Station + Brass Sponge & Angled Iron (x=33..42, y=6..13)
    c.rect(33, 8, 38, 13, bl[3])
    c.hline(33, 38, 8, bl[4])
    c.rect(34, 9, 37, 10, ku[1])   # temp LED display window
    c.rect(39, 11, 41, 13, ku[2])  # iron stand base + yellow sponge
    c.px(40, 12, yl[4])
    c.line(40, 11, 42, 6, st[5])   # angled hot soldering iron pencil

    c.outline_silhouette(ku[0], 2, 3, 45, 29)
    c.shadow_under(4, 44, 29, 30, sh)

    # Glowing Phosphor-Green Oscilloscope Sine Wave & Soldering Temp LED AFTER outline!
    wave_pts = [(8, 9), (9, 7), (10, 7), (11, 9), (12, 10), (13, 8), (14, 7)]
    for wx, wy in wave_pts:
        c.px(wx, wy, gn[5])
    c.px(9, 7, wh[6])
    c.px(14, 7, wh[6])
    c.hline(35, 36, 9, rd[4])  # glowing 350C red LED digits
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-cmp-prt (2x2 = 32x32, Class B)
# Office-grade campus multifunction laser printer and copier with stacked
# white A4 paper trays.
# ---------------------------------------------------------------------------
def make_cmp_prt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cw = R["coolwhite"]
    ib = R["ibushi"]
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    gn = R["green"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Top Automatic Document Feeder (ADF) & Scanner Flatbed Lid (x=5..26, y=3..9)
    c.rect(5, 5, 26, 9, cw[4])
    c.hline(5, 26, 5, wh[6])
    # Raised ADF feeder ramp on top-left (x=7..18, y=3..6) with white A4 stack
    c.rect(7, 3, 15, 6, cw[5])
    c.rect(14, 4, 19, 6, wh[6])  # A4 sheets loaded in ADF

    # Angled Touchscreen Control Console on front-right shoulder (x=20..27, y=8..11)
    c.rect(20, 8, 27, 11, ku[2])
    c.rect(21, 9, 25, 10, ku[1])

    # Recessed Dark Center Paper Output Cavity holding fresh printed pages (x=5..26, y=10..15)
    c.rect(5, 10, 26, 15, ku[2])
    c.rect(7, 11, 19, 15, ku[1])
    # Crisp white printed A4 page resting in dark output tray!
    c.rect(9, 12, 17, 14, wh[6])
    c.hline(10, 15, 13, st[4])

    # Main Lower Multifunction Chassis & Two Stacked Paper Drawers (x=5..26, y=16..28)
    c.rect(5, 16, 26, 28, cw[4])
    c.vline(5, 10, 28, cw[5])
    c.vline(26, 11, 28, ib[3])
    # Toner front cover seam (y=16..19)
    c.frame(7, 16, 24, 19, cw[2])
    c.hline(13, 18, 17, ib[3])

    # Tray 1 (A4) & Tray 2 (A3) Pull-Out Paper Cassettes (y=20..27)
    for ty in (20, 24):
        c.rect(7, ty, 24, ty + 3, cw[3])
        c.hline(7, ty, 24, cw[5])
        c.rect(13, ty + 1, 18, ty + 2, ku[2])  # recessed grip pocket
        c.px(9, ty + 1, wh[6])                 # tray label badge
        c.vline(22, ty + 1, ty + 2, gn[4])     # paper level gauge

    # Base caster feet
    c.rect(6, 28, 8, 28, ku[1])
    c.rect(23, 28, 25, 28, ku[1])

    c.outline_silhouette(ku[0], 4, 2, 28, 29)
    c.shadow_under(6, 27, 29, 30, sh)

    # Glowing cyan LCD copier touchscreen & green ready LED AFTER outline
    c.hline(22, 24, 9, tl[5])
    c.px(26, 9, gn[5])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-cmp-chr (1x2 = 16x32, Class A)
# Ergonomic black-mesh rolling task chair with five-star caster base.
# ---------------------------------------------------------------------------
def make_cmp_chr() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ku = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # Five-star rolling caster spider base + pneumatic gas cylinder (y=21..29)
    c.rect(7, 21, 8, 26, st[3])
    c.vline(7, 21, 26, st[5])
    c.hline(3, 12, 26, ku[3])
    c.line(7, 25, 2, 27, ku[4])
    c.line(8, 25, 13, 27, ku[2])
    c.vline(7, 26, 28, ku[3])
    # Twin-wheel casters
    for wx, wy in ((2, 28), (5, 28), (8, 29), (11, 28), (13, 28)):
        c.px(wx, wy, ku[1])

    # Ergonomic T-Armrests on left and right (x=2 & x=13, y=13..18)
    c.vline(2, 14, 18, ku[3])
    c.hline(2, 3, 13, ku[5])
    c.vline(13, 14, 18, ku[2])
    c.hline(12, 13, 13, ku[4])

    # Contoured 3/4 Waterfall Padded Task Seat (x=3..12, y=16..20)
    c.rect(3, 16, 12, 19, ku[3])
    c.rect(4, 16, 11, 18, ku[4])
    c.hline(4, 9, 16, bl[3])   # subtle dark navy-slate fabric accent sheen
    c.hline(3, 12, 20, ku[1])  # seat front lip

    # Framed Breathable Black-Mesh Backrest (x=4..11, y=5..15)
    c.rect(4, 5, 11, 15, ku[3])
    c.hline(5, 10, 4, ku[5])
    c.vline(4, 5, 15, ku[4])
    # Breathable woven mesh interior + horizontal lumbar support band at y=12
    c.rect(5, 6, 10, 14, ku[1])
    for my in range(6, 15):
        for mx in range(5, 11):
            if (mx + my) % 2 == 0:
                c.px(mx, my, ku[2])
    c.hline(5, 10, 11, ku[3])  # lumbar support bar

    c.outline_silhouette(ku[0], 0, 3, 15, 30)
    c.shadow_ellipse(8.0, 29.0, 5.5, 1.5, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-cmp-whb (3x3 = 48x48, Class B)
# Freestanding rolling white dry-erase board covered in colorful algorithm
# boxes and marker tray.
# ---------------------------------------------------------------------------
def make_cmp_whb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    bl = R["blue"]
    og = R["orange"]
    gn = R["green"]
    rd = R["red"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Rolling Steel Stand Uprights, Lower Crossbar & Locking Casters (y=16..45)
    for sx in (5, 42):
        c.rect(sx, 16, sx + 1, 42, st[4])
        c.vline(sx, 16, 42, st[6])
        # T-base foot extending front/back in 3/4
        c.rect(sx - 2, 42, sx + 3, 43, st[3])
        c.hline(sx - 2, sx + 2, 42, st[5])
        c.px(sx - 2, 44, ku[1])
        c.px(sx + 3, 44, ku[1])
    c.hline(7, 41, 39, st[3])
    c.hline(7, 41, 38, st[5])
    # Side pivot lock knobs at y=18
    c.px(4, 18, ku[2])
    c.px(44, 18, ku[2])

    # Brushed-Aluminum Framed Reversible Whiteboard Panel (x=7..40, y=4..32)
    c.rect(7, 4, 40, 32, st[4])
    c.hline(7, 40, 4, cw[5])  # 3/4 top aluminum frame edge
    c.vline(7, 4, 32, cw[5])
    c.rect(9, 6, 38, 30, wh[6])
    # Subtle dry-erase gloss highlight
    c.hline(9, 38, 6, cw[4])

    # Full-width Marker Tray at y=32..33 holding colored dry-erase markers & eraser
    c.hline(7, 40, 32, cw[5])
    c.hline(7, 40, 33, st[2])
    c.hline(12, 14, 31, bl[4])
    c.hline(16, 18, 31, rd[4])
    c.hline(20, 22, 31, gn[4])
    c.rect(31, 31, 35, 31, ku[2])  # magnetic eraser

    # Colorful CS Algorithm Flowchart Drawn on Whiteboard!
    # 1. Start node (Blue, top-left x=11..17, y=8..11)
    c.rect(11, 8, 17, 11, bl[5])
    c.frame(11, 8, 17, 11, bl[3])
    c.vline(14, 12, 14, ku[2])  # arrow down

    # 2. Loop / Process node (Orange, bottom-left x=11..18, y=15..19)
    c.rect(11, 15, 18, 19, og[5])
    c.frame(11, 15, 18, 19, og[3])
    c.hline(19, 21, 17, ku[2])  # arrow right

    # 3. Decision Diamond (Green, center x=22..28, y=14..20)
    c.poly([(25, 14), (28, 17), (25, 20), (22, 17)], gn[5])
    c.line(25, 14, 28, 17, gn[3])
    c.line(28, 17, 25, 20, gn[3])
    c.line(25, 20, 22, 17, gn[3])
    c.line(22, 17, 25, 14, gn[3])

    # Branch Up -> Red Retry node (top-right x=30..36, y=8..12) + feedback arrow back
    c.vline(25, 10, 13, ku[2])
    c.hline(25, 29, 10, ku[2])
    c.rect(30, 8, 36, 12, rd[5])
    c.frame(30, 8, 36, 12, rd[3])

    # Branch Right/Down -> Teal Output node (bottom-right x=30..36, y=22..26)
    c.vline(25, 21, 24, ku[2])
    c.hline(25, 29, 24, ku[2])
    c.rect(30, 22, 36, 26, tl[5])
    c.frame(30, 22, 36, 26, tl[3])

    # Big-O complexity annotation lines in bottom-left corner
    c.hline(11, 19, 24, ku[3])
    c.hline(11, 17, 26, bl[3])

    c.outline_silhouette(ku[0], 2, 3, 45, 45)
    c.shadow_under(4, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-cmp-drn (2x2 = 32x32, Class B)
# Steel workshop rack holding a four-rotor campus research drone, spare
# propellers, and LiPo charger.
# ---------------------------------------------------------------------------
def make_cmp_drn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    ku = R["kuro"]
    og = R["orange"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    gn = R["green"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear rack uprights
    c.vline(6, 11, 26, st[2])
    c.vline(25, 11, 26, st[2])

    # Lower Steel Workshop Shelf (x=4..27, y=20..25)
    c.rect(4, 20, 27, 24, ku[2])
    c.hline(4, 27, 20, st[4])
    c.hline(4, 27, 25, ku[1])

    # Blue LiPo Balance Charger + Yellow LiPo Battery Pack + Spare Props on lower shelf
    c.rect(6, 19, 13, 23, bl[3])
    c.hline(6, 13, 19, bl[4])
    c.rect(7, 20, 11, 21, ku[1])   # charger LCD window
    c.hline(14, 15, 21, rd[4])     # red charging lead
    c.rect(16, 20, 20, 22, yl[4])  # yellow 4S LiPo battery brick
    c.px(16, 21, ku[2])
    # Spare white & orange propellers on right of lower shelf
    c.line(22, 23, 25, 20, wh[6])
    c.line(23, 23, 26, 20, og[4])

    # Front Steel Corner Angle-Iron Posts (x=4 & x=26, y=10..28)
    c.rect(4, 10, 5, 28, st[4])
    c.vline(4, 10, 28, st[6])
    c.rect(26, 10, 27, 28, st[3])

    # Upper 3/4 Steel Helipad Shelf Deck (x=4..27, y=9..15)
    c.rect(4, 9, 27, 14, ku[2])
    c.hline(4, 27, 9, st[5])
    c.hline(4, 27, 15, st[3])
    # Subtle H landing circle mark on shelf
    c.ellipse_ring(15.5, 11.5, 5.5, 2.0, ku[3], steps=24)

    # Four-Rotor Campus Research Quadcopter Drone perched on top shelf!
    # Diagonal carbon-fiber X-arms connecting center pod (15.5, 9.5) to 4 motor pods
    rotors = [(8, 6), (23, 6), (8, 12), (23, 12)]
    for rx, ry in rotors:
        c.line(15, 9, rx, ry, ku[3])
        # Elliptical 3/4 rotor guard & spinning twin propeller blades
        c.ellipse_ring(rx, ry, 3.0, 1.3, st[4], steps=20)
        c.hline(rx - 2, rx + 2, ry, wh[6])
        c.px(rx, ry, ku[1])

    # Central orange-and-carbon drone avionics fuselage + GPS mast + landing skids
    c.vline(13, 11, 13, ku[1])
    c.vline(18, 11, 13, ku[1])
    c.rect(13, 7, 18, 10, ku[2])
    c.rect(14, 7, 17, 9, og[4])
    c.hline(14, 17, 7, og[5])
    c.vline(16, 4, 6, ku[3])  # GPS puck mast
    c.hline(15, 17, 4, ku[4])

    c.outline_silhouette(ku[0], 3, 2, 28, 29)
    c.shadow_under(4, 28, 29, 30, sh)

    # Glowing drone telemetry LED & LiPo charger LCD AFTER outline
    c.px(15, 8, gn[5])
    c.hline(8, 10, 20, tl[5])
    c.px(12, 20, gn[4])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-cmp-mat (3x2 = 48x32, Class B, decal=True)
# Flat blue anti-static ESD rubber floor mat with yellow hazard edge trim for
# computer lab.
# ---------------------------------------------------------------------------
def make_cmp_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    ku = R["kuro"]
    tl = R["teal"]

    # Flat Floor Decal (decal=True): zero vertical thickness, zero ground cast shadow!
    # Outer dark rubber beveled hem (x=2..45, y=3..28)
    c.rect(2, 3, 45, 28, ku[1])

    # High-visibility Yellow/Black Chevron Hazard Safety Trim along top & bottom borders (y=4..5, y=26..27)
    for x in range(3, 45):
        stripe_col = yl[3] if ((x // 3) % 2 == 0) else ku[2]
        c.px(x, 4, stripe_col)
        c.px(x + 1 if x < 44 else x, 5, stripe_col)
        stripe_bot = yl[3] if (((x + 2) // 3) % 2 == 0) else ku[2]
        c.px(x, 26, stripe_bot)
        c.px(x + 1 if x < 44 else x, 27, stripe_bot)

    # Left & right dark blue beveled rubber ramps (x=3..4 and x=43..44)
    c.rect(3, 6, 4, 25, nv[2])
    c.rect(43, 6, 44, 25, nv[1])

    # Low-contrast ESD Anti-Static Blue Rubber Field (x=5..42, y=6..25)
    # Uses close neighbor blue/navy tones so walking characters read crisply on top
    c.rect(5, 6, 42, 25, bl[2])
    c.frame(5, 6, 42, 25, nv[2])
    for y in range(8, 24, 2):
        for x in range(7, 41, 3):
            c.px(x, y, bl[3] if ((x + y) % 2 == 0) else nv[3])

    # Top-left brass ESD grounding snap stud (x=7..8, y=8..9)
    c.rect(7, 8, 8, 9, yl[4])
    c.px(7, 8, yl[5])

    # Bottom-right subtle ESD warning badge print (x=35..40, y=21..23)
    c.rect(35, 21, 40, 23, nv[1])
    c.hline(36, 39, 22, yl[4])
    c.px(37, 21, tl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-cmp-dsk", 3, 2, "Class B", make_cmp_dsk),
    ("mc-w01-cmp-srv", 2, 3, "Class B", make_cmp_srv),
    ("mc-w01-cmp-3dp", 2, 2, "Class B", make_cmp_3dp),
    ("mc-w01-cmp-rob", 3, 2, "Class B", make_cmp_rob),
    ("mc-w01-cmp-osc", 3, 2, "Class B", make_cmp_osc),
    ("mc-w01-cmp-prt", 2, 2, "Class B", make_cmp_prt),
    ("mc-w01-cmp-chr", 1, 2, "Class A", make_cmp_chr),
    ("mc-w01-cmp-whb", 3, 3, "Class B", make_cmp_whb),
    ("mc-w01-cmp-drn", 2, 2, "Class B", make_cmp_drn),
    ("mc-w01-cmp-mat", 3, 2, "Class B (decal)", make_cmp_mat),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b03 Computer Science & Robotics Lab (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("mc01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
