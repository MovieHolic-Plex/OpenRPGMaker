#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp03_b10.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b10
Title: 공사 현장·비계·중장비·네온 경고 표지 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + cyber accents)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        """Scanline-fill integer polygon."""
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(round(xs[j]))
                xb = int(round(xs[j + 1]))
                self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. cp-w03-con-excv (4x3 = 64x48, Class A)
# Compact yellow-and-black cyber tracked mini-excavator with armored glass cab.
# ---------------------------------------------------------------------------
def make_con_excv() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath bucket, blade, and dual crawler tracks
    c.rect(4, 42, 16, 45, asp[0])
    c.hline(5, 15, 46, asp[1])
    c.rect(17, 41, 60, 45, asp[0])
    c.hline(20, 58, 46, asp[1])

    # Far/rear crawler track peeking behind upper undercarriage (3/4 depth)
    c.rect(25, 27, 56, 31, kur[0])
    c.hline(26, 55, 28, kur[2])
    for tx in range(27, 55, 3):
        c.px(tx, 27, kur[3])

    # Front bulldozer stabilizer blade + hydraulic push-arm (x=15..25, y=35..44)
    c.line(19, 38, 25, 36, kur[0])
    c.line(19, 39, 25, 37, yel[3])
    c.line(19, 40, 25, 38, kur[0])
    c.rect(15, 35, 19, 43, kur[0])
    c.rect(16, 36, 18, 42, yel[3])
    c.vline(16, 36, 41, yel[5])
    c.vline(15, 42, 44, stl[4])  # scraper cutting edge
    c.px(15, 44, stl[6])

    # --- Turret / Engine Counterweight Body (x=25..61, y=17..34) ---
    # Exhaust pipe rising from rear engine deck
    c.rect(54, 10, 57, 18, kur[0])
    c.vline(55, 11, 17, stl[5])
    c.vline(56, 11, 17, stl[2])
    c.hline(54, 57, 10, kur[2])
    c.px(55, 9, ibu[5])

    # Rear engine hood block (3/4 top deck + front/side cowling)
    c.rect(44, 17, 60, 33, kur[0])
    c.px(60, 17, None)
    c.px(60, 33, None)
    # Engine top plane (y=18..22)
    c.rect(45, 18, 59, 22, yel[4])
    c.hline(45, 58, 18, yel[5])
    c.rect(48, 19, 53, 21, kur[1])  # top cooling grille
    c.hline(49, 52, 20, stl[3])
    # Engine front/side vertical housing (y=23..32)
    c.rect(45, 23, 59, 32, yel[3])
    c.hline(45, 59, 23, yel[4])
    c.vline(59, 20, 31, yel[1])
    # Dark radiator louver vents + cyber telemetry strip
    c.rect(47, 25, 55, 28, kur[1])
    for vy in (25, 27):
        c.hline(48, 54, vy, stl[2])
    c.hline(47, 52, 24, tea[4])
    c.px(47, 24, whi[6])
    # Diagonal yellow/black hazard bumper band along lower counterweight (y=29..32)
    c.rect(27, 29, 59, 32, kur[1])
    for hx in range(28, 58, 4):
        c.line(hx, 32, hx + 2, 29, yel[4])
        c.line(hx + 1, 32, hx + 3, 29, yel[3])
    # Rear red tail LED
    c.px(59, 25, R["red"][4])
    c.px(59, 26, org[4])

    # --- Armored Glass Cab (x=27..46, y=6..30) ---
    # Cyber strobe beacon on cab roof
    c.rect(36, 3, 40, 6, kur[0])
    c.rect(37, 4, 39, 5, org[5])
    c.px(37, 4, whi[6])

    # Cab outer ROPS cage
    c.rect(27, 6, 46, 29, kur[0])
    c.px(27, 6, None)
    c.px(46, 6, None)
    # 3/4 Cab roof top plane (y=7..11)
    c.rect(28, 7, 45, 11, yel[4])
    c.hline(28, 44, 7, yel[5])
    c.vline(28, 7, 11, yel[5])
    c.hline(28, 45, 11, yel[3])
    # Forward LED worklamps on cab brow
    c.rect(28, 9, 30, 10, whi[6])
    c.px(31, 9, gls[6])

    # Cab pillars & armored tinted glass windows (y=12..27)
    c.rect(28, 12, 45, 27, kur[1])
    # Left angled front windshield pane (x=29..34, y=13..25)
    c.rect(29, 13, 34, 25, gls[2])
    c.vline(29, 13, 24, gls[4])
    c.line(30, 14, 33, 17, gls[6])
    c.px(30, 14, whi[6])
    # Center ROPS pillar with armored grab-bar
    c.vline(35, 12, 27, kur[0])
    c.vline(36, 12, 27, yel[3])
    # Side cab door window (x=37..43, y=13..23) + interior operator seat/HUD
    c.rect(37, 13, 43, 23, gls[1])
    c.rect(38, 14, 42, 22, gls[2])
    c.rect(40, 17, 42, 22, kur[2])  # seat backrest
    c.px(38, 19, tea[5])            # glowing cyber control stick HUD
    c.px(39, 19, org[4])
    c.line(38, 14, 41, 17, gls[5])
    # Lower yellow cab door kick-panel (y=24..27)
    c.rect(37, 24, 44, 27, yel[3])
    c.hline(37, 44, 24, yel[4])
    c.rect(41, 25, 43, 26, kur[1])  # door latch
    c.vline(45, 12, 27, yel[2])

    # Turret slewing ring collar
    c.rect(31, 33, 52, 34, kur[0])
    c.hline(33, 50, 33, stl[3])

    # --- Foreground Heavy Rubber/Steel Crawler Track (x=23..59, y=34..44) ---
    c.rect(24, 34, 58, 44, kur[0])
    for cx, cy in ((24, 34), (24, 44), (58, 34), (58, 44)):
        c.px(cx, cy, None)
    # Track belt top & bottom treads
    c.rect(25, 35, 57, 43, kur[2])
    c.hline(26, 56, 35, stl[3])
    for tx in range(26, 57, 3):
        c.px(tx, 34, kur[1])
        c.px(tx, 44, kur[1])
        c.px(tx + 1, 35, stl[4])
    # Inner track frame beam + road wheels + sprockets
    c.rect(27, 37, 55, 41, kur[0])
    c.hline(31, 51, 38, yel[2])
    c.hline(31, 51, 39, kur[2])
    # Front idler wheel (left) & rear drive sprocket (right)
    for wx in (28, 54):
        c.rect(wx - 2, 37, wx + 2, 41, stl[3])
        c.rect(wx - 1, 38, wx + 1, 40, stl[5])
        c.px(wx, 39, kur[0])
    # 4 lower track rollers
    for rx in (34, 39, 44, 49):
        c.rect(rx - 1, 40, rx + 1, 42, stl[2])
        c.px(rx, 41, stl[4])

    # --- Articulated Hydraulic Boom, Dipper Stick & Bucket (x=2..28, y=7..44) ---
    # 1) Main boom rising from cab base (27,26) up-left to knuckle (14,10)
    c.poly([(27, 23), (27, 28), (15, 14), (14, 9), (18, 9)], kur[0])
    c.poly([(26, 24), (26, 27), (16, 13), (15, 10), (18, 10)], yel[3])
    c.line(16, 10, 26, 23, yel[5])
    c.line(15, 10, 26, 24, yel[4])
    # Main lift hydraulic cylinder under boom
    c.line(25, 30, 20, 22, kur[1])
    c.line(24, 30, 19, 22, yel[2])
    c.line(19, 21, 16, 15, stl[6])
    # Top stick hydraulic cylinder riding above boom (x=15..25, y=7..14)
    c.line(25, 14, 19, 9, kur[0])
    c.line(25, 13, 19, 8, yel[4])
    c.line(18, 8, 13, 8, stl[6])
    c.line(18, 9, 13, 9, stl[3])

    # 2) Dipper stick descending from knuckle (14,10) down-left to bucket wrist (7,33)
    c.poly([(16, 9), (12, 9), (5, 32), (9, 34)], kur[0])
    c.poly([(15, 10), (13, 10), (6, 32), (8, 33)], yel[3])
    c.line(13, 10, 6, 31, yel[5])
    # Bucket curl cylinder along outer left face of dipper stick
    c.line(11, 12, 8, 21, kur[1])
    c.line(10, 12, 7, 21, stl[3])
    c.line(7, 22, 5, 29, stl[6])
    # Pivot pins (silver bolts with dark rings)
    for px_x, px_y in ((15, 11), (26, 25), (7, 32)):
        c.rect(px_x - 1, px_y - 1, px_x + 1, px_y + 1, kur[0])
        c.px(px_x, px_y, stl[5])

    # 3) Heavy toothed excavator digging bucket (x=2..14, y=33..44)
    c.poly([(5, 33), (12, 34), (14, 40), (11, 44), (3, 43), (3, 37)], kur[0])
    c.poly([(6, 34), (11, 35), (13, 40), (10, 43), (4, 42), (4, 37)], stl[2])
    c.line(5, 34, 11, 35, stl[4])
    c.vline(4, 37, 41, stl[5])
    # Dark inner scoop hollow
    c.rect(7, 37, 12, 41, kur[1])
    c.hline(8, 11, 42, kur[2])
    # Hardened digging teeth pointing right-down into ground
    for ty in (38, 40, 42, 44):
        c.hline(12, 14, ty, stl[5])
        c.px(15, ty, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-con-scaf (3x3 = 48x48, Class A)
# Modular galvanized steel construction scaffolding with plank deck and work light.
# ---------------------------------------------------------------------------
def make_con_scaf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    ced = R["cedar"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    pnk = R["pink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow pads + base jack plates across 3 pairs of legs
    for rx, fx in ((9, 5), (25, 21), (41, 37)):
        c.rect(rx - 2, 40, rx + 2, 42, asp[0])
        c.rect(fx - 2, 44, fx + 3, 46, asp[0])

    # --- 1) Rear Frame Plane (y_base=41, rear posts at x=9, 25, 41) ---
    for rx in (9, 25, 41):
        c.rect(rx - 1, 39, rx + 1, 41, kur[0])
        c.hline(rx - 1, rx + 1, 40, yel[3])
        c.vline(rx - 1, 4, 39, kur[1])
        c.vline(rx, 4, 39, stl[3])

    # Rear horizontal ledgers
    for ry in (4, 8, 14, 27, 37):
        c.hline(9, 41, ry, stl[2])
        c.hline(9, 41, ry + 1, kur[1])

    # Rear diagonal X-braces (darker steel for crisp 3/4 depth separation)
    c.line(10, 15, 24, 26, stl[2])
    c.line(24, 15, 10, 26, stl[2])
    c.line(26, 28, 40, 37, stl[2])
    c.line(40, 28, 26, 37, stl[2])

    # Side 3/4 depth transoms connecting rear posts (x=9,25,41) to front posts (x=5,21,37)
    for rx, fx in ((9, 5), (25, 21), (41, 37)):
        for ry in (4, 14, 27, 37):
            c.line(rx, ry, fx, ry + 4, kur[0])
            c.line(rx, ry + 1, fx, ry + 5, stl[4])

    # --- 2) Lower/Mid Plank Deck (y=27..32) ---
    c.poly([(9, 27), (41, 27), (37, 31), (5, 31)], kur[0])
    c.poly([(9, 28), (40, 28), (37, 31), (6, 31)], ced[3])
    c.hline(9, 39, 28, ced[5])
    c.hline(7, 38, 30, flw[2])
    # Front plank edge thickness
    c.hline(5, 37, 31, ced[4])
    c.hline(5, 37, 32, kur[0])

    # Vertical steel access ladder in right bay (x=29..34, y=16..44)
    c.vline(29, 16, 43, kur[0])
    c.vline(30, 16, 43, stl[5])
    c.vline(34, 16, 43, kur[0])
    c.vline(33, 16, 43, stl[4])
    for ly in range(19, 43, 3):
        c.hline(30, 33, ly, stl[5])
        c.hline(30, 33, ly + 1, kur[1])

    # --- 3) Upper Main Plank Working Deck (y=13..20, 3/4 visible top surface!) ---
    c.poly([(9, 13), (41, 13), (37, 18), (5, 18)], kur[0])
    c.poly([(9, 14), (40, 14), (37, 17), (6, 17)], ced[4])
    c.hline(9, 40, 14, ced[6])  # top-left bright wood plank highlight
    c.hline(8, 39, 15, flw[3])  # plank seam
    c.hline(7, 38, 16, ced[5])
    c.hline(6, 37, 17, ced[3])
    # Access hatch cutout in upper deck above ladder (x=29..35, y=15..17)
    c.rect(29, 15, 34, 17, kur[1])
    c.hline(30, 33, 16, stl[4])
    # Yellow safety toe-board along front edge of upper deck (y=18..20)
    c.rect(5, 18, 37, 20, kur[0])
    c.hline(6, 36, 19, yel[4])
    for hx in range(8, 36, 5):
        c.px(hx, 19, kur[1])
        c.px(hx + 1, 19, kur[1])

    # --- 4) Front Galvanized Steel Standards, Guardrails & X-Braces ---
    # Front diagonal X-braces across lower & upper bays (crisp galvanized highlight)
    c.line(6, 21, 20, 31, kur[1])
    c.line(6, 20, 20, 30, stl[5])
    c.line(20, 21, 6, 31, kur[1])
    c.line(20, 20, 6, 30, stl[5])

    c.line(6, 33, 20, 42, kur[1])
    c.line(6, 32, 20, 41, stl[4])
    c.line(20, 33, 6, 42, kur[1])
    c.line(20, 32, 6, 41, stl[4])

    # Front horizontal steel ledgers
    for fy in (32, 41):
        c.hline(5, 37, fy, stl[5])
        c.hline(5, 37, fy + 1, kur[0])

    # Top safety guardrail (yellow high-vis top rail at y=8..9, steel mid-rail at y=13)
    c.hline(5, 37, 8, kur[0])
    c.hline(5, 37, 9, yel[5])
    c.hline(5, 37, 10, kur[0])
    c.hline(5, 37, 13, stl[5])
    c.hline(5, 37, 14, kur[0])

    # Front vertical posts (x=5, 21, 37) + yellow leveling base jacks
    for fx in (5, 21, 37):
        c.rect(fx - 2, 43, fx + 2, 45, kur[0])
        c.hline(fx - 1, fx + 1, 44, yel[4])
        c.vline(fx - 1, 8, 43, kur[0])
        c.vline(fx, 8, 43, stl[6] if fx == 5 else stl[5])
        c.vline(fx + 1, 8, 43, stl[3])
        # Coupler clamp knuckles
        for ky in (9, 19, 32, 41):
            c.rect(fx - 1, ky - 1, fx + 1, ky + 1, ibu[3])
            c.px(fx, ky, stl[6])

    # --- 5) Cyber Neon Warning Beacons, Floodlight & Power Cable ---
    # High-output dual LED work floodlight mounted on top-left corner post (x=2..10, y=2..7)
    c.rect(2, 2, 10, 7, kur[0])
    c.hline(3, 9, 2, stl[5])
    c.rect(3, 3, 5, 6, gls[6])
    c.px(4, 4, whi[6])
    c.rect(7, 3, 9, 6, gls[5])
    c.px(8, 4, whi[6])

    # Glowing neon magenta/amber warning strobes clamped to front posts + guardrail sign
    for bx in (5, 37):
        c.rect(bx - 2, 17, bx + 1, 20, kur[0])
        c.rect(bx - 1, 18, bx, 19, pnk[5] if bx == 5 else org[5])
        c.px(bx - 1, 18, whi[6])

    # Caution placard hanging on front guardrail center (x=11..17, y=9..14)
    c.rect(11, 9, 17, 14, kur[0])
    c.rect(12, 10, 16, 13, yel[4])
    c.px(14, 11, kur[0])
    c.px(14, 12, org[4])

    # Orange heavy power cable snaking down left standard
    for cy in range(7, 42, 4):
        c.px(3, cy, org[4])
        c.px(4, cy + 1, org[3])
        c.px(4, cy + 2, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-con-barr (3x2 = 48x32, Class A)
# Orange-and-white striped plastic highway barrier topped with glowing arrow sign.
# ---------------------------------------------------------------------------
def make_con_barr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow + warm LED bounce
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(6, 41, 31, asp[1])
    c.hline(14, 33, 30, org[0])

    # --- 1) Upper LED Arrow Matrix Sign Cabinet (x=9..38, y=2..14) ---
    # Twin amber corner strobe pods on left and right ears
    for sx in (5, 39):
        c.rect(sx, 4, sx + 3, 8, kur[0])
        c.rect(sx + 1, 5, sx + 2, 7, org[5])
        c.px(sx + 1, 5, whi[6])

    # Sign cabinet outer frame + 3/4 top sun-hood plane
    c.rect(9, 1, 38, 14, kur[0])
    c.px(9, 1, None)
    c.px(38, 1, None)
    # 3/4 top hood plane (y=2..3)
    c.rect(10, 2, 37, 3, kur[3])
    c.hline(10, 35, 2, stl[5])
    # Dark LED matrix display screen (x=11..36, y=4..12)
    c.rect(11, 4, 36, 12, nav[0])
    # Unlit matrix pixel grid texture
    for my in range(5, 12, 2):
        for mx in range(12, 36, 2):
            c.px(mx, my, kur[1])

    # Three glowing amber-gold LED chevrons ">>>" pointing right
    for cx_off in (13, 21, 29):
        for step in range(4):
            # Upper arm of chevron
            c.px(cx_off + step, 5 + step, yel[5])
            c.px(cx_off + step + 1, 5 + step, org[4])
            # Lower arm of chevron
            c.px(cx_off + step, 11 - step, yel[5])
            c.px(cx_off + step + 1, 11 - step, org[4])
        # Hot white-gold center tip
        c.px(cx_off + 3, 8, whi[6])
        c.px(cx_off + 4, 8, yel[5])

    # Steel mounting legs bolting sign to barrier crest
    for lx in (14, 32):
        c.rect(lx, 14, lx + 2, 16, kur[0])
        c.vline(lx + 1, 14, 15, stl[4])

    # --- 2) Molded Jersey-Style Striped Plastic Highway Barrier (x=3..44, y=15..29) ---
    c.rect(3, 16, 44, 29, kur[0])
    c.rect(5, 15, 42, 16, kur[0])
    c.px(3, 16, None)
    c.px(44, 16, None)

    # 3/4 Top crest plane of barrier (x=6..41, y=16..18)
    for x in range(6, 42):
        stripe = ((x - 4) // 5) % 2
        top_col = org[5] if stripe == 0 else whi[6]
        mid_col = org[4] if stripe == 0 else whi[5]
        c.px(x, 16, top_col)
        c.px(x, 17, top_col)
        c.px(x, 18, mid_col)

    # Water-ballast fill caps on top plane
    for cap_x in (10, 37):
        c.rect(cap_x - 1, 16, cap_x + 1, 17, kur[1])
        c.px(cap_x, 16, stl[4])

    # Front vertical + flared base wall with crisp diagonal orange/white hazard stripes (y=19..28)
    for y in range(19, 29):
        flare = 1 if y >= 25 else 0
        x_start = 5 - flare
        x_end = 42 + flare
        for x in range(x_start, x_end + 1):
            stripe = ((x + (y - 18)) // 5) % 2
            if y == 19:
                col = org[4] if stripe == 0 else whi[5]
            elif y <= 24:
                col = org[3] if stripe == 0 else whi[4]
            elif y == 25:
                # Flared foot bevel catches top-left sky bounce!
                col = org[4] if stripe == 0 else whi[5]
            else:
                col = org[2] if stripe == 0 else whi[2]
            c.px(x, y, col)

    # Molded rubber end-interlock bumpers on left and right ends
    c.rect(4, 18, 5, 28, kur[2])
    c.vline(4, 18, 27, stl[3])
    c.rect(42, 18, 43, 28, kur[1])
    # Cyber cyan optical reflector strip along upper groove (y=19)
    for rx in (12, 23, 34):
        c.hline(rx, rx + 2, 19, gls[6])

    # Forklift drainage cutouts at bottom of barrier (y=27..29)
    for dx in (13, 30):
        c.rect(dx, 27, dx + 4, 29, kur[0])
        c.hline(dx + 1, dx + 3, 28, asp[1])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-con-cone (2x1 = 32x16, Class A)
# Cluster of three bright orange safety cones with luminous reflective collars.
# ---------------------------------------------------------------------------
def make_con_cone() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    gls = R["glass"]
    asp = R["asphalt"]

    def draw_cone(cx: int, base_y: int) -> None:
        # Ground contact shadow
        c.rect(cx - 5, base_y, cx + 5, base_y + 1, asp[0])
        # Weighted dark rubber square/octagonal base (3/4 view: 3px tall)
        c.rect(cx - 5, base_y - 2, cx + 5, base_y, kur[0])
        c.px(cx - 5, base_y - 2, None)
        c.px(cx + 5, base_y - 2, None)
        c.hline(cx - 4, cx + 4, base_y - 2, kur[3])
        c.hline(cx - 4, cx, base_y - 2, stl[3])  # top-left rubber base sheen
        c.hline(cx - 4, cx + 4, base_y - 1, kur[1])

        # Tapered cone body (height 10px above base: dy = 0..9 from tip down)
        tip_y = base_y - 11
        for dy in range(10):
            y = tip_y + dy
            half_w = 1 + (dy * 3) // 9  # 1px at tip -> 4px at base
            # Dark non-black outline
            c.px(cx - half_w - 1, y, org[0] if dy > 2 else kur[0])
            c.px(cx + half_w + 1, y, kur[0])

            # Luminous cyber-reflective collars at dy in (3, 4) and dy in (7, 8)
            is_upper_ring = dy in (3, 4)
            is_lower_ring = dy in (7,)
            for x in range(cx - half_w, cx + half_w + 1):
                rel = x - cx
                if is_upper_ring:
                    if rel <= 0:
                        col = whi[6]
                    elif rel == 1:
                        col = gls[6]
                    else:
                        col = gls[4]
                elif is_lower_ring:
                    col = whi[6] if rel <= 0 else (yel[5] if rel == 1 else whi[3])
                else:
                    if rel < 0:
                        col = org[5]
                    elif rel == 0:
                        col = org[4]
                    elif rel == 1:
                        col = org[3]
                    else:
                        col = org[2]
                c.px(x, y, col)

        # Top cap outline & hollow tip highlight
        c.hline(cx - 1, cx + 1, tip_y - 1, kur[0])
        c.px(cx, tip_y, org[5])

    # Back-center cone first, then overlapping front-left and front-right cones
    draw_cone(16, 12)
    draw_cone(8, 14)
    draw_cone(24, 14)

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-con-beam (4x2 = 64x32, Class A)
# Stacked heavy steel I-beams and strapped rebar bundles resting on timber blocks.
# ---------------------------------------------------------------------------
def make_con_beam() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow across full stack footprint
    c.rect(3, 27, 60, 29, asp[0])
    c.hline(6, 58, 30, asp[1])

    # Three heavy timber dunnage skids resting on ground under steel stack
    for sx in (11, 30, 49):
        c.rect(sx, 24, sx + 5, 28, kur[0])
        c.rect(sx + 1, 25, sx + 4, 27, ced[3])
        c.hline(sx + 1, sx + 4, 25, ced[5])
        c.px(sx + 1, 26, wod[3])

    def draw_ibeam(x0: int, x1: int, y_top: int) -> None:
        """Draw a 3/4 horizontal structural steel H/I-beam with left cross-section."""
        # Outer silhouette (height 11px: 4px top flange plane, 4px recessed web, 3px lower flange)
        c.rect(x0, y_top, x1, y_top + 10, kur[0])
        # Top 3/4 flat flange plane (y_top+1 .. y_top+3)
        c.rect(x0 + 5, y_top + 1, x1 - 1, y_top + 3, kaw[4])
        c.hline(x0 + 5, x1 - 2, y_top + 1, stl[6])  # bright top-left bevel
        c.hline(x0 + 5, x1 - 1, y_top + 3, kaw[5])
        # Rivet dots along top flange
        for rx in range(x0 + 8, x1 - 2, 5):
            c.px(rx, y_top + 2, kur[2])
            c.px(rx + 1, y_top + 2, stl[5])

        # Recessed vertical web shadow (y_top+4 .. y_top+7)
        c.rect(x0 + 5, y_top + 4, x1 - 1, y_top + 7, kur[1])
        c.hline(x0 + 5, x1 - 1, y_top + 5, kaw[2])
        c.hline(x0 + 5, x1 - 1, y_top + 6, kaw[3])

        # Lower front flange lip (y_top+8 .. y_top+9)
        c.hline(x0 + 5, x1 - 1, y_top + 8, stl[5])
        c.hline(x0 + 5, x1 - 1, y_top + 9, kaw[2])

        # Left cut end-face showing crisp "I" / "H" cross-section (x0..x0+4)
        c.rect(x0, y_top, x0 + 5, y_top + 10, kur[0])
        # Top bar of I
        c.hline(x0 + 1, x0 + 4, y_top + 1, stl[5])
        c.hline(x0 + 1, x0 + 4, y_top + 2, stl[4])
        # Hollow left/right pockets beside central vertical web
        c.rect(x0 + 1, y_top + 3, x0 + 1, y_top + 7, kur[0])
        c.vline(x0 + 2, y_top + 3, y_top + 7, stl[5])  # central vertical web
        c.vline(x0 + 3, y_top + 3, y_top + 7, stl[3])
        c.rect(x0 + 4, y_top + 3, x0 + 4, y_top + 7, kur[1])
        # Bottom bar of I
        c.hline(x0 + 1, x0 + 4, y_top + 8, stl[5])
        c.hline(x0 + 1, x0 + 4, y_top + 9, stl[3])

    # Back-bottom I-beam, front-bottom I-beam, and top stacked I-beam
    draw_ibeam(5, 57, 11)
    draw_ibeam(3, 55, 14)
    draw_ibeam(7, 58, 4)

    # Yellow industrial stencil tag & barcode on top beam web
    c.rect(28, 9, 34, 10, yel[4])
    c.px(30, 9, kur[0])
    c.px(32, 10, org[4])
    c.hline(41, 45, 9, gls[5])

    # --- Foreground Strapped Ribbed Rebar Bundle (x=10..60, y=20..27) ---
    c.rect(10, 20, 60, 27, kur[0])
    # Horizontal ribbed reinforcing steel bars (rust-brown + gunmetal texture)
    bar_rows = [
        (21, cha[5], stl[4]),
        (22, cha[3], kur[2]),
        (23, stl[4], cha[4]),
        (24, cha[2], kur[1]),
        (25, cha[4], stl[3]),
        (26, cha[2], kur[1]),
    ]
    for ry, c_main, c_rib in bar_rows:
        for rx in range(15, 59):
            c.px(rx, ry, c_main if (rx + ry) % 2 == 0 else c_rib)

    # Left cut end of rebar bundle: cluster of bright cut steel rod tips!
    c.rect(10, 20, 15, 27, kur[0])
    for cx_p, cy_p, col_p in (
        (11, 21, stl[6]), (13, 21, cha[5]),
        (12, 23, stl[5]), (14, 23, stl[6]),
        (11, 25, cha[5]), (13, 25, stl[5]),
        (12, 26, cha[4]), (14, 26, stl[4]),
    ):
        c.px(cx_p, cy_p, col_p)

    # Heavy orange/yellow tension ratchet straps binding beams and rebar
    for bx in (19, 44):
        c.vline(bx, 5, 14, org[5])
        c.vline(bx + 1, 5, 14, org[3])
        c.rect(bx, 8, bx + 1, 10, stl[5])  # ratchet buckle on upper beam
        c.vline(bx + 2, 20, 27, yel[5])
        c.vline(bx + 3, 20, 27, org[4])
        c.px(bx + 2, 23, stl[6])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-con-mix (3x2 = 48x32, Class A)
# Orange wheeled drum cement mixer beside stacked grey polymer mortar sacks.
# ---------------------------------------------------------------------------
def make_con_mix() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    ced = R["cedar"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath mixer wheels & pallet of mortar sacks
    c.rect(3, 27, 45, 30, asp[0])
    c.hline(5, 43, 31, asp[1])

    # --- 1) Right Side: Wooden Pallet + Stacked Grey Polymer Mortar Sacks (x=28..45, y=13..29) ---
    # Wooden pallet base (y=25..28)
    c.rect(28, 25, 45, 28, kur[0])
    c.hline(29, 44, 26, ced[5])
    c.hline(29, 44, 27, ced[3])
    for px_slot in (31, 36, 41):
        c.rect(px_slot, 27, px_slot + 1, 28, kur[0])

    def draw_sack(x0: int, y0: int, w: int, stripe_col: tuple[int, int, int, int]) -> None:
        x1 = x0 + w - 1
        y1 = y0 + 4
        c.rect(x0, y0, x1, y1, kur[0])
        c.px(x0, y0, None)
        c.px(x1, y0, None)
        # Plump 3/4 top surface of mortar bag
        c.hline(x0 + 1, x1 - 1, y0 + 1, con[5])
        c.hline(x0 + 2, x0 + w // 2, y0 + 1, whi[5])
        c.hline(x0 + 1, x1 - 1, y0 + 2, con[4])
        # Printed industrial color band across bag middle
        c.hline(x0 + 3, x1 - 3, y0 + 2, stripe_col)
        # Front seam & shaded underside
        c.hline(x0 + 1, x1 - 1, y0 + 3, con[3])

    # Bottom tier (2 sacks side by side or wide stack), middle tier, top angled sack
    draw_sack(29, 21, 16, org[4])
    draw_sack(29, 17, 15, tea[4])
    draw_sack(30, 13, 14, org[4])

    # --- 2) Left Side: Portable Electric Concrete Drum Mixer (x=2..28, y=2..29) ---
    # Steel tubular frame chassis & stabilizer leg
    c.hline(6, 25, 23, kur[0])
    c.hline(6, 25, 24, stl[4])
    c.hline(6, 25, 25, kur[0])
    # Front stabilizer stand leg on right of frame (x=23..25, y=22..29)
    c.rect(23, 22, 25, 29, kur[0])
    c.vline(24, 22, 28, stl[4])
    c.hline(22, 26, 29, kur[1])
    # Diagonal yoke cradle supporting drum
    c.line(8, 23, 13, 13, kur[0])
    c.line(9, 23, 14, 13, stl[4])
    c.line(23, 23, 20, 16, kur[0])
    c.line(22, 23, 19, 16, stl[3])

    # Cyber electric drive motor box on left (x=2..10, y=12..22)
    c.rect(2, 12, 10, 22, kur[0])
    c.px(2, 12, None)
    # 3/4 motor top cover
    c.rect(3, 13, 9, 15, stl[5])
    c.hline(3, 8, 13, whi[5])
    # Motor front face with cooling louvers + cyan battery charge bar
    c.rect(3, 16, 9, 21, kur[2])
    for ly in (17, 19):
        c.hline(4, 7, ly, stl[3])
    c.vline(8, 17, 20, gls[6])  # glowing cyan battery meter
    c.px(8, 17, whi[6])

    # Yellow manual tilt handwheel (x=8..13, y=14..19)
    c.ellipse(10.5, 16.5, 2.6, 2.6, kur[0])
    c.ellipse(10.5, 16.5, 1.8, 1.8, yel[4])
    c.px(10, 16, kur[1])
    c.px(9, 15, yel[5])

    # Tilted bright-orange mixing drum barrel (x=10..27, y=3..20)
    c.ellipse(18.5, 11.5, 8.2, 8.2, kur[0])
    c.ellipse(18.5, 11.5, 7.2, 7.2, org[3])
    # Top-left bright orange + golden highlight curve on drum
    c.ellipse(16.5, 9.2, 4.8, 4.5, org[4])
    c.ellipse(15.5, 8.0, 2.8, 2.4, org[5])
    c.px(14, 7, yel[5])
    c.px(15, 7, whi[6])
    # Lower-right shaded belly of drum
    for y in range(14, 19):
        for x in range(16, 25):
            if tuple(c.buf[y, x]) == org[3]:
                c.px(x, y, org[2])

    # Dark cast-iron ring-gear waist band running diagonally across drum
    for step in range(11):
        gx = 12 + step
        gy = 15 - (step * 7) // 10
        c.px(gx, gy, kur[0])
        c.px(gx, gy + 1, stl[2] if step % 2 == 0 else kur[1])

    # Open tilted drum mouth on upper-right (x=20..27, y=4..12) showing wet grey cement!
    c.ellipse(23.5, 8.0, 3.6, 4.2, kur[0])
    c.ellipse(23.5, 8.0, 2.6, 3.2, kur[1])
    # Wet grey mortar slurry churning inside lower mouth
    c.ellipse(23.8, 9.2, 2.1, 1.8, con[3])
    c.px(23, 9, con[5])
    c.px(24, 8, con[4])
    # Orange rolled lip highlight around drum mouth
    c.line(21, 5, 24, 4, org[5])
    c.line(25, 11, 26, 9, org[4])

    # Twin heavy rubber transport wheels in foreground (x=5..11 and x=15..21, y=22..29)
    for wx in (8, 18):
        c.ellipse(wx, 25.5, 3.4, 3.4, kur[0])
        c.ellipse(wx, 25.5, 2.4, 2.4, kur[2])
        c.rect(wx - 1, 25, wx + 1, 26, stl[4])
        c.px(wx, 25, whi[5])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-con-box (3x2 = 48x32, Class A)
# Heavy padlocked yellow jobsite gang-box topped with hardhats and rolled plans.
# ---------------------------------------------------------------------------
def make_con_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    red = R["red"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # Heavy welded forklift skid feet at left and right ends (y=26..29)
    for fx in (5, 37):
        c.rect(fx, 26, fx + 5, 29, kur[0])
        c.hline(fx + 1, fx + 4, 27, kur[2])
        c.hline(fx + 1, fx + 4, 28, stl[3])

    # --- 1) Heavy Yellow Steel Jobsite Gang-Box Body (x=4..43, y=6..27) ---
    c.rect(4, 6, 43, 27, kur[0])
    c.px(4, 6, None)
    c.px(43, 6, None)

    # 3/4 Sloped/Flat Hinged Steel Lid Top Plane (x=5..42, y=7..14)
    c.rect(5, 7, 42, 14, yel[4])
    c.hline(5, 41, 7, yel[5])   # bright top-left lid edge highlight
    c.vline(5, 7, 14, yel[5])
    # Stamped reinforcing lid ribs
    for rx in (9, 17, 25, 33):
        c.rect(rx, 9, rx + 4, 12, yel[3])
        c.hline(rx, rx + 4, 9, yel[5])
    # Overhanging lid front lip at y=14..15
    c.hline(4, 43, 14, yel[5])
    c.hline(4, 43, 15, kur[0])

    # Front vertical chest wall (x=5..42, y=16..26)
    c.rect(5, 16, 42, 26, yel[3])
    c.hline(5, 42, 16, yel[2])  # lid overhang cast shadow
    c.vline(5, 17, 25, yel[4])
    c.vline(42, 16, 26, yel[1])
    c.hline(5, 42, 26, yel[1])

    # Recessed anti-bolt-cutter padlock pockets + silver shackles (x=11..15, x=32..36)
    for px_lock in (11, 32):
        c.rect(px_lock, 17, px_lock + 4, 21, kur[0])
        c.rect(px_lock + 1, 18, px_lock + 3, 20, kur[2])
        c.px(px_lock + 2, 18, stl[5])
        c.rect(px_lock + 2, 19, px_lock + 2, 20, stl[6])

    # Center cyber biometric latch + stenciled black/orange jobsite logo (x=19..28, y=18..24)
    c.rect(20, 17, 27, 20, kur[1])
    c.px(22, 18, tea[5])
    c.px(23, 18, whi[6])
    c.px(25, 18, org[4])
    # Hazard stripe stencil bar below keypad
    c.rect(18, 22, 29, 24, kur[1])
    for hx in range(19, 29, 3):
        c.px(hx, 23, org[4])
        c.px(hx + 1, 23, yel[4])

    # Folding steel side carry handles peeking on left & right walls
    c.rect(3, 18, 4, 22, kur[0])
    c.vline(3, 19, 21, stl[4])
    c.rect(43, 18, 44, 22, kur[0])
    c.vline(44, 19, 21, stl[3])

    # --- 2) Props Resting on Top of Lid: Hardhats & Rolled Blueprints ---
    # Partially unrolled blue architectural blueprint sheet on right (x=24..39, y=8..13)
    c.rect(24, 8, 38, 13, kur[0])
    c.rect(25, 9, 37, 12, blu[3])
    c.frame(26, 9, 36, 12, gls[5])
    c.hline(28, 34, 10, whi[6])
    c.vline(31, 9, 12, whi[6])

    # Two rolled cyan/white blueprint tubes lying horizontally on top-right (x=26..41, y=4..10)
    for ry, col_top, col_mid in ((4, whi[6], gls[5]), (7, cwh[5], gls[4])):
        c.rect(26, ry, 41, ry + 3, kur[0])
        c.hline(27, 39, ry + 1, col_top)
        c.hline(27, 39, ry + 2, col_mid)
        # Red rubber band around rolled plans
        c.vline(33, ry + 1, ry + 2, red[4])
        # Dark hollow rolled paper spiral at right end
        c.rect(39, ry + 1, 40, ry + 2, blu[1])
        c.px(40, ry + 1, gls[5])

    # White engineer's hardhat (back-middle, x=15..22, y=4..10)
    c.ellipse(18.5, 7.0, 3.6, 3.0, kur[0])
    c.ellipse(18.5, 6.8, 2.7, 2.1, cwh[4])
    c.hline(17, 19, 5, whi[6])
    c.hline(16, 21, 8, gls[4])  # cyber blue stripe
    c.hline(15, 20, 9, cwh[5])  # front visor brim

    # Bright orange foreman's hardhat (front-left, x=7..16, y=3..11)
    c.ellipse(11.5, 7.2, 4.4, 3.4, kur[0])
    c.ellipse(11.5, 6.8, 3.4, 2.5, org[4])
    c.hline(10, 12, 5, org[5])
    c.px(10, 5, whi[6])         # crisp dome specular dot
    c.hline(9, 14, 6, org[5])
    # Headlamp module + front brim
    c.rect(10, 7, 12, 8, kur[1])
    c.px(11, 7, gls[6])
    c.hline(7, 14, 9, org[5])
    c.hline(8, 13, 10, kur[0])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-con-sign (2x2 = 32x32, Class A)
# A-frame industrial caution board projecting an amber glowing detour icon.
# ---------------------------------------------------------------------------
def make_con_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + warm amber holo floor bounce
    c.rect(4, 28, 27, 30, asp[0])
    c.hline(6, 25, 31, asp[1])
    c.hline(9, 20, 29, org[0])

    # --- 1) Industrial 3/4 A-Frame Sandwich Board Base (x=5..26, y=14..29) ---
    # Rear A-frame support legs & spreader bar peeking behind on right (x=21..26, y=16..28)
    c.line(21, 16, 25, 27, kur[0])
    c.line(22, 16, 26, 27, stl[3])
    c.line(23, 17, 26, 26, kur[0])
    c.hline(20, 24, 23, kur[1])  # folding spreader hinge bar
    c.hline(20, 24, 22, stl[4])
    c.rect(24, 26, 26, 28, kur[0])
    c.px(25, 27, kur[2])

    # Side battery/holo-driver module bolted to right edge of frame
    c.rect(22, 18, 24, 22, kur[0])
    c.px(23, 19, tea[5])
    c.px(23, 20, org[4])

    # Front tilted steel caution board (x=5..22, y=14..29)
    c.rect(5, 14, 22, 27, kur[0])
    # Weighted front feet (y=27..29)
    for lx in (6, 19):
        c.rect(lx, 27, lx + 2, 29, kur[0])
        c.px(lx + 1, 28, stl[3])

    # Top holo-projector emitter bar (3/4 top bevel at y=14..16)
    c.hline(6, 21, 14, stl[5])
    c.hline(6, 21, 15, kur[2])
    # Glowing emitter lens array shooting hologram upward
    for ex in (9, 13, 17):
        c.px(ex, 14, whi[6])
        c.px(ex + 1, 14, yel[5])
        c.px(ex, 15, gls[5])

    # Front caution panel interior (x=7..20, y=17..25)
    c.rect(7, 17, 20, 21, kur[1])
    # Mini backlit status display strip ("DETOUR" pixel ticks)
    c.hline(8, 12, 18, org[4])
    c.hline(14, 19, 18, yel[5])
    c.hline(8, 19, 20, stl[3])

    # Bold diagonal yellow-and-black hazard stripes along lower board (y=22..25)
    for y in range(22, 26):
        for x in range(7, 21):
            stripe = ((x + y) // 3) % 2
            c.px(x, y, yel[4] if stripe == 0 else kur[0])
    c.hline(7, 20, 22, yel[5])  # top edge highlight on stripe band
    c.vline(6, 15, 26, stl[4])  # left steel frame highlight

    # --- 2) Floating Amber Hologram 'Detour / Roadwork' Projection (x=5..24, y=1..13) ---
    # Strictly opaque (alpha 255) dark-amber holographic aura field with scanline notches
    c.poly([(14, 1), (24, 7), (24, 9), (15, 13), (12, 13), (5, 9), (5, 7), (13, 1)], org[0])
    # Holographic horizontal scanline indentations on outer edges for authentic sci-fi projection feel
    for sy in (4, 8, 11):
        c.px(5, sy, None)
        c.px(24, sy, None)

    # Inner glowing amber diamond warning frame
    c.line(13, 2, 7, 7, org[4])
    c.line(14, 2, 22, 7, org[4])
    c.line(7, 8, 13, 12, org[3])
    c.line(22, 8, 14, 12, org[3])
    c.poly([(13, 3), (20, 7), (20, 8), (14, 11), (13, 11), (8, 8), (8, 7)], org[1])

    # Scanline shimmer bars inside holo field
    for hy in (5, 7, 9):
        c.hline(9, 19, hy, org[2])

    # Crisp bright yellow-white Hologram Detour Arrow curving up & turning right!
    # Vertical stem rising from bottom-left (x=11..12, y=7..11)
    c.rect(11, 7, 12, 10, yel[5])
    # Horizontal turn going right (x=12..18, y=6..7)
    c.rect(12, 6, 17, 7, yel[5])
    c.hline(12, 17, 6, whi[6])
    c.vline(11, 7, 10, whi[6])
    # Right-pointing arrowhead (x=16..19, y=4..9)
    c.vline(16, 4, 9, yel[5])
    c.vline(17, 5, 8, whi[6])
    c.vline(18, 6, 7, whi[6])
    c.px(19, 6, yel[5])
    c.px(19, 7, org[5])

    # Vertical amber holo-beam rays linking emitter lenses (y=13) to hologram bottom
    for bx in (9, 13, 14, 17):
        c.px(bx, 13, yel[4] if bx in (13, 14) else org[3])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-con-pipe (3x2 = 48x32, Class A)
# Pyramidal stack of thick corrugated orange underground conduit pipes.
# ---------------------------------------------------------------------------
def make_con_pipe() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    ced = R["cedar"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    pnk = R["pink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + wooden chock wedges preventing rolling
    c.rect(3, 27, 45, 30, asp[0])
    c.hline(6, 43, 31, asp[1])

    def draw_conduit_pipe(x_mouth: int, cy: int, length: int, has_fibers: bool = False) -> None:
        """Draw one thick corrugated orange HDPE conduit pipe in 3/4 view (radius ~4px)."""
        x_end = x_mouth + length
        # Cylindrical corrugated body extending right (y = cy-4 .. cy+4)
        for x in range(x_mouth + 2, x_end + 1):
            is_rib = (x % 3) != 0
            # Rounded right end taper
            y_pad = 1 if x == x_end else 0
            c.px(x, cy - 4 + y_pad, kur[0])
            c.px(x, cy + 4 - y_pad, kur[0])
            if y_pad == 0:
                c.px(x, cy - 3, yel[5] if is_rib else org[3])
                c.px(x, cy - 2, org[5] if is_rib else org[3])
                c.px(x, cy - 1, org[4] if is_rib else org[2])
                c.px(x, cy, org[4] if is_rib else org[2])
                c.px(x, cy + 1, org[3] if is_rib else org[1])
                c.px(x, cy + 2, org[2] if is_rib else org[1])
                c.px(x, cy + 3, org[1] if is_rib else kur[0])
            else:
                for yy in range(cy - 2, cy + 3):
                    c.px(x, yy, kur[0])

        # Bell-socket coupling collar on right end
        for cx_bell in (x_end - 2, x_end - 1):
            c.px(cx_bell, cy - 4, kur[0])
            c.px(cx_bell, cy - 3, yel[5])
            c.px(cx_bell, cy - 2, org[5])
            c.px(cx_bell, cy + 3, org[2])

        # Left 3/4 oval open pipe mouth (x_mouth-2 .. x_mouth+3, y = cy-4 .. cy+4)
        c.ellipse(x_mouth + 0.5, cy, 3.2, 4.3, kur[0])
        c.ellipse(x_mouth + 0.5, cy, 2.3, 3.3, org[4])
        # Bright top-left collar rim highlight
        c.px(x_mouth, cy - 3, yel[5])
        c.px(x_mouth - 1, cy - 2, yel[5])
        c.px(x_mouth - 1, cy - 1, org[5])
        # Deep dark hollow bore inside conduit
        c.ellipse(x_mouth + 0.7, cy, 1.4, 2.2, ink[0])
        c.px(x_mouth + 1, cy + 1, kur[1])

        # Optional colorful fiber-optic inner micro-ducts sticking out of front mouth!
        if has_fibers:
            c.hline(x_mouth - 2, x_mouth, cy - 1, gls[6])
            c.hline(x_mouth - 3, x_mouth, cy, yel[5])
            c.hline(x_mouth - 2, x_mouth, cy + 1, pnk[4])

    # Draw back-to-front in 3-2-1 pyramid (slight 3/4 depth offset: back pipes shifted up-right)
    # Row 1 (bottom 3 pipes): back-right -> mid -> front-left
    draw_conduit_pipe(10, 20, 33, has_fibers=False)
    draw_conduit_pipe(8, 22, 34, has_fibers=False)
    draw_conduit_pipe(5, 24, 35, has_fibers=True)

    # Row 2 (middle 2 pipes nestled in grooves)
    draw_conduit_pipe(9, 14, 33, has_fibers=False)
    draw_conduit_pipe(6, 16, 34, has_fibers=True)

    # Row 3 (top apex pipe)
    draw_conduit_pipe(8, 9, 33, has_fibers=False)

    # White/cyan fiber-optic spec label sticker on front-middle pipe
    c.rect(24, 15, 30, 17, whi[5])
    c.hline(25, 29, 16, gls[4])

    # Two heavy black-and-steel ratchet straps cinching the whole pyramid (x=18..19 and x=34..35)
    for sx in (18, 34):
        c.vline(sx, 5, 28, kur[0])
        c.vline(sx + 1, 5, 28, kur[2])
        # Steel tension ratchet buckle on front slope
        c.rect(sx, 14, sx + 1, 16, stl[5])
        c.px(sx, 14, whi[6])

    # Wooden chock blocks wedged under front-bottom pipe at ground level
    for wx in (14, 31):
        c.poly([(wx, 28), (wx + 4, 28), (wx + 2, 25)], kur[0])
        c.px(wx + 1, 27, ced[5])
        c.px(wx + 2, 26, ced[4])
        c.px(wx + 2, 27, ced[3])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-con-plate (3x2 = 48x32, Class C, decal)
# Walkable heavy diamond-tread steel road plate bolted over street trench.
# ---------------------------------------------------------------------------
def make_con_plate() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    asp = R["asphalt"]

    # Narrow excavated asphalt trench seam & cold-patch tar perimeter (flush walkable Class C decal)
    c.rect(2, 3, 45, 28, asp[0])
    for cx, cy in ((2, 3), (45, 3), (2, 28), (45, 28)):
        c.px(cx, cy, None)
    # Subtle jagged asphalt trench gap peeking 1px at top/bottom center under the plate
    c.rect(16, 2, 31, 2, asp[1])
    c.hline(19, 28, 2, kur[0])
    c.rect(15, 29, 32, 29, asp[1])
    c.hline(18, 29, 29, kur[0])

    # Chamfered Heavy Steel Road Plate (x=3..44, y=4..27)
    c.rect(3, 4, 44, 27, kur[1])
    for cx, cy in ((3, 4), (4, 4), (3, 5), (44, 4), (43, 4), (44, 5),
                   (3, 27), (4, 27), (3, 26), (44, 27), (43, 27), (44, 26)):
        c.px(cx, cy, asp[0])

    # Machined top-left chamfer highlight & bottom-right 1px flush plate lip
    c.hline(5, 42, 4, stl[5])
    c.vline(3, 6, 25, stl[5])
    c.hline(5, 42, 27, kur[0])
    c.vline(44, 6, 25, kur[0])

    # Inner steel plate flat walkable surface (x=4..43, y=5..26)
    c.rect(4, 5, 43, 26, kaw[3])
    c.hline(5, 42, 5, kaw[4])
    c.vline(4, 6, 25, kaw[4])
    c.hline(5, 42, 26, kaw[2])
    c.vline(43, 6, 25, kaw[2])

    # Subtle central tire-track wear & weathered oxide patches (flat texture, zero tall relief)
    c.rect(12, 6, 35, 25, ibu[3])
    for wx, wy in ((10, 9), (11, 10), (36, 20), (37, 21), (22, 7), (26, 23)):
        c.px(wx, wy, cha[2])

    # Weld seam dividing dual-panel trench plate down center (x=23..24)
    c.vline(23, 6, 25, kur[2])
    c.vline(24, 6, 25, stl[4])

    # Crisp diamond-tread / checker-plate pattern across walkable steel deck
    for ty in range(7, 25, 3):
        offset = 2 if ((ty - 7) // 3) % 2 == 1 else 0
        for tx in range(7 + offset, 41, 4):
            if tx in (22, 23, 24, 25):
                continue
            c.px(tx, ty, stl[5])
            c.px(tx + 1, ty + 1, kur[2])

    # Faded yellow-orange stenciled road-work hazard band along bottom-left corner (x=6..18, y=22..24)
    for x in range(7, 19):
        stripe = ((x - 7) // 3) % 2
        if stripe == 0:
            c.px(x, 23, yel[4])
            c.px(x, 24, org[3])
        else:
            c.px(x, 23, kur[1])
            c.px(x, 24, kur[2])

    # Recessed flush lifting eye slots (left & right center)
    for lx in (13, 32):
        c.rect(lx, 15, lx + 3, 16, kur[0])
        c.hline(lx + 1, lx + 2, 15, stl[4])

    # Heavy countersunk anchor bolts around all 4 corners & mid-edges pinning plate to asphalt
    for bx, by in (
        (6, 7), (15, 7), (32, 7), (41, 7),
        (6, 16), (41, 16),
        (6, 24), (20, 24), (32, 24), (41, 24),
    ):
        c.rect(bx - 1, by - 1, bx, by, kur[1])
        c.px(bx - 1, by - 1, stl[5])
        c.px(bx, by, kur[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-con-excv", 4, 3, "Class A", make_con_excv),
    ("cp-w03-con-scaf", 3, 3, "Class A", make_con_scaf),
    ("cp-w03-con-barr", 3, 2, "Class A", make_con_barr),
    ("cp-w03-con-cone", 2, 1, "Class A", make_con_cone),
    ("cp-w03-con-beam", 4, 2, "Class A", make_con_beam),
    ("cp-w03-con-mix", 3, 2, "Class A", make_con_mix),
    ("cp-w03-con-box", 3, 2, "Class A", make_con_box),
    ("cp-w03-con-sign", 2, 2, "Class A", make_con_sign),
    ("cp-w03-con-pipe", 3, 2, "Class A", make_con_pipe),
    ("cp-w03-con-plate", 3, 2, "Class C (decal)", make_con_plate),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b10 Roadwork, Scaffolding & Heavy Gear (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
