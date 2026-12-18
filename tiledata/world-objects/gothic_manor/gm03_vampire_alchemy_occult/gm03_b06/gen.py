#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b06.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b06
Title: 지하 고문·심문실 철처녀·족쇄 벽·화덕·사슬 도르래 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. gm-w03-dun-irn (2x3 = 32x48, Class A)
# Spiked dark cast-iron medieval iron maiden cabinet standing half-open on stone floor.
# ---------------------------------------------------------------------------
def make_dun_irn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    st = R["steel"]
    sn = R["stone"]
    rd = R["red"]
    ch = R["cha"]

    # Stone plinth base (3/4 top + front elevation)
    c.rect(5, 38, 27, 41, sn[3])
    c.hline(5, 27, 38, sn[4])
    c.hline(5, 27, 41, sn[5])
    c.rect(5, 42, 27, 44, sn[1])
    c.vline(12, 42, 44, sn[0])
    c.vline(20, 42, 44, sn[0])

    # Main sarcophagus cabinet body (back shell + 3/4 top cap)
    # 3/4 coffin hood top plane (y=3..8, 6px deep)
    c.chamfer_rect(9, 3, 23, 8, 2, ku[4])
    c.hline(11, 21, 3, ku[5])
    c.hline(9, 23, 8, ku[6])  # crisp front lip
    c.hline(9, 23, 9, ku[1])  # overhang shadow

    # Head hood section (y=10..16)
    c.rect(9, 10, 23, 16, ku[3])
    c.vline(9, 10, 16, ku[4])
    c.vline(23, 10, 16, ku[1])
    # Grim face relief + eye slit
    c.rect(12, 11, 20, 15, ku[2])
    c.hline(13, 19, 11, ku[4])
    c.hline(13, 15, 13, ku[0])
    c.hline(17, 19, 13, ku[0])
    c.vline(16, 12, 14, ku[4])
    c.hline(14, 18, 15, ku[1])

    # Shoulder flare top shelf (3/4 bevel y=17..19)
    c.rect(7, 17, 25, 18, ku[4])
    c.hline(7, 25, 18, ku[5])

    # Torso / lower body (y=19..39)
    c.rect(8, 19, 24, 39, ku[2])
    # Dark interior cavity revealed on left-center (x=10..17, y=19..38)
    c.rect(10, 19, 17, 38, ku[0])
    c.rect(11, 20, 16, 37, R["ink"][0])
    # Subtle dried crimson stain on back cavity floor
    c.vline(13, 33, 37, rd[0])
    c.hline(12, 15, 37, rd[1])

    # Back-wall interior steel spikes
    for sy in (21, 25, 29, 33):
        c.px(12, sy, st[4])
        c.px(13, sy, st[6])
        c.px(15, sy + 1, st[4])
        c.px(16, sy + 1, st[6])

    # Right door leaf (closed, x=18..24, y=19..39)
    c.rect(18, 19, 24, 39, ku[3])
    c.vline(18, 19, 39, ku[4])
    c.vline(24, 19, 39, ku[1])
    # Horizontal riveted iron straps on right door
    for by in (21, 28, 35):
        c.hline(18, 24, by, ku[1])
        c.hline(18, 24, by + 1, ku[4])
        c.px(20, by + 1, st[5])
        c.px(23, by + 1, ch[4])  # rusted hinge pin

    # Left door leaf swung half-open forward/left (x=2..9, y=18..39)
    # 3/4 top thickness of swung door (y=18..20)
    c.poly([(8, 18), (9, 19), (4, 21), (2, 20)], ku[5])
    # Outer iron edge + inner spiked face angled toward viewer
    c.poly([(2, 21), (4, 21), (4, 40), (2, 39)], ku[4])
    c.poly([(5, 21), (9, 19), (9, 38), (5, 40)], ku[1])
    # Sharp gleaming spikes protruding inward from the open left door!
    for sy in (23, 27, 31, 35):
        c.hline(6, 8, sy, st[4])
        c.px(9, sy, st[6])
        c.px(7, sy + 2, st[5])
        c.px(8, sy + 2, st[6])

    # Outline & ground shadow
    c.outline_silhouette(ku[0], 1, 2, 28, 45)
    c.shadow_under(6, 29, 45, 46, R["asphalt"][0])
    c.shadow_under(28, 29, 41, 45, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-dun-rck (4x2 = 64x32, Class B)
# Heavy dark-oak dungeon tension frame with iron ratchet rollers and coiled hemp ropes.
# ---------------------------------------------------------------------------
def make_dun_rck() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    kn = R["kinari"]

    # Four heavy oak legs (back legs higher/darker, front legs lower/brighter)
    for lx in (6, 54):
        c.rect(lx, 17, lx + 3, 23, dw[1])
        c.rect(lx, 21, lx + 3, 28, wd[1])
        c.vline(lx, 21, 28, wd[3])
        c.hline(lx, lx + 3, 28, dw[0])
    # Center support leg
    c.rect(30, 22, 33, 27, wd[1])
    c.vline(30, 22, 27, wd[2])
    # Lower horizontal stretcher rail
    c.rect(9, 24, 54, 25, dw[2])
    c.hline(9, 54, 24, wd[2])

    # True 3/4 rectangular frame top plane (x=4..59, y=5..17 -> 13px deep!)
    # Recessed interior bed cavity first
    c.rect(6, 7, 57, 15, dw[1])
    # Slatted wooden torture bed crossbars inside
    for sx in range(16, 48, 5):
        c.rect(sx, 7, sx + 2, 15, wd[2])
        c.vline(sx, 7, 15, wd[3])
        c.vline(sx + 2, 7, 15, dw[1])

    # Left & Right cylindrical tension rollers (x=9..13, x=50..54, y=7..15)
    for rx in (9, 50):
        c.rect(rx, 7, rx + 4, 15, wd[3])
        c.vline(rx + 1, 7, 15, wd[5])
        c.vline(rx + 4, 7, 15, dw[2])
        # Coiled hemp rope wraps around each roller
        for ry in (8, 10, 13, 14):
            c.hline(rx, rx + 4, ry, ch[5])
            c.px(rx + 1, ry, ch[7])
        # Iron ratchet gear wheel at front end of roller
        c.rect(rx + 1, 15, rx + 3, 17, st[3])
        c.px(rx + 2, 15, st[5])

    # Stretched taut hemp ropes & leather/iron cuffs across the bed
    for ry in (9, 13):
        c.hline(14, 25, ry, ch[6])
        c.hline(14, 25, ry + 1, ch[4])
        c.hline(38, 49, ry, ch[6])
        c.hline(38, 49, ry + 1, ch[4])
        # Iron shackle cuffs in middle zone
        c.rect(25, ry - 1, 27, ry + 1, st[4])
        c.px(26, ry - 1, st[6])
        c.rect(36, ry - 1, 38, ry + 1, st[4])
        c.px(37, ry - 1, st[6])
    # Center iron ring & tension chain
    c.hline(28, 35, 11, st[3])
    c.px(31, 11, kn[3])
    c.px(32, 11, st[5])

    # Heavy outer oak top frame rails (parallel rectangle, zero trapezoid!)
    c.rect(4, 5, 59, 6, wd[3])
    c.hline(4, 59, 5, wd[4])
    c.rect(4, 16, 59, 17, wd[4])
    c.hline(4, 59, 17, wd[5])  # crisp front edge highlight
    c.rect(4, 5, 6, 17, wd[3])
    c.rect(57, 5, 59, 17, wd[3])

    # Front elevation apron of frame (y=18..21)
    c.rect(4, 18, 59, 21, wd[1])
    c.hline(4, 59, 18, dw[1])  # 1px overhang shadow

    # Riveted black-iron corner brackets & ratchet crank levers
    for bx in (4, 56):
        c.rect(bx, 5, bx + 3, 7, ku[3])
        c.px(bx + 1, 5, st[5])
        c.rect(bx, 16, bx + 3, 21, ku[2])
        c.px(bx + 1, 17, st[5])
        c.px(bx + 2, 20, st[4])
    # Ratchet wheel + crank lever protruding at front-left & front-right
    c.rect(10, 18, 13, 21, ku[3])
    c.line(11, 19, 15, 23, st[4])
    c.px(15, 23, wd[4])
    c.rect(50, 18, 53, 21, ku[3])
    c.line(52, 19, 56, 14, st[5])
    c.px(56, 14, ch[6])

    c.outline_silhouette(dw[0], 2, 3, 61, 29)
    c.shadow_under(6, 59, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-dun-brz (2x2 = 32x32, Class B)
# Black iron dungeon coal brazier glowing orange-red with iron tongs resting inside.
# ---------------------------------------------------------------------------
def make_dun_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    og = R["orange"]

    # Tripod / 4-legged forged iron base legs
    c.line(8, 21, 5, 27, ku[2])
    c.line(9, 21, 6, 27, ku[4])
    c.line(23, 21, 26, 27, ku[1])
    c.line(22, 21, 25, 27, ku[3])
    c.rect(14, 22, 17, 28, ku[2])
    c.vline(15, 22, 28, ku[4])
    # Lower iron ring connecting legs
    c.hline(8, 23, 24, ku[2])
    c.hline(9, 22, 25, ku[3])

    # Brazier cage front elevation (y=14..22)
    c.poly([(5, 13), (26, 13), (23, 22), (8, 22)], ku[1])
    # Glowing coal core visible between vertical iron cage ribs!
    c.rect(8, 15, 23, 20, rd[1])
    c.rect(10, 16, 21, 19, og[2])
    c.hline(12, 19, 17, og[4])
    # Vertical iron cage bars across front face
    for bx in (8, 11, 14, 17, 20, 23):
        c.vline(bx, 14, 21, ku[3])
        if bx <= 17:
            c.vline(bx, 15, 19, ku[4])
    # Bottom iron bowl rim
    c.hline(8, 23, 21, ku[4])
    c.hline(8, 23, 22, ku[1])

    # 3/4 elliptical top iron rim & burning coal bed (y=7..14 -> 8px deep!)
    c.ellipse(15.5, 10.5, 11.0, 4.2, ku[3])
    c.ellipse(15.5, 10.5, 9.5, 3.2, ku[1])
    # Mound of dark coals + glowing red/orange embers
    c.ellipse(15.5, 10.3, 8.5, 2.8, rd[1])
    for ex, ey, col in (
        (10, 10, ku[2]), (12, 9, og[2]), (14, 10, og[4]), (16, 9, ku[1]),
        (18, 10, og[3]), (20, 11, rd[2]), (13, 11, og[3]), (16, 11, og[4]),
        (11, 11, rd[3]), (19, 9, ku[2]), (15, 10, og[5]),
    ):
        c.px(ex, ey, col)
    # Front iron lip highlight
    c.hline(8, 23, 14, ku[5])
    c.px(7, 13, st[5])
    c.px(24, 13, st[4])

    # Iron branding rod & tongs resting diagonally into the coals (up-right)
    c.line(16, 10, 27, 2, st[3])
    c.line(17, 11, 28, 4, st[4])
    c.px(27, 2, st[6])
    c.px(28, 3, st[6])
    c.px(29, 4, st[5])

    c.outline_silhouette(ku[0], 3, 1, 30, 29)
    # Re-pop hot glowing ember highlights & heated branding tip AFTER outline!
    c.px(14, 10, og[5])
    c.px(16, 11, og[5])
    c.px(15, 10, og[4])
    c.px(17, 10, og[4])
    c.px(13, 17, og[4])
    c.px(16, 17, og[5])
    c.px(19, 17, og[3])

    c.shadow_ellipse(16.0, 28.5, 11.0, 2.0, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-dun-stk (3x2 = 48x32, Class B)
# Weathered iron-hinged dark-oak medieval pillory stocks mounted on heavy timber posts.
# ---------------------------------------------------------------------------
def make_dun_stk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]

    # Base heavy sleeper feet (left & right 3/4 timber skids)
    for sx in (5, 37):
        # 3/4 top of base skid
        c.rect(sx, 22, sx + 5, 25, wd[3])
        c.hline(sx, sx + 5, 22, wd[4])
        c.hline(sx, sx + 5, 25, wd[5])
        # Front face of skid
        c.rect(sx, 26, sx + 5, 28, wd[1])
    # Connecting bottom floor beam
    c.rect(11, 24, 36, 26, dw[3])
    c.hline(11, 36, 24, wd[3])
    c.rect(11, 27, 36, 28, dw[1])

    # Two upright heavy oak posts (x=6..10 and x=37..41)
    for px0 in (6, 37):
        # 3/4 square top cap of post (y=4..7, 4px deep)
        c.rect(px0, 4, px0 + 4, 7, wd[4])
        c.hline(px0, px0 + 4, 4, fw[3])
        c.hline(px0, px0 + 4, 7, fw[4])
        # Post front shaft (y=8..25)
        c.rect(px0, 8, px0 + 4, 25, wd[2])
        c.vline(px0, 8, 25, wd[3])
        c.vline(px0 + 4, 8, 25, dw[2])

    # Main pillory stocks split locking board (x=11..36)
    # 3/4 top thickness of upper hinged oak beam (y=7..10, 4px deep!)
    c.rect(11, 7, 36, 10, fw[2])
    c.hline(11, 36, 7, fw[3])
    c.hline(11, 36, 10, fw[4])  # crisp front lip

    # Upper & lower stock plank front elevation (y=11..22, split seam at y=16..17)
    c.rect(11, 11, 36, 16, wd[3])
    c.hline(11, 36, 11, dw[2])  # overhang line
    c.rect(11, 17, 36, 22, wd[2])
    c.hline(11, 36, 16, dw[0])  # horizontal split seam between upper & lower beam
    c.hline(11, 36, 22, dw[1])

    # Wood grain texture lines
    c.hline(13, 20, 13, wd[4])
    c.hline(27, 34, 13, wd[4])
    c.hline(12, 19, 20, dw[3])
    c.hline(28, 35, 20, dw[3])

    # Three prisoner cutouts: center larger head hole (cx=23.5) + two wrist holes (cx=15.5, cx=31.5)
    # Center neck cutout
    c.ellipse(23.5, 16.5, 3.2, 3.0, dw[0])
    c.ellipse(23.5, 16.8, 2.3, 2.2, R["ink"][0])
    c.hline(22, 25, 19, fw[3])  # bottom interior wood thickness lit from top-left!
    # Left & right wrist cutouts
    for wx in (15.5, 31.5):
        c.ellipse(wx, 16.5, 2.0, 2.0, dw[0])
        c.rect(int(wx - 1), 16, int(wx + 1), 17, R["ink"][0])
        c.hline(int(wx - 1), int(wx + 1), 18, fw[3])

    # Iron hinge strap on left post + heavy hasp & padlock on right post
    c.rect(9, 7, 13, 10, ku[4])
    c.rect(9, 14, 12, 18, ku[3])
    c.px(10, 15, st[5])
    c.px(10, 17, st[5])

    # Right iron latch hasp + bronze/iron padlock + hanging chain
    c.rect(35, 7, 38, 10, ku[4])
    c.rect(35, 13, 38, 19, ku[3])
    c.rect(35, 18, 38, 21, ch[4])
    c.px(36, 19, ch[6])
    # Short iron chain dangling from right post
    for cy in range(19, 26, 2):
        c.px(42, cy, st[3])
        c.px(42, cy + 1, ku[2])

    c.outline_silhouette(dw[0], 3, 2, 44, 29)
    c.shadow_under(5, 43, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-dun-chn (2x4 = 32x64, Class A)
# Heavy iron dungeon winch frame suspending thick rusted chains and forged ring.
# ---------------------------------------------------------------------------
def make_dun_chn() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    sn = R["stone"]
    dw = R["darkwood"]

    # Heavy bolted stone & cast-iron floor pedestals (left & right)
    for bx in (3, 22):
        c.rect(bx, 53, bx + 6, 56, sn[3])
        c.hline(bx, bx + 6, 53, sn[4])
        c.hline(bx, bx + 6, 56, sn[5])
        c.rect(bx, 57, bx + 6, 60, sn[1])
        # Bolted iron flange boot
        c.rect(bx + 1, 50, bx + 5, 54, ku[3])
        c.px(bx + 1, 51, st[5])
        c.px(bx + 5, 51, st[4])

    # Floor cross brace connecting pedestals
    c.rect(9, 55, 22, 57, ku[2])
    c.hline(9, 22, 55, ku[4])

    # Two tall riveted black-iron gantry uprights (x=5..8 and x=23..26, y=9..51)
    for ux in (5, 23):
        c.rect(ux, 9, ux + 3, 51, ku[2])
        c.vline(ux, 9, 51, ku[4])
        c.vline(ux + 1, 9, 51, ku[3])
        c.vline(ux + 3, 9, 51, ku[1])
        for ry in range(14, 50, 7):
            c.px(ux + 1, ry, st[5])

    # Diagonal iron corner gussets at top
    c.line(8, 16, 12, 11, ku[3])
    c.line(9, 16, 13, 11, ku[4])
    c.line(23, 16, 19, 11, ku[2])
    c.line(22, 16, 18, 11, ku[3])

    # 3/4 Heavy Overhead Crossbeam (y=3..8 top plane = 6px deep! + front girder y=9..12)
    c.rect(3, 3, 28, 8, ku[4])
    c.hline(3, 28, 3, ku[5])
    c.rect(5, 4, 26, 7, dw[3])  # heavy oak core timber inlaid inside iron channel
    c.hline(5, 26, 4, R["wood"][3])
    c.hline(3, 28, 8, st[5])  # crisp front iron edge
    c.rect(3, 9, 28, 12, ku[2])
    c.hline(3, 28, 9, ku[1])
    for rx in (5, 10, 21, 26):
        c.px(rx, 10, st[5])

    # Central iron pulley wheel housing (cx=15.5, y=10..18)
    c.rect(13, 10, 18, 14, ku[3])
    c.ellipse(15.5, 15.5, 3.2, 3.2, st[3])
    c.ellipse(15.5, 15.5, 1.8, 1.8, ch[3])  # rusted axle hub
    c.px(14, 14, st[6])

    # Side winch drum + ratchet wheel mounted on right upright (x=19..28, y=34..42)
    c.rect(19, 35, 25, 40, ch[3])  # rusted chain spool
    for wx in (20, 22, 24):
        c.vline(wx, 35, 40, st[4])
    c.rect(25, 34, 27, 41, ku[4])
    # Crank arm
    c.line(27, 37, 29, 32, st[5])
    c.px(29, 31, ch[6])
    # Diagonal taut haul chain from pulley down to winch drum
    c.line(18, 16, 21, 35, ku[3])
    c.line(18, 17, 21, 36, st[4])

    # Main heavy vertical rusted chain suspended in center (x=14..17, y=18..38)
    for cy in range(18, 38, 4):
        # Alternating oval link & edge-on link
        c.rect(14, cy, 17, cy + 2, ku[3])
        c.px(14, cy + 1, st[5])
        c.px(17, cy + 1, ch[3])  # rust patina
        c.px(15, cy + 1, ku[0])
        c.vline(15, cy + 2, cy + 3, st[4])
        c.vline(16, cy + 2, cy + 3, ch[4])

    # Massive forged shackle ring + twin hooks hanging at bottom of chain (y=38..50)
    c.ellipse_ring(15.5, 42.0, 4.0, 4.0, ku[3])
    c.ellipse_ring(15.5, 42.0, 3.2, 3.2, st[4])
    c.px(13, 40, st[6])
    c.px(14, 39, st[6])
    # Forged iron hook below ring
    c.vline(15, 46, 49, st[4])
    c.vline(16, 46, 50, ku[3])
    c.hline(14, 16, 50, st[4])
    c.px(13, 49, st[6])

    c.outline_silhouette(ku[0], 1, 1, 30, 61)
    c.shadow_under(4, 29, 61, 62, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-dun-tbl (3x2 = 48x32, Class B)
# Scarred dark timber dungeon desk with iron keys, quill, flickering candle, and ledger.
# ---------------------------------------------------------------------------
def make_dun_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ku = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]

    # Four sturdy square timber legs + bottom stretcher bar
    for lx in (5, 39):
        c.rect(lx, 20, lx + 3, 28, wd[1])
        c.vline(lx, 20, 28, wd[3])
        c.vline(lx + 3, 20, 28, dw[1])
    c.rect(9, 24, 38, 25, dw[2])
    c.hline(9, 38, 24, wd[2])

    # Front drawer apron (y=17..22)
    c.rect(4, 17, 43, 22, wd[2])
    c.hline(4, 43, 17, dw[1])  # 1px overhang shadow under tabletop
    # Two drawer frames with iron pulls & central lock plate
    c.frame(7, 18, 22, 21, dw[2])
    c.frame(25, 18, 40, 21, dw[2])
    c.hline(13, 16, 19, ch[5])
    c.hline(31, 34, 19, ch[5])
    c.rect(23, 18, 24, 20, st[4])

    # True 3/4 rectangular scarred timber tabletop (x=3..44, y=5..16 -> 12px deep!)
    c.rect(3, 5, 44, 16, wd[3])
    c.hline(3, 44, 5, wd[4])
    c.vline(3, 5, 16, wd[4])
    c.vline(44, 5, 16, wd[2])
    # Horizontal plank seams & knife scars
    c.hline(4, 43, 9, dw[2])
    c.hline(4, 43, 13, dw[2])
    c.line(8, 7, 11, 8, dw[1])
    c.line(33, 14, 36, 15, dw[1])
    # Crisp front bevel lip
    c.hline(3, 44, 16, fw[3])
    # Iron corner straps on desk corners
    for cx0 in (3, 42):
        c.rect(cx0, 5, cx0 + 2, 6, ku[3])
        c.rect(cx0, 15, cx0 + 2, 16, ku[3])
        c.px(cx0 + 1, 15, st[5])

    # 1) Ring of forged iron jailer keys on left (x=6..13, y=9..14)
    c.ellipse_ring(8.0, 11.5, 2.0, 1.8, st[5], 24)
    c.hline(10, 14, 11, st[5])
    c.px(13, 12, st[4])
    c.px(14, 12, st[6])
    c.line(9, 13, 12, 15, st[4])
    c.px(12, 14, st[6])

    # 2) Open parchment interrogation ledger in center (x=16..29, y=7..14)
    c.rect(16, 7, 29, 14, rd[1])  # burgundy leather cover border
    c.rect(17, 7, 22, 13, cr[4])  # left page
    c.rect(23, 7, 28, 13, cr[5])  # right page
    c.vline(22, 7, 13, cr[2])     # spine crease
    # Tiny dark ink lines & crimson blood/wax seal
    for ly in (9, 11):
        c.hline(18, 21, ly, ku[2])
        c.hline(24, 27, ly, ku[2])
    c.rect(26, 11, 27, 12, rd[3])
    c.px(26, 14, rd[4])  # red ribbon bookmark hanging over front edge!
    c.px(26, 15, rd[3])

    # 3) Dark glass inkpot + angled pale feather quill (x=31..35, y=4..11)
    c.rect(31, 9, 33, 11, ku[1])
    c.px(32, 9, st[5])
    c.line(32, 9, 35, 4, cr[5])
    c.line(33, 8, 36, 5, cr[6])

    # 4) Iron saucer candlestick on right (x=37..41, y=4..13)
    c.ellipse(39.0, 12.0, 2.5, 1.5, ku[3])
    c.px(38, 12, st[4])
    c.rect(38, 7, 40, 11, cr[4])
    c.vline(38, 7, 11, cr[6])

    c.outline_silhouette(dw[0], 1, 2, 46, 29)
    # Draw flickering candle flame AFTER outline so it glows cleanly!
    c.vline(39, 3, 6, og[3])
    c.px(38, 5, og[2])
    c.px(40, 5, og[2])
    c.px(39, 4, og[5])
    c.px(39, 5, og[5])

    c.shadow_under(5, 44, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-dun-wll (3x2 = 48x32, Class B, hang=True)
# Riveted iron dungeon restraint plate with twin chained wrist manacles.
# ---------------------------------------------------------------------------
def make_dun_wll() -> Canvas:
    c = Canvas(3, 2)  # 48x32, wall-mounted (hang=True, NO floor shadow)
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]

    # Heavy forged horizontal black-iron wall mounting plate (x=4..43, y=5..13)
    # Slim 2px 3/4 top edge thickness showing iron bar protruding from stone wall
    c.chamfer_rect(4, 5, 43, 7, 1, ku[4])
    c.hline(5, 42, 5, ku[5])
    c.hline(4, 43, 7, st[4])  # crisp front top edge
    # Front vertical bolted iron bar (y=8..13)
    c.chamfer_rect(4, 8, 43, 13, 1, ku[2])
    c.hline(5, 42, 8, ku[3])
    c.hline(5, 42, 13, ku[1])

    # Large forged corner bolts & rust streaks
    for rx in (7, 19, 28, 40):
        c.rect(rx, 9, rx + 1, 10, st[4])
        c.px(rx, 9, st[6])
        c.px(rx, 11, ch[2])

    # Central heavy anchor staple & short iron ring (cx=23.5)
    c.rect(22, 8, 25, 12, ku[4])
    c.px(23, 9, st[6])
    c.ellipse_ring(23.5, 15.0, 3.0, 3.0, st[3], 32)
    c.px(21, 14, st[6])

    # Left & Right welded staple mounts (x=12..14, x=33..35) with dangling chains + manacles
    for mx, side in ((13, -1), (34, 1)):
        c.rect(mx - 1, 9, mx + 1, 12, ku[4])
        c.px(mx, 9, st[6])
        # Chain links dropping down (y=13..22)
        for idx, cy in enumerate(range(13, 22, 3)):
            ox = side if (idx % 2 == 1) else 0
            c.rect(mx - 1 + ox, cy, mx + 1 + ox, cy + 2, ku[3])
            c.px(mx - 1 + ox, cy + 1, st[5])
            c.px(mx + ox, cy + 1, ku[0])
            c.px(mx + 1 + ox, cy + 1, ch[3])

        # Hinged steel wrist manacle cuff at bottom (cy=25)
        cx_m = mx + side
        c.ellipse_ring(float(cx_m), 25.5, 3.5, 3.2, ku[3], 40)
        c.ellipse_ring(float(cx_m), 25.5, 2.8, 2.5, st[4], 40)
        c.px(cx_m - 2, 23, st[6])
        c.px(cx_m - 1, 23, st[6])
        # Square key-lock block on outer side of cuff
        lx = cx_m - 4 if side < 0 else cx_m + 3
        c.rect(lx, 24, lx + 1, 27, ku[4])
        c.px(lx, 25, st[6])

    c.outline_silhouette(ku[0], 2, 3, 45, 30)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-dun-bal (2x2 = 32x32, Class B)
# Forged black cast-iron prisoner ball-and-chain resting beside damp flagstones.
# ---------------------------------------------------------------------------
def make_dun_bal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]

    # Ground contact shadow first under chain & iron sphere
    c.ellipse(12.0, 23.0, 8.5, 3.2, R["asphalt"][0])
    c.ellipse(23.0, 21.5, 6.5, 3.0, R["asphalt"][0])

    # Heavy forged cast-iron sphere (cx=11.5, cy=16.5, r=7.8)
    for y in range(8, 26):
        for x in range(3, 21):
            dx = (x - 11.5) / 7.6
            dy = (y - 16.5) / 7.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Top-left spherical lighting
                ld = math.hypot(dx + 0.38, dy + 0.42)
                if ld < 0.32:
                    col = st[5]
                elif ld < 0.58:
                    col = ku[5]
                elif ld < 0.88:
                    col = ku[3]
                elif ld < 1.18:
                    col = ku[2]
                else:
                    col = ku[1]
                c.px(x, y, col)

    # Riveted equatorial forged seam around iron ball
    c.hline(5, 18, 17, ku[1])
    c.hline(6, 17, 18, ku[4])
    for rx in (7, 11, 15):
        c.px(rx, 18, st[5])
    # Top bright crisp specular dot
    c.px(9, 12, st[6])
    c.px(10, 12, st[6])
    c.px(9, 13, st[5])

    # Forged top staple swivel eye on upper-right of ball
    c.rect(14, 9, 17, 11, ku[4])
    c.px(15, 9, st[6])

    # Heavy iron chain links snaking down-right across the floor
    links = [(17, 12), (19, 15), (20, 18), (19, 21), (22, 22), (24, 19)]
    for lx, ly in links:
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, ku[3])
        c.px(lx - 1, ly - 1, st[5])
        c.px(lx, ly, ku[0])
        c.px(lx + 1, ly + 1, ch[3])

    # Heavy hinged ankle shackle cuff lying in 3/4 perspective on right (x=20..28, y=12..18)
    c.ellipse(24.5, 15.0, 4.2, 2.8, ku[3])
    c.ellipse(24.5, 14.5, 4.2, 2.5, st[4])
    c.ellipse(24.5, 14.8, 2.3, 1.3, R["asphalt"][0])  # interior hole of cuff
    c.px(22, 13, st[6])
    c.px(23, 12, st[6])
    # Heavy square keyhole lock block on cuff
    c.rect(26, 14, 29, 17, ku[4])
    c.px(27, 14, st[6])
    c.px(28, 16, ku[0])

    c.outline_silhouette(ku[0], 2, 6, 30, 27)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-dun-cag (3x3 = 48x48, Class A)
# Square riveted black-iron dungeon holding cage with heavy padlock.
# ---------------------------------------------------------------------------
def make_dun_cag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    sn = R["stone"]
    kn = R["kinari"]

    # 1) Interior dungeon stone floor pan of the cage (3/4 floor inside, y=31..42)
    c.rect(6, 31, 41, 42, sn[1])
    c.rect(8, 32, 39, 40, sn[2])
    c.hline(8, 39, 36, sn[1])
    c.vline(23, 32, 40, sn[1])
    # Scattered pale straw wisps & clay water bowl inside the cage (behind front bars!)
    for sx, sy in ((11, 37), (12, 38), (14, 37), (15, 39), (32, 36), (34, 37), (33, 38)):
        c.px(sx, sy, ch[5])
        c.px(sx + 1, sy, ch[6])
    # Small tin prisoner bowl inside on left
    c.ellipse(13.0, 35.0, 2.2, 1.4, st[3])
    c.px(12, 34, st[5])

    # 2) Back wall vertical iron bars (darker ku[1..2] for depth separation!)
    for bx in range(11, 38, 5):
        c.vline(bx, 6, 32, ku[1])
        c.vline(bx + 1, 6, 32, ku[2])
    # Back horizontal cross-strap
    c.hline(7, 40, 19, ku[1])

    # 3) True 3/4 Top Iron Grille Plane (x=5..42, y=4..14 -> 11px deep parallel top!)
    # Outer roof frame rails
    c.rect(5, 4, 42, 5, ku[4])
    c.hline(5, 42, 4, ku[5])
    c.rect(5, 13, 42, 14, ku[5])
    c.hline(5, 42, 14, st[5])  # crisp front top edge!
    c.rect(5, 4, 7, 14, ku[4])
    c.rect(40, 4, 42, 14, ku[3])
    # Roof grille crossbars running front-to-back & side-to-side
    c.hline(7, 40, 9, ku[3])
    for gx in (11, 17, 23, 29, 35):
        c.vline(gx, 5, 13, ku[4])
        c.vline(gx + 1, 5, 13, ku[2])

    # 4) Front Elevation Corner Posts & Horizontal Riveted Bands (y=15..43)
    c.rect(5, 15, 7, 43, ku[3])
    c.vline(5, 15, 43, ku[5])
    c.rect(40, 15, 42, 43, ku[2])
    c.vline(40, 15, 43, ku[4])

    # Bottom heavy iron threshold sill (y=41..43)
    c.rect(5, 41, 42, 43, ku[3])
    c.hline(5, 42, 41, ku[5])
    # Middle horizontal reinforcement strap (y=27..28)
    c.rect(5, 27, 42, 28, ku[3])
    c.hline(5, 42, 27, ku[4])

    # Front vertical iron bars (crisp, brighter than back bars!)
    for fx in (11, 16, 21, 26, 31, 36):
        c.vline(fx, 15, 41, ku[4])
        c.vline(fx + 1, 15, 41, ku[2])
        c.px(fx, 15, st[5])
        c.px(fx, 27, st[5])
        c.px(fx, 41, st[5])

    # Central Cage Door Frame (x=18..29, y=16..41) + Heavy Brass/Iron Padlock
    c.vline(18, 16, 41, ku[5])
    c.vline(29, 16, 41, ku[4])
    c.hline(18, 29, 16, ku[4])
    # Heavy padlock hanging on latch at x=28..32, y=26..32
    c.hline(29, 31, 26, st[5])
    c.vline(29, 26, 28, st[5])
    c.vline(31, 26, 28, st[4])
    c.rect(28, 28, 32, 32, ch[5])
    c.vline(28, 28, 32, ch[6])
    c.px(30, 30, ku[0])  # keyhole
    c.px(29, 29, kn[4])

    # Corner rivets
    for rx in (6, 41):
        for ry in (5, 14, 27, 42):
            c.px(rx, ry, st[6])

    c.outline_silhouette(ku[0], 3, 2, 44, 44)
    c.shadow_under(6, 44, 45, 46, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-dun-trc (1x2 = 16x32, Class A, hang=True)
# Rusted wrought-iron dungeon wall torch blazing bright orange against dark stone.
# ---------------------------------------------------------------------------
def make_dun_trc() -> Canvas:
    c = Canvas(1, 2)  # 16x32, wall-mounted (hang=True, NO floor shadow)
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    dw = R["darkwood"]
    rd = R["red"]
    og = R["orange"]

    # Wrought-iron vertical wall mounting backplate (x=5..10, y=15..28)
    c.rect(6, 15, 9, 16, ku[4])  # 2px top bevel of wall plate
    c.rect(6, 17, 9, 28, ku[2])
    c.vline(6, 17, 28, ku[4])
    c.px(7, 18, st[5])
    c.px(8, 26, st[5])
    c.px(8, 22, ch[3])  # rust spot

    # Diagonal support strut + iron ring holder
    c.line(7, 24, 10, 18, ku[3])
    c.hline(5, 10, 20, ku[4])

    # Wooden pitch torch shaft angled slightly forward
    c.rect(7, 14, 8, 25, dw[3])
    c.vline(7, 14, 25, ch[4])

    # Rusted wrought-iron cresset basket at top of torch (x=4..11, y=11..16)
    # 3/4 rim of iron basket
    c.hline(4, 11, 11, ku[4])
    c.hline(4, 11, 12, st[4])
    c.poly([(4, 12), (11, 12), (9, 16), (6, 16)], ku[2])
    # Basket vertical prongs & glowing pitch coals inside
    c.px(6, 13, og[2])
    c.px(8, 13, og[3])
    c.px(9, 13, rd[2])
    for bx in (4, 6, 9, 11):
        c.vline(bx, 11, 15, ku[4] if bx <= 6 else ku[2])
    c.px(5, 14, ch[3])

    c.outline_silhouette(ku[0], 2, 9, 13, 29)

    # Blazing dungeon fire drawn AFTER outline so flame edges glow vividly!
    # Outer crimson/dark-orange tongues
    c.poly([(4, 11), (11, 11), (12, 7), (9, 3), (7, 2), (4, 6)], og[1])
    c.poly([(5, 11), (10, 11), (11, 7), (8, 3), (5, 7)], og[2])
    # Mid bright orange flame body
    c.poly([(5, 11), (10, 11), (9, 6), (7, 4), (6, 7)], og[3])
    c.rect(6, 7, 9, 10, og[4])
    c.px(7, 5, og[4])
    c.px(8, 6, og[4])
    # Hot yellow-gold flame core + rising ember sparks
    c.rect(7, 8, 8, 11, og[5])
    c.px(7, 7, og[5])
    c.px(5, 3, og[3])
    c.px(10, 2, og[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-dun-irn", 2, 3, "Class A", make_dun_irn),
    ("gm-w03-dun-rck", 4, 2, "Class B", make_dun_rck),
    ("gm-w03-dun-brz", 2, 2, "Class B", make_dun_brz),
    ("gm-w03-dun-stk", 3, 2, "Class B", make_dun_stk),
    ("gm-w03-dun-chn", 2, 4, "Class A", make_dun_chn),
    ("gm-w03-dun-tbl", 3, 2, "Class B", make_dun_tbl),
    ("gm-w03-dun-wll", 3, 2, "Class B (hang)", make_dun_wll),
    ("gm-w03-dun-bal", 2, 2, "Class B", make_dun_bal),
    ("gm-w03-dun-cag", 3, 3, "Class A", make_dun_cag),
    ("gm-w03-dun-trc", 1, 2, "Class A (hang)", make_dun_trc),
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
    cell_w, cell_h = 328, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b06 Dungeon & Interrogation Chamber (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(230, 236, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("gm03_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
