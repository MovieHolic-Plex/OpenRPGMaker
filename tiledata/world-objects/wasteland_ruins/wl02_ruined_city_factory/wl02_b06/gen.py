#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b06.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b06
Title: 폐항구·좌초 화물선·컨테이너 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional daylight)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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


# ---------------------------------------------------------------------------
# 1. wl-w02-prt-cnt — 64x48px (4x3, Class A)
# 기울어진 녹슨 화물 컨테이너 — Corrugated rusted red shipping container with open steel doors.
# ---------------------------------------------------------------------------
def make_prt_cnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    crm = R["cream"]
    wod = R["wood"]
    flw = R["floorwood"]

    # Ground contact shadow + concrete rubble blocks propping left end slightly higher
    c.ellipse(32.0, 43.2, 29.5, 3.2, ink[0])
    c.rect(5, 42, 58, 45, ink[0])
    # Crushed concrete dock blocks under left side
    c.rect(5, 39, 13, 43, con[0])
    c.rect(6, 39, 12, 42, con[2])
    c.hline(6, 11, 39, con[4])

    # Slight 3/4 tilt: left end sits 3px higher than right end (x=4..48 main box, x=48..60 open doors)
    def y_off(x: int) -> int:
        return (x - 4) // 15  # 0..3 px downward sag toward right

    # --- 3/4 Top Roof Plane (x=4..48, height ~13px) ---
    for x in range(4, 49):
        yo = y_off(x)
        yt = 4 + yo
        yb = 16 + yo
        c.px(x, yt, mpl[0])
        c.px(x, yb, mpl[0])
        rib = (x - 4) % 4
        for y in range(yt + 1, yb):
            if x in (4, 5, 47, 48) or y in (yt + 1, yb - 1):
                col = mpl[3] if y == yt + 1 else mpl[2]
            else:
                if rib == 0:
                    col = red[4]
                elif rib == 1:
                    col = red[3]
                elif rib == 2:
                    col = mpl[3]
                else:
                    col = mpl[2]
            c.px(x, y, col)

    # Heavy rusty corrosion patches & standing dark rainwater dent on roof plane
    c.ellipse(21.0, 11.0, 6.5, 2.8, cha[3])
    c.ellipse(20.5, 11.0, 4.2, 1.8, aka[4])
    c.ellipse(36.0, 12.5, 5.0, 2.2, cha[2])
    c.ellipse(36.0, 12.5, 3.0, 1.2, kur[1])  # dark dented puddle

    # ISO Corner Twist-Lock Castings (steel/rust blocks at 4 visible corners)
    for cx0, cy0 in ((4, 4), (4, 15), (46, 7), (46, 18)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, stl[0])
        c.px(cx0 + 1, cy0 + 1, stl[4])
        c.px(cx0, cy0 + 1, cha[4])

    # --- Front Vertical Corrugated Wall (x=4..48, height 23px below roof) ---
    for x in range(4, 49):
        yo = y_off(x)
        yt = 17 + yo
        yb = 39 + yo
        c.px(x, yt, red[4])  # crisp 3/4 top-front rim catchlight
        c.px(x, yb, mpl[0])  # bottom steel sill outline
        c.px(x, yb - 1, cha[2])  # rusted bottom rail
        rib = (x - 4) % 4
        for y in range(yt + 1, yb - 1):
            if x in (4, 5):
                col = red[3] if x == 4 else mpl[2]
            elif x in (47, 48):
                col = mpl[1]
            else:
                grad = 0 if y < yt + 9 else (1 if y < yt + 16 else 2)
                if rib == 0:
                    col = [red[3], mpl[4], mpl[3]][grad]
                elif rib == 1:
                    col = [red[2], mpl[3], mpl[2]][grad]
                elif rib == 2:
                    col = [mpl[2], mpl[1], mpl[1]][grad]
                else:
                    col = [mpl[3], mpl[2], cha[2]][grad]
            c.px(x, y, col)

    # Diagonal dent & heavy flaking orange-brown rust streaks on front wall
    c.poly([(16, 23), (26, 25), (28, 37), (14, 36)], cha[2])
    c.poly([(18, 25), (25, 27), (26, 35), (17, 34)], cha[4])
    c.line(18, 22, 24, 34, kur[1])  # deep dent crease
    c.line(19, 22, 25, 34, aka[5])
    for rx, ry0, rlen in ((10, 19, 8), (32, 20, 11), (35, 22, 9), (41, 21, 13)):
        c.vline(rx, ry0, ry0 + rlen, cha[3])
        c.vline(rx + 1, ry0 + 2, ry0 + rlen - 1, aka[4])

    # Faded white shipping stencil code ("WL-06" / ISO bars) on upper-left front panel
    for sx in (9, 11, 13, 16, 17, 20, 22):
        c.vline(sx, 21, 24, crm[3])
    c.hline(16, 18, 24, crm[2])
    c.hline(29, 38, 23, crm[2])
    c.hline(29, 35, 25, crm[1])

    # --- Open Right-End Cargo Cavity & Swung-Out Steel Doors (x=48..61, y=7..43) ---
    # Back door swung back-right (x=49..58, y=5..26)
    c.poly([(49, 8), (58, 5), (58, 26), (49, 29)], stl[0])
    c.poly([(50, 9), (57, 6), (57, 25), (50, 28)], mpl[2])
    c.vline(53, 7, 26, stl[3])
    c.vline(56, 6, 25, stl[4])

    # Dark hollow container interior mouth (x=48..54, y=9..41)
    c.poly([(48, 9), (54, 11), (54, 39), (48, 42)], kur[0])
    c.poly([(49, 11), (53, 12), (53, 38), (49, 40)], ink[0])
    # Rusty container wooden floor & spilled wooden crate inside cavity
    c.poly([(49, 36), (54, 35), (56, 39), (49, 41)], wod[2])
    c.rect(50, 31, 55, 38, wod[0])
    c.rect(51, 32, 54, 37, flw[3])
    c.hline(51, 54, 32, flw[4])
    c.line(51, 33, 54, 36, wod[2])

    # Foreground right door swung forward-right (x=53..60, y=15..44) with twin steel locking rods
    c.poly([(53, 15), (60, 19), (60, 44), (53, 40)], stl[0])
    c.poly([(54, 16), (59, 19), (59, 43), (54, 39)], red[2])
    c.vline(55, 17, 40, red[3])
    c.vline(57, 18, 42, cha[3])
    # Twin galvanized vertical locking bars & latch handles
    c.vline(56, 17, 42, stl[4])
    c.vline(58, 19, 43, stl[3])
    c.hline(55, 58, 31, stl[5])  # cam-lock handle

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-prt-bol — 32x32px (2x2, Class C)
# 부식된 부두 계선주 — Thick rusted iron dock bollard wrapped in frayed mooring rope.
# ---------------------------------------------------------------------------
def make_prt_bol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16.0, 26.5, 12.5, 3.2, ink[0])
    c.ellipse(18.5, 27.5, 9.0, 2.0, ink[0])

    # Heavy bolted cast-iron dock base flange (3/4 bevel plate: x=4..26, y=20..27)
    c.poly([(6, 20), (24, 20), (26, 24), (26, 26), (4, 26), (4, 24)], kur[0])
    c.poly([(7, 21), (23, 21), (25, 24), (5, 24)], stl[2])  # 3/4 top flange face
    c.hline(7, 23, 21, stl[4])  # top-left bevel catchlight
    c.hline(5, 25, 25, kur[2])  # front vertical plate thickness
    # Rust crust on flange + 4 corner anchor bolts
    c.rect(8, 22, 12, 24, cha[3])
    c.rect(19, 22, 22, 24, cha[2])
    for bx, by in ((7, 22), (23, 22), (6, 24), (24, 24)):
        c.px(bx, by, stl[5])
        c.px(bx, by + 1, kur[1])

    # Thick squat iron bollard column (x=10..20, y=9..23)
    for y in range(9, 24):
        c.px(10, y, kur[0])
        c.px(20, y, kur[0])
        for x in range(11, 20):
            if x <= 12:
                col = stl[3]
            elif x <= 14:
                col = stl[4]
            elif x <= 17:
                col = kur[3]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Heavy orange-brown marine rust pitting on iron shaft
    c.rect(12, 10, 15, 13, cha[4])
    c.px(13, 11, aka[5])
    c.rect(16, 11, 18, 14, cha[2])

    # Side mooring horns (T-bollard ears jutting left & right at y=9..12)
    c.rect(6, 9, 10, 12, kur[0])
    c.rect(7, 9, 9, 11, stl[4])
    c.hline(7, 9, 9, stl[5])
    c.px(8, 11, cha[4])
    c.rect(20, 9, 24, 12, kur[0])
    c.rect(21, 9, 23, 11, cha[3])
    c.hline(21, 23, 9, aka[5])

    # 3/4 Rounded Mushroom Cap Top Plane of Bollard (cx=15, cy=7.5)
    c.ellipse(15.0, 7.8, 6.2, 3.0, kur[0])
    c.ellipse(15.0, 7.5, 5.2, 2.2, stl[3])
    c.ellipse(14.3, 7.0, 3.5, 1.4, stl[5])
    # Rust patch eating across right half of cap top
    c.ellipse(17.2, 7.8, 2.6, 1.3, cha[4])
    c.px(17, 7, aka[5])

    # --- 3 Thick Coils of Frayed Hemp Mooring Rope Wrapped Around Post (y=13..21) ---
    for row_idx, ry in enumerate((13, 16, 19)):
        c.rect(8, ry, 22, ry + 2, cha[1])
        for rx in range(9, 22):
            twist = (rx + row_idx) % 3
            if rx < 12:
                rcol = yel[4] if twist != 0 else cha[5]
            elif rx < 18:
                rcol = yel[3] if twist == 1 else cha[6]
            else:
                rcol = cha[4] if twist != 0 else cha[2]
            c.px(rx, ry + 1, rcol)
        c.hline(9, 17, ry, yel[4])  # top strand catchlight

    # Trailing unraveled rope tail snaking across base flange onto ground (bottom-right)
    c.line(20, 20, 26, 25, cha[1])
    c.line(20, 21, 27, 26, cha[1])
    c.line(20, 20, 26, 26, yel[3])
    c.px(23, 23, yel[4])
    c.px(25, 25, cha[6])
    # Frayed splayed hemp fibers at rope tip (x=26..29, y=25..28)
    for fx, fy, fcol in ((27, 25, yel[4]), (28, 26, cha[6]), (27, 27, yel[3]), (29, 27, cha[5]), (26, 28, yel[2])):
        c.px(fx, fy, fcol)
    # Barnacle flecks on concrete dock corner
    c.px(5, 25, con[5])
    c.px(6, 25, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-prt-wnc — 48x32px (3x2, Class B)
# 고장난 항구 윈치 기계 — Heavy steel dockside cable winch drum covered in orange rust.
# ---------------------------------------------------------------------------
def make_prt_wnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(24.0, 27.0, 21.5, 3.0, ink[0])
    c.rect(4, 25, 43, 28, ink[0])

    # Heavy bolted steel H-frame dock bedplate (x=3..44, y=21..27)
    c.rect(3, 21, 44, 26, kur[0])
    c.rect(4, 21, 43, 23, stl[2])  # 3/4 bedplate top plane
    c.hline(4, 43, 21, stl[4])
    c.rect(4, 24, 43, 25, kur[2])  # front steel channel face
    # Faded yellow/black hazard chevrons & anchor bolts along front skid beam
    for hx in range(6, 42, 4):
        c.px(hx, 24, yel[4])
        c.px(hx + 1, 25, yel[3])
    for bx in (5, 16, 31, 42):
        c.px(bx, 22, stl[5])

    # --- Left Electric Motor & Gearbox Housing (x=4..14, y=10..22) ---
    c.rect(4, 10, 14, 22, kur[0])
    c.rect(5, 11, 13, 14, stl[3])  # 3/4 motor top curved hood
    c.hline(6, 12, 11, stl[5])
    c.rect(5, 15, 13, 21, stl[2])  # front ribbed motor body
    for fy in (16, 18, 20):
        c.hline(6, 12, fy, kur[1])  # horizontal cooling fins
    # Heavy orange rust crust on motor top & junction box
    c.rect(8, 12, 12, 15, cha[4])
    c.px(9, 12, aka[5])
    c.rect(5, 15, 7, 18, cha[3])

    # Left & Right A-Frame Drum Bearing Cheek Plates (x=14..16 and x=32..34, y=7..23)
    for px0 in (14, 32):
        c.rect(px0, 7, px0 + 2, 23, kur[0])
        c.vline(px0 + 1, 8, 22, cha[4] if px0 == 32 else stl[4])
        c.px(px0 + 1, 8, aka[6] if px0 == 32 else stl[5])

    # --- Central Wound Steel Cable Winch Drum (x=17..31, y=8..21) ---
    c.rect(17, 8, 31, 21, kur[0])
    for x in range(17, 32):
        strand_light = (x % 2 == 0)
        for y in range(9, 21):
            if y <= 10:
                col = ibu[6] if strand_light else stl[4]  # top cylinder highlight
            elif y <= 14:
                col = stl[4] if strand_light else stl[2]
            elif y <= 18:
                col = stl[2] if strand_light else kur[2]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Heavy orange-rust corrosion patches across coiled steel cable drum
    c.poly([(20, 9), (28, 9), (30, 16), (22, 15)], cha[4])
    c.poly([(22, 10), (27, 10), (28, 14), (23, 13)], aka[5])
    c.hline(23, 26, 10, aka[6])  # sunlit bright orange rust ridge
    c.rect(17, 15, 21, 19, cha[3])
    c.px(18, 16, aka[4])

    # --- Right Heavy Spur-Gear Wheel, Clutch Guard & Ratchet Brake Lever (x=35..43, y=6..22) ---
    # Toothed gear housing
    c.rect(35, 8, 42, 22, kur[0])
    c.rect(36, 9, 41, 13, cha[4])  # rusted orange gear guard hood
    c.hline(36, 40, 9, aka[6])
    c.rect(36, 14, 41, 21, cha[2])
    # Exposed toothed ratchet wheel on right end
    for gy in range(10, 21, 2):
        c.px(42, gy, stl[4])
        c.px(43, gy, kur[0])
    # Angled manual brake lever & red rusted grip sticking up-right (y=3..11)
    c.line(38, 11, 42, 4, kur[0])
    c.line(39, 11, 43, 4, stl[4])
    c.rect(41, 3, 44, 5, red[2])
    c.px(42, 3, red[4])

    # Snapped frayed steel tow cable unspooled across front ground (x=13..34, y=20..30)
    c.line(21, 19, 15, 28, kur[0])
    c.line(22, 19, 16, 28, stl[4])
    c.line(16, 28, 29, 29, kur[0])
    c.line(16, 27, 28, 28, ibu[5])
    # Heavy rusted steel tow hook lying in front
    c.rect(28, 27, 32, 30, kur[0])
    c.px(29, 28, aka[5])
    c.px(30, 28, cha[5])
    c.px(31, 29, aka[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-prt-bot — 64x48px (4x3, Class A)
# 좌초된 목조 어선 선체 — Beached cracked fishing hull tilting on dry harbor silt.
# ---------------------------------------------------------------------------
def make_prt_bot() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    soi = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    tel = R["teal"]
    crm = R["cream"]
    yel = R["yellow"]
    mos = R["moss"]

    # Dry cracked harbor silt mound & contact shadow cradling beached keel
    c.ellipse(32.0, 40.5, 29.5, 5.5, soi[0])
    c.ellipse(32.0, 41.0, 28.0, 4.5, soi[2])
    c.ellipse(27.0, 42.0, 20.0, 2.8, ear[2])
    c.ellipse(42.0, 42.5, 14.0, 2.2, soi[1])
    # Silt ridge pushed up against lower hull
    c.hline(12, 52, 41, ink[0])
    c.hline(16, 48, 43, ear[3])

    # --- 3/4 Beached Wooden Fishing Boat Hull (Pointed bow left x=3, stern right x=59) ---
    # Tilted slightly forward so 3/4 open deck + interior ribs are clearly visible!
    # Back gunwale curve & front gunwale curve
    def y_back_rim(x: int) -> int:
        t = (x - 4) / 55.0
        return int(round(19 - 5.5 * math.sin(t * math.pi * 0.88) + 2.5 * t))

    def y_front_rim(x: int) -> int:
        t = (x - 4) / 55.0
        return int(round(22 + 6.5 * math.sin(t * math.pi * 0.92) + 2.0 * t))

    def y_keel(x: int) -> int:
        t = (x - 4) / 55.0
        if t < 0.18:
            return int(round(25 + (t / 0.18) * 14))
        return int(round(39 + 2.5 * math.sin((t - 0.18) * math.pi)))

    # 1) Interior 3/4 Open Deck & Exposed Timber Framing Ribs
    for x in range(5, 59):
        yb = y_back_rim(x)
        yf = y_front_rim(x)
        for y in range(yb, yf + 1):
            if y == yb:
                c.px(x, y, dwd[0])
            elif y == yb + 1:
                c.px(x, y, ced[4])  # sunlit back gunwale rail
            else:
                c.px(x, y, dwd[2] if (y % 3 == 0) else wod[2])

    # Exposed curved interior wooden hull ribs & broken deck thwarts inside boat
    for rx in range(12, 55, 5):
        yb = y_back_rim(rx) + 2
        yf = y_front_rim(rx) - 1
        if yb <= yf:
            c.vline(rx, yb, yf, dwd[0])
            c.vline(rx + 1, yb, yf, flw[3])
    # Foredeck triangular plank platform near bow (x=6..18)
    for x in range(6, 18):
        yb = y_back_rim(x) + 1
        yf = y_front_rim(x) - 1
        for y in range(yb, yf + 1):
            c.px(x, y, flw[3] if (y % 2 == 0) else ced[3])

    # 2) Battered Wooden Wheelhouse Cabin Remnant (x=29..45, y=7..25, leaning right)
    # Rusty iron exhaust stack behind wheelhouse (x=45..47, y=4..19)
    c.rect(45, 4, 47, 19, kur[0])
    c.vline(46, 5, 18, cha[4])
    c.px(46, 4, aka[5])

    # Cabin walls & slightly slanted 3/4 roof
    c.poly([(28, 9), (43, 8), (46, 12), (30, 13)], dwd[0])  # roof outline
    c.poly([(29, 9), (42, 8), (45, 11), (30, 12)], crm[3])  # faded white tar-paper roof top
    c.hline(29, 41, 9, crm[5])
    c.rect(33, 10, 38, 11, cha[4])  # rust stain on cabin roof

    # Cabin front/side timber walls (x=29..45, y=13..24)
    c.rect(29, 13, 45, 24, dwd[0])
    c.rect(30, 13, 38, 23, crm[2])  # sun-lit left cabin face (peeling dirty white paint)
    c.rect(39, 13, 44, 23, ced[2])  # shaded right cabin face
    # Peeling plank patches showing bare wood under paint
    c.hline(31, 35, 20, flw[2])
    c.hline(32, 37, 22, wod[3])
    # Smashed dark wheelhouse windows (2 front panes + 1 side pane)
    for wx0, wx1 in ((31, 33), (35, 37)):
        c.rect(wx0, 15, wx1, 18, gls[0])
        c.px(wx0, 15, gls[4])  # jagged glass shard glint
    c.rect(40, 15, 43, 18, gls[0])
    c.px(42, 16, gls[3])

    # 3) Front Exterior Clinker-Planked Hull Side (y_front_rim .. y_keel)
    for x in range(4, 59):
        yf = y_front_rim(x)
        yk = y_keel(x)
        c.px(x, yf, dwd[0])
        c.px(x, yf + 1, flw[4])  # bright 3/4 gunwale rub-rail highlight
        c.px(x, yk, dwd[0])
        span = max(1, yk - (yf + 2))
        for y in range(yf + 2, yk):
            rel = (y - (yf + 2)) / span
            plank_seam = ((y - yf) % 3 == 0)
            if rel < 0.38:
                # Faded peeling teal-blue upper strake
                if (x + y * 3) % 11 in (0, 1):
                    col = wod[3]  # peeled paint exposing wood
                else:
                    col = tel[1] if plank_seam else (tel[3] if x < 34 else tel[2])
            elif rel < 0.68:
                # Weathered timber middle hull planks
                col = dwd[2] if plank_seam else (flw[2] if x < 34 else wod[2])
            else:
                # Faded red-oxide anti-fouling lower keel paint
                col = mpl[1] if plank_seam else (mpl[3] if x < 32 else mpl[2])
            c.px(x, y, col)

    # Sharp angled bow stempost (x=3..7, y=15..27) & transom stern (x=57..60, y=18..39)
    c.line(3, 15, 7, 27, dwd[0])
    c.line(4, 15, 8, 27, flw[4])
    c.line(5, 16, 9, 28, wod[3])
    c.poly([(56, 21), (60, 19), (59, 37), (55, 39)], dwd[0])
    c.poly([(57, 22), (59, 20), (58, 36), (56, 38)], wod[1])

    # Gaping smashed hull breach mid-ship (x=21..28, y=30..38) exposing dark interior & broken ribs!
    c.poly([(21, 31), (27, 30), (29, 37), (20, 38)], dwd[0])
    c.poly([(22, 32), (26, 31), (27, 36), (22, 37)], ink[0])
    c.vline(24, 31, 37, wod[3])  # exposed rib inside hole
    c.vline(26, 32, 36, wod[2])

    # Encrusted pale barnacle clusters & green algae moss along lower keel & silt line
    for bx, by in ((14, 37), (15, 38), (18, 39), (32, 39), (33, 40), (35, 39), (44, 39), (46, 38), (47, 39)):
        c.px(bx, by, crm[4])
        c.px(bx + 1, by, yel[3])
    for mx, my in ((16, 38), (30, 38), (38, 39), (49, 38)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-prt-buy — 32x48px (2x3, Class A)
# 녹슨 항로 표지 부표 — Battered red-and-rust steel sea buoy resting crookedly on land.
# ---------------------------------------------------------------------------
def make_prt_buy() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    crm = R["cream"]
    yel = R["yellow"]
    soi = R["soil"]
    mos = R["moss"]

    # Harbor silt bed & contact shadow
    c.ellipse(16.0, 42.5, 12.5, 3.2, ink[0])
    c.ellipse(15.5, 42.0, 10.5, 2.4, soi[1])

    # Coiled rusted mooring chain heaped beside base (x=5..26, y=40..45)
    for cx_l in (7, 10, 20, 23, 25):
        c.rect(cx_l, 41, cx_l + 2, 43, kur[0])
        c.px(cx_l + 1, 42, cha[4])

    # --- Bulbous Steel Float Drum (Tilted ~12 deg right, x=5..25, y=25..42) ---
    # Lower conical/hemispherical rusted skirt (y=34..41)
    for y in range(34, 42):
        t = (y - 34) / 7.0
        hw = int(round(9.5 - 4.0 * t))
        cx = 15 - int(round(t * 1.2))
        xl, xr = cx - hw, cx + hw
        c.px(xl, y, mpl[0])
        c.px(xr, y, mpl[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.35:
                col = cha[3]
            elif rel < 0.7:
                col = cha[2]
            else:
                col = mpl[0]
            c.px(x, y, col)

    # Main cylindrical buoy float body with weathered red & faded white band (y=26..34)
    for y in range(26, 35):
        cx = 15 + (30 - y) // 4
        xl, xr = cx - 9, cx + 9
        c.px(xl, y, mpl[0])
        c.px(xr, y, kur[0])
        white_band = (29 <= y <= 31)
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if white_band:
                col = crm[4] if rel < 0.35 else (crm[2] if rel < 0.72 else crm[0])
            else:
                col = red[3] if rel < 0.32 else (mpl[3] if rel < 0.68 else mpl[1])
            c.px(x, y, col)

    # 3/4 Tilted Elliptical Top Deck of Float Body (cx=16.0, cy=25.5, rx=9.2, ry=3.0)
    c.ellipse(16.0, 25.5, 9.2, 3.0, mpl[0])
    c.ellipse(16.0, 25.5, 8.2, 2.2, red[2])
    c.ellipse(14.5, 25.0, 5.5, 1.4, red[4])
    # Heavy rust corrosion & barnacles on float body
    c.rect(14, 28, 18, 32, cha[4])
    c.px(15, 29, aka[5])
    for bx, by in ((9, 37), (11, 38), (12, 39), (18, 38), (20, 36)):
        c.px(bx, by, crm[4])
        c.px(bx, by + 1, mos[2])

    # --- Crooked Lattice Steel Tower Frame Leaning Right (y=8..25) ---
    # 4 tapered steel legs leaning from float deck (x=10..22 at y=25) up to beacon platform (x=14..22 at y=9)
    c.line(10, 25, 14, 9, mpl[0])
    c.line(11, 25, 15, 9, red[3])  # front-left lit leg
    c.line(21, 25, 22, 10, kur[0])
    c.line(20, 25, 21, 10, mpl[2])  # front-right leg
    c.line(14, 24, 17, 9, mpl[1])   # back-center strut
    # Horizontal ring braces + diagonal X-lattice struts
    for hy, xl_b, xr_b in ((20, 12, 20), (15, 13, 21), (10, 14, 22)):
        c.hline(xl_b, xr_b, hy, mpl[0])
        c.hline(xl_b + 1, xr_b - 1, hy - 1, cha[4] if hy == 15 else red[3])
    c.line(12, 24, 20, 20, cha[3])
    c.line(20, 24, 13, 20, mpl[2])
    c.line(13, 19, 21, 15, red[3])
    c.line(20, 19, 14, 15, cha[3])
    c.line(14, 14, 21, 10, cha[4])

    # --- Radar Reflector Plates & Cracked Marine Beacon Lantern at Apex (x=14..23, y=3..9) ---
    # Angular steel radar reflector fins (y=10..13)
    c.rect(15, 11, 20, 13, stl[3])
    c.px(16, 11, stl[5])
    # Top lantern cage platform (x=14..22, y=8..9)
    c.rect(14, 8, 22, 9, kur[0])
    c.hline(15, 21, 8, stl[4])
    # Cracked glass Fresnel beacon dome (x=16..20, y=4..7) + top finial rod
    c.rect(16, 4, 20, 7, gls[0])
    c.rect(17, 5, 19, 7, gls[3])
    c.px(17, 5, gls[5])  # glass catchlight
    c.px(19, 6, kur[0])  # dark crack gap
    c.hline(16, 20, 4, red[3])  # red lantern cap
    c.px(18, 2, stl[4])
    c.px(18, 3, kur[0])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-prt-rft — 48x32px (3x2, Class B)
# 드럼통 고철 뗏목 — Makeshift raft lashed from blue plastic drums and timber planks.
# ---------------------------------------------------------------------------
def make_prt_rft() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Ground contact shadow beneath drums
    c.ellipse(24.0, 27.0, 21.5, 3.2, ink[0])
    c.rect(5, 25, 42, 28, ink[0])

    # --- 4 Blue 55-Gallon Plastic Flotation Drums Under Raft Deck ---
    # Front-row 4 cylindrical drum noses jutting out along bottom (y=19..27) + side curves at x=3..7 & x=40..44
    drum_centers = [10, 19, 28, 37]
    # Outer left & right drum bodies running front-to-back (3/4 perspective)
    c.rect(3, 12, 8, 25, blu[0])
    c.rect(4, 13, 7, 24, blu[3])
    c.vline(4, 13, 23, blu[4])
    c.hline(4, 7, 17, blu[1])  # barrel rib
    c.rect(39, 12, 44, 25, blu[0])
    c.rect(40, 13, 43, 24, blu[2])
    c.hline(40, 43, 17, blu[0])

    for dcx in drum_centers:
        # 3/4 elliptical blue drum front end (y=20..27)
        c.rect(dcx - 3, 19, dcx + 3, 26, blu[0])
        c.rect(dcx - 2, 20, dcx + 2, 25, blu[2])
        c.hline(dcx - 2, dcx + 1, 20, blu[4])
        c.ellipse(dcx, 23.5, 3.2, 2.8, blu[0])
        c.ellipse(dcx, 23.5, 2.3, 2.0, blu[3])
        c.px(dcx - 1, 22, blu[5])  # plastic drum rim glint
        c.px(dcx + 1, 24, kur[1])  # black bung cap plug

    # Transverse wooden support cross-beams sitting on drums (y=19..21)
    c.rect(5, 19, 42, 21, dwd[0])
    c.hline(6, 41, 20, wod[3])

    # --- 3/4 Makeshift Timber Plank & Corrugated Scrap Deck (x=5..42, y=6..19) ---
    # Irregular plank ends (each plank slightly different length for scavenged wasteland look!)
    plank_specs = [
        (6, 41, 7, 8, flw[3], flw[4]),
        (5, 42, 9, 10, ced[3], ced[4]),
        (7, 40, 11, 12, wod[3], flw[3]),
        (5, 42, 13, 14, flw[2], flw[4]),
        (6, 41, 15, 16, ced[2], ced[4]),
        (5, 42, 17, 18, flw[3], flw[4]),
    ]
    for xl, xr, y0, y1, body_col, hi_col in plank_specs:
        c.rect(xl - 1, y0 - 1, xr + 1, y1 + 1, dwd[0])
        c.rect(xl, y0, xr, y1, body_col)
        c.hline(xl, xr - 2, y0, hi_col)
        # Nail dots & wood knots
        for nx in (10, 19, 28, 37):
            if xl < nx < xr:
                c.px(nx, y1, dwd[1])

    # Patch of bolted rusted corrugated scrap metal nailed over center-right planks (x=24..36, y=9..15)
    c.rect(24, 9, 36, 15, kur[0])
    for sx in range(25, 36):
        scol = stl[4] if sx % 2 == 0 else stl[2]
        c.vline(sx, 10, 14, scol)
    c.rect(28, 11, 33, 13, cha[4])  # rust patch on metal sheet
    c.px(29, 11, aka[5])

    # Criss-cross hemp rope lashings binding planks & drums along left and right rails
    for lx in (9, 19, 28, 37):
        # Front rope binding wrapping down around cross-beam & drum neck
        c.rect(lx - 1, 18, lx + 1, 21, cha[2])
        c.vline(lx, 18, 21, yel[4])
        # Back edge rope knots (y=6..8)
        c.rect(lx - 1, 6, lx + 1, 8, cha[2])
        c.px(lx, 6, yel[4])

    # Wooden paddle / oar resting diagonally across raft deck (x=10..33, y=8..16)
    c.line(10, 15, 27, 10, dwd[0])
    c.line(10, 14, 27, 9, ced[5])
    # Broad paddle blade on right (x=27..33, y=8..11)
    c.poly([(27, 9), (33, 7), (34, 10), (27, 11)], dwd[0])
    c.poly([(28, 9), (32, 8), (33, 9), (28, 10)], flw[4])
    # Coiled tie-off rope on front-left corner of deck
    c.ellipse(13.0, 11.0, 2.5, 1.6, cha[2])
    c.px(12, 10, yel[4])
    c.px(13, 10, yel[5])
    c.px(14, 11, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-prt-anc — 48x32px (3x2, Class C)
# 거대 녹슨 선박 닻·체인 — Heavy rusted iron ship anchor tangled in thick chain links.
# ---------------------------------------------------------------------------
def make_prt_anc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    yel = R["yellow"]

    # Ground contact shadow matching diagonal anchor + chain sprawl
    c.poly([(5, 22), (24, 10), (42, 12), (44, 26), (22, 29), (6, 27)], ink[0])

    # --- Heavy Forged Ship Anchor Lying in 3/4 Perspective ---
    # 1) Upper-right Shackle Ring & Cross-Stock Bar (x=28..42, y=4..16)
    # Anchor ring at top-right (cx=38, cy=8)
    c.ellipse(38.0, 8.5, 4.2, 3.2, kur[0])
    c.ellipse(38.0, 8.2, 3.2, 2.2, stl[3])
    c.ellipse(38.0, 8.5, 1.6, 1.0, ink[0])  # ring hole
    c.px(36, 6, stl[5])
    c.px(37, 6, aka[5])

    # Cross-stock bar perpendicular to shank (from (30, 5) to (39, 15))
    c.poly([(29, 5), (32, 4), (40, 14), (37, 16)], kur[0])
    c.poly([(30, 5), (32, 5), (39, 14), (37, 15)], stl[3])
    c.line(30, 5, 38, 14, cha[5])  # rusted top bevel highlight

    # 2) Thick Diagonal Anchor Shank (from crown (13, 21) up-right to (36, 9))
    c.poly([(11, 20), (35, 8), (37, 12), (14, 24)], kur[0])
    c.poly([(12, 20), (35, 9), (36, 11), (14, 23)], stl[2])
    c.line(12, 20, 35, 9, stl[4])   # 3/4 sunlit top bevel
    c.line(13, 21, 35, 10, cha[4])  # orange rust core along shank
    c.line(14, 23, 36, 11, kur[1])  # front-bottom thickness shadow

    # 3) Sweeping Curved Anchor Arms & Broad Triangular Flukes (x=4..25, y=10..28)
    # Upper-left fluke & arm curving from crown (12, 21) up to (6, 11)
    c.poly([(11, 22), (6, 16), (5, 10), (12, 12), (10, 15), (14, 20)], kur[0])
    c.poly([(11, 21), (7, 16), (6, 11), (11, 12), (9, 15), (13, 20)], stl[3])
    c.line(6, 11, 11, 12, stl[5])  # bright fluke blade edge
    c.px(7, 12, aka[5])
    c.px(8, 13, cha[4])

    # Lower-front fluke & heavy crown curving from (11, 21) across to (24, 27)
    c.poly([(9, 21), (13, 26), (25, 27), (22, 21), (18, 23), (14, 20)], kur[0])
    c.poly([(10, 21), (13, 25), (24, 26), (21, 22), (18, 23), (14, 21)], cha[3])
    c.hline(14, 23, 25, aka[5])  # sunlit fluke plane highlight
    c.hline(13, 24, 26, kur[1])  # front thickness lip
    # Heavy crown bolt & barnacles at base of shank (x=9..14, y=20..24)
    c.rect(10, 20, 13, 23, stl[4])
    c.px(11, 21, aka[6])
    c.px(8, 23, crm[4])
    c.px(9, 24, yel[3])

    # --- Thick Oval Iron Chain Links Tangled Over & Around Shank (x=19..44, y=15..28) ---
    chain_links = [
        (39, 11), (36, 14), (32, 16), (27, 16), (23, 15),  # wrapping over shank!
        (21, 18), (24, 21), (29, 23), (34, 24), (39, 24), (42, 22),
    ]
    for idx, (lx, ly) in enumerate(chain_links):
        c.ellipse(lx, ly, 3.0, 2.1, kur[0])
        col_top = cha[5] if idx % 2 == 0 else stl[4]
        col_mid = aka[4] if idx % 2 == 0 else stl[2]
        c.ellipse(lx, ly - 0.3, 2.1, 1.3, col_mid)
        c.hline(lx - 1, lx + 1, ly - 1, col_top)
        c.px(lx, ly, kur[0])  # center link opening

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-prt-pil — 32x48px (2x3, Class A)
# 부러진 부두 목재 말뚝 — Cluster of barnacle-encrusted broken timber pier pilings.
# ---------------------------------------------------------------------------
def make_prt_pil() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    mos = R["moss"]
    fol = R["foliage"]

    # Wet harbor silt & contact shadow around cluster base
    c.ellipse(16.0, 42.8, 12.5, 3.2, ink[0])
    c.ellipse(16.0, 42.2, 10.5, 2.3, dwd[1])

    def draw_piling(x0: int, x1: int, y_top: int, y_bot: int, lean: int) -> None:
        w = x1 - x0
        # Vertical cylindrical timber trunk with damp tidal zone below y=29
        for y in range(y_top + 3, y_bot + 1):
            sh = (lean * (y_bot - y)) // max(1, (y_bot - y_top))
            xl, xr = x0 + sh, x1 + sh
            c.px(xl, y, dwd[0])
            c.px(xr, y, dwd[0])
            wet = (y >= 29)
            for x in range(xl + 1, xr):
                rel = (x - xl) / max(1, w)
                grain_crack = ((x == xl + 3 and y % 5 != 0) or (x == xr - 2 and y % 4 != 0))
                if wet:
                    col = dwd[1] if grain_crack else (dwd[3] if rel < 0.45 else dwd[2])
                else:
                    if grain_crack:
                        col = dwd[2]
                    elif rel < 0.30:
                        col = ced[4]
                    elif rel < 0.65:
                        col = wod[3]
                    else:
                        col = wod[1]
                c.px(x, y, col)
        c.hline(x0, x1, y_bot, dwd[0])

        # Jagged splintered 3/4 broken wood top (y_top .. y_top+4)
        sh_t = lean
        xl, xr = x0 + sh_t, x1 + sh_t
        c.ellipse((xl + xr) / 2.0, y_top + 3.0, w / 2.0 + 0.3, 2.2, dwd[0])
        c.ellipse((xl + xr) / 2.0, y_top + 3.0, w / 2.0 - 0.7, 1.4, flw[4])
        # Jagged wood splinters spiking upward
        for sx_off, sp_h in ((1, 2), (3, 3), (w - 2, 2)):
            sx = xl + sx_off
            if xl < sx < xr:
                c.vline(sx, y_top + 3 - sp_h, y_top + 2, dwd[0])
                c.vline(sx, y_top + 4 - sp_h, y_top + 3, flw[5] if sx_off <= 3 else ced[4])

    # Back-center tallest piling (x=11..19, y=4..41)
    draw_piling(11, 19, 4, 41, 0)
    # Left medium piling leaning slightly left (x=5..13, y=11..43)
    draw_piling(5, 13, 11, 43, -1)
    # Right shorter broken piling leaning slightly right (x=18..26, y=17..42)
    draw_piling(18, 26, 17, 42, 1)

    # Rusted iron bolt collar & frayed hemp mooring rope binding the 3 pilings together (y=22..27)
    c.rect(5, 22, 26, 26, cha[1])
    for ry in (23, 25):
        for rx in range(6, 26):
            c.px(rx, ry, yel[4] if (rx + ry) % 2 == 0 else cha[5])
    c.hline(6, 25, 24, cha[3])
    # Trailing frayed rope end hanging down front-center (x=15..17, y=26..33)
    c.vline(15, 26, 32, yel[3])
    c.vline(16, 26, 33, cha[4])
    c.px(14, 32, yel[4])

    # Rusted iron tie-bolt & washer on upper piling
    c.rect(14, 14, 16, 16, kur[0])
    c.px(15, 15, stl[4])
    c.vline(15, 16, 19, cha[3])  # rust drip below bolt

    # Green tidal algae band (y=29..33) & crusty pale barnacle clusters (y=32..42)
    for mx, my in ((7, 30), (8, 31), (13, 29), (14, 30), (20, 30), (21, 31), (23, 30)):
        c.px(mx, my, mos[2])
        c.px(mx, my + 1, fol[2])
    barnacles = [
        (6, 35), (8, 34), (7, 38), (9, 39), (11, 37),
        (14, 35), (15, 38), (13, 40), (17, 36),
        (20, 34), (22, 36), (21, 39), (24, 38), (23, 40),
    ]
    for bx, by in barnacles:
        c.rect(bx, by, bx + 1, by + 1, crm[1])
        c.px(bx, by, crm[5])
        c.px(bx + 1, by + 1, yel[2])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-prt-net — 48x32px (3x2, Class C)
# 화물 그물·나무 상자 묶음 — Weathered shipping crates wrapped in tattered cargo netting.
# ---------------------------------------------------------------------------
def make_prt_net() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    mos = R["moss"]

    # Ground contact shadow
    c.ellipse(24.0, 26.8, 20.5, 3.4, ink[0])
    c.rect(6, 25, 41, 28, ink[0])

    # Back-right rusted steel drum peeking behind crates (x=28..38, y=5..20)
    c.rect(28, 6, 38, 19, kur[0])
    c.ellipse(33.0, 6.5, 5.0, 1.8, kur[0])
    c.ellipse(33.0, 6.5, 4.0, 1.1, cha[4])
    c.rect(29, 8, 37, 18, stl[2])
    c.vline(30, 8, 17, stl[4])
    c.rect(32, 9, 36, 13, cha[3])
    c.px(33, 10, aka[5])

    # --- Large Left-Center 3/4 Wooden Shipping Crate (x=6..26, y=6..26) ---
    c.rect(6, 6, 26, 26, dwd[0])
    # 3/4 Top Lid Plane (x=7..25, y=7..13)
    c.rect(7, 7, 25, 13, flw[3])
    c.hline(7, 25, 7, flw[5])
    for py in (9, 11):
        c.hline(8, 24, py, wod[3])  # lid plank seams
    c.hline(7, 25, 14, dwd[0])  # crisp top-front crease
    # Front Vertical Face with perimeter batten frame & diagonal brace (x=7..25, y=15..25)
    c.rect(7, 15, 25, 25, wod[2])
    c.frame(7, 15, 25, 25, flw[3])
    c.hline(8, 24, 20, dwd[2])
    c.line(8, 24, 24, 16, flw[3])  # diagonal crate brace
    c.line(8, 25, 24, 17, wod[1])
    # Dark stenciled cargo markings on upper-left crate face
    c.hline(9, 13, 17, dwd[0])
    c.hline(9, 11, 18, dwd[0])

    # --- Smaller Right-Foreground 3/4 Wooden Crate (x=24..41, y=11..27) ---
    c.rect(24, 11, 41, 27, dwd[0])
    # 3/4 Top Lid Plane (x=25..40, y=12..16)
    c.rect(25, 12, 40, 16, ced[4])
    c.hline(25, 40, 12, ced[5])
    c.hline(26, 39, 14, wod[3])
    c.hline(25, 40, 17, dwd[0])
    # Front Face (x=25..40, y=18..26)
    c.rect(25, 18, 40, 26, ced[2])
    c.frame(25, 18, 40, 26, ced[3])
    c.line(26, 19, 39, 25, ced[3])

    # --- Tattered Diamond-Mesh Cargo Netting Draped Across Both Crates & Drum ---
    # Draw crisp diagonal rope mesh lines clipped onto crate/drum silhouette + spilled fringes on floor!
    net_box = (5, 6, 42, 28)
    for k in range(-24, 48, 5):
        # Down-right rope strands
        for x in range(net_box[0], net_box[2] + 1):
            y = 7 + (x - 6 + k) // 2
            if 6 <= y <= 27:
                in_cargo = (6 <= x <= 26 and 6 <= y <= 26) or (24 <= x <= 41 and 11 <= y <= 27) or (28 <= x <= 38 and 6 <= y <= 18)
                in_skirt = (25 <= y <= 28 and 4 <= x <= 43 and (x + k) % 3 != 0)
                if in_cargo or in_skirt:
                    rcol = yel[4] if y < 16 else (cha[5] if x < 28 else mos[3])
                    c.px(x, y, rcol)
        # Down-left rope strands
        for x in range(net_box[0], net_box[2] + 1):
            y = 7 + (40 - x + k) // 2
            if 6 <= y <= 27:
                in_cargo = (6 <= x <= 26 and 6 <= y <= 26) or (24 <= x <= 41 and 11 <= y <= 27) or (28 <= x <= 38 and 6 <= y <= 18)
                in_skirt = (25 <= y <= 28 and 4 <= x <= 43 and (x + k) % 4 != 0)
                if in_cargo or in_skirt:
                    rcol = cha[6] if y < 15 else cha[3]
                    c.px(x, y, rcol)

    # Heavy rope cinch border & lead/iron net sinker rings resting along floor perimeter
    for sx, sy in ((5, 26), (11, 27), (19, 27), (27, 28), (35, 28), (42, 26)):
        c.rect(sx, sy, sx + 1, sy + 1, kur[0])
        c.px(sx, sy, stl[4])
        c.px(sx + 1, sy, yel[4])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-prt-pdl — 48x32px (3x2, Class D, decal=True)
# 따개비 낀 부두 물웅덩이 — Brackish dock puddle decal with scattered rust flakes.
# ---------------------------------------------------------------------------
def make_prt_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    stn = R["stone"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    yel = R["yellow"]
    mos = R["moss"]

    # Flat walkable decal: multi-lobed organic damp dock stone rim + stagnant brackish puddle
    lobes = [
        (22.0, 16.0, 15.5, 8.8),
        (13.0, 18.0, 8.5, 5.5),
        (33.5, 15.0, 9.5, 6.0),
        (27.0, 20.5, 8.0, 4.5),
    ]

    def puddle_field(x: int, y: int) -> float:
        val = 0.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 < 1.35:
                val = max(val, 1.35 - d2)
        return val

    for y in range(3, 29):
        for x in range(3, 45):
            f = puddle_field(x, y)
            if f <= 0.0:
                continue
            if f < 0.22:
                # Damp darkened concrete dock rim around puddle
                c.px(x, y, pav[1] if (x + y) % 3 == 0 else pav[2])
            elif f < 0.36:
                # Shallow muddy-mossy meniscus edge (north bank slightly darker undercut lip)
                c.px(x, y, pav[0] if y < 14 else mos[1])
            elif f < 0.68:
                # Mid-depth murky teal-green harbor water
                c.px(x, y, fol[1] if (x + y * 2) % 5 == 0 else tel[1])
            else:
                # Deep brackish puddle center
                c.px(x, y, tel[0] if y < 15 else tel[2])

    # Crisp horizontal sky reflection glints on still water surface (no radial blobs!)
    c.hline(15, 21, 13, gls[4])
    c.hline(17, 23, 14, tel[3])
    c.hline(29, 34, 13, gls[3])
    c.hline(20, 24, 18, tel[3])
    c.px(16, 13, gls[5])

    # Crusty pale barnacle clusters clinging to wet concrete rim edges
    for bx, by in ((9, 14), (10, 13), (12, 11), (36, 11), (38, 12), (34, 21), (35, 22)):
        c.rect(bx, by, bx + 1, by + 1, stn[1])
        c.px(bx, by, crm[4])
        c.px(bx + 1, by, yel[3])

    # Scattered corroded orange-red iron rust flakes & chips around puddle & shallow edge
    rust_flakes = [
        (6, 19), (8, 22), (14, 24), (19, 25), (26, 9),
        (31, 8), (40, 16), (41, 19), (30, 23), (15, 9),
    ]
    for rx, ry in rust_flakes:
        c.px(rx, ry, cha[2])
        c.px(rx + 1, ry, aka[4] if (rx + ry) % 2 == 0 else cha[4])
        if rx % 3 == 0:
            c.px(rx, ry + 1, aka[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-prt-cnt", 4, 3, "Class A", make_prt_cnt),
    ("wl-w02-prt-bol", 2, 2, "Class C", make_prt_bol),
    ("wl-w02-prt-wnc", 3, 2, "Class B", make_prt_wnc),
    ("wl-w02-prt-bot", 4, 3, "Class A", make_prt_bot),
    ("wl-w02-prt-buy", 2, 3, "Class A", make_prt_buy),
    ("wl-w02-prt-rft", 3, 2, "Class B", make_prt_rft),
    ("wl-w02-prt-anc", 3, 2, "Class C", make_prt_anc),
    ("wl-w02-prt-pil", 2, 3, "Class A", make_prt_pil),
    ("wl-w02-prt-net", 3, 2, "Class C", make_prt_net),
    ("wl-w02-prt-pdl", 3, 2, "Class D (decal)", make_prt_pdl),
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
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b06 Ruined Harbor, Beached Boat & Containers (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(66, 76, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 53, 255))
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
            fill=(36, 43, 53, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 173, 186, 255))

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
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) sha={rep.pixel_sha256[:12]}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
