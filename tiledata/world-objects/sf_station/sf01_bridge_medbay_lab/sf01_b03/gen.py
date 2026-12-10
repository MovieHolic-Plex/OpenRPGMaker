#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b03.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b03
Title: 동면실·크라이오 캡슐·생체 배양 연구실 (10)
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

    def chamfer_rect(
        self, x0: int, y0: int, x1: int, y1: int, ch: int, col: tuple[int, int, int, int]
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                if dx + dy >= ch:
                    self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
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

    def shadow_under(
        self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]
    ) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-cryo-pod-h (3x2 = 48x32, Class A)
# Sleek white-and-titanium horizontal cryo-sleep chamber with frosted cyan
# glass canopy.
# ---------------------------------------------------------------------------
def make_cryo_pod_h() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    til = R["tile"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow (chamfered to match capsule)
    c.chamfer_rect(4, 26, 46, 29, 3, asp[0])
    c.hline(7, 44, 30, asp[1])

    # Heavy dark-titanium floor skids & shock-mount chassis (y=24..28)
    for sx0, sx1 in ((4, 15), (31, 42)):
        c.chamfer_rect(sx0, 24, sx1, 28, 1, stl[0])
        c.rect(sx0 + 1, 25, sx1 - 1, 27, stl[2])
        c.hline(sx0 + 1, sx1 - 1, 25, stl[4])
        c.px(sx0 + 2, 26, stl[5])
        c.px(sx1 - 2, 26, stl[1])
    # Central recessed deck cryo-glow bridge between skids (x=16..30, y=25..27)
    c.rect(16, 25, 30, 27, stl[0])
    c.hline(17, 29, 26, gls[3])
    c.hline(20, 26, 26, tel[4])

    # Main capsule outer silhouette (x=1..45, y=4..25)
    c.chamfer_rect(1, 4, 45, 25, 3, stl[0])

    # Front elevation: molded porcelain-white polymer lower hull (y=16..24)
    c.chamfer_rect(2, 16, 44, 24, 2, wht[3])
    c.hline(3, 43, 16, stl[1])  # dark rubber canopy seal gasket
    c.hline(3, 43, 17, wht[5])  # sunlit upper hull shoulder
    c.hline(3, 28, 18, wht[4])
    c.hline(3, 43, 23, cwt[1])  # lower bevel shadow
    c.hline(4, 42, 24, stl[2])  # titanium rub-rail
    # Subtle right-end cylindrical turn shadow
    c.rect(40, 17, 44, 23, cwt[2])
    c.vline(44, 17, 22, cwt[0])

    # Hull front elevation instrumentation:
    # (a) Left cryo-hose manifold socket (x=5..10, y=19..22)
    c.rect(5, 19, 10, 22, stl[1])
    c.px(6, 20, tel[4])
    c.px(7, 20, gls[6])
    c.px(9, 20, stl[5])
    c.line(6, 22, 4, 26, stl[2])  # braided cryo feed hose to deck
    c.px(5, 24, tel[3])
    # (b) Emergency manual release lever (x=13..16, y=19..21)
    c.rect(13, 19, 16, 21, org[1])
    c.hline(14, 15, 20, org[4])
    c.px(14, 19, org[5])
    # (c) Central vitals lightbar & telemetry panel (x=19..33, y=19..22)
    c.rect(19, 19, 33, 22, gls[0])
    c.hline(20, 32, 19, stl[3])
    for vx, vcol in ((20, tel[5]), (21, gls[6]), (22, tel[4]), (24, tel[5]), (25, tel[3])):
        c.px(vx, 20, vcol)
    c.hline(20, 27, 21, gls[3])
    c.px(29, 20, grn[4])
    c.px(31, 20, blu[4])
    c.px(31, 21, tel[4])
    # (d) Right pressure-relief louvers (x=36..41, y=19..22)
    for ly in (19, 21):
        c.hline(36, 41, ly, stl[1])
        c.hline(36, 41, ly + 1, cwt[2])

    # 3/4 Top Plane (y=4..15 -> 12px deep top plane!)
    # Left porcelain-white head cowling (x=2..11, y=5..15)
    c.chamfer_rect(2, 5, 11, 15, 2, wht[4])
    c.hline(4, 10, 5, wht[6])
    c.hline(3, 10, 6, wht[5])
    c.vline(3, 6, 13, wht[5])
    c.vline(11, 5, 15, cwt[0])  # head cowling seam
    # Recessed neural/cryo crown port on top of head shroud
    c.rect(5, 8, 9, 12, cwt[2])
    c.rect(6, 9, 8, 11, stl[1])
    c.px(7, 10, tel[5])
    c.px(6, 9, gls[6])

    # Right brushed-titanium foot end-cap (x=39..44, y=5..15)
    c.chamfer_rect(39, 5, 44, 15, 2, stl[4])
    c.hline(39, 42, 5, stl[6])
    c.vline(39, 5, 15, stl[1])
    # Mini angled foot telemetry window
    c.rect(40, 8, 42, 12, gls[0])
    c.px(41, 9, tel[5])
    c.px(41, 11, tel[4])

    # Center Frosted Cyan Glass Canopy (x=12..38, y=5..15)
    c.chamfer_rect(12, 5, 38, 15, 2, stl[5])  # brushed platinum canopy frame
    c.hline(14, 36, 5, wht[6])                # sunlit rear-top canopy rim
    c.hline(13, 37, 15, stl[3])               # front canopy rim
    c.chamfer_rect(13, 6, 37, 14, 1, gls[1])  # inner dark cryo-glass seal
    c.rect(14, 7, 36, 13, gls[3])             # translucent cyan glass base
    c.rect(15, 8, 35, 12, gls[4])             # luminous frosted core

    # Subtle cryo-sleeper headrest & insulated torso silhouette inside pod
    c.rect(15, 8, 18, 12, til[2])             # ergonomic cryo pillow
    c.rect(17, 9, 20, 11, gls[5])             # sleeper frosted helmet/head hint
    c.rect(21, 8, 31, 12, gls[2])             # sleeper thermal chest wrap
    c.hline(22, 30, 9, tel[3])                # inner bio-stasis field glow
    c.px(23, 10, tel[5])
    c.px(28, 10, tel[4])

    # Transverse titanium reinforcement rib arching over canopy at x=25..26
    c.vline(25, 5, 15, stl[2])
    c.vline(26, 5, 15, stl[5])
    c.px(26, 6, wht[6])

    # Frost rime crystals & crisp diagonal specular glare across glass canopy
    for fx, fy, fc in [
        (14, 7, gls[6]), (15, 7, wht[6]), (16, 7, gls[5]), (14, 8, gls[5]),
        (17, 8, wht[6]), (18, 9, gls[6]), (19, 10, gls[5]),
        (28, 7, wht[6]), (29, 7, gls[6]), (29, 8, wht[6]), (30, 9, gls[6]), (31, 10, gls[5]),
        (35, 7, gls[5]), (36, 8, gls[5]), (35, 13, gls[5]), (36, 13, wht[5]),
        (14, 13, gls[5]), (15, 13, cwt[4]), (22, 13, gls[5]), (33, 12, gls[5]),
    ]:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-cryo-bank (3x3 = 48x48, Class A)
# Twin vertical glass specimen cylinders filled with luminous teal nutrient
# fluid and hoses.
# ---------------------------------------------------------------------------
def make_cryo_bank() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    fol = R["foliage"]
    org = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Bottom-right ground contact shadow
    c.chamfer_rect(4, 43, 46, 46, 3, asp[0])
    c.hline(6, 44, 47, asp[1])

    # Shared heavy titanium manifold deck platform (x=2..45, y=39..45)
    c.chamfer_rect(2, 39, 45, 45, 2, stl[0])
    c.chamfer_rect(3, 40, 44, 44, 1, stl[2])
    c.hline(4, 43, 40, stl[4])
    c.hline(4, 43, 44, stl[1])
    # Corner hazard micro-markers on deck plinth
    for hx in (4, 6, 41, 43):
        c.px(hx, 43, org[4])
        c.px(hx + 1, 43, kur[1])

    # Central cryo-umbilical spine connecting the twin vats (x=20..27, y=6..40)
    c.rect(20, 7, 27, 40, stl[0])
    c.rect(21, 8, 26, 39, stl[2])
    c.vline(22, 8, 39, stl[4])
    c.vline(23, 9, 38, tel[2])  # central nutrient riser tube
    c.vline(24, 9, 38, tel[4])
    c.vline(25, 8, 39, stl[1])
    # Central manifold valve box at y=22..26
    c.rect(20, 22, 27, 26, stl[1])
    c.rect(21, 23, 26, 25, stl[3])
    c.px(22, 24, gls[6])
    c.px(23, 24, tel[5])
    c.px(25, 24, org[4])

    # Render Twin Vertical Bio-Specimen Cylinders: Left (cx=12, x=4..20), Right (cx=35, x=27..43)
    for idx, (vx0, vx1, cx) in enumerate(((4, 20, 12), (27, 43, 35))):
        # Lower octagonal white-and-titanium containment pedestal (y=34..42)
        c.chamfer_rect(vx0 - 1, 34, vx1 + 1, 42, 2, stl[0])
        c.chamfer_rect(vx0, 35, vx1, 41, 1, wht[3])
        c.hline(vx0, vx1, 35, wht[5])
        c.hline(vx0, vx1, 36, cwt[3])
        c.vline(vx0, 36, 40, wht[5])
        c.vline(vx1, 36, 40, cwt[1])
        c.hline(vx0 + 1, vx1 - 1, 41, stl[2])
        # Recessed bio-monitor readout on pedestal front
        c.rect(cx - 4, 37, cx + 4, 40, gls[0])
        c.hline(cx - 3, cx + 1, 38, tel[5])
        c.px(cx - 1, 39, tel[3])
        c.px(cx + 3, 38, grn[4] if idx == 0 else org[4])

        # Vertical Glass Cylinder filled with luminous teal nutrient fluid (y=10..34)
        for y in range(10, 35):
            c.px(vx0, y, tel[0])
            c.px(vx1, y, tel[0])
            for x in range(vx0 + 1, vx1):
                dx = x - cx  # -7..+7
                if dx <= -6:
                    col = tel[2]
                elif dx in (-5, -4):
                    col = tel[4]
                elif dx in (-3, -2, -1):
                    col = tel[3]
                elif dx in (0, 1, 2):
                    col = tel[2]
                elif dx in (3, 4, 5):
                    col = tel[1]
                else:
                    col = gls[2]  # subtle rim bounce on right glass edge
                c.px(x, y, col)

        # Lower elliptical inner tank floor glow (y=33..34)
        c.ellipse(cx, 33.5, 6.8, 1.6, tel[4])
        c.hline(cx - 4, cx + 3, 34, tel[5])

        # 3/4 Top Fluid Meniscus Surface inside glass below dome (y=11..13)
        c.ellipse(cx, 12.0, 7.2, 2.0, tel[4])
        c.ellipse(cx, 12.0, 5.5, 1.2, tel[5])
        c.hline(cx - 4, cx + 2, 11, gls[6])

        # Suspended Bio-Specimen inside vat (y=16..30)
        c.vline(cx, 13, 17, stl[2])  # top umbilical tether
        if idx == 0:
            # Left Vat: Curled bioluminescent xeno-embryo / neural organoid
            c.ellipse(cx, 22, 3.6, 4.8, fol[2])
            c.ellipse(cx - 0.5, 21.5, 2.6, 3.6, pnk[2])
            c.ellipse(cx - 0.5, 21.0, 1.8, 2.4, pnk[4])
            c.px(cx - 1, 20, pnk[5])
            c.px(cx, 20, wht[6])
            c.px(cx + 1, 23, pnk[3])
            c.px(cx, 25, pnk[4])
            # Trailing neural filaments
            c.line(cx - 1, 25, cx - 2, 29, tel[5])
            c.line(cx + 1, 25, cx + 2, 28, pnk[3])
        else:
            # Right Vat: Segmented luminous spire-pod / bio-flora core
            c.ellipse(cx, 23, 3.5, 5.2, fol[1])
            c.ellipse(cx, 22.5, 2.5, 4.0, grn[3])
            c.rect(cx - 1, 20, cx + 1, 25, grn[4])
            c.px(cx, 19, grn[5])
            c.px(cx, 21, wht[6])
            c.px(cx - 1, 23, pnk[4])
            c.px(cx + 1, 22, pnk[4])
            c.px(cx, 24, grn[5])
            c.line(cx, 26, cx - 1, 30, grn[4])
            c.line(cx + 1, 26, cx + 2, 29, tel[5])

        # Mid-height titanium sensor clamp ring (y=24)
        c.hline(vx0, vx1, 24, stl[1])
        c.hline(vx0 + 2, vx1 - 2, 24, stl[3])
        c.hline(vx0 + 3, cx - 1, 24, stl[5])
        c.px(cx + 3, 24, tel[5])

        # Rising nutrient micro-bubbles & crisp left glass specular highlight
        for bx, by, bc in [
            (cx - 3, 16, wht[6]), (cx + 3, 18, tel[5]), (cx - 2, 28, gls[6]),
            (cx + 2, 30, tel[5]), (cx - 4, 22, gls[6]), (cx + 1, 15, wht[6]),
        ]:
            c.px(bx, by, bc)
        c.vline(vx0 + 2, 13, 23, gls[6])
        c.vline(vx0 + 2, 25, 32, gls[6])
        c.vline(vx0 + 3, 14, 19, wht[6])

        # True 3/4 Top Elliptical Titanium Dome Cap (cy=7.5, rx=8.8, ry=4.3)
        c.ellipse(cx, 7.5, 8.8, 4.3, stl[0])
        c.ellipse(cx, 7.3, 7.8, 3.4, cwt[3])
        c.ellipse(cx - 1.5, 6.6, 5.2, 2.2, wht[5])
        c.hline(cx - 4, cx, 5, wht[6])
        # Concentric top pressure hatch & cyan seal ring
        c.ellipse(cx, 7.2, 3.8, 1.6, stl[2])
        c.hline(cx - 2, cx + 2, 7, tel[5])
        c.px(cx, 6, stl[5])

    # Overhead braided cryo-umbilical hoses arching from twin dome caps into central spine
    c.line(12, 6, 17, 4, kur[1])
    c.line(17, 4, 22, 8, kur[1])
    c.line(13, 6, 17, 5, stl[4])
    c.line(17, 5, 22, 9, tel[4])

    c.line(35, 6, 30, 4, kur[1])
    c.line(30, 4, 25, 8, kur[1])
    c.line(34, 6, 30, 5, stl[4])
    c.line(30, 5, 25, 9, tel[4])

    # Braided deck feed hoses curving across front platform
    c.line(8, 41, 14, 44, kur[1])
    c.hline(14, 21, 44, kur[2])
    c.px(16, 44, tel[3])
    c.line(39, 41, 33, 44, kur[1])
    c.hline(26, 33, 44, kur[2])
    c.px(30, 44, tel[3])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-cryo-mon (3x2 = 48x32, Class A)
# Cool grey cryo-bay control console showing four frosted vital-sign wave
# screens.
# ---------------------------------------------------------------------------
def make_cryo_mon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    cwt = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 26, 46, 29, 2, asp[0])
    c.hline(6, 44, 30, asp[1])

    # Lower Front Elevation (y=21..28): Sculpted side cowling pillars & recessed central bay
    c.chamfer_rect(3, 21, 44, 28, 2, stl[0])
    # Central recessed computer/legroom bay (x=13..34, y=22..27)
    c.rect(13, 22, 34, 27, asp[0])
    c.rect(14, 22, 33, 26, stl[1])
    for gx in range(16, 32, 3):
        c.vline(gx, 23, 25, asp[0])
        c.px(gx + 1, 24, stl[3])
    c.hline(15, 32, 22, tel[2])  # subtle cyan under-console glow
    c.hline(18, 29, 26, gls[3])  # frosted cryo conduit pipe

    # Left & Right angled support cowlings (x=4..12 and x=35..43)
    for lx0, lx1, is_left in ((4, 12, True), (35, 43, False)):
        c.rect(lx0, 22, lx1, 27, con[3] if is_left else con[2])
        c.vline(lx0, 22, 27, cwt[4] if is_left else con[3])
        c.vline(lx1, 22, 27, con[1])
        c.hline(lx0, lx1, 27, stl[2])
        # Vertical glowing cryo status light pipe
        mid_x = (lx0 + lx1) // 2
        c.vline(mid_x, 23, 26, gls[1])
        c.vline(mid_x, 23, 25, tel[4])
        c.px(mid_x, 23, gls[6])

    # Upper Angled Monitor Bank Housing (x=4..43, y=3..15)
    c.chamfer_rect(4, 3, 43, 16, 2, stl[0])
    # Visible 3/4 Top Plane of monitor hood (y=4..7)
    c.chamfer_rect(5, 4, 42, 7, 1, cwt[3])
    c.hline(6, 41, 4, cwt[2])
    c.hline(6, 41, 7, cwt[5])  # sunlit front edge of upper hood
    # Cooling louver dots & 4 pod-channel beacon LEDs on top hood
    for bx, bcol in ((9, tel[5]), (18, tel[5]), (29, grn[4]), (38, org[4])):
        c.px(bx - 1, 5, stl[1])
        c.px(bx, 5, bcol)
        c.px(bx + 1, 5, stl[1])

    # Monitor bezel face (x=5..42, y=8..15)
    c.rect(5, 8, 42, 15, con[2])
    c.vline(23, 8, 15, stl[1])
    c.vline(24, 8, 15, stl[3])
    c.px(23, 10, tel[5])
    c.px(23, 12, gls[5])

    # Four Frosted Vital-Sign Wave Screens (y=9..14)
    screens = [
        (6, 13, [12, 12, 10, 13, 11, 12, 12, 12], tel[4], gls[6]),
        (15, 22, [12, 11, 12, 10, 13, 12, 11, 12], tel[4], tel[5]),
        (25, 32, [12, 12, 11, 12, 10, 13, 12, 12], grn[4], tel[5]),
        (34, 41, [13, 11, 13, 10, 13, 11, 12, 13], org[4], org[5]),
    ]
    for sx0, sx1, wave, wcol, pkcol in screens:
        c.rect(sx0, 9, sx1, 14, gls[0])
        # Frosted ice-cyan top header bar & corner frost rime
        c.hline(sx0, sx1, 9, gls[4])
        c.px(sx0, 9, wht[6])
        c.px(sx0 + 1, 9, gls[6])
        c.px(sx1, 14, gls[3])
        # Vital-sign ECG/EEG waveform trace
        for i, wy in enumerate(wave):
            px_x = sx0 + i
            c.px(px_x, wy, pkcol if wy == 10 else wcol)
            if wy == 10:
                c.px(px_x, 11, wcol)

    # Jutting Sloped 3/4 Operator Control Deck (x=2..45, y=16..21 -> 6px deep top plane)
    c.chamfer_rect(2, 16, 45, 21, 2, stl[0])
    c.chamfer_rect(3, 16, 44, 20, 1, con[4])
    c.hline(4, 43, 16, con[3])   # rear seam under screens
    c.hline(4, 43, 20, cwt[5])   # crisp sunlit front console lip
    c.hline(3, 44, 21, stl[1])   # overhang shadow onto lower pedestals

    # Backlit cyan touchpads, sliders, rotary dial & red emergency thaw switch
    # Left touch matrix (x=5..15, y=17..19)
    c.rect(5, 17, 15, 19, gls[1])
    for kx in range(6, 15, 2):
        c.px(kx, 17, gls[5])
        c.px(kx, 18, tel[4])
    # Red emergency cryo-thaw key (x=17..18, y=18..19)
    c.rect(17, 18, 18, 19, red[2])
    c.px(17, 18, red[4])
    # Center master rotary jog-wheel & sliders (x=20..28, y=17..19)
    c.rect(20, 17, 24, 19, stl[2])
    c.rect(21, 17, 23, 19, stl[5])
    c.px(22, 18, tel[5])
    c.vline(26, 17, 19, gls[5])
    c.vline(28, 17, 19, tel[4])
    # Right frosted telemetry touchpad (x=31..42, y=17..19)
    c.rect(31, 17, 42, 19, gls[1])
    c.hline(32, 38, 18, tel[4])
    c.px(40, 18, org[4])
    c.px(33, 17, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-cryo-coolant (2x3 = 32x48, Class A)
# Frosted insulated metallic cryogenic cylinder wrapped in ice-rimed copper
# valves.
# ---------------------------------------------------------------------------
def make_cryo_coolant() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 43, 29, 46, 2, asp[0])
    c.hline(6, 28, 47, asp[1])

    # Heavy octagonal steel deck skid & mounting lugs (x=3..27, y=38..45)
    c.chamfer_rect(3, 38, 27, 45, 2, stl[0])
    c.chamfer_rect(4, 39, 26, 44, 1, stl[2])
    c.hline(5, 25, 39, stl[4])
    for lx in (5, 13, 22):
        c.rect(lx, 42, lx + 2, 44, stl[3])
        c.px(lx + 1, 42, stl[5])
        c.px(lx + 1, 44, stl[1])

    # Main Insulated Cryogenic Cylinder (x=5..23, y=9..39, cx=14)
    for y in range(10, 40):
        c.px(5, y, stl[0])
        c.px(23, y, stl[0])
        for x in range(6, 23):
            if x == 6:
                col = stl[3]
            elif x in (7, 8):
                col = cwt[4]
            elif x in (9, 10, 11):
                col = cwt[5]
            elif x in (12, 13, 14):
                col = cwt[3]
            elif x in (15, 16, 17):
                col = til[4]
            elif x in (18, 19, 20):
                col = stl[2]
            else:
                col = stl[1]
            c.px(x, y, col)

    # Rounded cylindrical bottom skirt contour
    c.hline(6, 22, 39, stl[1])
    c.hline(8, 19, 39, stl[3])

    # True 3/4 Elliptical Domed Tank Crown (cx=14, cy=10, rx=9, ry=4.5)
    c.ellipse(14, 10.0, 9.0, 4.5, stl[0])
    c.ellipse(14, 9.8, 8.0, 3.6, cwt[3])
    c.ellipse(12.5, 9.0, 5.5, 2.4, cwt[5])
    c.ellipse(11.0, 8.5, 3.0, 1.3, wht[6])
    # Front 3/4 dome collar rim & frost accumulation (y=13..14)
    c.hline(8, 20, 13, gls[5])
    c.hline(10, 17, 14, wht[6])

    # Top Copper Pressure Manifold Tree & Dial Gauge (y=2..9)
    c.rect(13, 4, 15, 9, org[1])
    c.vline(14, 4, 9, org[4])
    c.hline(9, 21, 5, org[2])
    c.hline(9, 21, 4, org[4])
    c.px(14, 3, cha[6])
    # Round analog pressure dial gauge on top-left (x=7..10, y=2..5)
    c.rect(7, 2, 10, 5, stl[0])
    c.rect(8, 3, 9, 4, wht[6])
    c.px(9, 3, red[3])
    # Right brass safety blow-off valve + tiny cold vapor wisp (x=19..22, y=2..5)
    c.rect(19, 3, 21, 5, cha[3])
    c.px(20, 3, cha[6])
    c.px(22, 2, gls[6])
    c.px(23, 2, wht[6])

    # External Right-Side Copper & Frost-Insulated Downcomer Pipe (x=23..27, y=13..40)
    c.rect(23, 13, 26, 15, org[2])
    c.hline(23, 26, 13, org[4])
    c.rect(25, 14, 27, 40, stl[0])
    for py in range(15, 40):
        # Alternate copper pipe joints and thick white ice-foam sleeves
        if 18 <= py <= 23 or 29 <= py <= 35:
            c.px(25, py, gls[5])
            c.px(26, py, wht[6])
        else:
            c.px(25, py, org[4])
            c.px(26, py, org[2])

    # Cryo LN2 blue hazard diamond stenciled on upper-left cylinder (x=8..12, y=15..18)
    c.px(10, 15, blu[4])
    c.hline(9, 11, 16, blu[3])
    c.px(10, 16, wht[6])
    c.hline(9, 11, 17, blu[2])
    c.px(10, 18, blu[1])

    # Curved Welded Seams encrusted with Thick Ice Rime & Icicles (y=19..21 and y=30..32)
    for sy in (19, 30):
        for sx in range(6, 23):
            bow = 1 if 9 <= sx <= 19 else 0
            c.px(sx, sy + bow, stl[1])
            c.px(sx, sy + bow + 1, gls[5] if sx % 2 == 0 else wht[6])
        # Hanging icicle teeth
        for ix, ilen in ((8, 2), (12, 3), (15, 2), (20, 2)):
            for dy in range(1, ilen + 1):
                c.px(ix, sy + 1 + dy, wht[6] if dy == 1 else gls[6])

    # Vertical Frosted Sight-Glass Level Gauge (x=17..19, y=15..33)
    c.rect(17, 15, 19, 33, stl[1])
    c.hline(17, 19, 15, org[4])
    c.hline(17, 19, 33, org[3])
    c.vline(18, 16, 21, gls[1])
    c.vline(18, 22, 32, tel[4])
    c.vline(18, 24, 30, gls[6])

    # Wrap-Around Copper Valve Manifold & Circular Handwheel (y=24..28, cx=11, cy=26)
    c.hline(6, 24, 25, org[3])
    c.hline(6, 24, 26, org[1])
    # Copper handwheel at (11, 25)
    c.ellipse(11, 25, 3.2, 3.2, org[1])
    c.ellipse(11, 25, 2.3, 2.3, org[4])
    c.px(11, 25, cha[6])
    c.px(10, 23, wht[6])  # frost rime perched on top of copper wheel
    c.px(11, 23, gls[6])
    c.px(12, 24, org[5])

    # Base frost crust around cylinder skirt (y=38..41)
    for fx, fy, fc in [
        (6, 39, wht[6]), (7, 40, gls[6]), (8, 39, gls[5]), (11, 40, wht[6]),
        (12, 41, gls[5]), (16, 40, gls[6]), (17, 39, wht[5]), (21, 40, gls[5]),
        (24, 40, wht[6]), (25, 41, gls[6]),
    ]:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-lab-micro (3x2 = 48x32, Class A)
# White laboratory bench loaded with holographic gene-sequencer, microscope,
# and petri trays.
# ---------------------------------------------------------------------------
def make_lab_micro() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    blu = R["blue"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 27, 46, 29, 2, asp[0])
    c.hline(5, 45, 30, asp[1])

    # White Modular Lab Bench Base & 3/4 Worktop (x=2..45, y=10..28)
    c.chamfer_rect(2, 10, 45, 28, 1, cwt[0])

    # Front Elevation (y=19..28):
    # Left 3-drawer sterile unit (x=3..17, y=19..27)
    c.rect(3, 19, 17, 27, wht[3])
    c.vline(3, 19, 27, wht[5])
    c.vline(17, 19, 27, cwt[1])
    for dy in (21, 24):
        c.hline(4, 16, dy, cwt[1])
        c.hline(4, 16, dy + 1, wht[4])
    for hy in (20, 23, 26):
        c.hline(8, 12, hy, stl[3])
    c.px(5, 20, tel[4])

    # Center recessed knee alcove & power conduit (x=18..29, y=19..27)
    c.rect(18, 19, 29, 27, asp[0])
    c.rect(19, 20, 28, 26, stl[1])
    c.hline(19, 28, 19, tel[4])  # cyan under-desk LED strip
    c.hline(18, 29, 26, stl[3])  # stainless footrest bar
    c.px(23, 23, gls[5])
    c.px(24, 23, tel[4])

    # Right chilled glass-door sample cabinet (x=30..44, y=19..27)
    c.rect(30, 19, 44, 27, wht[3])
    c.vline(30, 19, 27, wht[4])
    c.vline(44, 19, 27, cwt[1])
    c.rect(32, 20, 42, 25, stl[1])
    c.rect(33, 21, 41, 24, gls[1])
    # Tiny glowing reagent vials inside cabinet window
    for vx, vcol in ((34, tel[4]), (36, blu[4]), (38, pnk[4]), (40, tel[5])):
        c.vline(vx, 22, 24, vcol)
        c.px(vx, 21, wht[5])
    c.hline(4, 43, 28, stl[1])  # dark titanium toe-kick

    # Visible 3/4 Flat Benchtop Surface (x=3..44, y=10..18 -> 9px deep!)
    c.rect(3, 10, 44, 17, wht[5])
    c.hline(3, 44, 10, wht[4])
    c.hline(3, 44, 17, wht[6])  # crisp sunlit front bench lip
    c.hline(3, 44, 18, cwt[1])  # benchtop overhang shadow
    # Dark slate chemical-resistant worktop inset (x=5..42, y=11..15)
    c.rect(5, 11, 42, 15, til[1])
    c.hline(5, 42, 11, til[0])
    c.hline(5, 42, 15, til[2])

    # Instrument 1 (Left, x=5..15, y=2..16): Electron Microscope
    c.rect(6, 14, 14, 16, stl[1])
    c.hline(7, 13, 14, wht[5])
    # Curved white C-arm column
    c.rect(5, 5, 8, 14, cwt[0])
    c.rect(6, 6, 7, 13, wht[5])
    c.vline(6, 6, 12, wht[6])
    # Upper optical head & dark binocular eyepieces (y=2..8)
    c.rect(6, 3, 13, 8, cwt[0])
    c.rect(7, 4, 12, 7, wht[4])
    c.hline(7, 11, 4, wht[6])
    c.rect(11, 2, 14, 4, kur[1])  # angled eyepieces
    c.px(13, 2, gls[5])
    c.px(14, 3, kur[3])
    # Silver objective lens turret & glowing cyan slide stage
    c.rect(10, 8, 12, 10, stl[4])
    c.px(11, 10, stl[6])
    c.hline(8, 14, 12, stl[2])
    c.hline(10, 12, 12, tel[5])
    c.px(11, 11, wht[6])  # laser beam on specimen slide

    # Instrument 2 (Center, x=18..30, y=1..16): Holographic DNA Gene-Sequencer
    c.chamfer_rect(18, 12, 30, 16, 1, stl[0])
    c.rect(19, 13, 29, 15, stl[3])
    c.hline(20, 28, 13, tel[5])  # glowing projector slot
    c.px(20, 15, org[4])
    c.px(28, 15, gls[5])
    # Translucent holo-frame corner brackets (y=1..12)
    for hx in (19, 29):
        c.vline(hx, 2, 11, gls[2])
        c.px(hx, 1, gls[5])
        c.px(hx, 11, gls[5])
    # Intertwining Cyan & Magenta-Pink DNA Double-Helix Hologram (y=2..11)
    helix_rows = [
        (2, 22, 26),
        (3, 21, 27),
        (4, 22, 26),
        (5, 24, 24),  # crossover node
        (6, 26, 22),
        (7, 27, 21),
        (8, 26, 22),
        (9, 24, 24),  # crossover node
        (10, 22, 26),
        (11, 21, 27),
    ]
    for hy, x_cy, x_pk in helix_rows:
        if x_cy == x_pk:
            c.px(x_cy, hy, wht[6])
            c.px(x_cy - 1, hy, tel[4])
            c.px(x_cy + 1, hy, pnk[4])
        else:
            lo, hi = min(x_cy, x_pk), max(x_cy, x_pk)
            if hy % 2 == 1:
                for rx in range(lo + 1, hi):
                    c.px(rx, hy, tel[3] if rx <= 24 else pnk[3])
            c.px(x_cy, hy, gls[6] if hy % 2 == 0 else tel[5])
            c.px(x_pk, hy, pnk[5] if hy % 2 == 0 else pnk[4])

    # Instrument 3 (Right, x=32..43, y=7..16): Petri Dish Tray & Micropipette Rack
    c.rect(32, 12, 42, 16, stl[1])
    c.rect(33, 13, 41, 15, stl[4])
    # Three round petri dishes with colorful alien bio-cultures
    for px0, py0, col_c in ((34, 13, pnk[4]), (38, 12, tel[5]), (37, 14, org[4])):
        c.rect(px0, py0, px0 + 2, py0 + 1, gls[5])
        c.px(px0 + 1, py0, col_c)
    # Rear-right vertical micropipette stand (x=40..43, y=7..12)
    c.vline(42, 7, 12, stl[2])
    c.hline(40, 43, 8, stl[5])
    c.vline(40, 8, 11, blu[4])
    c.vline(41, 8, 11, wht[6])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-lab-centri (2x2 = 32x32, Class A)
# Compact scientific counter with glowing blue sample centrifuge and
# test-tube carousel.
# ---------------------------------------------------------------------------
def make_lab_centri() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    pnk = R["pink"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 27, 30, 29, 2, asp[0])
    c.hline(5, 29, 30, asp[1])

    # Compact Cleanroom Lab Counter (x=2..29, y=10..28)
    c.chamfer_rect(2, 10, 29, 28, 1, cwt[0])

    # Front Elevation (y=19..28): Twin chilled glass-window reagent drawers
    c.rect(3, 19, 28, 27, wht[3])
    c.vline(3, 19, 27, wht[5])
    c.vline(28, 19, 27, cwt[1])
    c.vline(15, 19, 27, cwt[1])
    c.vline(16, 19, 27, wht[4])
    for dx0, dx1 in ((5, 13), (18, 26)):
        c.hline(dx0 + 1, dx1 - 1, 20, stl[3])  # brushed drawer pull
        c.rect(dx0, 22, dx1, 26, stl[1])
        c.rect(dx0 + 1, 23, dx1 - 1, 25, gls[1])
    # Glowing reagent ampoules visible inside chilled windows
    for vx, vcol in ((6, blu[5]), (8, tel[4]), (11, blu[4]), (19, tel[5]), (21, pnk[4]), (24, grn[4])):
        c.vline(vx, 23, 25, vcol)
    c.hline(4, 27, 28, stl[1])  # dark-titanium toe kick

    # Visible 3/4 Benchtop Plane (x=3..28, y=10..18 -> 9px deep)
    c.rect(3, 10, 28, 17, wht[5])
    c.hline(3, 28, 17, wht[6])
    c.hline(3, 28, 18, cwt[1])
    c.rect(4, 11, 27, 15, til[1])

    # Left Instrument (x=4..17, y=4..16): Glowing Blue Sample Centrifuge
    c.chamfer_rect(4, 6, 17, 16, 2, cwt[0])
    c.chamfer_rect(5, 7, 16, 15, 1, wht[4])
    c.vline(5, 8, 14, wht[6])
    # Front angled RPM digital panel (y=13..15)
    c.rect(6, 13, 15, 15, stl[2])
    c.rect(7, 14, 11, 15, nav[0])
    c.px(8, 14, tel[5])
    c.px(10, 14, gls[6])
    c.px(13, 14, grn[4])
    c.px(14, 14, org[4])
    # Circular Domed Glowing Blue Rotor Lid (cx=10.5, cy=8.5, rx=5.5, ry=3.8)
    c.ellipse(10.5, 8.5, 5.6, 3.8, blu[0])
    c.ellipse(10.5, 8.5, 4.7, 3.0, blu[3])
    c.ellipse(10.5, 8.5, 3.4, 2.1, blu[4])
    # Spinning radial micro-tubes & central chrome spindle inside blue dome
    for tx, ty, tcol in [
        (8, 8, gls[6]), (13, 8, tel[5]), (9, 7, wht[6]),
        (12, 7, gls[6]), (9, 10, tel[5]), (12, 10, gls[5]),
    ]:
        c.px(tx, ty, tcol)
    c.rect(10, 8, 11, 9, wht[6])  # rotor hub + dome glint
    c.px(8, 6, wht[6])

    # Right Instrument (x=19..27, y=5..16): Rotary Test-Tube Carousel Mixer
    c.chamfer_rect(19, 12, 27, 16, 1, stl[0])
    c.rect(20, 13, 26, 15, stl[3])
    c.hline(20, 26, 13, stl[4])
    c.px(21, 15, tel[5])
    c.px(25, 15, org[4])
    # Chrome central spindle & carousel ring
    c.vline(23, 5, 12, stl[5])
    c.px(23, 5, wht[6])
    c.hline(19, 27, 9, stl[2])
    c.hline(20, 26, 8, stl[4])
    # Colorful upright reagent test-tubes in carousel
    tubes = [
        (20, 7, 11, blu[4], blu[5]),
        (22, 8, 12, tel[4], tel[5]),
        (24, 8, 12, pnk[4], pnk[5]),
        (26, 7, 11, grn[4], grn[5]),
    ]
    for tx, ty0, ty1, c_lo, c_hi in tubes:
        c.px(tx, ty0, wht[6])  # tube stopper cap
        c.vline(tx, ty0 + 1, ty1, c_lo)
        c.px(tx, ty0 + 1, c_hi)

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-lab-glovebx (3x2 = 48x32, Class A)
# Sealed glass containment chamber with twin yellow-ringed robotic glove
# ports and alien crystal.
# ---------------------------------------------------------------------------
def make_lab_glovebx() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 27, 45, 29, 2, asp[0])
    c.hline(5, 43, 30, asp[1])

    # Lower Heavy Steel Support Frame & Negative-Pressure Pump Bay (x=3..36, y=21..28)
    # Left & right structural steel leg pillars
    for lx0, lx1 in ((3, 7), (32, 36)):
        c.rect(lx0, 21, lx1, 28, stl[0])
        c.rect(lx0 + 1, 21, lx1 - 1, 27, stl[3])
        c.vline(lx0 + 1, 21, 27, stl[5])
        c.hline(lx0, lx1, 28, stl[2])
    # Airlock right support strut (x=40..42, y=21..27)
    c.rect(40, 21, 42, 27, stl[0])
    c.vline(41, 21, 26, stl[3])

    # Recessed under-chamber HEPA & vacuum pump module (x=8..31, y=21..27)
    c.rect(8, 21, 31, 26, stl[0])
    c.rect(9, 22, 30, 25, stl[1])
    # Cylindrical vacuum canister (x=10..18)
    c.rect(10, 22, 18, 25, stl[3])
    c.hline(10, 18, 22, stl[4])
    c.line(19, 24, 22, 22, tel[3])  # vacuum hose
    # Yellow-and-black hazard badge on lower pump housing (x=23..29, y=22..25)
    for hx in range(23, 30):
        for hy in range(22, 26):
            c.px(hx, hy, org[4] if ((hx + hy) // 2) % 2 == 0 else kur[1])

    # Right Cylindrical Vacuum Airlock Pass-Through Chamber (x=37..45, y=9..21)
    c.chamfer_rect(37, 9, 45, 21, 2, stl[0])
    c.rect(37, 10, 43, 12, stl[5])
    c.hline(37, 43, 10, wht[5])     # 3/4 sunlit cylinder top
    c.rect(37, 13, 43, 17, stl[3])
    c.rect(37, 18, 43, 20, stl[1])
    # Circular end hatch & amber locking wheel (x=42..45, y=11..19)
    c.rect(42, 11, 44, 19, stl[2])
    c.rect(43, 14, 44, 16, org[4])
    c.px(43, 14, org[5])

    # Main Sealed Containment Chamber & 3/4 Top HEPA Hood (x=2..37, y=2..21)
    c.chamfer_rect(2, 3, 37, 21, 2, stl[0])

    # Visible 3/4 Top Filtration Hood (y=4..8)
    c.chamfer_rect(3, 4, 36, 8, 1, wht[4])
    c.hline(4, 35, 8, wht[6])       # sunlit front hood bevel
    # Raised HEPA exhaust box on top plane (x=10..29, y=2..6)
    c.chamfer_rect(10, 2, 29, 6, 1, stl[0])
    c.rect(11, 3, 28, 5, cwt[4])
    c.hline(12, 27, 3, wht[6])
    for vx in range(13, 27, 3):
        c.px(vx, 5, stl[2])
    # Top pressure dial gauge at left of hood (x=5..7, y=4..6)
    c.rect(5, 4, 7, 6, stl[1])
    c.px(6, 5, wht[6])
    c.px(7, 5, red[3])

    # Sealed Glass Containment Viewport (x=3..36, y=9..20)
    c.rect(3, 9, 36, 20, stl[1])
    c.rect(5, 10, 34, 19, gls[1])
    c.hline(5, 34, 10, tel[3])      # overhead UV-cyan sterilizer lamp glow
    c.hline(5, 34, 18, stl[4])      # interior stainless steel work tray
    c.hline(5, 34, 19, stl[2])

    # Glowing Faceted Alien Crystal Specimen on interior pedestal (cx=20, cy=14)
    c.rect(17, 17, 23, 18, stl[2])
    c.hline(18, 22, 17, stl[5])
    # Crystal shards (magenta-pink core with cyan bio-luminescence)
    c.line(20, 11, 20, 16, pnk[5])
    c.line(19, 12, 19, 16, pnk[4])
    c.line(21, 12, 21, 16, pnk[3])
    c.line(17, 14, 18, 16, pnk[4])
    c.line(23, 13, 22, 16, tel[5])
    c.px(20, 11, wht[6])
    c.px(19, 13, wht[6])
    c.px(18, 15, tel[4])
    c.hline(18, 22, 18, pnk[3])     # crystal glow reflected on steel tray

    # Twin Yellow-Ringed Robotic Glove Ports on front glass (cx=11, cy=15 & cx=29, cy=15)
    for gcx, dir_x in ((11, 1), (29, -1)):
        # Dark rubber gauntlet arm reaching inward toward crystal
        c.rect(gcx + dir_x * 2, 14, gcx + dir_x * 4, 16, kur[1])
        c.px(gcx + dir_x * 4, 14, kur[3])
        # Circular hazard-yellow mounting bezel ring (orange[3..5] = golden hazard yellow!)
        c.ellipse(gcx, 15, 3.2, 3.2, org[1])
        c.ellipse(gcx, 15, 2.4, 2.4, org[4])
        c.px(gcx - 1, 13, org[5])
        c.px(gcx, 13, org[5])
        c.px(gcx - 2, 14, org[5])
        # Dark recessed glove opening
        c.rect(gcx - 1, 14, gcx + 1, 16, kur[0])
        c.px(gcx, 15, kur[2])

    # Crisp diagonal safety-glass reflection streaks
    c.line(6, 11, 8, 13, gls[6])
    c.line(15, 11, 16, 12, gls[5])
    c.line(32, 11, 33, 12, gls[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-lab-xeno-jar (2x3 = 32x48, Class A)
# Reinforced tall glass specimen column illuminating a floating
# bioluminescent alien spore.
# ---------------------------------------------------------------------------
def make_lab_xeno_jar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    nav = R["navy"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    org = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(4, 43, 29, 46, 3, asp[0])
    c.hline(6, 27, 47, asp[1])

    # Stepped Octagonal Armored Pedestal Base (x=3..28, y=35..45)
    c.chamfer_rect(3, 35, 28, 45, 2, stl[0])
    c.chamfer_rect(4, 36, 27, 44, 1, kur[2])
    c.hline(5, 26, 36, stl[4])
    c.hline(4, 27, 44, stl[2])
    # Glowing cyan uplight collar at cylinder base (y=34..36)
    c.ellipse(15.5, 35.0, 9.5, 2.2, stl[3])
    c.ellipse(15.5, 34.8, 7.8, 1.5, tel[5])
    # Front angled holographic specimen data plaque (x=10..21, y=38..42)
    c.rect(10, 38, 21, 42, kur[0])
    c.rect(11, 39, 20, 41, gls[1])
    c.hline(12, 17, 39, tel[5])
    c.hline(12, 19, 40, gls[5])
    c.px(19, 39, org[4])
    # Corner titanium anchor bolts
    for bx in (5, 26):
        c.px(bx, 38, stl[5])
        c.px(bx, 42, stl[4])

    # External Vertical Reinforcement Armor Struts (x=4..5 & x=26..27, y=9..36)
    for sx0, is_left in ((4, True), (26, False)):
        c.rect(sx0, 9, sx0 + 1, 36, stl[0])
        c.vline(sx0 + (1 if is_left else 0), 10, 35, stl[4] if is_left else stl[2])
        # Mid-column clamp lugs (y=18..19, y=27..28)
        for cy_lug in (18, 27):
            c.rect(sx0 - (1 if is_left else 0), cy_lug, sx0 + (1 if is_left else 2), cy_lug + 1, stl[2])
            c.px(sx0, cy_lug, org[4] if cy_lug == 18 else tel[4])

    # Tall Reinforced Glass Cylinder (x=6..25, y=9..34)
    for y in range(10, 35):
        c.px(6, y, gls[0])
        c.px(25, y, gls[0])
        for x in range(7, 25):
            if x in (7, 8):
                col = gls[2]
            elif x in (9, 10, 11):
                col = tel[1]
            elif 12 <= x <= 18:
                col = gls[2] if 15 <= y <= 28 else tel[1]
            elif x in (19, 20, 21):
                col = gls[1]
            elif x in (22, 23):
                col = nav[0]
            else:
                col = gls[2]  # subtle right glass rim reflection
            c.px(x, y, col)

    # 3/4 Top Fluid Meniscus & Downlight Halo (y=10..12)
    c.ellipse(15.5, 11.2, 8.5, 2.0, tel[3])
    c.hline(10, 21, 11, gls[5])
    # Bottom Uplight Glow inside fluid (y=32..34)
    c.ellipse(15.5, 33.5, 7.5, 1.8, tel[3])
    c.hline(11, 20, 34, tel[5])

    # Floating Bioluminescent Alien Spore Organism (cx=15.5, cy=21)
    # Soft radial bioluminescent halo in fluid
    c.ellipse(15.5, 21.0, 6.2, 6.5, tel[2])
    c.ellipse(15.5, 20.5, 4.8, 4.8, tel[3])
    # Translucent alien medusa/spore umbrella bell (x=11..20, y=16..22)
    c.ellipse(15.5, 19.5, 4.5, 3.4, tel[4])
    c.ellipse(15.5, 19.0, 3.4, 2.5, grn[4])
    c.ellipse(15.2, 18.8, 2.0, 1.5, grn[5])
    c.rect(14, 18, 16, 19, wht[6])  # blazing white-cyan spore nucleus
    # Glowing magenta-rose xeno-organelle nodes around bell rim
    for nx, ny in ((12, 20), (15, 21), (19, 20), (14, 17), (17, 17)):
        c.px(nx, ny, pnk[5] if ny == 20 else pnk[4])
    # Delicate waving bioluminescent tendrils trailing below (y=22..31)
    tendrils = [
        [(13, 22), (12, 24), (13, 26), (12, 28), (11, 30)],
        [(15, 22), (14, 25), (15, 27), (15, 29), (14, 31)],
        [(17, 22), (17, 24), (16, 26), (17, 28), (18, 30)],
        [(18, 22), (19, 24), (20, 26), (19, 28)],
    ]
    for t_pts in tendrils:
        for ti, (tx, ty) in enumerate(t_pts):
            c.px(tx, ty, tel[5] if ti < 2 else (pnk[4] if ti == 2 else tel[4]))
    # Floating luminous spore motes inside column
    for mx, my, mcol in [
        (10, 15, grn[5]), (21, 16, tel[5]), (11, 25, wht[6]),
        (20, 23, grn[5]), (19, 31, tel[5]), (13, 14, wht[6]),
    ]:
        c.px(mx, my, mcol)

    # Crisp vertical front-left curved glass highlight
    c.vline(8, 13, 24, gls[6])
    c.vline(8, 26, 32, gls[5])
    c.vline(9, 14, 19, wht[6])

    # True 3/4 Armored Titanium Top Containment Crown (x=4..27, y=2..10)
    c.ellipse(15.5, 6.8, 11.2, 4.4, stl[0])
    c.ellipse(15.5, 6.5, 10.2, 3.5, stl[4])
    c.ellipse(13.5, 5.8, 6.5, 2.2, cwt[5])
    c.hline(10, 17, 4, wht[6])
    # Recessed top cryo-seal hub & 4 dark clamping claws
    c.ellipse(15.5, 6.3, 4.5, 1.6, kur[1])
    c.hline(13, 18, 6, tel[5])
    c.px(15, 5, wht[6])
    for cx_cl, cy_cl in ((7, 5), (24, 5), (8, 9), (23, 9)):
        c.rect(cx_cl, cy_cl, cx_cl + 1, cy_cl + 1, kur[1])
        c.px(cx_cl, cy_cl, stl[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-lab-hazard (2x2 = 32x32, Class A)
# Yellow-and-black striped bio-containment airlock control terminal with
# amber warning screen.
# ---------------------------------------------------------------------------
def make_lab_hazard() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Bottom-right contact shadow
    c.chamfer_rect(5, 27, 29, 29, 2, asp[0])
    c.hline(7, 27, 30, asp[1])

    # Lower Armored Pedestal with Yellow-and-Black Hazard Stripes (x=5..26, y=21..28)
    c.rect(5, 21, 26, 28, kur[0])
    c.rect(6, 22, 25, 27, kur[2])
    c.vline(6, 22, 27, kur[3])
    c.hline(5, 26, 28, stl[2])  # bolted floor flange
    # Bold 45-degree diagonal yellow-and-black hazard bumper skirt (y=24..27)
    for hy in range(24, 28):
        for hx in range(6, 26):
            is_yellow = ((hx + hy) // 2) % 2 == 0
            if is_yellow:
                c.px(hx, hy, org[5] if hy == 24 else org[4])
            else:
                c.px(hx, hy, kur[0] if hy == 27 else kur[1])

    # Upper Armored Monitor Housing & 3/4 Top Hood (x=5..26, y=4..17)
    c.chamfer_rect(5, 4, 26, 17, 2, kur[0])
    # Visible 3/4 Top Hood (y=4..7)
    c.chamfer_rect(6, 4, 25, 7, 1, kur[4])
    c.hline(7, 24, 5, stl[5])
    # Top rotating amber-red biohazard strobe beacon (x=12..19, y=1..4)
    c.rect(12, 4, 19, 5, kur[1])
    c.chamfer_rect(12, 1, 19, 4, 1, red[1])
    c.rect(13, 2, 18, 3, org[4])
    c.hline(14, 16, 2, org[5])
    c.px(14, 2, wht[6])
    c.px(18, 3, red[3])

    # Upper Diagonal Yellow-and-Black Hazard Brow Band (x=6..25, y=7..8)
    for hy in (7, 8):
        for hx in range(6, 26):
            c.px(hx, hy, org[5 if hy == 7 else 4] if ((hx + hy) // 2) % 2 == 0 else kur[1])

    # Recessed Amber Bio-Containment Warning Screen (x=6..25, y=9..17)
    c.rect(6, 9, 25, 17, kur[2])
    c.rect(7, 9, 24, 16, kur[0])
    c.rect(8, 10, 23, 15, org[0])  # glowing deep amber display well
    c.hline(8, 23, 10, org[1])
    # Crisp pixel Biohazard / Alert Emblem on left of screen (cx=12, cy=13)
    c.px(12, 11, org[5])
    c.px(11, 12, org[5])
    c.px(13, 12, org[5])
    c.px(10, 13, org[4])
    c.px(12, 13, wht[6])  # bright warning core
    c.px(14, 13, org[4])
    c.hline(10, 14, 14, org[5])
    c.px(12, 14, org[1])
    # Flashing telemetry lockout readout bars on right (x=16..22, y=11..14)
    c.hline(16, 22, 11, org[5])
    c.hline(16, 20, 13, org[4])
    c.hline(16, 22, 14, red[4])

    # Jutting Sloped 3/4 Control Keypad & Biometric Shelf (x=3..28, y=17..21)
    c.chamfer_rect(3, 17, 28, 21, 1, kur[0])
    c.rect(4, 18, 27, 20, stl[4])
    c.hline(4, 27, 17, stl[3])
    c.hline(4, 27, 20, stl[6])  # crisp sunlit front lip
    c.hline(4, 27, 21, kur[0])  # overhang shadow
    # Amber keypad (x=5..11), Red emergency seal button (x=14..16), Cyan palm pad (x=19..25)
    c.rect(5, 18, 11, 19, kur[1])
    for kx in (6, 8, 10):
        c.px(kx, 18, org[5])
        c.px(kx, 19, org[3])
    c.rect(14, 18, 16, 19, red[2])
    c.px(15, 18, red[4])
    c.rect(19, 18, 25, 19, gls[1])
    c.hline(20, 24, 18, tel[5])
    c.hline(21, 23, 19, tel[3])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-lab-frost-dc (2x2 = 32x32, Class C, decal=True)
# Walkable frosted ice-mist vent decal on steel cryo-bay decking.
# ---------------------------------------------------------------------------
def make_lab_frost_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwt = R["coolwhite"]
    stl = R["steel"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]

    # Organic radial frost-mist & rime-crystal bed lying completely flat on deck
    # (No vertical walls, no hard box edges, irregular dendritic silhouette!)
    lobes = [
        (15.5, 15.5, 12.5, 11.5),
        (10.0, 11.0, 7.5, 6.0),
        (21.5, 19.5, 8.0, 6.5),
        (21.0, 10.5, 6.5, 5.5),
        (10.5, 20.5, 7.0, 5.5),
    ]
    for y in range(1, 31):
        for x in range(1, 31):
            # Combine multi-lobe field + deterministic angular crystal modulation
            best = 99.0
            for lcx, lcy, lrx, lry in lobes:
                dx = (x - lcx) / lrx
                dy = (y - lcy) / lry
                d = math.sqrt(dx * dx + dy * dy)
                if d < best:
                    best = d
            # Deterministic pixel-art frost feathering
            ang_hash = ((x * 7 + y * 13) ^ (x * y)) % 11
            jitter = (ang_hash - 5) * 0.045
            v = best + jitter
            if v <= 0.72:
                c.px(x, y, gls[5] if (x + y) % 3 != 0 else cwt[4])
            elif v <= 0.86:
                c.px(x, y, gls[4] if (x * 3 + y) % 2 == 0 else til[5])
            elif v <= 0.98 and ang_hash % 2 == 0:
                c.px(x, y, til[4] if ang_hash < 6 else gls[3])

    # Dendritic crystalline frost needles & drifting vapor wisps around perimeter
    needles = [
        (4, 8, gls[5]), (3, 8, til[5]), (5, 7, cwt[5]),
        (14, 2, til[5]), (15, 3, gls[5]), (16, 2, gls[4]),
        (26, 8, gls[5]), (27, 9, til[5]), (28, 18, gls[4]),
        (29, 19, til[5]), (27, 23, gls[5]), (28, 24, cwt[4]),
        (17, 28, gls[5]), (18, 29, til[5]), (7, 25, gls[5]),
        (6, 26, til[4]), (3, 18, gls[4]), (2, 17, til[4]),
    ]
    for nx, ny, ncol in needles:
        c.px(nx, ny, ncol)

    # Flush Octagonal Recessed Steel Cryo-Exhaust Floor Vent Grate (x=8..23, y=9..22)
    c.chamfer_rect(8, 9, 23, 22, 3, pav[1])
    c.chamfer_rect(9, 10, 22, 21, 2, stl[3])
    # Top-left flush steel bevel & bottom-right recessed inner lip
    c.hline(11, 20, 10, stl[5])
    c.vline(9, 12, 19, stl[4])
    c.hline(11, 20, 21, pav[2])
    # 4 corner flush deck rivets
    for rx, ry in ((11, 11), (20, 11), (11, 20), (20, 20)):
        c.px(rx, ry, stl[1])

    # Recessed Cryo Vent Louver Slots with sub-zero cyan chill glow (x=11..20, y=12..19)
    c.rect(11, 12, 20, 19, gls[1])
    for gy in (13, 15, 17, 19):
        c.hline(11, 20, gy, stl[3])  # steel grate bar
    for sy in (12, 14, 16, 18):
        c.hline(12, 19, sy, gls[2])
        c.hline(14, 17, sy, tel[3] if sy in (14, 16) else gls[3])
    # Vertical center stiffener bar
    c.vline(15, 12, 19, stl[2])
    c.vline(16, 12, 19, stl[4])

    # Thick white ice-rime & cold vapor plumes creeping directly over the vent bars!
    frost_over = [
        (9, 13, wht[6]), (10, 13, gls[6]), (11, 13, cwt[5]), (12, 14, gls[5]),
        (8, 14, wht[5]), (9, 14, gls[6]),
        (19, 17, gls[6]), (20, 17, wht[6]), (21, 17, wht[6]), (22, 18, gls[6]),
        (20, 18, gls[5]), (21, 19, cwt[5]), (23, 19, wht[5]),
        (13, 10, wht[6]), (14, 10, gls[6]), (14, 11, cwt[5]),
        (16, 20, gls[6]), (17, 21, wht[6]), (18, 21, gls[6]),
        (13, 15, gls[6]), (18, 13, gls[5]), (6, 12, wht[5]), (25, 20, wht[5]),
    ]
    for fx, fy, fcol in frost_over:
        c.px(fx, fy, fcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-cryo-pod-h", 3, 2, "Class A", make_cryo_pod_h),
    ("sf-w01-cryo-bank", 3, 3, "Class A", make_cryo_bank),
    ("sf-w01-cryo-mon", 3, 2, "Class A", make_cryo_mon),
    ("sf-w01-cryo-coolant", 2, 3, "Class A", make_cryo_coolant),
    ("sf-w01-lab-micro", 3, 2, "Class A", make_lab_micro),
    ("sf-w01-lab-centri", 2, 2, "Class A", make_lab_centri),
    ("sf-w01-lab-glovebx", 3, 2, "Class A", make_lab_glovebx),
    ("sf-w01-lab-xeno-jar", 2, 3, "Class A", make_lab_xeno_jar),
    ("sf-w01-lab-hazard", 2, 2, "Class A", make_lab_hazard),
    ("sf-w01-lab-frost-dc", 2, 2, "Class C (decal)", make_lab_frost_dc),
]


def verify_buffer_strict(
    name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]
) -> None:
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Bridge, Medbay & Bio-Lab - Batch sf01_b03 Cryo-Sleep & Bio-Research Lab (4x QA + 1x | hunter-gate.json)",
        fill=(226, 235, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 35, 48, 255),
            outline=(54, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 78, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 78, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 102, 126, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 48, 62, 255),
            outline=(84, 102, 128, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 168, 190, 255),
        )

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
