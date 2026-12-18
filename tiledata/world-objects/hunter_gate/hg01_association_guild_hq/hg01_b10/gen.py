#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b10.

World: hunter_gate / Slug: hg01_association_guild_hq / Batch: hg01_b10
Title: 협회 지하 구금실·각성자 감옥 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = (0, 0, 0, 0) if col is None else col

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-jll-cel (4x3 = 64x48, Class A)
# Heavy steel detention cell front sealed with glowing blue energy bars.
# ---------------------------------------------------------------------------
def make_jll_cel() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, red, org, asp = (
        R["white"], R["glass"], R["teal"], R["blue"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.rect(3, 45, 61, 46, asp[0])
    c.hline(5, 59, 47, asp[1])

    # --- 1) Heavy Armored Steel Cell Bulkhead Frame (x=2..61, y=2..44) ---
    c.chamfer_rect(2, 2, 61, 44, 1, kur[0])
    # 7px deep 3/4 Top Armored Lintel Beam (y=3..9)
    c.rect(3, 3, 60, 8, stl[3])
    c.hline(3, 60, 3, stl[5])
    # Heavy bolts & red/cyan containment status light bar on lintel
    for bx in (6, 10, 53, 57):
        c.rect(bx, 5, bx + 1, 6, kur[1])
    c.rect(25, 4, 38, 7, kur[1])
    c.hline(26, 33, 5, gls[6])
    c.rect(35, 5, 37, 6, red[4])
    c.hline(3, 60, 9, ibu[6])
    c.hline(3, 60, 10, kur[0])

    # Thick Armored Left & Right Steel Jamb Pillars (x=3..11 & x=52..60, y=11..43)
    c.rect(3, 11, 11, 43, stl[3])
    c.vline(3, 11, 43, stl[5])
    c.rect(5, 14, 9, 36, kur[2])
    # Diagonal hazard stripes on lower jambs
    for y in range(32, 37):
        for x in range(5, 10):
            if ((x + y) // 2) % 2 == 0:
                c.px(x, y, org[4])

    c.rect(52, 11, 60, 43, stl[2])
    c.rect(54, 14, 58, 25, kur[1])
    # Cell Door Biometric Control Pad on right pillar (x=54..58, y=17..23)
    c.rect(55, 18, 57, 20, gls[5])
    c.px(56, 22, red[4])

    # Heavy Lower Threshold Sill (x=12..51, y=39..44)
    c.rect(12, 39, 51, 43, stl[3])
    c.hline(12, 51, 39, ibu[6])
    c.hline(12, 51, 44, kur[0])

    # --- 2) Recessed Dark Cell Opening Sealed by 7 Glowing Blue Energy Bars (x=12..51, y=11..38) ---
    c.rect(12, 11, 51, 38, gls[0])
    # Subtle interior cell concrete wall & bunk silhouette behind energy field
    c.rect(13, 28, 26, 33, kur[2])
    c.hline(12, 51, 24, blu[1])  # horizontal mana-suppression field harmonic line

    # 7 Intense Vertical Glowing Mana-Suppression Energy Bars!
    for bx in range(15, 49, 5):
        # Top & Bottom Steel Emitter Sockets
        c.rect(bx - 1, 11, bx + 1, 13, kur[2])
        c.hline(bx - 1, bx + 1, 13, stl[5])
        c.rect(bx - 1, 36, bx + 1, 38, kur[2])
        c.hline(bx - 1, bx + 1, 36, stl[5])
        # Radiant sapphire-cyan energy beam core
        c.vline(bx - 1, 14, 35, blu[3])
        c.vline(bx + 1, 14, 35, blu[4])
        c.vline(bx, 14, 35, gls[6])
        for py in (15, 20, 25, 30, 34):
            c.px(bx, py, whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-jll-con (4x2 = 64x32, Class B)
# Security guard desk with quad CCTV monitors and red lock switches.
# ---------------------------------------------------------------------------
def make_jll_con() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, red, org, ink, asp = (
        R["white"], R["glass"], R["teal"], R["blue"], R["red"], R["orange"], R["ink"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 2, asp[0])
    c.hline(6, 59, 31, asp[1])

    # --- 1) Upper Quad-CCTV Security Monitor Bank (x=4..59, y=2..13) ---
    c.chamfer_rect(4, 2, 59, 13, 1, kur[0])
    c.rect(5, 3, 58, 5, stl[3])
    c.hline(5, 58, 3, stl[4])
    # Red emergency lockdown strobe lamp on top-right of hood (x=53..56, y=0..3)
    c.rect(53, 1, 56, 3, red[3])
    c.hline(54, 55, 1, red[5])
    c.px(54, 1, whi[6])
    c.hline(5, 58, 5, ibu[6])

    # 4 Distinct Cell-Feed CCTV Monitors (y=6..12)
    feeds = [(6, 17, False), (19, 30, False), (32, 43, True), (45, 56, False)]
    for fx0, fx1, alert in feeds:
        c.rect(fx0, 6, fx1, 12, ink[0])
        c.frame(fx0, 6, fx1, 12, kur[2])
        # Mini cell bars & prisoner biosignals inside each CCTV feed
        for bx in range(fx0 + 2, fx1 - 1, 3):
            c.vline(bx, 7, 11, blu[3] if not alert else red[3])
        c.hline(fx0 + 1, fx0 + 4, 7, tel[5] if not alert else red[5])
        c.px(fx1 - 2, 7, whi[6])

    # --- 2) Main Armored Steel Guard Desk (x=2..61, y=13..29) ---
    c.chamfer_rect(2, 13, 61, 29, 1, kur[0])
    # 6px deep 3/4 Dark Brushed-Steel Desktop (y=13..18)
    c.rect(3, 13, 60, 17, stl[3])
    c.hline(3, 60, 13, kur[2])
    c.vline(3, 14, 17, stl[5])

    # Left: Bank of Red Cell-Lockdown Toggle Switches & Emergency Mushroom Button (x=6..20, y=14..16)
    c.rect(6, 14, 20, 16, kur[1])
    for sx in (8, 11, 14):
        c.px(sx, 14, red[5])
        c.px(sx, 15, red[3])
    c.rect(17, 14, 19, 16, org[4])   # hazard guard collar
    c.px(18, 14, red[5])             # big red lockdown button!

    # Center: Guard Keyboard & Gooseneck PA Intercom Mic (x=24..43, y=12..16)
    c.rect(24, 14, 38, 16, kur[1])
    c.hline(25, 37, 15, stl[4])
    c.vline(42, 12, 16, stl[5])      # intercom mic stem
    c.px(42, 11, red[4])             # live PA mic LED

    # Right: Guard Keycard Pad & Logbook (x=47..57, y=14..16)
    c.rect(47, 14, 52, 16, kur[1])
    c.hline(48, 51, 15, gls[6])
    c.rect(54, 14, 58, 16, whi[4])

    c.hline(3, 60, 18, ibu[6])
    c.hline(3, 60, 19, kur[0])

    # --- 3) Riveted Armored Front Bulkhead Apron (y=20..28) ---
    c.rect(3, 20, 60, 27, kur[2])
    c.rect(4, 20, 18, 27, stl[2])
    c.rect(45, 20, 59, 27, stl[2])
    # Center armored modesty shield with warning stripe & rivets
    c.rect(19, 20, 44, 27, kur[1])
    c.hline(21, 42, 22, red[3])
    c.hline(25, 38, 22, red[4])
    for rx in (6, 16, 47, 57):
        c.px(rx, 21, stl[5])
        c.px(rx, 26, stl[5])
    c.hline(3, 60, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-jll-chr (2x2 = 32x32, Class C)
# Heavy bolted metallic restraint chair fitted with glowing blue cuffs.
# ---------------------------------------------------------------------------
def make_jll_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, blu, red, asp = R["white"], R["glass"], R["blue"], R["red"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 28, 27, 30, 2, asp[0])
    c.hline(7, 25, 31, asp[1])

    # --- 1) Floor-Bolted Heavy Steel Base Plate (x=5..26, y=24..29) ---
    c.chamfer_rect(5, 24, 26, 29, 2, kur[0])
    c.chamfer_rect(6, 25, 25, 28, 1, stl[3])
    c.hline(7, 24, 25, stl[5])
    # 4 heavy anchor bolts into concrete floor
    for bx, by in [(7, 26), (24, 26), (8, 28), (23, 28)]:
        c.px(bx, by, whi[5])

    # --- 2) High Reinforced Titanium Restraint Backrest (x=8..23, y=2..17) ---
    c.chamfer_rect(8, 2, 23, 17, 1, kur[0])
    # 4px deep 3/4 Top Armor Shoulder & Head Clamp Plane (y=3..6)
    c.rect(9, 3, 22, 5, stl[4])
    c.hline(9, 22, 6, ibu[6])
    # Backrest front steel padding & Mana-Suppression Collar Clamp (y=7..16)
    c.rect(9, 7, 22, 16, kur[2])
    c.vline(9, 7, 16, stl[4])
    # Glowing blue mana-sealing neck/chest harness ring (x=12..19, y=8..11)
    c.frame(12, 8, 19, 11, gls[6])
    c.px(12, 9, whi[6])
    c.px(19, 9, whi[6])
    c.px(15, 7, red[4])              # active suppression lock LED
    # Chest restraint straps
    c.vline(13, 11, 16, stl[4])
    c.vline(18, 11, 16, stl[4])

    # --- 3) 3/4 Steel Seat & Ankle Cuff Frame (x=9..22, y=16..25) ---
    c.rect(9, 16, 22, 25, kur[0])
    c.rect(10, 16, 21, 19, stl[3])   # 4px 3/4 seat top plane
    c.hline(10, 21, 19, ibu[6])
    c.rect(10, 20, 21, 24, kur[2])
    # Twin Glowing Blue Mana-Suppression Ankle Shackles at front of chair base (y=23..25)
    for ax in (11, 19):
        c.rect(ax, 23, ax + 1, 24, gls[6])
        c.px(ax, 23, whi[6])

    # --- 4) Heavy Bolted Armrests with Glowing Blue Wrist Cuffs (x=4..9 & x=22..27, y=12..23) ---
    for ax0, ax1 in ((4, 9), (22, 27)):
        c.rect(ax0, 12, ax1, 23, kur[0])
        c.rect(ax0 + 1, 13, ax1 - 1, 17, stl[4])
        c.hline(ax0 + 1, ax1 - 1, 17, ibu[6])
        # Glowing Sapphire-Cyan Mana Wrist Shackle clamped onto armrest top!
        c.rect(ax0 + 1, 14, ax1 - 1, 16, blu[4])
        c.hline(ax0 + 2, ax1 - 2, 15, gls[6])
        c.px(ax0 + 2, 14, whi[6])
        # Front vertical steel armrest pillar
        c.rect(ax0 + 1, 18, ax1 - 1, 22, kur[2])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-jll-dor (3x3 = 48x48, Class A)
# Reinforced sliding vault bulkhead door with illuminated palm scanner.
# ---------------------------------------------------------------------------
def make_jll_dor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, tel, red, org, asp = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.rect(3, 45, 45, 46, asp[0])
    c.hline(5, 43, 47, asp[1])

    # --- 1) Massive Beveled Alloy Vault Doorframe (x=2..45, y=2..45) ---
    c.chamfer_rect(2, 2, 45, 45, 2, kur[0])
    # 7px deep 3/4 Armored Top Lintel Header (y=3..9)
    c.chamfer_rect(3, 3, 44, 9, 1, stl[4])
    c.hline(4, 43, 3, stl[5])
    # Overhead Vault Seal Indicator Bar
    c.rect(17, 5, 30, 7, kur[1])
    c.hline(18, 25, 6, red[4])
    c.hline(27, 29, 6, org[5])
    c.hline(3, 44, 9, whi[5])
    c.hline(3, 44, 10, kur[0])

    # Left Jamb (x=3..7) & Wider Right Biometric Jamb Pillar (x=36..44)
    c.rect(3, 11, 7, 44, stl[3])
    c.vline(3, 11, 44, stl[5])
    c.rect(36, 11, 44, 44, stl[3])
    c.vline(36, 11, 44, kur[1])

    # --- 2) Interlocking Twin Sliding Alloy Blast Door Leaves (x=8..35, y=11..43) ---
    c.rect(8, 11, 35, 43, kur[2])
    # Left & Right heavy alloy armor plates
    c.rect(9, 12, 20, 41, stl[2])
    c.vline(9, 12, 41, stl[4])
    c.rect(23, 12, 34, 41, stl[2])
    # Interlocking stepped blast-lock seam down the center (x=20..23)
    for sy in range(11, 42, 6):
        c.rect(20, sy, 22, sy + 2, kur[0])
        c.rect(21, sy + 3, 23, sy + 5, kur[0])
        c.hline(19, 24, sy + 1, ibu[6])  # heavy steel locking piston bar!

    # Reinforced circular viewing porthole window at upper-center (y=15..20)
    c.rect(14, 15, 18, 19, kur[0])
    c.rect(15, 16, 17, 18, gls[4])
    c.px(15, 16, whi[6])

    # Hazard warning stripe across lower blast door (y=34..37)
    for x in range(9, 35):
        for y in range(34, 38):
            c.px(x, y, org[4] if ((x + y) // 2) % 2 == 0 else kur[1])

    # Heavy threshold sill plate (y=42..44)
    c.rect(8, 42, 35, 44, stl[4])
    c.hline(8, 35, 42, ibu[6])

    # --- 3) Illuminated Cyan Palm-Print Biometric Scanner on Right Frame (x=38..43, y=20..30) ---
    c.rect(38, 20, 43, 30, kur[0])
    c.frame(38, 20, 43, 30, ibu[5])
    # Glowing cyan biometric palm pad
    c.rect(39, 22, 42, 26, gls[2])
    c.rect(40, 23, 41, 25, gls[6])
    c.px(40, 23, whi[6])
    c.px(42, 24, tel[5])
    # Status LEDs below palm scanner
    c.px(39, 28, red[5])
    c.px(41, 28, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-jll-lck (3x3 = 48x48, Class A)
# Numbered steel evidence locker bank sealed with red warning tags.
# ---------------------------------------------------------------------------
def make_jll_lck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, red, org, pnk, asp = R["white"], R["glass"], R["red"], R["orange"], R["pink"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 44, 45, 46, 2, asp[0])
    c.hline(6, 43, 47, asp[1])

    # Main Industrial Steel Evidence Locker Bank (x=3..44, y=2..45)
    c.chamfer_rect(3, 2, 44, 45, 1, kur[0])

    # 6px deep 3/4 Top Steel Roof Plane (y=3..8)
    c.rect(4, 3, 43, 7, stl[3])
    c.hline(4, 43, 3, stl[4])
    c.vline(4, 3, 7, stl[5])
    # Warning stencil box sitting on top left of locker roof
    c.rect(8, 4, 17, 6, org[4])
    c.hline(9, 16, 5, kur[1])
    c.hline(4, 43, 8, ibu[6])
    c.hline(4, 43, 9, kur[0])

    # --- 3 Columns x 2 Rows of Confiscated Cursed-Artifact Lockers (y=10..42) ---
    col_ranges = [(5, 16), (18, 29), (31, 42)]
    row_ranges = [(10, 25), (27, 42)]
    c.rect(4, 10, 43, 43, kur[2])

    for r_idx, (ry0, ry1) in enumerate(row_ranges):
        for c_idx, (cx0, cx1) in enumerate(col_ranges):
            c.rect(cx0, ry0, cx1, ry1, stl[2])
            c.frame(cx0, ry0, cx1, ry1, kur[1])
            c.vline(cx0 + 1, ry0 + 1, ry1 - 1, stl[4])

            # Number plaque at top-left of door
            c.hline(cx0 + 2, cx0 + 4, ry0 + 2, whi[5])

            # Small armored inspection slit window glowing with sealed artifact aura!
            aura = pnk[4] if (r_idx + c_idx) % 2 == 0 else gls[6]
            c.rect(cx0 + 3, ry0 + 4, cx1 - 3, ry0 + 7, kur[0])
            c.rect(cx0 + 4, ry0 + 5, cx1 - 4, ry0 + 6, aura)
            c.px(cx0 + 5, ry0 + 5, whi[6])

            # Electronic keypad latch on right edge
            c.rect(cx1 - 2, ry0 + 9, cx1 - 1, ry0 + 11, kur[0])
            c.px(cx1 - 2, ry0 + 9, red[4])

            # Ventilation louvers at bottom of door
            c.hline(cx0 + 3, cx1 - 3, ry1 - 3, kur[1])
            c.hline(cx0 + 3, cx1 - 3, ry1 - 2, kur[1])

    # Crisp Bright Crimson "CONFISCATED / SEALED" Tamper Warning Tags across door seams!
    for tx, ty in [(15, 18), (28, 15), (15, 34), (40, 32)]:
        c.rect(tx, ty, tx + 3, ty + 2, red[4])
        c.px(tx + 1, ty + 1, whi[6])
    # Diagonal red quarantine tape across middle-bottom locker (x=19..28, y=29..39)
    c.line(19, 38, 28, 30, red[4])
    c.line(19, 39, 28, 31, red[3])

    # Heavy Steel Base Plinth (y=43..44)
    c.hline(4, 43, 43, stl[3])
    c.hline(4, 43, 44, kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-jll-tbl (3x2 = 48x32, Class B)
# Bolted stainless interrogation table with microphone and two chairs.
# ---------------------------------------------------------------------------
def make_jll_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, red, org, asp = R["coolwhite"], R["white"], R["glass"], R["red"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 27, 45, 30, 2, asp[0])

    # --- 1) Left & Right Industrial Metal Interrogation Chairs (x=2..10 & x=37..45, y=10..28) ---
    # Left Chair facing right toward table
    c.rect(2, 10, 4, 27, kur[0])      # chair back post
    c.vline(3, 11, 26, stl[4])
    c.rect(4, 17, 10, 21, kur[0])     # 3/4 seat
    c.rect(5, 18, 9, 19, stl[3])
    c.vline(8, 21, 27, kur[1])        # front seat leg

    # Right Chair facing left toward table
    c.rect(43, 10, 45, 27, kur[0])
    c.vline(44, 11, 26, stl[3])
    c.rect(37, 17, 43, 21, kur[0])
    c.rect(38, 18, 42, 19, stl[3])
    c.vline(39, 21, 27, kur[1])

    # --- 2) Floor-Bolted Twin Pedestal Legs of Stainless Table (x=13..34, y=19..29) ---
    for px0 in (14, 30):
        c.rect(px0 - 1, 26, px0 + 4, 29, kur[0])
        c.hline(px0, px0 + 3, 27, stl[4])
        c.px(px0, 28, whi[5])         # floor anchor bolt
        c.px(px0 + 3, 28, whi[5])
        c.rect(px0, 19, px0 + 3, 26, kur[1])
        c.vline(px0 + 1, 19, 26, stl[4])
    # Under-table restraint crossbar
    c.hline(17, 30, 24, kur[2])

    # --- 3) 10px Deep 3/4 Brushed-Stainless Interrogation Tabletop (x=10..37, y=8..19) ---
    c.chamfer_rect(10, 8, 37, 19, 1, kur[0])
    c.rect(11, 9, 36, 17, ibu[6])
    c.hline(11, 36, 9, stl[5])
    c.vline(11, 9, 17, whi[6])
    # Brushed stainless sheen diagonal
    c.line(13, 16, 19, 10, whi[5])

    # Welded Handcuff Restraint D-Ring bolted to front-center of tabletop (x=22..25, y=14..16)
    c.rect(22, 14, 25, 16, stl[3])
    c.px(23, 15, whi[6])

    # Digital Evidence Audio Recorder & Gooseneck Mic (x=22..27, y=6..13)
    c.rect(22, 11, 26, 13, kur[1])
    c.px(23, 12, red[5])              # red "REC" LED
    c.px(25, 12, gls[6])
    c.vline(24, 7, 11, kur[0])
    c.px(23, 6, stl[5])               # mic capsule

    # Classified Case Dossier Folder on left side of table (x=13..19, y=11..15)
    c.rect(13, 11, 19, 15, org[4])
    c.rect(14, 12, 18, 14, whi[5])
    c.hline(15, 17, 13, red[4])       # "TOP SECRET" stamp bar

    # Crisp 1px Front Stainless Table Lip (y=17) & Bevel Apron (y=18..19)
    c.hline(11, 36, 17, whi[6])
    c.hline(11, 36, 18, stl[3])
    c.hline(11, 36, 19, kur[0])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-jll-lgt (2x3 = 32x48, Class A)
# Tripod-mounted high-intensity security floodlight aimed forward.
# ---------------------------------------------------------------------------
def make_jll_lgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, org, red, asp = R["coolwhite"], R["white"], R["glass"], R["orange"], R["red"], R["asphalt"]

    # Ground contact shadow under tripod footprint
    c.ellipse(16.0, 44.5, 11.5, 2.5, asp[0])

    # --- 1) Heavy Tactical Steel Tripod Base (x=4..27, y=28..45) ---
    # Left, Right & Center-Front Tripod Legs
    c.line(15, 30, 5, 44, kur[0])
    c.line(15, 31, 6, 44, stl[4])
    c.line(16, 30, 26, 44, kur[0])
    c.line(16, 31, 25, 44, stl[3])
    c.rect(15, 30, 16, 45, kur[1])
    c.vline(15, 31, 45, stl[5])
    # Spreader collar & rubberized hazard-orange foot pads
    c.hline(11, 20, 36, kur[2])
    for fx, fy in [(4, 44), (25, 44), (14, 45)]:
        c.rect(fx, fy, fx + 2, fy + 1, kur[0])
        c.px(fx + 1, fy, org[4])

    # Vertical Telescoping Mast & Power Junction Box (x=14..17, y=18..31)
    c.rect(14, 18, 17, 31, kur[1])
    c.vline(15, 18, 30, ibu[6])
    c.rect(12, 23, 14, 26, kur[2])    # power switch box
    c.px(13, 24, red[4])

    # --- 2) Armored High-Intensity Searchlight Head (x=5..26, y=3..18) ---
    # Side yoke swivel brackets (x=4..5 & x=26..27, y=10..19)
    c.rect(4, 10, 5, 18, kur[1])
    c.vline(5, 18, 19, stl[3])
    c.hline(5, 26, 19, kur[1])
    c.rect(26, 10, 27, 18, kur[1])

    c.chamfer_rect(6, 3, 25, 17, 1, kur[0])
    # 4px deep 3/4 Top Heat-Sink Fin Hood (y=4..7)
    c.rect(7, 4, 24, 6, kur[3])
    for hx in range(8, 24, 3):
        c.vline(hx, 4, 6, stl[5])
    c.hline(7, 24, 7, ibu[6])

    # Blazing High-Intensity Cool-White & Cyan LED Reflector Array (x=8..23, y=8..16)
    c.rect(7, 8, 24, 16, stl[3])
    c.rect(8, 8, 23, 15, gls[5])
    c.rect(9, 9, 22, 14, cwh[5])
    c.rect(10, 10, 21, 13, whi[6])    # blinding dual LED floodlight core!
    # Protective armored wire-mesh grille bars across lens face
    c.hline(8, 23, 11, kur[1])
    c.vline(13, 8, 15, kur[1])
    c.vline(18, 8, 15, kur[1])
    # Re-sparkle specular core highlights on grille intersections
    c.px(11, 10, whi[6])
    c.px(16, 10, whi[6])
    c.px(20, 10, whi[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-jll-bar (3x2 = 48x32, Class B)
# Heavy yellow-and-black motorized security barrier arm.
# ---------------------------------------------------------------------------
def make_jll_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, tel, org, red, asp = R["white"], R["teal"], R["orange"], R["red"], R["asphalt"]

    # Ground contact shadow under motor pedestal, boom shadow & catch fork
    c.chamfer_rect(3, 27, 17, 30, 2, asp[0])
    c.hline(17, 45, 29, asp[0])
    c.rect(39, 27, 45, 30, asp[0])

    # --- 1) Right Rest-Fork Catch Post (x=40..44, y=15..28) ---
    c.rect(39, 26, 45, 28, kur[0])
    c.hline(40, 44, 27, stl[4])
    c.rect(41, 16, 43, 26, kur[1])
    c.vline(42, 16, 26, org[4])
    # U-shaped rubberized boom cradle at top of post
    c.rect(40, 14, 44, 17, kur[0])

    # --- 2) Horizontal 3/4 Striped Security Boom Arm (x=14..45, y=12..17) ---
    c.rect(14, 12, 45, 17, kur[0])
    # 2px 3/4 Boom Top Plane (y=13..14) + 2px Front Face (y=15..16) in Diagonal Hazard Stripes
    for x in range(15, 45):
        stripe = ((x // 3) % 2 == 0)
        c.px(x, 13, org[5] if stripe else kur[3])  # sunlit top plane
        c.px(x, 14, org[4] if stripe else kur[2])
        c.px(x, 15, org[4] if stripe else kur[1])  # front elevation
        c.px(x, 16, org[3] if stripe else kur[0])
    # Red LED safety reflectors along lower edge of boom arm
    for rx in (21, 29, 37):
        c.px(rx, 15, red[5])

    # --- 3) Left Heavy Motorized Bollard Housing (x=3..15, y=4..29) ---
    c.chamfer_rect(3, 5, 15, 29, 1, kur[0])
    # Top red/amber status beacon dome (x=7..11, y=3..5)
    c.rect(7, 3, 11, 5, red[3])
    c.hline(8, 10, 3, red[5])
    c.px(8, 3, whi[6])

    # 5px deep 3/4 Top Cap of Motor Housing (y=6..10)
    c.rect(4, 6, 14, 9, org[4])
    c.hline(4, 14, 6, org[5])
    c.hline(4, 14, 10, whi[5])

    # Front Motor Housing Body, Circular Pivot Hub & Access Hatch (y=11..27)
    c.rect(4, 11, 14, 27, kur[2])
    c.vline(4, 11, 27, stl[4])
    # Heavy circular motorized boom pivot wheel (cx=11, cy=15)
    c.ellipse(11.0, 15.0, 3.2, 3.2, kur[0])
    c.ellipse(11.0, 15.0, 2.2, 2.2, ibu[6])
    c.px(11, 15, whi[6])
    # Lower yellow service hatch & status LEDs (y=20..26)
    c.rect(6, 20, 12, 25, org[4])
    c.frame(6, 20, 12, 25, kur[1])
    c.px(7, 21, tel[5])
    # Bolted steel floor flange (y=27..28)
    c.rect(3, 27, 15, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-jll-cam (2x3 = 32x48, Class A)
# Armored steel pillar topped with dual security dome camera and beacon.
# ---------------------------------------------------------------------------
def make_jll_cam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, tel, red, org, asp = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(6, 44, 27, 46, 2, asp[0])
    c.hline(8, 25, 47, asp[1])

    # --- 1) Bolted Octagonal Base Flange (x=7..24, y=39..45) ---
    c.chamfer_rect(7, 39, 24, 45, 2, kur[0])
    c.chamfer_rect(8, 40, 23, 43, 1, stl[3])
    c.hline(9, 22, 40, stl[5])
    c.px(9, 42, whi[5])
    c.px(22, 42, whi[5])

    # --- 2) Armored Steel Security Sensor Pillar (x=10..21, y=7..40) ---
    c.rect(10, 7, 21, 40, kur[0])
    # 3/4 Top Cap of Pillar (y=7..10)
    c.rect(11, 7, 20, 9, stl[4])
    c.hline(11, 20, 10, ibu[6])

    # Top Flashing Crimson Security Strobe Beacon (x=13..18, y=2..7)
    c.rect(13, 6, 18, 7, kur[2])
    c.rect(13, 2, 18, 5, red[2])
    c.rect(14, 3, 17, 5, red[4])
    c.px(14, 3, whi[6])
    c.px(15, 3, red[5])

    # Pillar Front Armored Column, Mana-Sensor Array & Hazard Band (y=11..39)
    c.rect(11, 11, 20, 39, stl[2])
    c.vline(11, 11, 39, stl[4])
    c.vline(20, 11, 39, kur[2])
    # Recessed Mana-Signature Scanner Strip down center of pillar (x=14..17, y=20..31)
    c.rect(14, 20, 17, 31, kur[0])
    c.vline(15, 21, 29, gls[5])
    c.px(15, 22, whi[6])
    c.px(16, 27, tel[5])
    # Hazard band near base (y=34..36)
    for x in range(11, 21):
        c.px(x, 35, org[4] if (x // 2) % 2 == 0 else kur[1])

    # --- 3) Twin Lateral Bracket Arms & 360-Deg Dome CCTV Cameras (y=11..20) ---
    # Left Bracket & Security Dome (x=3..10, y=12..20)
    c.rect(4, 12, 10, 14, kur[1])
    c.hline(4, 10, 12, stl[5])
    c.rect(3, 14, 8, 16, cwh[4])      # white camera housing hood
    c.ellipse(5.5, 17.5, 2.5, 2.2, kur[0])  # smoked optical dome
    c.px(5, 18, gls[6])               # cyan IR lens glint
    c.px(4, 17, whi[6])

    # Right Bracket & Security Dome (x=21..28, y=12..20)
    c.rect(21, 12, 27, 14, kur[1])
    c.hline(21, 27, 12, stl[4])
    c.rect(23, 14, 28, 16, cwh[3])
    c.ellipse(25.5, 17.5, 2.5, 2.2, kur[0])
    c.px(26, 18, red[4])              # active tracking IR LED
    c.px(25, 17, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-jll-grt (3x2 = 48x32, Class D, decal=true)
# Flat heavy galvanized security floor grate decal (calm walkable contrast).
# ---------------------------------------------------------------------------
def make_jll_grt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar, pav, lan = R["tarmac"], R["pavement"], R["lane"]

    # Flat flush concrete curb & galvanized drainage grate frame (x=2..45, y=4..27)
    c.chamfer_rect(2, 4, 45, 27, 1, tar[0])
    c.rect(3, 5, 44, 26, pav[2])
    c.frame(3, 5, 44, 26, lan[1])

    # Corner flush anchor bolts
    for bx, by in [(5, 7), (42, 7), (5, 24), (42, 24)]:
        c.px(bx, by, tar[1])

    # Recessed Dark Drainage Pit with Orderly Galvanized Steel Bars (x=6..41, y=8..23)
    c.rect(6, 8, 41, 23, tar[0])
    # Horizontal cross-bearing bars
    for hy in (12, 16, 19):
        c.hline(6, 41, hy, tar[2])
    # Vertical galvanized grate louvers (calm contrast steps: pav[2..3] over tar[0..1])
    for vx in range(8, 41, 3):
        c.vline(vx, 8, 23, pav[3])
        c.vline(vx + 1, 8, 23, tar[2])
    # Center heavy reinforcement divider beam
    c.rect(23, 7, 24, 24, pav[3])
    c.vline(23, 7, 24, lan[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-jll-cel", 4, 3, "Class A", make_jll_cel),
    ("hg-w01-jll-con", 4, 2, "Class B", make_jll_con),
    ("hg-w01-jll-chr", 2, 2, "Class C", make_jll_chr),
    ("hg-w01-jll-dor", 3, 3, "Class A", make_jll_dor),
    ("hg-w01-jll-lck", 3, 3, "Class A", make_jll_lck),
    ("hg-w01-jll-tbl", 3, 2, "Class B", make_jll_tbl),
    ("hg-w01-jll-lgt", 2, 3, "Class A", make_jll_lgt),
    ("hg-w01-jll-bar", 3, 2, "Class B", make_jll_bar),
    ("hg-w01-jll-cam", 2, 3, "Class A", make_jll_cam),
    ("hg-w01-jll-grt", 3, 2, "Class D (decal)", make_jll_grt),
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
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & Guild HQ - Batch hg01_b10 Underground Awakened Detention (4x QA + 1x | hunter-gate.json)",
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
        stage_y = y0 + 10 + (260 - sp4.height) // 2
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
