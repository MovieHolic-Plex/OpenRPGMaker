#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b03.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b03
Title: 방사능 발전소·원자로 제어실 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def outline_opaque(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def stamp_trefoil_5x5(c: Canvas, cx: int, cy: int, bg: RGBA, fg: RGBA) -> None:
    """Stamp a crisp 5x5 radiation trefoil symbol onto a hazard sign/drum."""
    c.rect(cx - 2, cy - 2, cx + 2, cy + 2, bg)
    c.px(cx, cy, fg)
    c.px(cx - 2, cy - 2, fg)
    c.px(cx - 1, cy - 2, fg)
    c.px(cx + 1, cy - 2, fg)
    c.px(cx + 2, cy - 2, fg)
    c.px(cx, cy + 2, fg)
    c.px(cx - 1, cy + 2, fg)
    c.px(cx + 1, cy + 2, fg)


# ---------------------------------------------------------------------------
# 1. wl-w02-rad-con — 64x32px (4x2, Class B)
# 원자로 제어봉 콘솔 — Wide nuclear control desk with blinking amber warning lights and dials.
# ---------------------------------------------------------------------------
def make_rad_con() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    grn = R["green"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(31.5, 29.0, 29.5, 2.2, ink[0])
    c.rect(4, 28, 59, 30, ink[0])

    # Main 3/4 Steel Reactor Control Console Housing (x=3..60, y=3..29)
    c.rect(3, 3, 60, 29, kur[0])

    # Upper Flat Back Hood Cap (3/4 top rim: y=3..6, x=4..59)
    c.rect(4, 4, 59, 6, stl[4])
    c.hline(4, 59, 4, stl[6])  # top-left catchlight
    c.vline(4, 4, 15, stl[5])
    c.hline(4, 59, 6, stl[2])
    # Rust patches on top hood
    c.rect(14, 4, 17, 5, cha[4])
    c.px(15, 5, cha[3])
    c.rect(46, 5, 49, 6, cha[3])

    # Slanted Instrument & Annunciator Backboard (y=7..14, x=5..58)
    c.rect(5, 7, 58, 14, til[1])
    c.hline(5, 58, 7, kur[0])
    # Left section: 3 Round Analog Reactor Pressure & Flux Dials (x=7..23)
    for dx in (9, 15, 21):
        c.rect(dx - 2, 8, dx + 2, 12, kur[0])
        c.rect(dx - 1, 9, dx + 1, 11, crm[5])
        c.px(dx - 1, 9, crm[6])
        # Needle
        if dx == 15:
            c.px(dx, 10, red[3])
            c.px(dx + 1, 9, red[4])
        else:
            c.px(dx, 10, ink[1])
            c.px(dx - 1, 10, ink[0])

    # Center section: Dark CRT Core Map Display + Blinking Amber Warning Matrix (x=25..41)
    c.rect(25, 8, 35, 13, kur[0])
    c.rect(26, 9, 34, 12, gls[1])
    # Core grid + amber hotspot & crack
    c.hline(27, 33, 10, grn[3])
    c.vline(30, 9, 12, grn[4])
    c.rect(30, 10, 31, 11, aka[6])  # overheating core cell
    c.line(27, 12, 31, 9, gls[5])  # screen crack

    # Blinking Amber & Red Annunciator Tile Grid (x=37..46, y=8..13)
    alarm_cols = [
        [aka[6], cha[7], red[4], kur[2]],
        [cha[6], aka[7], aka[5], grn[3]],
    ]
    for ry, row_c in enumerate(alarm_cols):
        for rx, acol in enumerate(row_c):
            ax = 37 + rx * 2
            ay = 9 + ry * 2
            c.rect(ax, ay, ax + 1, ay + 1, acol)

    # Right section: Vertical Rod Position Bargraphs & Hazard Placard (x=48..57)
    c.rect(48, 8, 56, 13, kur[0])
    for bx, bh, bcol in ((49, 10, grn[4]), (51, 9, cha[6]), (53, 8, red[4]), (55, 11, cha[5])):
        c.vline(bx, 9, 12, kur[2])
        c.vline(bx, bh, 12, bcol)

    # Horizontal 3/4 Operator Control Desk Ledge (y=15..19, x=3..60)
    c.hline(4, 59, 15, kur[0])
    c.rect(4, 16, 59, 19, stl[3])
    c.hline(4, 59, 16, stl[5])
    # Control rod slide levers, toggle switches, and guarded red/yellow SCRAM button
    for lx in (8, 12, 16, 20):
        c.vline(lx, 17, 18, kur[0])
        c.px(lx, 17 if lx != 16 else 18, stl[6])
    # Guarded SCRAM mushroom button with yellow/black hazard ring (x=27..31, y=16..18)
    c.rect(27, 16, 31, 18, cha[6])
    c.px(27, 17, kur[0])
    c.px(31, 17, kur[0])
    c.rect(28, 17, 30, 18, red[3])
    c.px(29, 17, red[5])
    # Clipboard / keyswitches & amber beacon on right desk ledge
    c.rect(36, 17, 42, 18, kur[1])
    for kx in (37, 39, 41):
        c.px(kx, 17, aka[6] if kx == 39 else stl[5])
    c.rect(47, 16, 52, 18, crm[4])  # log sheet
    c.hline(48, 51, 17, ink[2])
    c.rect(55, 16, 57, 18, aka[6])  # bright amber corner warning lamp
    c.px(56, 16, aka[7])

    # Crisp 3/4 Front Lip & Vertical Steel Cabinet Apron (y=20..28)
    c.hline(4, 59, 20, kur[0])
    c.rect(4, 21, 59, 28, stl[2])
    # Side pedestal cabinets (left x=4..18, right x=45..59) + recessed center knee/cable bay (x=19..44)
    for sx0, sx1 in ((5, 17), (46, 58)):
        c.rect(sx0, 21, sx1, 27, stl[2])
        c.frame(sx0, 21, sx1, 27, kur[1])
        c.hline(sx0 + 1, sx1 - 1, 21, stl[4])
        # Louver vents
        for vy in (23, 25):
            c.hline(sx0 + 3, sx1 - 3, vy, kur[0])
    # Rust streaks on left & right cabinets
    c.vline(16, 22, 26, cha[3])
    c.px(15, 24, cha[4])
    c.vline(48, 22, 27, cha[3])

    # Center recessed knee bay with popped access panel & dangling cables (x=19..44, y=21..28)
    c.rect(19, 21, 44, 28, kur[1])
    c.hline(19, 44, 21, kur[0])
    c.rect(22, 22, 34, 27, stl[1])
    c.frame(22, 22, 34, 27, kur[0])
    # Hazard chevron strip along lower kickplate
    for hx in range(36, 44):
        c.px(hx, 26, cha[6] if (hx % 2 == 0) else kur[0])
        c.px(hx, 27, cha[5] if (hx % 2 == 1) else kur[0])
    # Dangling red & yellow ribbon wires from pried panel
    c.line(33, 23, 36, 28, red[3])
    c.line(34, 24, 38, 28, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-rad-pyl — 32x48px (2x3, Class A)
# 방사능 경고 표지 기둥 — Yellow-and-black radiation hazard pylon with rusted beacon light.
# ---------------------------------------------------------------------------
def make_rad_pyl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(15.5, 44.2, 10.5, 2.4, ink[0])

    # Heavy Octagonal Concrete & Bolted Steel Pedestal Base (x=6..25, y=34..45)
    c.rect(6, 36, 25, 44, kur[0])
    # 3/4 Top plane of concrete base (y=34..37, x=7..24)
    c.rect(7, 34, 24, 37, kur[0])
    c.rect(8, 35, 23, 37, con[3])
    c.hline(8, 23, 35, con[5])
    # Front vertical concrete plinth face (y=38..43)
    c.rect(7, 38, 24, 43, con[2])
    c.vline(7, 38, 43, con[4])
    c.vline(24, 38, 43, con[1])
    c.hline(7, 24, 38, kur[0])
    # Cracks & anchor bolt plate at base of pylon
    c.line(19, 39, 21, 43, con[0])
    c.rect(10, 34, 21, 36, stl[2])
    c.px(11, 35, stl[5])
    c.px(20, 35, stl[5])

    # Tall Steel Pylon Column painted in Weathered Yellow/Black Hazard Chevrons (x=11..20, y=10..35)
    c.rect(11, 10, 20, 35, kur[0])
    for y in range(11, 35):
        for x in range(12, 20):
            stripe = ((x + y) // 3) % 2 == 0
            if stripe:
                if x <= 13:
                    col = cha[7]
                elif x <= 17:
                    col = cha[6]
                else:
                    col = cha[4]
            else:
                col = kur[2] if x <= 14 else kur[1]
            c.px(x, y, col)
    # Rust corrosion blotches along lower shaft
    c.rect(17, 29, 19, 32, cha[3])
    c.px(13, 31, cha[4])

    # Mounted Square Diamond/Plate Radiation Warning Sign (x=7..24, y=15..27)
    c.rect(7, 15, 24, 27, kur[0])
    c.rect(8, 16, 23, 26, cha[6])
    c.hline(8, 23, 16, cha[7])  # top-left lit bevel
    c.vline(8, 16, 26, yel[5])
    c.hline(8, 23, 26, cha[4])
    c.frame(9, 17, 22, 25, kur[0])
    # Large crisp radiation trefoil emblem in center of sign (cx=15.5, cy=21)
    # Center dot
    c.rect(15, 20, 16, 21, kur[0])
    # Upper-left blade
    c.rect(11, 18, 13, 20, kur[0])
    c.px(14, 19, kur[0])
    # Upper-right blade
    c.rect(18, 18, 20, 20, kur[0])
    c.px(17, 19, kur[0])
    # Bottom center blade
    c.rect(14, 23, 17, 24, kur[0])
    c.px(15, 22, kur[0])
    c.px(16, 22, kur[0])
    # Rust drip from right bolt of placard
    c.px(21, 18, cha[3])
    c.vline(21, 19, 22, cha[4])

    # Top Rusted Caged Amber/Red Rotating Hazard Beacon (x=10..21, y=2..10)
    # Steel collar flange (y=9..10)
    c.rect(10, 9, 21, 10, kur[0])
    c.hline(11, 20, 9, stl[4])
    c.hline(11, 20, 10, cha[3])
    # Glass beacon dome inside rusted wire cage (x=12..19, y=3..8)
    c.rect(12, 3, 19, 8, kur[0])
    c.rect(13, 4, 18, 8, red[3])
    c.rect(13, 4, 16, 7, aka[5])
    c.rect(14, 4, 15, 6, aka[7])  # bright inner filament highlight
    # Wire guard cage ribs
    c.hline(12, 19, 3, cha[3])
    c.hline(11, 20, 6, stl[2])
    c.vline(15, 3, 8, cha[2])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-rad-csk — 48x32px (3x2, Class B)
# 납 차폐 연료봉 수송통 — Finned heavy lead-lined nuclear waste cask on steel cradle.
# ---------------------------------------------------------------------------
def make_rad_csk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, ink[0])

    # Heavy Bolted I-Beam Steel Transport Skid & Saddle Cradles (x=4..43, y=22..29)
    c.rect(4, 25, 43, 29, kur[0])
    c.hline(5, 42, 26, stl[4])
    c.hline(5, 42, 27, stl[2])
    c.hline(5, 42, 28, cha[3])  # rusted bottom flange
    # Bolts along skid rail
    for bx in range(7, 42, 5):
        c.px(bx, 27, stl[5])
    # Left & Right upright steel cradle saddles (x=9..13, x=34..38, y=20..26)
    for sx in (9, 34):
        c.rect(sx, 20, sx + 4, 26, kur[0])
        c.rect(sx + 1, 21, sx + 3, 25, cha[5])  # hazard-painted saddle
        c.vline(sx + 1, 21, 25, cha[6])

    # Main Horizontal Cylindrical Lead-Shielded Cask Body (x=6..41, y=6..23)
    # Left 3/4 End-Cap Bolted Dome (x=4..10, y=7..22)
    c.ellipse(7.5, 14.5, 3.6, 7.6, kur[0])
    c.ellipse(7.8, 14.5, 2.7, 6.6, stl[3])
    c.ellipse(7.4, 13.5, 1.8, 4.8, stl[5])
    # End-cap trunnion lifting lug jutting left (x=2..5, y=13..16)
    c.rect(2, 13, 5, 16, kur[0])
    c.hline(3, 5, 14, stl[5])
    c.hline(3, 5, 15, stl[2])

    # Central Barrel Core (x=9..38, y=7..22)
    c.rect(9, 7, 38, 22, kur[0])
    for y in range(8, 22):
        ry = (y - 8) / 13.0
        if ry < 0.18:
            col = ibu[6]
        elif ry < 0.38:
            col = stl[5]
        elif ry < 0.65:
            col = stl[3]
        elif ry < 0.85:
            col = stl[2]
        else:
            col = stl[1]
        c.hline(10, 37, y, col)

    # Dense Circumferential Cooling Fins (vertical ribs protruding 1px top & bottom!)
    for fx in (12, 15, 18, 29, 32, 35):
        c.vline(fx, 5, 23, kur[0])
        c.vline(fx + 1, 6, 22, stl[5])
        c.px(fx + 1, 6, stl[6])
        c.px(fx + 1, 21, stl[1])
        c.px(fx + 1, 22, kur[0])

    # Center Wide Hazard Band with Radiation Trefoil & Bolted Lifting Lugs (x=20..27, y=6..22)
    c.rect(20, 6, 27, 22, kur[0])
    for y in range(7, 22):
        col = cha[7] if y < 11 else (cha[6] if y < 17 else cha[4])
        c.hline(21, 26, y, col)
    # Black hazard border stripes on band
    c.vline(21, 7, 21, kur[1])
    c.vline(26, 7, 21, kur[1])
    # Crisp trefoil on center yellow band (cx=23, cy=14)
    stamp_trefoil_5x5(c, 23, 14, cha[6], kur[0])
    # Top lifting eye lugs on cask spine
    for lx in (13, 33):
        c.rect(lx, 4, lx + 2, 6, kur[0])
        c.px(lx + 1, 5, stl[5])

    # Right End-Cap Bolted Lid & Pressure Valve Plug (x=37..44, y=7..22)
    c.ellipse(40.2, 14.5, 3.6, 7.6, kur[0])
    c.ellipse(40.0, 14.5, 2.6, 6.5, stl[2])
    c.ellipse(39.8, 14.5, 1.6, 4.5, stl[3])
    # Ring of heavy bolts on right lid face
    for by in (9, 12, 17, 20):
        c.px(40, by, stl[5])
    # Right trunnion + red danger valve cap
    c.rect(42, 13, 45, 16, kur[0])
    c.hline(42, 44, 14, red[3])
    c.px(43, 14, red[4])
    # Rust weathering streak down lower cask belly
    c.vline(17, 17, 21, cha[3])
    c.px(31, 19, cha[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-rad-gei — 48x32px (3x2, Class B)
# 가이거 계수기 측정대 — Steel lab bench with analog Geiger counter, sample jars, and clipboard.
# ---------------------------------------------------------------------------
def make_rad_gei() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    grn = R["green"]
    crm = R["cream"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.2, ink[0])

    # --- 3/4 Stainless Steel Nuclear Lab Bench (x=3..44, y=11..29) ---
    # Raised stainless backsplash lip (y=10..11, x=4..43)
    c.rect(3, 10, 44, 21, kur[0])
    c.hline(4, 43, 11, stl[6])
    # 3/4 Flat Steel Benchtop (y=12..19, x=4..43)
    c.rect(4, 12, 43, 19, stl[4])
    c.hline(4, 43, 12, stl[5])
    c.vline(4, 12, 19, stl[5])
    c.hline(4, 43, 19, stl[6])  # crisp front stainless bevel
    c.hline(4, 43, 20, kur[0])
    # Slight rust/chemical stain on benchtop
    c.rect(25, 16, 28, 17, cha[4])

    # Front Steel Drawer Apron & Tubular Legs with Lower Shelf (y=21..29)
    for lx in (4, 41):
        c.rect(lx, 21, lx + 2, 29, kur[0])
        c.vline(lx + 1, 21, 28, stl[4])
    # Lower steel stretcher shelf (y=26..27, x=6..41)
    c.rect(6, 26, 41, 27, kur[0])
    c.hline(7, 40, 26, stl[2])
    # Two steel lab drawers under benchtop (x=7..23, x=24..40, y=21..24)
    c.rect(7, 21, 40, 24, kur[0])
    c.rect(8, 21, 22, 23, stl[2])
    c.rect(25, 21, 39, 23, stl[2])
    c.hline(13, 17, 22, stl[5])  # drawer pull
    c.hline(30, 34, 22, stl[5])

    # --- Props on 3/4 Benchtop ---
    # 1) Left: Heavy Yellow Analog Geiger-Muller Survey Meter + Coiled Probe (x=6..19, y=5..18)
    c.rect(6, 7, 17, 16, kur[0])
    # Top face of boxy Geiger counter (y=8..10) + carry handle arch (y=5..7)
    c.rect(7, 8, 16, 10, cha[7])
    c.rect(9, 5, 14, 7, kur[0])
    c.hline(10, 13, 5, stl[5])
    c.px(9, 6, stl[3])
    c.px(14, 6, stl[3])
    # Front face of Geiger counter with wide analog meter window & red needle (y=11..15)
    c.rect(7, 11, 16, 15, cha[5])
    c.rect(8, 11, 13, 14, crm[6])  # analog dial face
    c.px(10, 13, red[3])
    c.px(11, 12, red[4])  # spiking needle!
    c.px(15, 12, aka[6])  # glowing amber radiation pulse LED
    c.px(15, 14, kur[1])  # rotary range knob
    # Coiled black cable + Cylindrical silver GM Wand Probe resting at x=18..23, y=15..18
    c.line(17, 15, 19, 17, kur[1])
    c.px(18, 15, kur[1])
    c.rect(19, 16, 24, 18, kur[0])
    c.hline(20, 23, 17, stl[5])
    c.px(24, 17, red[4])  # red probe end-cap

    # 2) Center-Right: Two Sealed Glass Sample Jars with Glowing Radioactive Green Specimens (x=24..34, y=6..16)
    for jx, jh, glow in ((25, 6, grn[4]), (30, 8, grn[5])):
        c.rect(jx, jh, jx + 4, 15, kur[0])
        # Screw metal lid
        c.hline(jx + 1, jx + 3, jh, stl[5])
        c.hline(jx + 1, jx + 3, jh + 1, stl[3])
        # Glass jar upper body + glowing radioactive liquid/ore inside
        c.rect(jx + 1, jh + 2, jx + 3, 14, gls[3])
        c.rect(jx + 1, jh + 4, jx + 3, 14, grn[3])
        c.vline(jx + 2, jh + 4, 13, glow)
        c.px(jx + 1, jh + 2, gls[6])  # glass highlight

    # 3) Right: Angled Lab Clipboard with Yellowed Radiation Log & Pen (x=35..42, y=12..18)
    c.rect(35, 12, 42, 18, kur[0])
    c.rect(36, 13, 41, 17, wod[3])
    c.hline(38, 39, 12, stl[5])  # metal clip
    c.rect(36, 14, 40, 17, crm[5])
    c.hline(37, 39, 15, ink[2])
    c.hline(37, 39, 16, red[3])  # red warning underline

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-rad-lck — 48x48px (3x3, Class A)
# 황색 방호복 보관 캐비닛 — Tall yellow hazmat locker displaying folded radiation suit and hood.
# ---------------------------------------------------------------------------
def make_rad_lck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 20.5, 2.5, ink[0])

    # Main 3/4 Double-Bay Tall Steel Hazmat Locker (x=6..41, y=3..44)
    c.rect(6, 3, 41, 44, kur[0])

    # 3/4 Top Roof Plane of Locker (y=3..8, x=7..40)
    c.rect(7, 4, 40, 8, cha[6])
    c.hline(7, 40, 4, cha[7])  # bright top-left rim
    c.vline(7, 4, 43, cha[7])
    c.hline(7, 40, 8, cha[4])
    c.hline(7, 40, 9, kur[0])  # roof-to-front seam
    # Dusty box / spare filter canister sitting on top-left of locker roof (x=9..16, y=2..6)
    c.rect(9, 2, 16, 6, kur[0])
    c.rect(10, 3, 15, 5, stl[3])
    c.hline(10, 15, 3, stl[5])

    # Left Bay: Closed Weathered Yellow Steel Door with Louvers & Trefoil Sign (x=7..23, y=10..43)
    c.rect(7, 10, 23, 42, cha[5])
    c.vline(8, 10, 42, cha[6])
    c.vline(23, 10, 43, kur[0])  # center divider mullion
    # Louver vent slots top & bottom
    for vy in (12, 14, 16, 37, 39):
        c.hline(10, 20, vy, kur[1])
        c.hline(10, 20, vy + 1, cha[6])
    # Radiation hazard decal on left door (cx=15, cy=23)
    c.frame(12, 20, 18, 26, kur[0])
    stamp_trefoil_5x5(c, 15, 23, cha[7], kur[0])
    # Recessed chrome latch handle + rust patch
    c.rect(20, 25, 21, 29, kur[0])
    c.px(20, 26, stl[5])
    c.rect(9, 32, 12, 35, cha[3])  # rust corrosion patch
    c.px(10, 34, cha[2])

    # Right Bay: Open Interior Bay Displaying Hanging Yellow Hazmat Suit, Visor Hood & Boots (x=24..40, y=10..43)
    c.rect(24, 10, 39, 42, kur[1])  # dark locker interior cavity
    c.vline(40, 10, 42, cha[4])  # right outer cabinet frame
    # Upper shelf inside right bay (y=15, x=25..39) with green oxygen/filter cylinder
    c.hline(25, 39, 15, stl[3])
    c.rect(26, 11, 31, 14, grn[3])
    c.hline(27, 30, 11, grn[4])
    c.rect(34, 12, 37, 14, red[3])  # first-aid / dosimeter kit

    # Hanging NBC Yellow Radiation Hazmat Suit & Dark Visor Hood (x=26..38, y=17..36)
    # Hooded head with dark teal/blue curved polycarbonate visor (x=29..35, y=17..23)
    c.rect(29, 17, 35, 23, kur[0])
    c.rect(30, 18, 34, 22, yel[4])
    c.hline(30, 34, 18, yel[5])
    c.rect(30, 19, 34, 21, gls[1])  # dark protective visor shield
    c.hline(30, 32, 19, gls[4])  # visor specular reflection
    # Hazmat suit shoulders, torso & sleeves with charcoal seam seals (x=26..38, y=23..35)
    c.rect(26, 23, 38, 34, kur[0])
    c.rect(27, 24, 37, 33, cha[6])
    c.vline(27, 24, 32, yel[5])
    c.vline(32, 24, 33, kur[2])  # center front zipper seal
    c.vline(29, 27, 33, kur[1])  # sleeve crease
    c.vline(35, 27, 33, kur[1])
    # Dark rubber gauntlets at sleeve cuffs
    c.rect(27, 33, 28, 35, kur[2])
    c.rect(36, 33, 37, 35, kur[2])

    # Pair of heavy black rubber hazmat boots standing on locker floor (y=37..42)
    for bx in (27, 33):
        c.rect(bx, 37, bx + 3, 42, kur[0])
        c.rect(bx + 1, 38, bx + 2, 41, stl[2])
        c.hline(bx, bx + 2, 41, cha[5])  # yellow boot sole stripe

    # Locker kickplate & stub feet (y=42..44)
    c.hline(7, 40, 42, kur[0])
    c.hline(7, 40, 43, cha[3])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-rad-trb — 64x48px (4x3, Class A)
# 파손된 터빈 로터 축 — Exposed steel turbine rotor assembly with corroded blades.
# ---------------------------------------------------------------------------
def make_rad_trb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]

    # Ground contact shadow
    c.ellipse(31.5, 43.5, 29.5, 3.0, ink[0])

    # Heavy Concrete & Bolted Cast-Iron Lower Turbine Casing Cradle (x=4..59, y=25..44)
    c.rect(4, 27, 59, 43, kur[0])
    # Concrete foundation plinth at bottom (y=38..43)
    c.rect(5, 38, 58, 42, con[2])
    c.hline(5, 58, 38, con[4])
    c.line(21, 39, 24, 42, con[0])  # foundation crack

    # Open Lower Half-Shell Steel Casing Flange Rim (3/4 top rim at y=25..29, x=11..52)
    c.rect(11, 25, 52, 37, kur[0])
    c.rect(12, 26, 51, 29, stl[4])
    c.hline(12, 51, 26, stl[6])  # bright machined split-flange surface!
    # Row of heavy split-casing flange bolts along y=27
    for bx in range(14, 50, 4):
        c.px(bx, 27, kur[1])
        c.px(bx + 1, 27, stl[5])
    # Ribbed cast-steel front belly of lower turbine shell (y=30..37, x=12..51)
    c.rect(12, 30, 51, 37, stl[2])
    for rx in (18, 26, 37, 45):
        c.vline(rx, 30, 37, kur[1])
        c.vline(rx + 1, 30, 37, stl[4])
    # Dark cavernous turbine pit interior visible behind shaft (x=14..49, y=21..25)
    c.rect(14, 21, 49, 25, kur[1])

    # Left & Right Massive Bearing Pedestal Blocks (x=4..13 and x=50..59, y=16..38)
    for px0 in (4, 50):
        c.rect(px0, 16, px0 + 9, 38, kur[0])
        # Domed 3/4 bearing cap top
        c.rect(px0 + 1, 17, px0 + 8, 21, stl[4])
        c.hline(px0 + 2, px0 + 7, 17, stl[6])
        # Front face of pedestal with oil sight gauge & hazard stripe
        c.rect(px0 + 1, 22, px0 + 8, 37, stl[2])
        c.vline(px0 + 1, 22, 37, stl[4])
        c.rect(px0 + 3, 25, px0 + 6, 33, cha[3])  # rusted inspection plate
        c.px(px0 + 4, 19, cha[6])

    # Thick Horizontal Forged Steel Rotor Axle Shaft (x=2..61, y=19..25)
    c.rect(2, 19, 61, 25, kur[0])
    c.hline(3, 60, 20, ibu[7])
    c.hline(3, 60, 21, stl[5])
    c.hline(3, 60, 22, stl[3])
    c.hline(3, 60, 23, stl[2])
    c.hline(3, 60, 24, cha[2])

    # Five Multi-Stage Radial Bladed Turbine Rotor Discs (cx = 17, 24, 31, 38, 45)
    disc_specs = [
        (17, 11, False),  # high-pressure smaller stage
        (24, 13, True),   # damaged bent/missing blade gap
        (31, 15, False),  # largest low-pressure stage
        (38, 15, True),   # corroded & jagged stage
        (45, 12, False),
    ]
    for dcx, rad, damaged in disc_specs:
        y_top = 22 - rad
        y_bot = 22 + min(rad, 11)  # lower half sits inside open casing well!
        # Outer dark silhouette of 3/4 elliptical bladed disc (width ~5px)
        c.rect(dcx - 2, y_top, dcx + 2, y_bot, kur[0])
        for by in range(y_top + 1, y_bot):
            # Notch out broken missing blades if damaged
            if damaged and by in (y_top + 2, y_top + 3, y_top + 7):
                c.px(dcx - 2, by, None if by < 19 else kur[1])
                c.px(dcx + 2, by, None if by < 19 else kur[1])
                c.px(dcx, by, cha[3])
                continue
            # Serrated turbine blade texture alternating bright steel edge & shadow slot
            if by % 2 == 0:
                c.px(dcx - 1, by, stl[6] if by < 20 else stl[4])
                c.px(dcx, by, stl[4] if by < 22 else cha[4])
                c.px(dcx + 1, by, stl[2])
            else:
                c.px(dcx - 1, by, stl[3])
                c.px(dcx, by, kur[2])
                c.px(dcx + 1, by, cha[3] if damaged else kur[1])
        # Central hub collar where disc meets main shaft (y=18..26)
        c.rect(dcx - 2, 18, dcx + 2, 25, kur[0])
        c.rect(dcx - 1, 19, dcx + 1, 24, stl[4])
        c.px(dcx - 1, 19, ibu[7])
        if damaged:
            c.rect(dcx - 1, 22, dcx + 1, 24, cha[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-rad-trf — 48x48px (3x3, Class A)
# 고압 변압기 박스 — Industrial high-voltage transformer with ceramic insulators and cables.
# ---------------------------------------------------------------------------
def make_rad_trf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    con = R["concrete"]
    ced = R["cedar"]
    crm = R["cream"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow
    c.ellipse(23.5, 44.5, 21.0, 2.5, ink[0])

    # Concrete Pad Foundation (x=5..42, y=40..44)
    c.rect(5, 40, 42, 44, kur[0])
    c.rect(6, 41, 41, 43, con[2])
    c.hline(6, 41, 41, con[4])

    # Left & Right External Oil-Cooling Radiator Fin Banks (x=4..9 and x=38..43, y=18..39)
    for rx0, lit in ((4, True), (38, False)):
        c.rect(rx0, 18, rx0 + 5, 39, kur[0])
        c.hline(rx0 + 1, rx0 + 4, 19, stl[5] if lit else stl[3])
        for fx in (rx0 + 1, rx0 + 3):
            c.vline(fx, 20, 38, til[4] if lit else til[2])

    # Main Heavy Steel Transformer Tank Body (x=9..38, y=14..40)
    c.rect(9, 14, 38, 40, kur[0])
    # 3/4 Top Lid Plane of Transformer (y=14..20, x=10..37)
    c.rect(10, 15, 37, 20, til[3])
    c.hline(10, 37, 15, stl[5])  # top-left catchlight
    c.vline(10, 15, 39, stl[4])
    c.hline(10, 37, 20, stl[5])  # front top bevel
    c.hline(10, 37, 21, kur[0])  # crisp 3/4 plane break

    # Cylindrical Conservator Expansion Tank mounted on back-right top (x=26..37, y=10..15)
    c.rect(26, 10, 37, 15, kur[0])
    c.rect(27, 11, 36, 14, stl[3])
    c.hline(27, 36, 11, stl[5])

    # Three Ribbed Porcelain Ceramic HV Bushings + Frayed Power Cables (cx = 14, 21, 29, y=2..17)
    for bx in (14, 21, 29):
        # Bushing mounting flange on lid
        c.rect(bx - 2, 15, bx + 2, 17, kur[0])
        c.hline(bx - 1, bx + 1, 16, stl[4])
        # Stacked ribbed brown/cream glazed ceramic insulator skirts (y=5..15)
        for sy in range(5, 16):
            wide = (sy % 2 == 1)
            xl = bx - (2 if wide else 1)
            xr = bx + (2 if wide else 1)
            c.hline(xl, xr, sy, kur[0])
            if wide:
                c.px(bx - 1, sy, crm[5])  # glazed ceramic highlight
                c.px(bx, sy, ced[4])
                c.px(bx + 1, sy, ced[2])
            else:
                c.px(bx, sy, ced[3])
        # Brass terminal spike at apex (y=2..4)
        c.vline(bx, 2, 4, cha[6])
        c.px(bx, 2, cha[7])

    # Thick Black High-Voltage Cables drooping between bushings & snapping off right side
    c.line(14, 3, 20, 5, kur[1])
    c.line(22, 4, 28, 3, kur[1])
    c.line(30, 3, 41, 11, kur[0])
    c.line(41, 11, 44, 21, kur[1])
    c.px(44, 22, cha[6])  # exposed frayed copper spark tip

    # Front Vertical Tank Face Details: Cooling Ribs, HV Warning Triangle & Junction Box (y=22..39)
    c.rect(11, 22, 37, 39, til[2])
    # Vertical structural ribs on left half
    for vx in (13, 16, 19):
        c.vline(vx, 23, 38, kur[1])
        c.vline(vx + 1, 23, 38, til[4])
    # Bolted electrical junction box on right front (x=23..35, y=24..36)
    c.rect(23, 24, 35, 36, kur[0])
    c.rect(24, 25, 34, 35, stl[2])
    c.hline(24, 34, 25, stl[4])
    # Yellow High-Voltage Lightning Warning Sign on junction door (x=26..32, y=27..33)
    c.rect(26, 27, 32, 33, kur[0])
    c.rect(27, 28, 31, 32, cha[6])
    c.px(29, 28, kur[0])
    c.px(28, 29, kur[0])
    c.px(29, 30, kur[0])
    c.px(30, 31, kur[0])
    c.px(29, 32, kur[0])
    # Rust streaks down lower tank
    c.rect(21, 34, 22, 38, cha[3])
    c.px(29, 36, aka[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-rad-pip — 64x32px (4x2, Class B)
# 냉각탑 대구경 배관 — Thick insulated cooling-water pipe elbow with flange bolts.
# ---------------------------------------------------------------------------
def make_rad_pip() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    kin = R["kinari"]
    cha = R["cha"]
    grn = R["green"]
    crm = R["cream"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(31.5, 28.0, 29.0, 2.5, ink[0])

    # Concrete Saddle Support Blocks under Pipe (x=10..18 and x=34..42, y=21..28)
    for sx in (10, 34):
        c.rect(sx, 21, sx + 8, 28, kur[0])
        c.rect(sx + 1, 22, sx + 7, 27, con[2])
        c.hline(sx + 1, sx + 7, 22, con[4])

    # Horizontal Main Insulated Cooling Pipe Barrel (x=4..45, y=8..23)
    c.rect(4, 8, 45, 23, kur[0])
    for y in range(9, 23):
        ry = (y - 9) / 13.0
        if ry < 0.20:
            col = kin[5]
        elif ry < 0.45:
            col = kin[3]
        elif ry < 0.72:
            col = kin[2]
        elif ry < 0.88:
            col = kin[1]
        else:
            col = kin[0]
        c.hline(5, 44, y, col)

    # Torn/Peeling Fiberglass Insulation Patch Exposing Rusted Inner Steel Pipe (x=20..31, y=10..21)
    c.rect(20, 10, 31, 21, kur[0])
    for y in range(11, 21):
        col = stl[4] if y < 14 else (cha[4] if y < 17 else cha[2])
        c.hline(21, 30, y, col)
    # Jagged torn lagging edges
    c.vline(20, 11, 19, kin[4])
    c.px(21, 12, kin[4])
    c.px(30, 15, kin[3])

    # Metal Clamping Straps around Insulation + Hazard Flow Arrow Band
    for cx_s in (13, 37):
        c.vline(cx_s, 8, 23, kur[0])
        c.vline(cx_s + 1, 9, 22, stl[5])
    # Yellow/green coolant identification band at x=15..17
    c.rect(15, 9, 17, 22, cha[6])
    c.hline(15, 17, 9, cha[7])
    c.rect(15, 18, 17, 22, cha[4])

    # Left Heavy Bolted Circular Flange & Dark Open Pipe Bore (x=2..7, y=6..25)
    c.ellipse(5.0, 15.5, 3.0, 9.2, kur[0])
    c.ellipse(5.2, 15.5, 2.2, 8.2, stl[3])
    c.ellipse(4.6, 15.5, 1.3, 5.5, kur[1])  # dark open pipe mouth
    for by in (8, 12, 19, 23):
        c.px(6, by, stl[6])

    # Right 90-Degree Sweeping Elbow Turning Forward-Down into Lower Flange (x=43..59, y=8..28)
    c.rect(43, 8, 57, 26, kur[0])
    c.ellipse(49.0, 16.0, 8.5, 8.5, kur[0])
    c.ellipse(49.0, 16.0, 7.3, 7.3, stl[3])
    c.ellipse(48.5, 14.5, 5.8, 5.5, stl[5])
    c.rect(47, 16, 57, 26, kur[0])
    c.rect(48, 16, 56, 25, stl[3])
    c.vline(48, 16, 25, stl[5])
    c.vline(55, 16, 25, cha[3])
    # Bottom horizontal bolted flange on elbow mouth (x=46..58, y=25..28)
    c.ellipse(52.0, 26.5, 6.5, 2.3, kur[0])
    c.ellipse(52.0, 26.3, 5.5, 1.5, stl[4])
    for bx in (48, 51, 54, 56):
        c.px(bx, 26, stl[6])
    # Glowing green coolant leak seep under joint & small top pressure gauge (x=39..42, y=3..8)
    c.vline(40, 6, 8, stl[3])
    c.rect(39, 2, 42, 5, kur[0])
    c.rect(40, 3, 41, 4, crm[6])
    c.px(41, 3, red[4])
    c.rect(49, 27, 54, 29, grn[3])
    c.hline(50, 53, 28, grn[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-rad-drm — 32x32px (2x2, Class C)
# 누출 방사능 폐기물 드럼 — Corroded yellow drum leaking bright toxic green sludge.
# ---------------------------------------------------------------------------
def make_rad_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    mos = R["moss"]

    # Ground shadow + Leaked Toxic Green Sludge Pool spreading to front-right (x=6..29, y=23..29)
    c.ellipse(14.0, 26.5, 9.5, 2.6, ink[0])
    c.ellipse(21.5, 26.5, 7.8, 3.2, grn[0])
    c.ellipse(21.5, 26.5, 6.6, 2.3, grn[2])
    c.ellipse(22.0, 26.3, 4.8, 1.5, grn[4])
    c.hline(20, 24, 26, grn[5])
    c.px(26, 27, grn[5])  # glowing bubble in puddle

    # Corroded 55-Gallon Yellow Steel Drum Body (x=6..22, y=4..27)
    c.rect(6, 7, 22, 26, kur[0])
    for y in range(8, 26):
        for x in range(7, 22):
            rel = (x - 7) / 14.0
            if rel < 0.22:
                col = cha[7]
            elif rel < 0.58:
                col = cha[6]
            elif rel < 0.82:
                col = cha[5]
            else:
                col = cha[3]
            c.px(x, y, col)

    # Horizontal drum rolling ribs at y=13 and y=20 (protruding 1px left/right)
    for ry in (13, 20):
        c.hline(5, 23, ry, kur[0])
        c.hline(6, 22, ry, yel[5])
        c.hline(6, 22, ry + 1, cha[3])
        c.px(5, ry + 1, kur[0])
        c.px(23, ry + 1, kur[0])

    # 3/4 Elliptical Drum Top Lid with Rim, Bung Plugs & Overflowing Green Ooze (y=4..9)
    c.ellipse(14.0, 6.8, 8.2, 2.8, kur[0])
    c.ellipse(14.0, 6.8, 7.0, 2.0, stl[3])
    c.ellipse(14.0, 7.0, 5.8, 1.4, cha[5])
    c.px(11, 6, stl[6])  # metal bung cap
    # Green toxic ooze pooling around right bung hole
    c.rect(15, 6, 18, 7, grn[4])
    c.px(16, 6, grn[5])

    # Radiation Trefoil Emblem stamped on upper drum belly (cx=13, cy=16)
    stamp_trefoil_5x5(c, 13, 16, cha[6], kur[0])

    # Corroded Rust Gash & Leaking Bright Green Stream at Lower-Right Seam (x=16..21, y=21..26)
    c.rect(16, 21, 20, 24, cha[2])
    c.rect(17, 22, 19, 24, kur[0])  # jagged breach hole
    c.vline(18, 22, 26, grn[4])
    c.vline(19, 23, 26, grn[5])
    c.px(17, 25, mos[2])
    # Bottom drum chime rim
    c.hline(7, 21, 26, kur[0])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-rad-slg — 48x32px (3x2, Class D, decal=true)
# 발광 방사능 슬러지 웅덩이 — Flat bubbling toxic green glowing sludge puddle decal.
# ---------------------------------------------------------------------------
def make_rad_slg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    mid = R["midori"]

    # Irregular multi-lobed flat ground puddle built from overlapping ellipses (no tall vertical wall)
    lobes = [
        (23.5, 16.5, 18.5, 9.5),
        (13.0, 18.0, 9.5, 6.2),
        (34.5, 14.5, 9.5, 6.5),
        (31.0, 21.0, 8.5, 5.0),
        (17.5, 11.5, 8.0, 4.5),
    ]
    # Layer 1: Dark wet chemical crust border
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, grn[0])
    # Small satellite splatter droplets
    for sx, sy, sr in ((4, 21, 1.6), (43, 19, 1.8), (8, 9, 1.4), (40, 8, 1.3)):
        c.ellipse(sx, sy, sr, sr * 0.75, grn[0])
        c.px(int(sx), int(sy), grn[3])

    # Layer 2: Deep radioactive forest-teal body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.3, ry - 1.0, grn[1])
    # Layer 3: Mid viscous green swirl
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 3.0, ry - 2.0, grn[2])
    # Layer 4: Bright toxic green core
    c.ellipse(23.5, 16.5, 12.5, 5.5, grn[3])
    c.ellipse(14.5, 18.0, 5.5, 3.0, grn[3])
    c.ellipse(33.5, 14.8, 5.5, 3.2, grn[3])

    # Layer 5: Glowing neon-lime radioactive veins & hotspot cores
    c.ellipse(23.0, 16.2, 7.5, 3.2, grn[4])
    c.ellipse(33.0, 14.8, 3.0, 1.8, grn[4])
    c.hline(19, 26, 16, grn[5])
    c.hline(21, 25, 15, mid[7])

    # Distinct round gas bubbles rising across flat puddle surface
    bubbles = [
        (14, 17, True),
        (20, 13, False),
        (27, 17, True),
        (33, 14, True),
        (31, 20, False),
        (18, 20, False),
    ]
    for bx, by, large in bubbles:
        if large:
            c.frame(bx - 1, by - 1, bx + 1, by + 1, fol[4])
            c.px(bx, by, grn[2])
            c.px(bx - 1, by - 1, grn[5])  # top-left bubble rim specular
        else:
            c.rect(bx, by, bx + 1, by + 1, grn[4])
            c.px(bx, by, grn[5])

    # Subtle mossy crust flecks along outer rim
    for mx, my in ((9, 13), (38, 10), (26, 25), (12, 23)):
        c.px(mx, my, mos[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-rad-con", 4, 2, "Class B", make_rad_con),
    ("wl-w02-rad-pyl", 2, 3, "Class A", make_rad_pyl),
    ("wl-w02-rad-csk", 3, 2, "Class B", make_rad_csk),
    ("wl-w02-rad-gei", 3, 2, "Class B", make_rad_gei),
    ("wl-w02-rad-lck", 3, 3, "Class A", make_rad_lck),
    ("wl-w02-rad-trb", 4, 3, "Class A", make_rad_trb),
    ("wl-w02-rad-trf", 3, 3, "Class A", make_rad_trf),
    ("wl-w02-rad-pip", 4, 2, "Class B", make_rad_pip),
    ("wl-w02-rad-drm", 2, 2, "Class C", make_rad_drm),
    ("wl-w02-rad-slg", 3, 2, "Class D (decal)", make_rad_slg),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b03 Nuclear Power Control Room (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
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
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
