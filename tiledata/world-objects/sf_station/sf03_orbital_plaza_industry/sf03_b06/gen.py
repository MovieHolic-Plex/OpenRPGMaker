#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF03 batch sf03_b06.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b06
Title: 정거장 헬스장·무중력 훈련·휴게 시설 (10)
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
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-gym-tread (2x2 = 32x32, Class A)
# 우주 정거장 반중력 러닝머신
# Sleek white-and-cyan futuristic treadmill with glowing pace screen & rails.
# ---------------------------------------------------------------------------
def make_gym_tread() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]
    red = R["red"]

    # Soft bottom-right ground contact shadow
    c.shadow_under(7, 27, 29, 30, asp[0])
    c.shadow_under(26, 28, 16, 28, asp[0])
    c.shadow_under(8, 26, 31, 31, asp[1])

    # Running deck base & side levitation pods (x=5..26, y=11..29)
    # Sculpted curved nose & chamfered rear corners
    c.rect(6, 11, 25, 28, stl[1])
    c.hline(8, 23, 29, stl[1])
    c.vline(5, 14, 26, stl[1])
    c.vline(26, 14, 26, stl[1])

    # Left & right white composite step-rails / mag-lev pods
    c.rect(6, 12, 8, 26, wht[5])
    c.vline(6, 13, 25, wht[6])  # sunlit left edge
    c.vline(8, 12, 26, cwh[2])  # inner bevel next to belt
    c.rect(23, 12, 25, 26, wht[3])
    c.vline(24, 13, 25, wht[4])
    c.vline(23, 12, 26, cwh[1])

    # Glowing cyan anti-gravity field strips embedded in side rails
    c.vline(7, 15, 23, gls[5])
    c.px(7, 15, gls[6])
    c.px(7, 19, gls[6])
    c.vline(24, 15, 23, gls[4])
    c.px(24, 16, gls[5])

    # 3/4 Top Plane: dark slatted non-slip running belt (x=9..22, y=11..24)
    c.rect(9, 11, 22, 24, kur[1])
    for sy in range(12, 25, 2):
        c.hline(9, 22, sy, kur[2])
        c.px(10, sy, kur[3])
        c.px(21, sy, kur[0])
    # Illuminated cyan stride-alignment chevrons on belt
    for cy in (14, 18, 22):
        c.px(15, cy, gls[5])
        c.px(16, cy, gls[5])
        c.px(14, cy + 1, gls[3])
        c.px(17, cy + 1, gls[3])

    # Front roller housing & hover-thruster elevation (y=25..29)
    c.hline(7, 24, 25, wht[6])  # crisp front lip highlight
    c.hline(6, 25, 26, wht[4])
    c.hline(6, 25, 27, cwh[2])
    c.hline(7, 24, 28, stl[2])
    # Recessed glowing cyan hover-levitation vents on front skirt
    c.hline(8, 12, 27, gls[5])
    c.px(9, 27, gls[6])
    c.hline(19, 23, 27, gls[4])
    c.px(20, 27, gls[5])
    # Center titanium roller guard
    c.rect(14, 26, 17, 28, stl[4])
    c.hline(14, 17, 26, stl[5])

    # Twin angled upright console masts (x=6..8 & x=23..25, y=7..14)
    c.rect(6, 7, 8, 13, stl[2])
    c.vline(7, 7, 13, stl[5])
    c.rect(23, 7, 25, 13, stl[1])
    c.vline(24, 7, 13, stl[4])

    # Curved Anti-Gravity Waist / Side Safety Rails (x=3..6 & x=25..28, y=9..21)
    # Left safety rail loop
    c.vline(3, 11, 19, stl[1])
    c.vline(4, 10, 20, wht[6])  # sunlit curved side rail
    c.vline(5, 10, 12, wht[4])
    c.hline(4, 6, 9, stl[1])
    c.hline(4, 6, 10, wht[6])
    c.hline(4, 6, 20, wht[3])
    c.hline(4, 6, 21, stl[1])
    c.px(4, 15, gls[6])  # mag-stabilizer node on left rail
    c.px(4, 16, blu[4])

    # Right safety rail loop
    c.vline(28, 11, 19, stl[1])
    c.vline(27, 10, 20, wht[4])
    c.vline(26, 10, 12, wht[2])
    c.hline(25, 27, 9, stl[1])
    c.hline(25, 27, 10, wht[5])
    c.hline(25, 27, 20, wht[2])
    c.hline(25, 27, 21, stl[1])
    c.px(27, 15, gls[5])  # mag-stabilizer node on right rail
    c.px(27, 16, blu[3])

    # Angled Futuristic Pace Console Head (x=5..26, y=2..9)
    c.rect(6, 2, 25, 9, stl[1])
    c.vline(5, 3, 8, stl[1])
    c.vline(26, 3, 8, stl[1])
    # Sunlit 3/4 top console hood (y=2..4)
    c.hline(7, 24, 2, cwh[1])
    c.hline(6, 25, 3, wht[6])
    c.hline(6, 25, 4, wht[5])
    # Dark glass telemetry & pace screen (x=8..23, y=5..8)
    c.rect(8, 5, 23, 8, gls[0])
    c.hline(8, 23, 5, gls[1])
    # Glowing cyan pace graph & pulse indicator
    c.px(10, 7, gls[4])
    c.vline(11, 6, 7, gls[5])
    c.vline(12, 5, 7, gls[6])
    c.vline(13, 6, 7, gls[5])
    c.px(14, 7, gls[4])
    # Pulse / stamina readout
    c.px(17, 6, tel[5])
    c.px(18, 5, tel[5])
    c.px(19, 7, tel[4])
    c.hline(21, 22, 6, wht[6])
    # Red emergency tether key at center bottom bezel
    c.hline(15, 16, 8, red[3])
    c.px(15, 9, red[2])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-gym-press (3x2 = 48x32, Class A)
# 무중력 근력 유지 전자기 웨이트 기구
# Compact pneumatic/electromagnetic resistance station with digital load screen.
# ---------------------------------------------------------------------------
def make_gym_press() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(5, 45, 29, 30, asp[0])
    c.shadow_under(6, 44, 31, 31, asp[1])

    # Base Deck Platform (x=3..44, y=21..29)
    c.rect(3, 21, 44, 28, stl[1])
    c.hline(4, 43, 29, stl[1])
    # 3/4 Top rubberized anti-vibration deck (y=22..25)
    c.rect(4, 22, 43, 25, asp[2])
    c.hline(4, 43, 22, stl[4])  # back steel rim
    for gx in range(7, 42, 4):
        c.hline(gx, gx + 1, 24, asp[3])
    # Front steel plinth elevation (y=26..28)
    c.hline(4, 43, 26, stl[5])  # front lip catchlight
    c.hline(4, 43, 27, stl[3])
    c.hline(4, 43, 28, stl[2])
    # Cyan power bus strip & amber floor lock latches
    c.hline(21, 37, 27, gls[4])
    for lx in (7, 18, 40):
        c.px(lx, 27, org[4])
        c.px(lx + 1, 27, org[3])

    # Left Electromagnetic Twin-Cylinder Tower (x=4..19, y=2..26)
    c.rect(4, 2, 19, 26, stl[1])
    # 3/4 Top Cap Housing (y=2..7 -> 6px deep top plane)
    c.rect(5, 3, 18, 6, wht[5])
    c.hline(5, 18, 3, wht[6])
    c.hline(5, 18, 7, cwh[3])
    # Twin pneumatic/EM cylinder caps on top plane
    for cx0 in (6, 13):
        c.rect(cx0, 4, cx0 + 3, 5, stl[3])
        c.px(cx0 + 1, 4, gls[6])
        c.px(cx0 + 2, 4, gls[5])
        c.px(cx0 + 1, 5, blu[4])

    # Recessed dark cylinder bay (x=5..18, y=8..25)
    c.rect(5, 8, 18, 25, kur[1])
    c.vline(5, 8, 25, wht[4])   # left white casing pillar
    c.vline(18, 8, 25, cwh[2])  # right white casing pillar
    c.vline(11, 8, 25, stl[2])  # center divider spine
    c.vline(12, 8, 25, kur[0])

    # Left & Right Brushed Chrome + Glowing EM Resistance Coils
    for idx_col, cx0 in enumerate((6, 13)):
        c.vline(cx0, 9, 24, stl[3])
        c.vline(cx0 + 1, 9, 24, stl[6])  # bright chrome highlight
        c.vline(cx0 + 2, 9, 24, stl[4])
        c.vline(cx0 + 3, 9, 24, stl[2])
        # Active glowing electromagnetic load rings
        ring_ys = (11, 14, 17, 20) if idx_col == 0 else (13, 16, 19, 22)
        for ry in ring_ys:
            c.px(cx0, ry, blu[3])
            c.px(cx0 + 1, ry, gls[6])
            c.px(cx0 + 2, ry, gls[5])
            c.px(cx0 + 3, ry, blu[4])

    # Overhead Cantilevered Boom (x=19..36, y=3..6)
    c.rect(19, 3, 36, 6, stl[1])
    c.hline(19, 35, 3, wht[6])  # 3/4 top plane of boom
    c.hline(19, 35, 4, wht[4])
    c.hline(19, 35, 5, stl[3])  # front elevation of boom
    c.px(35, 4, gls[5])         # end cap sensor LED

    # Digital Load Telemetry Console Pod on swivel arm (x=19..26, y=9..16)
    c.hline(18, 20, 12, stl[4])
    c.hline(18, 20, 13, stl[2])
    c.rect(20, 9, 26, 16, stl[1])
    c.hline(21, 25, 9, stl[5])  # top bevel
    c.rect(21, 10, 25, 15, gls[0])
    # Cyan digital load bars + peak orange LED
    c.vline(22, 12, 14, gls[5])
    c.vline(23, 11, 14, gls[6])
    c.vline(24, 13, 14, tel[5])
    c.px(24, 11, org[4])

    # Ergonomic Workout Bench & Press Arms on Right (x=26..43)
    # Seat support post
    c.rect(31, 22, 34, 25, stl[3])
    c.vline(31, 22, 25, stl[5])

    # Angled padded navy backrest (x=29..35, y=9..19)
    c.rect(29, 9, 35, 19, nav[0])
    c.rect(30, 10, 34, 18, nav[3])
    c.vline(30, 10, 18, nav[4])  # sunlit left bolster
    c.hline(30, 34, 10, nav[5])  # top headrest highlight
    c.hline(31, 33, 13, nav[2])  # ergonomic cushion stitch

    # 3/4 Top Padded Seat Cushion (x=28..38, y=19..23)
    c.rect(28, 19, 38, 23, nav[0])
    c.rect(29, 19, 37, 21, nav[4])  # 3/4 top cushion plane
    c.hline(29, 37, 19, nav[5])
    c.hline(29, 37, 22, nav[2])     # front edge of cushion

    # Dual Articulated Chrome Press Arms & Grips (flanking backrest)
    # Left/near arm (x=27..28, y=6..16)
    c.vline(27, 6, 14, stl[5])
    c.vline(28, 6, 14, stl[2])
    c.rect(26, 14, 28, 15, org[4])  # ergonomic orange grip handle
    c.px(26, 14, org[5])
    # Right/far arm (x=36..37, y=6..16)
    c.vline(36, 6, 14, stl[5])
    c.vline(37, 6, 14, stl[2])
    c.rect(36, 14, 38, 15, org[4])
    c.px(37, 14, org[5])

    # Zero-G Foot / Shin Restraint Rollers at front-right (x=39..43, y=19..24)
    c.line(38, 21, 41, 23, stl[4])
    # Upper & lower foam rollers
    for rx, ry in ((39, 19), (41, 22)):
        c.rect(rx, ry, rx + 2, ry + 2, kur[1])
        c.px(rx, ry, kur[4])
        c.px(rx + 1, ry, kur[3])
        c.px(rx + 1, ry + 1, stl[6])  # chrome end axle glint

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-gym-bike (2x2 = 32x32, Class A)
# 정거장 발전 연동 사이클 에르고미터
# Futuristic stationary exercise bike displaying energy output in bright cyan.
# ---------------------------------------------------------------------------
def make_gym_bike() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 29, 28, 29, asp[0])
    c.shadow_under(6, 28, 30, 30, asp[1])

    # Stabilizer Base Platform & Power-Grid Bus (y=24..28)
    # Rear T-foot (x=3..10, y=24..28)
    c.rect(3, 24, 10, 28, stl[1])
    c.hline(4, 9, 25, wht[5])   # 3/4 top of rear foot
    c.hline(4, 9, 26, cwh[3])
    c.hline(4, 9, 27, stl[3])
    c.rect(3, 25, 4, 27, kur[2])  # rubber end cap

    # Front T-foot + Station Grid Power Coupler (x=19..29, y=24..28)
    c.rect(19, 24, 29, 28, stl[1])
    c.hline(20, 27, 25, wht[5])
    c.hline(20, 27, 26, cwh[3])
    c.hline(20, 27, 27, stl[3])
    # Glowing cyan energy-output power conduit coupling at front nose
    c.rect(26, 25, 28, 27, blu[3])
    c.px(27, 25, gls[6])
    c.px(28, 26, gls[5])

    # Central base spine connecting rear & front feet
    c.rect(10, 25, 19, 27, stl[2])
    c.hline(10, 19, 25, stl[5])
    c.hline(11, 18, 26, gls[4])  # glowing power-transfer trace

    # Diagonal Seat Mast (from saddle x=8,y=13 down to bottom bracket x=14,y=24)
    for dy in range(12):
        sx = 8 + (dy * 5) // 11
        sy = 13 + dy
        c.px(sx - 1, sy, stl[1])
        c.px(sx, sy, wht[5])
        c.px(sx + 1, sy, cwh[3])
        c.px(sx + 2, sy, stl[1])

    # Diagonal Front Handlebar Mast (from x=20,y=16 up to x=23,y=7)
    for dy in range(10):
        hx = 20 + (dy * 3) // 9
        hy = 16 - dy
        c.px(hx - 1, hy, stl[1])
        c.px(hx, hy, wht[6])
        c.px(hx + 1, hy, wht[4])
        c.px(hx + 2, hy, stl[1])

    # Sculpted Aerodynamic White-and-Cyan Dynamo Flywheel Housing (cx=18, cy=19.5)
    c.ellipse(18.0, 19.5, 6.8, 5.6, stl[1])     # dark-ramp outline
    c.ellipse(18.0, 19.3, 5.8, 4.6, wht[4])     # white composite body
    c.ellipse(17.5, 18.6, 5.0, 3.8, wht[6])     # top-left sunlit fairing
    # Circular Dark-Glass Electromagnetic Rotor Window
    c.ellipse(19.0, 19.8, 3.8, 3.4, gls[0])
    # Glowing bright-cyan dynamo energy ring inside flywheel
    for ang_deg in range(0, 360, 15):
        rad = math.radians(ang_deg)
        rx = int(round(19.0 + 2.5 * math.cos(rad)))
        ry = int(round(19.8 + 2.2 * math.sin(rad)))
        col = gls[6] if ang_deg < 180 else tel[4]
        c.px(rx, ry, col)
    c.px(19, 20, wht[6])  # chrome rotor hub

    # Crank Arm & Foot-Strapped Pedal (x=13..17, y=19..23)
    c.px(14, 20, stl[6])  # bottom bracket axle
    c.line(14, 20, 16, 22, stl[5])
    c.hline(14, 17, 22, kur[1])  # pedal platform
    c.hline(15, 16, 21, blu[4])  # zero-G toe strap

    # Contoured Ergonomic Saddle (x=4..12, y=9..12) — crisp 3/4 top plane
    c.rect(4, 9, 11, 12, nav[0])
    c.px(12, 10, nav[0])
    c.px(12, 11, nav[0])
    c.hline(5, 10, 9, nav[5])    # sunlit 3/4 top saddle plane
    c.hline(5, 11, 10, nav[4])
    c.hline(5, 11, 11, nav[2])   # side bolster shade
    c.px(4, 10, gls[5])          # cyan tail reflector pip

    # Multi-Grip Aero Handlebars & Bright-Cyan Watt Output Console (x=18..29, y=3..9)
    # Handlebars curving back toward rider (x=18..22, y=5..8)
    c.hline(18, 22, 6, kur[1])
    c.hline(18, 21, 5, kur[3])
    c.px(18, 7, kur[2])
    c.px(19, 7, kur[4])
    # Tilted Holographic/OLED Energy Console (x=22..29, y=3..9)
    c.rect(22, 3, 29, 9, stl[1])
    c.hline(23, 28, 3, wht[6])   # top bezel catchlight
    c.rect(23, 4, 28, 8, gls[0])
    # Bright cyan power generation bars & telemetry spark
    c.vline(24, 6, 7, gls[5])
    c.vline(25, 5, 7, gls[6])
    c.vline(26, 4, 7, tel[5])
    c.px(27, 5, wht[6])
    c.px(27, 7, gls[5])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-gym-rack (3x2 = 48x32, Class A)
# 크롬 덤벨·훈련 장비 보관 선반
# Two-tier dark-metal gym rack lined with brushed titanium dumbbells and mats.
# ---------------------------------------------------------------------------
def make_gym_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 46, 28, 29, asp[0])
    c.shadow_under(5, 45, 30, 30, asp[1])

    # Main Two-Tier Dark-Metal A-Frame Dumbbell Rack (x=2..34, y=5..29)
    # Left & Right A-Frame Uprights
    for lx0 in (2, 31):
        c.rect(lx0, 6, lx0 + 3, 28, kur[0])
        c.vline(lx0 + 1, 6, 27, kur[3])  # sunlit metallic dark-steel edge
        c.vline(lx0 + 2, 6, 27, kur[2])
        c.rect(lx0, 27, lx0 + 3, 29, kur[1])  # flared rubberized floor foot
        c.hline(lx0, lx0 + 3, 27, stl[4])     # titanium ankle collar

    # Top Shelf Tray (x=5..31, y=6..13) — 3/4 angled cradle tray
    c.rect(5, 6, 31, 13, kur[1])
    c.hline(5, 31, 6, kur[3])   # rear tray lip
    c.hline(5, 31, 12, stl[4])  # front brushed steel retaining lip
    c.hline(5, 31, 13, kur[0])

    # 5 Pairs of Graduated Brushed-Titanium Hex Dumbbells on Top Tier
    # Drawn in 3/4 top-down: back hex weight head (y=5..7), knurled grip (y=8..9), front hex head (y=10..11)
    top_dbs = [
        (6, 3, gls[5]),
        (11, 3, gls[5]),
        (16, 4, blu[4]),
        (21, 4, blu[4]),
        (26, 5, tel[4]),
    ]
    for dx, dw, tag_col in top_dbs:
        # Rear hex weight head
        c.rect(dx, 5, dx + dw - 1, 7, stl[2])
        c.hline(dx, dx + dw - 1, 5, stl[6])
        c.px(dx, 6, wht[6])
        c.hline(dx + 1, dx + dw - 1, 6, stl[4])
        # Central knurled chrome handle
        hx = dx + (dw - 1) // 2
        c.vline(hx, 8, 9, stl[5])
        if dw >= 4:
            c.vline(hx + 1, 8, 9, stl[3])
        # Front hex weight head
        c.rect(dx, 10, dx + dw - 1, 11, stl[5])
        c.px(dx, 10, wht[6])
        c.px(dx + dw - 1, 11, tag_col)  # color-coded weight band

    # Lower Shelf Tray (x=5..31, y=17..25)
    c.rect(5, 17, 31, 25, kur[1])
    c.hline(5, 31, 17, kur[3])
    c.hline(5, 31, 24, stl[4])
    c.hline(5, 31, 25, kur[0])

    # 4 Heavy Titanium Pro Dumbbells / Mag-Weights on Lower Tier
    bot_dbs = [
        (6, 5, blu[4]),
        (12, 5, blu[5]),
        (19, 5, gls[5]),
        (25, 6, tel[5]),
    ]
    for dx, dw, tag_col in bot_dbs:
        # Rear heavy weight cylinder
        c.rect(dx, 16, dx + dw - 1, 18, stl[2])
        c.hline(dx + 1, dx + dw - 2, 16, wht[6])
        c.hline(dx, dx + dw - 1, 17, stl[5])
        c.px(dx + 1, 17, tag_col)
        # Thick chrome handle
        hx = dx + dw // 2 - 1
        c.rect(hx, 19, hx + 1, 20, stl[5])
        c.px(hx, 19, wht[6])
        # Front heavy weight cylinder
        c.rect(dx, 21, dx + dw - 1, 23, stl[3])
        c.hline(dx, dx + dw - 1, 21, stl[6])
        c.px(dx + 1, 22, tag_col)
        c.px(dx + dw - 2, 22, tag_col)

    # Right Integrated Rolled-Mat Storage Caddy (x=34..45, y=5..28)
    # Caddy steel frame & base tray
    c.rect(34, 24, 45, 28, kur[0])
    c.rect(35, 25, 44, 27, stl[2])
    c.vline(34, 11, 28, kur[1])
    c.vline(45, 11, 28, kur[0])

    # 3 Rolled Exercise Foam Mats standing vertically inside caddy (3/4 spiral top ends!)
    mats = [
        (35, blu),   # slate-blue rolled mat
        (39, tel),   # cyan-teal rolled mat
        (42, nav),   # deep-navy rolled mat
    ]
    for mx, ramp in mats:
        mw = 3 if mx < 42 else 3
        # Vertical cylindrical mat body (y=8..25)
        c.vline(mx, 7, 25, ramp[4])      # sunlit left curve
        c.vline(mx + 1, 7, 25, ramp[3])  # mid body
        c.vline(mx + 2, 7, 25, ramp[1])  # shaded right curve
        # 3/4 Top spiral rolled end (y=5..7)
        c.hline(mx, mx + 2, 5, ramp[5])
        c.px(mx, 6, ramp[5])
        c.px(mx + 1, 6, ramp[0])         # dark spiral center core!
        c.px(mx + 2, 6, ramp[4])
        c.hline(mx, mx + 2, 7, ramp[4])

    # Front brushed-steel retaining bars wrapping across the rolled mats
    for by in (13, 20):
        c.hline(34, 45, by, stl[5])
        c.hline(34, 45, by + 1, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-gym-locker (3x3 = 48x48, Class A)
# 피트니스 구역 스마트 지문 사물함
# Clean white-and-blue crew gym lockers with glowing status numbers.
# ---------------------------------------------------------------------------
def make_gym_locker() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(4, 46, 44, 45, asp[0])
    c.shadow_under(45, 46, 14, 44, asp[0])
    c.shadow_under(5, 45, 46, 46, asp[1])

    # Main Cabinet Silhouette (x=2..44, y=3..44) with stepped rooftop manifold
    c.rect(2, 4, 44, 44, stl[1])
    c.rect(5, 2, 41, 4, stl[1])

    # 3/4 Top Plane of Locker Bank (x=3..43, y=4..12 -> 9px deep + 2px top manifold = 11px!)
    c.rect(3, 5, 43, 11, wht[5])
    c.hline(3, 43, 5, cwh[3])    # back roof edge
    c.hline(3, 43, 11, wht[6])   # bright front roof lip
    c.vline(3, 5, 11, wht[6])    # sunlit left bevel
    c.vline(43, 5, 11, cwh[2])   # shaded right bevel

    # Module column seams across the 3/4 roof plane
    for sx in (13, 23, 33):
        c.vline(sx, 5, 11, cwh[2])
        c.vline(sx + 1, 5, 11, wht[6])

    # Low-profile Rooftop UV Air-Sanitizer Duct Manifold (x=6..40, y=3..7)
    c.rect(6, 3, 40, 7, stl[2])
    c.rect(6, 3, 40, 5, stl[5])  # sunlit top of duct
    c.hline(6, 40, 3, wht[6])
    for vx in (9, 17, 25, 33):
        c.hline(vx, vx + 3, 6, stl[1])  # exhaust micro-vents
        c.px(vx + 4, 4, gls[5])         # cyan UV active LED

    # Crown Status Header Fascia (y=12..13)
    c.hline(3, 43, 12, stl[2])
    c.hline(3, 43, 13, wht[4])

    # Front Elevation: White Composite Structural Frame (x=3..43, y=14..40)
    c.rect(3, 14, 43, 40, wht[4])
    c.vline(3, 14, 40, wht[6])   # sunlit left frame pilaster
    c.vline(43, 14, 40, cwh[2])  # right frame pilaster
    c.hline(3, 43, 30, cwh[2])   # mid horizontal mullion shadow
    c.hline(3, 43, 31, wht[5])   # mid horizontal mullion highlight

    # 4 Columns x 2 Tiers of Smart Crew Lockers
    col_xs = [4, 14, 24, 34]  # each door 9px wide (x0..x0+8)
    for ci, dx0 in enumerate(col_xs):
        dx1 = dx0 + 8
        # Column header cyan status bar on crown fascia (col 2 is orange "occupied")
        hdr_col = org[4] if ci == 2 else gls[5]
        c.hline(dx0 + 2, dx1 - 2, 12, hdr_col)

        # --- Upper Tall Crew Locker Door (y=15..29) ---
        c.rect(dx0, 15, dx1, 29, nav[1])       # recessed door seam
        c.rect(dx0 + 1, 16, dx1 - 1, 28, blu[3])  # sapphire-blue door face
        c.vline(dx0 + 1, 16, 28, blu[4])       # left door catchlight
        c.hline(dx0 + 1, dx1 - 1, 16, blu[5])  # top door catchlight
        c.vline(dx1 - 1, 16, 28, blu[2])       # right door shade

        # Glowing digital locker number at top-left (y=17..18)
        num_col = org[5] if ci == 2 else gls[6]
        c.px(dx0 + 2, 17, num_col)
        c.px(dx0 + 3, 17, num_col)
        c.px(dx0 + 2, 18, gls[4] if ci != 2 else org[3])

        # Clean micro-louver vents (y=26..27)
        c.hline(dx0 + 2, dx0 + 5, 26, blu[1])
        c.hline(dx0 + 2, dx0 + 5, 27, blu[1])

        # Smart Biometric Fingerprint Scanner Pad (right edge of door, y=21..24)
        c.rect(dx1 - 3, 21, dx1 - 2, 24, kur[1])
        fp_col = org[4] if ci == 2 else tel[5]
        c.px(dx1 - 2, 22, fp_col)
        c.px(dx1 - 2, 23, gls[5] if ci != 2 else org[3])

        # --- Lower Gear Locker Door (y=32..39) ---
        c.rect(dx0, 32, dx1, 39, nav[1])
        c.rect(dx0 + 1, 33, dx1 - 1, 38, til[3])  # slate-blue lower door
        c.vline(dx0 + 1, 33, 38, til[4])
        c.hline(dx0 + 1, dx1 - 1, 33, til[5])
        # Fingerprint latch on lower door
        c.rect(dx1 - 3, 35, dx1 - 2, 37, kur[1])
        low_fp = org[4] if ci == 1 else gls[5]
        c.px(dx1 - 2, 36, low_fp)
        # Lower vent slot
        c.hline(dx0 + 2, dx0 + 4, 37, til[1])

    # Recessed Dark-Titanium Toe-Kick Plinth with Courtesy Floor LEDs (y=41..43)
    c.rect(4, 41, 42, 43, kur[1])
    c.hline(4, 42, 41, kur[0])
    for cx0 in col_xs:
        c.hline(cx0 + 3, cx0 + 5, 42, gls[4])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-gym-water (1x2 = 16x32, Class A)
# 전해질·냉수 자동 스포츠 급수기
# Slim stainless hydration dispenser with backlit cyan refill alcove.
# ---------------------------------------------------------------------------
def make_gym_water() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wht = R["white"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(3, 14, 29, 30, asp[0])
    c.shadow_under(4, 13, 31, 31, asp[1])

    # Rounded-top slim brushed-stainless body (x=2..13, y=2..29)
    c.rect(2, 3, 13, 29, stl[1])
    c.hline(3, 12, 2, stl[1])

    # 3/4 Top Plane (y=3..8 -> 6px deep top surface!)
    c.rect(3, 3, 12, 7, stl[5])
    c.hline(3, 12, 3, stl[6])   # rear sunlit bevel
    c.hline(3, 12, 8, wht[6])   # crisp front top lip highlight
    # Circular UV-chilled electrolyte filter ring on top plane
    c.rect(5, 4, 10, 6, stl[3])
    c.hline(6, 9, 4, stl[4])
    c.px(7, 5, gls[6])          # glowing cyan UV purity core
    c.px(8, 5, gls[5])

    # Upper Touch Selector Bar (y=9..12)
    c.vline(3, 9, 27, stl[6])   # sunlit left stainless column
    c.vline(12, 9, 27, stl[3])  # shaded right stainless column
    c.rect(4, 9, 11, 12, gls[0])
    # Chilled water (cyan) & Electrolyte (teal-green) touch buttons
    c.rect(5, 10, 6, 11, gls[5])
    c.px(5, 10, gls[6])
    c.rect(9, 10, 10, 11, tel[4])
    c.px(9, 10, tel[5])

    # Backlit Cyan Bottle-Refill Alcove (x=4..11, y=13..21)
    c.rect(4, 13, 11, 19, gls[2])
    c.rect(5, 14, 10, 18, gls[4])
    c.rect(6, 14, 9, 17, gls[5])
    c.hline(6, 9, 14, gls[6])   # bright overhead LED wash
    # Stainless dispense nozzle & falling chilled droplet glint
    c.hline(7, 8, 13, stl[5])
    c.px(7, 13, wht[6])
    c.px(7, 16, wht[6])         # crisp water/ion stream glint
    c.px(8, 18, gls[6])
    # Perforated stainless drip-tray grate at alcove floor (y=20..21)
    c.hline(4, 11, 20, stl[2])
    for gx in range(5, 11, 2):
        c.px(gx, 20, stl[5])
    c.hline(4, 11, 21, stl[4])

    # Lower Brushed-Stainless Chiller Cabinet (x=4..11, y=22..27)
    c.vline(4, 22, 27, stl[5])
    c.rect(5, 22, 9, 27, stl[4])
    c.vline(10, 22, 27, stl[3])
    c.vline(11, 22, 27, stl[2])
    # Chiller condenser louver slots
    for ly in (24, 26):
        c.hline(5, 10, ly, stl[2])
        c.hline(5, 10, ly + 1, stl[5])

    # Dark recessed floor plinth (y=28..29)
    c.hline(3, 12, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-gym-bench (3x1 = 48x16, Class A)
# 탈의실 슬림 티타늄 벤치
# Minimalist brushed-metal locker room bench with non-slip slate top.
# ---------------------------------------------------------------------------
def make_gym_bench() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    wht = R["white"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath open sled legs
    c.shadow_under(5, 45, 13, 14, asp[0])
    c.shadow_under(7, 44, 15, 15, asp[1])

    # Open Titanium Sled Legs & Under-Bench Gear Bar (drawn first / below apron)
    for lx in (5, 22, 39):
        c.rect(lx, 9, lx + 3, 14, stl[1])
        c.vline(lx + 1, 10, 13, stl[5])  # sunlit titanium leg face
        c.vline(lx + 2, 10, 13, stl[3])
        c.hline(lx, lx + 3, 14, kur[1])  # non-slip rubber floor pad

    # Horizontal brushed-titanium shoe/bag stretcher rail linking the 3 legs
    c.hline(8, 22, 12, stl[4])
    c.hline(25, 39, 12, stl[4])
    c.hline(8, 22, 13, stl[1])
    c.hline(25, 39, 13, stl[1])

    # 3/4 Top Bench Seat Slab (x=2..45, y=2..9 -> 7px top plane + 2px front fascia!)
    # Radiused corners at (2,2), (45,2), (2,9), (45,9)
    c.rect(3, 2, 44, 9, stl[1])
    c.vline(2, 3, 8, stl[1])
    c.vline(45, 3, 8, stl[1])

    # Brushed titanium perimeter frame on 3/4 top plane
    c.hline(3, 44, 3, stl[5])   # back titanium rail
    c.vline(3, 3, 8, wht[6])    # sunlit left titanium end rail
    c.vline(44, 3, 8, stl[3])   # shaded right titanium end rail
    c.hline(3, 44, 8, wht[6])   # crisp front titanium bevel lip
    c.hline(3, 44, 9, stl[3])   # front titanium apron

    # 3 Ergonomic Non-Slip Slate-Blue Seat Cushion Zones (y=4..7)
    zones = [(4, 15), (18, 29), (32, 43)]
    # Titanium cross-straps between zones
    for rx in (16, 17, 30, 31):
        c.vline(rx, 3, 7, stl[5] if rx % 2 == 0 else stl[3])

    for zx0, zx1 in zones:
        c.rect(zx0, 4, zx1, 7, til[2])
        c.hline(zx0, zx1, 4, til[4])  # sunlit top bevel of slate pad
        c.hline(zx0 + 1, zx1 - 1, 5, til[1])  # non-slip micro-groove 1
        c.hline(zx0, zx1, 6, til[3])
        c.hline(zx0 + 1, zx1 - 1, 7, til[1])  # non-slip micro-groove 2
    # Subtle cyan corner trim pips on outer titanium frame
    c.px(4, 3, gls[5])
    c.px(43, 3, gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-gym-mirror (3x2 = 48x32, Class A, hang=true)
# 훈련실 자세 교정 스마트 전신 거울
# Wide wall-mounted fitness mirror bordered with cool white LED lighting.
# ---------------------------------------------------------------------------
def make_gym_mirror() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    kur = R["kuro"]
    ink = R["ink"]

    # Tight 1px wall-mount drop shadow (hang=true mounts cleanly flush on wall)
    c.hline(4, 45, 30, ink[1])
    c.vline(46, 5, 29, ink[1])

    # Outer Brushed-Titanium Wall Housing (x=2..45, y=2..29, chamfered corners)
    c.rect(3, 2, 44, 29, stl[1])
    c.vline(2, 3, 28, stl[1])
    c.vline(45, 3, 28, stl[1])

    # Top 3/4 Wall-Bracket Bevel Plane (y=2..4 -> 3px wall projection depth)
    c.hline(3, 44, 2, stl[3])
    c.hline(3, 44, 3, stl[6])   # sunlit top ledge
    c.hline(3, 44, 4, stl[4])
    c.vline(3, 4, 28, stl[5])   # sunlit left titanium frame
    c.vline(44, 4, 28, stl[3])  # shaded right titanium frame

    # Central Top AI Posture-Tracking Stereo Camera Bar (x=19..28, y=1..4)
    c.rect(19, 1, 28, 4, kur[0])
    c.hline(20, 27, 1, stl[5])
    c.rect(20, 2, 27, 3, kur[2])
    c.px(21, 3, gls[6])         # left stereo optical sensor
    c.px(26, 3, gls[6])         # right stereo optical sensor
    c.px(23, 2, tel[5])         # active tracking status LED
    c.px(24, 2, gls[5])

    # Cool-White LED Halo Lighting Border (x=4..43, y=5..27)
    c.rect(4, 5, 43, 27, cwh[4])
    c.frame(5, 6, 42, 26, wht[6])  # bright pure cool-white inner LED tube

    # Reflective Smart-Mirror Glass Surface (x=6..41, y=7..25)
    for y in range(7, 26):
        base = gls[1] if y < 13 else (gls[2] if y < 20 else til[2])
        c.hline(6, 41, y, base)

    # Crisp diagonal specular mirror reflections across glass
    for y in range(7, 26):
        rx1 = 10 + (25 - y) // 2
        rx2 = 16 + (25 - y) // 2
        c.px(rx1, y, gls[4])
        c.px(rx1 + 1, y, gls[5])
        if 8 <= y <= 22:
            c.px(rx1 + 2, y, wht[5])
        c.px(rx2, y, gls[3])
        c.px(rx2 + 1, y, gls[4])

    # Subtle reflections of gym floor/ceiling horizon inside mirror
    c.hline(6, 26, 22, til[3])
    c.hline(6, 25, 23, til[1])

    # Smart AR Posture-Correction Holographic Reticle & Telemetry HUD (x=28..40, y=8..24)
    # Corner tracking brackets
    c.hline(28, 30, 9, gls[5])
    c.vline(28, 9, 11, gls[5])
    c.hline(36, 38, 9, gls[5])
    c.vline(38, 9, 11, gls[5])
    c.hline(28, 30, 23, gls[5])
    c.vline(28, 21, 23, gls[5])
    c.hline(36, 38, 23, gls[5])
    c.vline(38, 21, 23, gls[5])
    # Center spine & shoulder balance alignment guide
    for gy in range(11, 23, 2):
        c.px(33, gy, gls[5])
    c.hline(30, 36, 14, tel[5])  # shoulder level line
    c.px(33, 14, wht[6])         # center balance node
    c.hline(31, 35, 18, gls[4])  # hip alignment line
    # Top-right mini telemetry readout ticks
    c.hline(39, 40, 9, tel[5])
    c.hline(39, 40, 11, gls[6])
    c.px(40, 13, gls[5])

    # Bottom Brushed-Titanium Sensor Sill (y=28..29)
    c.hline(3, 44, 28, stl[5])
    c.hline(3, 44, 29, stl[2])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-gym-box (2x3 = 32x48, Class A)
# 무중력 균형 훈련 자이로 링 기구
# Nested metallic gyroscope training rings mounted on an armored steel stand.
# ---------------------------------------------------------------------------
def make_gym_box() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    stl = R["steel"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]

    # Ground contact shadow under octagonal armored base
    c.shadow_under(4, 29, 44, 45, asp[0])
    c.shadow_under(6, 27, 46, 46, asp[1])

    # Lower Armored Steel Platform Deck (3/4 elliptical/octagonal deck y=34..44)
    c.ellipse(15.5, 40.5, 13.2, 4.2, stl[1])   # lower front skirt outline
    c.ellipse(15.5, 39.8, 12.4, 3.5, stl[2])   # front armored skirt face
    c.ellipse(15.5, 37.8, 13.0, 4.2, stl[1])   # top deck rim outline
    c.ellipse(15.5, 37.8, 12.0, 3.4, pav[4])   # sunlit 3/4 top armored deck
    c.ellipse(15.5, 37.8, 8.5, 2.3, asp[1])    # recessed dark non-slip center pad
    c.ellipse(15.5, 37.8, 7.2, 1.8, asp[2])

    # Front armored bevel highlights & status lights on base skirt (y=41..43)
    c.hline(10, 21, 41, stl[5])
    c.hline(11, 20, 42, stl[3])
    c.px(8, 41, org[4])
    c.px(23, 41, org[4])
    c.hline(14, 17, 42, gls[5])

    # Left & Right A-Frame Gimbal Support Stanchions (x=1..5 & x=26..30, y=18..39)
    # Left stanchion
    c.rect(2, 20, 5, 38, stl[1])
    c.vline(1, 21, 35, stl[1])
    c.vline(2, 21, 37, stl[5])   # sunlit outer face
    c.vline(3, 21, 37, stl[4])
    c.vline(4, 21, 37, stl[2])
    # Right stanchion
    c.rect(26, 20, 29, 38, stl[1])
    c.vline(30, 21, 35, stl[1])
    c.vline(27, 21, 37, stl[4])
    c.vline(28, 21, 37, stl[3])
    c.vline(29, 21, 37, stl[2])

    # Helper to draw crisp tilted 3D metallic ring with top-left specular lighting
    def draw_tilted_ring(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        tilt_rad: float,
        half_w: float,
        col_hi: tuple[int, int, int, int],
        col_mid: tuple[int, int, int, int],
        col_lo: tuple[int, int, int, int],
        col_out: tuple[int, int, int, int],
        accent_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        cos_t = math.cos(tilt_rad)
        sin_t = math.sin(tilt_rad)
        # First pass: dark-ramp outer casing
        for y in range(2, 38):
            for x in range(1, 31):
                dx = x - cx
                dy = y - cy
                ux = (dx * cos_t + dy * sin_t) / rx
                uy = (-dx * sin_t + dy * cos_t) / ry
                r = math.hypot(ux, uy)
                # Approximate pixel radial distance
                dr = abs(r - 1.0) * min(rx, ry)
                if dr <= half_w + 0.75:
                    if dr > half_w - 0.15:
                        c.px(x, y, col_out)
                    else:
                        # Top-left directional light score
                        light = (-dx * 0.7 - dy * 0.7) / max(rx, ry)
                        if accent_col is not None and abs(dr) < 0.35 and (x + y) % 5 == 0:
                            c.px(x, y, accent_col)
                        elif light > 0.22:
                            c.px(x, y, col_hi)
                        elif light > -0.25:
                            c.px(x, y, col_mid)
                        else:
                            c.px(x, y, col_lo)

    # 1) Outer Brushed-Titanium Gimbal Ring (rx=11.0, ry=13.2, upright)
    draw_tilted_ring(
        15.5, 20.5, 10.8, 13.2, 0.05, 1.05,
        wht[6], stl[5], stl[3], stl[1],
    )

    # 2) Middle Sapphire-Alloy Gyro Ring (rx=8.0, ry=9.8, tilted +24 deg in 3D!)
    draw_tilted_ring(
        15.5, 20.5, 7.8, 9.8, 0.42, 0.95,
        til[6], blu[4], til[2], stl[1], accent_col=gls[5],
    )

    # 3) Inner Chrome Harness Ring (rx=5.0, ry=6.3, tilted -26 deg in 3D!)
    draw_tilted_ring(
        15.5, 20.5, 5.0, 6.3, -0.45, 0.85,
        wht[5], stl[4], stl[2], stl[1],
    )

    # Gimbal Pivot Bearings linking the rings:
    # Horizontal outer trunnion hubs (left x=2..6, right x=25..29 at y=19..22)
    for hx0 in (2, 26):
        c.rect(hx0, 19, hx0 + 3, 22, stl[1])
        c.rect(hx0 + 1, 20, hx0 + 2, 21, gls[6])
        c.px(hx0 + 1, 19, stl[6])
    c.hline(5, 6, 20, stl[5])
    c.hline(25, 26, 20, stl[5])

    # Top & Bottom vertical gimbal pivot pins between Outer & Middle rings
    for py in (8, 32):
        c.rect(15, py, 16, py + 2, stl[5])
        c.px(15, py + 1, gls[5])

    # Central Astronaut Harness Yoke & Footplate inside Inner Ring (x=14..17, y=16..25)
    # Shoulder harness yoke (y=16..19)
    c.rect(14, 16, 17, 19, nav[2])
    c.px(14, 16, nav[5])
    c.px(17, 16, nav[4])
    # Glowing cyan gyro-stabilizer core at chest pivot (y=20..21)
    c.rect(15, 20, 16, 21, gls[6])
    c.px(16, 21, tel[5])
    # Foot stirrup platform (y=24..25)
    c.hline(13, 18, 25, stl[5])
    c.hline(14, 17, 24, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-gym-mat-dc (3x2 = 48x32, Class C, decal=true)
# 헬스장 바닥 청색 쿠션 매트(바닥)
# Walkable padded slate-blue exercise floor mat decal (lies flat on deck).
# ---------------------------------------------------------------------------
def make_gym_mat_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Flat flush chamfered perimeter (x=2..45, y=3..28, rounded corners, zero drop shadow)
    c.rect(4, 3, 43, 28, asp[1])
    c.rect(3, 4, 44, 27, asp[1])
    c.vline(2, 5, 26, asp[1])
    c.vline(45, 5, 26, asp[1])

    # Sloped rubber safety transition bevel (1px subtle floor edge)
    c.hline(4, 43, 4, asp[3])     # top-left catchlight on sloped rubber ramp
    c.vline(3, 5, 26, asp[3])
    c.hline(4, 43, 27, asp[0])    # flush bottom-right rubber bevel
    c.vline(44, 5, 26, asp[0])

    # Main Padded Slate-Blue EVA Foam Cushion Surface (x=4..43, y=5..26)
    c.rect(4, 5, 43, 26, til[3])
    c.hline(4, 43, 5, til[4])     # crisp 1px top mat edge catchlight
    c.vline(4, 5, 26, til[4])     # crisp 1px left mat edge catchlight
    c.hline(4, 43, 26, til[2])
    c.vline(43, 5, 26, til[2])

    # Subtle low-contrast EVA foam grip texture across the cushion tiles
    for ty in range(7, 25, 2):
        for tx in range(6 + (ty % 4) // 2, 42, 4):
            c.px(tx, ty, blu[2])

    # Interlocking 3x2 Modular Puzzle-Mat Seams (at x=17, x=30, and y=15)
    for sx in (17, 30):
        for y in range(6, 26):
            zx = sx + (1 if (y // 2) % 2 == 0 else 0)
            c.px(zx, y, til[2])
            if y % 4 == 1:
                c.px(zx + 1, y, til[4])
    for x in range(5, 43):
        zy = 15 + (1 if (x // 2) % 2 == 0 else 0)
        c.px(x, zy, til[2])
        if x % 4 == 1:
            c.px(x, zy + 1, til[4])

    # Printed Exercise Alignment Zone Corner Brackets (x=7..40, y=7..24)
    bcol = til[5]
    # Top-left & Top-right brackets
    c.hline(7, 11, 7, bcol)
    c.vline(7, 7, 10, bcol)
    c.hline(36, 40, 7, bcol)
    c.vline(40, 7, 10, bcol)
    # Bottom-left & Bottom-right brackets
    c.hline(7, 11, 24, bcol)
    c.vline(7, 21, 24, bcol)
    c.hline(36, 40, 24, bcol)
    c.vline(40, 21, 24, bcol)

    # Central Zero-G Balance Stance Ring & Crosshair (cx=23.5, cy=15.5)
    for ang_deg in range(0, 360, 10):
        rad = math.radians(ang_deg)
        rx = int(round(23.5 + 6.2 * math.cos(rad)))
        ry = int(round(15.5 + 5.2 * math.sin(rad)))
        c.px(rx, ry, gls[4])
    # Center stance '+' & left/right foot-stance ticks
    c.hline(22, 25, 15, cwh[4])
    c.vline(23, 14, 17, cwh[4])
    c.vline(13, 14, 17, gls[4])
    c.vline(34, 14, 17, gls[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-gym-tread", 2, 2, "Class A", make_gym_tread),
    ("sf-w03-gym-press", 3, 2, "Class A", make_gym_press),
    ("sf-w03-gym-bike", 2, 2, "Class A", make_gym_bike),
    ("sf-w03-gym-rack", 3, 2, "Class A", make_gym_rack),
    ("sf-w03-gym-locker", 3, 3, "Class A", make_gym_locker),
    ("sf-w03-gym-water", 1, 2, "Class A", make_gym_water),
    ("sf-w03-gym-bench", 3, 1, "Class A", make_gym_bench),
    ("sf-w03-gym-mirror", 3, 2, "Class A (hang)", make_gym_mirror),
    ("sf-w03-gym-box", 2, 3, "Class A", make_gym_box),
    ("sf-w03-gym-mat-dc", 3, 2, "Class C (decal)", make_gym_mat_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Citizen Life - Batch sf03_b06 Station Gym, Zero-G Training & Lounge (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
