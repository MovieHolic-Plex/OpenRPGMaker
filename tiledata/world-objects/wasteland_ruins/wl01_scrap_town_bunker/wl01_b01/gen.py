#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b01.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b01
Title: 고철 요새·관제실·라디오 타워 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w01-frt-twr — 48x64px (3x4, Class A)
# 고철 감시 망루 — Welded steel-beam scrap watchtower with corrugated guard box and ladder.
# ---------------------------------------------------------------------------
def make_frt_twr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    mid = R["midori"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(23.5, 60.0, 19.5, 2.8, ink[0])
    c.rect(7, 59, 40, 61, kur[0])

    # --- Recessed Rear Steel Legs & Back Cross-Braces (3/4 depth) ---
    for rlx0, rlx1 in ((12, 50), (35, 50)):
        c.line(15 if rlx0 < 24 else 32, 30, rlx0, 56, kur[1])
        c.line(16 if rlx0 < 24 else 33, 30, rlx0 + 1, 56, stl[1])
    # Rear X-brace
    c.line(15, 34, 34, 53, kur[1])
    c.line(32, 34, 13, 53, kur[1])
    # Rear concrete foot blocks
    for fx in (11, 34):
        c.rect(fx, 55, fx + 4, 57, kur[0])
        c.hline(fx + 1, fx + 3, 55, stl[2])

    # --- Foreground Welded I-Beam Legs & Gusset Bracing (y=31..60) ---
    # Diagonal X-braces between front legs
    c.line(10, 34, 36, 56, kur[0])
    c.line(10, 35, 35, 56, stl[2])
    c.line(37, 34, 11, 56, kur[0])
    c.line(37, 35, 12, 56, cha[3])  # rusted angle bar
    # Mid horizontal tie-girder (y=45..46)
    c.rect(9, 45, 38, 46, kur[0])
    c.hline(10, 37, 45, stl[3])
    c.px(23, 45, cha[4])  # center gusset weld plate
    c.px(24, 45, cha[5])
    c.rect(22, 44, 25, 47, kur[0])
    c.rect(23, 45, 24, 46, cha[4])

    # Left-front & Right-front tapered steel I-beam legs
    for side, (x_top, x_bot) in enumerate(((10, 6), (35, 39))):
        for y in range(31, 60):
            t = (y - 31) / 28.0
            lx = int(round(x_top + (x_bot - x_top) * t))
            c.px(lx, y, kur[0])
            c.px(lx + 1, y, stl[4] if side == 0 else stl[3])
            c.px(lx + 2, y, cha[3] if (y % 7 in (0, 1)) else stl[2])
            c.px(lx + 3, y, kur[0])
    # Heavy bolted concrete/steel anchor pads at front feet
    for pad_x in (5, 38):
        c.rect(pad_x, 58, pad_x + 5, 61, kur[0])
        c.hline(pad_x + 1, pad_x + 4, 58, stl[4])
        c.hline(pad_x + 1, pad_x + 4, 59, stl[2])
        c.px(pad_x + 1, 59, cha[4])
        c.px(pad_x + 4, 59, stl[5])

    # --- Catwalk Platform Deck (y=28..32, x=5..42) ---
    c.rect(5, 28, 42, 32, kur[0])
    c.hline(6, 41, 28, flw[4])  # wooden plank deck top rim
    c.hline(6, 41, 29, wod[3])
    c.hline(6, 41, 30, stl[4])  # steel I-beam rim catchlight
    c.hline(6, 41, 31, stl[1])
    for rx in range(8, 41, 4):
        c.px(rx, 30, cha[4])  # rust rivets along girder

    # --- Guard Box Cabin (y=11..28, x=7..40) ---
    # Dark interior lookout opening (y=12..19, x=9..38)
    c.rect(7, 11, 40, 28, kur[0])
    c.rect(9, 12, 38, 19, ink[0])
    # Back interior corrugated wall hints + hanging lantern glow inside
    for bx in range(11, 37, 3):
        c.vline(bx, 13, 18, kur[1])
    c.rect(22, 13, 24, 15, cha[6])  # warm lookout bulb inside cabin
    c.px(23, 14, cha[7])
    # Side cabin corner posts (left lit, right shaded)
    c.rect(8, 12, 10, 19, stl[3])
    c.vline(8, 12, 19, stl[5])
    c.rect(37, 12, 39, 19, stl[1])
    # Sandbag & mounted rifle/binocular sill on lookout window (y=17..19)
    for sbx in (11, 17, 29):
        c.rect(sbx, 17, sbx + 5, 19, kur[0])
        c.hline(sbx + 1, sbx + 4, 17, yel[3])
        c.hline(sbx + 1, sbx + 4, 18, yel[2])
    # Mounted lookout rifle barrel resting over center sill
    c.line(25, 18, 20, 15, stl[4])
    c.px(19, 15, stl[6])

    # Corrugated Iron Guard Box Front Wall (y=19..27, x=8..39)
    c.hline(8, 39, 19, ibu[6])  # crisp window-sill top flange
    for gx in range(8, 40):
        rib = (gx - 8) % 3
        col = ibu[4] if rib == 0 else (stl[2] if rib == 1 else kur[2])
        c.vline(gx, 20, 27, col)
    # Patched rusted steel plate & painted hazard chevron on front cabin
    c.rect(11, 21, 19, 26, cha[2])
    c.frame(11, 21, 19, 26, kur[0])
    c.rect(12, 22, 18, 25, cha[3])
    c.hline(12, 17, 22, cha[5])
    c.px(13, 23, aka[5])
    c.px(15, 24, cha[4])
    # Military olive patch + red warning stripe on right side
    c.rect(25, 22, 32, 26, mid[2])
    c.hline(25, 32, 22, mid[4])
    c.px(27, 24, yel[4])
    c.px(29, 24, yel[4])
    c.px(30, 24, red[3])

    # --- 3/4 Slanted Corrugated Tin Roof Canopy (y=3..12, x=4..43) ---
    # Roof radio whip antenna & red warning beacon on top-left corner
    c.vline(10, 1, 5, kur[0])
    c.vline(11, 1, 5, stl[4])
    c.px(11, 1, red[4])
    # Small roof siren horn on top-right
    c.rect(34, 2, 37, 4, kur[0])
    c.px(35, 3, cha[5])
    c.px(34, 3, ibu[5])

    # Distinct 3/4 Roof Top Plane (y=4..10, x=5..42)
    c.rect(4, 4, 43, 12, kur[0])
    for gx in range(5, 43):
        rib = (gx - 5) % 4
        if rib == 0:
            rcol = ibu[6]
        elif rib == 1:
            rcol = ibu[4]
        elif rib == 2:
            rcol = stl[3]
        else:
            rcol = stl[1]
        c.vline(gx, 5, 10, rcol)
        if rib == 0:
            c.px(gx, 5, ibu[7])
    # Rust streaks & patch sheet across the 3/4 roof plane
    c.rect(17, 6, 25, 9, cha[3])
    c.hline(18, 24, 6, cha[5])
    c.px(20, 8, aka[4])
    c.px(31, 7, cha[4])
    c.px(32, 8, cha[3])
    # Crisp front roof drip-edge lip (y=11)
    c.hline(5, 42, 11, ibu[5])
    for gx in range(5, 43, 4):
        c.px(gx, 11, ibu[7])

    # --- Welded Rebar Access Ladder on Right-Front (x=30..36, y=26..61) ---
    c.vline(30, 26, 61, kur[0])
    c.vline(31, 26, 61, cha[5])
    c.vline(35, 26, 61, kur[0])
    c.vline(36, 26, 61, stl[3])
    # Top arched safety grab loops rising above catwalk
    c.hline(30, 32, 25, cha[5])
    c.hline(34, 36, 25, stl[4])
    for ry in range(29, 60, 4):
        c.hline(31, 35, ry, cha[6] if ry % 8 == 1 else stl[4])
        c.hline(31, 35, ry + 1, kur[0])

    # Mounted small searchlight clipped to left catwalk rail (x=4..8, y=24..28)
    c.rect(4, 24, 8, 27, kur[0])
    c.px(5, 25, gls[6])
    c.px(6, 25, gls[4])
    c.px(5, 26, gls[5])
    c.px(7, 25, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-frt-rad — 64x32px (4x2, Class B)
# 단파 무전기 관제 데스크 — Metal desk packed with analog ham radio transceivers,
# mic, and tangled wires.
# ---------------------------------------------------------------------------
def make_frt_rad() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    grn = R["green"]
    mid = R["midori"]
    yel = R["yellow"]
    gls = R["glass"]
    wht = R["white"]
    blu = R["blue"]

    # Ground contact shadow
    c.ellipse(31.5, 29.0, 28.5, 2.2, ink[0])
    c.hline(5, 58, 29, kur[0])

    # Tangled power/coax cables snaking under desk & off left edge
    c.line(2, 27, 8, 24, kur[1])
    c.line(24, 23, 30, 28, cha[3])
    c.line(31, 28, 38, 24, kur[2])
    c.line(34, 22, 36, 27, red[2])

    # --- Heavy Dented Steel Control Desk (x=4..59, y=10..29) ---
    # 1) 3/4 Top Plane of Desk (x=4..59, y=10..19)
    c.rect(4, 10, 59, 20, kur[0])
    c.rect(5, 11, 58, 19, stl[2])
    c.hline(5, 58, 11, stl[4])  # top-back lit rim
    c.vline(5, 11, 19, stl[4])  # left lit rim
    # Scratches & rust patches on steel tabletop
    c.rect(44, 12, 50, 15, cha[2])
    c.px(45, 13, cha[4])
    c.hline(5, 58, 19, ibu[5])  # crisp front desk lip bevel
    c.hline(4, 59, 20, kur[0])

    # 2) Front Vertical Pedestal Drawers & Kneehole (y=21..29)
    # Left drawer pedestal (x=5..21, y=21..29)
    c.rect(5, 21, 21, 29, kur[0])
    c.rect(6, 21, 20, 24, mid[2])
    c.hline(7, 19, 21, mid[3])
    c.hline(11, 15, 22, ibu[5])  # chrome drawer pull
    c.rect(6, 25, 20, 28, mid[1])
    c.hline(11, 15, 26, ibu[4])
    c.px(7, 27, cha[3])  # rust corner

    # Center kneehole recess (x=22..41, y=21..23 apron + cables below)
    c.rect(22, 21, 41, 23, kur[0])
    c.hline(23, 40, 21, stl[1])
    # Hanging coiled headphone cable & power strip under kneehole
    c.line(25, 20, 27, 25, kur[2])
    c.line(27, 25, 29, 21, kur[3])

    # Right equipment cabinet pedestal with louvers (x=42..58, y=21..29)
    c.rect(42, 21, 58, 29, kur[0])
    c.rect(43, 21, 57, 28, stl[1])
    c.vline(43, 21, 28, stl[3])
    for ly in (23, 25, 27):
        c.hline(46, 54, ly, kur[0])
    c.px(45, 24, cha[5])  # cabinet latch

    # --- Whip Antenna & Coax Mast Clamped to Back-Left Corner (x=7..10, y=1..12) ---
    c.vline(8, 1, 11, kur[0])
    c.vline(9, 1, 11, ibu[5])
    c.px(9, 1, red[4])
    c.rect(7, 9, 10, 12, cha[4])  # brass coax insulator base

    # --- Main Military HF Ham Transceiver Unit (x=10..30, y=3..16) ---
    c.rect(10, 3, 30, 16, kur[0])
    # 3/4 Top Lid of Transceiver (y=4..7, x=11..29) — clear top area with cooling vents!
    c.rect(11, 4, 29, 7, mid[3])
    c.hline(11, 29, 4, mid[5])
    for vx in range(14, 27, 3):
        c.hline(vx, vx + 1, 6, kur[1])  # top cooling slots
    c.px(19, 6, aka[6])  # warm vacuum tube glow peeking through vent
    c.hline(11, 29, 8, mid[4])  # front bezel top ridge
    # Front Control Face of Transceiver (y=9..15, x=11..29)
    c.rect(11, 9, 29, 15, kur[1])
    # Glowing green phosphor frequency dial window (x=12..19, y=10..12)
    c.rect(12, 10, 19, 12, grn[1])
    c.hline(13, 18, 11, grn[4])
    c.px(15, 11, grn[5])
    c.px(16, 10, red[4])  # red tuning needle
    # Twin analog amber VU meters (x=21..24, x=25..28, y=10..12)
    for mx in (21, 25):
        c.rect(mx, 10, mx + 2, 11, cha[6])
        c.px(mx + 1, 10, cha[7])
        c.px(mx + 1, 11, red[3])
    # Large main VFO tuning dial + toggle switches (y=13..15)
    c.rect(13, 13, 16, 15, stl[3])
    c.px(14, 14, ibu[6])
    for kx in (19, 22, 25, 27):
        c.px(kx, 14, ibu[5])
    c.px(28, 14, red[4])  # TX indicator LED

    # --- Secondary Stacked CB Radio + External Speaker Box (x=32..46, y=5..16) ---
    # Upper compact CB unit (y=5..10)
    c.rect(33, 5, 45, 10, kur[0])
    c.rect(34, 6, 44, 7, stl[4])  # 3/4 top lid
    c.rect(34, 8, 44, 9, kur[2])
    c.hline(35, 39, 8, cha[7])  # amber dial strip
    c.px(41, 8, grn[4])
    c.px(43, 8, red[4])
    # Lower speaker/power supply cabinet (y=10..16)
    c.rect(32, 10, 46, 16, kur[0])
    c.hline(33, 45, 11, stl[3])
    # Speaker grille mesh on left + volt gauge on right
    for gx in range(34, 40, 2):
        for gy in (12, 14):
            c.px(gx, gy, kur[0])
            c.px(gx + 1, gy, stl[2])
    c.rect(41, 12, 44, 14, wht[5])
    c.px(42, 13, red[3])

    # --- Gooseneck Dispatch Microphone (center foreground: x=26..32, y=12..19) ---
    c.rect(27, 16, 31, 18, kur[0])
    c.hline(28, 30, 17, stl[3])  # weighted mic base
    c.px(29, 17, red[3])  # PTT button
    c.line(29, 16, 28, 13, ibu[5])  # chrome gooseneck
    c.rect(27, 11, 29, 13, stl[4])  # mic head
    c.px(27, 11, ibu[7])
    # Coiled mic cord connecting to main transceiver
    c.line(20, 15, 26, 17, kur[0])
    c.px(22, 16, kur[3])
    c.px(24, 17, kur[3])

    # --- Right Desk Clutter: Open Frequency Logbook, Coffee Tin & Soldering Wire (x=47..57) ---
    # Open frequency logbook (x=48..56, y=14..18)
    c.rect(48, 14, 56, 18, kur[0])
    c.rect(49, 15, 52, 17, yel[4])
    c.rect(53, 15, 55, 17, yel[5])
    c.px(50, 16, red[3])
    c.px(54, 16, kur[2])
    # Blue enameled tin mug & headphones on far corners
    c.rect(53, 10, 56, 13, kur[0])
    c.rect(54, 11, 55, 12, blu[3])
    c.px(54, 10, wht[5])
    # Headphones resting on front-left corner of desk (x=6..11, y=15..18)
    c.hline(7, 10, 15, kur[1])
    c.rect(6, 16, 7, 18, cha[4])
    c.rect(10, 16, 11, 18, cha[3])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-frt-dsh — 48x48px (3x3, Class A)
# 녹슨 레이더 안테나 접시 — Tilted rusted mesh radar dish mounted on a bolted steel tripod.
# ---------------------------------------------------------------------------
def make_frt_dsh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]

    # Ground contact shadow under tripod legs
    c.ellipse(24.0, 43.5, 18.5, 3.0, ink[0])

    # --- Heavy Bolted Steel Tripod Mount (y=25..45) ---
    # Rear recessed leg (3/4 depth)
    c.line(24, 28, 29, 39, kur[0])
    c.line(25, 28, 30, 39, stl[1])
    c.rect(28, 38, 32, 40, kur[0])
    c.hline(29, 31, 38, stl[2])

    # Horizontal triangle tie-struts & coiled coax cable
    c.hline(13, 34, 37, kur[0])
    c.hline(14, 33, 36, stl[2])
    c.line(15, 36, 28, 39, kur[1])

    # Front-left tripod leg (lit steel + rust patches)
    for step in range(18):
        ly = 27 + step
        lx = int(round(21 - step * 0.65))
        c.px(lx, ly, kur[0])
        c.px(lx + 1, ly, stl[4] if step % 5 != 0 else cha[4])
        c.px(lx + 2, ly, stl[2] if step % 4 != 0 else cha[3])
        c.px(lx + 3, ly, kur[0])
    c.rect(7, 43, 13, 45, kur[0])
    c.hline(8, 12, 43, stl[4])
    c.px(8, 44, cha[4])

    # Front-right tripod leg
    for step in range(18):
        ly = 27 + step
        lx = int(round(25 + step * 0.65))
        c.px(lx, ly, kur[0])
        c.px(lx + 1, ly, stl[3])
        c.px(lx + 2, ly, cha[3] if step % 5 in (1, 2) else stl[1])
        c.px(lx + 3, ly, kur[0])
    c.rect(35, 43, 41, 45, kur[0])
    c.hline(36, 40, 43, stl[3])
    c.px(39, 44, cha[3])

    # Central azimuth gear turret & rusted control junction box (x=19..28, y=24..34)
    c.rect(19, 25, 28, 33, kur[0])
    c.rect(20, 26, 27, 28, stl[4])  # 3/4 top gear ring
    c.rect(20, 29, 27, 32, cha[3])  # rusted motor housing
    c.px(21, 30, grn[4])  # status LED
    c.px(23, 30, yel[4])  # hazard sticker
    c.px(25, 31, ibu[5])

    # --- Tilted Parabolic Rusted Mesh Radar Dish (cx=24.5, cy=16.0, rx=17.5, ry=13.0) ---
    # Tilted toward upper-left so both concave mesh bowl and thick outer rim read cleanly in 3/4
    cx, cy = 24.5, 16.0
    rx, ry = 17.5, 13.2

    # Back hub collar behind dish lower-right edge
    c.ellipse(26.0, 20.0, 7.0, 5.0, kur[0])

    for y in range(2, 31):
        for x in range(5, 44):
            # Slight diagonal tilt ellipse transform
            u = (x - cx) * 0.94 + (y - cy) * 0.25
            v = -(x - cx) * 0.22 + (y - cy) * 0.96
            d2 = (u / rx) ** 2 + (v / ry) ** 2
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                if dist >= 0.88:
                    # Thick bolted outer steel ring with rust patches
                    if dist >= 0.95:
                        c.px(x, y, kur[0])
                    else:
                        is_rust = ((x * 3 + y * 5) % 11) < 4
                        if u + v < -4:
                            c.px(x, y, cha[5] if is_rust else ibu[6])
                        elif u + v < 6:
                            c.px(x, y, cha[3] if is_rust else stl[3])
                        else:
                            c.px(x, y, cha[2] if is_rust else stl[1])
                else:
                    # Concave parabolic wire-mesh interior: shadow in upper-left bowl, lit lower-right bowl
                    shade = (u / rx) * 0.55 + (v / ry) * 0.65
                    is_mesh = ((x + y) % 2 == 0) or (x % 4 == 0) or (y % 4 == 0)
                    is_rust = ((x * 7 + y * 3) % 13) < 4
                    if is_mesh:
                        if shade < -0.25:
                            col = cha[2] if is_rust else stl[1]
                        elif shade < 0.20:
                            col = cha[3] if is_rust else stl[3]
                        else:
                            col = cha[4] if is_rust else ibu[5]
                    else:
                        # Perforated mesh dark holes / backing depth
                        col = kur[0] if shade < 0.1 else kur[1]
                    c.px(x, y, col)

    # Radial structural steel ribs inside parabolic dish (8 spokes from focal hub (23, 15))
    hx, hy = 23, 15
    spokes = [(9, 11), (15, 5), (26, 4), (37, 8), (40, 17), (35, 25), (23, 27), (12, 22)]
    for sx, sy in spokes:
        c.line(hx, hy, sx, sy, stl[4] if sx > hx else cha[3])

    # Central focal receiver plate inside dish (x=21..26, y=13..17)
    c.ellipse(23.5, 15.0, 3.4, 2.6, kur[0])
    c.ellipse(23.5, 15.0, 2.4, 1.8, stl[3])
    c.px(23, 14, cha[5])

    # --- 3-Strut Feedhorn Spike Projecting Forward-Up-Left to (16, 9) ---
    fx, fy = 16, 9
    c.line(11, 16, fx, fy, stl[4])
    c.line(23, 5, fx, fy, ibu[6])
    c.line(31, 22, fx, fy, cha[4])
    # Feedhorn canister & glowing red/amber signal beacon tip
    c.rect(fx - 2, fy - 2, fx + 2, fy + 2, kur[0])
    c.rect(fx - 1, fy - 1, fx + 1, fy + 1, cha[5])
    c.px(fx - 1, fy - 1, aka[7])
    c.px(fx, fy - 2, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-frt-gat — 64x48px (4x3, Class A)
# 함석판 요새 바리케이드 문 — Heavy sliding corrugated-iron fort gate reinforced with welded rebar.
# ---------------------------------------------------------------------------
def make_frt_gat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    con = R["concrete"]

    # Ground contact shadow + heavy sliding floor rail track across width
    c.rect(2, 43, 61, 45, ink[0])
    c.rect(3, 42, 60, 44, kur[0])
    c.hline(4, 59, 42, stl[4])  # steel ground slide rail catchlight
    c.hline(4, 59, 43, cha[2])

    # --- Overhead Sliding Track Gantry Beam (x=8..55, y=6..11) — clear 3/4 top flange! ---
    c.rect(8, 6, 55, 11, kur[0])
    c.rect(9, 7, 54, 8, stl[4])  # 3/4 horizontal top plane of gantry I-beam
    c.hline(9, 54, 7, ibu[6])
    c.hline(9, 54, 9, stl[2])
    c.hline(9, 54, 10, cha[3])

    # --- Massive Flanking Scrap-Steel & Concrete Gateposts (Left x=2..11, Right x=52..61) ---
    for px0 in (2, 52):
        # 3/4 Top Cap Plate of Gatepost (y=5..10)
        c.rect(px0, 5, px0 + 9, 44, kur[0])
        c.rect(px0 + 1, 6, px0 + 8, 9, stl[4])
        c.hline(px0 + 1, px0 + 8, 6, ibu[6])
        c.px(px0 + 2, 7, cha[4])
        c.px(px0 + 7, 8, stl[2])
        c.hline(px0 + 1, px0 + 8, 10, ibu[5])  # crisp top-to-front edge
        c.hline(px0 + 1, px0 + 8, 11, kur[0])
        # Front Vertical Column of Post (y=12..43): Concrete core armored in bolted steel & hazard stripes
        c.rect(px0 + 1, 12, px0 + 8, 43, con[2])
        c.vline(px0 + 1, 12, 43, stl[4])
        c.vline(px0 + 8, 12, 43, stl[1])
        # Diagonal black/amber warning stripes plate at mid-height (y=21..29)
        c.rect(px0 + 1, 21, px0 + 8, 29, kur[0])
        for sy in range(22, 29):
            for sx in range(px0 + 2, px0 + 8):
                col = cha[6] if ((sx + sy) // 2) % 2 == 0 else kur[1]
                c.px(sx, sy, col)
        # Welded steel base boot (y=37..43)
        c.rect(px0 + 1, 37, px0 + 8, 43, cha[2])
        c.hline(px0 + 1, px0 + 8, 37, cha[4])
        c.px(px0 + 2, 39, ibu[5])
        c.px(px0 + 7, 39, ibu[4])

    # --- Jagged Welded Rebar Anti-Climb Spikes Along Top of Gate (y=2..9, x=13..50) ---
    for sx in range(14, 50, 4):
        sh = 2 if (sx % 8 == 2) else 3
        c.vline(sx, sh, 9, kur[0])
        c.vline(sx + 1, sh + 1, 9, cha[4] if sx % 3 == 0 else stl[4])
        c.px(sx, sh, ibu[6])
    # Coiled rusty barbed wire strand woven through spikes
    for wx in range(13, 50, 2):
        wy = 5 + (wx % 3)
        c.px(wx, wy, cha[3])
        if wx % 4 == 1:
            c.px(wx, wy - 1, ibu[5])

    # --- Heavy Sliding Corrugated-Iron Gate Leaf (x=11..52, y=9..42) ---
    c.rect(11, 9, 52, 42, kur[0])
    # 3/4 Top Box-Frame Thickness of Sliding Gate (y=10..12, x=12..51)
    c.rect(12, 10, 51, 12, stl[3])
    c.hline(12, 51, 10, ibu[6])
    # Two sliding trolley rollers hanging from overhead gantry beam (x=17..20, x=43..46)
    for rx in (17, 43):
        c.rect(rx, 7, rx + 3, 11, kur[0])
        c.rect(rx + 1, 8, rx + 2, 10, cha[5])

    # Corrugated Iron Sheets Filling Gate Leaf (x=13..50, y=13..40)
    for gx in range(13, 51):
        rib = (gx - 13) % 3
        # Left sheet galvanized steel, right sheet oxidized dark rust-iron
        if gx < 33:
            col = ibu[5] if rib == 0 else (stl[3] if rib == 1 else stl[1])
        else:
            col = ibu[4] if rib == 0 else (stl[2] if rib == 1 else kur[2])
        c.vline(gx, 13, 40, col)
    # Horizontal mid-seam between upper and lower corrugated panels (y=26..27)
    c.hline(13, 50, 26, kur[0])
    c.hline(13, 50, 27, ibu[5])

    # Patched Rusted Steel Armor Plates & Red Keep-Out Stencil Marks
    c.rect(15, 16, 25, 24, cha[2])
    c.frame(15, 16, 25, 24, kur[0])
    c.hline(16, 24, 17, cha[4])
    # Stenciled red hazard cross / skull mark on center-right
    c.rect(35, 16, 46, 24, red[1])
    c.frame(35, 16, 46, 24, kur[0])
    c.hline(37, 44, 18, yel[4])
    c.hline(38, 43, 20, red[4])
    c.px(39, 19, yel[5])
    c.px(42, 19, yel[5])
    # Lower rust splash & bullet dents
    c.rect(26, 30, 38, 38, cha[3])
    c.hline(27, 37, 30, cha[5])
    for dx, dy in ((19, 33), (22, 36), (43, 32), (46, 35)):
        c.px(dx, dy, kur[0])
        c.px(dx + 1, dy, ibu[6])

    # Welded Rebar Diagonal X-Bracing & Perimeter Angle Frame Over Corrugated Sheets
    c.line(13, 13, 50, 40, kur[0])
    c.line(13, 14, 49, 40, cha[4])
    c.line(50, 13, 13, 40, kur[0])
    c.line(50, 14, 14, 40, cha[5])
    # Heavy horizontal slide-latch bar on left side (x=9..21, y=25..28)
    c.rect(9, 25, 21, 28, kur[0])
    c.hline(10, 20, 26, ibu[6])
    c.hline(10, 20, 27, stl[3])
    # Bottom caster wheels riding on ground rail (x=16..19, x=44..47, y=40..43)
    for wx in (16, 44):
        c.rect(wx, 40, wx + 3, 43, kur[0])
        c.rect(wx + 1, 41, wx + 2, 42, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-frt-lgt — 32x48px (2x3, Class A)
# 서치라이트 투광기 기둥 — Salvaged floodlight tower powered by a strapped car battery.
# ---------------------------------------------------------------------------
def make_frt_lgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 13.0, 2.5, ink[0])

    # --- Welded Angle-Iron Skid Base & Tripod Outriggers (y=35..45, x=3..28) ---
    # Rear outrigger leg (3/4 depth)
    c.line(12, 34, 6, 40, kur[0])
    c.line(12, 35, 7, 40, stl[2])
    # Skid base rails (x=4..28, y=41..44)
    c.rect(4, 41, 28, 44, kur[0])
    c.hline(5, 27, 41, stl[4])
    c.hline(5, 27, 42, cha[3])
    c.hline(5, 27, 43, stl[1])
    # Diagonal mast gusset struts (x=5..19, y=32..41)
    c.line(11, 32, 5, 41, kur[0])
    c.line(11, 33, 6, 41, stl[4])
    c.line(14, 33, 19, 41, kur[0])
    c.line(14, 34, 18, 41, cha[4])

    # --- Telescoping Rusted Steel Pipe Mast (x=11..14, y=13..42) ---
    c.rect(11, 13, 14, 42, kur[0])
    c.vline(12, 13, 41, ibu[5])
    c.vline(13, 13, 41, stl[2])
    # Locking collar & hand-winch crank box at mid-mast (y=25..29)
    c.rect(9, 25, 16, 29, kur[0])
    c.rect(10, 26, 15, 28, cha[4])
    c.px(10, 26, cha[6])
    c.hline(7, 9, 27, ibu[5])  # crank handle
    c.px(7, 28, red[3])

    # --- Strapped Salvaged Car Battery on Right Skid Base (x=15..27, y=33..42) ---
    c.rect(15, 33, 27, 42, kur[0])
    # 3/4 Battery Top Lid (y=34..36, x=16..26) with + red and - blue terminal posts!
    c.rect(16, 34, 26, 36, kur[2])
    c.hline(16, 26, 34, stl[3])
    c.rect(17, 34, 18, 35, red[4])   # + positive clamp
    c.rect(24, 34, 25, 35, blu[4])   # - negative clamp
    c.px(20, 35, yel[4])  # cell caps
    c.px(22, 35, yel[4])
    # Battery Front Case (y=37..41) + Yellow Ratchet Strap holding it tight
    c.rect(16, 37, 26, 41, kur[1])
    c.rect(17, 38, 25, 40, red[2])  # battery brand label
    c.hline(18, 23, 39, wht[5])
    # Vertical yellow tie-down strap wrapping over top & front
    c.vline(21, 34, 42, cha[6])
    c.px(21, 38, ibu[6])  # metal buckle

    # Heavy red & dark jumper power cables spiraling up the mast to floodlights!
    for cy_w in range(15, 34, 4):
        c.line(18 if cy_w == 31 else 14, cy_w + 3, 11, cy_w, red[3])
        c.px(14, cy_w + 1, kur[1])

    # --- Crossbar Yoke & Twin Salvaged Stadium Floodlights (y=2..14, x=3..28) ---
    # Horizontal mounting yoke bar (y=12..14, x=5..26)
    c.rect(5, 12, 26, 14, kur[0])
    c.hline(6, 25, 12, ibu[5])
    c.hline(6, 25, 13, stl[2])

    # Left & Right 3/4 Drum Floodlights (angled forward-down-left for top + lens plane!)
    for lx0 in (3, 16):
        # Outer drum housing (12x10: x=lx0..lx0+11, y=2..11)
        c.rect(lx0, 2, lx0 + 11, 11, kur[0])
        # Rear/Top 3/4 Barrel Hood (y=3..5) showing rusted steel housing depth
        c.rect(lx0 + 1, 3, lx0 + 10, 5, stl[3])
        c.hline(lx0 + 2, lx0 + 9, 3, ibu[6])
        c.px(lx0 + 8, 4, cha[4])  # rust spot on hood
        # Glowing Floodlight Lens & Wire Guard Cage (y=5..10, x=lx0+1..lx0+9)
        c.rect(lx0 + 1, 5, lx0 + 9, 10, gls[4])
        c.rect(lx0 + 2, 6, lx0 + 8, 9, gls[6])
        c.rect(lx0 + 3, 6, lx0 + 7, 8, wht[6])
        c.px(lx0 + 5, 7, cha[7])  # warm halogen bulb core
        c.px(lx0 + 4, 8, aka[7])
        # Protective wire guard crossbars across lens + shaded right cheek
        c.vline(lx0 + 5, 5, 10, stl[2])
        c.hline(lx0 + 1, lx0 + 9, 8, stl[3])
        c.vline(lx0 + 10, 4, 10, cha[2])  # 3/4 right barrel side

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-frt-amm — 48x32px (3x2, Class C)
# 군용 탄약 상자 더미 — Stacked olive-drab steel ammo boxes and stenciled wooden supply crates.
# ---------------------------------------------------------------------------
def make_frt_amm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    mid = R["midori"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(24.0, 28.8, 21.5, 2.4, ink[0])

    # --- Weathered Wooden Pallet Skid Base (x=3..44, y=25..29) ---
    c.rect(3, 25, 44, 29, dwd[0])
    c.hline(4, 43, 25, ced[4])
    c.hline(4, 43, 26, wod[3])
    # Pallet fork slots in dark shadow
    for sx in (9, 25, 36):
        c.rect(sx, 27, sx + 5, 28, ink[0])
    for bx in (4, 16, 32, 41):
        c.rect(bx, 27, bx + 2, 28, wod[2])

    # --- 1) Large Stenciled Wooden Military Supply Crate (back-left: x=4..29, y=3..25) ---
    c.rect(4, 3, 29, 25, dwd[0])
    # 3/4 Top Plank Lid (y=4..10, x=5..28)
    c.rect(5, 4, 28, 10, flw[3])
    c.hline(5, 28, 4, ced[5])
    c.hline(5, 28, 6, wod[2])   # plank seam
    c.hline(5, 28, 8, wod[2])   # plank seam
    c.hline(5, 28, 10, ced[5])  # crisp front lid bevel
    c.hline(5, 28, 11, dwd[0])
    # Front Slatted Crate Face (y=12..24, x=5..28) with frame Battens & Diagonal Brace
    c.rect(5, 12, 28, 24, wod[3])
    c.hline(6, 27, 16, dwd[2])
    c.hline(6, 27, 20, dwd[2])
    # Perimeter frame battens + diagonal crate brace
    c.rect(5, 12, 7, 24, flw[3])
    c.rect(26, 12, 28, 24, wod[2])
    c.line(8, 23, 25, 13, flw[3])
    c.line(8, 24, 25, 14, wod[2])
    # Bolted steel corner brackets
    for cx0, cy0 in ((5, 4), (26, 4), (5, 12), (26, 12), (5, 22), (26, 22)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, stl[2])
        c.px(cx0, cy0, ibu[5])
    # Stenciled red/yellow ordnance markings on top & front
    c.hline(10, 17, 7, yel[4])
    c.px(19, 7, red[3])
    c.px(20, 7, red[3])

    # --- 2) Stacked Olive-Drab .50 Cal Steel Ammo Cans on Right (x=26..44, y=7..26) ---
    # Lower double-wide olive ammo chest (x=27..44, y=16..26)
    c.rect(27, 16, 44, 26, kur[0])
    c.rect(28, 17, 43, 19, mid[4])  # 3/4 lid top
    c.hline(28, 43, 17, mid[5])
    c.rect(28, 20, 43, 25, mid[2])  # front face
    c.vline(35, 20, 25, kur[0])     # twin can divider
    for lx in (31, 39):
        c.rect(lx, 20, lx + 1, 22, ibu[5])  # front cam latches
    c.hline(29, 33, 24, yel[4])     # yellow military stencil
    c.hline(37, 41, 24, yel[4])

    # Upper angled/offset olive-drab steel ammo box (x=28..42, y=7..17)
    c.rect(28, 7, 42, 17, kur[0])
    # 3/4 Top Lid with embossed rib & wire carry handle
    c.rect(29, 8, 41, 11, mid[4])
    c.hline(29, 41, 8, mid[6])
    c.rect(33, 9, 37, 10, ibu[5])   # flat wire handle on top
    c.hline(29, 41, 11, mid[5])
    c.hline(29, 41, 12, kur[0])
    # Front face with latch & yellow `.50 CAL` pixel stencil
    c.rect(29, 13, 41, 16, mid[3])
    c.rect(30, 12, 31, 14, cha[5])  # rusted clasp
    c.hline(33, 39, 14, yel[5])
    c.px(34, 15, yel[4])
    c.px(37, 15, yel[4])

    # --- 3) Foreground Rusted Ordnance Box & Gleaming Brass Bullet Belt (x=7..24, y=15..27) ---
    c.rect(7, 15, 24, 27, kur[0])
    # 3/4 Top Lid (y=16..19)
    c.rect(8, 16, 23, 19, mid[3])
    c.hline(8, 23, 16, mid[5])
    c.rect(13, 17, 18, 18, stl[4])  # top handle
    c.hline(8, 23, 20, kur[0])
    # Front body with rust wear & red explosive diamond sticker
    c.rect(8, 21, 23, 26, mid[2])
    c.rect(8, 23, 12, 26, cha[3])   # rusted bottom-left corner
    c.rect(19, 22, 21, 24, red[3])  # red hazard diamond
    c.px(20, 23, yel[5])
    c.hline(11, 16, 23, yel[4])     # yellow stencil

    # Linked brass cartridge belt draping out across the crate top -> front (x=19..27, y=11..19)
    for step in range(7):
        bx = 20 + step
        by = 11 + step
        c.hline(bx, bx + 2, by, cha[6])
        c.px(bx, by, cha[7])        # brass casing glint
        c.px(bx + 2, by, cha[4])    # copper bullet tip

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-frt-gun — 64x32px (4x2, Class B)
# 총기 정비 작업대 — Steel workbench with vise grip, rifle parts, oil can, and cleaning rods.
# ---------------------------------------------------------------------------
def make_frt_gun() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    mid = R["midori"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(31.5, 29.0, 29.0, 2.2, ink[0])

    # --- Heavy Steel & Oil-Stained Plank Workbench (x=3..60, y=8..29) ---
    # Lower steel undershelf between legs (x=6..57, y=23..27)
    c.rect(6, 23, 57, 27, kur[0])
    c.rect(7, 24, 56, 26, stl[1])
    c.hline(7, 56, 24, stl[3])
    # Spare olive ammo box & rusted parts tray sitting on lower shelf
    c.rect(11, 21, 20, 26, kur[0])
    c.rect(12, 22, 19, 25, mid[3])
    c.hline(13, 17, 23, yel[4])
    c.rect(38, 22, 49, 26, kur[0])
    c.rect(39, 23, 48, 25, cha[3])
    c.hline(40, 47, 23, cha[5])

    # 4 Welded Angle-Iron Legs (front legs x=4..7 & x=56..59; inner/back leg hints)
    for lx in (4, 56):
        c.rect(lx, 19, lx + 3, 29, kur[0])
        c.vline(lx + 1, 20, 28, stl[4])
        c.vline(lx + 2, 20, 28, cha[3])
    # Center support leg
    c.rect(30, 20, 33, 29, kur[0])
    c.vline(31, 20, 28, stl[3])

    # 3/4 Top Plank & Steel-Trimmed Workbench Surface (x=3..60, y=8..20)
    c.rect(3, 8, 60, 20, kur[0])
    # Low steel back-stop lip along rear edge of bench (y=7..9)
    c.rect(4, 7, 59, 9, kur[0])
    c.hline(5, 58, 8, ibu[5])
    # Heavy butcher-block / oil-stained timber tabletop (y=9..18, x=4..59)
    c.rect(4, 9, 59, 18, wod[3])
    c.hline(4, 59, 9, flw[4])
    for py in (12, 15):
        c.hline(5, 58, py, wod[2])
    # Dark grease stain under rifle disassembly zone
    c.ellipse(29.0, 14.0, 9.5, 3.0, wod[1])
    # Steel front apron rail (y=19..20)
    c.hline(4, 59, 19, stl[4])
    c.hline(4, 59, 20, kur[0])

    # --- 1) Heavy Blue-Steel Bench Vise Clamped on Front-Left Corner (x=6..15, y=5..21) ---
    c.rect(6, 6, 14, 18, kur[0])
    # Parallel steel jaws at top (y=6..9)
    c.rect(7, 6, 13, 8, ibu[6])
    c.hline(7, 13, 9, kur[0])  # jaw gap
    # Blue-enamel cast-iron vise body (y=10..16)
    c.rect(7, 10, 13, 16, blu[2])
    c.hline(7, 12, 10, blu[4])
    c.vline(7, 10, 15, blu[3])
    # Front vise lead-screw & T-bar handle dangling in front of bench apron (y=17..22)
    c.rect(9, 16, 11, 20, ibu[5])
    c.hline(6, 14, 21, ibu[6])
    c.hline(6, 14, 22, kur[0])

    # --- 2) Disassembled Rifle Receiver, Wooden Stock & Barrel on Oily Shop Rag (x=17..43) ---
    # Pale dirty shop rag spread under parts (x=18..39, y=10..17)
    c.rect(18, 10, 38, 17, yel[2])
    c.rect(19, 11, 37, 16, yel[3])
    c.px(26, 14, kur[2])  # oil smudge on rag
    c.px(31, 13, kur[2])

    # Detached Walnut Rifle Buttstock (x=18..25, y=12..16)
    c.rect(18, 13, 23, 16, dwd[0])
    c.rect(19, 13, 22, 15, cha[3])
    c.hline(19, 24, 13, cha[5])
    c.px(24, 13, cha[4])

    # Steel Bolt-Action / Semi-Auto Receiver & Detached Curved Magazine (x=25..34, y=10..16)
    c.rect(25, 11, 33, 13, kur[0])
    c.hline(26, 32, 11, ibu[6])
    c.hline(26, 32, 12, stl[3])
    # Detached box magazine below receiver
    c.rect(27, 15, 31, 17, kur[0])
    c.hline(28, 30, 16, stl[4])
    c.px(31, 16, cha[6])  # visible brass round in mag lip!

    # Long Rifled Steel Barrel & Front Sight laid diagonally/horizontally (x=31..43, y=9..12)
    c.hline(31, 43, 10, kur[0])
    c.hline(31, 43, 11, ibu[6])
    c.px(43, 10, ibu[5])  # front sight post

    # --- 3) Red Oil Can, Brass Cartridges, Screwdriver & Cleaning Rods (x=44..58) ---
    # Red-orange trigger oil can with long brass spout (x=45..50, y=5..13)
    c.rect(45, 8, 49, 13, kur[0])
    c.rect(46, 9, 48, 12, red[3])
    c.px(46, 9, red[4])
    c.line(47, 8, 44, 5, cha[6])  # long angled brass oil spout

    # Scattered gleaming brass cartridges & small parts tin (x=51..57, y=9..13)
    c.rect(51, 9, 57, 13, kur[0])
    c.rect(52, 10, 56, 12, stl[2])
    c.px(53, 11, cha[7])
    c.px(55, 11, cha[6])
    c.px(45, 15, cha[7])
    c.px(47, 15, cha[6])

    # Long brass cleaning rod with red T-handle + screwdriver (x=39..57, y=16..17)
    c.hline(40, 54, 16, cha[6])
    c.rect(55, 15, 57, 17, red[3])  # T-handle
    c.px(39, 16, wht[6])            # cotton cleaning patch tip!
    # Screwdriver above rod
    c.hline(49, 53, 14, ibu[5])
    c.rect(54, 14, 56, 14, cha[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-frt-map — 48x32px (3x2, Class B)
# 황무지 작전 지도 탁자 — Scrap-wood table covered in pinned wasteland sector map and red markers.
# ---------------------------------------------------------------------------
def make_frt_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 28.8, 21.0, 2.3, ink[0])

    # --- Scrap-Wood & Welded Pipe Tactical Table (x=3..44, y=6..29) ---
    # 4 Braced Legs + Cross Stretcher Bar (y=21..29)
    c.hline(7, 40, 25, kur[0])
    c.hline(8, 39, 24, cha[3])  # rusted rebar stretcher
    # Recessed back legs (x=9..11, x=36..38)
    for blx in (9, 36):
        c.rect(blx, 22, blx + 2, 27, dwd[0])
        c.vline(blx + 1, 22, 26, wod[1])
    # Foreground sturdy corner legs (x=4..7, x=40..43)
    for lx in (4, 40):
        c.rect(lx, 21, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 21, 28, wod[4])
        c.vline(lx + 2, 21, 28, wod[2])
        c.hline(lx, lx + 3, 27, stl[3])  # steel cuff

    # 3/4 Patched Scrap-Plank Tabletop (x=3..44, y=6..21)
    c.rect(3, 6, 44, 21, dwd[0])
    c.rect(4, 7, 43, 19, wod[3])
    c.hline(4, 43, 7, flw[4])
    c.vline(4, 7, 19, flw[4])
    # Plank seams & riveted scrap-iron corner reinforcement plates
    c.hline(5, 42, 11, wod[2])
    c.hline(5, 42, 15, wod[2])
    for cx0, cy0 in ((4, 7), (40, 7), (4, 17), (40, 17)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, stl[3])
        c.px(cx0 + 1, cy0 + 1, ibu[6])
    # Front plank thickness apron (y=20..21)
    c.hline(4, 43, 19, ced[4])
    c.hline(4, 43, 20, wod[2])
    c.hline(4, 43, 21, dwd[0])

    # --- Pinned Wasteland Sector Map Spread Across Center (x=9..38, y=7..18) ---
    # Dark paper edge shadow
    c.rect(9, 8, 38, 18, dwd[1])
    # Sun-faded parchment/blueprint map sheet with slightly curled bottom-right corner
    c.rect(10, 8, 37, 17, yel[4])
    c.hline(10, 36, 8, yel[5])
    c.vline(10, 8, 17, yel[5])
    c.px(37, 17, wod[3])  # curled dog-ear corner
    c.px(36, 17, yel[5])

    # Drawn Wasteland Map Features: grid lines, dry riverbed/highway, crater contour
    for gx in (16, 23, 30):
        c.vline(gx, 9, 16, yel[3])
    c.hline(11, 36, 12, yel[3])
    # Ruined highway / toxic river line across map
    c.line(11, 15, 22, 11, gls[3])
    c.line(22, 11, 35, 14, gls[3])
    # Olive safe-zone perimeter circle on left sector
    c.frame(12, 10, 16, 13, mid[3])

    # Red Tactical Markers, Danger X's & Pinned Route Thread!
    # Red route line connecting fort to raid target
    c.line(14, 11, 27, 13, red[3])
    # 3 Standing Red Push-Pin / Sector Pawns casting tiny 1px shadows
    for px_m, py_m in ((14, 10), (21, 14), (28, 12)):
        c.px(px_m + 1, py_m + 1, dwd[1])
        c.px(px_m, py_m, red[3])
        c.px(px_m, py_m - 1, red[4])
    # Big red X hazard marker on eastern sector (x=31..33, y=10..12)
    c.line(31, 10, 33, 12, red[3])
    c.line(33, 10, 31, 12, red[3])

    # --- Flanking Tactical Props on Table Corners ---
    # Left: Handheld military walkie-talkie with stub antenna (x=5..8, y=10..16)
    c.vline(6, 7, 10, kur[0])
    c.rect(5, 10, 8, 16, kur[0])
    c.rect(6, 11, 7, 15, mid[2])
    c.px(6, 12, grn[4])  # glowing green RX light

    # Right: Brass compass weight & glowing amber hurricane lantern / tin mug (x=38..42)
    c.rect(34, 14, 36, 16, cha[5])  # brass compass on map corner
    c.px(35, 15, wht[6])
    # Small oil lamp weight on top-right corner (x=39..42, y=8..14)
    c.rect(39, 9, 42, 14, kur[0])
    c.rect(40, 10, 41, 12, aka[7])
    c.px(40, 9, cha[5])
    c.px(40, 13, cha[4])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-frt-tur — 32x32px (2x2, Class C)
# 수동 기관총 거치대 — Sandbagged steel tripod mount holding a salvaged heavy machine gun.
# ---------------------------------------------------------------------------
def make_frt_tur() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    sol = R["soil"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 14.0, 2.5, ink[0])

    # --- Curved Crescent Emplacement of Stacked Dusty Sandbags (y=15..29, x=2..29) ---
    def draw_sandbag(x0: int, y0: int, w: int, h: int) -> None:
        c.rect(x0, y0, x0 + w - 1, y0 + h - 1, sol[0])
        # 3/4 rounded burlap pillow top
        c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, yel[2])
        c.hline(x0 + 1, x0 + w - 3, y0 + 1, yel[4])
        c.hline(x0 + 2, x0 + w - 3, y0 + 2, yel[3])
        c.hline(x0 + 1, x0 + w - 2, y0 + h - 2, sol[2])
        # Tied sack neck stitch on one end
        c.px(x0 + 1, y0 + h // 2, sol[1])

    # Bottom tier of sandbags (3 bags forming crescent)
    draw_sandbag(2, 22, 10, 6)
    draw_sandbag(20, 22, 10, 6)
    draw_sandbag(10, 24, 12, 6)
    # Upper tier of sandbags (left, right, front parapet)
    draw_sandbag(3, 18, 9, 5)
    draw_sandbag(20, 18, 9, 5)
    draw_sandbag(9, 20, 13, 5)

    # --- Bolted Steel Pintle Tripod Behind / Within Sandbag Ring (y=13..27) ---
    c.line(16, 15, 11, 25, kur[0])
    c.line(16, 16, 12, 25, stl[3])
    c.line(18, 15, 25, 26, kur[0])
    c.line(18, 16, 24, 26, cha[4])  # trailing tripod leg
    c.rect(15, 13, 19, 19, kur[0])
    c.rect(16, 14, 18, 18, stl[3])  # pintle swivel post

    # --- Side Olive-Drab Ammo Box & Feeding Brass Cartridge Belt (x=13..21, y=13..20) ---
    c.rect(11, 14, 17, 20, kur[0])
    c.rect(12, 15, 16, 16, mid[5])  # 3/4 box lid
    c.rect(12, 17, 16, 19, mid[3])
    c.px(14, 18, yel[4])
    # Gleaming brass bullet belt curving up into receiver feed tray
    for by in range(11, 16):
        c.hline(13, 15, by, cha[6] if by % 2 == 0 else cha[7])
        c.px(12, by, cha[4])

    # --- Salvaged Heavy .50 Cal Machine Gun (3/4 Top-Down Aiming Forward-Left: x=1..27, y=3..15) ---
    # Perforated air-cooled barrel & heavy barrel jacket projecting to upper-left (x=1..12, y=4..9)
    c.line(2, 5, 12, 8, kur[0])
    c.line(2, 6, 12, 9, ibu[6])
    c.line(3, 7, 12, 10, stl[2])
    # Slotted cooling jacket (x=7..12, y=6..10)
    c.rect(7, 6, 12, 10, kur[0])
    c.hline(8, 11, 7, ibu[5])
    c.px(9, 8, kur[0])
    c.px(11, 8, kur[0])
    # Flared muzzle brake at (1..3, 4..7)
    c.rect(1, 4, 3, 7, kur[0])
    c.px(2, 5, ibu[6])
    c.px(2, 6, stl[3])

    # Boxy Heavy Receiver Block (x=12..23, y=6..14) — distinct 3/4 top feed-cover + side face!
    c.rect(12, 6, 23, 14, kur[0])
    # 3/4 Top Feed Cover Plane (y=7..9, x=13..22)
    c.rect(13, 7, 22, 9, stl[4])
    c.hline(13, 22, 7, ibu[6])
    c.px(14, 6, ibu[5])  # flip-up iron rear/front sight
    c.px(21, 6, ibu[6])
    # Side Receiver Plate (y=10..13, x=13..22) with charging handle & rust patina
    c.rect(13, 10, 22, 13, stl[2])
    c.hline(13, 22, 10, stl[3])
    c.rect(17, 11, 19, 12, cha[4])  # rusted bolt patch
    c.px(15, 11, red[3])            # red fire-Warning mark
    c.hline(18, 21, 13, ibu[5])     # cocking handle knob

    # Twin Rear Spade Grips & Butterfly Trigger (x=23..27, y=8..14)
    c.rect(23, 8, 27, 14, kur[0])
    c.vline(24, 9, 13, stl[4])
    c.vline(26, 9, 13, cha[4])  # wood/leather wrapped spade handles
    c.px(25, 11, red[4])        # thumb butterfly trigger!

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-frt-grt — 48x32px (3x2, Class D, decal=True)
# 녹슨 철제 바닥 그레이팅 — Flat diamond-plate rusted steel floor grating decal.
# ---------------------------------------------------------------------------
def make_frt_grt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Flat industrial floor plate silhouette with chamfered/notched corners (no drop shadow!)
    c.rect(2, 3, 45, 28, kur[1])
    c.rect(3, 2, 44, 29, kur[1])
    # Chamfered weathered notches on edges so it blends naturally onto bunker/fort floors
    for nx, ny in ((2, 3), (45, 3), (2, 28), (45, 28)):
        c.px(nx, ny, None)

    # Outer Rusted Angle-Iron Floor Frame (x=3..44, y=3..28)
    c.frame(3, 3, 44, 28, stl[2])
    c.hline(4, 43, 3, stl[4])   # subtle top-left flush bevel
    c.vline(3, 4, 27, stl[3])
    c.hline(4, 43, 28, kur[2])
    c.vline(44, 4, 27, kur[2])

    # Subdivide into 3 bolted floor panels:
    # Left panel (x=4..16): Diamond-tread steel plate
    # Center panel (x=18..29): Slotted drainage bar grating over dark sump pit
    # Right panel (x=31..43): Rusted diamond-tread plate with faded hazard stripe edge
    c.vline(17, 3, 28, kur[1])
    c.vline(30, 3, 28, kur[1])

    # --- Left & Right Diamond-Plate Steel Panels ---
    for px0, px1 in ((4, 16), (31, 43)):
        c.rect(px0, 4, px1, 27, stl[2])
        c.hline(px0, px1, 4, stl[3])
        # Oxidized rust patches blended flat into the steel plate
        for y in range(5, 27):
            for x in range(px0, px1 + 1):
                hval = (x * 11 + y * 7) % 23
                if hval < 4:
                    c.px(x, y, cha[3])
                elif hval == 4:
                    c.px(x, y, cha[2])
                elif hval > 19:
                    c.px(x, y, stl[1])
        # Crisp staggered diamond-plate tread lugs (every 4px grid)
        for ty in range(6, 26, 3):
            offset = 2 if ((ty // 3) % 2 == 1) else 0
            for tx in range(px0 + 1 + offset, px1, 4):
                is_rusty = c.buf[ty, tx, 0] > c.buf[ty, tx, 2]
                c.px(tx, ty, cha[4] if is_rusty else ibu[4])
                c.px(tx + 1, ty, kur[2])

    # Worn faded yellow/dark safety stripe along top rim of right plate (y=4..6, x=31..43)
    for sx in range(31, 44):
        c.px(sx, 5, yel[2] if (sx // 2) % 2 == 0 else kur[2])
        c.px(sx, 6, yel[1] if ((sx + 1) // 2) % 2 == 0 else kur[2])

    # --- Center Slotted Drainage Grating Panel (x=18..29, y=4..27) ---
    c.rect(18, 4, 29, 27, kur[0])  # dark sump recess below grate bars
    c.frame(18, 4, 29, 27, stl[2])
    # Horizontal bearing bars every 3px + vertical cross-rods
    for gy in range(6, 27, 3):
        for gx in range(19, 29):
            r_bar = ((gx + gy) % 7 == 0)
            c.px(gx, gy, cha[3] if r_bar else stl[3])
    for vx in (21, 26):
        for vy in range(5, 27):
            if vy % 3 != 0:
                c.px(vx, vy, kur[2])

    # Flush corner hex bolts on all 3 floor panels
    for bx in (5, 15, 19, 28, 32, 42):
        for by in (5, 26):
            c.px(bx, by, ibu[4])
            c.px(bx + 1, by, kur[1])

    # Extra rust stain ring around center drain lip
    c.px(16, 14, cha[3])
    c.px(16, 15, aka[3])
    c.px(31, 18, cha[3])
    c.px(31, 19, cha[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-frt-twr", 3, 4, "Class A", make_frt_twr),
    ("wl-w01-frt-rad", 4, 2, "Class B", make_frt_rad),
    ("wl-w01-frt-dsh", 3, 3, "Class A", make_frt_dsh),
    ("wl-w01-frt-gat", 4, 3, "Class A", make_frt_gat),
    ("wl-w01-frt-lgt", 2, 3, "Class A", make_frt_lgt),
    ("wl-w01-frt-amm", 3, 2, "Class C", make_frt_amm),
    ("wl-w01-frt-gun", 4, 2, "Class B", make_frt_gun),
    ("wl-w01-frt-map", 3, 2, "Class B", make_frt_map),
    ("wl-w01-frt-tur", 2, 2, "Class C", make_frt_tur),
    ("wl-w01-frt-grt", 3, 2, "Class D (decal)", make_frt_grt),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b01 Scrap Fort, Radio Control & Watchtower (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(65, 72, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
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
            fill=(36, 43, 52, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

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
