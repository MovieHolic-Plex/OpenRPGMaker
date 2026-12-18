#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b02.

Slug: hg01_association_guild_hq / Batch: hg01_b02
Title: S급 길드 본부·레이드 브리핑실 (10)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-gld-map (4x3 = 64x48, Class A)
# High-tech dark steel war-room table projecting a glowing cyan dungeon wireframe.
# ---------------------------------------------------------------------------
def make_gld_map() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(6, 42, 60, 45, 5, asp[0])
    c.hline(10, 56, 46, asp[1])

    # --- 1) Heavy Octagonal War-Room Pedestal Base & Core (x=9..54, y=31..44) ---
    c.chamfer_rect(9, 39, 54, 44, 4, kur[0])
    c.chamfer_rect(10, 40, 53, 42, 3, stl[3])
    c.hline(13, 50, 40, ibu[5])                   # 3/4 deck base flange
    c.hline(13, 50, 43, kur[1])
    # Sculpted dark-steel support struts & holo-reactor core (x=12..51, y=31..40)
    c.rect(12, 31, 51, 40, kur[1])
    c.rect(13, 32, 19, 39, stl[3])                # left armored strut
    c.vline(13, 32, 39, ibu[6])
    c.rect(44, 32, 50, 39, stl[2])                # right armored strut
    c.rect(20, 32, 43, 39, ink[0])                # central projector bay
    c.hline(14, 49, 34, gls[5])                   # glowing cyan power bus
    c.hline(24, 39, 34, whi[6])
    for vx in range(22, 42, 4):
        c.vline(vx, 35, 38, stl[3])

    # --- 2) Large 3/4 Octagonal Dark-Steel War-Room Table Top (x=3..60, y=14..31 -> 16px top!) ---
    c.chamfer_rect(3, 14, 60, 31, 5, kur[0])
    c.chamfer_rect(4, 15, 59, 29, 4, kur[3])      # dark brushed-titanium rim
    c.hline(9, 54, 15, kur[2])
    c.chamfer_rect(7, 16, 56, 28, 3, stl[3])      # inner bevel ring
    # Raid Commander Touchpads around rim (4 stations)
    c.rect(5, 20, 6, 24, gls[5])
    c.rect(57, 20, 58, 24, gls[4])
    c.hline(15, 22, 29, tel[5])
    c.hline(41, 48, 29, gls[5])

    # Recessed Dark-Glass Holo-Projector Well (x=9..54, y=17..27)
    c.chamfer_rect(9, 17, 54, 27, 3, ink[0])
    # Emitter perspective grid inside well
    for gx in range(15, 50, 7):
        c.vline(gx, 18, 26, nav[1])
    for gy in (20, 24):
        c.hline(11, 52, gy, nav[1])

    # Crisp 1px Front Table Bullnose Lip (y=30) & Overhang Shadow (y=31)
    c.hline(8, 55, 30, ibu[6])
    c.hline(18, 45, 30, whi[6])
    c.hline(8, 55, 31, kur[0])

    # --- 3) Glowing Cyan 3D Dungeon Wireframe Hologram Floating Above Table (y=3..24) ---
    # Vertical holo-beam shimmer columns from emitter floor
    for bx in (16, 26, 36, 46):
        c.vline(bx, 16, 23, gls[1])

    # Entry Room 1 (Left Dungeon Chamber Wireframe Cube: x=13..22, y=12..20)
    c.frame(13, 15, 21, 20, tel[4])
    c.frame(15, 11, 23, 16, gls[6])
    c.line(13, 15, 15, 11, gls[5])
    c.line(21, 15, 23, 11, gls[5])
    c.px(17, 17, whi[6])                          # Squad Alpha entry marker

    # Glowing Cyan Dungeon Corridor linking Room 1 -> Boss Citadel (x=22..32, y=13..17)
    c.hline(22, 32, 14, gls[5])
    c.hline(21, 31, 17, tel[5])
    for px_x in (24, 27, 30):
        c.px(px_x, 15, whi[6])                    # raid path waypoints

    # Tall Central Boss Chamber / Spire Wireframe (x=31..45, y=4..21)
    c.frame(31, 13, 44, 21, gls[5])               # base floor footprint
    c.frame(33, 7, 45, 14, gls[6])                # upper chamber tier
    c.line(31, 13, 33, 7, tel[5])
    c.line(44, 13, 45, 7, tel[5])
    # Stepped spire peak at top of dungeon wireframe (y=4..7)
    c.line(33, 7, 39, 3, whi[6])
    c.line(45, 7, 39, 3, gls[6])
    c.px(39, 3, whi[6])

    # Pulsing Crimson Boss Core Reticle inside Boss Chamber (x=37..40, y=11..15)
    c.rect(37, 12, 40, 14, red[4])
    c.px(38, 13, whi[6])
    c.px(39, 12, org[5])
    c.vline(38, 15, 19, red[2])                   # drop line to chamber floor

    # Right Side Sub-Vault / Treasure Room Wireframe (x=46..52, y=13..18)
    c.hline(44, 47, 16, tel[4])
    c.frame(47, 13, 52, 18, gls[5])
    c.px(49, 15, org[5])                          # mana-crystal cache marker

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-gld-dsk (4x2 = 64x32, Class B)
# Executive dark-wood and steel guildmaster desk with dual screens and nameplate.
# ---------------------------------------------------------------------------
def make_gld_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(4, 29, 61, 30, asp[0])
    c.hline(6, 59, 31, asp[1])

    # --- 1) Executive Dark-Walnut & Brushed-Steel Desk Body (x=2..61, y=9..29) ---
    c.rect(2, 9, 61, 29, dwd[0])

    # 8px deep 3/4 Rich Walnut Executive Desktop Plane (y=10..17)
    c.rect(3, 10, 60, 17, wod[3])
    c.hline(3, 60, 10, dwd[3])
    # Brushed-steel inlay end trims on desktop left & right (x=3..6, x=57..60)
    c.rect(3, 10, 6, 17, ibu[5])
    c.vline(3, 10, 17, cwh[5])
    c.rect(57, 10, 60, 17, ibu[4])
    # Subtle horizontal wood grain streaks
    c.hline(9, 22, 12, wod[4])
    c.hline(38, 53, 14, dwd[4])

    # Black leather executive blotter pad in center (x=23..40, y=12..16)
    c.rect(23, 12, 40, 16, kur[1])
    c.frame(23, 12, 40, 16, kur[3])
    c.rect(26, 13, 33, 15, whi[5])                # raid contract document
    c.px(35, 14, red[4])                          # red guild seal stamp pad

    # Golden/Brass Guildmaster Nameplate at Front-Right of Desktop (x=43..54, y=14..16)
    c.rect(43, 14, 54, 16, dwd[1])
    c.hline(44, 53, 14, org[5])
    c.hline(44, 53, 15, cha[6])
    c.px(45, 14, whi[6])

    # Crisp 1px Front Walnut & Brass Bullnose Lip (y=18) & 1px Overhang Shadow (y=19)
    c.hline(3, 60, 18, wod[5])
    c.hline(7, 56, 18, cha[6])
    c.hline(3, 60, 19, dwd[0])

    # --- 2) Front Vertical Elevation: Pedestal Drawers & Recessed Modesty Panel (y=20..28) ---
    # Left & Right Dark-Wood Drawer Pedestals framed in Brushed Steel
    for px0, px1, is_l in ((3, 16, True), (47, 60, False)):
        c.rect(px0, 20, px1, 27, dwd[3] if is_l else dwd[2])
        c.vline(px0, 20, 27, ibu[5] if is_l else stl[3])
        c.vline(px1, 20, 27, stl[3])
        c.rect(px0 + 2, 21, px1 - 2, 23, wod[2])
        c.hline(px0 + 5, px1 - 5, 22, cwh[5])     # chrome drawer pull
        c.rect(px0 + 2, 24, px1 - 2, 26, dwd[4])
        c.hline(px0 + 5, px1 - 5, 25, ibu[5])

    # Center Modesty Panel with Crimson-and-Gold S-Rank Guild Crest (x=17..46, y=20..27)
    c.rect(17, 20, 46, 27, dwd[2])
    c.hline(17, 46, 20, gls[4])                   # subtle executive cyan under-glow
    # S-Rank Guild Emblem Plaque in center
    c.rect(28, 21, 35, 26, red[2])
    c.frame(28, 21, 35, 26, org[4])
    c.rect(30, 22, 33, 25, org[5])
    c.vline(31, 22, 25, whi[6])

    # Brushed-Steel Plinth Rails (y=28)
    c.hline(3, 16, 28, ibu[5])
    c.hline(47, 60, 28, ibu[4])
    c.hline(17, 46, 28, dwd[1])

    # --- 3) Dual Slim Executive Monitors on Rear-Left/Center (Class B: 1-2px slim bezel!) ---
    for sx0, sx1, is_l in ((9, 23, True), (25, 39, False)):
        c.rect(sx0 + 6, 11, sx0 + 8, 12, ibu[5])  # monitor stand neck
        c.rect(sx0, 3, sx1, 10, kur[0])
        c.hline(sx0 + 1, sx1 - 1, 3, ibu[6])      # slim 1px brushed-metal top bezel
        c.rect(sx0 + 1, 4, sx1 - 1, 9, ink[0])
        if is_l:
            # Guild financial & mana-stone yield chart
            c.line(sx0 + 2, 8, sx0 + 6, 6, tel[5])
            c.line(sx0 + 6, 6, sx0 + 11, 5, whi[6])
            c.hline(sx0 + 2, sx1 - 2, 9, gls[3])
        else:
            # Active raid roster & S-rank alert
            c.hline(sx0 + 2, sx1 - 3, 5, gls[6])
            c.hline(sx0 + 2, sx1 - 4, 7, tel[4])
            c.rect(sx1 - 4, 7, sx1 - 2, 8, org[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-gld-scr (4x3 = 64x48, Class A)
# Wide wall-mounted tactical display panel showing raid squad schematics.
# ---------------------------------------------------------------------------
def make_gld_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    fol = R["foliage"]
    ink = R["ink"]

    # Upper Wall-Mount Structural Clamps (no floor shadow — wall-mounted tactical display)
    for mx0 in (10, 47):
        c.rect(mx0, 1, mx0 + 6, 3, kur[1])
        c.hline(mx0 + 1, mx0 + 5, 2, ibu[6])

    # Subtle 1px wall cast shadow right under bottom chassis (y=44)
    c.hline(4, 60, 44, kur[0])

    # --- 1) Wide Armored Tactical Wall Screen Chassis (x=2..61, y=4..43) ---
    c.chamfer_rect(2, 4, 61, 43, 2, kur[0])

    # 5px deep 3/4 Top Beveled Hood Plane (y=5..9)
    c.rect(3, 5, 60, 8, ibu[5])
    c.hline(4, 59, 5, stl[3])
    c.rect(3, 5, 11, 8, kur[3])
    c.rect(52, 5, 60, 8, kur[3])
    c.hline(24, 39, 6, red[4])                    # tactical raid live-status bar
    c.hline(3, 60, 9, whi[6])                     # crisp 1px front hood lip
    c.hline(3, 60, 10, ink[0])

    # Side bezels (x=3..4, x=59..60)
    c.rect(3, 10, 4, 41, stl[4])
    c.vline(3, 10, 41, cwh[5])
    c.rect(59, 10, 60, 41, stl[2])

    # --- 2) Raid Squad Schematics Screen Interior (x=5..58, y=11..39) ---
    c.rect(5, 11, 58, 39, ink[0])
    # Top Banner: "RAID OP: RED GATE // SQUAD ALPHA"
    c.rect(6, 12, 57, 14, nav[1])
    c.hline(8, 22, 13, whi[6])
    c.hline(25, 36, 13, gls[6])
    c.hline(48, 55, 13, org[5])

    # Left Schematic (x=7..38, y=16..38): Boss Aggro Formation Diagram!
    c.rect(7, 16, 38, 38, nav[0])
    for gy in (22, 28, 34):
        c.hline(7, 38, gy, nav[1])
    for gx in (15, 23, 31):
        c.vline(gx, 16, 38, nav[1])

    # Boss Target Circle at Top-Center of Arena (cx=23, cy=21)
    c.ellipse_ring(23.0, 21.0, 4.5, 3.5, red[4], steps=48)
    c.rect(22, 20, 24, 22, red[5])
    c.px(23, 21, whi[6])

    # Vanguard Tank Shield Icon (x=22..24, y=27..28) holding aggro line
    c.vline(23, 24, 26, red[3])
    c.rect(21, 27, 25, 28, gls[6])
    c.px(23, 27, whi[6])

    # Left & Right Flank DPS Strike Arrows curving into Boss!
    c.line(11, 31, 17, 23, org[5])
    c.px(17, 23, whi[6])
    c.rect(10, 31, 12, 32, org[4])                # Melee DPS node
    c.line(35, 31, 29, 23, tel[5])
    c.px(29, 23, whi[6])
    c.rect(34, 31, 36, 32, tel[5])                # Assassin DPS node

    # Rear Support Healer & Mage Nodes (y=34..36)
    c.rect(17, 34, 19, 35, fol[5])                # Healer node (emerald)
    c.line(18, 33, 22, 29, fol[4])                # heal tether to tank
    c.rect(27, 34, 29, 35, blu[5])                # Mage DPS node

    # Right Sidebar (x=40..57, y=16..38): Party Member Vital / Mana Bars
    c.vline(39, 16, 38, stl[2])
    roles = [
        (17, gls[6], whi[6]),   # Tank (S)
        (22, org[5], gls[5]),   # Striker (S)
        (27, tel[5], gls[5]),   # Ranger (A)
        (32, fol[5], blu[5]),   # Healer (A)
    ]
    for ry, col1, col2 in roles:
        c.rect(41, ry, 43, ry + 2, col1)          # class icon box
        c.hline(45, 55, ry, col2)                 # HP/MP bar 1
        c.hline(45, 53, ry + 2, blu[4])           # Mana bar 2

    # --- 3) Lower Titanium Speaker & Telemetry Shelf (y=40..42) ---
    c.hline(4, 59, 40, ibu[6])
    c.hline(4, 59, 41, kur[2])
    for lx, lcol in ((10, tel[5]), (13, gls[6]), (31, whi[6]), (50, org[5]), (53, red[5])):
        c.px(lx, 41, lcol)

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-gld-bnn (2x3 = 32x48, Class A)
# Tall chrome pole hanging a crisp crimson-and-gold hunter guild banner.
# ---------------------------------------------------------------------------
def make_gld_bnn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 43.5, 9.5, 3.0, asp[0])

    # --- 1) Weighted 3/4 Stepped Chrome & Gold Pedestal Base (x=7..24, y=39..45) ---
    c.ellipse(15.5, 42.5, 8.5, 3.0, kur[0])
    c.ellipse(15.5, 41.8, 7.5, 2.3, ibu[5])       # 5px elliptical 3/4 base cap
    c.ellipse(15.0, 41.2, 5.2, 1.5, cwh[5])
    c.hline(12, 19, 40, org[5])                   # golden collar ring

    # Central Chrome Pole visible above & below banner (x=14..17, y=2..41)
    c.rect(14, 3, 17, 41, kur[0])
    c.vline(15, 3, 40, whi[6])
    c.vline(16, 3, 40, ibu[4])

    # Winged Golden Spear Finial at Pole Apex (y=1..6)
    c.vline(15, 1, 4, whi[6])
    c.vline(16, 2, 4, org[5])
    c.hline(12, 19, 5, org[5])
    c.hline(13, 18, 4, whi[6])

    # Horizontal Chrome Crossbar with Golden End-Knobs (x=4..27, y=7..9)
    c.rect(4, 7, 27, 9, kur[0])
    c.hline(5, 26, 7, whi[6])
    c.hline(5, 26, 8, ibu[5])
    c.rect(3, 6, 5, 9, org[5])                    # left gold finial knob
    c.px(3, 7, whi[6])
    c.rect(26, 6, 28, 9, org[4])                  # right gold finial knob

    # --- 2) Crisp Crimson-and-Gold S-Rank Guild Banner Drape (x=6..25, y=9..38) ---
    # Swallowtail / Shield-Point Bottom Hem (apex at x=15..16, y=38)
    for y in range(10, 39):
        if y <= 31:
            lx, rx = 6, 25
        else:
            inset = y - 31
            lx, rx = 6 + inset, 25 - inset
        if lx > rx:
            continue
        c.hline(lx, rx, y, red[0])                # dark crimson outer edge
        if lx + 1 <= rx - 1:
            # Rich crimson fabric folds (brighter left fold, deeper right fold)
            for x in range(lx + 1, rx):
                if x in (lx + 1, rx - 1):
                    col = org[5] if x == lx + 1 else cha[5]  # gold brocade border trim!
                elif x <= 12:
                    col = red[3]
                elif x <= 18:
                    col = red[2]
                else:
                    col = red[1]
                c.px(x, y, col)

    # Top hanging gold loops along crossbar (y=9)
    for lx in (8, 12, 19, 23):
        c.vline(lx, 8, 10, org[5])

    # Golden S-Rank Winged Lion / Sword Emblem Embroidered in Center (x=10..21, y=14..28)
    # Central vertical golden greatsword
    c.vline(15, 13, 29, whi[6])
    c.vline(16, 13, 29, org[5])
    c.hline(12, 19, 16, org[5])                   # crossguard
    # Swept golden wings flanking sword (y=18..23)
    c.line(10, 18, 14, 21, org[5])
    c.line(10, 20, 14, 23, aka[6])
    c.line(21, 18, 17, 21, org[5])
    c.line(21, 20, 17, 23, org[4])
    # Radiant golden crown / star above sword hilt
    c.px(13, 14, org[5])
    c.px(18, 14, org[5])
    # Gold tassel tip at bottom point (y=38..39)
    c.rect(15, 38, 16, 39, org[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-gld-pod (2x3 = 32x48, Class A)
# Modern angled briefing lectern with microphone and glowing guild badge.
# ---------------------------------------------------------------------------
def make_gld_pod() -> Canvas:
    c = Canvas(2, 3)  # 32x48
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
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(6, 43, 28, 45, 2, asp[0])
    c.hline(8, 26, 46, asp[1])

    # --- 1) Heavy Stepped 3/4 Titanium Podium Footing (x=5..26, y=38..44) ---
    c.chamfer_rect(5, 38, 26, 44, 2, kur[0])
    c.chamfer_rect(6, 39, 25, 41, 1, ibu[5])      # 3/4 visible top deck of base
    c.hline(6, 25, 41, whi[5])                    # crisp front base lip
    c.rect(6, 42, 25, 43, kur[2])
    c.hline(11, 20, 42, gls[5])                   # recessed cyan base strip

    # --- 2) Sculpted Front Pillar with Glowing Guild Badge (x=8..23, y=19..38) ---
    c.rect(8, 19, 23, 38, kur[0])
    c.rect(9, 20, 22, 38, kur[2])
    # Brushed-platinum side vertical ribs
    c.rect(9, 20, 10, 38, ibu[5])
    c.vline(9, 20, 38, whi[5])
    c.rect(21, 20, 22, 38, stl[3])
    c.hline(9, 22, 20, kur[0])                    # overhang shadow under lectern head

    # Illuminated Cyan-and-Gold Guild Badge Shield on Podium Front (x=12..19, y=23..31)
    c.chamfer_rect(12, 23, 19, 31, 2, ibu[6])
    c.chamfer_rect(13, 24, 18, 30, 1, ink[0])
    c.vline(15, 25, 29, whi[6])                   # glowing cyan sword/chevron
    c.vline(16, 25, 29, gls[6])
    c.hline(14, 17, 26, tel[5])
    c.px(15, 24, org[5])

    # --- 3) Wide Angled 3/4 Briefing Lectern Slanted Desk (x=4..27, y=6..19 -> 11px top!) ---
    c.chamfer_rect(4, 6, 27, 19, 1, kur[0])
    c.rect(5, 7, 26, 17, ibu[5])                  # brushed-steel slanted top frame
    c.vline(5, 7, 17, whi[5])
    c.rect(6, 8, 25, 16, kur[1])                  # recessed dark briefing surface

    # Briefing Tablet & Raid Notes resting on angled lectern top
    c.rect(7, 9, 17, 15, gls[1])
    c.frame(7, 9, 17, 15, gls[5])
    c.hline(9, 15, 11, whi[6])
    c.hline(9, 14, 13, tel[5])
    # Printed raid checklist sheet on right
    c.rect(19, 9, 24, 15, whi[5])
    c.hline(20, 23, 11, red[4])
    c.hline(20, 23, 13, stl[3])

    # Twin Gooseneck Briefing Microphones rising from upper corners (y=2..8)
    for mx, tip_col in ((8, red[5]), (23, tel[5])):
        c.vline(mx, 4, 8, stl[5])
        c.px(mx + (1 if mx < 16 else -1), 3, kur[2])
        c.px(mx + (1 if mx < 16 else -1), 2, tip_col)  # live mic indicator LED

    # Crisp 1px Front Book-Stop Lip (y=17) & Front Fascia Band (y=18..19)
    c.hline(5, 26, 17, whi[6])
    c.hline(5, 26, 18, kur[3])
    c.hline(11, 20, 18, gls[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-gld-brd (3x3 = 48x48, Class A)
# Rolling glass planning board covered in colored squad notes and arrows.
# ---------------------------------------------------------------------------
def make_gld_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadows under rolling H-base outriggers
    c.rect(4, 42, 13, 45, asp[0])
    c.rect(36, 42, 45, 45, asp[0])
    c.hline(12, 37, 43, asp[0])

    # --- 1) Rolling Outrigger Legs with 3/4 Depth Offset + Locking Casters (y=36..45) ---
    for lx0 in (5, 38):
        # 3/4 diagonal outrigger bar extending from rear (y=39) to front (y=43)
        c.rect(lx0, 39, lx0 + 4, 43, kur[0])
        c.rect(lx0 + 1, 39, lx0 + 3, 41, ibu[5])
        c.hline(lx0 + 1, lx0 + 3, 41, whi[6])
        # Rear & Front Caster Wheels
        c.rect(lx0, 42, lx0 + 1, 44, kur[2])
        c.rect(lx0 + 3, 43, lx0 + 4, 45, kur[1])
        c.px(lx0 + 3, 43, stl[5])

    # Lower Horizontal Stabilizer Crossbar & Marker Tray Support (y=37..39)
    c.rect(8, 38, 39, 40, kur[0])
    c.hline(9, 38, 39, ibu[5])

    # --- 2) Tall Rolling Glass Planning Board Frame (x=6..41, y=3..38) ---
    # Vertical steel side uprights
    c.rect(6, 4, 8, 40, kur[0])
    c.vline(7, 5, 39, cwh[5])
    c.rect(39, 4, 41, 40, kur[0])
    c.vline(40, 5, 39, stl[4])

    # 4px deep 3/4 Top Aluminum Frame Cap (x=6..41, y=3..6)
    c.rect(6, 3, 41, 6, kur[0])
    c.rect(7, 4, 40, 5, ibu[6])
    c.hline(7, 40, 5, whi[6])                     # crisp front lip of top bar

    # --- 3) Tempered Glass Planning Surface with Squad Sticky Notes & Arrows (x=9..38, y=7..32) ---
    c.rect(9, 7, 38, 32, gls[2])
    c.frame(9, 7, 38, 32, gls[5])
    c.hline(10, 37, 7, whi[6])                    # glass top highlight

    # Subtle grid lines etched on glass board
    for gx in (18, 28):
        c.vline(gx, 8, 31, gls[3])
    c.hline(10, 37, 19, gls[3])

    # Colored Tactical Squad Sticky Notes!
    # Orange Note (Tank Party, upper-left)
    c.rect(11, 9, 15, 13, org[5])
    c.hline(11, 15, 9, red[4])
    c.hline(12, 14, 11, kur[1])
    # Cyan/White Note (Healer Party, lower-left)
    c.rect(11, 22, 15, 26, whi[6])
    c.hline(11, 15, 22, tel[5])
    c.hline(12, 14, 24, blu[3])
    # Emerald Note (Scout Party, upper-center)
    c.rect(20, 10, 24, 14, fol[6])
    c.hline(20, 24, 10, fol[4])
    # Crimson Boss Target Box (right half, x=30..36, y=13..20)
    c.frame(30, 13, 36, 20, red[4])
    c.rect(32, 15, 34, 18, red[5])
    c.px(33, 16, whi[6])

    # Hand-drawn glowing white/cyan marker arrows linking notes to Boss Box!
    c.line(16, 11, 29, 15, whi[6])
    c.line(16, 24, 29, 18, whi[6])
    c.line(25, 12, 29, 14, tel[5])
    c.px(29, 15, red[5])
    c.px(29, 18, red[5])

    # Diagonal glass sheen
    c.line(12, 29, 16, 25, gls[5])
    c.line(32, 29, 36, 25, gls[5])

    # --- 4) Projecting 3/4 Aluminum Marker Tray with Colored Markers & Eraser (y=33..36) ---
    c.rect(8, 33, 39, 36, kur[0])
    c.rect(9, 33, 38, 34, cwh[5])                 # 3/4 marker ledge top
    c.hline(9, 38, 35, whi[6])                    # front lip
    # Colored dry-erase markers & dark eraser block sitting in tray
    c.hline(12, 15, 33, red[5])
    c.hline(18, 21, 33, blu[4])
    c.hline(24, 27, 33, fol[5])
    c.rect(31, 32, 35, 34, kur[2])                # magnetic board eraser

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-gld-cnf (4x2 = 64x32, Class B)
# Polished conference table lined with notebooks, water glasses, and mic.
# ---------------------------------------------------------------------------
def make_gld_cnf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow underneath table legs
    c.chamfer_rect(6, 27, 59, 30, 3, asp[0])

    # --- 1) Twin Heavy Brushed-Steel Trestle Pedestal Legs (x=12..18, x=45..51, y=21..29) ---
    for lx0 in (12, 45):
        c.rect(lx0, 21, lx0 + 6, 28, kur[0])
        c.rect(lx0 + 1, 21, lx0 + 5, 26, stl[3])
        c.vline(lx0 + 1, 21, 26, ibu[6])
        # Flared 3/4 floor foot runner
        c.rect(lx0 - 2, 27, lx0 + 8, 29, kur[0])
        c.hline(lx0 - 1, lx0 + 7, 27, cwh[5])
        c.hline(lx0 - 1, lx0 + 7, 28, stl[3])

    # Central under-table steel cable beam (y=21..23)
    c.rect(19, 21, 44, 23, kur[1])
    c.hline(19, 44, 22, stl[2])

    # --- 2) Wide 14px Deep 3/4 Polished Slate-Steel Conference Table Top (x=2..61, y=5..20) ---
    c.chamfer_rect(2, 5, 61, 20, 3, kur[0])
    c.chamfer_rect(3, 6, 60, 18, 2, cwh[4])       # brushed platinum outer rim
    c.chamfer_rect(5, 7, 58, 17, 2, nav[1])       # polished deep slate-navy stone tabletop
    # Diagonal specular polish bands across tabletop
    c.line(10, 16, 19, 7, nav[2])
    c.line(11, 16, 20, 7, nav[2])
    c.line(42, 16, 51, 7, nav[2])

    # Central Recessed Chrome AV & Conference Speakerphone Strip (x=22..41, y=11..13)
    c.rect(22, 11, 41, 13, ink[0])
    c.frame(22, 11, 41, 13, stl[4])
    c.rect(29, 11, 34, 13, kur[3])                # spider conference mic unit
    c.px(31, 12, tel[5])                          # active green/cyan call LED
    c.px(32, 12, whi[6])
    # Center gooseneck mic stem
    c.vline(31, 8, 11, stl[5])
    c.px(31, 8, red[5])

    # 6 Place Settings (3 rear, 3 front): Raid Notebooks + Glowing Crystal Water Glasses!
    # Rear row (y=7..10)
    for nx in (9, 25, 45):
        if nx != 25:
            c.rect(nx, 7, nx + 5, 10, kur[2])     # leather binder
            c.rect(nx + 1, 8, nx + 4, 9, whi[6])  # briefing pages
            c.rect(nx + 7, 7, nx + 8, 9, gls[5])  # water glass
            c.px(nx + 7, 7, whi[6])
        else:
            c.rect(19, 7, 23, 9, whi[5])
            c.rect(38, 7, 42, 9, gls[4])

    # Front row (y=14..17)
    for nx in (8, 26, 44):
        c.rect(nx, 14, nx + 6, 17, whi[6] if nx != 26 else gls[5])
        c.hline(nx + 1, nx + 5, 15, blu[4] if nx != 26 else whi[6])
        # Water glass beside notebook
        gx = nx + 8
        c.rect(gx, 14, gx + 1, 16, gls[6])
        c.px(gx, 14, whi[6])

    # Crisp 1px Front Platinum Table Bullnose Edge (y=19) & 1px Overhang Shadow (y=20)
    c.hline(4, 59, 19, whi[6])
    c.hline(4, 59, 20, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-gld-chr (2x2 = 32x32, Class C)
# Pair of sleek ergonomic high-back black leather office chairs.
# Strictly front-facing 3/4 geometry (never side-elevation!), slight angle/depth pair.
# ---------------------------------------------------------------------------
def make_gld_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    gls = R["glass"]
    asp = R["asphalt"]

    def draw_exec_chair(ox: int, oy: int) -> None:
        # Ground shadow under 5-star caster base
        c.ellipse(ox + 7.0, oy + 26.5, 6.5, 2.2, asp[0])

        # Chrome 5-Star Swivel Base & Casters (y=oy+23..oy+27)
        c.hline(ox + 2, ox + 11, oy + 25, ibu[5])
        c.hline(ox + 3, ox + 10, oy + 24, whi[6])
        c.vline(ox + 6, oy + 20, oy + 25, stl[4])     # gas lift cylinder
        c.vline(ox + 7, oy + 20, oy + 25, whi[6])
        # Caster wheels
        for wx, wy in ((ox + 1, oy + 26), (ox + 6, oy + 27), (ox + 12, oy + 26)):
            c.rect(wx, wy, wx + 1, wy + 1, kur[1])

        # High-Back Ergonomic Black-Leather Backrest (x=ox+2..ox+11, y=oy..oy+15)
        c.chamfer_rect(ox + 2, oy, ox + 11, oy + 15, 1, kur[0])
        # 4px deep 3/4 Top Headrest Cap (y=oy+1..oy+4)
        c.rect(ox + 3, oy + 1, ox + 10, oy + 3, kur[4])
        c.hline(ox + 4, oy + 2, ox + 9, ibu[5])
        c.hline(ox + 3, ox + 10, oy + 4, stl[6])      # crisp 1px front headrest edge
        # Front Backrest Upholstery (y=oy+5..oy+14)
        c.rect(ox + 3, oy + 5, ox + 10, oy + 14, kur[2])
        c.vline(ox + 3, oy + 5, oy + 14, kur[3])      # left bolster highlight
        # Subtle cyan guild stitching stripe on headrest
        c.hline(ox + 5, ox + 8, oy + 6, gls[5])
        c.hline(ox + 4, ox + 9, oy + 10, kur[1])      # lumbar seam
        c.hline(ox + 4, ox + 9, oy + 11, kur[3])

        # 5px Deep 3/4 Padded Seat Cushion (x=ox+2..ox+11, y=oy+14..oy+20)
        c.rect(ox + 2, oy + 14, ox + 11, oy + 20, kur[0])
        c.rect(ox + 3, oy + 14, ox + 10, oy + 17, kur[3])
        c.hline(ox + 4, ox + 9, oy + 15, nav[2])
        c.hline(ox + 3, ox + 10, oy + 18, ibu[5])     # 1px front seat lip
        c.hline(ox + 3, ox + 10, oy + 19, kur[2])     # front seat thickness

        # Sleek Chrome Loop Armrests (left x=ox..ox+2, right x=ox+11..ox+13)
        for ax, is_l in ((ox, True), (ox + 12, False)):
            c.vline(ax, oy + 12, oy + 18, kur[0])
            c.vline(ax + (1 if is_l else -1), oy + 12, oy + 18, whi[6] if is_l else ibu[5])
            c.hline(ax, ax + 1 if is_l else ax, oy + 12, whi[6])

    # Rear-left chair slightly higher (oy=1), front-right chair staggered 2px lower (oy=3)
    draw_exec_chair(1, 1)
    draw_exec_chair(17, 3)

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-gld-crt (2x2 = 32x32, Class C)
# Chrome rolling cart holding coffee carafe, cups, and tablet.
# ---------------------------------------------------------------------------
def make_gld_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])

    # --- 1) Rear Tubular Chrome Posts & Lower Shelf (3/4 Open Frame Cart) ---
    # Rear posts (inset 1px inward/higher for 3/4 depth)
    c.vline(6, 6, 26, stl[3])
    c.vline(25, 6, 26, stl[2])

    # Lower Service Shelf (x=5..26, y=19..25 -> 4px 3/4 shelf plane + 2px rim)
    c.rect(5, 19, 26, 25, kur[0])
    c.rect(6, 20, 25, 23, ibu[4])
    # Lower shelf items: stacked white saucers & snack tin
    c.rect(8, 20, 13, 22, whi[5])
    c.hline(8, 13, 20, whi[6])
    c.rect(17, 19, 23, 22, cha[5])                # biscuit/refreshment tin
    c.hline(17, 23, 19, org[5])
    c.hline(6, 25, 23, whi[5])                    # lower shelf front chrome rail
    c.hline(6, 25, 24, stl[3])

    # 4 Swivel Caster Wheels (rear pair higher y=25..27, front pair lower y=26..29)
    for wx, wy in ((6, 25), (24, 25), (4, 26), (26, 26)):
        c.rect(wx, wy, wx + 1, wy + 2, kur[1])
        c.px(wx, wy, ibu[6])

    # --- 2) Upper 7px Deep 3/4 Chrome Tray Top (x=4..27, y=7..15) ---
    c.rect(4, 7, 27, 15, kur[0])
    c.rect(5, 8, 26, 13, cwh[4])
    c.hline(5, 26, 8, stl[4])                     # rear gallery rail
    # Push-handle loop projecting on left (x=2..4, y=6..12)
    c.vline(2, 7, 11, whi[6])
    c.vline(3, 7, 11, kur[1])
    c.hline(2, 4, 7, whi[6])
    c.hline(2, 4, 11, stl[4])

    # Front Tubular Chrome Corner Posts running down from top tray to casters
    c.vline(4, 8, 26, kur[0])
    c.vline(5, 15, 26, whi[6])
    c.vline(26, 15, 26, ibu[5])
    c.vline(27, 8, 26, kur[0])

    # Crisp 1px Front Chrome Tray Lip (y=14) & Rim (y=15)
    c.hline(5, 26, 14, whi[6])
    c.hline(5, 26, 15, stl[3])

    # --- 3) Detailed Props on Upper Tray: Thermal Coffee Carafe, Porcelain Cups, Tablet ---
    # Glass & Chrome Espresso Carafe (x=7..12, y=2..12)
    c.rect(7, 3, 12, 12, kur[0])
    c.rect(8, 3, 11, 5, ibu[6])                   # chrome carafe lid
    c.px(8, 3, whi[6])
    c.rect(8, 6, 11, 11, cha[2])                  # rich dark-roast coffee visible in glass
    c.vline(8, 6, 10, cha[5])                     # glass highlight on coffee
    c.vline(12, 5, 9, kur[2])                     # carafe handle

    # Two White Porcelain Coffee Cups (x=14..18, y=8..12)
    for cx, cy in ((14, 7), (17, 9)):
        c.rect(cx, cy, cx + 2, cy + 3, whi[6])
        c.px(cx + 1, cy, cha[3])                  # coffee top inside cup
        c.hline(cx, cx + 2, cy + 3, cwh[3])

    # Glowing Cyan Briefing Schedule Tablet flat on right side of tray (x=20..25, y=8..12)
    c.rect(20, 8, 25, 12, kur[1])
    c.rect(21, 9, 24, 11, gls[5])
    c.px(21, 9, whi[6])
    c.px(23, 10, tel[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-gld-cpt (4x2 = 64x32, Class D, decal=true)
# Flat dark geometric executive carpet tile decal.
# Calm low-contrast walkable floor palette (dL <= 18.0, adj <= 3.0), zero shadow!
# ---------------------------------------------------------------------------
def make_gld_cpt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tar = R["tarmac"]
    pav = R["pavement"]
    til = R["tile"]

    # Executive geometric dark-charcoal & slate-blue modular carpet runner (x=1..62, y=1..30)
    # Using tar[1..5] + pav[2] + til[1..3] (calm lightness window L=34.4..51.9, dL=17.5 <= 20.0!)
    c.rect(1, 1, 62, 30, tar[1])
    c.rect(2, 2, 61, 29, tar[2])

    # Crisp executive double-line border
    c.frame(3, 3, 60, 28, til[3])
    c.frame(5, 5, 58, 26, tar[1])

    # Modular 16px geometric parquet-weave carpet tiles inside border
    for ty in (6, 16):
        for tx in range(6, 56, 12):
            bx1 = min(57, tx + 11)
            by1 = min(25, ty + 9)
            tile_idx = ((tx // 12) + (ty // 10)) % 2
            base_col = tar[3] if tile_idx == 0 else til[1]
            rib_col = tar[4] if tile_idx == 0 else til[2]
            c.rect(tx, ty, bx1, by1, base_col)
            if tile_idx == 0:
                for ry in range(ty + 1, by1, 3):
                    c.hline(tx + 1, bx1 - 1, ry, rib_col)
            else:
                for rx in range(tx + 2, bx1, 4):
                    c.vline(rx, ty + 1, by1 - 1, rib_col)

    # Central Sleek Diamond Executive Motif (cx=31.5, cy=15.5)
    for dy in range(-6, 7):
        hw = (6 - abs(dy)) * 2
        y = 15 + dy
        c.hline(31 - hw, 32 + hw, y, til[3] if abs(dy) in (5, 6) else til[2])
    for dy in range(-3, 4):
        hw = (3 - abs(dy)) * 2
        y = 15 + dy
        c.hline(31 - hw, 32 + hw, y, pav[2] if abs(dy) == 3 else tar[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-gld-map", 4, 3, "Class A", make_gld_map),
    ("hg-w01-gld-dsk", 4, 2, "Class B", make_gld_dsk),
    ("hg-w01-gld-scr", 4, 3, "Class A", make_gld_scr),
    ("hg-w01-gld-bnn", 2, 3, "Class A", make_gld_bnn),
    ("hg-w01-gld-pod", 2, 3, "Class A", make_gld_pod),
    ("hg-w01-gld-brd", 3, 3, "Class A", make_gld_brd),
    ("hg-w01-gld-cnf", 4, 2, "Class B", make_gld_cnf),
    ("hg-w01-gld-chr", 2, 2, "Class C", make_gld_chr),
    ("hg-w01-gld-crt", 2, 2, "Class C", make_gld_crt),
    ("hg-w01-gld-cpt", 4, 2, "Class D (decal)", make_gld_cpt),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b02 S-Rank Guild War-Room (4x QA | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
