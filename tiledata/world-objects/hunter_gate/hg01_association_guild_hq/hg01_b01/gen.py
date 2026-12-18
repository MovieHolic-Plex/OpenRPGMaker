#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b01.

Slug: hg01_association_guild_hq / Batch: hg01_b01
Title: 헌터 협회 로비·각성 등급 측정실 (10)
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-ass-orb (3x3 = 48x48, Class A)
# Sleek brushed-steel pedestal cradling a glowing cyan mana-rank appraisal orb.
# ---------------------------------------------------------------------------
def make_ass_orb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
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

    # Ground contact shadow shifted bottom-right
    c.ellipse(25.0, 42.5, 17.5, 4.0, asp[0])
    c.ellipse(25.5, 43.0, 15.0, 3.0, asp[1])

    # --- 1) Stepped Octagonal Brushed-Steel Floor Dais (x=6..41, y=35..45) ---
    c.chamfer_rect(6, 35, 41, 45, 5, kur[0])
    c.chamfer_rect(7, 36, 40, 42, 4, ibu[4])      # 7px visible 3/4 octagonal top deck
    c.chamfer_rect(9, 37, 38, 41, 3, stl[5])
    # Glowing cyan mana circuit ring inset on dais top
    c.ellipse_ring(23.5, 39.0, 12.5, 2.5, gls[5], steps=80)
    c.hline(11, 36, 42, whi[5])                   # crisp 1px front lip
    c.hline(9, 38, 43, kur[2])                    # vertical riser face
    c.hline(14, 33, 43, gls[5])                   # front cyan floor indicator strip
    c.hline(10, 37, 44, kur[1])

    # --- 2) Brushed-Platinum Appraisal Pedestal Column (x=13..34, y=21..39) ---
    c.chamfer_rect(13, 21, 34, 39, 3, kur[0])
    # 5px deep 3/4 Pedestal Cradle Collar Top Plane (y=21..25)
    c.chamfer_rect(14, 21, 33, 25, 2, cwh[4])
    c.ellipse(23.5, 23.0, 7.5, 2.0, ink[0])       # recessed emitter well under orb
    c.ellipse_ring(23.5, 23.0, 7.5, 2.0, gls[5], steps=64)
    c.hline(15, 32, 25, whi[6])                   # crisp front collar lip
    c.hline(14, 33, 26, kur[1])                   # collar overhang shadow

    # Front Elevation of Pedestal (y=27..38)
    c.rect(14, 27, 33, 38, stl[3])
    c.rect(14, 27, 17, 37, cwh[4])                # sunlit left titanium cheek
    c.vline(14, 27, 37, whi[5])
    c.rect(30, 27, 33, 37, stl[2])                # shaded right titanium cheek
    # Central dark-glass rank readout & palm-sensor panel (x=18..29, y=27..37)
    c.rect(18, 27, 29, 37, ink[0])
    c.frame(18, 27, 29, 37, stl[4])
    # E-D-C-B-A-S Ascending Mana Rank Meter Bars (left side of readout)
    c.hline(20, 22, 35, blu[3])
    c.hline(20, 23, 33, gls[4])
    c.hline(20, 24, 31, tel[5])
    c.hline(20, 25, 29, whi[6])
    c.px(26, 29, org[5])                          # S-rank threshold pip
    # Glowing cyan hunter palm-scan pad on right half
    c.rect(25, 32, 27, 35, gls[2])
    c.rect(25, 33, 26, 34, gls[6])
    c.px(26, 33, whi[6])

    # --- 3) Rear Brushed-Steel Cradle Prongs behind Orb ---
    c.vline(14, 15, 22, stl[3])
    c.px(15, 14, stl[4])
    c.vline(33, 15, 22, kur[3])
    c.px(32, 14, stl[2])

    # --- 4) Radiant Cyan-Sapphire Mana Appraisal Sphere (cx=23.5, cy=13.5, r=9.5) ---
    # Outer dark-sapphire glass rim
    c.ellipse(23.5, 13.5, 9.6, 9.4, nav[1])
    c.ellipse(23.5, 13.5, 8.7, 8.5, blu[2])
    c.ellipse(23.2, 13.2, 7.5, 7.3, gls[3])
    c.ellipse(22.8, 12.6, 6.0, 5.8, gls[4])
    # Swirling luminous cyan/teal mana vortex core inside crystal sphere
    c.ellipse(22.4, 12.2, 4.3, 4.1, tel[5])
    c.ellipse(22.0, 11.8, 2.7, 2.5, gls[6])
    c.rect(21, 10, 23, 12, whi[6])
    # Internal mana-vein arcs
    c.line(18, 15, 22, 12, whi[6])
    c.line(23, 13, 28, 16, tel[5])
    c.line(20, 18, 26, 15, gls[6])
    # Crisp top-left glass specular highlight & bottom internal bounce light
    c.rect(18, 7, 20, 8, whi[6])
    c.px(17, 9, whi[6])
    c.hline(21, 26, 20, gls[5])

    # Front brushed-platinum claw prongs gripping lower sphere
    for px0, is_l in ((15, True), (32, False)):
        c.vline(px0, 17, 23, cwh[5] if is_l else stl[4])
        c.px(px0 + (1 if is_l else -1), 16, whi[6] if is_l else cwh[4])
        c.px(px0, 19, gls[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-ass-dsk (4x2 = 64x32, Class B)
# Curved modern white-and-navy reception desk with dual holographic monitors.
# ---------------------------------------------------------------------------
def make_ass_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 3, asp[0])
    c.hline(7, 59, 31, asp[1])

    # --- 1) Curved Modern Reception Counter Body (x=2..61, y=8..29) ---
    # Straight vertical side walls (x=2, x=61), rounded-chamfered corners
    c.chamfer_rect(2, 8, 61, 29, 3, kur[0])

    # 8px deep 3/4 Porcelain-White Quartz Counter Top (y=9..16)
    c.chamfer_rect(3, 9, 60, 16, 2, cwh[5])
    c.hline(5, 58, 9, cwh[3])                     # rear top edge
    c.vline(3, 10, 16, whi[6])                    # sunlit left wrap
    # Inner navy reception work-well behind front transaction ledge (x=11..52, y=12..15)
    c.rect(11, 12, 52, 15, cwh[4])
    c.hline(10, 53, 11, whi[6])                   # raised front/top transaction counter step

    # Countertop Props: License NFC Scanner (left), Pamphlet Stand (right), Desk Mic
    # Left NFC Hunter Card Pad (x=6..9, y=12..14)
    c.rect(6, 12, 9, 14, kur[1])
    c.hline(7, 8, 13, gls[6])
    # Right Acrylic Brochure Holder (x=54..58, y=10..14)
    c.rect(54, 11, 58, 14, stl[3])
    c.rect(55, 10, 57, 13, whi[6])
    c.hline(55, 57, 11, blu[4])

    # Crisp 1px Front Quartz Counter Bullnose Lip (y=17) & 1px Overhang Shadow (y=18)
    c.hline(4, 59, 17, whi[6])
    c.hline(3, 60, 18, nav[0])

    # --- 2) Front Vertical Elevation: Sleek Navy & Brushed-Platinum Fascia (y=19..28) ---
    c.rect(3, 19, 60, 28, nav[1])
    # Curved white outer architectural end-pillars (x=3..10, x=53..60)
    c.rect(3, 19, 10, 27, cwh[4])
    c.vline(3, 19, 27, whi[5])
    c.rect(53, 19, 60, 27, cwh[2])
    c.vline(60, 19, 27, stl[3])

    # Deep Navy Recessed Center Panel (x=11..52, y=19..27) with Glowing Cyan Under-Lip Strip
    c.rect(12, 19, 51, 26, nav[2])
    c.hline(11, 52, 19, gls[6])                   # continuous cyan LED accent strip!
    c.hline(20, 43, 19, whi[6])
    # Vertical brushed-steel accent ribs
    c.vline(11, 19, 27, ibu[5])
    c.vline(52, 19, 27, ibu[4])

    # Central Metallic Hunter Association Winged Crest on Front Panel (x=28..35, y=21..25)
    c.hline(26, 37, 22, cwh[5])                   # upper wings
    c.hline(28, 35, 23, whi[6])
    c.rect(30, 21, 33, 25, gls[5])                # central sapphire shield
    c.rect(31, 22, 32, 24, whi[6])

    # Brushed-Steel Kickplate Plinth (y=27..28)
    c.hline(4, 59, 27, ibu[5])
    c.hline(5, 58, 28, kur[1])

    # --- 3) Dual Slim Holographic Monitors on Chrome Stands (Class B: 1-2px slim bezel!) ---
    for sx0, sx1, is_l in ((15, 29, True), (34, 48, False)):
        # Chrome stand post anchored on worktop (y=11..14)
        c.rect(sx0 + 6, 12, sx0 + 8, 14, ibu[5])
        c.hline(sx0 + 4, sx0 + 10, 14, kur[2])    # keyboard/mat in front of stand
        # Slim translucent-cyan holographic monitor pane (y=3..11)
        c.rect(sx0, 3, sx1, 11, gls[2])
        c.frame(sx0, 3, sx1, 11, gls[5])
        c.hline(sx0 + 1, sx1 - 1, 3, whi[6])      # crisp 1px top glass edge (no thick box!)
        c.rect(sx0 + 1, 4, sx1 - 1, 10, ink[0])
        if is_l:
            # Hunter ID lookup card & rank badge UI
            c.rect(sx0 + 2, 5, sx0 + 5, 8, gls[5])
            c.px(sx0 + 3, 6, whi[6])
            c.hline(sx0 + 7, sx1 - 2, 5, whi[6])
            c.hline(sx0 + 7, sx1 - 3, 7, tel[5])
            c.hline(sx0 + 7, sx1 - 4, 9, gls[4])
        else:
            # Gate status chart & alert indicator
            c.hline(sx0 + 2, sx1 - 2, 5, tel[5])
            c.vline(sx0 + 3, 7, 9, gls[5])
            c.vline(sx0 + 6, 6, 9, tel[5])
            c.vline(sx0 + 9, 5, 9, whi[6])
            c.rect(sx1 - 3, 7, sx1 - 2, 9, org[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-ass-brd (4x3 = 64x48, Class A)
# Tall dark-frame digital wall display showing glowing blue and red gate alerts.
# ---------------------------------------------------------------------------
def make_ass_brd() -> Canvas:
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

    # Ground contact shadow under standing display monolith
    c.rect(4, 44, 61, 45, asp[0])
    c.hline(6, 59, 46, asp[1])

    # --- 1) Floor-Standing Titanium Display Monolith Frame (x=2..61, y=2..44) ---
    c.chamfer_rect(2, 2, 61, 44, 2, kur[0])

    # 6px deep 3/4 Top Armored Canopy Plane (y=3..8)
    c.rect(3, 3, 60, 7, ibu[5])
    c.hline(4, 59, 3, stl[3])
    c.rect(3, 4, 11, 7, cwh[4])                   # white-platinum left shoulder cap
    c.rect(52, 4, 60, 7, cwh[3])                  # white-platinum right shoulder cap
    # Top emergency strobe beacon strip in center of hood
    c.rect(24, 4, 39, 6, kur[1])
    c.hline(25, 31, 5, gls[6])
    c.hline(32, 38, 5, red[4])
    c.hline(3, 60, 8, whi[6])                     # crisp 1px front canopy edge
    c.hline(3, 60, 9, kur[1])                     # 1px overhang shadow

    # Side Brushed-Steel Structural Pillars (x=3..5 and x=58..60, y=10..39)
    c.rect(3, 10, 5, 39, stl[4])
    c.vline(3, 10, 39, cwh[5])
    c.rect(58, 10, 60, 39, stl[2])

    # --- 2) Large Digital Gate-Alert Matrix Screen (x=6..57, y=10..37) ---
    c.rect(6, 10, 57, 37, ink[0])
    c.frame(6, 10, 57, 37, kur[3])
    # Top status header bar (y=11..13)
    c.rect(7, 11, 56, 13, nav[1])
    c.hline(9, 24, 12, gls[6])                    # "GATE MONITOR" title blocks
    c.hline(46, 54, 12, red[4])                   # "ALERT: RED" badge

    # Left Pane (x=8..35, y=15..33): Tactical Sector Map with Blue & Red Gate Rifts
    c.rect(8, 15, 35, 33, nav[0])
    # Sector grid lines
    for gx in (15, 22, 29):
        c.vline(gx, 15, 33, nav[1])
    for gy in (20, 26):
        c.hline(8, 35, gy, nav[1])
    # Stylized river / metro coastline diagonal across sector map
    c.line(9, 28, 20, 23, blu[2])
    c.line(20, 23, 34, 25, blu[2])

    # Active Blue Gates (B-rank & C-rank dimensional portals)
    for bx, by in ((12, 18), (27, 29), (31, 18)):
        c.rect(bx - 1, by - 1, bx + 1, by + 1, blu[4])
        c.px(bx, by, gls[6])
        c.px(bx, by - 1, whi[6])

    # Critical S-Rank RED GATE Alert Swirl + Reticle (cx=21, cy=24)
    c.frame(18, 21, 24, 27, red[3])
    c.px(19, 21, ink[0])
    c.px(23, 21, ink[0])
    c.rect(20, 23, 22, 25, red[4])
    c.px(21, 24, whi[6])
    c.px(20, 23, org[5])

    # Right Pane (x=37..55, y=15..33): Real-Time Gate Rank Dispatch Table
    c.vline(36, 15, 33, stl[2])
    # Row 1: S-Rank Red Gate row (highlighted crimson)
    c.rect(38, 16, 55, 19, red[1])
    c.rect(39, 17, 41, 18, red[5])                # [S] badge
    c.hline(43, 53, 17, whi[6])
    c.hline(43, 50, 18, org[5])
    # Row 2: A-Rank Blue Gate
    c.rect(38, 21, 55, 24, blu[0])
    c.rect(39, 22, 41, 23, gls[6])                # [A] badge
    c.hline(43, 53, 22, gls[5])
    c.hline(43, 49, 23, blu[4])
    # Row 3: B-Rank Gate
    c.rect(39, 26, 41, 27, tel[5])                # [B] badge
    c.hline(43, 52, 26, tel[4])
    # Row 4: C-Rank Cleared Gate
    c.rect(39, 30, 41, 31, blu[3])                # [C] badge
    c.hline(43, 51, 30, stl[4])

    # Bottom Live Scrolling News Ticker Bar (y=35..36)
    c.rect(7, 35, 56, 36, kur[1])
    for tx in (9, 13, 19, 25, 33, 41, 48):
        c.hline(tx, tx + 3, 35, org[5] if tx in (9, 33) else gls[5])

    # --- 3) Heavy Stepped Brushed-Steel Pedestal Base (x=2..61, y=38..44) ---
    c.rect(3, 38, 60, 40, ibu[5])                 # 3px 3/4 lower ledge top
    c.hline(3, 60, 40, whi[5])
    c.rect(3, 41, 60, 43, kur[2])
    c.hline(14, 49, 42, gls[5])                   # cyan power indicator bar
    c.px(8, 42, stl[5])                           # anchor bolt left
    c.px(55, 42, stl[5])                          # anchor bolt right

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-ass-gat (3x2 = 48x32, Class B)
# Glass-and-steel lobby turnstile scanner glowing with blue card-reader strips.
# ---------------------------------------------------------------------------
def make_ass_gat() -> Canvas:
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
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground shadows under all 3 turnstile pods (forming 2 walkthrough lanes)
    for gx0, gx1 in ((2, 12), (19, 29), (36, 46)):
        c.rect(gx0 + 1, 28, gx1 + 1, 30, asp[0])

    # --- 1) Translucent-Look Cyan Tempered Glass Barrier Wings in Both Lanes ---
    # Lane 1 (x=12..18) = OPEN/GREEN-CYAN; Lane 2 (x=29..35) = CLOSED/LOCKED
    # Lane 1 retracted glass wings (slim 2px wings)
    c.rect(12, 15, 13, 24, gls[4])
    c.vline(13, 15, 24, whi[6])
    c.rect(17, 15, 18, 24, gls[4])
    c.vline(17, 15, 24, whi[6])
    # Lane 2 closed glass barrier paddles meeting at center x=32
    c.rect(29, 14, 31, 24, gls[3])
    c.hline(29, 31, 14, gls[6])
    c.vline(31, 15, 24, whi[6])
    c.rect(33, 14, 35, 24, gls[2])
    c.hline(33, 35, 14, gls[6])
    c.vline(33, 15, 24, tel[5])
    # Diagonal glass glint on closed wings
    c.line(29, 18, 31, 16, whi[5])
    c.line(33, 20, 35, 18, gls[5])

    # --- 2) Three Brushed-Steel & White Turnstile Scanner Pods ---
    for idx, (px0, px1) in enumerate(((2, 11), (19, 28), (36, 45))):
        c.chamfer_rect(px0, 6, px1, 28, 1, kur[0])

        # 7px deep 3/4 Rounded Brushed-Platinum Top Deck (y=7..13)
        c.rect(px0 + 1, 7, px1 - 1, 13, cwh[4])
        c.hline(px0 + 1, px1 - 1, 7, stl[4])
        c.vline(px0 + 1, 7, 13, whi[5])

        # Recessed Dark-Glass NFC Hunter-License Card Reader Strip on Top (y=8..12)
        c.rect(px0 + 2, 8, px1 - 2, 12, ink[0])
        c.hline(px0 + 2, px1 - 2, 9, gls[6])      # glowing blue card-reader strip!
        c.hline(px0 + 3, px1 - 3, 10, blu[4])
        c.px(px0 + 4, 9, whi[6])
        # Pass indicator pip at front of top deck
        c.hline(px0 + 3, px1 - 3, 12, fol[5] if idx < 2 else red[4])

        # Crisp 1px Front Stainless Nose Lip (y=14) & 1px Shadow (y=15)
        c.hline(px0 + 1, px1 - 1, 14, whi[6])
        c.hline(px0 + 1, px1 - 1, 15, kur[1])

        # Front Vertical Elevation of Turnstile Pod (y=16..27)
        c.rect(px0 + 1, 16, px1 - 1, 26, stl[3])
        c.vline(px0 + 1, 16, 26, cwh[5])
        c.vline(px1 - 1, 16, 26, stl[2])
        # Front vertical direction arrow display panel (y=17..22)
        c.rect(px0 + 2, 17, px1 - 2, 22, ink[0])
        if idx < 2:
            # Upward glowing cyan/green entry arrow
            cx = (px0 + px1) // 2
            c.px(cx, 18, whi[6])
            c.hline(cx - 1, cx + 1, 19, tel[5])
            c.vline(cx, 19, 21, gls[6])
        else:
            # Red stop bar on rightmost lane barrier
            c.hline(px0 + 3, px1 - 3, 19, red[4])
            c.hline(px0 + 3, px1 - 3, 20, red[5])

        # Heavy stainless floor plinth (y=26..27)
        c.hline(px0 + 1, px1 - 1, 26, ibu[6])
        c.hline(px0 + 1, px1 - 1, 27, kur[2])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-ass-sof (4x2 = 64x32, Class B)
# Clean modern dark-slate leather lobby sofa with chrome legs.
# ---------------------------------------------------------------------------
def make_ass_sof() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow underneath suspended sofa frame & chrome legs
    c.rect(4, 28, 60, 30, asp[0])
    c.hline(6, 58, 31, asp[1])

    # --- 1) Brushed-Chrome Architectural Sled Legs & Under-Frame (y=24..29) ---
    # Continuous chrome base rail under leather body (y=24..25)
    c.rect(3, 24, 60, 25, kur[0])
    c.hline(4, 59, 24, whi[6])
    c.hline(4, 59, 25, stl[4])
    # 4 sturdy chrome legs with rear depth offset
    for lx in (5, 22, 40, 56):
        c.rect(lx, 26, lx + 2, 29, kur[1])
        c.vline(lx, 26, 29, whi[6])
        c.vline(lx + 1, 26, 29, ibu[5])

    # --- 2) Backrest Block with 5px Deep 3/4 Top Plane (x=3..60, y=4..16) ---
    c.chamfer_rect(3, 4, 60, 16, 1, kur[0])
    # 5px 3/4 Top Leather Crest of Backrest (y=5..9)
    c.rect(4, 5, 59, 9, kur[4])
    c.hline(5, 58, 5, kur[3])
    c.hline(5, 58, 6, til[3])                     # subtle cool-slate leather sheen
    c.hline(4, 59, 9, ibu[5])                     # crisp 1px front ridge highlight of backrest
    # Front Padded Backrest Cushions (3 modular sections: x=8..23, 24..39, 40..55, y=10..15)
    c.rect(8, 10, 55, 15, kur[2])
    for cx0, cx1 in ((8, 22), (24, 39), (41, 55)):
        c.rect(cx0, 10, cx1, 14, til[1])
        c.hline(cx0 + 1, cx1 - 1, 11, til[2])
        # Subtle button-tuft dimple in each backrest cushion
        mx = (cx0 + cx1) // 2
        c.px(mx, 12, kur[0])
        c.px(mx + 1, 12, til[3])
    # Cushion seam channels
    c.vline(23, 5, 15, kur[0])
    c.vline(40, 5, 15, kur[0])

    # --- 3) 6px Deep 3/4 Tufted Seat Cushions + Front Apron (x=8..55, y=14..23) ---
    c.rect(8, 14, 55, 23, kur[0])
    # 6px 3/4 Horizontal Seat Plane (y=14..19)
    for cx0, cx1 in ((8, 22), (24, 39), (41, 55)):
        c.rect(cx0, 14, cx1, 19, til[2])
        c.hline(cx0, cx1, 14, kur[1])             # crease shadow against backrest
        c.hline(cx0 + 1, cx1 - 1, 16, til[3])     # sunlit leather seat plane
        c.hline(cx0, cx1, 19, stl[5])             # crisp 1px front piped leather seam
        # Front vertical seat cushion thickness (y=20..23)
        c.rect(cx0, 20, cx1, 22, kur[2])
        c.hline(cx0, cx1, 23, kur[1])
    c.vline(23, 14, 23, kur[0])
    c.vline(40, 14, 23, kur[0])

    # Accent cyan-piped lumbar pillow on left seat (x=9..15, y=11..16)
    c.chamfer_rect(9, 11, 15, 16, 1, nav[3])
    c.hline(10, 14, 12, gls[5])
    c.px(11, 12, whi[6])

    # --- 4) Twin Squared Leather Armrests with 6px 3/4 Top Planes (x=2..8, x=55..61) ---
    for ax0, ax1, is_l in ((2, 8, True), (55, 61, False)):
        c.rect(ax0, 9, ax1, 23, kur[0])
        # 6px 3/4 Armrest Top Plane (y=10..15)
        c.rect(ax0 + 1, 10, ax1 - 1, 15, kur[4] if is_l else kur[3])
        c.vline(ax0 + 1, 10, 15, stl[5] if is_l else kur[4])
        c.hline(ax0 + 1, ax1 - 1, 15, ibu[6] if is_l else stl[5])  # front armrest edge
        # Armrest Front Vertical Face (y=16..23)
        c.rect(ax0 + 1, 16, ax1 - 1, 22, kur[2])
        # Chrome trim inlay bar on front of armrest
        c.hline(ax0 + 2, ax1 - 2, 18, whi[5] if is_l else ibu[5])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-ass-ksk (2x3 = 32x48, Class A)
# Standing touchscreen hunter quest terminal with illuminated blue screen.
# ---------------------------------------------------------------------------
def make_ass_ksk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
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
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(5, 43, 28, 45, 2, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Main Standing Kiosk Chassis (x=5..26, y=3..44) ---
    c.chamfer_rect(4, 40, 27, 44, 2, kur[0])      # wider heavy base plate
    c.rect(5, 41, 26, 42, ibu[5])                 # 3/4 base plate top flange
    c.hline(5, 26, 43, kur[2])

    c.chamfer_rect(5, 3, 26, 41, 2, kur[0])

    # 6px deep 3/4 Top Hood Plane (y=4..9)
    c.rect(6, 4, 25, 8, cwh[4])
    c.hline(7, 24, 4, stl[4])
    c.vline(6, 4, 8, whi[5])
    # Glowing cyan "QUEST" beacon strip recessed on top brow (y=6..7)
    c.rect(9, 6, 22, 7, ink[0])
    c.hline(10, 21, 6, gls[6])
    c.px(15, 6, whi[6])
    c.px(16, 6, whi[6])
    c.hline(6, 25, 9, whi[6])                     # crisp 1px front hood lip
    c.hline(6, 25, 10, kur[1])                    # 1px overhang shadow

    # White-Platinum Side Bezels (x=6..7 and x=24..25, y=11..28)
    c.rect(6, 11, 7, 28, cwh[4])
    c.vline(6, 11, 28, whi[5])
    c.rect(24, 11, 25, 28, cwh[2])

    # --- 2) Vertical Illuminated Blue Quest Touchscreen (x=8..23, y=11..27) ---
    c.rect(8, 11, 23, 27, nav[0])
    c.hline(8, 23, 11, blu[3])
    # Quest Card 1 (S-Rank Urgent Raid)
    c.rect(9, 13, 22, 16, blu[1])
    c.rect(10, 14, 11, 15, red[5])                # S badge
    c.hline(13, 20, 14, whi[6])
    c.hline(13, 18, 15, gls[5])
    # Quest Card 2 (A-Rank Subjugation)
    c.rect(9, 18, 22, 21, blu[1])
    c.rect(10, 19, 11, 20, org[5])                # A badge
    c.hline(13, 21, 19, gls[6])
    c.hline(13, 19, 20, tel[4])
    # Quest Card 3 (B-Rank Mining Escort)
    c.rect(9, 23, 22, 26, blu[1])
    c.rect(10, 24, 11, 25, tel[5])                # B badge
    c.hline(13, 20, 24, gls[5])
    c.hline(19, 21, 25, whi[6])                   # "ACCEPT" button highlight

    # --- 3) Projecting 4px 3/4 Mid Scanner Shelf (x=5..26, y=28..32) ---
    c.rect(6, 28, 25, 31, cwh[5])
    c.hline(6, 25, 28, stl[3])
    # Left NFC Hunter License Reader Pad & Right Receipt Printer Slot on shelf
    c.rect(8, 29, 13, 30, ink[0])
    c.hline(9, 12, 29, gls[6])
    c.rect(17, 29, 22, 30, kur[2])
    c.hline(18, 20, 30, whi[6])                   # white quest slip peeking out!
    c.hline(6, 25, 31, whi[6])                    # crisp front shelf lip
    c.hline(6, 25, 32, kur[1])                    # shelf shadow

    # --- 4) Lower Brushed-Steel Service Cabinet Front (y=33..40) ---
    c.rect(6, 33, 25, 40, cwh[3])
    c.vline(6, 33, 40, cwh[5])
    c.rect(9, 34, 22, 39, nav[1])
    c.vline(15, 35, 38, gls[5])                   # subtle glowing association stripe
    c.vline(16, 35, 38, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-ass-trp (3x3 = 48x48, Class A)
# Illuminated glass cabinet displaying guild medals and mana-stone trophies.
# ---------------------------------------------------------------------------
def make_ass_trp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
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
    pnk = R["pink"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(5, 44, 44, 45, asp[0])
    c.hline(7, 43, 46, asp[1])

    # --- 1) Tall Trophy Cabinet Chassis (x=4..43, y=2..44) ---
    c.rect(4, 2, 43, 44, kur[0])

    # 6px deep 3/4 Brushed-Platinum Canopy Top (y=3..8)
    c.rect(5, 3, 42, 7, ibu[5])
    c.hline(5, 42, 3, stl[3])
    c.vline(5, 3, 7, cwh[5])
    c.rect(10, 4, 37, 6, cwh[4])                  # raised crown plate
    c.hline(5, 42, 8, whi[6])                     # crisp 1px front canopy edge
    c.hline(5, 42, 9, kur[1])                     # 1px canopy overhang shadow

    # Side Titanium Mullions (x=5..6 and x=41..42, y=10..34)
    c.rect(5, 10, 6, 34, cwh[4])
    c.vline(5, 10, 34, whi[5])
    c.rect(41, 10, 42, 34, stl[3])

    # --- 2) Illuminated Cyan-Tinted Glass Display Interior (x=7..40, y=10..34) ---
    c.rect(7, 10, 40, 34, nav[0])
    # Top museum LED downlight strip (y=10)
    c.hline(8, 39, 10, whi[6])
    c.hline(8, 39, 11, gls[5])
    # Center vertical glass double-door seam
    c.vline(23, 11, 34, gls[4])

    # === Upper Shelf (y=12..21, glass shelf at y=22) ===
    # Left Trophy: Crimson velvet easel holding Golden S-Rank Star Medal (x=9..16, y=14..21)
    c.rect(10, 14, 16, 21, red[1])
    c.frame(10, 14, 16, 21, org[3])
    c.rect(12, 16, 14, 18, org[5])
    c.px(13, 16, whi[6])
    c.vline(13, 14, 15, red[4])                   # medal ribbon

    # Center Trophy: Winged Platinum & Sapphire National Hunter Cup (x=20..27, y=13..21)
    c.rect(21, 19, 26, 21, kur[2])                # cup plinth
    c.vline(23, 17, 19, org[5])
    c.vline(24, 17, 19, org[4])
    c.rect(21, 14, 26, 17, org[5])                # golden chalice bowl
    c.hline(20, 27, 14, whi[6])                   # winged handles
    c.rect(23, 15, 24, 16, gls[6])                # embedded mana gem

    # Right Trophy: Radiant Blue-Cyan Raw Mana-Crystal Cluster on Stand (x=31..38, y=14..21)
    c.hline(31, 38, 21, stl[4])
    c.vline(34, 14, 20, gls[6])                   # tall center crystal spire
    c.vline(35, 15, 20, tel[5])
    c.vline(32, 16, 20, blu[4])                   # left crystal shard
    c.vline(37, 17, 20, gls[5])                   # right crystal shard
    c.px(34, 14, whi[6])

    # Illuminated Glass Shelf Divider (y=22)
    c.hline(7, 40, 22, gls[6])

    # === Lower Shelf (y=23..33) ===
    # Left: Violet-Pink A-Rank Boss Core Sphere on pedestal (x=10..16, y=26..33)
    c.rect(11, 31, 15, 33, stl[3])
    c.ellipse(13.0, 28.5, 2.5, 2.5, pnk[3])
    c.rect(12, 27, 13, 28, pnk[5])
    c.px(12, 27, whi[6])

    # Center: Ceremonial Engraved Silver Plaque (x=19..28, y=26..33)
    c.rect(19, 26, 28, 33, ibu[6])
    c.frame(19, 26, 28, 33, stl[3])
    c.hline(21, 26, 28, nav[3])
    c.hline(21, 26, 30, stl[4])
    c.px(23, 27, org[5])

    # Right: Twin Crossed Guild Commendation Medals (x=31..38, y=26..33)
    c.rect(31, 26, 38, 33, nav[2])
    c.rect(32, 28, 33, 29, org[5])
    c.rect(36, 28, 37, 29, whi[6])
    c.hline(32, 37, 31, gls[5])

    # Crisp diagonal glass door reflections across front panes
    for d in range(5):
        c.px(9 + d, 13 + d, whi[5])
        c.px(27 + d, 24 + d, gls[6])

    # --- 3) Lower Navy & Brushed-Steel Cabinet Base (y=35..43) ---
    c.hline(5, 42, 35, whi[6])                    # 3/4 lower cabinet sill lip
    c.rect(5, 36, 42, 42, nav[1])
    c.rect(7, 37, 22, 41, nav[2])                 # left lower storage door
    c.rect(25, 37, 40, 41, nav[2])                # right lower storage door
    c.px(21, 39, whi[6])                          # chrome door pulls
    c.px(26, 39, whi[6])
    c.hline(5, 42, 43, ibu[5])                    # stainless base trim

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-ass-stn (3x2 = 48x32, Class C)
# Chrome stanchion posts linked by taut navy barrier straps.
# Uses front/back 3/4 depth stagger + 4px elliptical caps + disc bases.
# ---------------------------------------------------------------------------
def make_ass_stn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Three posts arranged in 3/4 zig-zag queue depth:
    # Rear-Left (cx=8, base_y=23), Front-Center (cx=24, base_y=28), Rear-Right (cx=40, base_y=23)
    posts = [
        (8, 5, 23, False),   # Rear-Left
        (40, 5, 23, False),  # Rear-Right
        (24, 10, 28, True),  # Front-Center (5px lower for unmistakable 3/4 depth!)
    ]

    # Ground contact shadows under all 3 weighted disc bases
    for cx, _, by, _ in posts:
        c.ellipse(cx + 1.0, by + 1.0, 5.5, 2.5, asp[0])

    # Draw Rear Strap spanning directly between Rear-Left (8, 9) and Rear-Right (40, 9)
    for x in range(10, 39):
        sag = 1 if 18 <= x <= 30 else 0
        c.px(x, 8 + sag, nav[1])
        c.px(x, 9 + sag, nav[2])
        c.px(x, 10 + sag, nav[0])
        if x % 6 in (0, 1):
            c.px(x, 9 + sag, gls[5])              # reflective association stripe

    def draw_post(cx: int, ty: int, by: int, is_front: bool) -> None:
        # Weighted 3/4 Elliptical Chrome Disc Base (rx=5, ry=2.5)
        c.ellipse(float(cx), float(by), 5.2, 2.6, kur[0])
        c.ellipse(float(cx), float(by - 0.5), 4.3, 1.9, ibu[5] if is_front else stl[4])
        c.hline(cx - 2, cx + 1, by - 1, whi[6] if is_front else cwh[5])
        c.hline(cx - 3, cx + 3, by + 1, stl[3])

        # Cylindrical 4px Chrome Post Shaft (x=cx-1..cx+1)
        c.vline(cx - 2, ty + 4, by - 1, kur[0])
        c.vline(cx - 1, ty + 4, by - 1, whi[6] if is_front else cwh[5])
        c.vline(cx, ty + 4, by - 1, ibu[5])
        c.vline(cx + 1, ty + 4, by - 1, stl[2])

        # Retractable Strap Cassette Head with 4px Elliptical Top Cap (y=ty..ty+4)
        c.rect(cx - 2, ty, cx + 2, ty + 5, kur[0])
        c.rect(cx - 1, ty + 1, cx + 1, ty + 3, whi[6] if is_front else cwh[5])
        c.px(cx - 1, ty + 1, whi[6])
        c.hline(cx - 1, cx + 1, ty + 3, gls[6])   # cyan cassette ring
        c.hline(cx - 1, cx + 1, ty + 4, kur[2])

    # Draw Rear-Left and Rear-Right posts first
    draw_post(*posts[0])
    draw_post(*posts[1])

    # Draw Diagonal Taut Navy Barrier Straps from Rear-Left & Rear-Right forward to Front-Center!
    # Left diagonal strap: (9, 9) -> (22, 14)
    for x in range(10, 23):
        t = (x - 10) / 12.0
        sy = int(round(9 + t * 5.0))
        c.px(x, sy - 1, nav[3])                   # sunlit top edge of strap
        c.px(x, sy, nav[2])
        c.px(x, sy + 1, nav[1])
        c.px(x, sy + 2, kur[0])
        if x in (14, 15, 19, 20):
            c.px(x, sy, cwh[5])                   # crisp association chevron stripe

    # Right diagonal strap: (26, 14) -> (38, 9)
    for x in range(26, 39):
        t = (x - 26) / 12.0
        sy = int(round(14 - t * 5.0))
        c.px(x, sy - 1, nav[3])
        c.px(x, sy, nav[2])
        c.px(x, sy + 1, nav[1])
        c.px(x, sy + 2, kur[0])
        if x in (29, 30, 34, 35):
            c.px(x, sy, cwh[5])

    # Finally draw Front-Center post in foreground
    draw_post(*posts[2])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-ass-emb (2x3 = 32x48, Class A)
# Polished dark marble lobby pillar bearing a metallic blue association crest.
# ---------------------------------------------------------------------------
def make_ass_emb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    stn = R["stone"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 43, 28, 45, 2, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Stepped Dark-Marble Plinth Base (x=4..27, y=38..44) ---
    c.chamfer_rect(4, 38, 27, 44, 2, kur[0])
    c.rect(5, 39, 26, 41, ibu[4])                 # 3/4 base step top ledge
    c.hline(5, 26, 41, cwh[5])                    # crisp front base nose
    c.rect(5, 42, 26, 43, kur[2])
    c.hline(10, 21, 42, gls[5])                   # recessed architectural cyan uplight

    # --- 2) Polished Dark-Marble Column Shaft + 6px 3/4 Capital Top (x=6..25, y=2..38) ---
    c.rect(5, 2, 26, 10, kur[0])                  # wider architectural capital crown
    # 6px deep 3/4 Marble Capital Top Plane (y=3..8)
    c.rect(6, 3, 25, 8, stn[3])
    c.hline(6, 25, 3, stn[2])
    c.rect(8, 4, 23, 7, kur[3])                   # inset dark marble slab on top
    c.hline(6, 25, 8, whi[5])                     # crisp 1px front capital lip
    c.hline(6, 25, 9, ibu[4])                     # brushed-platinum capital neck trim
    c.hline(6, 25, 10, kur[0])                    # 1px eave shadow

    # Main Vertical Dark-Marble Shaft (x=6..25, y=11..38)
    c.rect(6, 11, 25, 38, kur[0])
    c.rect(7, 11, 24, 38, kur[2])
    # Sunlit left bevel & shaded right bevel
    c.rect(7, 11, 9, 38, kur[3])
    c.vline(7, 11, 38, stn[4])
    c.rect(22, 11, 24, 38, kur[1])
    # Brushed-platinum vertical architectural inlays
    c.vline(10, 11, 38, ibu[5])
    c.vline(21, 11, 38, stl[3])

    # Subtle natural diagonal marble veining on dark stone face
    c.line(11, 13, 15, 16, kur[3])
    c.line(17, 32, 20, 35, kur[3])
    c.line(12, 34, 15, 37, stn[2])

    # --- 3) Embossed Metallic Blue & Platinum Hunter Association Crest (x=9..22, y=17..30) ---
    # Outer octagonal platinum shield backing
    c.chamfer_rect(9, 17, 22, 30, 3, kur[0])
    c.chamfer_rect(10, 18, 21, 29, 2, cwh[4])
    c.chamfer_rect(11, 19, 20, 28, 2, nav[2])
    # Glowing Sapphire-Cyan Winged Sword Emblem inside Shield
    # Horizontal wings (y=21..23)
    c.hline(11, 20, 21, whi[6])
    c.hline(12, 19, 22, gls[6])
    c.hline(13, 18, 23, blu[4])
    # Vertical radiant sword blade down center (x=15..16, y=19..28)
    c.vline(15, 19, 28, whi[6])
    c.vline(16, 19, 28, gls[5])
    c.hline(14, 17, 20, tel[5])                   # sword crossguard / star core

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-ass-rug (4x2 = 64x32, Class D, decal=true)
# Flat dark-blue lobby carpet runner decal with pale emblem trim.
# Calm low-contrast walkable floor palette (dL <= 19.0, adj <= 3.0), zero shadow!
# ---------------------------------------------------------------------------
def make_ass_rug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    til = R["tile"]
    tar = R["tarmac"]
    pav = R["pavement"]
    gls = R["glass"]

    # Flush woven dark-slate/blue carpet base (x=1..62, y=2..29)
    # Strictly locked to til[1..3] + tar[2..3] + pav[2] + gls[3] (L=34.4..51.9, dL=17.5 <= 20.0, adj <= 2.6!)
    c.rect(1, 2, 62, 29, tar[2])                  # subtle woven binding edge
    c.rect(2, 3, 61, 28, til[2])                  # deep blue-slate carpet field

    # Double calm silver-slate perimeter border frame
    c.frame(4, 5, 59, 26, til[3])
    c.frame(6, 7, 57, 24, tar[2])

    # Subtle woven runner texture ticks (2px horizontal weave clusters, low adj dL)
    for y in range(8, 24, 4):
        for x in range(8, 55, 8):
            ox = x + ((y // 4) % 2) * 4
            if ox + 1 <= 55:
                c.hline(ox, ox + 1, y, tar[3])

    # Corner geometric Greek-key / guild border accents
    for cx0 in (5, 55):
        for cy0 in (6, 23):
            c.rect(cx0, cy0, cx0 + 3, cy0 + 2, til[3])
            c.px(cx0 + 1, cy0 + 1, til[2])

    # Central Woven Hunter Association Medallion Inlay (cx=31.5, cy=15.5)
    c.ellipse(31.5, 15.5, 11.5, 7.2, til[3])
    c.ellipse(31.5, 15.5, 9.8, 5.8, til[1])
    c.ellipse_ring(31.5, 15.5, 8.8, 5.0, gls[3], steps=72)

    # Calm pale-slate Winged Compass / Crest inside center medallion
    c.hline(25, 38, 15, til[3])                   # horizontal wing bar
    c.hline(27, 36, 16, pav[2])
    c.vline(31, 11, 20, til[3])                   # vertical sword spine
    c.vline(32, 11, 20, gls[3])
    c.rect(30, 14, 33, 17, til[3])                # center shield diamond
    c.rect(31, 15, 32, 16, gls[3])

    # Side chevron runner markers on left and right wings of carpet
    for sx in (13, 49):
        c.vline(sx, 12, 19, til[3])
        c.vline(sx + 1, 13, 18, gls[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-ass-orb", 3, 3, "Class A", make_ass_orb),
    ("hg-w01-ass-dsk", 4, 2, "Class B", make_ass_dsk),
    ("hg-w01-ass-brd", 4, 3, "Class A", make_ass_brd),
    ("hg-w01-ass-gat", 3, 2, "Class B", make_ass_gat),
    ("hg-w01-ass-sof", 4, 2, "Class B", make_ass_sof),
    ("hg-w01-ass-ksk", 2, 3, "Class A", make_ass_ksk),
    ("hg-w01-ass-trp", 3, 3, "Class A", make_ass_trp),
    ("hg-w01-ass-stn", 3, 2, "Class C", make_ass_stn),
    ("hg-w01-ass-emb", 2, 3, "Class A", make_ass_emb),
    ("hg-w01-ass-rug", 4, 2, "Class D (decal)", make_ass_rug),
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
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b01 Association Lobby & Appraisal (4x QA | hunter-gate.json)",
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
