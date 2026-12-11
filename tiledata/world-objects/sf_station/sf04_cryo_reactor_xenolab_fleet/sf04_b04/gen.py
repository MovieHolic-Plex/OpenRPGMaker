#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b04.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b04
Title: 우주함교·전술 지휘실 홀로테이블·함장석·항법콘솔 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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
# 1. sf-w04-brg-hol (4x3 = 64x48, formClass C)
# Circular dark-metal starship bridge holographic tactical table projecting glowing cyan planets and orbit rings.
# ---------------------------------------------------------------------------
def make_brg_hol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Circular 3/4 Heavy Pedestal Footing (cx=31.5, cy=39.5, rx=18.5, ry=5.0)
    c.ellipse(31.5, 40.0, 18.5, 4.8, kur[2])
    c.ellipse(31.5, 39.0, 17.5, 4.2, stl[3])
    # Fluted central holo-projector column & cooling struts (x=15..48, y=28..39)
    c.rect(16, 28, 47, 38, kur[2])
    c.rect(17, 29, 22, 37, stl[4])
    c.rect(41, 29, 46, 37, stl[2])
    for vx in range(25, 40, 3):
        c.vline(vx, 30, 37, stl[3])

    # Circular 3/4 Dark-Metal Tactical Table Rim & Skirt (cx=31.5, cy=23.5, rx=27.5, ry=10.5)
    # Table vertical front skirt thickness (cy=26.5)
    c.ellipse(31.5, 26.5, 27.5, 10.2, kur[2])
    c.ellipse(31.5, 25.5, 27.5, 10.2, stl[3])
    # Wide 3/4 Top Circular Rim Surface (cy=23.0)
    c.ellipse(31.5, 23.0, 27.5, 10.0, ibu[5])
    c.ellipse(31.0, 22.6, 26.2, 9.2, cwh[4])
    # Recessed dark-titanium inner projector collar & deep holo-emitter lens well
    c.ellipse(31.5, 23.0, 22.0, 7.5, kur[3])
    c.ellipse(31.5, 23.0, 19.5, 6.4, ink)

    c.outline_silhouette(ink)
    c.shadow_ellipse(32.0, 42.5, 20.5, 4.5, asp[0])

    # Post-outline glowing rim touchpads, column core ring & 3D Star-System Hologram!
    c.hline(18, 45, 33, gls[5])
    c.hline(25, 38, 33, whi[6])
    # Officer tactical touchpads spaced around elliptical table rim
    for tx, ty, tcol in ((7, 23, gls[6]), (55, 23, gls[5]), (18, 31, tel[5]), (31, 32, gls[6]), (44, 31, org[5])):
        c.rect(tx, ty, tx + 2, ty + 1, tcol)

    # Emitter concentric grid rings inside table well
    c.ellipse_ring(31.5, 23.0, 16.5, 5.0, gls[2], 96)
    c.ellipse_ring(31.5, 23.0, 9.5, 2.8, gls[3], 64)
    # Shimmering vertical holo projection beams rising from well
    for bx in (18, 25, 31, 38, 45):
        c.vline(bx, 15, 22, gls[1])

    # Floating 3D Star-System Orbital Rings above the table (cy=13.0)
    c.ellipse_ring(31.5, 13.0, 22.0, 6.2, gls[4], 128)
    c.ellipse_ring(31.5, 13.0, 13.5, 3.8, tel[4], 96)
    for ox in range(15, 49, 3):
        c.px(ox, 19, gls[6])

    # Central Blazing Star / Sun (cx=31.5, cy=13.0)
    c.ellipse(31.5, 13.0, 3.6, 2.8, gls[5])
    c.ellipse(31.5, 13.0, 2.2, 1.8, gls[6])
    c.rect(31, 12, 32, 14, whi[6])
    c.hline(30, 33, 13, whi[6])

    # Planet 1 (Left, x=11..17, y=10..13): Ringed Amber Gas Giant + projection altitude pin
    c.vline(14, 14, 22, gls[2])
    c.px(14, 22, gls[6])
    c.ellipse(14.0, 11.5, 2.2, 1.8, org[4])
    c.px(13, 11, org[5])
    c.hline(10, 18, 12, whi[6])
    c.px(11, 12, org[5])

    # Planet 2 (Upper-Right, x=41..44, y=8..10): Glowing Cyan Ice World
    c.vline(42, 11, 20, gls[2])
    c.ellipse(42.5, 9.0, 1.8, 1.5, tel[5])
    c.px(42, 8, whi[6])

    # Friendly Fleet Squadron Chevrons (Upper-Left, x=21..25, y=6..8) & Red Hostile Target Lock (Right, x=49..53, y=12..15)
    c.px(23, 6, whi[6])
    c.px(22, 7, gls[6])
    c.px(24, 7, gls[6])
    c.frame(49, 12, 53, 16, red[4])
    c.px(51, 14, whi[6])
    c.vline(51, 17, 22, red[2])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-brg-chr (2x2 = 32x32, formClass B)
# Swivel high-back armored slate-and-crimson starship captain command chair with glowing armrest controls.
# ---------------------------------------------------------------------------
def make_brg_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy Octagonal Swivel Pedestal Base (x=6..25, y=24..28)
    c.chamfer_rect(6, 24, 25, 28, 2, kur[2])
    c.chamfer_rect(7, 24, 24, 26, 2, stl[4])
    c.rect(12, 21, 19, 25, kur[2])

    # High-Back Armored Slate & Crimson Captain Throne Backrest (x=7..24, y=2..17)
    c.chamfer_rect(8, 2, 23, 7, 1, stl[4])
    c.hline(10, 21, 2, ibu[6])
    c.rect(8, 3, 10, 6, cwh[4])
    c.rect(21, 3, 23, 6, cwh[3])
    c.hline(9, 22, 6, whi[5])
    # Backrest front elevation: slate side bolsters + rich crimson captain upholstery
    c.rect(8, 7, 23, 16, kur[3])
    c.rect(8, 7, 10, 15, stl[4])
    c.vline(8, 7, 15, ibu[6])
    c.rect(21, 7, 23, 15, stl[2])
    c.rect(11, 7, 20, 15, red[2])
    c.rect(12, 7, 19, 14, red[3])
    c.hline(12, 19, 11, red[1])
    c.hline(12, 19, 12, red[4])

    # 3/4 Deep Crimson Seat Cushion & Titanium Front Apron (x=9..22, y=15..23)
    c.rect(10, 15, 21, 19, red[3])
    c.hline(11, 19, 16, red[4])
    c.vline(15, 16, 18, red[1])
    c.vline(16, 16, 18, red[1])
    c.hline(10, 21, 19, ibu[6])
    c.rect(10, 20, 21, 22, kur[2])
    c.hline(11, 20, 23, stl[5])  # footrest bar

    # Twin Heavy Armored Command Armrests (x=3..9 & x=22..28, y=12..21)
    for ax0, ax1, is_l in ((3, 9, True), (22, 28, False)):
        c.rect(ax0, 12, ax1, 21, stl[4] if is_l else stl[3])
        c.rect(ax0 + 1, 13, ax1 - 1, 17, ibu[6] if is_l else ibu[5])
        c.hline(ax0 + 1, ax1 - 1, 18, whi[5] if is_l else cwh[4])
        c.rect(ax0 + 1, 19, ax1 - 1, 21, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(6, 26, 29, 30, asp[0])

    # Post-outline headrest gold command emblem, glowing armrest touchpads & swivel LED ring!
    c.px(15, 8, org[5])
    c.px(16, 8, whi[6])
    c.px(14, 9, org[4])
    c.px(17, 9, org[4])
    for ax0, ax1, is_l in ((3, 9, True), (22, 28, False)):
        c.rect(ax0 + 2, 14, ax1 - 2, 16, gls[1])
        c.hline(ax0 + 2, ax1 - 2, 14, gls[6])
        c.px(ax0 + 2, 15, whi[6])
        c.px(ax1 - 2, 16, org[5] if is_l else tel[5])
        c.hline(ax0 + 2, ax1 - 2, 20, gls[5])
    c.hline(10, 21, 27, gls[6])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-brg-nav (4x2 = 64x32, formClass B)
# Curved futuristic starship helm navigation desk glowing blue star-map displays and flight yoke.
# ---------------------------------------------------------------------------
def make_brg_nav() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Curved Futuristic Helm Desk Body (x=2..61, y=10..28)
    c.chamfer_rect(2, 10, 61, 28, 3, cwh[3])
    # 8px deep 3/4 Top Control Surface (y=10..17)
    c.chamfer_rect(3, 10, 60, 17, 2, ibu[5])
    c.rect(4, 11, 14, 16, cwh[4])
    c.rect(49, 11, 59, 16, cwh[3])
    c.hline(4, 59, 17, whi[6])
    c.hline(3, 60, 18, kur[1])

    # Front elevation armor cheeks & pilot knee recess (y=19..28)
    c.rect(3, 19, 16, 27, cwh[3])
    c.vline(3, 19, 26, whi[5])
    c.rect(47, 19, 60, 27, cwh[2])
    c.rect(17, 19, 46, 27, kur[1])
    c.rect(23, 24, 26, 26, stl[4])  # left rudder pedal
    c.rect(37, 24, 40, 26, stl[3])  # right rudder pedal
    c.hline(4, 59, 27, stl[4])
    c.hline(5, 58, 28, kur[2])

    # Curved 3-Panel Panoramic Monitor Array along Rear-Top (y=2..10)
    c.rect(6, 3, 21, 10, kur[2])    # left wing screen
    c.rect(23, 2, 40, 10, kur[2])   # center helm screen
    c.rect(42, 3, 57, 10, kur[2])   # right wing screen

    # Pilot Dual-Horn Flight Yoke projecting forward from center deck (x=27..36, y=14..20)
    c.rect(30, 14, 33, 17, stl[4])
    c.rect(27, 15, 36, 19, kur[2])
    c.vline(27, 15, 19, ibu[6])
    c.vline(36, 15, 19, ibu[5])
    c.hline(28, 35, 17, stl[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 60, 29, 30, asp[0])

    # Post-outline 3 Glowing Sapphire-Blue & Cyan Navigation Star-Map Screens!
    # Left Screen (x=7..20, y=4..9): Attitude & Vector Grid
    c.rect(7, 4, 20, 9, blu[0])
    c.frame(7, 4, 20, 9, blu[4])
    c.hline(8, 19, 6, tel[5])
    c.px(13, 6, whi[6])
    c.hline(9, 12, 5, gls[6])

    # Center Main Helm Screen (x=24..39, y=3..9): Warp Trajectory Tunnel & Waypoint Star
    c.rect(24, 3, 39, 9, blu[0])
    c.frame(24, 3, 39, 9, gls[5])
    c.hline(25, 38, 3, whi[6])
    c.line(25, 8, 31, 5, blu[4])
    c.line(38, 8, 32, 5, blu[4])
    c.rect(31, 5, 32, 6, whi[6])
    c.px(28, 4, gls[6])
    c.px(35, 4, tel[5])

    # Right Screen (x=43..56, y=4..9): Thruster Telemetry & Star-Map Sector Nodes
    c.rect(43, 4, 56, 9, blu[0])
    c.frame(43, 4, 56, 9, blu[4])
    c.line(45, 8, 49, 5, gls[5])
    c.line(49, 5, 54, 7, tel[5])
    c.px(49, 5, whi[6])
    c.px(54, 7, org[5])

    # Top deck throttle levers, nav keypad & yoke thumb triggers
    c.rect(6, 12, 11, 15, kur[1])
    c.hline(7, 8, 13, whi[6])
    c.hline(9, 10, 14, gls[6])
    c.rect(51, 12, 57, 15, kur[1])
    c.hline(52, 56, 13, gls[6])
    c.px(55, 14, org[5])
    c.px(27, 15, gls[6])
    c.px(36, 15, red[4])
    c.hline(6, 13, 22, gls[5])
    c.hline(50, 57, 22, gls[5])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-brg-tac (3x2 = 48x32, formClass B)
# Angled metallic tactical weapons station glowing red targeting reticles and shield bars.
# ---------------------------------------------------------------------------
def make_brg_tac() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Angled Dark-Alloy Tactical Weapons Console (x=3..44, y=3..28)
    c.chamfer_rect(4, 3, 43, 14, 2, kur[3])
    c.chamfer_rect(5, 3, 42, 6, 1, stl[4])
    c.rect(5, 4, 11, 6, red[2])      # crimson tactical shoulder trim
    c.rect(36, 4, 42, 6, red[2])
    c.hline(5, 42, 6, ibu[6])

    # 3/4 Sloped Weapons Control Deck (x=3..44, y=14..28)
    c.chamfer_rect(3, 14, 44, 28, 2, kur[3])
    c.rect(4, 14, 43, 18, stl[3])
    c.hline(4, 43, 18, ibu[6])
    c.hline(4, 43, 19, kur[1])
    # Front armored tactical apron & knee recess (y=20..28)
    c.rect(4, 20, 14, 27, kur[2])
    c.rect(33, 20, 43, 27, kur[2])
    c.rect(15, 20, 32, 27, kur[1])
    c.hline(6, 12, 23, red[3])
    c.hline(35, 41, 23, red[3])
    c.hline(4, 43, 28, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline Red Targeting Reticle Display & Cyan/Green Shield Telemetry!
    # Left Screen (x=6..24, y=7..13): Glowing Crimson Target Lock Reticle
    c.rect(6, 7, 24, 13, ink)
    c.frame(11, 8, 19, 12, red[4])
    c.hline(8, 10, 10, red[3])
    c.hline(20, 22, 10, red[3])
    c.px(15, 10, whi[6])             # bullseye target lock
    c.px(14, 10, red[5])
    c.px(16, 10, red[5])
    c.px(7, 8, org[5])

    # Right Screen (x=26..41, y=7..13): Deflector Shield Arc & Energy Bars
    c.rect(26, 7, 41, 13, ink)
    c.ellipse_ring(31.0, 10.0, 3.5, 2.2, gls[5], 32)
    c.px(31, 10, whi[6])
    for sy, scol in ((8, grn[5]), (10, tel[5]), (12, org[5])):
        c.hline(36, 40, sy, scol)

    # Firing triggers, weapon arming switches & red tactical LEDs on deck (y=15..17)
    c.rect(7, 15, 15, 17, kur[1])
    c.rect(8, 15, 10, 16, red[4])
    c.px(9, 15, whi[6])
    c.rect(18, 15, 29, 17, kur[1])
    c.hline(20, 27, 16, red[4])
    c.px(23, 15, org[5])
    c.rect(32, 15, 40, 17, kur[1])
    c.hline(33, 39, 16, gls[6])
    c.hline(16, 31, 20, red[4])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-brg-com (3x2 = 48x32, formClass B)
# Sleek communications console displaying glowing audio wavebars, planet call-signs, and headset.
# ---------------------------------------------------------------------------
def make_brg_com() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Subspace transceiver antenna mast on rear-right (x=39..41, y=1..5)
    c.vline(40, 2, 5, stl[4])
    c.hline(39, 41, 3, ibu[6])

    # Monitor Hood & Console Desk Chassis (x=3..44, y=4..28)
    c.chamfer_rect(4, 4, 43, 13, 1, kur[2])
    c.rect(5, 4, 42, 6, ibu[5])
    c.rect(5, 4, 11, 6, cwh[4])
    c.hline(5, 42, 6, whi[5])

    # 3/4 Clean Porcelain-White Comms Desk Surface (x=3..44, y=14..28)
    c.chamfer_rect(3, 14, 44, 28, 2, cwh[3])
    c.rect(4, 14, 43, 18, cwh[4])
    c.hline(4, 43, 18, whi[6])
    c.hline(4, 43, 19, kur[1])
    # Operator Headset resting on right desk mat (x=31..40, y=14..17)
    c.rect(31, 14, 40, 17, stl[3])
    c.hline(33, 38, 14, ibu[6])
    c.rect(32, 15, 33, 17, kur[1])
    c.rect(38, 15, 39, 17, kur[1])

    # Front signal-encryption rack & knee recess (y=20..28)
    c.rect(4, 20, 14, 27, stl[3])
    c.rect(33, 20, 43, 27, cwh[3])
    c.rect(15, 20, 32, 27, kur[1])
    c.hline(4, 43, 28, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline glowing antenna tip, audio wavebars, planet call-sign & headset rings!
    c.px(40, 1, gls[6])
    # Left Screen (x=6..25, y=7..12): Live Subspace Audio Wavebars
    c.rect(6, 7, 25, 12, ink)
    wave_h = [2, 4, 3, 5, 2, 4, 5, 3, 4, 2]
    for idx, wh in enumerate(wave_h):
        wx = 7 + idx * 2
        c.vline(wx, 12 - wh, 11, gls[5] if idx % 2 == 0 else tel[5])
        c.px(wx, 12 - wh, whi[6])

    # Right Screen (x=27..41, y=7..12): Planet Call-Sign Wireframe & Hail Beacon
    c.rect(27, 7, 41, 12, ink)
    c.ellipse(31.5, 9.5, 2.5, 2.0, blu[4])
    c.px(31, 9, gls[6])
    c.hline(36, 40, 8, gls[6])
    c.hline(36, 39, 10, grn[5])
    c.px(40, 11, org[5])

    # Channel mixer sliders, gooseneck mic LED & headset glowing cyan earcup rings
    c.rect(6, 15, 18, 17, kur[1])
    for mx, my in ((8, 15), (11, 16), (14, 15), (16, 16)):
        c.px(mx, my, gls[6])
    c.vline(24, 13, 16, stl[5])
    c.px(25, 12, grn[5])             # live gooseneck mic LED
    c.px(32, 16, gls[6])             # left headset earcup glow
    c.px(39, 16, gls[6])             # right headset earcup glow
    c.hline(6, 12, 23, tel[5])
    c.hline(16, 31, 20, gls[5])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-brg-scr (5x3 = 80x48, formClass C, hang=True)
# Wide recessed starship bridge main viewscreen framed in steel showing stars and cyan HUD overlay.
# ---------------------------------------------------------------------------
def make_brg_scr() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]

    # Upper Bulkhead Wall-Mounting Clamps (hang=True: zero floor shadow!)
    for bx in (12, 37, 62):
        c.rect(bx, 1, bx + 5, 3, stl[3])
        c.hline(bx + 1, bx + 4, 2, whi[5])

    # Panoramic Starship Bridge Main Viewscreen Steel Frame (x=2..77, y=3..44)
    c.chamfer_rect(2, 3, 77, 44, 3, kur[2])
    # 5px deep 3/4 Top Architectural Hood Plane (y=3..7)
    c.chamfer_rect(3, 3, 76, 7, 2, ibu[5])
    c.rect(4, 4, 16, 7, cwh[4])
    c.rect(63, 4, 75, 7, cwh[3])
    c.hline(4, 75, 7, whi[6])
    # Angled side armored pillars & lower telemetry sill (y=8..43)
    c.rect(3, 8, 6, 42, cwh[4])
    c.vline(3, 8, 42, whi[5])
    c.rect(73, 8, 76, 42, cwh[2])
    c.hline(4, 75, 41, stl[4])
    c.hline(5, 74, 42, kur[2])

    c.outline_silhouette(ink)

    # Post-outline Deep-Space Starfield, Ringed Planet, Fleet Formation & Cyan HUD Overlay!
    c.rect(7, 8, 72, 40, ink)
    # Subtle deep-space nebula band sweeping diagonally across viewport
    for nx in range(10, 58):
        ny = 31 - (nx - 10) // 3
        c.hline(nx, min(58, nx + 2), ny, nav[1])
        if nx % 2 == 0:
            c.px(nx, ny - 1, blu[1])

    # Crisp starfield across deep space
    stars = [
        (11, 12, whi[6]), (16, 35, nav[4]), (29, 11, gls[6]), (35, 36, whi[5]),
        (43, 13, whi[6]), (48, 33, nav[4]), (54, 11, gls[5]), (13, 21, nav[3]),
    ]
    for sx, sy, scol in stars:
        c.px(sx, sy, scol)

    # Back planetary ring arc
    c.line(12, 28, 34, 20, org[3])
    # Ringed Sapphire Gas-Giant Planet on left of viewscreen (cx=23.0, cy=24.0, r=6.2)
    c.ellipse(23.0, 24.0, 6.4, 6.2, blu[1])
    c.ellipse(22.2, 23.2, 5.2, 5.0, blu[3])
    c.ellipse(21.0, 22.0, 3.4, 3.2, gls[5])
    c.hline(18, 27, 22, gls[6])
    c.hline(17, 28, 25, blu[4])
    c.px(20, 20, whi[6])
    # Front planetary ring sweeping across planet face
    c.line(11, 29, 35, 21, org[5])
    c.line(13, 29, 33, 21, whi[6])

    # Allied Capital Starship Silhouette & Escort Wing Chevrons (x=39..55, y=18..28)
    c.poly([(41, 23), (52, 21), (55, 23), (52, 25)], cwh[4])
    c.hline(43, 53, 22, whi[6])
    c.px(40, 23, gls[6])             # capital ship engine glow
    for fx, fy in ((38, 17), (46, 29)):
        c.px(fx + 2, fy, whi[6])
        c.hline(fx, fx + 1, fy, gls[6])

    # Crisp Cyan Tactical Bridge HUD Corner Brackets & Top Heading Tape
    c.hline(26, 48, 10, gls[4])
    c.vline(37, 9, 11, whi[6])
    # Center HUD reticle brackets around capital ship
    c.hline(39, 41, 18, tel[5])
    c.vline(39, 18, 20, tel[5])
    c.hline(54, 56, 27, tel[5])
    c.vline(56, 25, 27, tel[5])

    # Right-Side Fleet Status HUD Sidebar (x=60..71, y=9..39)
    c.vline(59, 8, 40, gls[2])
    c.rect(60, 9, 71, 39, gls[0])
    c.frame(62, 11, 69, 17, gls[4])
    c.px(65, 14, whi[6])
    for ry, rcol in ((20, gls[6]), (23, tel[5]), (26, grn[5]), (29, gls[5]), (32, org[5]), (35, red[4])):
        c.hline(62, 69, ry, rcol)

    # Lower steel bezel status pips
    for lx, lcol in ((14, grn[5]), (17, gls[6]), (39, whi[6]), (64, org[5]), (67, red[4])):
        c.px(lx, 42, lcol)
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-brg-pod (3x3 = 48x48, formClass B)
# Heavy circular white-and-orange sci-fi escape pod bulkhead hatch with glowing READY lights.
# ---------------------------------------------------------------------------
def make_brg_pod() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # 3/4 Beveled Steel Boarding Threshold Ramp (x=5..42, y=38..44)
    c.poly([(8, 38), (39, 38), (43, 42), (4, 42)], stl[4])
    c.rect(4, 42, 43, 44, kur[2])
    for hx in range(7, 41, 5):
        c.rect(hx, 40, hx + 2, 41, org[4])

    # Heavy White-and-Orange Escape Pod Bulkhead Frame (x=5..42, y=3..39)
    c.chamfer_rect(5, 3, 42, 39, 3, cwh[3])
    # 5px deep 3/4 Top Bulkhead Crown Plane (y=3..7)
    c.chamfer_rect(6, 3, 41, 7, 2, cwh[5])
    c.hline(8, 39, 7, whi[6])
    # Bold high-visibility orange rescue stripes on left & right bulkhead shoulders
    c.rect(6, 10, 9, 36, org[4])
    c.vline(6, 10, 36, org[5])
    c.rect(38, 10, 41, 36, org[3])
    # Top READY header lightbox housing (x=15..32, y=8..11)
    c.rect(15, 8, 32, 11, kur[2])

    # Circular Armored Escape Pod Airlock Hatch (cx=23.5, cy=25.0, r=12.2)
    c.ellipse(23.5, 25.0, 12.2, 12.2, kur[2])
    c.ellipse(23.5, 25.0, 10.8, 10.8, cwh[4])
    c.ellipse(23.0, 24.5, 9.5, 9.5, whi[5])
    # Four heavy radial blast-door locking dogs at N/S/E/W
    for dx, dy in ((22, 13), (22, 35), (12, 24), (33, 24)):
        c.rect(dx, dy, dx + 2, dy + 2, stl[3])
    # Orange inner hatch ring & central round reinforced porthole window
    c.ellipse_ring(23.5, 25.0, 7.2, 7.2, org[4], 64)
    c.ellipse(23.5, 25.0, 5.2, 5.2, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 45, 46, asp[0])

    # Post-outline glowing emerald READY beacons & illuminated pod interior through porthole!
    c.hline(17, 30, 9, grn[5])
    c.hline(20, 27, 10, whi[6])
    for ly in (16, 25, 33):
        c.px(10, ly, grn[5])
        c.px(37, ly, grn[5])

    # Porthole window showing backlit cyan pod cabin & orange crash-harness seat
    c.ellipse(23.5, 25.0, 4.6, 4.6, gls[4])
    c.rect(22, 24, 25, 28, kur[2])
    c.vline(22, 24, 27, org[5])
    c.vline(25, 24, 27, org[5])
    c.px(21, 22, whi[6])
    c.px(22, 21, whi[6])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-brg-map (2x3 = 32x48, formClass B)
# Freestanding transparent holographic star-sector wayfinding monolith glowing crisp cyan routes.
# ---------------------------------------------------------------------------
def make_brg_map() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # 3/4 Brushed-Titanium & White Projector Base Plinth (x=5..26, y=35..44)
    c.chamfer_rect(5, 35, 26, 44, 2, kur[2])
    c.chamfer_rect(6, 35, 25, 39, 1, cwh[4])
    c.hline(7, 24, 35, whi[5])
    c.hline(6, 25, 40, ibu[6])
    c.hline(6, 25, 44, kur[1])

    # Slim Brushed-Steel Side Rails & Top Emitter Cap framing Vertical Holo-Glass Monolith (x=6..25, y=4..35)
    c.chamfer_rect(6, 4, 25, 7, 1, cwh[4])
    c.hline(7, 24, 4, whi[6])
    c.rect(6, 7, 7, 35, stl[4])
    c.rect(24, 7, 25, 35, stl[3])
    c.rect(8, 7, 23, 35, gls[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 27, 45, 46, asp[0])

    # Post-outline Transparent-Look Holo-Glass Star-Sector Wayfinding Routes!
    c.rect(8, 7, 23, 34, gls[1])
    c.frame(8, 7, 23, 34, gls[4])
    c.hline(9, 22, 35, whi[6])       # upward holo-emitter laser bar

    # Subtle sector grid lines
    c.hline(9, 22, 16, gls[2])
    c.hline(9, 22, 25, gls[2])
    c.vline(15, 8, 33, gls[2])

    # Crisp glowing cyan interstellar hyperlane route network
    c.line(11, 29, 15, 21, gls[5])
    c.line(15, 21, 20, 12, gls[6])
    c.line(15, 21, 11, 13, tel[5])
    c.line(15, 21, 20, 28, tel[4])

    # Star-sector node hubs (You-Are-Here amber beacon, station emerald hub, cyan sector stars)
    c.rect(14, 20, 16, 22, gls[6])
    c.px(15, 21, whi[6])
    c.rect(19, 11, 20, 12, whi[6])
    c.px(11, 13, grn[5])
    c.rect(10, 28, 11, 29, org[5])
    c.px(20, 28, gls[6])

    # Wayfinding header & base touch-directory strip
    c.hline(10, 21, 9, whi[6])
    c.hline(10, 17, 32, tel[5])
    c.hline(9, 22, 42, gls[6])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-brg-drd (1x2 = 16x32, formClass A)
# Sleek cylindrical dock charging a glowing cyan-eyed floating spherical AI assistant drone.
# ---------------------------------------------------------------------------
def make_brg_drd() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Cylindrical 3/4 Charging Dock Pedestal (x=3..12, y=19..28)
    c.chamfer_rect(3, 19, 12, 28, 1, kur[2])
    c.rect(4, 19, 11, 21, cwh[4])
    for x in range(4, 12):
        col = cwh[4] if x <= 6 else (stl[4] if x <= 9 else stl[2])
        c.vline(x, 22, 27, col)
    c.hline(4, 11, 28, kur[1])

    # Floating Spherical AI Assistant Drone (2px air gap above dock! cx=7.5, cy=10.5, r=4.8)
    c.vline(8, 3, 5, stl[4])                     # tiny drone telemetry antenna
    c.ellipse(7.5, 10.5, 4.8, 4.6, cwh[3])
    c.ellipse(6.8, 9.8, 3.6, 3.4, whi[5])
    # Side stabilizer ear-pods
    c.rect(2, 9, 3, 12, stl[4])
    c.rect(12, 9, 13, 12, stl[3])
    # Dark optical visor band across sphere equator (y=9..12)
    c.rect(4, 9, 11, 12, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(4, 12, 29, 30, asp[0])

    # Post-outline glowing cyan AI eye, antenna pip & inductive hover beam!
    c.px(8, 3, gls[6])
    c.rect(6, 10, 9, 11, gls[6])
    c.rect(7, 10, 8, 11, whi[6])
    c.px(5, 10, tel[5])
    # Glowing cyan inductive hover field in air gap & dock status bar
    c.hline(5, 10, 19, gls[6])
    c.hline(6, 9, 19, whi[6])
    c.vline(7, 23, 26, tel[5])
    c.px(7, 23, grn[5])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-brg-flr (4x2 = 64x32, formClass B, decal=True)
# Flat brushed dark-steel bridge deck inlay bordered by recessed glowing cyan LED strips.
# ---------------------------------------------------------------------------
def make_brg_flr() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tar = R["tarmac"]
    lan = R["lane"]
    pav = R["pavement"]
    gls = R["glass"]
    tel = R["teal"]

    # Flat flush floor decal (NO vertical wall, NO cast shadow, NO dark silhouette outline!)
    # Outer recessed brushed dark-steel bridge deck plate (x=2..61, y=3..28)
    c.chamfer_rect(2, 3, 61, 28, 3, tar[1])
    c.chamfer_rect(3, 4, 60, 27, 2, tar[3])

    # Recessed glowing cyan LED border guide strips along top (y=5..6) & bottom (y=25..26)
    c.hline(6, 57, 5, gls[3])
    c.hline(7, 56, 6, gls[5])
    c.hline(7, 56, 25, gls[5])
    c.hline(6, 57, 26, gls[3])
    # Subtle brighter cyan guide nodes spaced along LED channels
    for gx in range(10, 56, 9):
        c.hline(gx, gx + 2, 6, gls[6])
        c.hline(gx, gx + 2, 25, gls[6])
    # Angled corner LED return ticks
    for lx, ly in ((5, 7), (5, 8), (58, 7), (58, 8), (5, 23), (5, 24), (58, 23), (58, 24)):
        c.px(lx, ly, tel[4])

    # Central walkable brushed-titanium deck panels (x=7..56, y=8..23)
    c.rect(7, 8, 56, 23, tar[2])
    c.frame(7, 8, 56, 23, pav[2])
    # Panel seam dividers & subtle low-contrast center command chevrons
    for sx in (23, 40):
        c.vline(sx, 9, 22, tar[1])
        c.vline(sx + 1, 9, 22, tar[3])
    c.hline(8, 55, 15, tar[1])

    for cx in (14, 31, 47):
        c.line(cx, 13, cx + 2, 15, gls[4])
        c.line(cx + 2, 16, cx, 18, gls[4])
        c.px(cx + 2, 15, tel[4])

    # Flush deck bolts
    for bx in (9, 21, 26, 38, 43, 54):
        c.px(bx, 10, lan[2])
        c.px(bx, 21, lan[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-brg-hol", 4, 3, "Class C", make_brg_hol),
    ("sf-w04-brg-chr", 2, 2, "Class B", make_brg_chr),
    ("sf-w04-brg-nav", 4, 2, "Class B", make_brg_nav),
    ("sf-w04-brg-tac", 3, 2, "Class B", make_brg_tac),
    ("sf-w04-brg-com", 3, 2, "Class B", make_brg_com),
    ("sf-w04-brg-scr", 5, 3, "Class C (hang)", make_brg_scr),
    ("sf-w04-brg-pod", 3, 3, "Class B", make_brg_pod),
    ("sf-w04-brg-map", 2, 3, "Class B", make_brg_map),
    ("sf-w04-brg-drd", 1, 2, "Class A", make_brg_drd),
    ("sf-w04-brg-flr", 4, 2, "Class B (decal)", make_brg_flr),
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
    cell_w, cell_h = 360, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b04 Starship Command Bridge (4x QA + 1x | hunter-gate.json)",
        fill=(228, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 46, 255),
            outline=(58, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 232
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(154, 170, 192, 255))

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
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("sf04_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
