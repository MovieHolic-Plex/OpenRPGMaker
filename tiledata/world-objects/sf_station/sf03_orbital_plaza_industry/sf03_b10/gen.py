#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b10.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b10
Title: 비상 사태·손상 선체·탈출·방역 소품 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + front elevation, top-left light)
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
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        """Filled octagon / chamfered hull block avoiding boxy silhouettes."""
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            if x0 + inset <= x1 - inset:
                self.hline(x0 + inset, x1 - inset, y, col)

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            cy = y + 0.5
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= cy < y2) or (y2 <= cy < y1):
                    xs.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-emg-pod (3x3 = 48x48, Class A)
# 비상 탈출 포드 탑승 캡슐 (열림)
# Orange-and-white armored orbital lifeboat pod with open hatch and glowing interior.
# ---------------------------------------------------------------------------
def make_emg_pod() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow under docking cradle & swung-open hatch
    c.ellipse(22.5, 43.0, 18.5, 3.8, asp[0])
    c.ellipse(37.0, 40.5, 8.5, 3.2, asp[0])
    c.hline(10, 36, 46, asp[1])

    # Lower octagonal docking cradle / shock-absorber launch ring (x=5..36, y=34..45)
    c.chamfer_rect(5, 34, 36, 45, 4, kur[1])
    c.chamfer_rect(6, 35, 35, 44, 3, stl[2])
    c.hline(9, 32, 35, stl[4])
    # Hydraulic landing struts & deck clamp feet
    for fx in (7, 17, 29):
        c.rect(fx, 41, fx + 4, 45, kur[1])
        c.rect(fx + 1, 42, fx + 3, 44, stl[3])
        c.px(fx + 1, 42, stl[5])
        c.px(fx + 2, 43, org[3])

    # Main capsule hull (x=5..35, y=3..41) — sculpted octagonal/rounded pressure hull
    c.chamfer_rect(5, 3, 35, 41, 6, kur[1])
    # Warm dark rust outline on orange upper-left / right armor shoulders
    for y in range(4, 18):
        inset = max(0, 6 - (y - 3))
        c.px(5 + inset, y, org[0])
        c.px(35 - inset, y, org[0])

    # --- 3/4 Top Plane of Orbital Capsule (y=4..17 -> 14px deep = 35% of pod height!) ---
    for y in range(4, 18):
        inset = max(0, 6 - (y - 3)) + 1
        lx, rx = 5 + inset, 35 - inset
        # Outer orange rescue armor shoulders + central white aerospace fairing strip
        tone_o = org[4] if y < 10 else (org[3] if y < 15 else org[5])
        tone_w = whi[5] if y < 10 else (whi[4] if y < 15 else whi[6])
        c.hline(lx, rx, y, tone_o)
        if rx - lx >= 10:
            c.hline(lx + 5, rx - 5, y, tone_w)

    # Top dome escape beacon & RCS vernier thruster pods
    c.rect(18, 5, 22, 8, stl[2])
    c.rect(19, 6, 21, 7, gls[5])
    c.px(19, 6, whi[6])  # bright strobe glint

    # Left & right shoulder RCS attitude thrusters
    for tx in (9, 29):
        c.rect(tx, 8, tx + 2, 10, kur[1])
        c.px(tx + 1, 9, stl[4])
        c.px(tx, 8, stl[5])

    # Top panel seam lines & sunlit front crown bevel (y=16..17)
    c.vline(13, 6, 16, org[2])
    c.vline(27, 6, 16, org[2])
    c.hline(14, 26, 11, cwh[2])
    c.hline(8, 32, 17, whi[6])
    c.hline(8, 12, 17, org[5])
    c.hline(28, 32, 17, org[5])
    c.hline(7, 33, 18, kur[2])  # hull crown seam shadow

    # --- Front Elevation of Capsule (y=19..40) ---
    for y in range(19, 41):
        inset = max(0, 5 - (40 - y)) + 1
        lx, rx = 5 + inset, 35 - inset
        # White upper hull band (y=19..28) + high-vis orange lower heatshield skirt (y=29..40)
        if y <= 28:
            c.hline(lx, rx, y, whi[4])
            c.px(lx, y, whi[5])
            c.px(lx + 1, y, whi[5])
            c.px(rx, y, cwh[2])
            c.px(rx - 1, y, cwh[3])
        else:
            c.hline(lx, rx, y, org[3])
            c.px(lx, y, org[4])
            c.px(rx, y, org[1])
    # Horizontal hull belt seam at y=29
    c.hline(6, 34, 29, org[1])
    c.hline(7, 33, 30, org[4])

    # Left flank stencil stripes & status lights (x=7..10, y=21..27)
    c.rect(7, 21, 9, 22, org[3])
    c.rect(7, 24, 9, 25, org[3])
    c.px(8, 27, gls[5])

    # --- Open Circular/Arch Boarding Hatchway (x=11..29, y=17..39) ---
    c.chamfer_rect(11, 17, 29, 39, 3, kur[1])
    c.chamfer_rect(12, 18, 28, 38, 2, stl[3])  # thick metallic pressure coaming

    # Glowing Lifeboat Cabin Interior (x=13..27, y=19..37)
    c.chamfer_rect(13, 19, 27, 37, 2, gls[1])
    c.rect(14, 20, 26, 34, gls[2])
    # Overhead cabin LED ceiling strip casting cool cyan-white glow
    c.hline(15, 25, 19, gls[6])
    c.hline(16, 24, 20, whi[6])
    c.hline(14, 26, 21, gls[4])

    # Twin recessed crash-couch bucket seats + orange 4-point safety harnesses inside!
    for sx in (15, 21):
        c.rect(sx, 23, sx + 4, 33, blu[1])
        c.rect(sx + 1, 23, sx + 3, 25, blu[3])  # headrest
        c.rect(sx + 1, 26, sx + 3, 32, blu[2])  # backrest
        # Orange rescue harness straps
        c.vline(sx + 1, 25, 31, org[4])
        c.vline(sx + 3, 25, 31, org[3])
        c.px(sx + 2, 29, whi[5])  # center buckle
    # Center glowing nav telemetry screen between seats
    c.rect(19, 24, 21, 27, gls[5])
    c.px(20, 25, whi[6])

    # Cabin floor & yellow-orange hazard boarding threshold step (y=35..41)
    c.hline(14, 26, 35, gls[3])
    c.hline(13, 27, 36, stl[4])
    c.rect(11, 38, 29, 41, kur[1])
    for hx in range(12, 29):
        c.px(hx, 39, org[4] if (hx // 2) % 2 == 0 else kur[2])
        c.px(hx, 40, org[3] if ((hx + 1) // 2) % 2 == 0 else kur[1])

    # --- Heavy Curved Armored Hatch Door Swung Open to Right (x=31..45, y=15..39) ---
    # Twin articulated hinge arms linking hull frame (x=29) to open door (x=32)
    for hy in (22, 33):
        c.rect(29, hy, 33, hy + 2, kur[1])
        c.hline(29, 32, hy + 1, stl[5])

    # Curved swung-out hatch leaf (3/4 foreshortened edge + concave inner pressure liner)
    c.chamfer_rect(32, 15, 45, 39, 3, org[0])
    # Top 3/4 thickness of open hatch door (y=16..19)
    c.hline(34, 43, 16, org[4])
    c.hline(33, 44, 17, org[5])
    c.hline(33, 44, 18, whi[5])
    # Inner face of open door (visible facing front-left: grey pressure seal + viewport)
    c.rect(33, 19, 41, 37, stl[3])
    c.frame(33, 19, 41, 37, kur[2])  # dark rubber O-ring gasket
    # Small circular armored porthole inside door
    c.rect(35, 22, 39, 27, gls[2])
    c.rect(36, 23, 38, 26, gls[5])
    c.px(36, 23, whi[6])
    # Manual red emergency dogging lever inside door
    c.hline(35, 39, 31, red[4])
    c.px(35, 31, red[5])
    c.hline(35, 39, 34, org[4])
    # Outer orange armor edge of swung-open door on right (x=42..44)
    c.rect(42, 18, 44, 37, org[3])
    c.vline(42, 18, 37, whi[5])
    c.vline(44, 19, 36, org[1])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-emg-med (3x2 = 48x32, Class A)
# 비상 재난 구호품·산소 보급 팔레트
# White-and-crimson emergency relief crates with medical cross and oxygen canisters.
# ---------------------------------------------------------------------------
def make_emg_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mapl = R["maple"]
    tel = R["teal"]
    gls = R["glass"]
    org = R["orange"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.chamfer_rect(4, 27, 46, 30, 2, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- Heavy Chamfered Titanium Cargo Skid Pallet (x=2..44, y=22..29) ---
    c.chamfer_rect(2, 22, 44, 29, 2, kur[1])
    # Visible 3/4 pallet deck surface around cargo (y=23..25)
    c.hline(3, 43, 23, stl[4])
    c.hline(3, 43, 24, stl[5])
    c.hline(3, 43, 25, stl[6])
    # Front pallet beam with twin recessed dark forklift pockets (y=26..28)
    c.rect(3, 26, 43, 28, stl[2])
    c.rect(8, 26, 17, 28, kur[0])
    c.hline(8, 17, 28, stl[1])
    c.rect(28, 26, 37, 28, kur[0])
    c.hline(28, 37, 28, stl[1])
    # High-vis orange tie-down corner cleats
    for cx in (3, 42):
        c.rect(cx, 25, cx + 1, 27, org[4])

    # --- Left/Center: Large Armored Medical Relief Crate (x=4..28, y=9..25) ---
    c.chamfer_rect(4, 9, 28, 25, 1, cwh[0])
    # 3/4 Top Lid (y=10..15 -> 6px deep flat top plane, ~38% of crate height!)
    c.rect(5, 10, 27, 15, whi[5])
    c.hline(5, 27, 10, cwh[3])
    c.hline(5, 27, 15, whi[6])  # crisp front lid bevel
    # Crimson corner bumper guards on top lid
    for bx0, bx1 in ((4, 7), (25, 28)):
        c.rect(bx0, 9, bx1, 11, mapl[2])
        c.hline(bx0 + 1 if bx0 == 4 else bx0, bx1 - 1 if bx1 == 28 else bx1, 10, red[4])
        c.rect(bx0, 14, bx1, 16, mapl[2])
        c.hline(bx0 + 1 if bx0 == 4 else bx0, bx1 - 1 if bx1 == 28 else bx1, 15, red[4])
    # Molded recessed ridges on lid right side
    c.hline(19, 24, 12, cwh[3])
    c.hline(19, 24, 13, whi[6])

    # Front Elevation of Main Medical Crate (y=16..24)
    c.hline(5, 27, 16, cwh[1])  # lid overhang seam
    c.rect(5, 17, 27, 24, whi[4])
    c.vline(5, 17, 24, whi[5])
    c.vline(27, 17, 24, cwh[2])
    # Crimson lower corner bumpers & side trim
    c.rect(4, 22, 6, 25, mapl[2])
    c.px(5, 23, red[3])
    c.rect(26, 22, 28, 25, mapl[2])
    c.px(27, 23, mapl[3])
    # Twin stainless compression latches
    for lx in (9, 23):
        c.rect(lx, 16, lx + 1, 18, stl[4])
        c.px(lx, 17, whi[6])

    # Bold Crimson Medical Cross Emblem (`+`) centered on crate front (x=14..18, y=18..22)
    c.rect(15, 18, 17, 22, mapl[3])
    c.rect(14, 19, 18, 21, mapl[3])
    c.hline(15, 17, 18, red[4])
    c.vline(14, 19, 21, red[4])
    c.px(16, 20, red[4])

    # --- Stacked Compact Trauma First-Aid Case on Top-Left (x=6..18, y=3..12) ---
    c.chamfer_rect(6, 3, 18, 12, 1, mapl[1])
    # 3/4 Top plane of red trauma kit (y=4..7)
    c.rect(7, 4, 17, 7, red[3])
    c.hline(7, 17, 4, mapl[4])
    c.hline(7, 17, 7, red[4])
    # Tiny white cross on trauma kit lid
    c.hline(11, 13, 5, whi[6])
    c.vline(12, 4, 6, whi[6])
    # Trauma kit front face (y=8..11)
    c.rect(7, 8, 17, 11, mapl[3])
    c.hline(7, 17, 9, whi[5])  # white medical stripe
    c.rect(11, 8, 13, 9, stl[5])  # handle/clasp
    # Cast shadow of upper kit onto lower white crate lid
    c.hline(8, 19, 12, cwh[2])
    c.vline(19, 6, 12, cwh[3])

    # Cargo tie-down webbing strap cinching the crates to pallet (x=21)
    c.vline(21, 10, 15, kur[2])
    c.vline(21, 16, 25, kur[1])
    c.px(21, 20, org[4])  # ratchet buckle

    # --- Right Side: Trio of Pressurized O2 Cylinders in Rack (x=29..42, y=3..24) ---
    # Steel retention frame base & backbar
    c.rect(29, 13, 42, 24, kur[1])
    # Three vertical O2 cylinders at x=30..33, 34..37, 38..41
    for idx, tx in enumerate((30, 34, 38)):
        y_top = 4 if idx != 1 else 3
        # Rounded bottle shoulder & 3/4 dome cap
        c.rect(tx, y_top + 2, tx + 3, 23, tel[0])
        c.rect(tx + 1, y_top + 1, tx + 2, y_top + 2, whi[5])  # white medical-oxygen shoulder dome
        c.hline(tx, tx + 3, y_top + 3, whi[6])
        c.hline(tx, tx + 3, y_top + 4, cwh[4])
        # Chrome regulator valve + brass pressure gauge on top
        c.rect(tx + 1, y_top - 1, tx + 2, y_top, stl[5])
        c.px(tx + 2, y_top, org[5])  # tiny amber pressure dial
        # Teal-cyan pressurized O2 tank cylinder shading (top-left light)
        c.vline(tx, y_top + 5, 22, tel[3])
        c.vline(tx + 1, y_top + 5, 22, tel[4])
        c.vline(tx + 2, y_top + 5, 22, tel[2])
        c.vline(tx + 3, y_top + 5, 22, tel[1])
        # Crisp specular glint + white label band
        c.vline(tx + 1, y_top + 6, y_top + 10, tel[5])
        c.hline(tx, tx + 2, 15, whi[5])
        c.px(tx + 1, 15, whi[6])

    # Steel horizontal retaining clamp bar across cylinders (y=17..18)
    c.rect(29, 17, 42, 18, stl[3])
    c.hline(30, 41, 17, stl[5])
    # Coiled cyan breathing mask hose clipped on right side (x=42..44, y=14..21)
    for hy in range(15, 21):
        c.px(43, hy, gls[4])
        c.px(42, hy, gls[2])
    c.px(43, 15, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-emg-bar (4x3 = 64x48, Class A)
# 격리 구역 이동식 방역 에어록 텐트
# Modular yellow-and-white pressurized quarantine tunnel tent with warning light.
# ---------------------------------------------------------------------------
def make_emg_bar() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.chamfer_rect(5, 42, 62, 46, 3, asp[0])
    c.hline(8, 60, 47, asp[1])

    # --- Arched Modular Quarantine Tunnel Body (x=4..56, y=6..43) ---
    # Helper for arched top & side profile (chamfered arch: narrower at y=6..12)
    def arch_span(y: int) -> tuple[int, int]:
        if y <= 6:
            return 10, 50
        if y == 7:
            return 8, 52
        if y == 8:
            return 7, 53
        if y <= 10:
            return 6, 54
        if y <= 13:
            return 5, 55
        return 4, 56

    # Outer dark material-matched contour
    for y in range(6, 44):
        lx, rx = arch_span(y)
        c.hline(lx, rx, y, org[0] if y < 40 else kur[1])

    # 1) 3/4 Arched Pressurized Canopy Roof Plane (y=7..20 -> 14px visible top arch = 37% height!)
    for y in range(7, 21):
        lx, rx = arch_span(y)
        # Sunlit warm hazard yellow-amber pressurized membrane (`cha[7]`, `org[5]`, `org[4]`)
        if y <= 9:
            col = cha[6]
        elif y <= 14:
            col = org[5]
        elif y <= 18:
            col = cha[7]
        else:
            col = org[5]
        c.hline(lx + 1, rx - 1, y, col)
        # Subtle inflated horizontal seam crease on roof
        if y in (11, 16):
            c.hline(lx + 2, rx - 2, y, org[4])

    # Brow highlight & under-brow seam between roof arch and vertical front wall (y=20..21)
    c.hline(5, 55, 20, cha[7])
    c.hline(5, 55, 21, org[3])

    # 2) Front Vertical Pressurized Membrane Bays (y=22..42)
    for y in range(22, 40):
        tone = org[4] if y < 31 else org[3]
        c.hline(5, 55, y, tone)
        c.px(5, y, org[5])
        c.px(55, y, org[2])
    # Heavy rubberized dark-slate floor seal skirt around base (y=40..42)
    c.rect(5, 40, 55, 42, kur[2])
    c.hline(5, 55, 40, stl[3])

    # 3) Four Proud White-and-Titanium External Structural Exo-Rib Arches!
    # Positioned at x=(5..8), (19..22), (38..41), (52..55) — breaks up any boxiness with modular ribs
    for rx0, rx1 in ((5, 8), (19, 22), (38, 41), (52, 55)):
        for y in range(6, 43):
            alx, arx = arch_span(y)
            x0 = max(rx0, alx)
            x1 = min(rx1, arx)
            if x0 > x1:
                continue
            if y == 6:
                c.hline(x0, x1, y, cwh[1])
            elif y <= 20:
                # 3/4 top arch of structural rib (proud by 1px visually)
                c.hline(x0, x1, y, whi[6] if y in (12, 13, 19, 20) else whi[5])
                c.px(x0, y, whi[6])
                c.px(x1, y, cwh[3])
            else:
                # Front vertical leg of exo-rib
                c.hline(x0, x1, y, whi[4])
                c.px(x0, y, whi[5])
                c.px(x1, y, cwh[2])
        # Anchor foot plates bolted to deck (y=41..43)
        c.rect(rx0, 41, rx1, 43, kur[1])
        c.hline(rx0 + 1, rx1 - 1, 42, stl[4])

    # Rooftop HEPA Negative-Pressure Scrubber Unit on left bay roof (x=10..17, y=4..10)
    c.rect(10, 4, 17, 10, stl[1])
    c.rect(11, 5, 16, 7, whi[5])
    c.hline(11, 16, 7, whi[6])
    c.rect(11, 8, 16, 9, stl[3])
    for gx in (12, 14, 15):
        c.px(gx, 8, kur[1])

    # Rotating Emergency Amber-Red Quarantine Strobe Light above center arch (x=28..32, y=2..7)
    c.rect(28, 5, 32, 7, stl[2])
    c.rect(29, 2, 31, 5, red[2])
    c.rect(29, 3, 31, 4, org[5])
    c.px(29, 3, whi[6])  # intense strobe flash
    c.px(31, 4, red[4])

    # 4) Left & Right Quarantine Observation Windows + Biohazard Placards
    # Left window (x=10..17, y=24..32)
    c.chamfer_rect(10, 24, 17, 32, 1, kur[1])
    c.rect(11, 25, 16, 31, gls[2])
    c.line(11, 26, 14, 25, gls[5])
    c.line(11, 29, 16, 26, gls[4])
    c.px(12, 26, whi[6])
    # Left biohazard diamond sign below window (x=12..15, y=34..37)
    c.rect(12, 34, 15, 37, kur[1])
    c.rect(13, 35, 14, 36, org[5])
    c.px(13, 35, kur[1])

    # Right window (x=43..50, y=24..32) + telemetry pressure gauge box
    c.chamfer_rect(43, 24, 50, 32, 1, kur[1])
    c.rect(44, 25, 49, 31, gls[2])
    c.line(44, 27, 48, 25, gls[5])
    c.px(45, 26, whi[6])
    # Digital airlock pressure monitor below right window
    c.rect(44, 34, 49, 38, kur[1])
    c.rect(45, 35, 48, 36, gls[5])
    c.px(45, 37, red[4])
    c.px(47, 37, R["green"][4])

    # 5) Central Pressurized Airlock Portal & Vinyl Strip Curtains (x=23..37, y=18..45)
    c.rect(23, 18, 37, 43, kur[1])
    c.rect(24, 19, 36, 21, stl[2])
    # Hazard chevron lintel bar (y=19..20)
    for hx in range(24, 37):
        c.px(hx, 19, org[5] if (hx // 2) % 2 == 0 else kur[1])
        c.px(hx, 20, org[4] if ((hx + 1) // 2) % 2 == 0 else kur[1])

    # Translucent cyan decon airlock chamber & split overlapping vinyl curtains (x=25..35, y=22..41)
    c.rect(25, 22, 35, 41, gls[1])
    # Left & right translucent cyan bio-curtain panels with vertical specular folds
    for vx in (25, 26, 27, 28, 29, 31, 32, 33, 34, 35):
        col = gls[4] if vx in (26, 29, 32, 34) else gls[3]
        c.vline(vx, 22, 40, col)
    c.vline(26, 23, 31, gls[6])
    c.vline(32, 24, 33, gls[5])
    # Dark vertical entry slit down the middle (x=30) + overhead mist glow
    c.vline(30, 23, 41, gls[0])
    c.hline(26, 34, 22, whi[6])
    # Orange airlock zipper/seal trim along curtain center
    c.vline(29, 25, 39, org[4])

    # Projecting non-slip steel airlock entry ramp in front (x=22..38, y=42..45)
    c.chamfer_rect(22, 42, 38, 45, 1, kur[1])
    c.hline(23, 37, 42, stl[5])
    c.hline(23, 37, 43, stl[4])
    for hx in range(23, 38, 2):
        c.px(hx, 44, org[4])
        c.px(hx + 1, 44, kur[2])

    # 6) External Portable Blower Fan & Yellow Duct Hose on Right Flank (x=55..62, y=29..43)
    # Corrugated yellow air hose feeding into right tent wall
    c.rect(55, 35, 58, 38, org[1])
    for hx in (55, 57):
        c.vline(hx, 35, 37, org[5])
        c.vline(hx + 1, 35, 37, org[3])
    # Compact blower compressor box (x=57..62, y=30..43)
    c.chamfer_rect(57, 30, 62, 43, 1, kur[1])
    c.rect(58, 31, 61, 34, stl[5])  # 3/4 top of blower
    c.hline(58, 61, 34, whi[5])
    c.rect(58, 35, 61, 42, stl[3])
    c.rect(59, 37, 60, 40, kur[1])  # intake grille
    c.px(59, 32, R["green"][4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-emg-cone (2x1 = 32x16, Class A)
# 정비·위험 구역 발광 안전 삼각콘
# Pair of futuristic glowing amber-striped holographic safety bollards.
# ---------------------------------------------------------------------------
def make_emg_cone() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Staggered pair of futuristic safety cone bollards: left (cx=8, base y=13), right (cx=23, base y=14)
    # Soft bottom-right contact shadows
    c.ellipse(9.0, 13.2, 5.5, 1.8, asp[0])
    c.ellipse(24.0, 14.2, 5.5, 1.8, asp[0])

    # Pulsing glowing amber holographic barrier ribbon linking the two cones (x=11..20, y=5..9)
    c.hline(12, 19, 6, org[5])
    c.hline(11, 20, 7, cha[7])
    c.hline(12, 19, 8, org[4])
    # Crisp holo chevron dashes (`> >`) floating inside the energy beam
    for cx_h in (13, 17):
        c.px(cx_h, 6, whi[6])
        c.px(cx_h + 1, 7, whi[6])
        c.px(cx_h, 8, whi[5])

    def draw_cone(cx: int, by: int) -> None:
        # Octagonal heavy magnetic titanium base (width 11px, 3/4 depth 4px)
        c.hline(cx - 4, cx + 4, by - 3, kur[1])
        c.hline(cx - 5, cx + 5, by - 2, stl[4])  # 3/4 sunlit top rim of base
        c.hline(cx - 5, cx + 5, by - 1, stl[2])
        c.hline(cx - 4, cx + 4, by, kur[1])
        # High-vis orange corner rubber bumpers on base
        c.px(cx - 4, by - 1, org[4])
        c.px(cx + 4, by - 1, org[3])

        # Tapered futuristic pyramidal/conical bollard body (9px tall above base)
        # Rows from base upward with material-colored dark rust/charcoal contour
        widths = [
            (by - 2, 3, org[3], org[4], org[1]),
            (by - 3, 3, whi[5], whi[6], org[3]),   # lower glowing reflective stripe
            (by - 4, 3, org[3], org[4], org[1]),
            (by - 5, 2, org[4], org[5], org[2]),
            (by - 6, 2, whi[5], whi[6], cha[6]),   # upper glowing reflective stripe
            (by - 7, 2, org[4], org[5], org[2]),
            (by - 8, 1, stl[3], stl[5], kur[2]),   # emitter collar
        ]
        for ry, hw, mid_c, hi_c, sh_c in widths:
            c.px(cx - hw - 1, ry, org[0] if mid_c != stl[3] else kur[1])
            c.px(cx + hw + 1, ry, org[0] if mid_c != stl[3] else kur[1])
            c.hline(cx - hw, cx + hw, ry, mid_c)
            c.px(cx - hw, ry, hi_c)
            if hw >= 2:
                c.px(cx + hw, ry, sh_c)

        # Floating glowing holographic amber beacon crown at apex (by - 11 .. by - 9)
        c.hline(cx - 1, cx + 1, by - 9, org[5])
        c.px(cx, by - 9, whi[6])
        c.hline(cx - 1, cx + 1, by - 10, cha[7])
        c.px(cx, by - 11, org[5])

    draw_cone(8, 13)
    draw_cone(23, 14)

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-emg-spark (2x2 = 32x32, Class A, hang=true)
# 파손되어 스파크 튀는 벽면 전력반
# Cracked hull electrical panel emitting bright cyan-and-white electrical arcs.
# ---------------------------------------------------------------------------
def make_emg_spark() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]

    # Wall-mounted (`hang=true`): NO floor shadow! Clean bulkhead mounting flanges & conduits.
    # Top twin armored power conduits feeding down into breaker cabinet (x=9..11 and x=17..19, y=0..4)
    for px0 in (9, 17):
        c.vline(px0, 0, 4, stl[4])
        c.vline(px0 + 1, 0, 4, stl[5])
        c.vline(px0 + 2, 0, 4, kur[2])
        c.hline(px0, px0 + 2, 3, kur[1])  # collar nut

    # Wall mounting flange tabs (left & right ears bolted flush to bulkhead)
    for fy in (8, 22):
        c.rect(3, fy, 4, fy + 2, stl[2])
        c.px(3, fy, stl[5])
        c.rect(24, fy, 25, fy + 2, kur[2])

    # --- Main Wall Breaker Cabinet Housing (x=4..24, y=4..27) ---
    c.chamfer_rect(4, 4, 24, 27, 1, kur[1])

    # 3/4 Top Housing Ledge (y=5..9 -> 5px visible top bevel on wall-mounted box!)
    c.rect(5, 5, 23, 8, stl[4])
    c.hline(5, 23, 5, stl[3])
    c.hline(5, 23, 8, stl[6])  # crisp front top edge highlight
    c.hline(5, 23, 9, kur[1])  # cabinet brow shadow
    # Blast soot smudge drifting onto right side of top ledge
    c.rect(16, 6, 22, 8, kur[2])
    c.px(19, 7, kur[1])

    # Outer Front Bezel & Scorched Hull Frame (y=10..26)
    c.rect(5, 10, 23, 26, stl[3])
    c.vline(5, 10, 26, stl[5])
    # Caution yellow-amber hazard header strip (y=10..11)
    for hx in range(6, 22):
        c.px(hx, 10, org[4] if (hx // 2) % 2 == 0 else kur[1])

    # --- Ruptured / Blown-Open Breaker Interior Cavity (x=7..22, y=12..25) ---
    c.rect(7, 12, 22, 25, kur[0])
    # Blast scorch halo around blown right edge
    for sx, sy, sc in [
        (6, 15, kur[2]), (6, 19, kur[1]), (13, 11, kur[1]), (15, 11, kur[2]),
        (12, 26, kur[1]), (15, 26, kur[2]), (18, 26, kur[0]), (23, 13, kur[1]),
    ]:
        c.px(sx, sy, sc)

    # Left bank of intact/tripped circuit breakers & red fault LEDs (x=8..12, y=13..23)
    c.rect(8, 13, 11, 23, kur[2])
    for by in (14, 17, 20):
        c.hline(8, 10, by, stl[4])
        c.px(11, by, red[4])  # red overload fault LED
    c.px(11, 14, red[5])

    # Severed orange/copper high-voltage cables & shattered busbar inside cavity
    c.line(13, 13, 15, 17, org[3])
    c.line(18, 13, 17, 16, red[3])
    c.line(14, 24, 16, 20, org[4])
    c.rect(13, 17, 18, 20, kur[1])

    # --- Askew Blown-Out Access Panel Door Hanging on Lower-Right Hinge (x=21..29, y=13..29) ---
    door_pts = [(22, 13), (29, 16), (27, 29), (20, 26)]
    c.poly(door_pts, kur[1])
    inner_pts = [(23, 14), (28, 17), (26, 28), (21, 25)]
    c.poly(inner_pts, stl[2])
    c.line(23, 14, 28, 17, stl[5])  # sunlit top edge of askew door
    c.line(23, 19, 27, 21, org[3])  # warning stripe on bent door
    c.line(22, 16, 24, 23, kur[0])  # scorch mark inside bent door

    # --- Vivid Branching Cyan-and-White Electrical Plasma Arcs & Sparks! ---
    # Core plasma flash at ruptured busbar (x=15..18, y=17..19)
    c.rect(15, 17, 17, 19, gls[6])
    c.rect(15, 17, 16, 18, whi[6])

    # Jagged lightning arc 1: shooting upper-right out of panel (to x=26, y=9)
    for ax, ay, ac in [
        (17, 16, whi[6]), (18, 15, gls[6]), (19, 15, whi[6]), (20, 13, gls[5]),
        (21, 12, whi[6]), (23, 12, gls[6]), (24, 10, blu[4]), (25, 9, gls[5]),
        (21, 14, blu[4]), (22, 11, tel[4]),
    ]:
        c.px(ax, ay, ac)

    # Jagged lightning arc 2: branching left & downward-left (to x=3, y=20)
    for ax, ay, ac in [
        (14, 18, whi[6]), (13, 19, gls[6]), (11, 18, whi[6]), (10, 19, gls[5]),
        (8, 20, gls[6]), (6, 19, blu[5]), (5, 20, gls[5]), (3, 21, blu[4]),
        (12, 20, tel[5]), (9, 21, blu[4]),
    ]:
        c.px(ax, ay, ac)

    # Jagged lightning arc 3: crackling down-right past bent door + hot falling amber spark droplets
    for ax, ay, ac in [
        (17, 20, whi[6]), (18, 21, gls[6]), (18, 23, whi[6]), (20, 24, gls[5]),
        (21, 26, tel[5]), (19, 28, gls[6]), (16, 22, blu[5]), (15, 25, gls[5]),
    ]:
        c.px(ax, ay, ac)

    # Crisp flying incandescent spark glints (amber/gold + white hot)
    for sx, sy, sc in [
        (27, 11, org[5]), (29, 13, org[4]), (13, 28, org[5]), (16, 30, org[4]),
        (11, 30, org[3]), (4, 16, gls[6]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-emg-debris (3x2 = 48x32, Class A)
# 폭발로 찢겨진 선체 장갑 파편 더미
# Twisted scorched titanium bulkhead plates and broken conduit pipes on deck.
# ---------------------------------------------------------------------------
def make_emg_debris() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Irregular multi-lobed contact shadow hugging the wreckage footprint (NO box!)
    c.ellipse(23.0, 23.5, 19.5, 5.5, asp[0])
    c.ellipse(12.0, 25.0, 9.5, 3.5, asp[0])
    c.ellipse(36.0, 24.5, 8.5, 3.5, asp[0])

    # 1) Rear Broken Ribbed Conduit Pipe & Exposed Orange Cables (x=4..22, y=8..20)
    c.poly([(4, 15), (18, 8), (20, 12), (6, 19)], kur[1])
    c.line(5, 15, 18, 9, stl[5])
    c.line(5, 16, 19, 10, stl[3])
    c.line(6, 17, 19, 11, kur[2])
    # Ribbed pipe rings
    for rx, ry in [(8, 14), (12, 12), (16, 10)]:
        c.vline(rx, ry, ry + 2, kur[1])
        c.px(rx + 1, ry, stl[6])
    # Frayed copper/power wires spilling out of sheared left pipe end (x=2..5, y=15..19)
    c.line(2, 16, 4, 16, org[4])
    c.line(2, 18, 5, 17, org[3])
    c.px(2, 15, gls[5])

    # 2) Right-Side Bent Pressurized Coolant Duct & Flange (x=29..45, y=10..24)
    c.poly([(29, 14), (42, 10), (44, 15), (31, 19)], kur[1])
    c.line(30, 14, 42, 11, ibu[6])
    c.line(30, 15, 43, 12, stl[4])
    c.line(31, 16, 43, 13, stl[2])
    # Heavy circular pipe flange on right end (x=42..45, y=10..16)
    c.rect(42, 10, 44, 16, kur[1])
    c.vline(43, 11, 15, stl[5])
    c.px(44, 13, gls[5])  # leaking cyan optic/coolant glint

    # 3) Main Buckled Titanium Bulkhead Armor Slab Tilted in 3/4 Perspective (x=10..35, y=4..26)
    # Irregular torn polygon with jagged blast-sheared right edge
    slab_outline = [(14, 4), (31, 6), (36, 13), (33, 18), (35, 23), (20, 26), (10, 20), (11, 11)]
    c.poly(slab_outline, kur[1])

    # 3/4 Sunlit Tilted Top Armor Face of Torn Bulkhead Plate
    slab_top = [(15, 5), (30, 7), (34, 13), (31, 17), (19, 21), (11, 16), (12, 11)]
    c.poly(slab_top, ibu[5])
    # Top-left bright titanium sheen & orange sector identification stripe across plate
    c.line(15, 5, 29, 7, whi[5])
    c.line(12, 11, 15, 5, whi[6])
    # Stenciled orange hull hazard band torn across the slab
    c.poly([(13, 12), (31, 9), (32, 12), (12, 15)], org[3])
    c.line(13, 12, 30, 9, org[4])
    # Structural armor rivets along upper edge
    for rx, ry in [(16, 7), (20, 7), (24, 8), (28, 8)]:
        c.px(rx, ry, stl[2])
        c.px(rx - 1, ry, whi[6])

    # Thick Sheared Metal Cross-Section Thickness (front-bottom 3/4 edge of armor slab: y=17..25)
    slab_front = [(11, 17), (19, 21), (33, 18), (34, 22), (20, 25), (11, 20)]
    c.poly(slab_front, stl[2])
    c.line(11, 17, 19, 21, whi[5])  # gleaming torn titanium bevel
    c.line(20, 21, 32, 18, stl[5])

    # Deep Blast Scorch Crater & Torn Jagged Breach on Right Half of Slab (x=22..33, y=11..19)
    c.ellipse(27.0, 14.5, 5.0, 3.2, kur[2])
    c.ellipse(27.5, 14.5, 3.2, 2.0, kur[0])
    c.px(26, 14, org[2])  # residual heat tarnish
    c.px(29, 15, stl[5])  # curled jagged metal burr

    # 4) Smaller Overlapping Foreground Hull Plate Shard & Honeycomb Core (x=6..19, y=19..28)
    shard1 = [(6, 22), (14, 19), (19, 24), (12, 28), (5, 25)]
    c.poly(shard1, kur[1])
    c.poly([(7, 22), (14, 20), (17, 23), (12, 26), (6, 24)], cwh[4])
    c.line(7, 22, 14, 20, whi[6])
    c.line(7, 25, 12, 27, stl[3])
    c.hline(10, 14, 23, org[4])

    # 5) Foreground Jagged Scrap Triangle & Snapped Conduit Coupler on Right (x=27..42, y=20..28)
    shard2 = [(28, 23), (37, 20), (42, 24), (34, 28)]
    c.poly(shard2, kur[1])
    c.poly([(29, 23), (37, 21), (40, 24), (34, 26)], stl[4])
    c.line(29, 23, 37, 21, ibu[7])
    c.px(35, 23, kur[1])
    # Scattered sheared bolts & glowing broken sensor lens on deck
    c.rect(22, 27, 24, 28, stl[3])
    c.px(22, 27, whi[5])
    c.rect(42, 19, 44, 20, org[3])
    c.px(26, 26, gls[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-emg-flare (2x2 = 32x32, Class A)
# 비상 조명 삼각대·배터리 팩
# Portable tripod emergency worklight casting intense cool-white beam.
# ---------------------------------------------------------------------------
def make_emg_flare() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    org = R["orange"]
    grn = R["green"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Contact shadows under splayed tripod feet & battery pack
    c.ellipse(13.0, 28.0, 9.5, 2.5, asp[0])
    c.ellipse(23.5, 27.5, 5.5, 2.5, asp[0])

    # --- Three Splayed Telescoping Tripod Legs (y=18..29) ---
    # Rear-right leg (behind battery)
    c.line(14, 19, 20, 26, kur[2])
    # Front-left leg (x=5..13, y=19..29)
    c.line(13, 19, 5, 28, kur[1])
    c.line(12, 19, 5, 27, stl[4])
    c.rect(4, 27, 6, 29, org[3])  # high-vis rubberized foot pad
    c.px(4, 27, org[5])
    # Front-center/right leg (x=13..17, y=19..29)
    c.line(13, 20, 16, 28, kur[1])
    c.line(14, 20, 17, 28, stl[3])
    c.rect(15, 28, 17, 30, org[3])
    c.px(15, 28, org[4])
    # Horizontal tripod spider spreader brace at y=23
    c.hline(9, 16, 23, stl[2])

    # Telescoping Chrome Mast & Orange Locking Collar (x=12..14, y=12..21)
    c.rect(12, 12, 14, 20, kur[1])
    c.vline(13, 12, 20, stl[6])
    c.rect(11, 16, 15, 17, org[3])  # quick-release height lock collar
    c.px(12, 16, org[5])

    # --- Heavy Portable Lithium Battery Pack on Deck Beside Tripod (x=18..28, y=19..28) ---
    c.chamfer_rect(18, 19, 28, 28, 1, kur[1])
    # 3/4 Top plane of battery pack with molded carry handle (y=20..23)
    c.rect(19, 20, 27, 23, org[4])
    c.hline(21, 25, 20, kur[2])  # recessed handle bar
    c.hline(19, 27, 23, org[5])  # front top bevel
    # Front face of battery pack (y=24..27)
    c.rect(19, 24, 27, 27, kur[2])
    c.vline(19, 24, 27, org[3])
    c.vline(27, 24, 27, org[2])
    # Glowing green 3-bar battery charge indicator + power port
    for bx in (21, 22, 23):
        c.px(bx, 25, grn[5] if bx < 23 else grn[4])
    c.px(25, 25, gls[5])

    # Coiled power cable connecting battery pack up to floodlight head
    for px_c, py_c in [(18, 22), (16, 21), (15, 19), (15, 15), (15, 13)]:
        c.px(px_c, py_c, kur[2])

    # --- Twin-Array Armored LED Floodlight Head (x=5..21, y=2..12) ---
    # U-bracket yoke mount under lamp head
    c.hline(9, 17, 12, stl[3])
    # Lamp housing contour with high-vis orange shock-bumper corners
    c.chamfer_rect(5, 2, 21, 11, 1, kur[1])
    for cx0, cy0 in ((5, 2), (20, 2), (5, 10), (20, 10)):
        c.rect(cx0, cy0, cx0 + 1 if cx0 == 5 else cx0, cy0 + 1, org[4])

    # 3/4 Top Heat-Sink Finned Casing (y=3..5 -> 3px visible top plane of lamp head!)
    c.rect(6, 3, 20, 5, stl[4])
    for fx in range(7, 20, 2):
        c.px(fx, 3, stl[2])
        c.px(fx + 1, 4, stl[6])
    c.hline(6, 20, 5, whi[5])

    # Intense Cool-White & Ice-Cyan Dual LED Flood Array (x=6..20, y=6..10)
    c.rect(6, 6, 20, 10, gls[4])
    # Left & Right high-lumen reflector cells separated by center mullion (x=13)
    for lx0, lx1 in ((7, 12), (14, 19)):
        c.rect(lx0, 6, lx1, 9, gls[6])
        c.rect(lx0 + 1, 7, lx1 - 1, 8, whi[6])  # blinding pure cool-white LED core
        c.px(lx0, 9, blu[5])
    c.vline(13, 6, 10, stl[3])

    # Subtle crisp cyan-white light rim spill on top of tripod collar
    c.hline(12, 14, 12, gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-emg-kit (2x2 = 32x32, Class A)
# 선체 파손 응급 밀봉 폼·공구 케이스
# Bright orange waterproof hull-breach repair kit with sealant canisters.
# ---------------------------------------------------------------------------
def make_emg_kit() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    tel = R["teal"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.chamfer_rect(3, 26, 30, 30, 2, asp[0])

    # --- Molded Bright-Orange Waterproof Pelican Hull-Repair Case (x=2..21, y=8..28) ---
    c.chamfer_rect(2, 8, 21, 28, 2, org[0])

    # 3/4 Top Lid Plane (y=9..17 -> 9px deep top lid = 43% of case height!)
    c.chamfer_rect(3, 9, 20, 17, 1, org[4])
    c.hline(4, 19, 9, org[3])
    c.hline(4, 19, 17, org[5])  # bright sunlit front lid bevel
    # Molded structural Pelican ribs on left & right of top lid
    for rx in (5, 18):
        c.vline(rx, 10, 16, org[5])
        c.vline(rx + 1 if rx == 5 else rx - 1, 10, 16, org[3])
    # Stenciled white hull-patch emblem on recessed center lid plaque (x=8..15, y=11..15)
    c.rect(8, 11, 15, 15, kur[2])
    c.rect(9, 12, 14, 14, whi[5])
    c.px(10, 13, kur[2])
    c.px(13, 13, kur[2])

    # Spray-foam applicator gun resting diagonally across case lid top-right (x=13..22, y=6..11)
    c.rect(14, 7, 20, 9, kur[1])
    c.hline(15, 19, 8, stl[5])
    c.hline(12, 14, 8, stl[6])  # metal applicator nozzle tip
    c.vline(18, 9, 11, kur[2])  # pistol grip
    c.px(17, 8, tel[4])

    # Front Elevation of Waterproof Case (y=18..27)
    c.hline(3, 20, 18, org[1])  # waterproof O-ring lid seam
    c.rect(3, 19, 20, 27, org[3])
    c.vline(3, 19, 26, org[4])
    c.vline(20, 19, 26, org[2])
    # Heavy dark-slate double-throw latches & folding front carry handle
    for lx in (6, 16):
        c.rect(lx, 17, lx + 1, 21, kur[1])
        c.px(lx, 18, stl[4])
    # Molded dark rubberized front grip handle (x=9..14, y=21..24)
    c.rect(9, 21, 14, 24, kur[1])
    c.hline(10, 13, 22, stl[3])
    c.hline(10, 13, 23, org[2])
    # Bottom bumper ribs
    c.hline(5, 18, 26, org[2])

    # Small Titanium Hull Patch Plate leaning against front-left corner (x=1..8, y=21..29)
    c.chamfer_rect(1, 21, 8, 29, 1, kur[1])
    c.rect(2, 22, 7, 28, stl[4])
    c.hline(2, 7, 22, whi[5])
    c.vline(2, 22, 28, stl[5])
    # Corner rivet dots & adhesive orange gasket border
    for px_r, py_r in [(3, 23), (6, 23), (3, 27), (6, 27)]:
        c.px(px_r, py_r, kur[2])
    c.rect(4, 24, 5, 26, org[4])

    # --- Twin Pressurized Poly-Foam Sealant Canisters in Side Holster (x=21..29, y=6..28) ---
    # Side holster tray clipped to case
    c.rect(21, 19, 29, 28, kur[1])
    c.hline(22, 28, 20, stl[3])
    c.rect(22, 24, 28, 27, kur[2])

    # Rear canister (x=22..25, y=6..23) & Front-right canister (x=25..28, y=9..26)
    for idx, (cx0, y0, y1) in enumerate(((22, 6, 22), (25, 9, 25))):
        c.rect(cx0, y0 + 2, cx0 + 3, y1, kur[1])
        # 3/4 Rounded cylinder dome & spray valve cap
        c.rect(cx0 + 1, y0, cx0 + 2, y0 + 1, org[5] if idx == 1 else tel[4])
        c.hline(cx0, cx0 + 3, y0 + 2, whi[6])
        # Brushed aluminum + teal/amber chemical hazard bands
        c.vline(cx0, y0 + 3, y1 - 1, cwh[4])
        c.vline(cx0 + 1, y0 + 3, y1 - 1, whi[6])
        c.vline(cx0 + 2, y0 + 3, y1 - 1, cwh[3])
        c.vline(cx0 + 3, y0 + 3, y1 - 1, stl[2])
        # Chemical foam color band (teal poly-sealant + amber activator)
        band_col = tel[4] if idx == 0 else org[4]
        band_sh = tel[2] if idx == 0 else org[2]
        c.rect(cx0, y0 + 6, cx0 + 2, y0 + 9, band_col)
        c.vline(cx0 + 2, y0 + 6, y0 + 9, band_sh)
        c.px(cx0 + 1, y0 + 7, whi[6])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-emg-sign (2x2 = 32x32, Class A)
# 비상 대피로 발광 이동식 안내판
# Folding backlit safety A-frame board displaying glowing green exit chevron.
# ---------------------------------------------------------------------------
def make_emg_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    grn = R["green"]
    fol = R["foliage"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under front & rear splayed A-frame legs
    c.ellipse(16.5, 28.0, 11.5, 2.8, asp[0])

    # --- Rear Splayed A-Frame Support Leg & Folding Spreader Hinge (visible on right x=22..28, y=7..27) ---
    # Gives unmistakable 3D folding A-frame depth rather than a flat slab!
    c.poly([(21, 7), (24, 7), (28, 26), (25, 26)], kur[1])
    c.line(22, 8, 26, 25, stl[3])
    c.line(23, 8, 27, 25, stl[2])
    # Horizontal folding metal scissor-brace linking front & rear legs at y=20
    c.hline(21, 26, 20, stl[4])
    c.hline(21, 26, 21, kur[1])
    # Rear rubber foot pad
    c.rect(25, 25, 28, 27, kur[1])
    c.px(26, 26, org[3])

    # --- Front Sloped Backlit A-Frame Board (x=4..23, y=3..29) ---
    # 3/4 Top Hinge Crown & Carry Handle Slot (x=6..23, y=3..8 -> 6px visible top cap!)
    c.chamfer_rect(6, 3, 23, 8, 1, kur[1])
    c.rect(7, 4, 22, 7, whi[5])
    c.hline(7, 22, 4, cwh[3])
    c.hline(7, 22, 7, whi[6])  # crisp front top edge
    # Molded carry handle cutout slot in center of top cap
    c.hline(12, 17, 5, kur[1])
    c.hline(12, 17, 6, cwh[2])
    # Twin glowing emerald corner beacon LEDs on top hinge shoulders
    c.rect(7, 4, 8, 5, grn[5])
    c.rect(21, 4, 22, 5, grn[4])

    # Main Front Board Frame (x=4..22, y=8..27) — slight A-frame step-out toward bottom
    c.chamfer_rect(4, 8, 22, 27, 1, kur[1])
    c.rect(5, 8, 21, 26, whi[4])
    c.vline(5, 8, 26, whi[6])   # sunlit left frame rail
    c.vline(21, 8, 26, cwh[2])  # shaded right frame rail

    # Front left & right non-slip weighted feet (y=27..29)
    for fx in (5, 19):
        c.rect(fx, 27, fx + 2, 29, kur[1])
        c.hline(fx, fx + 2, 28, org[4])

    # --- Illuminated Emerald Backlit Matrix Screen (x=7..19, y=10..24) ---
    c.rect(6, 9, 20, 25, kur[2])
    c.rect(7, 10, 19, 24, grn[0])
    # Backlit inner bezel glow
    c.frame(7, 10, 19, 24, grn[2])

    # Top glowing green/white status header bar ("EXIT" micro-bars at y=11..12)
    c.hline(8, 18, 11, grn[3])
    for tx in (9, 11, 13, 15, 17):
        c.px(tx, 11, whi[6])
    c.hline(8, 18, 13, grn[1])

    # Bold Glowing Double Evacuation Chevron (`>>`) pointing right (y=15..22, x=8..18)
    # Chevron 1 (left: x=9..12) & Chevron 2 (right, brighter core: x=13..17)
    for dy in range(-3, 4):
        shift = 3 - abs(dy)
        ry = 18 + dy
        # Left chevron
        c.px(8 + shift, ry, grn[4])
        c.px(9 + shift, ry, grn[5])
        if abs(dy) <= 1:
            c.px(9 + shift, ry, whi[6])
        # Right main chevron
        c.px(12 + shift, ry, grn[4])
        c.px(13 + shift, ry, grn[5])
        c.px(14 + shift, ry, whi[6] if abs(dy) <= 2 else grn[5])
        if shift < 3:
            c.px(15 + shift, ry, fol[6])

    # Bottom reflective safety stripe across lower board skirt (y=26)
    for hx in range(6, 21):
        c.px(hx, 26, org[4] if (hx // 2) % 2 == 0 else kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-emg-crk-dc (3x2 = 48x32, Class C, decal=true)
# 선체 바닥 충격 균열·그을음(바닥)
# Walkable deck damage decal showing buckled plating and dark blast scorch.
# ---------------------------------------------------------------------------
def make_emg_crk_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    cha = R["cha"]
    ink = R["ink"]

    # Flat walkable floor decal (Class C): organic radial blast scorch + buckled deck plate cracks.
    # NO rectangular frame, NO vertical walls! Feathered multi-lobe soot clusters on transparent bg.

    # Outer medium-dark soot blast lobes
    lobes_outer = [
        (23.5, 16.0, 17.5, 10.5, asp[3]),
        (14.0, 13.0, 8.5, 5.0, asp[4]),
        (33.5, 18.5, 9.0, 5.2, asp[4]),
        (20.0, 22.0, 8.0, 4.2, asp[3]),
        (28.0, 10.0, 7.5, 4.0, asp[4]),
    ]
    for cx, cy, rx, ry, col in lobes_outer:
        c.ellipse(cx, cy, rx, ry, col)

    # Radial blast-scorch streaks & coherent soot tongues (2-3px wide clusters, never 1px noise)
    streaks = [
        [(23, 16), (5, 8), (6, 10), (23, 17)],
        [(23, 16), (42, 9), (43, 11), (24, 17)],
        [(23, 16), (43, 24), (41, 26), (22, 17)],
        [(23, 16), (7, 25), (9, 27), (24, 17)],
        [(23, 15), (16, 4), (19, 4), (24, 15)],
        [(23, 17), (30, 28), (27, 28), (22, 17)],
    ]
    for pts in streaks:
        c.poly(pts, asp[2])

    # Mid-dark carbonized blast ring
    c.ellipse(23.5, 16.0, 13.0, 7.5, asp[2])
    c.ellipse(19.0, 15.0, 7.0, 4.5, asp[1])
    c.ellipse(28.0, 17.0, 7.0, 4.5, asp[1])
    c.ellipse(23.5, 16.0, 9.0, 5.2, kur[1])

    # Buckled, Peeled-Up Metallic Deck Plating Flaps around the blast epicenter!
    # Left buckled deck plate flap
    c.poly([(13, 13), (21, 12), (20, 16), (12, 17)], stl[3])
    c.line(13, 13, 21, 12, ibu[6])  # sunlit bent metal lip
    c.line(12, 17, 20, 16, kur[1])
    # Lower-right buckled deck plate flap
    c.poly([(25, 17), (34, 16), (35, 20), (26, 21)], stl[2])
    c.line(26, 21, 35, 20, stl[5])  # curled bottom lip catching top-left light
    c.line(25, 17, 34, 16, kur[0])
    # Upper-right bent plate triangle
    c.poly([(24, 10), (31, 11), (27, 14)], ibu[4])
    c.line(24, 10, 31, 11, whi[4])

    # Deep dark blast epicenter pit & jagged radiating deck-seam fissures
    c.ellipse(23.5, 16.0, 5.2, 3.0, kur[0])
    c.ellipse(23.5, 16.0, 3.2, 1.8, ink[0])

    # Jagged radiating structural cracks with crisp 1px metallic edge highlights on sunlit side
    cracks = [
        [(21, 15), (16, 14), (11, 11), (7, 10)],
        [(26, 15), (31, 13), (36, 12), (40, 10)],
        [(25, 17), (29, 21), (35, 23), (39, 25)],
        [(21, 17), (17, 20), (13, 22), (9, 25)],
        [(23, 14), (22, 10), (19, 6)],
        [(24, 18), (25, 23), (27, 26)],
    ]
    for chain in cracks:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            c.line(x0, y0, x1, y1, ink[0])
            # Sunlit metallic lip 1px below/right of fissure
            c.px((x0 + x1) // 2, (y0 + y1) // 2 + 1, stl[5])
            c.px(x1, y1 + 1, ibu[5])

    # Subtle heat-oxidized rust/amber tarnish right around the blast core + popped rivet holes
    for ox, oy, oc in [
        (21, 16, org[1]), (22, 15, cha[3]), (25, 16, org[2]), (24, 17, cha[2]),
        (23, 15, org[3]), (15, 15, stl[5]), (18, 19, stl[4]), (30, 18, ibu[6]),
    ]:
        c.px(ox, oy, oc)

    # Popped deck plate rivets along horizontal deck seam (y=19..20)
    for rx in (11, 15, 32, 36):
        c.px(rx, 19, kur[0])
        c.px(rx + 1, 19, stl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-emg-pod", 3, 3, "Class A", make_emg_pod),
    ("sf-w03-emg-med", 3, 2, "Class A", make_emg_med),
    ("sf-w03-emg-bar", 4, 3, "Class A", make_emg_bar),
    ("sf-w03-emg-cone", 2, 1, "Class A", make_emg_cone),
    ("sf-w03-emg-spark", 2, 2, "Class A (hang)", make_emg_spark),
    ("sf-w03-emg-debris", 3, 2, "Class A", make_emg_debris),
    ("sf-w03-emg-flare", 2, 2, "Class A", make_emg_flare),
    ("sf-w03-emg-kit", 2, 2, "Class A", make_emg_kit),
    ("sf-w03-emg-sign", 2, 2, "Class A", make_emg_sign),
    ("sf-w03-emg-crk-dc", 3, 2, "Class C (decal)", make_emg_crk_dc),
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
        "SF03 Orbital Plaza & Industry - Batch sf03_b10 Emergency, Damaged Hull, Escape & Quarantine (4x QA + 1x | hunter-gate.json)",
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
