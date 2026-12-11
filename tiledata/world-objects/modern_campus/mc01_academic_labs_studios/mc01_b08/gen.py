#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b08.

Slug: mc01_academic_labs_studios / Batch: mc01_b08
Title: 교내 보건실·양호실 침대·커튼·약품장·체중계 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mc-w01-inf-bed (2x3 = 32x48, Class B)
# Clean metal-frame school infirmary cot with crisp white sheets, plump pillow, and folded sky-blue blanket.
# ---------------------------------------------------------------------------
def make_inf_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    cd = R["cedar"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Tubular white-enamel & chrome headboard arch at top (x=5..26, y=3..11)
    c.hline(6, 25, 3, cw[5])
    c.hline(6, 25, 4, cw[3])
    c.vline(5, 4, 12, cw[5])
    c.vline(6, 4, 12, cw[3])
    c.vline(25, 4, 12, cw[4])
    c.vline(26, 4, 12, cw[2])
    for vx in (10, 14, 17, 21):
        c.vline(vx, 5, 9, st[5])
    c.hline(7, 24, 8, cw[4])

    # Crisp White-Sheeted 3/4 Mattress Top Plane (x=6..25, y=10..37)
    c.rect(6, 10, 25, 37, cw[4])
    c.rect(7, 10, 24, 21, wh[5])
    c.vline(6, 10, 21, wh[6])

    # Plump White Infirmary Pillow resting near headboard (x=9..22, y=11..16)
    c.chamfer_rect(9, 11, 22, 16, 1, cw[3])
    c.chamfer_rect(9, 11, 21, 15, 1, wh[5])
    c.rect(10, 12, 19, 14, wh[6])
    c.px(15, 14, cw[4])  # soft pillow dimple

    # Crisp White Top-Sheet Turn-Down Collar across waist of bed (x=5..26, y=20..22)
    c.rect(5, 20, 26, 22, wh[6])
    c.hline(5, 26, 22, cw[3])

    # Sky-Blue Folded Infirmary Blanket draping over lower mattress & sides (x=5..26, y=23..38)
    c.rect(5, 23, 26, 38, bl[3])
    c.rect(6, 23, 24, 35, bl[4])
    c.rect(7, 24, 21, 32, bl[5])
    # Subtle woven blanket fold & foot tuck crease
    c.hline(7, 24, 29, bl[3])
    c.hline(7, 23, 30, bl[5])
    c.hline(5, 26, 36, bl[2])
    c.hline(5, 26, 38, nv[2])  # mattress front edge shadow

    # White-Enamel Steel Bed Frame Rail & Footboard Arch in foreground (x=5..26, y=35..45)
    c.hline(6, 25, 35, cw[5])
    c.hline(6, 25, 36, cw[3])
    c.hline(6, 25, 40, st[4])
    # Front tubular legs with dark rubber caster tips (x=5..6 and x=25..26, y=35..45)
    c.rect(5, 35, 6, 45, cw[4])
    c.vline(5, 35, 43, wh[6])
    c.rect(5, 44, 6, 45, kr[2])
    c.rect(25, 35, 26, 45, cw[3])
    c.vline(25, 35, 43, cw[4])
    c.rect(25, 44, 26, 45, kr[2])

    # Hanging Wooden Patient Chart Clipboard on center of footboard (x=13..18, y=37..42)
    c.rect(13, 37, 18, 42, cd[4])
    c.hline(14, 17, 37, st[6])  # metal clip
    c.rect(14, 38, 17, 41, wh[6])
    c.hline(15, 16, 39, bl[4])

    c.outline_silhouette(nv[0], 4, 2, 27, 46)
    c.shadow_under(6, 27, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-inf-cab (2x3 = 32x48, Class B)
# White enamel medical supply cabinet with red cross emblem on glass doors showing bandage boxes and bottles.
# ---------------------------------------------------------------------------
def make_inf_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    og = R["orange"]
    bl = R["blue"]
    gr = R["green"]
    tl = R["teal"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # 3/4 White-Enamel Steel Top Slab (x=4..27, y=4..9 -> 6px deep top plane!)
    c.rect(4, 4, 27, 9, cw[4])
    c.rect(5, 5, 26, 8, cw[5])
    c.hline(4, 27, 4, wh[6])
    c.vline(4, 4, 9, wh[6])
    # Portable First-Aid Box resting on top-left of cabinet roof (x=6..14, y=2..7)
    c.rect(6, 2, 14, 7, wh[5])
    c.hline(6, 14, 2, wh[6])
    c.hline(9, 11, 1, st[4])  # carry handle
    c.hline(9, 11, 5, rd[3])  # mini red cross on box
    c.vline(10, 4, 6, rd[3])

    # Main Enamel Medical Cabinet Body (x=4..27, y=9..44)
    c.rect(4, 9, 27, 44, cw[4])
    c.hline(4, 27, 9, wh[6])
    c.vline(4, 9, 43, wh[6])
    c.vline(27, 9, 43, cw[2])

    # Upper Twin Glass-Door Dispensary Bays (left: x=6..14, right: x=17..25, y=11..31)
    c.rect(6, 11, 25, 31, gl[1])

    # Shelf 1 (y=12..17): Red Cross frosted emblem on left pane + bottles on right
    c.rect(18, 13, 20, 17, og[3])  # amber iodine bottle
    c.px(19, 12, wh[6])
    c.rect(22, 14, 24, 17, bl[4])  # cobalt medicine jar
    c.px(23, 13, wh[5])
    c.hline(6, 25, 18, cw[3])

    # Shelf 2 (y=19..24): Bandage boxes, green antiseptic & cotton rolls
    c.rect(7, 20, 11, 24, wh[6])
    c.hline(7, 11, 21, bl[4])
    c.rect(12, 21, 14, 24, gr[3])
    c.rect(18, 20, 21, 24, wh[5])
    c.hline(18, 21, 22, rd[3])
    c.rect(22, 21, 24, 24, og[2])
    c.hline(6, 25, 25, cw[3])

    # Shelf 3 (y=26..31): Large sterile saline bottles & first-aid gauze packs
    c.rect(7, 27, 10, 31, gl[5])
    c.hline(7, 10, 28, wh[6])
    c.rect(11, 28, 14, 31, tl[4])
    c.rect(18, 27, 24, 31, wh[6])
    c.hline(19, 23, 29, bl[3])

    # Crisp Glass Glare, Center Enamel Mullion (x=15..16) & Prominent Red Cross Emblem!
    c.line(7, 22, 13, 16, gl[5])
    c.line(18, 17, 22, 13, gl[6])
    # Frosted white badge + bold Red Cross emblem on upper-left glass door (x=8..12, y=12..16)
    c.rect(8, 12, 12, 16, wh[6])
    c.hline(9, 11, 14, rd[3])
    c.vline(10, 13, 15, rd[3])

    # Center frame stile & chrome latch handles
    c.rect(15, 11, 16, 31, cw[4])
    c.vline(15, 11, 31, wh[6])
    c.vline(14, 20, 22, st[5])
    c.vline(17, 20, 22, st[4])

    # Lower Two Wide Enamel Supply Drawers (y=33..37, y=39..43)
    for dy in (33, 39):
        c.rect(6, dy, 25, dy + 4, cw[5])
        c.hline(6, 25, dy, wh[6])
        c.hline(6, 25, dy + 4, cw[2])
        c.hline(13, 18, dy + 2, st[3])
        c.rect(21, dy + 1, 23, dy + 2, tl[4])  # drawer label tag

    # Dark slate plinth base (y=44..45)
    c.rect(4, 44, 27, 45, kr[2])

    c.outline_silhouette(kr[1], 3, 0, 28, 46)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-inf-scl (1x3 = 16x48, Class A)
# Classic white medical standing scale with vertical aluminum height measuring rod.
# ---------------------------------------------------------------------------
def make_inf_scl() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Heavy 3/4 White-Enamel Weighing Platform Base at Floor (x=2..13, y=37..45 -> 9px deep!)
    c.chamfer_rect(2, 37, 13, 45, 1, cw[3])
    c.chamfer_rect(3, 37, 12, 43, 1, cw[5])
    c.hline(3, 12, 37, wh[6])
    c.hline(3, 12, 45, cw[1])
    # Dark non-slip ribbed rubber footmat on platform (x=4..11, y=38..42)
    c.rect(4, 38, 11, 42, kr[2])
    c.vline(6, 39, 41, kr[1])   # left footprint hint
    c.vline(9, 39, 41, kr[1])   # right footprint hint

    # Vertical White-Enamel Scale Column rising from rear of platform (x=6..9, y=15..37)
    c.rect(6, 15, 9, 37, cw[4])
    c.vline(6, 15, 37, wh[6])
    c.vline(9, 15, 37, cw[2])

    # Telescoping Aluminum Stadiometer Height Measuring Rod + Flip-Out Head Paddle (y=3..28)
    c.vline(8, 3, 28, st[5])
    c.vline(9, 3, 28, st[3])
    for ty in range(6, 27, 3):
        c.px(8, ty, kr[2])  # cm tick marks
    # Horizontal flip-out head measuring bar extending forward-left at top (x=3..9, y=3..4)
    c.hline(3, 9, 3, st[6])
    c.hline(3, 9, 4, rd[3])  # red safety tip bar

    # Classic Horizontal Balance-Beam Weighing Head (x=2..13, y=11..15)
    c.rect(2, 11, 13, 15, cw[5])
    c.hline(2, 13, 11, wh[6])
    c.hline(3, 12, 13, kr[2])  # dark notched balance beam
    # Sliding silver/brass counterweight poises along beam
    c.vline(5, 12, 14, st[6])
    c.vline(10, 12, 14, yl[4])

    c.outline_silhouette(kr[1], 1, 2, 14, 46)
    c.shadow_under(3, 14, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-inf-eye (1x2 = 16x32, Class A, hang=True)
# Illuminated wall-mounted eye-exam Snellen vision chart lightbox.
# ---------------------------------------------------------------------------
def make_inf_eye() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    gr = R["green"]
    rd = R["red"]

    # 3/4 Brushed-Steel Lightbox Top Housing & Bezel (NO ground shadow because hang=True!)
    c.rect(2, 2, 13, 4, st[4])
    c.hline(3, 12, 2, st[6])
    c.rect(2, 4, 13, 29, kr[2])
    c.frame(2, 4, 13, 29, st[3])

    # Illuminated Milk-White Snellen Chart Panel (x=3..12, y=5..28)
    c.rect(3, 5, 12, 28, wh[5])
    c.rect(4, 6, 11, 27, wh[6])

    # Row 1 (y=6..10): Large top Snellen 'E' optotype
    c.vline(6, 6, 10, kr[0])
    c.hline(6, 9, 6, kr[0])
    c.hline(6, 8, 8, kr[0])
    c.hline(6, 9, 10, kr[0])

    # Row 2 (y=12..14): Two medium optotypes ('F' & 'P' / Landolt rings)
    c.rect(5, 12, 6, 14, kr[1])
    c.px(6, 13, wh[6])
    c.rect(9, 12, 10, 14, kr[1])
    c.px(10, 14, wh[6])

    # Row 3 (y=16..17): Three smaller letters
    for lx in (4, 7, 10):
        c.rect(lx, 16, lx + 1, 17, kr[1])
        c.px(lx + 1, 17, wh[6])

    # Clinical Green Acuity Bar (y=19) + Row 4 (y=21)
    c.hline(4, 11, 19, gr[3])
    for lx in (4, 6, 9, 11):
        c.px(lx, 21, kr[2])

    # Clinical Red 20/20 Acuity Bar (y=23) + Fine Rows 5 & 6 (y=25, 27)
    c.hline(4, 11, 23, rd[3])
    for lx in range(4, 12, 2):
        c.px(lx, 25, kr[2])
    c.hline(5, 10, 27, cw[2])

    c.outline_silhouette(kr[0], 1, 1, 14, 30)

    # Crisp luminous top backlight edge & green power indicator AFTER outline
    c.hline(4, 11, 5, wh[6])
    c.px(12, 3, gr[5])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-inf-dsk (3x2 = 48x32, Class B)
# Clean white nurse office desk with stethoscope, health log binder, thermometer jar, and monitor.
# ---------------------------------------------------------------------------
def make_inf_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cw = R["coolwhite"]
    wh = R["white"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Left steel legs + modesty panel & right 3-drawer white enamel pedestal (y=18..29)
    c.rect(5, 18, 29, 25, cw[2])  # recessed modesty panel
    c.rect(5, 18, 6, 29, cw[4])
    c.vline(5, 18, 28, wh[6])
    # Tucked mint-teal nurse rolling stool peeking in kneehole (x=13..21, y=21..29)
    c.ellipse(17.0, 22.5, 4.2, 1.8, tl[4])
    c.hline(15, 19, 22, tl[5])
    c.vline(17, 24, 28, st[4])
    c.hline(14, 20, 28, kr[2])

    # Right 3-drawer white pedestal cabinet (x=29..42, y=18..29)
    c.rect(29, 18, 42, 28, cw[4])
    for dy in (19, 22, 25):
        c.hline(30, 41, dy, wh[6])
        c.hline(34, 37, dy + 1, st[3])
    c.hline(31, 41, 28, kr[2])

    # 3/4 Clean White Laminate Tabletop with Pale-Birch Bullnose Edge (x=3..44, y=8..17 -> 10px deep!)
    c.rect(3, 8, 44, 17, cw[4])
    c.rect(4, 9, 43, 15, wh[5])
    c.hline(3, 44, 8, wh[6])
    c.vline(3, 8, 15, wh[6])
    # Warm birch front edge band (y=16..17)
    c.hline(3, 44, 16, cd[5])
    c.hline(3, 44, 17, cd[3])

    # Props on 3/4 Nurse Desk:
    # 1) Left: White-bezel clinical LCD monitor (x=6..15, y=3..13)
    c.rect(9, 11, 12, 13, cw[3])
    c.rect(6, 3, 15, 10, cw[5])
    c.frame(6, 3, 15, 10, cw[3])
    c.rect(7, 4, 14, 9, gl[3])

    # 2) Center-left: Coiled Stethoscope on desk (x=17..23, y=10..15)
    c.hline(18, 21, 10, st[5])     # binaural earpieces
    c.vline(17, 11, 13, kr[2])     # dark acoustic tubing loop
    c.hline(18, 21, 14, kr[2])
    c.vline(22, 12, 13, kr[2])
    c.rect(21, 11, 22, 12, st[6])  # round silver diaphragm chestpiece!

    # 3) Center-right: Open sky-blue Student Health Log Binder + pen (x=25..32, y=10..15)
    c.rect(25, 10, 32, 15, bl[3])
    c.rect(26, 11, 28, 14, wh[6])
    c.rect(29, 11, 31, 14, wh[5])
    c.px(27, 12, rd[3])            # red cross stamp on log page

    # 4) Right: Clear glass jar of thermometers/depressors & mint tissue box (x=34..42, y=6..14)
    c.rect(34, 8, 37, 13, gl[5])
    c.vline(35, 6, 10, cd[5])      # wooden tongue depressors
    c.vline(36, 6, 10, wh[6])      # digital thermometer tip
    c.px(36, 6, bl[4])
    # Mint tissue box with white tissue puff
    c.rect(39, 11, 42, 14, tl[4])
    c.hline(40, 41, 9, wh[6])
    c.hline(39, 42, 10, wh[6])

    c.outline_silhouette(kr[1], 2, 2, 45, 30)
    c.shadow_under(5, 44, 29, 30, sh)

    # Glowing medical monitor chart & heartbeat line AFTER outline
    c.hline(8, 13, 5, wh[6])
    c.hline(8, 10, 7, gl[6])
    c.px(11, 6, rd[4])
    c.px(12, 8, rd[4])
    c.px(13, 7, gl[6])

    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-inf-str (3x2 = 48x32, Class B)
# Foldable aluminum emergency medical gurney stretcher with navy vinyl mattress and safety rails.
# ---------------------------------------------------------------------------
def make_inf_str() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    gr = R["green"]
    rd = R["red"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Rear caster wheels (3/4 depth offset)
    for wx in (11, 36):
        c.rect(wx, 24, wx + 1, 26, kr[2])
        c.px(wx, 24, st[4])

    # Collapsible X-Frame Brushed-Aluminum Undercarriage & Green Oxygen Tank (y=16..28)
    c.line(8, 17, 38, 26, st[4])
    c.line(8, 18, 37, 26, st[3])
    c.line(38, 17, 8, 26, st[5])
    c.line(38, 18, 9, 26, st[3])
    c.hline(8, 39, 25, st[4])  # lower carriage rail
    # Green emergency O2 cylinder strapped on lower stretcher tray (x=18..28, y=22..24)
    c.rect(18, 22, 27, 24, gr[3])
    c.hline(18, 26, 22, gr[4])
    c.rect(28, 22, 29, 24, st[5])  # brass/chrome regulator valve

    # Front Hospital Locking Swivel Casters (x=7..8 and x=38..39, y=26..29)
    for wx in (7, 38):
        c.hline(wx, wx + 1, 26, st[5])
        c.rect(wx, 27, wx + 1, 29, kr[1])
        c.px(wx + 1, 27, rd[3])  # red brake pedal

    # Rear Fold-Up Chrome Safety Rail peeking behind mattress (x=13..35, y=6..8)
    c.hline(13, 35, 6, st[5])
    for rx in (13, 20, 28, 35):
        c.vline(rx, 6, 8, st[4])

    # 3/4 Padded Navy-Vinyl Gurney Mattress + Slightly Raised Backrest & White Pillow (x=5..42, y=7..16)
    # Aluminum perimeter litter frame + red end push-handles (x=3..44, y=13..16)
    c.hline(3, 4, 13, rd[3])
    c.hline(43, 44, 13, rd[3])
    c.rect(5, 8, 42, 16, nv[2])
    c.rect(6, 8, 41, 14, nv[3])
    c.hline(15, 41, 8, bl[4])
    # Slightly raised left backrest cushion & crisp white pillow (x=6..15, y=6..14)
    c.poly([(5, 13), (6, 6), (15, 7), (15, 14)], nv[4])
    c.rect(7, 7, 13, 12, wh[5])
    c.rect(8, 7, 12, 11, wh[6])
    # Twin High-Visibility Orange Patient Safety Straps with silver buckles across mattress!
    for sx in (21, 31):
        c.vline(sx, 8, 16, og[3])
        c.vline(sx + 1, 8, 16, og[4])
        c.px(sx, 11, st[6])  # quick-release buckle

    # Aluminum litter side-frame & Foreground Chrome Safety Rail (x=12..36, y=13..17)
    c.hline(5, 42, 16, st[5])
    c.hline(12, 36, 13, wh[5])
    c.hline(12, 36, 14, st[4])
    for rx in (12, 19, 28, 36):
        c.vline(rx, 13, 16, cw[5])

    c.outline_silhouette(kr[0], 2, 5, 45, 30)
    c.shadow_under(6, 41, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-inf-aed (1x2 = 16x32, Class A, hang=True)
# High-visibility wall-mounted green-and-white AED defibrillator emergency cabinet with heart icon.
# ---------------------------------------------------------------------------
def make_inf_aed() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    gr = R["green"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    st = R["steel"]
    kr = R["kuro"]

    # Top emergency strobe beacon on cabinet roof (NO ground shadow because hang=True!)
    c.rect(6, 2, 9, 3, gr[3])

    # 3/4 Top Bevel & High-Visibility Green Header Sign Band (x=2..13, y=4..11)
    c.rect(2, 4, 13, 5, cw[5])
    c.hline(3, 12, 4, wh[6])
    c.rect(2, 6, 13, 11, gr[2])
    c.hline(2, 13, 6, gr[3])
    # Crisp White Heart Icon on Green AED Header (x=6..10, y=7..10)
    c.px(6, 7, wh[6])
    c.px(7, 7, wh[6])
    c.px(9, 7, wh[6])
    c.px(10, 7, wh[6])
    c.hline(6, 10, 8, wh[6])
    c.hline(7, 9, 9, wh[6])
    c.px(8, 10, wh[6])

    # White Enamel Lower Cabinet Door with Clear Glass Window (x=2..13, y=12..29)
    c.rect(2, 12, 13, 29, cw[4])
    c.vline(2, 12, 29, wh[6])
    c.vline(12, 19, 22, st[5])  # silver pull handle
    # Recessed glass window (x=4..11, y=14..26)
    c.rect(4, 14, 11, 26, gl[2])
    # Bright Orange/Yellow AED Defibrillator Case hanging inside window (x=5..10, y=16..24)
    c.rect(5, 17, 10, 24, og[4])
    c.hline(6, 9, 16, kr[2])    # carry handle
    c.rect(6, 18, 9, 22, yl[4])
    # Crimson heart badge on defibrillator unit
    c.hline(7, 8, 19, rd[3])
    c.hline(7, 8, 20, rd[4])
    # Diagonal glass reflection
    c.line(4, 18, 7, 15, gl[6])

    c.outline_silhouette(kr[0], 1, 1, 14, 30)

    # Glowing green emergency strobe & ready status LED AFTER outline
    c.hline(7, 8, 2, gr[5])
    c.px(7, 2, wh[6])
    c.px(9, 18, gr[5])
    c.px(8, 8, yl[5])  # lightning spark inside header heart

    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-inf-scr (3x3 = 48x48, Class B)
# Three-panel folding aluminum medical privacy screen with pale mint-green washable fabric.
# ---------------------------------------------------------------------------
def make_inf_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    md = R["midori"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Zig-zag 3/4 folding 3-panel medical curtain geometry:
    # Left panel (x=5..17, y_top 5 -> 8, lit)
    # Center panel (x=18..29, y_top 8 -> 5, gently shaded)
    # Right panel (x=30..42, y_top 5 -> 8, lit)
    panels = [
        (5, 17, 5, 8, True),
        (18, 29, 8, 5, False),
        (30, 42, 5, 8, True),
    ]

    for x0, x1, yt0, yt1, is_lit in panels:
        span = max(1, x1 - x0)
        curtain_main = md[6] if is_lit else md[5]
        curtain_hi = tl[5] if is_lit else md[6]
        curtain_fold = md[5] if is_lit else md[4]
        alu_rail = cw[5] if is_lit else st[4]

        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            yt = int(round(yt0 + (yt1 - yt0) * t))
            yb = yt + 34

            # Tubular anodized aluminum top & lower frame crossbars
            c.px(x, yt, wh[6] if is_lit else cw[5])
            c.px(x, yt + 1, alu_rail)
            c.px(x, yb - 3, alu_rail)

            # Vertical aluminum frame stiles at panel edges
            if x == x0 or x == x1:
                c.vline(x, yt, yb, wh[6] if (is_lit and x == x0) else st[4])
            else:
                # Washable pale mint-green pleated medical curtain suspended inside frame (yt+3..yb-5)
                c.vline(x, yt + 3, yb - 5, curtain_main)
                # Top grommet rings clipping curtain to top aluminum rod
                if (x - x0) % 3 == 1:
                    c.px(x, yt + 2, st[5])
                # Crisp vertical pleat shading & top-left soft hospital sheen
                if (x - x0) % 4 == 1:
                    c.vline(x, yt + 4, yb - 6, curtain_hi)
                elif (x - x0) % 4 == 3:
                    c.vline(x, yt + 5, yb - 5, curtain_fold)

    # Splayed T-bar wheeled hospital caster outriggers under each vertical post (x=5, 17, 29, 42)
    legs = [(5, 39), (18, 42), (30, 39), (42, 42)]
    for lx, ly in legs:
        c.vline(lx, ly, ly + 2, st[4])
        c.hline(lx - 2, lx + 2, ly + 2, st[5])
        c.px(lx - 2, ly + 3, kr[2])
        c.px(lx + 2, ly + 3, kr[2])

    c.outline_silhouette(kr[1], 2, 3, 45, 46)
    c.shadow_under(4, 19, 43, 45, sh)
    c.shadow_under(19, 31, 41, 43, sh)
    c.shadow_under(31, 44, 43, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-inf-snd (1x3 = 16x48, Class A)
# Tall stainless steel rolling IV drip stand with clear saline bag hanging from top hook.
# ---------------------------------------------------------------------------
def make_inf_snd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # 5-Star Wheeled Hospital Spider Base in 3/4 Perspective (y=39..45)
    c.line(7, 40, 2, 43, st[4])
    c.line(8, 40, 13, 43, st[4])
    c.line(7, 40, 4, 39, st[3])
    c.line(8, 40, 11, 39, st[3])
    c.vline(7, 40, 44, st[5])
    # 5 miniature medical caster wheels
    for wx, wy in ((2, 44), (13, 44), (4, 40), (11, 40), (7, 45)):
        c.px(wx, wy, kr[2])
        c.px(wx, wy - 1, st[5])

    # Slim Gleaming Stainless-Steel Telescoping IV Pole (x=7..8, y=5..40)
    c.vline(7, 5, 40, wh[5])
    c.vline(8, 5, 40, st[3])
    # Sky-blue twist height-lock collar in middle of pole (y=24..25)
    c.rect(6, 24, 9, 25, bl[4])
    c.px(6, 24, bl[5])

    # Curved Ram's-Horn Twin Stainless Hooks at Top (x=3..12, y=3..6)
    c.hline(4, 11, 4, st[5])
    c.px(3, 5, st[6])
    c.px(4, 3, wh[6])
    c.px(12, 5, st[4])
    c.px(11, 3, st[6])

    # Hanging Clear 1000mL Saline IV Bag on Left Hook (x=2..6, y=6..16)
    c.rect(2, 7, 5, 15, gl[4])
    c.px(3, 6, gl[5])
    c.rect(3, 8, 4, 14, gl[6])
    c.hline(2, 5, 9, wh[6])    # fluid meniscus highlight!
    c.hline(3, 4, 11, bl[4])   # blue medical saline label
    # Drip chamber & coiled translucent IV line clipped to pole (y=16..28)
    c.vline(3, 16, 17, wh[6])
    c.line(3, 18, 6, 23, gl[5])
    c.vline(6, 26, 29, gl[4])

    # Smaller secondary electrolyte bag on Right Hook (x=10..12, y=7..13)
    c.rect(10, 7, 12, 12, gl[4])
    c.hline(10, 12, 9, tl[4])
    c.px(11, 8, wh[6])
    c.px(11, 13, gl[5])

    c.outline_silhouette(kr[1], 1, 2, 14, 46)
    c.shadow_ellipse(8.0, 44.0, 6.0, 2.0, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-inf-crt (2x2 = 32x32, Class B)
# Rolling stainless steel medical dressing cart holding antiseptic bottles, gauze rolls, and steel kidney tray.
# ---------------------------------------------------------------------------
def make_inf_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Rear medical casters (3/4 depth offset)
    for wx in (8, 23):
        c.rect(wx, 25, wx + 1, 27, kr[2])
        c.px(wx, 25, cw[4])

    # Lower 3/4 Stainless Steel Supply Shelf (x=6..25, y=19..24)
    c.rect(6, 19, 25, 24, st[3])
    c.rect(7, 19, 24, 22, st[4])
    c.hline(6, 25, 23, st[5])
    c.hline(6, 25, 24, st[2])
    # Sterile white cotton packs & mint surgical towel stack on lower shelf
    c.rect(8, 18, 14, 22, wh[5])
    c.hline(8, 14, 18, wh[6])
    c.px(11, 20, rd[3])
    c.rect(17, 19, 23, 22, tl[4])
    c.hline(17, 23, 19, tl[5])

    # Side curved tubular stainless push-handles (left x=3..5, right x=26..28, y=8..13)
    c.hline(3, 5, 9, st[6])
    c.vline(3, 9, 12, wh[6])
    c.hline(3, 5, 12, st[4])
    c.hline(26, 28, 9, st[5])
    c.vline(28, 9, 12, st[4])
    c.hline(26, 28, 12, st[3])

    # Upper 3/4 Brushed-Stainless Dressing Tray with Guard Rail (x=5..26, y=8..15 -> 8px deep!)
    c.rect(5, 8, 26, 15, st[4])
    c.rect(6, 9, 25, 13, cw[4])
    c.hline(5, 26, 7, wh[5])   # rear stainless gallery rail
    c.hline(5, 26, 14, st[6])  # front stainless tray lip
    c.hline(5, 26, 15, st[3])

    # Corner vertical stainless tubular legs + front hospital casters (y=14..29)
    for lx in (5, 25):
        c.vline(lx, 14, 26, wh[5] if lx == 5 else st[4])
        c.vline(lx + 1, 14, 26, st[3])
        c.hline(lx, lx + 1, 26, cw[5])
        c.rect(lx, 27, lx + 1, 29, kr[2])

    # Clinical Dressing Supplies on Upper Tray:
    # 1) Brown povidone-iodine antiseptic bottle & blue alcohol spray (x=7..12, y=4..12)
    c.rect(7, 7, 9, 12, og[2])
    c.vline(7, 7, 11, og[3])
    c.hline(7, 9, 9, wh[6])
    c.px(8, 6, kr[2])
    c.rect(10, 8, 12, 12, bl[4])
    c.hline(10, 12, 6, wh[6])  # white trigger spray head
    c.px(11, 7, wh[5])

    # 2) Crisp white gauze bandage rolls in center (x=14..17, y=9..12)
    c.rect(14, 9, 15, 12, wh[6])
    c.px(14, 9, cw[3])
    c.rect(16, 10, 17, 12, wh[5])

    # 3) Curved stainless kidney tray with silver forceps + yellow sharps cup on right (x=19..25)
    c.ellipse(21.0, 11.5, 3.0, 1.6, st[3])
    c.ellipse(21.0, 11.2, 2.2, 1.0, st[6])
    c.line(20, 11, 22, 9, wh[6])  # gleaming surgical scissors/forceps!
    c.rect(23, 7, 25, 10, yl[4])  # mini biohazard sharps cup
    c.hline(23, 25, 7, rd[3])

    c.outline_silhouette(kr[1], 2, 5, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-inf-bed", 2, 3, "Class B", make_inf_bed),
    ("mc-w01-inf-cab", 2, 3, "Class B", make_inf_cab),
    ("mc-w01-inf-scl", 1, 3, "Class A", make_inf_scl),
    ("mc-w01-inf-eye", 1, 2, "Class A (hang)", make_inf_eye),
    ("mc-w01-inf-dsk", 3, 2, "Class B", make_inf_dsk),
    ("mc-w01-inf-str", 3, 2, "Class B", make_inf_str),
    ("mc-w01-inf-aed", 1, 2, "Class A (hang)", make_inf_aed),
    ("mc-w01-inf-scr", 3, 3, "Class B", make_inf_scr),
    ("mc-w01-inf-snd", 1, 3, "Class A", make_inf_snd),
    ("mc-w01-inf-crt", 2, 2, "Class B", make_inf_crt),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 21, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b08 School Infirmary (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 44, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 248
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 43, 58, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 178, 200, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc01_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
