#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b03.

Slug: hg01_association_guild_hq / Batch: hg01_b03
Title: 마정석 감정소·던전 경매장 (10)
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
# 1. hg-w01-auc-bnc (4x2 = 64x32, Class B)
# Clean steel appraisal desk with optical loupe, glowing blue crystal, and caliper.
# ---------------------------------------------------------------------------
def make_auc_bnc() -> Canvas:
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
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(4, 29, 61, 30, asp[0])
    c.hline(6, 59, 31, asp[1])

    # --- 1) Clean Brushed-Steel Precision Appraisal Bench Body (x=2..61, y=8..29) ---
    c.rect(2, 8, 61, 29, kur[0])

    # 9px deep 3/4 Clean Stainless & Cool-White Benchtop (y=9..17)
    c.rect(3, 9, 60, 17, cwh[4])
    c.hline(3, 60, 9, stl[4])
    c.vline(3, 9, 17, whi[5])
    c.rect(3, 10, 8, 17, ibu[5])                  # brushed-steel left trim zone
    c.rect(55, 10, 60, 17, ibu[4])                # brushed-steel right trim zone

    # Dark Velvet Jeweler's Appraisal Pad in Center-Left (x=15..36, y=10..16)
    c.rect(15, 10, 36, 16, nav[0])
    c.frame(15, 10, 36, 16, nav[2])

    # Radiant Faceted Blue-Cyan Mana Crystal Specimen on Velvet Pad (x=23..28, y=9..14)
    c.ellipse(25.5, 13.5, 3.5, 1.8, gls[3])       # crystal bounce glow on velvet
    c.rect(24, 10, 27, 13, blu[4])
    c.vline(25, 9, 13, gls[6])
    c.vline(26, 9, 13, tel[5])
    c.px(25, 9, whi[6])
    c.px(24, 11, whi[6])

    # Precision Digital Vernier Caliper & Gem Tweezers on Velvet Pad (x=29..35, y=12..15)
    c.hline(30, 35, 13, ibu[6])                   # caliper main scale rail
    c.vline(30, 12, 15, whi[6])                   # fixed jaw
    c.vline(32, 12, 15, whi[5])                   # sliding jaw
    c.rect(32, 12, 33, 13, kur[1])                # digital LCD box on caliper
    # Tweezers on left side of velvet pad (x=17..20, y=12..15)
    c.line(17, 15, 20, 12, whi[5])
    c.line(18, 15, 20, 13, ibu[5])

    # Articulated Chrome Optical Loupe / Ring-Light Arm curving over Crystal (x=10..26, y=2..12)
    c.rect(10, 11, 13, 14, kur[2])                # heavy clamp base on bench
    c.hline(11, 12, 12, ibu[6])
    c.line(11, 11, 15, 4, whi[6])                 # lower chrome boom
    c.line(12, 11, 16, 4, stl[4])
    c.hline(15, 23, 4, whi[6])                    # upper horizontal arm
    c.hline(15, 23, 5, stl[4])
    # Illuminated Circular Optical Magnifier Loupe Head (x=22..28, y=4..7)
    c.rect(22, 4, 28, 7, kur[1])
    c.rect(23, 5, 27, 6, gls[6])                  # glowing cyan ring-light lens
    c.px(24, 5, whi[6])

    # Right Slim Appraisal Purity Readout Monitor (Class B: 1-2px slim bezel, x=41..54, y=3..12)
    c.rect(46, 11, 49, 14, ibu[5])                # monitor stand
    c.rect(41, 3, 54, 11, kur[0])
    c.hline(42, 53, 3, cwh[5])
    c.rect(42, 4, 53, 10, ink[0])
    # Mana grade "S+" & purity bar readout
    c.rect(43, 5, 45, 7, org[5])
    c.hline(47, 52, 5, whi[6])
    c.hline(47, 51, 7, gls[6])
    c.hline(43, 52, 9, tel[5])

    # Crisp 1px Front Stainless Bench Edge (y=18) & 1px Overhang Shadow (y=19)
    c.hline(3, 60, 18, whi[6])
    c.hline(3, 60, 19, kur[1])

    # --- 2) Front Vertical Elevation: Locked Sample Drawers & Appraiser Knee-Well (y=20..28) ---
    # Left 3-Drawer Precision Tool Pedestal (x=3..17, y=20..28)
    c.rect(3, 20, 17, 27, cwh[3])
    c.vline(3, 20, 27, whi[5])
    for dy in (21, 24):
        c.rect(5, dy, 15, dy + 1, stl[4])
        c.hline(8, 12, dy, whi[6])

    # Center Appraiser Knee-Well with Under-Desk Cyan Strip (x=18..43, y=20..28)
    c.rect(18, 20, 43, 27, kur[1])
    c.rect(19, 21, 42, 27, ink[0])
    c.hline(19, 42, 20, gls[5])

    # Right Security Vault Safe Drawer for Graded Stones (x=44..60, y=20..28)
    c.rect(44, 20, 60, 27, stl[3])
    c.rect(46, 21, 58, 26, kur[2])
    c.rect(48, 22, 50, 24, gls[5])                # biometric lock pad
    c.px(55, 23, tel[5])

    # Stainless Plinth Feet (y=28)
    c.hline(3, 17, 28, ibu[5])
    c.hline(44, 60, 28, ibu[4])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-auc-pod (3x3 = 48x48, Class A)
# Elevated dark-wood and glass auctioneer podium with gavel and monitor.
# ---------------------------------------------------------------------------
def make_auc_pod() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(4, 43, 45, 45, 3, asp[0])
    c.hline(7, 43, 46, asp[1])

    # --- 1) Elevated 3/4 Stepped Darkwood & Brass Auctioneer Dais Base (x=3..44, y=32..44) ---
    c.chamfer_rect(3, 32, 44, 44, 3, dwd[0])
    # 7px visible 3/4 Dais Floor Deck around Podium (y=33..39)
    c.chamfer_rect(4, 33, 43, 39, 2, dwd[3])
    c.rect(6, 34, 41, 38, red[1])                 # crimson auction-stage carpet inlay
    c.hline(5, 42, 40, cha[6])                    # crisp 1px brass stair bullnose lip
    c.rect(5, 41, 42, 43, dwd[2])                 # dais front riser
    c.hline(12, 35, 42, org[5])                   # recessed gold stage accent strip

    # --- 2) Main Dark-Walnut & Illuminated Glass Rostrum Body (x=9..38, y=11..37) ---
    c.chamfer_rect(9, 11, 38, 37, 2, dwd[0])

    # 9px deep 3/4 Dark-Wood Rostrum Desk Top (y=12..20)
    c.rect(10, 12, 37, 20, wod[3])
    c.hline(10, 37, 12, dwd[3])
    c.vline(10, 12, 20, wod[4])
    # Recessed dark leather surface on rostrum top
    c.rect(12, 13, 35, 19, dwd[1])

    # Wooden Auctioneer Gavel & Sound Block on Left of Rostrum Top (x=13..21, y=13..18)
    c.ellipse(16.0, 16.5, 3.0, 1.6, cha[5])       # round hardwood striking block
    c.rect(14, 13, 17, 15, cha[6])                # gavel mallet head
    c.px(15, 13, whi[6])
    c.line(17, 14, 21, 17, cha[5])                # gavel handle

    # Angled Live Bid Monitor & Gooseneck Mic on Right of Rostrum Top (x=24..34, y=7..17)
    c.rect(24, 8, 34, 15, kur[0])
    c.hline(25, 33, 8, ibu[6])                    # slim monitor top bezel
    c.rect(25, 9, 33, 14, ink[0])
    c.hline(26, 31, 10, org[5])                   # highest bid gold digits
    c.hline(26, 32, 12, gls[6])
    # Gooseneck mic on left rear (x=13, y=6..12)
    c.vline(13, 7, 12, ibu[5])
    c.px(14, 6, red[5])

    # Crisp 1px Brass & Walnut Front Rostrum Lip (y=20) & Shadow (y=21)
    c.hline(10, 37, 20, cha[7])
    c.hline(10, 37, 21, dwd[0])

    # --- 3) Front Elevation: Walnut Pillars Framing Glowing Glass Crest Panel (y=22..36) ---
    c.rect(10, 22, 13, 36, wod[2])                # left walnut pillar
    c.vline(10, 22, 36, wod[4])
    c.rect(34, 22, 37, 36, dwd[3])                # right walnut pillar
    # Illuminated Tempered Cyan-Glass Center Panel (x=14..33, y=22..35)
    c.rect(14, 22, 33, 35, gls[2])
    c.frame(14, 22, 33, 35, ibu[5])
    c.hline(15, 32, 23, gls[6])                   # top glass LED wash
    # Golden Scale / Mana-Crystal Auction Crest in Center of Glass Panel
    c.vline(23, 25, 32, whi[6])
    c.vline(24, 25, 32, org[5])
    c.hline(19, 28, 27, org[5])
    c.px(19, 29, gls[6])
    c.px(28, 29, gls[6])
    c.hline(10, 37, 36, cha[5])                   # brass plinth trim on rostrum base

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-auc-vlt (2x3 = 32x48, Class A)
# Security-glass pedestal housing a radiant violet high-grade mana core.
# ---------------------------------------------------------------------------
def make_auc_vlt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    pnk = R["pink"]
    kaw = R["kawara"]
    red = R["red"]
    tel = R["teal"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(5, 43, 28, 45, 2, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Armored Titanium Vault Safe Lower Pedestal (x=5..26, y=25..44) ---
    c.chamfer_rect(4, 40, 27, 44, 2, kur[0])      # bolted floor flange
    c.rect(5, 41, 26, 42, ibu[5])
    c.hline(5, 26, 43, kur[2])

    c.rect(5, 25, 26, 40, kur[0])
    c.hline(6, 25, 25, whi[6])                    # 3/4 vitrine deck sill
    c.rect(6, 26, 25, 39, stl[3])
    c.vline(6, 26, 39, cwh[5])
    c.vline(25, 26, 39, stl[2])
    # Heavy Vault Door Inset with Rotary Tri-Spoke Wheel & Digital Keypad (x=8..23, y=28..38)
    c.rect(8, 28, 23, 38, kur[2])
    c.frame(8, 28, 23, 38, stl[4])
    # Chrome vault locking wheel (left, cx=13, cy=33)
    c.rect(11, 31, 15, 35, kur[1])
    c.hline(11, 15, 33, whi[6])
    c.vline(13, 31, 35, whi[6])
    c.px(13, 33, ibu[6])
    # Digital biometric keypad + armed red/cyan LEDs (right, x=18..21, y=30..35)
    c.rect(18, 30, 21, 35, ink[0])
    c.hline(19, 20, 31, gls[6])
    c.px(19, 34, tel[5])
    c.px(20, 34, red[5])

    # --- 2) Thick Security-Glass Vitrine + 5px 3/4 Armored Top Cap (x=5..26, y=3..25) ---
    c.chamfer_rect(5, 3, 26, 9, 1, kur[0])
    # 5px deep 3/4 Brushed-Steel Top Vault Cap (y=4..8)
    c.rect(6, 4, 25, 7, ibu[5])
    c.hline(7, 24, 4, stl[3])
    c.rect(9, 5, 22, 6, cwh[5])
    c.hline(6, 25, 8, whi[6])                     # crisp 1px front cap edge
    c.hline(6, 25, 9, kur[1])

    # Tempered Security-Glass Chamber (x=6..25, y=10..24) with titanium corner bars
    c.rect(6, 10, 25, 24, gls[1])
    c.vline(6, 10, 24, ibu[5])                    # left reinforced steel corner strut
    c.vline(7, 10, 24, gls[5])
    c.vline(24, 10, 24, gls[4])
    c.vline(25, 10, 24, stl[3])                   # right reinforced steel corner strut
    # Velvet display cushion at bottom of glass chamber (y=21..24)
    c.rect(8, 22, 23, 24, kaw[1])
    c.hline(9, 22, 22, kaw[3])

    # --- 3) Radiant High-Grade Violet Mana Core Floating on Cushion (cx=15.5, cy=16.5) ---
    # Multi-layered crystalline violet-magenta glow (`kawara` + `pink` + `white`)
    c.ellipse(15.5, 16.5, 5.2, 5.6, kaw[2])       # outer deep violet aura
    # Faceted octagonal gem core
    c.chamfer_rect(12, 12, 19, 20, 2, pnk[2])
    c.chamfer_rect(13, 13, 18, 19, 2, pnk[3])
    c.rect(14, 14, 17, 18, pnk[4])
    c.rect(14, 14, 16, 16, pnk[5])
    c.rect(14, 14, 15, 15, whi[6])                # blazing core highlight
    c.px(17, 18, pnk[5])                          # lower facet reflection
    # Crisp security glass reflection streak
    c.line(8, 14, 10, 12, whi[5])
    c.line(21, 21, 23, 19, gls[5])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-auc-scl (2x2 = 32x32, Class C)
# Precision metallic electronic scale weighing glowing blue mana shards.
# ---------------------------------------------------------------------------
def make_auc_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(5, 27, 28, 29, 2, asp[0])

    # --- 1) Precision Brushed-Platinum Scale Base Body (x=4..27, y=14..28) ---
    c.chamfer_rect(4, 14, 27, 28, 2, kur[0])
    # 7px deep 3/4 Scale Upper Deck Surface (y=15..21)
    c.chamfer_rect(5, 15, 26, 21, 1, cwh[4])
    c.vline(5, 15, 21, whi[5])
    c.hline(6, 25, 21, whi[6])                    # crisp 1px front top edge

    # Angled Front Digital Control Fascia (y=22..27)
    c.rect(5, 22, 26, 27, stl[3])
    # Wide Illuminated Cyan Digital Carat/Mana LCD Readout (x=7..19, y=23..26)
    c.rect(7, 23, 19, 26, ink[0])
    c.hline(9, 17, 24, gls[6])                    # crisp glowing blue-cyan digits
    c.px(11, 25, tel[5])
    c.px(14, 25, whi[6])
    c.px(17, 25, tel[5])
    # Precision Tare / Mode tactile buttons on right (x=21..24, y=23..25)
    c.px(21, 24, tel[5])
    c.px(23, 24, org[5])
    c.px(21, 25, whi[5])
    c.px(23, 25, cwh[4])

    # Leveling rubber feet at corners (y=28)
    c.rect(6, 28, 8, 28, kur[1])
    c.rect(23, 28, 25, 28, kur[1])

    # --- 2) Acrylic Draft-Shield Collar & Circular Stainless Weighing Pan (y=6..19) ---
    # Rear & side low clear-glass draft-shield rim (x=6..25, y=7..16)
    c.vline(6, 8, 17, gls[5])
    c.vline(25, 8, 17, gls[4])
    c.hline(7, 24, 7, gls[5])

    # Circular 3/4 Elliptical Brushed-Steel Weighing Platter (cx=15.5, cy=16.5, rx=8.0, ry=3.0)
    c.ellipse(15.5, 17.0, 8.2, 3.0, kur[1])
    c.ellipse(15.5, 16.3, 7.6, 2.6, ibu[6])
    c.ellipse(15.5, 16.0, 6.2, 1.9, stl[4])

    # --- 3) Three Faceted Glowing Blue-Cyan Mana Crystal Shards on Scale Pan (y=8..17) ---
    # Tall central sapphire-cyan crystal prism (x=14..17, y=8..16)
    c.rect(14, 10, 17, 16, blu[3])
    c.vline(15, 8, 16, gls[6])
    c.vline(16, 9, 16, tel[5])
    c.px(15, 8, whi[6])
    # Left angled cyan shard (x=10..13, y=12..16)
    c.rect(11, 12, 13, 16, blu[4])
    c.vline(11, 12, 15, whi[6])
    c.px(12, 13, gls[6])
    # Right smaller teal-blue shard (x=18..20, y=13..16)
    c.rect(18, 13, 20, 16, gls[5])
    c.px(18, 13, whi[6])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-auc-cry (3x2 = 48x32, Class C)
# Reinforced steel pallet loaded with raw glowing blue-cyan mana crystals.
# ---------------------------------------------------------------------------
def make_auc_cry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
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
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # --- 1) Heavy-Duty Reinforced Steel Cargo Pallet (x=3..44, y=18..29) ---
    c.rect(3, 18, 44, 29, kur[0])
    # 7px deep 3/4 Slatted Brushed-Steel Pallet Deck (y=19..25)
    c.rect(4, 19, 43, 25, stl[3])
    for sy in (20, 22, 24):
        c.hline(5, 42, sy, ibu[5])                # steel deck slats
    # Amber industrial corner bumpers on pallet
    c.rect(4, 24, 7, 25, org[5])
    c.rect(40, 24, 43, 25, org[4])
    c.hline(4, 43, 25, whi[5])                    # crisp 1px front pallet deck edge

    # Front Elevation of Pallet with Dual Forklift Entry Tunnels (y=26..28)
    c.rect(4, 26, 43, 28, stl[2])
    c.rect(9, 26, 19, 28, kur[0])                 # left forklift pocket
    c.rect(28, 26, 38, 28, kur[0])                # right forklift pocket
    # Amber caution stripes on center stringer block
    c.px(22, 27, org[5])
    c.px(25, 27, org[5])

    # Dark Crushed Host-Rock Bed on Pallet Holding Raw Mana Ore (x=7..40, y=17..23)
    c.chamfer_rect(7, 17, 40, 23, 3, kur[2])
    c.chamfer_rect(9, 18, 38, 22, 2, nav[1])

    # --- 2) Dramatic Cluster of Raw Faceted Blue-Cyan Mana Crystals (y=2..22) ---
    def draw_crystal(cx: int, top_y: int, bot_y: int, hw: int, lean: int = 0) -> None:
        for y in range(top_y, bot_y + 1):
            dy = y - top_y
            cur_cx = cx + (dy * lean) // max(1, bot_y - top_y)
            # Pointed hexagonal tip taper over top 4px
            w = min(hw, dy) if dy < hw else hw
            lx, rx = cur_cx - w, cur_cx + w
            c.px(lx - 1, y, nav[0])               # dark sapphire outline
            c.px(rx + 1, y, nav[0])
            for x in range(lx, rx + 1):
                if x < cur_cx:
                    # Sunlit top-left crystal facet
                    col = whi[6] if (dy <= 3 or x == lx) else gls[6]
                elif x == cur_cx:
                    # Central luminous mana ridge
                    col = tel[5] if dy > 2 else whi[6]
                else:
                    # Shaded right sapphire facet
                    col = blu[4] if x < rx else blu[2]
                c.px(x, y, col)
        c.hline(cx - hw, cx + hw, bot_y, blu[1])

    # Back-row secondary crystals
    draw_crystal(15, 7, 20, 3, -1)
    draw_crystal(32, 6, 20, 3, 1)
    # Left & Right outward-leaning raw shards
    draw_crystal(10, 11, 21, 2, -2)
    draw_crystal(37, 10, 21, 2, 2)
    # Massive Hero S-Grade Primary Crystal Spire in Center (cx=23, y=2..22)
    draw_crystal(23, 2, 22, 4, 0)
    # Front smaller bright cyan cluster crystals overlapping base
    draw_crystal(18, 12, 22, 2, -1)
    draw_crystal(29, 11, 22, 2, 1)

    # Heavy cargo ratchet strap securing crystal base across front-middle (y=20..25)
    c.vline(13, 19, 25, kur[1])
    c.px(13, 22, org[5])                          # ratchet buckle
    c.vline(34, 19, 25, kur[1])
    c.px(34, 22, org[5])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-auc-row (4x2 = 64x32, Class B)
# Tiered dark-metal bidder bench with glowing bid-paddle terminals.
# ---------------------------------------------------------------------------
def make_auc_row() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(3, 29, 61, 30, asp[0])
    c.hline(5, 59, 31, asp[1])

    # --- 1) Three VIP Bidder Upholstered Seat Backs Behind Desk (y=2..12) ---
    for sx0 in (7, 25, 43):
        c.chamfer_rect(sx0, 2, sx0 + 12, 12, 1, kur[0])
        # 4px 3/4 Top Headrest Ridge (y=3..6)
        c.rect(sx0 + 1, 3, sx0 + 11, 5, red[2])
        c.hline(sx0 + 2, sx0 + 10, 4, red[3])
        c.hline(sx0 + 1, sx0 + 11, 6, org[4])     # gold piping along chair crest
        # Padded crimson leather backrest front peeking above bidder desk (y=7..11)
        c.rect(sx0 + 1, 7, sx0 + 11, 11, red[1])
        c.vline(sx0 + 1, 7, 11, red[3])

    # --- 2) Continuous Dark-Metal VIP Bidder Desk (x=2..61, y=10..29) ---
    c.rect(2, 10, 61, 29, kur[0])

    # 8px deep 3/4 Brushed Dark-Steel Desk Top (y=11..18)
    c.rect(3, 11, 60, 18, kur[3])
    c.hline(3, 60, 11, kur[2])
    c.rect(3, 11, 5, 18, ibu[5])                  # brushed platinum left end-cap
    c.vline(3, 11, 18, whi[5])
    c.rect(58, 11, 60, 18, ibu[4])                # brushed platinum right end-cap

    # 3 Glowing Electronic Bid-Paddle Terminals + Numbered Bid Paddles on Desk!
    stations = [
        (8, gls[6], False),   # Bidder 01: idle cyan
        (26, org[5], True),   # Bidder 02: ACTIVE HIGH BID (blazing gold/amber + raised LED!)
        (44, gls[6], False),  # Bidder 03: idle cyan
    ]
    for bx0, led_col, is_high in stations:
        # Recessed angled bid touchscreen terminal (x=bx0..bx0+7, y=12..16)
        c.rect(bx0, 12, bx0 + 7, 16, ink[0])
        c.frame(bx0, 12, bx0 + 7, 16, stl[4])
        c.hline(bx0 + 1, bx0 + 6, 13, led_col)
        c.hline(bx0 + 1, bx0 + 4, 15, whi[6] if is_high else tel[4])
        # Handheld Electronic Numbered Bid Paddle resting beside terminal (x=bx0+9..bx0+11, y=12..16)
        c.rect(bx0 + 9, 12, bx0 + 11, 14, whi[6] if not is_high else org[5])
        c.px(bx0 + 10, 13, nav[2] if not is_high else red[2])
        c.vline(bx0 + 10, 15, 16, kur[1])         # paddle handle

    # Crisp 1px Front Brushed-Chrome Desk Lip (y=18) & 1px Shadow (y=19)
    c.hline(3, 60, 18, whi[6])
    c.hline(3, 60, 19, kur[0])

    # --- 3) Front Vertical Elevation: Numbered VIP Booth Plaques & LED Strip (y=20..28) ---
    c.rect(3, 20, 60, 27, kur[2])
    c.hline(4, 59, 20, gls[5])                    # continuous cyan strip under desk nose
    # Active bid indicator flash under center station!
    c.hline(25, 38, 20, org[5])

    # Three recessed navy booth panels with seat numbers
    for idx, px0 in enumerate((6, 24, 42)):
        c.rect(px0, 22, px0 + 14, 26, nav[1])
        c.frame(px0, 22, px0 + 14, 26, stl[3])
        c.hline(px0 + 5, px0 + 9, 24, org[5] if idx == 1 else cwh[5])

    # Brushed-steel floor plinth rail (y=28)
    c.hline(3, 60, 28, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-auc-dsp (3x3 = 48x48, Class A)
# Velvet-draped lighted showcase holding an enchanted dagger and ring.
# ---------------------------------------------------------------------------
def make_auc_dsp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 44, 45, asp[0])
    c.hline(7, 43, 46, asp[1])

    # --- 1) Luxury Darkwood & Brass Lower Showcase Pedestal (x=4..43, y=28..44) ---
    c.rect(4, 28, 43, 44, dwd[0])
    c.hline(5, 42, 28, cha[7])                    # brass gallery trim below glass
    c.rect(5, 29, 42, 42, dwd[2])
    c.vline(5, 29, 42, wod[3])
    # Twin recessed walnut cabinet panels with gold auction crests
    for px0 in (7, 25):
        c.rect(px0, 31, px0 + 15, 40, dwd[3])
        c.frame(px0, 31, px0 + 15, 40, cha[5])
        c.rect(px0 + 6, 35, px0 + 9, 36, org[5])
    c.hline(4, 43, 43, cha[5])                    # brass base kickplate

    # --- 2) Upper Glass Vitrine & 6px 3/4 Lighted Canopy Hood (x=4..43, y=3..27) ---
    c.rect(4, 3, 43, 10, kur[0])
    # 6px deep 3/4 Brushed-Brass & Dark-Steel Canopy Top (y=4..9)
    c.rect(5, 4, 42, 8, kur[3])
    c.frame(5, 4, 42, 8, cha[5])
    c.hline(5, 42, 9, whi[6])                     # crisp 1px front canopy edge

    # Illuminated Glass Showcase Interior with Crimson Velvet Drape (x=5..42, y=10..27)
    c.rect(5, 10, 42, 27, gls[1])
    c.vline(5, 10, 27, ibu[5])
    c.vline(42, 10, 27, stl[3])
    c.hline(7, 40, 10, whi[6])                    # bright museum LED downlight bar

    # Stepped Crimson Velvet Display Riser Inside Vitrine (x=7..40, y=20..27)
    c.rect(7, 22, 40, 27, red[1])
    c.hline(7, 40, 22, red[3])                    # velvet 3/4 top plane
    # Raised velvet podium block on left for Dagger (x=9..27, y=19..24)
    c.rect(9, 20, 27, 24, red[2])
    c.hline(9, 27, 20, red[4])

    # === Artifact 1: Enchanted S-Rank Cyan-Rune Hunting Dagger on Brass Cradle (x=10..26, y=13..20) ===
    # Twin brass cradle forks
    c.vline(13, 17, 20, org[5])
    c.vline(23, 17, 20, org[5])
    # Ornate golden hilt & pommel (x=10..15, y=15..17)
    c.px(10, 16, gls[6])                          # sapphire pommel gem
    c.hline(11, 13, 16, cha[6])                   # wrapped grip
    c.vline(14, 14, 18, org[5])                   # swept golden crossguard
    # Glowing Cyan Mana-Infused Curved Dagger Blade (x=15..26, y=15..17)
    c.hline(15, 25, 15, whi[6])                   # razor spine highlight
    c.hline(15, 26, 16, gls[6])                   # glowing cyan rune fuller
    c.hline(15, 24, 17, tel[4])                   # lower blade bevel

    # === Artifact 2: Radiant Mana-Gem Ring in Open Velvet Ring Box (x=30..38, y=16..24) ===
    c.rect(30, 19, 38, 24, kur[1])                # open ring box base
    c.rect(31, 16, 37, 19, kur[2])                # angled open box lid
    c.rect(32, 17, 36, 18, whi[5])                # satin inner lid lining
    c.rect(31, 20, 37, 23, red[2])                # velvet ring cushion
    # Golden ring band + blazing cyan mana diamond
    c.frame(33, 20, 35, 22, org[5])
    c.px(34, 19, whi[6])
    c.px(34, 20, gls[6])

    # Crisp glass vitrine diagonal reflections
    c.line(7, 16, 10, 13, whi[5])
    c.line(37, 15, 40, 12, gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-auc-anl (3x2 = 48x32, Class B)
# Compact desktop spectrometer displaying crystal purity waveform.
# ---------------------------------------------------------------------------
def make_auc_anl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    fol = R["foliage"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, asp[0])

    # --- 1) Compact Steel Bench Stand Underneath Spectrometer (x=3..44, y=22..29) ---
    c.rect(3, 22, 44, 29, kur[0])
    c.rect(4, 23, 43, 25, stl[4])                 # 3/4 table edge flange
    c.hline(4, 43, 25, ibu[6])
    # Sturdy steel side legs & open under-shelf
    c.rect(4, 26, 8, 28, kur[2])
    c.rect(39, 26, 43, 28, kur[2])
    c.rect(9, 26, 38, 28, ink[0])

    # --- 2) Left Optical Laser Sample Chamber Module (x=4..19, y=5..23) ---
    c.chamfer_rect(4, 5, 19, 23, 1, kur[0])
    # 6px deep 3/4 Porcelain-White Chamber Top Cap (y=6..11)
    c.rect(5, 6, 18, 10, cwh[4])
    c.vline(5, 6, 10, whi[5])
    c.rect(8, 7, 15, 9, stl[3])                   # top sample hatch latch
    c.hline(5, 18, 11, whi[6])                    # crisp 1px front cap edge

    # Shielded Tinted-Glass Sample Window Scanning a Mana Crystal (x=6..17, y=12..21)
    c.rect(5, 12, 18, 22, cwh[3])
    c.rect(7, 13, 16, 20, ink[0])
    # Laser emitter head at top of chamber shooting red/cyan beam onto crystal
    c.rect(10, 13, 13, 14, stl[4])
    c.vline(11, 14, 16, red[5])                   # excitation laser beam!
    # Glowing blue crystal sample on mini rotary stage
    c.rect(10, 17, 13, 19, gls[6])
    c.px(11, 17, whi[6])
    c.hline(9, 14, 20, ibu[5])

    # --- 3) Right Main Spectrometer Waveform Console (x=19..43, y=6..23) ---
    c.rect(19, 6, 43, 23, kur[0])
    # 6px deep 3/4 Brushed-Platinum Top Housing (y=7..12)
    c.rect(20, 7, 42, 11, ibu[5])
    c.hline(20, 42, 7, stl[3])
    # Cooling vent slots on top plane
    for vx in range(23, 40, 3):
        c.hline(vx, vx + 1, 9, stl[3])
    c.hline(20, 42, 12, whi[6])                   # crisp 1px front top lip

    # Front Console Face: High-Contrast Purity Spectrum Screen + Rotary Dials (y=13..22)
    c.rect(20, 13, 42, 22, stl[3])
    # Wide Spectrum Oscilloscope Screen (x=21..36, y=14..21)
    c.rect(21, 14, 36, 21, ink[0])
    c.hline(22, 35, 20, gls[2])                   # baseline axis
    # Sharp spectral purity peaks (cyan/white dominant mana resonance peak!)
    peaks = [20, 19, 17, 19, 18, 15, 14, 16, 19, 17, 18, 20]
    for idx, py in enumerate(peaks):
        px_x = 23 + idx
        c.vline(px_x, py, 20, tel[5] if py <= 16 else gls[4])
        c.px(px_x, py, whi[6] if py <= 15 else gls[6])

    # Right Calibration Dials & Status LEDs (x=38..41, y=14..21)
    c.rect(38, 14, 40, 16, kur[1])
    c.px(39, 15, whi[6])                          # upper rotary knob
    c.rect(38, 18, 40, 20, kur[1])
    c.px(39, 19, ibu[6])                          # lower rotary knob
    c.px(41, 14, fol[5])                          # PASS green LED
    c.px(41, 16, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-auc-las (2x3 = 32x48, Class A)
# Twin brushed-steel security pylons projecting crisp red laser lines.
# ---------------------------------------------------------------------------
def make_auc_las() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    org = R["orange"]
    gls = R["glass"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground shadows under left and right security pylons
    c.rect(2, 43, 10, 45, asp[0])
    c.rect(23, 43, 31, 45, asp[0])

    # --- 1) Crisp Glowing Crimson Security Laser Beams Spanning Between Pylons (x=9..22) ---
    # 3 horizontal security beams + 2 diagonal cross-grid beams!
    # Diagonal X-grid beams drawn first (deep crimson red[3..4])
    c.line(9, 13, 22, 27, red[3])
    c.line(9, 27, 22, 13, red[3])
    c.line(9, 27, 22, 37, red[3])
    c.line(9, 37, 22, 27, red[3])

    # Primary intense horizontal laser trip-beams (y=13, 25, 37)
    for ly in (13, 25, 37):
        c.hline(9, 22, ly, red[4])
        for hx in range(10, 22, 3):
            c.px(hx, ly, red[5])
        # Bright laser intersection hot-spots
        c.px(15, ly, whi[6])
        c.px(16, ly, red[5])

    # --- 2) Twin Brushed-Steel Armored Laser Security Pylons (Left x=1..9, Right x=22..30) ---
    for px0, px1, is_l in ((1, 9, True), (22, 30, False)):
        # Heavy Bolted Floor Base Flange (y=40..44)
        c.rect(px0, 40, px1, 44, kur[0])
        c.rect(px0 + 1, 41, px1 - 1, 42, ibu[5])
        c.hline(px0 + 1, px1 - 1, 43, kur[2])

        # Main Pylon Body (x=px0+1..px1-1, y=4..40)
        c.chamfer_rect(px0 + 1, 4, px1 - 1, 40, 1, kur[0])
        # 5px deep 3/4 Top Cap with Red Armed Strobe (y=5..9)
        c.rect(px0 + 2, 5, px1 - 2, 8, ibu[5])
        c.hline(px0 + 3, px1 - 3, 6, red[5])      # armed red strobe lens on cap
        c.px(px0 + 3, 6, whi[6])
        c.hline(px0 + 2, px1 - 2, 9, whi[6])      # crisp 1px front cap edge

        # Brushed-Steel Vertical Elevation (y=10..39)
        c.rect(px0 + 2, 10, px1 - 2, 39, cwh[4] if is_l else stl[3])
        c.vline(px0 + 2, 10, 39, whi[5] if is_l else ibu[5])

        # Recessed Dark Optic Aperture Channel facing inward + Glowing Laser Emitter Lenses
        ap_x = px1 - 2 if is_l else px0 + 2
        c.vline(ap_x, 11, 38, ink[0])
        for ly in (13, 25, 37):
            c.px(ap_x, ly, whi[6])
            c.px(ap_x + (-1 if is_l else 1), ly, red[5])

        # Hazard amber caution stripe near bottom of each pylon (y=39)
        for hx in range(px0 + 2, px1 - 1):
            c.px(hx, 39, org[5] if hx % 2 == 0 else kur[1])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-auc-til (3x2 = 48x32, Class D, decal=true)
# Polished slate-and-silver showroom floor tile decal.
# Calm low-contrast walkable floor palette (dL <= 17.5, adj <= 2.8), zero shadow!
# ---------------------------------------------------------------------------
def make_auc_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    lan = R["lane"]
    til = R["tile"]
    tar = R["tarmac"]

    # Polished cool slate-silver showroom floor slab (x=0..47, y=0..31)
    # Using pav[2..4] + lan[0..3] + til[3] (L=43..60, span ~17 dL, super calm walkable floor!)
    c.rect(0, 0, 47, 31, pav[2])
    c.rect(1, 1, 46, 30, pav[3])

    # Crisp 16px showroom stone tile grid (3x2 tiles) with subtle silver inlay joints
    for gx in (15, 31):
        c.vline(gx, 1, 30, pav[2])
        c.vline(gx + 1, 1, 30, lan[2])
    c.hline(1, 46, 15, pav[2])
    c.hline(1, 46, 16, lan[2])

    # Subtle diagonal polished marble sheen bands inside each 16x16 slab (2-3px wide calm clusters)
    for ty in (0, 16):
        for tx in (0, 16, 32):
            for d in range(3, 12):
                x1, y1 = tx + d, ty + 13 - d
                if 2 <= x1 <= 45 and 2 <= y1 <= 29:
                    c.px(x1, y1, lan[1])
                    if x1 + 1 <= 45:
                        c.px(x1 + 1, y1, pav[4])

    # Inlaid Silver-Slate Diamond Corner Clips at Tile Intersections
    for ix in (15, 31):
        c.rect(ix - 1, 14, ix + 2, 17, til[3])
        c.rect(ix, 15, ix + 1, 16, lan[3])

    # Outer showroom inlay border trim
    c.frame(2, 2, 45, 29, lan[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-auc-bnc", 4, 2, "Class B", make_auc_bnc),
    ("hg-w01-auc-pod", 3, 3, "Class A", make_auc_pod),
    ("hg-w01-auc-vlt", 2, 3, "Class A", make_auc_vlt),
    ("hg-w01-auc-scl", 2, 2, "Class C", make_auc_scl),
    ("hg-w01-auc-cry", 3, 2, "Class C", make_auc_cry),
    ("hg-w01-auc-row", 4, 2, "Class B", make_auc_row),
    ("hg-w01-auc-dsp", 3, 3, "Class A", make_auc_dsp),
    ("hg-w01-auc-anl", 3, 2, "Class B", make_auc_anl),
    ("hg-w01-auc-las", 2, 3, "Class A", make_auc_las),
    ("hg-w01-auc-til", 3, 2, "Class D (decal)", make_auc_til),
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
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b03 Mana Appraisal & Auction House (4x QA | hunter-gate.json)",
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
