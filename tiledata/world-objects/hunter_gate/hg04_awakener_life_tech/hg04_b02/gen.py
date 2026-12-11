#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG04 batch hg04_b02.

World: hunter_gate / Category: hg04_awakener_life_tech / Batch: hg04_b02
Title: 마력 발전소·마정석 산업 설비 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            inset = max(0, cut - min(y - y0, y1 - y))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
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
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_hazard_band(c: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    """Draw crisp diagonal industrial safety yellow/dark-steel hazard chevrons."""
    org = R["orange"]
    kur = R["kuro"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            stripe = ((x + y) // 3) % 2 == 0
            c.px(x, y, org[4] if stripe else kur[1])


# ---------------------------------------------------------------------------
# 1. hg-w04-pwr-rct — 64x64 (4x4, Class A)
# 마정석 코어 원자로 유닛 (Armored industrial power reactor housing glowing cyan crystal)
# ---------------------------------------------------------------------------
def make_pwr_rct() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(7, 58, 57, 61, kur[0])

    # Heavy Octagonal Reactor Base Plinth with Hazard Striping (x=6..57, y=47..59)
    c.chamfer_rect(6, 47, 57, 59, 6, kur[0])
    c.chamfer_rect(7, 48, 56, 54, 5, ibu[3])  # 3/4 plinth top deck
    draw_hazard_band(c, 12, 51, 55, 57)
    c.hline(12, 51, 54, kur[0])
    c.hline(12, 51, 58, kur[0])

    # Central Armored Quartz Containment Cylinder (x=16..47, y=17..49)
    c.rect(16, 17, 47, 49, kur[0])
    for x in range(17, 47):
        dx = abs(x - 31.5) / 15.0
        if dx > 0.75:
            col = gls[1]
        elif dx > 0.45:
            col = gls[2] if x > 31 else gls[3]
        else:
            col = gls[3]
        c.vline(x, 18, 48, col)

    # Upper & Lower Copper/Steel Laser Injector Cones inside Chamber
    c.poly([(26, 18), (37, 18), (33, 24), (30, 24)], cha[5])
    c.poly([(30, 42), (33, 42), (37, 48), (26, 48)], cha[4])
    c.vline(31, 24, 42, wht[6])  # vertical excitation beam!
    c.vline(32, 24, 42, gls[6])

    # Radiant Levitating Faceted Cyan Mana Crystal Core in Chamber Center (x=25..38, y=24..41)!
    c.poly([(31, 23), (25, 31), (31, 41), (38, 31)], tel[4])
    c.poly([(31, 23), (25, 31), (31, 33)], gls[6])
    c.poly([(31, 25), (28, 31), (31, 38), (34, 31)], wht[6])
    c.poly([(31, 33), (38, 31), (31, 41)], blu[4])
    # Energy plasma rings orbiting crystal inside glass
    c.hline(20, 43, 32, tel[5])
    c.hline(22, 41, 33, gls[6])

    # Specular glass cylinder reflection highlight on left of chamber
    c.vline(19, 20, 46, gls[5])
    c.vline(20, 22, 44, wht[6])

    # 4 Heavy Armored Vertical Containment Buttress Struts (left x=8..16, mid-L 15..17, mid-R 46..48, right 47..55)
    for sx0, sx1, is_left in ((8, 16, True), (47, 55, False)):
        c.rect(sx0, 15, sx1, 51, kur[0])
        c.rect(sx0 + 1, 16, sx1 - 1, 50, ibu[4] if is_left else ibu[2])
        c.vline(sx0 + 1, 16, 50, stl[5] if is_left else ibu[3])
        # Cooling vents & orange warning clamps on struts
        for vy in (22, 30, 38, 44):
            c.hline(sx0 + 2, sx1 - 2, vy, kur[1])
        c.rect(sx0 + 1, 26, sx1 - 1, 27, org[4] if is_left else org[3])

    # 3/4 Armored Reactor Dome Cap & Radiator Fin Crown (x=10..53, y=4..18)
    c.chamfer_rect(10, 4, 53, 18, 5, kur[0])
    c.chamfer_rect(11, 5, 52, 14, 4, ibu[4])
    c.hline(15, 48, 5, stl[6])
    # Top radiator cooling louvers & central glowing mana pressure cap
    for rx in range(16, 26, 2):
        c.vline(rx, 7, 12, kur[1])
    for rx in range(38, 48, 2):
        c.vline(rx, 7, 12, kur[1])
    c.ellipse(31.5, 9.5, 5, 3, kur[1])
    c.ellipse(31.5, 9.5, 3.5, 2, gls[6])
    c.px(31, 9, wht[6])
    # Heavy bolted collar ring at y=15..18
    c.hline(11, 52, 16, stl[4])
    c.hline(11, 52, 17, kur[2])
    for bx in range(14, 51, 6):
        c.px(bx, 16, stl[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w04-pwr-pip — 64x32 (4x2, Class B)
# 발광 마력 냉각 도관 (Insulated steel conduit pipe with glowing cyan glass flow windows)
# ---------------------------------------------------------------------------
def make_pwr_pip() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow beneath floor cradles
    c.shadow_under(3, 61, 26, 29, kur[0])

    # 3 Heavy Bolted Floor Saddle Supports (x=5..11, 28..35, 52..58, y=21..28)
    for sx0, sx1 in ((5, 11), (28, 35), (52, 58)):
        c.rect(sx0, 21, sx1, 28, kur[0])
        c.rect(sx0 + 1, 22, sx1 - 1, 27, ibu[2])
        c.hline(sx0 - 1, sx1 + 1, 27, kur[1])
        c.px(sx0, 27, stl[5])
        c.px(sx1, 27, stl[4])

    # Main 3/4 Cylindrical Insulated Steel Conduit Pipe (x=2..61, y=8..23)
    for y in range(8, 24):
        rel = y - 8
        if rel in (0, 15):
            col = kur[0]
        elif rel in (1, 2):
            col = stl[5]   # top-left sunlit cylindrical crown!
        elif rel == 3:
            col = stl[6]   # specular ridge
        elif rel <= 7:
            col = ibu[4]
        elif rel <= 11:
            col = ibu[3]
        elif rel <= 13:
            col = ibu[2]
        else:
            col = kur[1]
        c.hline(2, 61, y, col)

    # Twin Reinforced Cyan Mana Flow Sight-Glass Windows (x=12..26 and x=37..51, y=10..21)!
    for wx0, wx1 in ((12, 26), (37, 51)):
        c.frame(wx0 - 1, 10, wx1 + 1, 21, kur[0])
        for y in range(11, 21):
            if y in (11, 20):
                fcol = blu[3]
            elif y in (12, 13):
                fcol = gls[6]
            elif y == 14:
                fcol = wht[6]  # bright pressurized mana stream core + specular reflection
            elif y <= 17:
                fcol = tel[5]
            else:
                fcol = tel[3]
            c.hline(wx0, wx1, y, fcol)
        # Flow bubbles / plasma pulses inside window
        for bx in range(wx0 + 2, wx1 - 1, 4):
            c.px(bx, 16, wht[6])
            c.px(bx + 1, 15, gls[6])

    # Heavy Bolted Flange Collars & Hazard Stripes at ends and center (x=3..8, 29..34, 55..60)
    for fx0, fx1 in ((3, 7), (29, 34), (56, 60)):
        c.rect(fx0, 6, fx1, 25, kur[0])
        c.rect(fx0 + 1, 7, fx1 - 1, 24, ibu[4])
        c.hline(fx0 + 1, fx1 - 1, 8, stl[6])
        for by in (10, 15, 21):
            c.px(fx0 + 1, by, kur[1])
            c.px(fx1 - 1, by, stl[5])
    # Safety amber bands flanking center flange
    c.vline(9, 9, 22, org[4])
    c.vline(54, 9, 22, org[4])

    # Top-mounted pressure dial gauge + shutoff handwheel above center flange (x=29..34, y=1..7)
    c.vline(31, 4, 6, stl[4])
    c.ellipse(31, 3, 2.5, 2.5, kur[0])
    c.rect(30, 2, 32, 4, wht[5])
    c.px(31, 3, R["red"][3])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w04-pwr-bat — 48x48 (3x3, Class A)
# 대용량 마력 축전지 뱅크 (Modular bank of dark-gray high-output mana cells with charge bars)
# ---------------------------------------------------------------------------
def make_pwr_bat() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    cha = R["cha"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 43, 46, kur[0])

    # 3/4 Modular Battery Rack Top Busbar Deck (x=4..43, y=4..13 — 10px visible top!)
    c.chamfer_rect(4, 4, 43, 13, 2, kur[0])
    c.rect(5, 5, 42, 11, ibu[3])
    c.hline(5, 41, 5, ibu[5])
    c.hline(5, 42, 12, kur[2])
    # Heavy insulated copper busbar bridges interconnecting the 3 battery cells on top!
    c.hline(10, 37, 7, cha[6])
    c.hline(10, 37, 9, org[4])
    for tx in (11, 23, 35):
        c.rect(tx, 6, tx + 2, 10, stl[5])
        c.px(tx + 1, 8, gls[6])

    # Front Elevation: 3 High-Output Mana Cell Blades (x=4..43, y=14..44)
    c.rect(4, 14, 43, 44, kur[0])
    bays = [(6, 16, 6), (19, 29, 5), (32, 41, 6)]  # (x0, x1, lit_segments)
    for bx0, bx1, lit_n in bays:
        c.rect(bx0, 15, bx1, 41, kur[2])
        c.hline(bx0, bx1, 15, ibu[4])
        c.vline(bx0, 15, 41, ibu[3])

        # Mini digital telemetry window at top of blade (y=17..19)
        c.rect(bx0 + 2, 17, bx1 - 2, 19, gls[1])
        c.hline(bx0 + 3, bx1 - 3, 18, tel[5])

        # 6-Segment Glowing Cyan Charge Bar Meter (y=21..33)
        c.rect(bx0 + 2, 21, bx0 + 5, 34, kur[0])
        for seg in range(6):
            sy = 32 - seg * 2
            if seg < lit_n:
                scol = wht[6] if seg == lit_n - 1 else (gls[6] if seg >= 3 else tel[4])
            else:
                scol = kur[1]
            c.hline(bx0 + 3, bx0 + 4, sy, scol)

        # Heavy pull-down breaker latch & cooling slots on right of blade
        c.rect(bx1 - 3, 22, bx1 - 2, 26, org[4])
        for vy in range(29, 39, 2):
            c.hline(bx0 + 2, bx1 - 2, vy, kur[1])

    # Hazard kickplate strip along base (y=42..43)
    draw_hazard_band(c, 6, 41, 42, 43)

    return c


# ---------------------------------------------------------------------------
# 4. hg-w04-pwr-cut — 48x48 (3x3, Class A)
# 자동 마정석 정밀 절단기 (Enclosed laser crystal-cutting machine with glowing blue work bay)
# ---------------------------------------------------------------------------
def make_pwr_cut() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 43, 46, kur[0])

    # 3/4 Clean-Industrial CNC Hood Roof Plane (x=4..43, y=5..13 — 9px visible top!)
    c.chamfer_rect(4, 5, 43, 13, 2, kur[0])
    c.rect(5, 6, 42, 11, cwh[3])
    c.hline(6, 41, 6, cwh[5])
    c.hline(5, 42, 12, stl[3])
    # Top exhaust manifold + glowing cyan status stack-light beacon (x=8..10, y=1..6)
    c.rect(18, 7, 30, 10, ibu[3])
    c.rect(8, 2, 10, 6, kur[0])
    c.px(9, 2, tel[5])
    c.px(9, 3, wht[6])
    c.px(9, 4, org[4])

    # Upper Enclosure & Right CNC Control Column (x=4..43, y=13..31)
    c.rect(4, 13, 43, 44, kur[0])
    c.rect(5, 14, 33, 30, cwh[2])
    c.rect(34, 14, 42, 43, ibu[3])  # side operator column

    # Armored Tinted Laser-Bay Window (x=7..31, y=15..28)
    c.frame(7, 15, 31, 28, kur[0])
    c.rect(8, 16, 30, 27, gls[1])
    # Overhead laser optics carriage inside bay (x=17..21, y=16..18)
    c.rect(17, 16, 21, 18, stl[5])
    # Pin-sharp Vertical Cyan-White Laser Cutting Beam + Sparks!
    c.vline(19, 19, 23, wht[6])
    c.px(18, 22, gls[6])
    c.px(20, 21, tel[5])
    # Raw Glowing Sapphire-Cyan Mana Crystal clamped on rotary chuck bed (y=22..27)
    c.poly([(19, 21), (14, 25), (19, 26), (24, 25)], blu[4])
    c.poly([(19, 21), (15, 25), (19, 25)], gls[6])
    c.px(19, 23, wht[6])  # white-hot laser focal point!
    c.rect(11, 26, 27, 27, stl[3])  # rotary vise bed

    # Side CNC Touchscreen & E-Stop Button (x=35..41, y=16..29)
    c.rect(35, 16, 41, 22, kur[0])
    c.rect(36, 17, 40, 21, gls[4])
    c.hline(37, 39, 18, wht[6])
    c.hline(37, 39, 20, tel[5])
    c.px(37, 25, R["red"][4])       # red E-stop button
    c.px(39, 25, tel[5])            # green/cyan cycle start

    # Lower Steel Chip-Drawer Base Cabinet (x=5..33, y=31..43)
    c.hline(5, 33, 31, kur[0])
    c.rect(5, 32, 33, 43, ibu[2])
    c.rect(7, 34, 18, 41, kur[2])
    c.rect(20, 34, 31, 41, kur[2])
    c.hline(10, 15, 36, stl[5])
    c.hline(23, 28, 36, stl[5])
    c.hline(5, 42, 43, org[4])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w04-pwr-con — 64x32 (4x2, Class B)
# 마력 전력 분배 제어반 (Industrial steel control console with cyan power-grid readouts)
# ---------------------------------------------------------------------------
def make_pwr_con() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 60, 28, 30, kur[0])

    # Raised Rear Telemetry Hood + 3/4 Top Bevel (x=5..58, y=3..13)
    c.chamfer_rect(5, 3, 58, 13, 2, kur[0])
    c.rect(6, 4, 57, 6, ibu[4])     # 3/4 top cap of telemetry hood
    c.hline(7, 56, 4, stl[5])
    c.rect(6, 7, 57, 12, kur[1])

    # 3 Bright Cyan Power-Grid Readout Screens across Upper Hood (y=7..12)
    for sx0, sx1, mode in [(8, 22, 0), (25, 38, 1), (41, 55, 2)]:
        c.rect(sx0, 7, sx1, 12, gls[1])
        if mode == 0:  # Sine/grid load waveform
            for dx in range(1, sx1 - sx0):
                wy = 9 + (1 if (dx // 2) % 2 == 0 else 0)
                c.px(sx0 + dx, wy, gls[6])
        elif mode == 1:  # Core node distribution diagram
            c.hline(sx0 + 2, sx1 - 2, 9, tel[4])
            c.rect(sx0 + 5, 8, sx0 + 8, 11, gls[6])
            c.px(sx0 + 6, 9, wht[6])
        else:  # 4 Vertical phase output bars
            for bx, bh in [(sx0 + 2, 3), (sx0 + 5, 4), (sx0 + 8, 4), (sx0 + 11, 2)]:
                c.rect(bx, 12 - bh, bx + 1, 11, tel[5] if bh < 4 else gls[6])

    # Angled 3/4 Operator Switchboard Deck (x=3..60, y=13..19 — 7px sloped control surface!)
    c.poly([(5, 13), (58, 13), (60, 19), (3, 19)], kur[0])
    c.poly([(6, 14), (57, 14), (59, 18), (4, 18)], ibu[3])
    # Tactile illuminated switches, rotary dials & emergency stop across deck
    for kx in range(8, 24, 3):
        c.px(kx, 15, tel[5])
        c.px(kx, 17, stl[6])
    for dx in (28, 33, 38):
        c.rect(dx, 15, dx + 2, 17, kur[1])
        c.px(dx + 1, 16, gls[6])
    # Red mushroom E-stop & yellow keylock on right of deck
    c.rect(46, 15, 48, 17, red[4])
    c.px(46, 15, red[5])
    c.rect(52, 15, 54, 17, org[4])

    # Lower Industrial Steel Cabinet Base (x=4..59, y=20..29)
    c.rect(4, 20, 59, 29, kur[0])
    c.rect(5, 20, 58, 27, ibu[2])
    c.hline(4, 59, 19, stl[5])      # bright front bullnose edge of control desk!
    for px0, px1 in ((7, 22), (25, 38), (41, 56)):
        c.frame(px0, 21, px1, 26, kur[1])
        c.hline(px0 + 3, px1 - 3, 23, kur[1])
        c.hline(px0 + 3, px1 - 3, 25, kur[1])
    draw_hazard_band(c, 5, 58, 28, 28)

    return c


# ---------------------------------------------------------------------------
# 6. hg-w04-pwr-cyl — 48x48 (3x3, Class A)
# 고압 마력 유체 저장 탱크 (Tall reinforced blue-and-steel vertical pressure cylinder)
# ---------------------------------------------------------------------------
def make_pwr_cyl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    blu = R["blue"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(8, 41, 42, 46, kur[0])

    # Bolted Steel Skid Platform & 4 Tank Legs (x=8..39, y=38..44)
    c.chamfer_rect(8, 39, 39, 44, 2, kur[0])
    c.chamfer_rect(9, 40, 38, 42, 2, ibu[3])
    draw_hazard_band(c, 11, 36, 43, 43)

    # Side Feeder Pipe & Shutoff Valve on Left (x=5..11, y=18..39)
    c.rect(5, 19, 8, 39, kur[0])
    c.vline(6, 20, 38, stl[5])
    c.vline(7, 20, 38, ibu[3])
    c.hline(8, 12, 20, stl[4])
    # Red valve handwheel at (x=4..8, y=26..30)
    c.ellipse(6, 28, 2.5, 2.5, red[2])
    c.ellipse(6, 28, 1.5, 1.5, red[4])

    # Main Reinforced Vertical Pressure Cylinder Body (x=12..36, y=9..39)
    for y in range(9, 40):
        for x in range(12, 37):
            rel = x - 12
            if x in (12, 36):
                col = kur[0]
            elif rel <= 3:
                col = til[4]
            elif rel <= 7:
                col = blu[4]  # top-left lit blue cylinder highlight!
            elif rel <= 14:
                col = blu[3]
            elif rel <= 19:
                col = blu[2]
            else:
                col = blu[1]
            c.px(x, y, col)

    # 3/4 Domed Brushed-Steel Pressure Head at Top (center=(24, 9), rx=12, ry=5)
    c.ellipse(24, 9, 12, 5, kur[0])
    c.ellipse(24, 9, 11, 4, ibu[4])
    c.ellipse(22, 8, 6, 2, stl[6])
    # Top pressure relief valve turret
    c.rect(22, 2, 26, 6, kur[0])
    c.rect(23, 3, 25, 5, org[4])

    # Three Heavy Brushed-Steel Reinforcing Straps around Cylinder
    for hy in (14, 25, 35):
        c.hline(12, 36, hy, kur[0])
        for x in range(13, 36):
            hcol = stl[6] if x < 20 else (ibu[4] if x < 29 else ibu[2])
            c.px(x, hy + 1, hcol)
        c.hline(12, 36, hy + 2, kur[0])

    # Vertical Armored Glowing Cyan Fluid Sight-Gauge (x=21..24, y=17..34)
    c.rect(21, 17, 24, 34, kur[0])
    c.vline(22, 18, 33, wht[6])
    c.vline(23, 18, 33, tel[5])
    c.hline(22, 23, 18, gls[2])  # meniscus headroom at very top

    # Round Analog Pressure Dial Gauge on Upper-Right Front (cx=30, cy=20)
    c.ellipse(30, 20, 3.2, 3.2, kur[0])
    c.ellipse(30, 20, 2.2, 2.2, wht[6])
    c.line(30, 20, 31, 19, red[3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w04-pwr-crn — 64x48 (4x3, Class A)
# 공장 천장 호이스트 갠트리 (Yellow-and-dark-steel industrial gantry lifting glowing core)
# ---------------------------------------------------------------------------
def make_pwr_crn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow under twin gantry legs & center floor cradle
    c.shadow_under(3, 16, 43, 46, kur[0])
    c.shadow_under(48, 61, 43, 46, kur[0])
    c.shadow_under(23, 41, 42, 45, kur[0])

    # Twin Heavy Dark-Steel A-Frame / I-Beam Gantry Legs (left x=4..13, right x=50..59, y=11..44)
    for lx0, lx1, is_left in ((4, 13, True), (50, 59, False)):
        c.rect(lx0 + 2, 11, lx1 - 2, 42, kur[0])
        c.rect(lx0 + 3, 12, lx1 - 3, 41, ibu[3] if is_left else ibu[2])
        c.vline(lx0 + 3, 12, 41, stl[5] if is_left else ibu[4])
        # Diagonal gusset braces at top knee & bolted floor footplate
        if is_left:
            c.line(12, 18, 17, 12, org[4])
            c.line(12, 19, 18, 12, kur[0])
        else:
            c.line(51, 18, 46, 12, org[3])
            c.line(51, 19, 45, 12, kur[0])
        c.rect(lx0, 41, lx1, 44, kur[0])
        draw_hazard_band(c, lx0 + 1, lx1 - 1, 42, 43)

    # High Overhead 3/4 Safety-Yellow Box-Girder Bridge Beam (x=3..60, y=3..12)
    c.rect(3, 3, 60, 12, kur[0])
    c.rect(4, 4, 59, 6, cha[7])      # sunlit 3/4 top flange of yellow I-beam!
    c.hline(4, 59, 7, org[4])
    # Front girder web with safety hazard chevrons & bolted splice plates
    c.rect(4, 8, 59, 11, org[4])
    draw_hazard_band(c, 6, 18, 8, 10)
    draw_hazard_band(c, 45, 57, 8, 10)

    # Motorized Hoist Winch Trolley straddling Center of Bridge Beam (x=25..38, y=5..16)
    c.rect(25, 5, 38, 16, kur[0])
    c.rect(26, 6, 37, 15, ibu[3])
    c.hline(26, 37, 6, stl[5])
    c.rect(28, 9, 35, 13, kur[1])    # winch drum
    c.px(36, 8, tel[5])

    # Twin Taut Steel Hoist Cables + Heavy Claw Grapple Lifting a Radiant Cyan Mana Core!
    c.vline(29, 16, 23, stl[5])
    c.vline(34, 16, 23, stl[4])
    # Spreader bar & 3-prong industrial grapple claw (x=24..39, y=22..31)
    c.rect(26, 22, 37, 24, org[4])
    c.frame(26, 22, 37, 24, kur[0])
    c.line(26, 24, 24, 29, stl[5])
    c.line(24, 29, 27, 33, stl[5])
    c.line(37, 24, 39, 29, ibu[3])
    c.line(39, 29, 36, 33, ibu[3])

    # Suspended Glowing Hexagonal Mana Crystal Core (x=27..36, y=25..36)
    c.poly([(31, 24), (27, 29), (31, 36), (36, 29)], tel[4])
    c.poly([(31, 24), (27, 29), (31, 31)], gls[6])
    c.rect(30, 28, 32, 31, wht[6])
    c.poly([(31, 31), (36, 29), (31, 36)], blu[4])

    # Low Steel Receiving Cradle Pad directly on floor below core (x=24..39, y=39..43)
    c.chamfer_rect(24, 39, 39, 43, 2, kur[0])
    c.rect(26, 40, 37, 42, ibu[2])
    c.ellipse(31.5, 41, 4, 1, tel[4])  # cyan downward light cast onto cradle!

    return c


# ---------------------------------------------------------------------------
# 8. hg-w04-pwr-col — 32x48 (2x3, Class A)
# 고전압 마력 축전기 코일 (Copper-and-steel industrial tesla coil pulsing with cyan arcs)
# ---------------------------------------------------------------------------
def make_pwr_col() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 28, 42, 46, kur[0])

    # Octagonal Transformer Base Unit (x=5..26, y=34..44)
    c.chamfer_rect(5, 34, 26, 44, 3, kur[0])
    c.chamfer_rect(6, 35, 25, 38, 2, ibu[4])  # 3/4 transformer top deck
    c.rect(6, 39, 25, 43, kur[2])
    draw_hazard_band(c, 8, 23, 41, 42)
    # Twin side grounding terminals rising from base (x=6, x=25, y=22..35)
    for gx in (6, 25):
        c.vline(gx, 22, 35, stl[4] if gx < 16 else ibu[3])
        c.rect(gx - 1, 20, gx + 1, 22, stl[6])

    # Stacked Copper Induction Windings & Ceramic Insulator Ribs (x=10..21, y=14..35)
    c.rect(10, 14, 21, 35, kur[0])
    for y in range(15, 35):
        if y % 3 == 0:
            # Dark ceramic insulator spacer groove
            c.hline(11, 20, y, kur[1])
        else:
            # Gleaming wound copper coil turn!
            for x in range(11, 21):
                if x <= 13:
                    col = cha[7]
                elif x <= 16:
                    col = org[4]
                elif x <= 18:
                    col = cha[5]
                else:
                    col = cha[3]
                c.px(x, y, col)

    # 3/4 Brushed-Chrome Corona Toroid Ring at Apex (center=(15.5, 9), rx=9.5, ry=4.5)
    c.ellipse(15.5, 9, 9.5, 4.5, kur[0])
    c.ellipse(15.5, 8.8, 8.5, 3.6, stl[4])
    c.ellipse(14.0, 7.6, 5.5, 2.0, stl[6])
    c.hline(11, 16, 7, wht[6])
    # Central emitter dome inside toroid
    c.ellipse(15.5, 8.8, 3.5, 1.5, kur[2])
    c.rect(14, 7, 17, 9, gls[6])
    c.px(15, 8, wht[6])

    # Jagged Cyan-White Mana Lightning Arcs jumping from Toroid to Grounding Terminals!
    left_arc = [(8, 11), (4, 14), (7, 17), (5, 20)]
    right_arc = [(23, 11), (27, 14), (24, 17), (26, 20)]
    for arc in (left_arc, right_arc):
        for i in range(len(arc) - 1):
            c.line(arc[i][0], arc[i][1], arc[i + 1][0], arc[i + 1][1], gls[6])
        c.px(arc[1][0], arc[1][1], wht[6])
        c.px(arc[2][0], arc[2][1], tel[5])

    # Crown plasma spark above toroid
    c.line(15, 5, 13, 2, tel[5])
    c.line(16, 5, 19, 3, gls[6])
    c.px(15, 4, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w04-pwr-shw — 32x48 (2x3, Class A)
# 산업용 비상 안전 샤워기 (Bright yellow emergency chemical-mana eyewash & shower station)
# ---------------------------------------------------------------------------
def make_pwr_shw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    org = R["orange"]
    cha = R["cha"]
    grn = R["green"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow + safety drain floor plate (x=5..26, y=39..45)
    c.shadow_under(6, 27, 43, 46, kur[0])
    c.chamfer_rect(5, 39, 26, 44, 2, kur[0])
    c.chamfer_rect(6, 40, 25, 43, 1, ibu[2])
    for gx in range(9, 23, 3):
        c.hline(gx, gx + 1, 41, kur[1])
    c.rect(9, 41, 13, 43, org[4])  # standpipe floor flange

    # High-Vis Safety Yellow Vertical Standpipe (x=10..12, y=6..41)
    c.vline(10, 6, 41, cha[7])
    c.vline(11, 6, 41, org[4])
    c.vline(12, 6, 41, org[2])

    # Green/White Emergency Safety Cross Signboard mounted on Standpipe (x=13..20, y=14..21)
    c.rect(13, 14, 20, 21, kur[0])
    c.rect(14, 15, 19, 20, grn[3])
    c.hline(15, 18, 17, wht[6])
    c.hline(15, 18, 18, wht[6])
    c.vline(16, 16, 19, wht[6])
    c.vline(17, 16, 19, wht[6])

    # Overhanging Top Deluge Shower Arm & Bell Hood (x=10..24, y=4..12)
    c.hline(11, 21, 5, cha[7])
    c.hline(11, 21, 6, org[4])
    # Flared yellow deluge shower bell hood at (cx=20, y=7..12)
    c.poly([(18, 7), (22, 7), (25, 11), (15, 11)], org[4])
    c.line(18, 7, 15, 11, cha[7])
    c.hline(15, 25, 12, kur[0])
    c.hline(16, 24, 11, stl[5])  # perforated chrome diffuser plate

    # Hanging Triangular Pull-Rod Handle on Left of Shower Head (x=6..8, y=7..19)
    c.hline(7, 10, 7, stl[5])
    c.vline(7, 7, 16, stl[5])
    c.poly([(5, 16), (9, 16), (7, 19)], stl[6])
    c.px(7, 17, kur[0])

    # Waist-High 3/4 Round Eyewash Basin + Twin Spray Nozzles + Push Paddle (x=12..25, y=25..33)
    c.hline(12, 16, 29, org[4])  # horizontal support bracket
    c.ellipse(19.5, 28, 6, 3.5, kur[0])
    c.ellipse(19.5, 27.5, 5, 2.8, org[4])
    c.ellipse(19.5, 27.2, 3.8, 1.8, stl[3])
    # Twin chrome eyewash aerator caps inside basin
    c.px(18, 27, wht[6])
    c.px(21, 27, wht[6])
    c.px(19, 27, tel[5])
    # Push-to-activate paddle flag on right of bowl
    c.rect(25, 26, 27, 29, org[5])
    # Drain trap pipe looping back to main standpipe
    c.vline(19, 31, 34, stl[4])
    c.hline(12, 19, 34, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w04-pwr-grd — 48x32 (3x2, Class D, decal=True)
# 발전소 안전 구역 바닥 격자 (Flat dark industrial safety-grid floor plate decal)
# ---------------------------------------------------------------------------
def make_pwr_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    pav = R["pavement"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]

    # Flat walkable industrial floor grating plate (x=2..45, y=3..28) — ZERO drop shadow!
    c.chamfer_rect(2, 3, 45, 28, 2, asp[0])
    c.chamfer_rect(3, 4, 44, 27, 2, tar[2])

    # Calm low-contrast weathered amber-ochre hazard chevron border (2px wide around outer plate)
    for y in range(4, 28):
        for x in range(3, 45):
            if y in (4, 5, 26, 27) or x in (3, 4, 43, 44):
                stripe = ((x + y) // 3) % 2 == 0
                c.px(x, y, cha[3] if stripe else tar[0])

    # Inner recessed steel grate bezel & sub-floor mana conduit trench!
    c.frame(6, 7, 41, 24, asp[0])

    # Sub-grate dark trench with faint glowing cyan coolant pipe running horizontally beneath grating
    for y in range(8, 24):
        for x in range(7, 41):
            # Underlying sub-floor mana conduit glow around y=15..16
            under_pipe = 14 <= y <= 17
            # Perforated steel grating mesh bars (every 3px X, every 3px Y)
            is_bar = (x % 3 == 1) or (y % 3 == 1)
            if is_bar:
                c.px(x, y, tar[3] if (x + y) % 4 != 0 else pav[2])
            else:
                if under_pipe:
                    c.px(x, y, tel[2] if y in (15, 16) else gls[2])
                else:
                    c.px(x, y, asp[0])

    # Central steel seam divider bar & 4 corner flush bolts
    c.vline(23, 7, 24, tar[4])
    c.vline(24, 7, 24, tar[1])
    for bx, by in [(7, 8), (40, 8), (7, 23), (40, 23)]:
        c.px(bx, by, pav[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w04-pwr-rct", 4, 4, "Class A", make_pwr_rct),
    ("hg-w04-pwr-pip", 4, 2, "Class B", make_pwr_pip),
    ("hg-w04-pwr-bat", 3, 3, "Class A", make_pwr_bat),
    ("hg-w04-pwr-cut", 3, 3, "Class A", make_pwr_cut),
    ("hg-w04-pwr-con", 4, 2, "Class B", make_pwr_con),
    ("hg-w04-pwr-cyl", 3, 3, "Class A", make_pwr_cyl),
    ("hg-w04-pwr-crn", 4, 3, "Class A", make_pwr_crn),
    ("hg-w04-pwr-col", 2, 3, "Class A", make_pwr_col),
    ("hg-w04-pwr-shw", 2, 3, "Class A", make_pwr_shw),
    ("hg-w04-pwr-grd", 3, 2, "Class D (decal)", make_pwr_grd),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG04 Awakener Life & Tech - Batch hg04_b02 Mana-Crystal Power Plant & Industrial Tech (4x QA + 1x)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 20),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
