#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b09.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b09
Title: 우주 외교·거래소·로봇 수리점·통신 중계탑 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PACK_DIR = BATCH_DIR.parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
CATALOG_PATH = PACK_DIR / "catalog.json"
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
                raise ValueError(f"Pure black forbidden in ramp: {name}")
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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
# 1. sf-w04-hub-ant (3x5 = 48x80, Class C)
# Tall lattice white-and-steel sci-fi deep-space quantum comms dish array glowing cyan transmitter tip.
# ---------------------------------------------------------------------------
def make_hub_ant() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Heavy 3/4 Octagonal Quantum Transceiver Base Substation (x=7..40, y=57..75)
    c.chamfer_rect(7, 57, 40, 75, 3, stl[3])
    # 7px deep 3/4 Top Substation Deck (y=57..63)
    c.chamfer_rect(8, 57, 39, 63, 2, cwh[4])
    c.hline(10, 37, 57, stl[4])
    c.rect(10, 59, 16, 62, blu[3])   # cobalt waveguide coupler
    c.rect(31, 59, 37, 62, stl[3])   # cooling intake vent
    c.hline(9, 38, 63, whi[6])       # crisp front deck lip
    # Front Armored Substation Cabinets & Bolted Plinth (y=64..75)
    c.rect(8, 64, 39, 73, cwh[3])
    c.vline(8, 64, 73, whi[5])
    c.rect(11, 66, 21, 71, kur[1])   # left telemetry rack bay
    c.rect(26, 66, 36, 71, stl[2])   # right power louver bay
    for ly in (67, 69):
        c.hline(28, 34, ly, kur[2])
    c.rect(7, 73, 40, 75, kur[2])
    c.hline(8, 39, 73, ibu[5])

    # 2) Tapered Open X-Braced White-and-Steel Lattice Tower Mast (x=15..32, y=28..58)
    # Left & Right structural chord columns + central waveguide conduit
    c.rect(16, 43, 18, 58, cwh[4])
    c.vline(16, 43, 58, whi[5])
    c.rect(29, 43, 31, 58, stl[3])
    c.rect(18, 28, 20, 44, cwh[4])
    c.vline(18, 28, 44, whi[5])
    c.rect(27, 28, 29, 44, stl[3])
    c.rect(23, 28, 24, 58, kur[2])   # dark central quantum waveguide pipe
    # Steel X-brace diagonals in lower & upper mast bays
    c.line(18, 46, 29, 56, stl[4])
    c.line(29, 46, 18, 56, stl[3])
    c.line(20, 31, 27, 41, stl[4])
    c.line(27, 31, 20, 41, stl[3])

    # Mid-Tower 3/4 Maintenance Platform Collar (x=13..34, y=42..45)
    c.chamfer_rect(13, 42, 34, 45, 1, ibu[4])
    c.hline(14, 33, 42, whi[5])
    c.hline(14, 33, 44, stl[3])

    # Secondary Side Microwave Relay Drum Dish on left of mid-platform (x=7..13, y=36..43)
    c.ellipse(10.0, 39.5, 3.2, 3.8, cwh[4])
    c.ellipse(9.5, 39.5, 2.0, 2.6, whi[6])
    c.px(8, 39, blu[3])

    # 3) Upper Azimuth Gimbal Yoke & Large 3/4 Concave Parabolic Quantum Dish (y=3..29)
    c.rect(20, 25, 27, 29, kur[2])   # heavy rotary azimuth yoke
    # Large Parabolic Dish tilted upper-right toward deep space (cx=24.5, cy=17.5, rx=15, ry=10.5)
    c.ellipse(24.5, 17.5, 15.0, 10.5, cwh[3])
    c.ellipse(24.2, 17.2, 13.6, 9.2, cwh[4])
    c.ellipse(24.8, 17.0, 11.2, 7.4, whi[5])
    # Radial parabolic dish ribs & cobalt inner focal ring
    c.line(12, 17, 37, 17, stl[4])
    c.line(24, 8, 24, 26, stl[4])
    c.line(15, 11, 34, 23, cwh[3])
    c.line(15, 23, 34, 11, cwh[3])
    c.ellipse(25.0, 16.5, 4.2, 3.0, blu[2])
    c.ellipse_ring(24.5, 17.5, 14.5, 10.0, whi[6], steps=96)

    # Tripod Feedhorn Struts converging upward to Quantum Transmitter Spike (y=3..16)
    c.line(14, 15, 25, 6, ibu[5])
    c.line(35, 16, 25, 6, stl[4])
    c.vline(25, 4, 16, whi[6])
    c.rect(24, 6, 26, 9, cwh[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(8, 42, 76, 78, asp[0])

    # --- Post-outline glowing cyan quantum transmitter tip, pulse rings & beacons ---
    # Blazing Cyan Quantum Transmitter Tip at apex (x=23..27, y=2..6)
    c.rect(24, 3, 26, 5, gls[6])
    c.px(25, 2, whi[6])
    c.px(25, 4, whi[6])
    c.px(23, 4, tel[5])
    c.px(27, 4, tel[5])
    # Subtle quantum pulse wave arcs radiating above/beside tip
    c.px(20, 3, gls[5])
    c.px(21, 2, gls[6])
    c.px(30, 3, gls[5])
    c.px(29, 2, gls[6])
    # Dish focal receiver glow & waveguide conduit cyan pulse nodes
    c.rect(24, 15, 26, 17, gls[6])
    c.px(25, 16, whi[6])
    for wy in (33, 38, 49, 54):
        c.px(23, wy, tel[5])
    # Red orbital aviation warning beacons on dish rims & mid-platform
    c.px(10, 17, red[5])
    c.px(39, 17, red[5])
    c.px(14, 42, org[5])
    # Substation rack status bars
    c.hline(13, 19, 68, gls[6])
    c.hline(13, 17, 70, tel[5])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-hub-ksk (2x3 = 32x48, Class B)
# Sleek glowing cylindrical spaceport plaza holo-directory terminal projecting blue data screens.
# ---------------------------------------------------------------------------
def make_hub_ksk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Upper 3/4 Cylindrical Emitter Crown Cap (x=8..23, y=4..10)
    c.chamfer_rect(8, 4, 23, 10, 2, cwh[4])
    c.hline(10, 21, 4, ibu[5])
    c.hline(10, 20, 5, whi[6])
    c.hline(9, 22, 9, whi[5])

    # 2) Central Brushed-Steel Projector Spine Column (x=12..19, y=10..31)
    c.rect(12, 10, 19, 31, kur[2])
    c.rect(13, 11, 18, 30, stl[3])
    c.vline(13, 11, 30, ibu[5])

    # 3) Lower 3/4 Cylindrical Porcelain-and-Steel Plaza Pedestal (x=6..25, y=30..43)
    c.chamfer_rect(6, 30, 25, 43, 3, cwh[3])
    # 5px visible 3/4 Pedestal Touch Collar (y=30..34)
    c.chamfer_rect(7, 30, 24, 34, 2, cwh[4])
    c.hline(8, 23, 34, whi[6])
    c.vline(7, 35, 41, whi[5])
    c.rect(10, 36, 21, 40, kur[1])
    c.hline(8, 23, 42, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(6, 26, 44, 46, asp[0])

    # --- Post-outline 4-sided floating blue & cyan holographic directory screens! ---
    # Left Wing Holo-Screen (x=3..10, y=13..26): Galactic exchange ticker chart
    c.rect(3, 13, 10, 26, blu[1])
    c.frame(3, 13, 10, 26, blu[4])
    c.hline(4, 9, 13, gls[6])
    c.line(4, 23, 7, 18, tel[5])
    c.line(7, 18, 9, 20, gls[6])
    c.hline(5, 8, 16, whi[6])

    # Right Wing Holo-Screen (x=21..28, y=13..26): Sector route & bounty alert
    c.rect(21, 13, 28, 26, blu[1])
    c.frame(21, 13, 28, 26, blu[4])
    c.hline(22, 27, 13, gls[6])
    c.rect(23, 16, 26, 19, org[4])
    c.px(24, 17, whi[6])
    c.hline(23, 27, 22, gls[5])
    c.hline(23, 26, 24, tel[5])

    # Front Center Primary Holo-Directory Panel overlapping column (x=11..20, y=14..28)
    c.rect(11, 14, 20, 28, gls[1])
    c.frame(11, 14, 20, 28, gls[6])
    c.hline(12, 19, 14, whi[6])
    c.hline(13, 18, 17, gls[6])
    c.hline(13, 17, 19, tel[5])
    c.hline(13, 18, 22, blu[5])
    c.hline(13, 16, 25, org[5])

    # Crown emitter ring & lower base ambient cyan strip
    c.hline(10, 21, 8, gls[6])
    c.hline(11, 20, 32, tel[5])
    c.hline(11, 20, 38, gls[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-hub-rep (3x2 = 48x32, Class B)
# High-tech droid repair workbench holding a mechanical torso, diagnostic holoscreen, and spark tools.
# ---------------------------------------------------------------------------
def make_hub_rep() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # 1) Rear Micro-Gantry Arm & Tool Clamp Bar (x=6..28, y=3..9)
    c.vline(7, 3, 9, stl[4])
    c.vline(26, 4, 9, stl[3])
    c.hline(7, 26, 4, ibu[5])
    c.vline(17, 5, 8, stl[3])  # diagnostic cable lead

    # 2) Heavy 3/4 Droid Repair Workbench (x=3..44, y=9..27)
    # 9px deep 3/4 Brushed-Steel Benchtop with ESD Mat (y=9..17)
    c.chamfer_rect(3, 9, 44, 27, 1, stl[3])
    c.rect(4, 9, 43, 17, ibu[4])
    c.hline(4, 43, 9, stl[4])
    c.rect(6, 10, 31, 16, kur[1])   # dark conductive repair mat
    c.hline(4, 43, 18, whi[5])      # crisp front bench lip
    c.hline(4, 43, 19, kur[1])

    # Lower Front Tool Drawers & Spare Servo Bay (y=20..27)
    c.rect(4, 20, 17, 27, stl[3])
    c.vline(4, 20, 27, ibu[5])
    c.rect(6, 21, 15, 23, red[2])   # crimson mechanic drawer 1
    c.rect(6, 24, 15, 26, red[2])   # crimson mechanic drawer 2
    c.rect(18, 20, 31, 27, kur[1])  # center open parts shelf
    c.rect(20, 23, 25, 26, stl[4])  # spare servo cylinder
    c.rect(32, 20, 43, 27, cwh[3])  # right diagnostic power unit
    c.rect(34, 22, 41, 25, kur[1])

    # 3) Disassembled Android / Droid Upper Torso & Detached Arm on Repair Mat!
    # Droid Head (x=8..12, y=10..14) + Ribbed Chassis Torso (x=13..22, y=9..15)
    c.chamfer_rect(8, 10, 12, 14, 1, cwh[5])
    c.rect(13, 9, 22, 15, cwh[4])
    c.hline(14, 21, 9, whi[6])
    c.rect(15, 11, 20, 14, kur[1])  # open chest cavity exposing power core!
    # Detached cybernetic chrome arm beside torso (x=24..29, y=12..15)
    c.hline(24, 29, 13, ibu[6])
    c.hline(24, 28, 14, stl[3])

    # Plasma Soldering Torch Dock on front-right of bench (x=34..41, y=13..16)
    c.rect(35, 13, 40, 16, kur[2])
    c.line(33, 14, 37, 11, ibu[6])  # angled plasma torch wand

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 45, 28, 30, asp[0])

    # --- Post-outline glowing droid eye, open chest core, diagnostic holoscreen & spark ---
    # Floating Blue Diagnostic Holoscreen above right benchtop (x=31..42, y=3..11)
    c.rect(31, 3, 42, 11, blu[1])
    c.frame(31, 3, 42, 11, gls[5])
    c.hline(32, 41, 3, whi[6])
    c.hline(33, 38, 5, tel[5])
    c.hline(33, 40, 7, gls[6])
    c.hline(33, 36, 9, org[5])

    # Android glowing cyan optic eye & exposed chest arc-reactor + copper wires
    c.px(10, 12, gls[6])
    c.px(11, 12, whi[6])
    c.rect(17, 12, 18, 13, gls[6])
    c.px(17, 12, whi[6])
    c.px(15, 13, org[5])
    c.px(19, 11, red[5])

    # Bright welding arc spark at torch tip & lower power unit LEDs
    c.px(32, 14, whi[6])
    c.px(33, 13, gls[6])
    c.px(31, 13, org[5])
    c.hline(35, 39, 23, tel[5])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-hub-trd (4x2 = 64x32, Class B)
# Sleek metal-and-glass galactic bazaar counter displaying glowing alien relics and data crystals.
# ---------------------------------------------------------------------------
def make_hub_trd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    cha = R["cha"]
    ink = R["ink"]
    asp = R["asphalt"]

    # 1) Wide 3/4 Spaceport Galactic Bazaar Counter Body (x=3..60, y=8..27)
    c.chamfer_rect(3, 8, 60, 27, 2, cwh[3])
    # Left & Right Solid Brushed-Platinum Counter Wings (x=4..11 and x=44..59)
    c.rect(4, 8, 11, 15, cwh[4])
    c.vline(4, 9, 26, whi[5])
    c.rect(44, 8, 59, 15, cwh[4])
    c.hline(4, 59, 8, stl[4])

    # 2) Central Illuminated Tempered-Glass Relic Display Showcase (x=12..43, y=8..24)
    # 3/4 Glass Top Pane (y=9..15) + Front Showcase Window (y=17..24)
    c.rect(12, 9, 43, 15, gls[2])
    c.hline(12, 43, 16, whi[6])     # crisp front chrome counter frame bar
    c.rect(12, 17, 43, 24, ink[0])  # dark velvet relic display interior
    c.vline(12, 9, 24, ibu[5])
    c.vline(43, 9, 24, ibu[5])
    # Velvet display pedestals inside glass showcase
    c.rect(15, 22, 21, 23, kur[3])
    c.rect(25, 22, 31, 23, kur[3])
    c.rect(35, 22, 40, 23, kur[3])

    # Merchant Credit Terminal & Assay Scale on right counter wing (x=47..57, y=4..14)
    c.rect(48, 11, 55, 13, kur[2])  # terminal base
    c.rect(47, 4, 56, 10, kur[1])   # credit holo-register frame
    c.hline(4, 11, 16, whi[6])
    c.hline(44, 59, 16, whi[6])

    # Lower Counter Plinth & Neon Trim Channel (y=25..27)
    c.rect(4, 25, 59, 27, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 61, 28, 30, asp[0])

    # --- Post-outline glowing alien relics, data crystals & bazaar neon trim ---
    # Top glass showcase reflections
    c.line(15, 10, 19, 14, gls[5])
    c.line(31, 10, 35, 14, gls[5])
    c.hline(13, 42, 9, gls[6])

    # Relic 1 (Left, x=16..20, y=18..21): Glowing Golden-Amber Precursor Pyramid
    c.hline(16, 20, 21, org[4])
    c.hline(17, 19, 20, org[5])
    c.px(18, 18, whi[6])
    c.px(18, 19, cha[7])

    # Relic 2 (Center, x=26..30, y=18..21): Radiant Cyan Levitating Alien Orb
    c.rect(27, 18, 29, 20, gls[5])
    c.rect(27, 18, 28, 19, gls[6])
    c.px(27, 18, whi[6])
    c.hline(26, 30, 21, tel[4])

    # Relic 3 (Right, x=36..39, y=18..21): Glowing Magenta-Pink Data Crystal Cluster
    c.vline(37, 18, 21, pnk[5])
    c.vline(38, 19, 21, pnk[4])
    c.px(37, 17, whi[6])
    c.px(36, 20, pnk[3])

    # Merchant Credit Screen UI & Neon Bazaar Underglow Strip
    c.frame(47, 4, 56, 10, tel[5])
    c.hline(49, 54, 6, gls[6])
    c.hline(49, 53, 8, org[5])
    c.hline(7, 42, 26, tel[5])
    c.hline(18, 36, 26, gls[6])
    c.hline(45, 56, 26, pnk[4])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-hub-mon (3x4 = 48x64, Class C)
# Sculpted polished-chrome interstellar monument framing a hovering glowing cyan orbital ring.
# ---------------------------------------------------------------------------
def make_hub_mon() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]

    # 1) Stepped 3/4 Two-Tier Granite & Platinum Monument Plinth (x=6..41, y=45..59)
    c.chamfer_rect(6, 51, 41, 59, 3, stl[3])
    c.chamfer_rect(7, 51, 40, 55, 2, ibu[4])
    c.hline(9, 38, 55, whi[5])
    # Upper 3/4 Monument Pedestal Deck (x=10..37, y=45..52)
    c.chamfer_rect(10, 45, 37, 52, 2, cwh[3])
    c.chamfer_rect(11, 45, 36, 49, 1, cwh[4])
    c.rect(17, 46, 30, 48, kur[1])  # central uplight holo-emitter well
    c.hline(11, 36, 49, whi[6])
    # Engraved Golden Pioneer Dedication Plaque on front plinth (x=19..28, y=54..57)
    c.rect(19, 54, 28, 57, cha[5])
    c.hline(20, 27, 55, org[5])

    # 2) Twin Sweeping Polished-Chrome & Gold-Inlaid Crescent Spires (y=8..46)
    for y in range(8, 47):
        # Graceful concave curve bowing outward around y=24, tapering to sharp chrome tips at y=8
        t = (y - 24) / 16.0
        arch_offset = int(round(4.0 * (1.0 - t * t)))  # widest around y=24!
        w_spire = 2 if y < 13 else (3 if y < 36 else 4)
        lx0 = 13 - arch_offset
        rx1 = 34 + arch_offset
        # Left Spire (sunlit brushed-chrome + inner gold pioneer trim)
        c.hline(lx0, lx0 + w_spire, y, cwh[5] if y < 30 else cwh[4])
        c.px(lx0, y, whi[6])
        if 15 <= y <= 38 and y % 4 != 0:
            c.px(lx0 + w_spire, y, org[4])
        # Right Spire (shaded chrome + sunlit inner bevel)
        c.hline(rx1 - w_spire, rx1, y, ibu[5] if y < 30 else stl[4])
        c.px(rx1 - w_spire, y, whi[5])
        if 15 <= y <= 38 and y % 4 != 0:
            c.px(rx1 - w_spire + 1, y, cha[6])

    c.outline_silhouette(kur[0])
    c.shadow_under(7, 43, 60, 62, asp[0])

    # --- Post-outline hovering glowing cyan & gold holographic planet + orbital rings! ---
    # Vertical holo-uplight shimmer rays from pedestal emitter well
    c.px(21, 47, whi[6])
    c.px(26, 47, whi[6])
    c.hline(19, 28, 47, gls[6])
    for sy in range(36, 46, 3):
        c.px(23, sy, gls[3])
        c.px(24, sy, gls[3])

    # Intersecting Golden & Cyan Orbital Rings around central hovering sphere (cx=23.5, cy=24.0)
    c.ellipse_ring(23.5, 24.0, 9.5, 3.5, gls[5], steps=72)
    c.ellipse_ring(23.5, 24.0, 5.5, 8.5, tel[4], steps=72)
    # Central Radiant Cyan-and-Gold Pioneer Globe (cx=23.5, cy=24.0, r=4.2)
    c.ellipse(23.5, 24.0, 4.2, 4.2, blu[3])
    c.ellipse(23.0, 23.5, 3.2, 3.2, gls[5])
    c.ellipse(22.5, 23.0, 1.8, 1.8, gls[6])
    c.px(22, 22, whi[6])
    c.px(23, 22, whi[6])
    # Front bright golden & white-cyan orbital arc crossing in front of sphere!
    c.line(15, 26, 32, 22, org[5])
    c.line(17, 26, 30, 23, whi[6])
    # Orbiting mini moon pips & spire tip beacons
    c.px(14, 24, whi[6])
    c.px(33, 24, org[5])
    c.px(13, 7, gls[6])
    c.px(34, 7, gls[6])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-hub-bnc (3x2 = 48x32, Class B)
# Clean architectural white-and-slate space-concourse seating bench glowing cyan underneath.
# ---------------------------------------------------------------------------
def make_hub_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # 1) Cantilevered Recessed Dark-Slate Pedestal Base (x=9..38, y=20..26)
    c.chamfer_rect(9, 20, 38, 26, 2, kur[2])
    c.rect(11, 21, 36, 24, stl[2])

    # 2) Clean Curved Architectural White-and-Slate Concourse Bench (x=3..44, y=9..20)
    # Low center brushed-platinum lumbar divider rail along back/center (x=8..39, y=8..12)
    c.chamfer_rect(8, 8, 39, 12, 2, ibu[5])
    c.hline(10, 37, 8, whi[5])

    # 8px deep 3/4 Slatted Porcelain-White Seating Deck (x=3..44, y=11..19)
    c.chamfer_rect(3, 11, 44, 20, 3, cwh[4])
    c.chamfer_rect(4, 12, 43, 18, 2, cwh[5])
    # Slate architectural expansion seams & center slat groove
    c.hline(7, 40, 15, stl[3])
    c.vline(16, 12, 18, cwh[3])
    c.vline(31, 12, 18, cwh[3])
    # Crisp 1px Rounded Front Bullnose Edge (y=19) & Under-Lip (y=20)
    c.hline(6, 41, 19, whi[6])
    c.hline(7, 40, 20, stl[3])

    c.outline_silhouette(kur[0])
    c.shadow_under(6, 42, 27, 29, asp[0])

    # --- Post-outline continuous glowing cyan LED floor-wash underglow! ---
    c.hline(9, 38, 25, gls[5])
    c.hline(13, 34, 25, gls[6])
    c.hline(19, 28, 25, whi[6])
    c.hline(11, 36, 26, tel[4])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-hub-bin (2x2 = 32x32, Class B)
# Sleek dual-chute brushed-steel sci-fi station recycling compactor unit with green status LEDs.
# ---------------------------------------------------------------------------
def make_hub_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    grn = R["green"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # 3/4 Dual-Chute Brushed-Steel Recycling Compactor Body (x=4..27, y=4..27)
    c.chamfer_rect(4, 4, 27, 27, 2, ibu[4])

    # 7px deep 3/4 Angled Top Intake Deck (y=4..10)
    c.chamfer_rect(5, 4, 26, 10, 1, cwh[4])
    c.hline(6, 25, 4, stl[4])
    # Left Recyclables Chute (cobalt trim, x=7..13, y=6..9) & Right Bio/Matter Chute (emerald trim, x=18..24, y=6..9)
    c.rect(7, 6, 13, 9, blu[3])
    c.rect(8, 7, 12, 8, kur[0])
    c.rect(18, 6, 24, 9, grn[2])
    c.rect(19, 7, 23, 8, kur[0])
    c.hline(5, 26, 10, whi[6])  # crisp front top lip

    # Twin Front Compactor Bay Doors (y=11..26)
    c.rect(5, 11, 15, 25, stl[4])
    c.vline(5, 11, 25, cwh[5])
    c.rect(16, 11, 26, 25, stl[3])
    c.vline(15, 11, 26, kur[2])  # center seam between dual bins
    # Dark vertical fill-level gauge slots on both doors
    c.rect(9, 14, 11, 22, kur[1])
    c.rect(20, 14, 22, 22, kur[1])
    c.hline(5, 26, 26, kur[2])

    c.outline_silhouette(kur[0])
    c.shadow_under(5, 28, 28, 30, asp[0])

    # --- Post-outline bright green & cyan compactor status LEDs ---
    c.vline(10, 16, 21, gls[6])
    c.px(10, 15, whi[6])
    c.vline(21, 17, 21, grn[5])
    c.px(21, 16, whi[6])
    c.hline(8, 12, 12, tel[5])
    c.hline(19, 23, 12, grn[5])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-hub-gat (3x2 = 48x32, Class B)
# Pair of futuristic alloy transit turnstiles projecting glowing cyan holographic barrier beams.
# ---------------------------------------------------------------------------
def make_hub_gat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Twin Parallel 3/4 Alloy Transit Turnstile Pedestals framing center boarding lane (x=16..31)
    for px0, px1, is_left in ((4, 15, True), (32, 43, False)):
        c.chamfer_rect(px0, 6, px1, 27, 2, cwh[3] if is_left else stl[4])
        # 8px deep 3/4 Sloped Brushed-Platinum Scanner Deck (y=6..13)
        c.chamfer_rect(px0 + 1, 6, px1 - 1, 13, 1, cwh[5] if is_left else cwh[4])
        c.hline(px0 + 2, px1 - 2, 6, stl[4])
        # Dark glass boarding-pass NFC reader pad on front-top nose (y=9..12)
        c.rect(px0 + 3, 9, px1 - 3, 12, kur[1])
        c.hline(px0 + 1, px1 - 1, 13, whi[6])  # crisp front nose highlight
        # Front vertical turnstile pedestal elevation with indicator window (y=14..26)
        c.rect(px0 + 1, 14, px1 - 1, 25, stl[3] if is_left else stl[2])
        c.vline(px0 + 1, 14, 25, whi[5] if is_left else ibu[5])
        c.rect(px0 + 3, 16, px1 - 3, 22, kur[1])
        c.hline(px0 + 1, px1 - 1, 26, kur[2])
        # Inner holo-emitter slot facing center lane
        em_x = px1 if is_left else px0
        c.vline(em_x, 15, 22, ibu[5])

    c.outline_silhouette(kur[0])
    c.shadow_under(4, 16, 28, 29, asp[0])
    c.shadow_under(32, 44, 28, 29, asp[0])

    # --- Post-outline glowing cyan holographic barrier wings & green boarding arrows ---
    # Left & Right Trapezoidal Glowing Cyan Holographic Barrier Flaps meeting at x=22 / x=25
    for y in range(15, 23):
        col_edge = gls[6] if y in (15, 22) else (gls[5] if y % 2 == 0 else tel[4])
        c.hline(16, 22, y, col_edge)
        c.hline(25, 31, y, col_edge)
    c.vline(22, 15, 22, whi[6])
    c.vline(25, 15, 22, whi[6])
    c.hline(16, 22, 15, whi[6])
    c.hline(25, 31, 15, whi[6])

    # NFC card scanner cyan rings & green lane-open chevron arrows on front faces
    for px0 in (4, 32):
        c.frame(px0 + 4, 9, px0 + 7, 11, gls[6])
        # Upward green boarding arrow in front display
        cx = px0 + 5
        c.px(cx, 17, whi[6])
        c.hline(cx - 1, cx + 1, 18, grn[5])
        c.vline(cx, 18, 21, grn[5])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-hub-sgn (3x2 = 48x32, Class B, hang=true)
# Wall-mounted dark-glass spaceport directional sign glowing crisp cyan dock numbers and arrows.
# ---------------------------------------------------------------------------
def make_hub_sgn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    ink = R["ink"]

    # Twin Upper Bulkhead Suspension Brackets (x=10..14 and x=33..37, y=1..4) — hang=true!
    for bx0 in (10, 33):
        c.rect(bx0, 1, bx0 + 4, 4, stl[3])
        c.hline(bx0 + 1, bx0 + 3, 2, whi[5])

    # Wide 3/4 Brushed-Titanium & Dark-Glass Wayfinding Sign Chassis (x=3..44, y=4..26)
    c.chamfer_rect(3, 4, 44, 26, 2, stl[3])
    # 4px visible 3/4 Top Bezel Hood (y=4..7)
    c.chamfer_rect(4, 4, 43, 7, 1, cwh[4])
    c.hline(5, 42, 4, ibu[4])
    c.hline(4, 43, 7, whi[6])
    # Obsidian Dark-Glass Display Panel (x=5..42, y=8..24)
    c.rect(5, 8, 42, 24, ink[0])
    c.vline(3, 7, 25, whi[5])
    c.hline(5, 42, 25, ibu[5])

    c.outline_silhouette(kur[0])
    # Subtle 1px wall cast shadow directly below sign frame (no floor shadow!)
    c.hline(6, 41, 28, kur[1])

    # --- Post-outline crisp glowing cyan & amber dock numbers + directional arrows! ---
    # Top header cyan accent bar & center divider line
    c.hline(7, 40, 10, gls[4])
    c.vline(24, 12, 22, gls[2])

    # Left Bay (x=7..22): Glowing Cyan Left Arrow "<-" + Dock "01"
    # Left arrow (x=7..11, y=15..19)
    c.hline(7, 11, 17, gls[6])
    c.px(7, 17, whi[6])
    c.px(8, 16, gls[6])
    c.px(8, 18, gls[6])
    c.px(9, 15, tel[5])
    c.px(9, 19, tel[5])
    # Digit "0" (x=14..17, y=14..20)
    c.frame(14, 14, 17, 20, gls[6])
    c.px(14, 14, whi[6])
    # Digit "1" (x=19..21, y=14..20)
    c.vline(20, 14, 20, whi[6])
    c.px(19, 15, gls[6])
    c.hline(19, 21, 20, gls[6])

    # Right Bay (x=26..40): Dock "02" in Glowing Amber + Shuttle Icon + Right Arrow "->"
    # Digit "0" (x=26..29, y=14..20)
    c.frame(26, 14, 29, 20, org[5])
    # Digit "2" (x=31..34, y=14..20)
    c.hline(31, 34, 14, org[5])
    c.vline(34, 14, 17, org[5])
    c.hline(31, 34, 17, org[5])
    c.vline(31, 17, 20, org[5])
    c.hline(31, 34, 20, org[5])
    # Right arrow (x=36..40, y=15..19)
    c.hline(36, 40, 17, gls[6])
    c.px(40, 17, whi[6])
    c.px(39, 16, gls[6])
    c.px(39, 18, gls[6])
    c.px(38, 15, tel[5])
    c.px(38, 19, tel[5])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-hub-flr (3x2 = 48x32, Class B, decal=true)
# Flat glowing cyan directional chevron floor guide embedded in dark metallic plaza tiles.
# ---------------------------------------------------------------------------
def make_hub_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    lan = R["lane"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]

    # Flat Walkable Recessed Dark-Metallic Plaza Tile Strip (x=2..45, y=4..27) — NO vertical wall, NO shadow!
    c.chamfer_rect(2, 4, 45, 27, 3, tar[1])
    c.chamfer_rect(3, 5, 44, 26, 2, tar[2])
    # Calm recessed guide channel down middle & tile joints
    c.rect(5, 8, 42, 23, tar[1])
    c.vline(16, 5, 26, tar[3])
    c.vline(31, 5, 26, tar[3])
    for bx, by in ((5, 6), (42, 6), (5, 25), (42, 25)):
        c.px(bx, by, lan[1])

    c.outline_silhouette(tar[0])

    # --- Post-outline 3 crisp glowing cyan directional floor chevrons (>>> pointing right) ---
    for idx, base_x in enumerate((9, 20, 31)):
        # Progressive pulse brightness left -> right
        main_c = tel[4] if idx == 0 else (gls[5] if idx == 1 else gls[6])
        sub_c = gls[3] if idx == 0 else tel[4]
        for dy in range(-5, 6):
            dx = 5 - abs(dy)
            y = 15 + dy
            x = base_x + dx
            c.px(x - 1, y, sub_c)
            c.px(x, y, main_c)
            c.px(x + 1, y, main_c)
        if idx == 2:
            c.px(base_x + 6, 15, whi[6])
            c.px(base_x + 5, 15, whi[6])

    # Subtle recessed perimeter guide ticks along top & bottom edges of channel
    for gx in range(8, 41, 4):
        c.hline(gx, gx + 1, 7, pav[2])
        c.hline(gx, gx + 1, 24, pav[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-hub-ant", 3, 5, "Class C", make_hub_ant),
    ("sf-w04-hub-ksk", 2, 3, "Class B", make_hub_ksk),
    ("sf-w04-hub-rep", 3, 2, "Class B", make_hub_rep),
    ("sf-w04-hub-trd", 4, 2, "Class B", make_hub_trd),
    ("sf-w04-hub-mon", 3, 4, "Class C", make_hub_mon),
    ("sf-w04-hub-bnc", 3, 2, "Class B", make_hub_bnc),
    ("sf-w04-hub-bin", 2, 2, "Class B", make_hub_bin),
    ("sf-w04-hub-gat", 3, 2, "Class B", make_hub_gat),
    ("sf-w04-hub-sgn", 3, 2, "Class B (hang)", make_hub_sgn),
    ("sf-w04-hub-flr", 3, 2, "Class B (decal)", make_hub_flr),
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


def _boxes_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_h_px = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_zone_h = max(216, max_h_px * 4 + 20)
    footer_h = max(68, max_h_px + 24)
    cell_w = 320
    cell_h = 16 + stage_zone_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b09 Spaceport Plaza, Droid Repair & Comms (4x QA + 1x | hunter-gate.json)",
        fill=(233, 239, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 42, 255),
            outline=(66, 76, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (35, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(51, 59, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(73, 82, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(73, 82, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        if _boxes_overlap(box4, box1):
            raise ValueError(f"{item_id}: 4x box {box4} overlaps 1x inset {box1}")
        draw.rectangle(list(box1), fill=(35, 43, 54, 255), outline=(102, 111, 123, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 239, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}) pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}")

    verify_against_catalog("sf04_b09", generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
