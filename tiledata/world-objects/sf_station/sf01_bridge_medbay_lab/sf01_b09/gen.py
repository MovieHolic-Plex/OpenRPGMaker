#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b09.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b09
Title: 무기고·전투복 거치대·훈련 사격장 (10)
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-arm-suit (2x3 = 32x48, Class A)
# Illuminated titanium armor bay holding a white-and-slate powered space
# marine exosuit.
# ---------------------------------------------------------------------------
def make_arm_suit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right deck contact shadow
    c.rect(5, 44, 29, 46, asp[0])
    c.hline(6, 28, 46, asp[1])
    c.px(5, 46, None)
    c.px(29, 44, None)

    # --- Octagonal Brushed-Titanium Armor Bay Alcove (x=2..28, y=2..44) ---
    c.rect(4, 2, 26, 44, kur[0])
    c.rect(2, 4, 28, 42, kur[0])

    # 1) 3/4 Overhead Gantry Hood Top Plane (y=3..13 -> 11px deep flat/beveled roof!)
    c.rect(5, 3, 25, 11, stl[4])
    c.rect(3, 5, 27, 11, stl[4])
    c.hline(5, 25, 3, stl[3])
    c.vline(3, 5, 11, ibu[6])   # sunlit left top bevel
    c.vline(27, 5, 11, stl[2])  # shaded right top bevel
    # Raised central power spine & twin recessed top heat vents
    c.rect(13, 4, 17, 10, ibu[5])
    c.vline(13, 4, 10, ibu[7])
    for vx0 in (6, 19):
        c.rect(vx0, 5, vx0 + 5, 9, kur[2])
        c.hline(vx0 + 1, vx0 + 4, 6, kur[0])
        c.hline(vx0 + 1, vx0 + 4, 8, kur[0])
        c.hline(vx0, vx0 + 5, 9, ibu[5])
    # Crisp front top rim & glowing cyan overhead gantry visor strip (y=11..14)
    c.hline(4, 26, 11, ibu[7])
    c.hline(3, 27, 12, stl[3])
    c.hline(6, 24, 13, tel[4])
    c.hline(9, 21, 13, gls[6])
    c.hline(5, 25, 14, kur[0])

    # 2) Side Armored Gantry Pillars & Hydraulic Clamps (x=3..6 and x=24..27, y=13..38)
    for px0, px1, is_left in ((3, 6, True), (24, 27, False)):
        c.rect(px0, 13, px1, 38, stl[3] if is_left else stl[2])
        c.vline(px0, 13, 38, ibu[5] if is_left else stl[4])
        c.vline(px1, 13, 38, stl[1])
        for jy in (19, 27, 34):
            c.hline(px0, px1, jy, kur[1])
            c.hline(px0, px1 - 1, jy + 1, ibu[5] if is_left else stl[3])
    # Status beacons on side pillars
    c.px(4, 16, grn[4])
    c.px(26, 16, tel[4])
    c.px(4, 31, org[4])

    # 3) Illuminated Deep-Cyan Backlit Alcove Interior (x=7..23, y=15..38)
    c.rect(7, 15, 23, 38, gls[0])
    c.rect(8, 15, 22, 37, gls[1])
    # Twin vertical cyan backlight strips flanking the suit
    c.vline(7, 16, 36, tel[3])
    c.vline(8, 17, 35, gls[5])
    c.vline(23, 16, 36, tel[2])
    c.vline(22, 17, 35, gls[4])
    # Horizontal docking clamp arms gripping exosuit waist at y=26..27
    c.hline(6, 11, 26, stl[5])
    c.hline(6, 11, 27, kur[2])
    c.hline(19, 24, 26, stl[4])
    c.hline(19, 24, 27, kur[2])

    # 4) 3/4 Stepped Octagonal Deck Base Platform (x=2..28, y=37..44)
    c.rect(3, 37, 27, 43, kur[1])
    c.rect(4, 37, 26, 40, stl[4])  # 4px 3/4 deck pad top plane
    c.hline(5, 25, 37, stl[3])
    c.hline(5, 25, 40, ibu[6])     # front lip highlight
    # Recessed cyan ring strip around foot pad
    c.hline(7, 23, 39, tel[4])
    # Front base riser with yellow-orange safety ticks
    c.rect(4, 41, 26, 43, kur[2])
    c.hline(6, 9, 42, org[4])
    c.hline(21, 24, 42, org[3])
    c.hline(12, 18, 42, tel[3])

    # --- 5) Powered Space Marine Exosuit (x=8..22, y=15..40) ---
    # Helmet (x=12..18, y=15..20)
    c.rect(12, 15, 18, 20, kur[1])
    c.rect(13, 15, 17, 17, whi[5])
    c.hline(13, 15, 15, whi[6])  # helmet dome top-left shine
    # Glowing T-shaped cyan tactical visor
    c.hline(13, 17, 18, gls[6])
    c.px(14, 18, whi[6])
    c.px(15, 19, tel[4])
    c.px(13, 19, cwh[3])
    c.px(17, 19, cwh[2])

    # Broad Sculpted Pauldrons (Shoulders: left x=8..12, right x=18..22, y=18..23)
    c.rect(8, 18, 12, 23, kur[1])
    c.rect(9, 18, 11, 22, whi[5])
    c.hline(9, 11, 18, whi[6])
    c.px(9, 20, red[4])  # crimson marine squad stripe on left pauldron
    c.px(10, 20, red[3])

    c.rect(18, 18, 22, 23, kur[1])
    c.rect(19, 18, 21, 22, cwh[4])
    c.px(19, 18, whi[5])
    c.vline(21, 19, 22, cwh[2])

    # Layered Ceramic-White Chestplate & Glowing Arc Core (x=11..19, y=20..26)
    c.rect(11, 20, 19, 26, kur[1])
    c.rect(12, 21, 18, 25, whi[5])
    c.hline(12, 17, 21, whi[6])
    c.vline(18, 22, 25, cwh[3])
    # Glowing cyan chest reactor core
    c.rect(14, 22, 16, 24, tel[3])
    c.px(15, 23, whi[6])
    c.px(14, 23, gls[6])
    c.px(16, 23, tel[5])

    # Articulated Forearms & Gauntlets (x=8..10 and x=20..22, y=24..30)
    c.rect(8, 24, 10, 30, kur[1])
    c.rect(9, 24, 10, 28, whi[4])
    c.px(9, 24, whi[6])
    c.px(9, 29, kur[3])  # dark glove

    c.rect(20, 24, 22, 30, kur[1])
    c.rect(20, 24, 21, 28, cwh[3])
    c.px(21, 29, kur[2])

    # Dark-Slate Abdomen & Armored Belt (x=12..18, y=26..29)
    c.rect(12, 26, 18, 29, kur[3])
    c.hline(13, 17, 28, stl[5])
    c.px(15, 28, whi[5])

    # Heavy White Thigh Greaves, Slate Knees & Magnetic Boots (y=30..40)
    for lx0, is_l in ((11, True), (16, False)):
        c.rect(lx0, 30, lx0 + 3, 40, kur[1])
        # Thigh armor
        c.rect(lx0 + 1, 30, lx0 + 2, 34, whi[5] if is_l else cwh[4])
        if is_l:
            c.px(lx0 + 1, 30, whi[6])
        # Slate knee pad
        c.hline(lx0 + 1, lx0 + 2, 35, kur[4])
        # Shin & magnetic boot
        c.rect(lx0 + 1, 36, lx0 + 2, 38, whi[4] if is_l else cwh[3])
        c.hline(lx0, lx0 + 3, 39, stl[4])
        c.hline(lx0, lx0 + 3, 40, kur[2])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-arm-rack (3x3 = 48x48, Class A)
# Lockable dark-metal armory rack neatly displaying futuristic cyan-lit
# pulse rifles.
# ---------------------------------------------------------------------------
def make_arm_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right deck contact shadow
    c.rect(4, 44, 45, 46, asp[0])
    c.hline(5, 44, 46, asp[1])

    # Outer heavy dark-gunmetal cabinet silhouette (chamfered top corners)
    c.rect(3, 4, 44, 44, kur[0])
    c.rect(2, 6, 45, 43, kur[0])

    # --- 1) 3/4 Top Cabinet Roof Plane (y=5..14 -> 10px deep flat armored top!) ---
    c.rect(4, 5, 43, 13, kur[4])
    c.rect(3, 6, 44, 13, kur[4])
    c.hline(4, 43, 5, kur[3])
    c.vline(3, 6, 13, stl[4])   # sunlit left bevel
    c.vline(44, 6, 13, kur[2])  # shaded right bevel
    # Twin recessed top ventilation louvers & central structural rib
    for vx0 in (7, 27):
        c.rect(vx0, 7, vx0 + 13, 11, kur[2])
        c.hline(vx0 + 1, vx0 + 12, 8, kur[0])
        c.hline(vx0 + 1, vx0 + 12, 10, kur[0])
        c.hline(vx0, vx0 + 13, 11, stl[4])
    c.vline(23, 6, 12, stl[4])
    c.vline(24, 6, 12, kur[2])
    # Crisp sunlit front roof lip & security header fascia (y=13..16)
    c.hline(3, 44, 13, ibu[6])
    c.rect(3, 14, 44, 16, kur[2])
    c.hline(4, 43, 15, stl[3])
    # Header biometric badge & green/cyan armory status strip
    c.rect(20, 14, 27, 16, kur[1])
    c.hline(21, 24, 15, tel[5])
    c.px(26, 15, grn[4])
    c.hline(3, 44, 17, kur[0])

    # --- 2) Side Armored Pilasters & Backlit Pegboard Weapon Bay (y=17..36) ---
    c.rect(3, 17, 5, 37, stl[2])
    c.vline(3, 17, 37, stl[4])
    c.rect(42, 17, 44, 37, kur[2])
    c.vline(43, 17, 37, stl[3])

    # Recessed dark pegboard interior with overhead cyan LED wash
    c.rect(6, 18, 41, 36, kur[1])
    c.hline(7, 40, 18, tel[3])
    c.hline(9, 38, 18, gls[5])
    for py in range(20, 35, 3):
        for px_dot in range(8, 40, 4):
            c.px(px_dot, py, kur[2])

    # --- 3) Four Futuristic Cyan-Lit Pulse Rifles (standing vertically y=19..36) ---
    rifle_xs = (9, 17, 26, 34)
    for rx in rifle_xs:
        # Upper muzzle & brushed silver barrel shroud (y=19..23)
        c.vline(rx + 2, 19, 22, ibu[6])
        c.vline(rx + 3, 19, 22, stl[3])
        c.px(rx + 2, 19, whi[6])
        # Upper receiver & side holographic optic (y=22..30)
        c.rect(rx + 1, 22, rx + 4, 31, kur[3])
        c.vline(rx + 1, 22, 31, stl[4])
        c.rect(rx, 24, rx + 1, 26, kur[2])  # side holo sight housing
        c.px(rx, 25, tel[5])                # optic glint
        # Glowing cyan plasma coil core along receiver!
        c.vline(rx + 2, 23, 29, tel[4])
        c.px(rx + 2, 24, whi[6])
        c.px(rx + 2, 25, gls[6])
        c.px(rx + 3, 25, tel[5])
        # Heavy bullpup lower stock & magazine (y=31..36)
        c.rect(rx + 1, 31, rx + 4, 35, kur[2])
        c.vline(rx + 1, 31, 35, kur[4])
        c.rect(rx, 33, rx + 4, 36, kur[3])
        c.px(rx + 3, 33, org[4])  # magazine indicator tick

    # --- 4) Horizontal Magnetic Security Clamp Bar & Right Keypad (y=27..28) ---
    c.hline(5, 42, 27, ibu[5])
    c.hline(5, 42, 28, kur[1])
    for rx in rifle_xs:
        c.rect(rx + 1, 27, rx + 3, 28, stl[5])
        c.px(rx + 2, 27, tel[5])
    # Right pilaster lock keypad (x=41..44, y=25..30)
    c.rect(41, 25, 44, 30, kur[1])
    c.rect(42, 26, 43, 29, stl[4])
    c.px(42, 26, tel[5])
    c.px(43, 28, grn[4])

    # --- 5) Lower 3/4 Stepped Buttstock Tray & Twin Ammo Drawers (y=36..44) ---
    c.rect(2, 36, 45, 44, kur[0])
    # 3px 3/4 projecting shelf ledge (y=37..39)
    c.rect(3, 37, 44, 39, stl[3])
    for rx in rifle_xs:
        c.hline(rx, rx + 4, 37, kur[1])  # molded buttstock cradle slot
    c.hline(3, 44, 39, ibu[5])
    # Twin lower armored drawers (x=4..22 and x=25..43, y=40..43)
    for dx0, dx1 in ((4, 22), (25, 43)):
        c.rect(dx0, 40, dx1, 43, kur[2])
        c.hline(dx0, dx1, 40, kur[4])
        c.hline(dx0 + 6, dx1 - 6, 41, ibu[5])  # recessed drawer pull
        c.px(dx0 + 2, 41, tel[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-arm-crate (2x2 = 32x32, Class A)
# Heavy ribbed olive-slate military weapon crate with glowing status latches.
# ---------------------------------------------------------------------------
def make_arm_crate() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mid = R["midori"]
    mos = R["moss"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right deck contact shadow
    c.rect(4, 28, 30, 30, asp[0])
    c.hline(5, 29, 30, asp[1])
    c.px(4, 30, None)

    # Octagonal-chamfered heavy military crate silhouette (x=2..29, y=5..28)
    c.rect(3, 5, 28, 28, mid[0])
    c.rect(2, 6, 29, 27, mid[0])

    # --- 1) 3/4 Ribbed Olive-Slate Lid Top Plane (y=6..15 -> 10px deep 3/4 top!) ---
    c.rect(3, 6, 28, 14, mid[4])
    c.hline(4, 27, 6, mid[3])
    c.vline(3, 7, 14, mid[5])   # sunlit left lid edge
    c.vline(28, 7, 14, mid[2])  # shaded right lid edge

    # Heavy gunmetal corner armor bumpers on all 4 corners of lid
    for cx0, cy0 in ((3, 6), (25, 6), (3, 12), (25, 12)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, kur[3])
        c.px(cx0, cy0, stl[5])
        c.px(cx0 + 3, cy0 + 2, kur[1])

    # Three raised molded structural ribs across lid top (x=8..10, 14..17, 21..23)
    for rx0, rx1 in ((8, 10), (14, 17), (21, 23)):
        c.rect(rx0, 7, rx1, 13, mid[5])
        c.vline(rx0, 7, 13, mid[6])
        c.vline(rx1 + 1, 7, 13, mid[2])

    # Crisp tactical stencil mark on lid & bright front lid bevel (y=14..15)
    c.hline(15, 16, 9, org[4])
    c.px(15, 10, whi[5])
    c.hline(4, 27, 14, mid[6])  # sunlit front lid lip
    c.hline(3, 28, 15, kur[0])  # dark rubberized weather-seal gasket

    # --- 2) Front Armored Elevation & Glowing Status Latches (y=16..28) ---
    c.rect(3, 16, 28, 27, mid[3])
    c.hline(3, 28, 16, mid[4])
    c.rect(3, 24, 28, 27, mid[2])

    # Heavy dark-steel corner bumper pillars & skid feet (x=3..5 and x=26..28)
    for px0, is_l in ((3, True), (26, False)):
        c.rect(px0, 16, px0 + 2, 27, kur[2])
        c.vline(px0 if is_l else px0 + 1, 16, 27, stl[4] if is_l else kur[3])
        c.rect(px0, 26, px0 + 3 if is_l else px0 + 2, 28, kur[1])

    # Vertical structural ribs on front hull
    for vx in (11, 20):
        c.vline(vx, 17, 26, mid[1])
        c.vline(vx + 1, 17, 26, mos[4])

    # Twin Glowing Cyan Status Latches bridging lid & lower hull (x=7..9 and x=22..24)
    for lx0 in (7, 22):
        c.rect(lx0, 14, lx0 + 2, 20, kur[1])
        c.rect(lx0 + 1, 15, lx0 + 1, 19, ibu[5])
        c.px(lx0 + 1, 17, tel[5])  # bright glowing cyan seal LED
        c.px(lx0 + 1, 18, gls[6])

    # Central recessed ordnance manifest plate (x=13..18, y=18..23)
    c.rect(13, 18, 18, 23, kur[1])
    c.rect(14, 19, 17, 22, kur[2])
    c.px(14, 20, org[5])  # amber hazard diamond
    c.px(15, 20, org[4])
    c.hline(14, 17, 21, whi[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-arm-bench (3x2 = 48x32, Class A)
# Armory steel bench with disassembled energy rifle, calibration screen,
# and tool kit.
# ---------------------------------------------------------------------------
def make_arm_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])

    # --- 1) 3/4 Brushed-Steel Workbench Tabletop (x=2..45, y=8..18 -> 11px deep!) ---
    c.rect(2, 8, 45, 29, kur[0])
    # Clear open knee-space cutout at bottom-right so silhouette isn't a solid block
    c.rect(22, 28, 40, 29, None)
    c.shadow_under(22, 40, 29, 30, asp[0])

    # Tabletop 3/4 surface (y=9..16)
    c.rect(3, 9, 44, 16, stl[4])
    c.hline(3, 44, 9, stl[3])
    c.vline(3, 9, 16, ibu[6])
    c.hline(3, 44, 17, ibu[6])  # crisp front lip highlight
    c.hline(3, 44, 18, stl[2])  # steel table apron

    # Dark anti-static gunsmith work mat on tabletop (x=6..32, y=10..15)
    c.rect(6, 10, 32, 15, kur[2])
    c.frame(6, 10, 32, 15, kur[3])
    c.px(7, 11, tel[3])
    c.px(31, 14, tel[3])

    # --- 2) Rear Calibration Monitor & Laser Collimator Rig (y=1..10) ---
    # Left angled holographic calibration screen (x=5..18, y=1..9)
    c.rect(5, 1, 18, 9, kur[1])
    c.hline(6, 17, 2, ibu[5])  # 3/4 monitor top bezel
    c.rect(6, 3, 17, 8, nav[1])
    # Crosshair reticle + cyan waveform on monitor
    c.hline(8, 12, 5, tel[4])
    c.vline(10, 4, 7, tel[4])
    c.px(10, 5, whi[6])
    c.vline(14, 5, 7, gls[5])
    c.vline(15, 4, 7, tel[5])
    c.vline(16, 6, 7, org[4])
    # Monitor stand post
    c.rect(10, 9, 13, 10, stl[2])

    # Center-right optical scope collimator jig (x=21..31, y=4..10)
    c.rect(21, 5, 24, 10, kur[1])
    c.rect(22, 6, 23, 9, stl[5])
    c.px(24, 7, red[4])  # laser emitter diode
    # Dotted red laser alignment beam hitting detached optic on right
    for lx in (25, 27, 29):
        c.px(lx, 7, red[4])
    c.rect(30, 5, 33, 9, kur[2])  # detached tactical scope in V-clamp
    c.hline(30, 33, 6, ibu[6])
    c.px(30, 7, gls[6])

    # --- 3) Disassembled Energy Rifle & Open Red Tool Kit on Tabletop ---
    # Upper barrel & shroud (x=8..18, y=11..12)
    c.hline(8, 18, 11, ibu[6])
    c.hline(10, 18, 12, kur[1])
    # Glowing detached plasma core cell (x=12..17, y=14)
    c.hline(12, 17, 14, tel[5])
    c.px(14, 14, whi[6])
    c.px(11, 14, stl[4])
    c.px(18, 14, stl[4])
    # Disassembled lower receiver & composite stock (x=20..30, y=12..14)
    c.rect(20, 12, 25, 14, kur[4])
    c.px(22, 13, tel[4])
    c.rect(27, 12, 30, 14, kur[3])
    c.px(28, 12, stl[5])

    # Open red/amber precision gunsmith tool box on right (x=34..43, y=9..15)
    c.rect(34, 9, 43, 15, red[0])
    c.rect(35, 9, 42, 11, red[4])   # tilted open lid
    c.hline(35, 42, 9, red[5])
    c.rect(35, 12, 42, 14, kur[1])  # tool tray interior
    c.hline(36, 38, 13, ibu[6])     # micro wrenches
    c.px(40, 13, org[4])            # screwdriver handle
    c.px(41, 13, ibu[7])

    # --- 4) Under-Bench Tool Drawers (left) & Lower Supply Shelf (right) (y=19..28) ---
    # Left 2-drawer steel cabinet (x=3..21, y=19..28)
    c.rect(3, 19, 21, 28, kur[2])
    c.vline(3, 19, 28, stl[4])
    for dy0, dy1 in ((20, 23), (24, 27)):
        c.rect(5, dy0, 19, dy1, kur[3])
        c.hline(5, 19, dy0, stl[3])
        c.hline(10, 14, dy0 + 1, ibu[6])
    c.px(6, 21, org[4])

    # Right heavy steel leg & recessed lower shelf with olive ammo box (x=22..44, y=19..28)
    c.rect(41, 19, 44, 28, stl[2])
    c.vline(42, 19, 28, stl[4])
    # Lower cross-shelf (y=25..27)
    c.rect(22, 25, 40, 27, stl[2])
    c.hline(22, 40, 25, stl[4])
    # Small olive power-cell case tucked on lower shelf (x=26..35, y=21..25)
    c.rect(26, 21, 35, 25, mid[1])
    c.rect(27, 22, 34, 24, mid[4])
    c.px(30, 23, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-arm-turret (2x2 = 32x32, Class A)
# Armored compact tripod defense turret with glowing red-cyan optical target
# sensor.
# ---------------------------------------------------------------------------
def make_arm_turret() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadows under splayed tripod pads & hub
    c.ellipse(16.0, 26.5, 12.0, 3.2, asp[0])
    c.rect(3, 28, 9, 29, asp[0])
    c.rect(23, 28, 29, 29, asp[0])

    # --- 1) Splayed 3-Legged Armored Tripod Base (y=18..29) ---
    # Central rotating gimbal pedestal (x=12..19, y=17..24)
    c.rect(12, 17, 19, 24, kur[1])
    c.rect(13, 18, 18, 23, kur[3])
    c.hline(12, 19, 19, stl[5])  # azimuth bearing ring

    # Front-left splayed tripod leg -> footpad (x=3..12, y=21..28)
    c.line(12, 21, 6, 26, kur[1])
    c.line(12, 22, 7, 27, kur[1])
    c.line(11, 21, 6, 25, stl[5])
    c.px(9, 23, org[4])  # hazard stripe on strut
    c.rect(3, 25, 8, 28, kur[1])
    c.rect(4, 26, 7, 27, stl[4])
    c.px(4, 26, ibu[6])

    # Front-right splayed tripod leg -> footpad (x=19..28, y=21..28)
    c.line(19, 21, 25, 26, kur[1])
    c.line(19, 22, 24, 27, kur[1])
    c.line(20, 21, 25, 25, stl[4])
    c.px(22, 23, org[4])
    c.rect(23, 25, 28, 28, kur[1])
    c.rect(24, 26, 27, 27, stl[3])

    # Front-center hydraulic stabilizer claw (x=14..17, y=23..28)
    c.rect(14, 23, 17, 28, kur[1])
    c.rect(15, 24, 16, 27, stl[4])
    c.px(15, 26, org[5])

    # --- 2) Telemetry Stub Antenna on Rear-Left (x=9..10, y=1..5) ---
    c.vline(9, 2, 5, stl[4])
    c.px(9, 1, tel[5])

    # --- 3) 3/4 Armored Turret Head Pod & Twin Pulse-Laser Barrels (x=5..26, y=4..18) ---
    c.rect(9, 4, 22, 18, kur[1])
    c.rect(8, 6, 23, 17, kur[1])

    # 3/4 Sculpted White Ceramic Top Carapace (y=5..10 -> 6px deep top plane!)
    c.rect(10, 5, 21, 10, whi[5])
    c.rect(9, 6, 22, 10, whi[5])
    c.hline(10, 19, 5, whi[4])
    c.hline(10, 18, 6, whi[6])   # top-left daylight gleam
    c.vline(22, 6, 10, cwh[3])
    # Recessed dark cooling slots on rear top
    c.hline(13, 15, 6, kur[2])
    c.hline(17, 19, 6, kur[2])
    # Crisp front brow bevel (y=10)
    c.hline(9, 21, 10, whi[6])

    # Recessed Front Optical Sensor Bay (x=10..21, y=11..16)
    c.rect(10, 11, 21, 16, kur[0])
    c.hline(10, 21, 17, kur[3])
    # Large Glowing Red Target-Acquisition Eye (x=11..15, y=12..15)
    c.rect(11, 12, 15, 15, red[2])
    c.rect(12, 12, 14, 14, red[4])
    c.px(12, 12, whi[6])  # crisp lens specular
    c.px(13, 13, red[5])
    # Paired Glowing Cyan Rangefinder Optic (x=17..19, y=13..15)
    c.rect(17, 13, 19, 15, tel[3])
    c.px(18, 13, gls[6])
    c.px(18, 14, tel[5])

    # Twin Flanking Heavy Laser Gun Pods & Barrels (left x=4..8, right x=23..27, y=10..17)
    for gx0, gx1, is_l in ((4, 8, True), (23, 27, False)):
        c.rect(gx0, 10, gx1, 17, kur[1])
        c.rect(gx0 + 1, 11, gx1 - 1, 12, ibu[6] if is_l else stl[4])  # 3/4 pod top
        c.rect(gx0 + 1, 13, gx1 - 1, 16, kur[3])
        # Projecting muzzle & glowing cyan cooling vent
        c.px(gx0 + 2, 14, tel[5])
        c.rect(gx0 + 1, 16, gx1 - 1, 18, kur[1])
        c.px(gx0 + 2, 17, ibu[7])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-arm-shield (2x2 = 32x32, Class A)
# Vertical rack recharging translucent blue energy riot shields and stun
# batons.
# ---------------------------------------------------------------------------
def make_arm_shield() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 30, 30, asp[0])
    c.hline(5, 29, 30, asp[1])

    # --- 1) Rear Charging Rack Frame & 3/4 Induction Base Pedestal ---
    # Rear upright frame header (x=4..27, y=3..9 -> 4px 3/4 top bar)
    c.rect(4, 3, 27, 9, kur[1])
    c.rect(5, 4, 26, 6, stl[4])
    c.hline(5, 26, 6, ibu[6])
    c.hline(5, 26, 7, kur[3])

    # Heavy 3/4 Charging Base Dock (x=2..29, y=20..28)
    c.rect(2, 20, 29, 28, kur[0])
    c.rect(3, 21, 28, 24, stl[4])  # 4px 3/4 top deck surface
    c.hline(3, 28, 21, stl[3])
    c.hline(3, 28, 24, ibu[6])     # crisp front deck lip
    # Front base elevation with charge LEDs
    c.rect(3, 25, 28, 27, kur[2])
    c.hline(5, 10, 26, tel[5])
    c.hline(13, 18, 26, tel[5])
    c.px(24, 26, grn[4])
    c.px(26, 26, grn[4])

    # --- 2) Two Upright Curved Translucent Blue Energy Riot Shields (y=6..23) ---
    # Shield 1 (x=4..11) and Shield 2 (x=13..20)
    for sx0 in (4, 13):
        sx1 = sx0 + 7
        # Outer dark-sapphire emitter contour (chamfered riot-shield corners)
        c.rect(sx0 + 1, 6, sx1 - 1, 23, nav[1])
        c.rect(sx0, 8, sx1, 21, nav[1])
        # Brushed titanium top & bottom emitter caps (3/4 top cap y=6..8)
        c.rect(sx0 + 1, 6, sx1 - 1, 8, ibu[6])
        c.hline(sx0 + 2, sx1 - 2, 6, whi[6])
        c.hline(sx0 + 1, sx1 - 1, 22, stl[4])
        c.hline(sx0 + 1, sx1 - 1, 23, tel[5])  # glowing induction contact strip!

        # Translucent sapphire-blue energy barrier pane (y=9..21)
        c.rect(sx0 + 1, 9, sx1 - 1, 21, blu[3])
        c.vline(sx0 + 1, 9, 21, gls[5])  # bright left refraction rim
        c.vline(sx1 - 1, 9, 21, blu[2])  # deeper right rim
        # Inner central metallic handle boss visible through translucent energy
        c.rect(sx0 + 3, 13, sx0 + 4, 17, nav[2])
        c.px(sx0 + 3, 14, stl[5])
        # Crisp diagonal hexagonal forcefield shimmer glints
        c.px(sx0 + 2, 10, whi[6])
        c.px(sx0 + 3, 11, gls[6])
        c.px(sx0 + 5, 18, gls[5])
        c.px(sx0 + 4, 19, blu[5])

    # --- 3) Right-Side Stun Baton Charging Holsters (x=22..28, y=7..23) ---
    c.rect(22, 8, 28, 22, kur[2])
    c.vline(22, 8, 22, stl[3])
    # Two vertical shock batons docked at x=23..24 and x=26..27
    for bx in (23, 26):
        # Ergonomic dark grip & crossguard at top (y=7..11)
        c.rect(bx, 7, bx + 1, 10, kur[3])
        c.px(bx, 7, stl[5])
        c.hline(bx - 1, bx + 1, 11, ibu[5])
        # Glowing electric-cyan stun shaft (y=12..21)
        c.vline(bx, 12, 21, tel[5])
        c.vline(bx + 1, 12, 21, gls[4])
        c.px(bx, 13, whi[6])
        c.px(bx, 17, whi[6])
        # Induction cup at base (y=22..23)
        c.rect(bx, 22, bx + 1, 23, kur[1])
        c.px(bx, 22, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-arm-target (2x3 = 32x48, Class A)
# Floor emitter projecting a crisp translucent cyan humanoid combat practice
# target.
# ---------------------------------------------------------------------------
def make_arm_target() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow around octagonal floor projector
    c.rect(5, 44, 28, 46, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Octagonal 3/4 Floor Hologram Emitter Pad (x=4..27, y=34..45) ---
    c.rect(6, 34, 25, 45, kur[0])
    c.rect(4, 36, 27, 43, kur[0])

    # 3/4 Flat Octagonal Top Deck of Emitter (y=35..41 -> 7px deep top plane!)
    c.rect(7, 35, 24, 41, stl[4])
    c.rect(5, 36, 26, 40, stl[4])
    c.hline(7, 24, 35, stl[3])
    c.hline(6, 25, 41, ibu[6])  # sunlit front octagonal bevel
    # Amber range-safety stripes on left & right emitter wings
    c.rect(5, 37, 7, 39, org[4])
    c.px(6, 38, kur[1])
    c.rect(24, 37, 26, 39, org[3])
    c.px(25, 38, kur[1])

    # Recessed Glowing Cyan Projection Lens Ring (x=9..22, y=36..40)
    c.rect(9, 36, 22, 40, kur[1])
    c.rect(10, 37, 21, 39, tel[4])
    c.rect(12, 37, 19, 39, gls[6])
    c.hline(14, 17, 38, whi[6])

    # Front Emitter Skirt (y=42..44)
    c.rect(6, 42, 25, 44, kur[2])
    c.hline(12, 19, 43, tel[4])
    c.px(8, 43, red[4])

    # --- 2) Upward Holographic Projection Rays (y=30..36) ---
    for ry, lx, rx in ((36, 11, 20), (35, 10, 21), (34, 10, 21), (33, 9, 22)):
        c.px(lx, ry, tel[3])
        c.px(rx, ry, tel[3])
    c.vline(15, 33, 36, gls[5])
    c.vline(16, 33, 36, tel[4])

    # --- 3) Crisp Translucent Cyan Humanoid Combat Practice Target (y=3..33) ---
    # Fill silhouette mask coordinates for tactical humanoid target (head, shoulders, torso, hip/stance)
    def in_target(x: int, y: int) -> bool:
        # Head (y=4..9, x=13..18 rounded)
        if 4 <= y <= 9:
            if y in (4, 9):
                return 14 <= x <= 17
            return 13 <= x <= 18
        # Neck (y=10, x=14..17)
        if y == 10:
            return 14 <= x <= 17
        # Broad tactical shoulders & upper torso (y=11..21, x=8..23 chamfered)
        if 11 <= y <= 21:
            if y == 11:
                return 10 <= x <= 21
            if y == 12:
                return 9 <= x <= 22
            return 8 <= x <= 23
        # Waist & lower torso (y=22..26, x=10..21)
        if 22 <= y <= 26:
            return 10 <= x <= 21
        # Split tactical leg silhouette tapering into holo beam (y=27..32)
        if 27 <= y <= 32:
            return (11 <= x <= 14) or (17 <= x <= 20)
        return False

    # Render scanline translucent cyan hologram body + bright glowing rim
    for y in range(4, 33):
        for x in range(8, 24):
            if not in_target(x, y):
                continue
            is_edge = not (
                in_target(x - 1, y)
                and in_target(x + 1, y)
                and in_target(x, y - 1)
                and in_target(x, y + 1)
            )
            if is_edge:
                c.px(x, y, gls[6] if (x + y) % 3 != 0 else tel[5])
            else:
                # Translucent scanlines: alternating deep-holo navy/glass & bright teal scan bar
                c.px(x, y, tel[3] if y % 2 == 0 else gls[1])

    # Headshot scoring diamond (x=15..16, y=6..7)
    c.rect(15, 6, 16, 7, red[4])
    c.px(15, 6, whi[6])

    # Center-Mass Concentric Bullseye Reticle on Chest (x=12..19, y=14..21)
    c.frame(12, 14, 19, 21, tel[5])
    c.px(12, 14, gls[2])
    c.px(19, 14, gls[2])
    c.px(12, 21, gls[2])
    c.px(19, 21, gls[2])
    # Inner glowing crimson bullseye & crosshair ticks
    c.rect(14, 16, 17, 19, red[3])
    c.hline(15, 16, 17, whi[6])
    c.hline(15, 16, 18, red[5])
    c.hline(10, 11, 17, gls[6])
    c.hline(20, 21, 17, gls[6])
    c.vline(15, 12, 13, gls[6])
    c.vline(15, 22, 23, gls[6])

    # Floating holographic range-telemetry brackets `[ ]` flanking shoulders
    for bx, dx in ((5, 1), (26, -1)):
        c.vline(bx, 13, 19, tel[4])
        c.px(bx + dx, 13, gls[6])
        c.px(bx + dx, 19, gls[6])
    # Floating hit-score indicator pips above right shoulder
    c.hline(22, 25, 7, tel[5])
    c.hline(23, 25, 9, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-arm-brief (3x2 = 48x32, Class A)
# Illuminated wide tactical mission display mounted on a wheeled steel easel.
# ---------------------------------------------------------------------------
def make_arm_brief() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under left & right wheeled easel outriggers
    c.rect(4, 28, 13, 30, asp[0])
    c.rect(35, 28, 44, 30, asp[0])
    c.hline(13, 35, 29, asp[0])

    # --- 1) Wheeled Steel Easel Stand & Outrigger Feet (y=21..30) ---
    for fx0, is_l in ((5, True), (37, False)):
        # 3/4 depth stabilizer bar extending front-to-back (y=24..29)
        c.rect(fx0, 24, fx0 + 5, 28, kur[1])
        c.rect(fx0 + 1, 25, fx0 + 4, 27, stl[4] if is_l else stl[3])
        # Rear & front locking caster wheels
        c.rect(fx0, 23, fx0 + 1, 25, kur[2])
        c.rect(fx0 + 3, 28, fx0 + 5, 30, kur[1])
        c.px(fx0 + 4, 29, stl[5])
        # Vertical easel post rising into board
        px = fx0 + 2
        c.rect(px, 21, px + 2, 26, stl[3])
        c.vline(px, 21, 26, ibu[6])

    # Horizontal lower easel cross-brace
    c.hline(9, 38, 26, stl[2])
    c.hline(9, 38, 27, kur[1])

    # --- 2) Wide Illuminated Tactical Smart-Whiteboard Housing (x=4..43, y=2..23) ---
    c.rect(4, 2, 43, 23, kur[1])

    # 3/4 Brushed-Titanium Top Bezel Plane (y=3..6 -> 4px deep top housing + overhead sensor!)
    c.rect(5, 3, 42, 5, stl[4])
    c.hline(5, 42, 3, stl[3])
    c.hline(5, 42, 6, ibu[7])  # crisp front bezel edge
    # Central top holographic camera/projector bar (x=19..28, y=1..4)
    c.rect(19, 1, 28, 4, kur[1])
    c.hline(20, 27, 2, ibu[6])
    c.hline(21, 26, 3, tel[5])
    c.px(23, 3, whi[6])

    # Side aluminum bezels
    c.vline(5, 6, 21, ibu[6])
    c.vline(42, 6, 21, stl[3])

    # --- 3) Split Tactical Mission Screen (x=6..41, y=7..20) ---
    # Left 2/3 (x=6..29): Backlit Cool-White Smart-Whiteboard with Tactical Battle Plan
    c.rect(6, 7, 29, 20, whi[5])
    c.hline(6, 29, 7, cwh[3])  # subtle top inner bezel shadow
    # Faint tactical grid lines
    for gx in (12, 18, 24):
        c.vline(gx, 8, 19, cwh[4])
    for gy in (11, 16):
        c.hline(7, 28, gy, cwh[4])

    # Station room schematic boxes + breach objective
    c.frame(8, 9, 14, 14, stl[3])
    c.frame(21, 12, 27, 18, stl[3])
    # Red hostile objective crosshair inside right room
    c.rect(23, 14, 25, 16, red[4])
    c.px(24, 15, whi[6])
    # Blue squad flanking assault arrows across whiteboard
    c.hline(15, 20, 11, blu[3])
    c.vline(20, 11, 13, blu[3])
    c.px(19, 12, blu[4])
    c.hline(11, 19, 17, blu[4])
    c.px(18, 16, blu[3])
    c.px(10, 11, tel[3])  # friendly squad icon

    # Right 1/3 (x=30..41): Dark-Navy Holographic Telemetry Sidebar
    c.vline(30, 7, 20, stl[2])
    c.rect(31, 7, 41, 20, nav[1])
    # Mini circular cyan radar & squad status bars
    c.rect(34, 9, 38, 13, gls[2])
    c.hline(35, 37, 9, tel[5])
    c.hline(35, 37, 13, tel[4])
    c.px(36, 11, whi[6])
    c.px(37, 10, red[4])
    c.hline(33, 39, 15, tel[5])
    c.hline(33, 37, 17, gls[5])
    c.hline(33, 38, 19, org[4])

    # --- 4) Projecting 3/4 Marker & Digital Stylus Tray (x=7..40, y=21..23) ---
    c.rect(7, 21, 40, 23, stl[3])
    c.hline(7, 40, 21, ibu[6])
    # Tiny glowing digital pens & eraser resting on tray
    c.hline(11, 14, 21, red[4])
    c.hline(17, 20, 21, blu[4])
    c.rect(25, 20, 28, 21, kur[2])  # magnetic board eraser

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-arm-barric (3x2 = 48x32, Class A)
# Heavy angled steel deployable cover wall with reinforced blast viewport.
# ---------------------------------------------------------------------------
def make_arm_barric() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 46, 30, asp[0])
    c.hline(5, 44, 30, asp[1])

    # Non-rectangular crenellated deployable cover silhouette:
    # Center raised shield (x=12..35, y=3..28) + Angled side folding wings (x=2..11 & x=36..45, y=6..27)
    c.rect(12, 3, 35, 28, kur[0])
    c.rect(2, 6, 11, 27, kur[0])
    c.rect(36, 6, 45, 27, kur[0])

    # --- 1) 3/4 Sloped Ballistic Top Armor Coping (y=4..12 -> 8-9px deep top armor!) ---
    # Center turret shield 3/4 top bevel (x=13..34, y=4..10)
    c.rect(13, 4, 34, 9, stl[5])
    c.hline(13, 34, 4, stl[3])
    c.hline(13, 34, 5, ibu[6])
    # Top carry handles on center shield
    c.rect(15, 5, 19, 6, kur[2])
    c.rect(28, 5, 32, 6, kur[2])
    c.hline(13, 34, 10, ibu[7])  # crisp sunlit front armor crest

    # Left wing 3/4 top armor slope (x=3..11, y=7..12)
    c.rect(3, 7, 11, 11, stl[4])
    c.hline(3, 11, 7, stl[3])
    c.vline(3, 7, 11, ibu[6])
    c.hline(3, 11, 12, ibu[6])

    # Right wing 3/4 top armor slope (x=36..44, y=7..12)
    c.rect(36, 7, 44, 11, stl[3])
    c.hline(36, 44, 7, stl[2])
    c.hline(36, 44, 12, stl[5])

    # Heavy vertical folding hinge knuckles at x=11..12 and x=35..36
    for hx in (11, 35):
        c.rect(hx, 6, hx + 1, 27, kur[1])
        for hy in (8, 14, 20, 25):
            c.hline(hx, hx + 1, hy, ibu[5])

    # --- 2) Reinforced Ballistic Blast Viewport in Center Shield (x=17..30, y=7..14) ---
    c.rect(17, 7, 30, 14, kur[1])
    c.frame(17, 7, 30, 14, kur[2])
    # Thick laminated cyan armored viewport glass
    c.rect(19, 9, 28, 12, gls[4])
    c.hline(19, 28, 9, gls[2])
    c.hline(19, 28, 12, tel[5])
    c.line(20, 11, 22, 9, whi[6])  # diagonal ballistic glass glint
    c.line(24, 12, 26, 10, gls[6])
    # Corner mounting bolts
    for bx, by in ((18, 8), (29, 8), (18, 13), (29, 13)):
        c.px(bx, by, ibu[6])

    # --- 3) Layered Front Reactive-Armor Elevation & Hazard Chevron Skirt (y=11..27) ---
    # Center lower front armor (x=13..34, y=15..26)
    c.rect(13, 15, 34, 22, kur[3])
    c.hline(13, 34, 15, stl[4])
    # Recessed gun-port / reactive armor seam
    c.rect(19, 17, 28, 20, kur[2])
    c.hline(20, 27, 17, kur[1])
    c.hline(20, 27, 20, stl[4])

    # Side wing front plates (x=3..10 and x=37..44, y=13..25)
    c.rect(3, 13, 10, 22, kur[3])
    c.vline(3, 13, 22, stl[4])
    c.rect(5, 15, 9, 19, kur[2])

    c.rect(37, 13, 44, 22, kur[2])
    c.rect(38, 15, 42, 19, kur[1])
    c.hline(38, 42, 19, stl[3])

    # High-visibility amber-and-dark hazard chevron blast skirt across base (y=23..25)
    for x in range(3, 45):
        if x in (11, 12, 35, 36):
            continue
        for y in range(23, 26):
            stripe = ((x + y) // 2) % 2 == 0
            c.px(x, y, (org[4] if x < 36 else org[3]) if stripe else kur[1])

    # Four heavy anchored steel deck-claw feet (y=26..29)
    for cx0 in (4, 14, 30, 40):
        c.rect(cx0, 26, cx0 + 3, 29, kur[1])
        c.rect(cx0 + 1, 26, cx0 + 2, 28, stl[4])
        c.px(cx0 + 1, 26, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-arm-cell-dc (2x1 = 32x16, Class C, decal=true)
# Walkable deck decal of spent metallic thermal clips and scorch flecks.
# ---------------------------------------------------------------------------
def make_arm_cell_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    asp = R["asphalt"]
    pav = R["pavement"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]

    # Flat walkable firing-range ground decal: irregular plasma scorch smudges
    c.ellipse(10.0, 8.5, 5.2, 3.0, asp[2])
    c.ellipse(9.5, 8.5, 3.4, 1.9, asp[1])
    c.ellipse(21.5, 7.5, 5.5, 3.2, pav[2])
    c.ellipse(21.5, 7.5, 3.5, 2.0, asp[1])

    # Tiny scattered carbon scorch flecks & cooled slag specks on deck
    for sx, sy, sc in [
        (3, 10, asp[2]), (4, 6, pav[2]), (7, 12, asp[1]), (13, 12, pav[2]),
        (15, 4, asp[2]), (18, 12, asp[1]), (25, 3, pav[2]), (28, 8, asp[2]),
        (27, 12, pav[1]), (12, 7, cha[3]), (20, 10, cha[3]),
    ]:
        c.px(sx, sy, sc)

    # Clip 1 (x=5..11, y=7..9): Horizontal spent rifle thermal heatsink clip
    c.rect(5, 7, 11, 9, kur[2])
    c.hline(6, 10, 7, stl[5])     # brushed metal upper cylinder edge
    c.px(7, 8, cha[5])            # copper heatsink fin 1
    c.px(9, 8, cha[4])            # copper heatsink fin 2
    c.px(10, 8, tel[2])           # dim depleted teal indicator

    # Clip 2 (x=11..15, y=2..5): Diagonal ejected carbine cell
    c.line(11, 5, 14, 2, kur[2])
    c.line(12, 5, 15, 2, stl[4])
    c.px(13, 3, cha[5])
    c.px(14, 3, org[3])           # residual warm copper glow

    # Clip 3 (x=14..20, y=9..11): Spent heavy plasma cartridge
    c.rect(14, 9, 20, 11, kur[1])
    c.hline(15, 19, 9, ibu[5])
    c.hline(15, 19, 10, stl[3])
    c.px(16, 10, asp[0])          # vented dark slot
    c.px(18, 10, asp[0])
    c.px(19, 9, cha[5])           # bronze collar

    # Clip 4 (x=20..25, y=4..6): Compact sidearm energy clip
    c.rect(20, 4, 25, 6, kur[2])
    c.hline(21, 24, 4, stl[5])
    c.px(22, 5, gls[3])           # faded dark-cyan cell window
    c.px(23, 5, cha[4])

    # Clip 5 (x=24..28, y=9..11): Small spent copper thermal cap
    c.rect(24, 9, 27, 11, kur[2])
    c.px(25, 9, cha[6])
    c.px(26, 10, cha[4])
    c.px(24, 10, stl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-arm-suit", 2, 3, "Class A", make_arm_suit),
    ("sf-w01-arm-rack", 3, 3, "Class A", make_arm_rack),
    ("sf-w01-arm-crate", 2, 2, "Class A", make_arm_crate),
    ("sf-w01-arm-bench", 3, 2, "Class A", make_arm_bench),
    ("sf-w01-arm-turret", 2, 2, "Class A", make_arm_turret),
    ("sf-w01-arm-shield", 2, 2, "Class A", make_arm_shield),
    ("sf-w01-arm-target", 2, 3, "Class A", make_arm_target),
    ("sf-w01-arm-brief", 3, 2, "Class A", make_arm_brief),
    ("sf-w01-arm-barric", 3, 2, "Class A", make_arm_barric),
    ("sf-w01-arm-cell-dc", 2, 1, "Class C (decal)", make_arm_cell_dc),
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
        "SF01 Bridge, Medbay & Lab - Batch sf01_b09 Armory, Exosuit Bay & Firing Range (4x QA + 1x | hunter-gate.json)",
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

        short_id = item_id.replace("sf-w01-", "")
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
