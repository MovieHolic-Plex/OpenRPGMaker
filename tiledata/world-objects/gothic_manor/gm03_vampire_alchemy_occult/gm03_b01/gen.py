#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b01.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b01
Title: 연금술·약학 연구실 유리 증류기·시약 선반·표본 병·저울 (10)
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def cylinder(
        self,
        cx: float,
        y_top: int,
        y_bot: int,
        rx: float,
        ry: float,
        cols_body: list[RGBA],
        col_top: RGBA,
        col_rim: RGBA | None = None,
    ) -> None:
        """True 3/4 cylinder with elliptical top cap and left-to-right shaded body."""
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        width = max(1, x1 - x0)
        n = len(cols_body)
        for y in range(y_top, y_bot + 1):
            for x in range(x0, x1 + 1):
                t = (x - x0) / width
                # Left-center highlight, right shadow
                if t < 0.15:
                    idx = max(0, min(n - 1, n - 2))
                elif t < 0.42:
                    idx = n - 1
                elif t < 0.68:
                    idx = max(0, n - 2)
                elif t < 0.86:
                    idx = max(0, n - 3)
                else:
                    idx = 0
                self.px(x, y, cols_body[idx])
        self.ellipse(cx, y_bot, rx, ry, cols_body[0])
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            idx = n - 1 if 0.15 <= t < 0.45 else (max(0, n - 2) if t < 0.72 else 0)
            self.vline(x, y_top, y_bot, cols_body[idx])
        # Curved bottom edge
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        for y in range(y_bot, int(y_bot + ry + 2)):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - y_bot) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    t = (x - x0) / width
                    idx = max(0, n - 2) if 0.15 <= t < 0.55 else (max(0, n - 3) if t < 0.78 else 0)
                    self.px(x, y, cols_body[idx])
        # Elliptical top cap
        if col_rim is not None:
            self.ellipse(cx, y_top, rx, ry, col_rim)
            self.ellipse(cx, y_top, max(1.0, rx - 1.0), max(0.8, ry - 0.8), col_top)
        else:
            self.ellipse(cx, y_top, rx, ry, col_top)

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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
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
# 1. gm-w03-alc-tbl (4x2 = 64x32, Class B)
# Dark-oak alchemist table crowded with coiled glass alembics, crimson flasks, and brass burner.
# ---------------------------------------------------------------------------
def make_alc_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    rd = R["red"]
    gr = R["green"]
    kn = R["kinari"]
    wh = R["white"]
    kr = R["kuro"]

    # Rear recessed legs (3/4 depth offset)
    for lx in (8, 52):
        c.rect(lx, 20, lx + 3, 26, dw[1])
        c.vline(lx + 1, 20, 26, dw[2])

    # Front carved dark-oak legs
    for lx in (5, 29, 55):
        c.rect(lx, 22, lx + 3, 29, dw[1])
        c.vline(lx + 1, 22, 28, wd[3])
        c.hline(lx, lx + 3, 25, ch[4])  # brass ferrule ring
        c.hline(lx, lx + 3, 29, dw[0])

    # Front apron & twin alchemist drawers (y=18..23)
    c.rect(5, 18, 58, 23, dw[2])
    c.hline(5, 58, 18, dw[0])  # eave shadow under tabletop
    c.hline(5, 58, 19, dw[1])
    # Left & right drawer panels
    for dx0, dx1 in ((9, 27), (34, 53)):
        c.rect(dx0, 19, dx1, 22, wd[2])
        c.hline(dx0, dx1, 19, wd[1])
        c.hline(dx0, dx1, 22, dw[1])
        mx = (dx0 + dx1) // 2
        c.rect(mx - 1, 20, mx + 1, 21, ch[5])
        c.px(mx, 20, og[4])

    # Parallel 3/4 rectangular tabletop (y=9..17 -> 8px top + 1px front bevel)
    c.rect(3, 9, 60, 16, wd[3])
    c.hline(3, 60, 9, wd[4])
    c.vline(3, 9, 16, wd[4])
    c.vline(60, 9, 16, wd[1])
    # Plank seams & subtle stain
    for py in (11, 14):
        c.hline(4, 59, py, wd[2])
    c.hline(12, 26, 10, fw[2])
    c.hline(35, 51, 13, fw[2])
    # Front 1px bright lip + 1px lower bevel
    c.hline(3, 60, 16, fw[3])
    c.hline(3, 60, 17, wd[1])
    # Brass corner brackets on tabletop
    for bx in (3, 59):
        c.rect(bx, 9, bx + 1 if bx == 3 else bx, 10, ch[5])
        c.rect(bx, 15, bx + 1 if bx == 3 else bx, 16, ch[6])

    # --- Alchemical Apparatus on Tabletop ---
    # 1) Left: Brass retort stand + spirit burner + boiling crimson round flask (x=8..21)
    c.vline(9, 3, 13, ch[4])
    c.vline(10, 3, 13, ch[6])
    c.hline(7, 12, 13, ch[5])  # stand foot
    # Spirit burner
    c.rect(13, 12, 17, 14, ch[5])
    c.hline(14, 16, 12, og[4])
    # Iron ring clamp
    c.hline(10, 19, 8, kr[3])
    # Round-bottom boiling flask
    c.ellipse(15, 7, 4.2, 3.8, gl[3])
    c.ellipse(15, 8, 3.3, 2.5, rd[2])  # crimson liquid inside
    c.rect(14, 2, 16, 4, gl[4])  # flask neck
    c.hline(13, 17, 2, gl[5])

    # 2) Center: Coiled glass condenser spiral on twin brass pillars -> emerald flask (x=22..42)
    c.vline(25, 5, 14, ch[5])
    c.vline(33, 5, 14, ch[5])
    c.hline(24, 34, 14, ch[3])
    # Glass condenser tube housing
    c.rect(23, 4, 35, 9, gl[2])
    c.hline(23, 35, 4, gl[5])
    c.hline(23, 35, 9, gl[3])
    # Connecting glass bridge from left boiling flask
    c.hline(16, 23, 3, gl[5])
    c.vline(23, 3, 5, gl[5])
    # Receiver Erlenmeyer conical flask with glowing emerald potion (x=36..43)
    c.line(35, 7, 39, 7, gl[5])
    c.vline(39, 7, 10, gl[4])
    c.rect(38, 9, 40, 11, gl[4])
    for fy, hw in ((11, 1), (12, 2), (13, 3), (14, 3)):
        c.hline(39 - hw, 39 + hw, fy, gr[2] if fy >= 12 else gl[3])

    # 3) Right: Wooden test-tube rack (3 glowing vials) + parchment scroll (x=45..58)
    c.rect(45, 9, 54, 13, dw[3])
    c.hline(45, 54, 9, wd[4])
    for vx, vcol in ((47, rd[3]), (50, gl[5]), (53, gr[4])):
        c.vline(vx, 5, 12, vcol)
        c.px(vx, 5, gl[6])
    # Unrolled parchment note with wax seal on front-right corner
    c.rect(47, 13, 57, 15, kn[4])
    c.hline(48, 55, 14, kn[2])
    c.px(55, 14, rd[3])

    c.outline_silhouette(dw[0], 2, 1, 61, 30)
    # Ground drop shadow
    c.shadow_under(5, 60, 28, 30, kr[0])

    # Post-outline luminous highlights: burner flame, crimson flask glow, coiled helix, emerald glow
    c.px(15, 11, gl[5])
    c.px(15, 10, wh[6])  # blue-white spirit flame
    c.hline(14, 16, 8, rd[4])
    c.px(14, 7, rd[5])
    c.px(13, 5, wh[6])  # glass specular on round flask
    # Spiral glass coil inside condenser
    for sx in (25, 28, 31, 34):
        c.line(sx - 1, 8, sx, 5, rd[4])
        c.px(sx, 6, gl[6])
    # Emerald flask glow
    c.hline(38, 40, 13, gr[4])
    c.px(39, 12, gr[5])
    c.px(38, 11, wh[6])
    # Test tube bright cores
    c.px(47, 8, rd[5])
    c.px(50, 8, wh[6])
    c.px(53, 8, gr[5])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-alc-shf (3x3 = 48x48, Class A)
# Tall dark apothecary shelf packed with glowing emerald, crimson, and pale-cyan specimen jars.
# ---------------------------------------------------------------------------
def make_alc_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    rd = R["red"]
    gr = R["green"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]

    # Main cabinet carcass (x=5..42, y=4..44)
    c.rect(5, 4, 42, 44, dw[2])

    # Class A parallel 3/4 rectangular top plane (y=4..10 -> 7px deep)
    c.rect(4, 4, 43, 10, wd[3])
    c.hline(4, 43, 4, wd[4])
    c.vline(4, 4, 10, wd[4])
    c.vline(43, 4, 10, wd[1])
    c.hline(6, 41, 7, wd[2])  # top wood plank grain
    # 1px front crown lip + 2px cornice eave shadow
    c.hline(4, 43, 10, fw[3])
    c.hline(4, 43, 11, dw[1])
    c.hline(5, 42, 12, dw[0])

    # Vertical carved side stiles & central mullion
    c.rect(5, 12, 7, 41, wd[2])
    c.vline(6, 12, 41, wd[3])
    c.rect(40, 12, 42, 41, wd[1])
    c.vline(41, 12, 41, wd[2])

    # Base plinth & bracket feet (y=41..45)
    c.rect(4, 41, 43, 43, wd[2])
    c.hline(4, 43, 41, fw[2])
    c.rect(5, 44, 9, 45, dw[1])
    c.rect(38, 44, 42, 45, dw[1])

    # Three deep shelf bays: y=13..20, y=23..30, y=33..40
    for sy0, sy1 in ((13, 20), (23, 30), (33, 40)):
        c.rect(8, sy0, 39, sy1, dw[0])
        c.hline(8, 39, sy0, dw[1])  # underside shadow
        # Shelf plank front (2px thick)
        if sy1 < 40:
            c.hline(7, 40, sy1 + 1, fw[2])
            c.hline(7, 40, sy1 + 2, wd[1])

    # --- Shelf 1 (y=13..20): Emerald jar, crimson bottle, ivory skull, cyan flask, brass tin ---
    # Emerald specimen jar
    c.rect(9, 15, 13, 20, gr[2])
    c.hline(9, 13, 14, ch[5])
    # Ruby round bottle
    c.rect(15, 16, 19, 20, rd[2])
    c.rect(16, 14, 18, 15, gl[4])
    c.px(17, 13, ch[6])
    # Ivory mini-skull specimen
    c.rect(22, 16, 26, 19, cr[4])
    c.hline(23, 25, 15, cr[5])
    c.hline(23, 25, 20, cr[3])
    c.px(23, 18, dw[0])
    c.px(25, 18, dw[0])
    # Pale-cyan tall vial
    c.rect(29, 15, 32, 20, gl[4])
    c.hline(29, 32, 14, ch[5])
    # Amber elixir jar
    c.rect(34, 16, 38, 20, og[2])
    c.hline(34, 38, 15, ch[5])

    # --- Shelf 2 (y=23..30): Wide cyan organ jar, twin ruby bottles, emerald bell flask, books ---
    c.rect(9, 24, 15, 30, gl[3])
    c.hline(9, 15, 24, ch[5])
    c.rect(11, 26, 13, 28, cr[4])  # suspended pale specimen
    # Twin crimson apothecary bottles with white labels
    for bx in (17, 22):
        c.rect(bx, 25, bx + 3, 30, rd[2])
        c.hline(bx + 1, bx + 2, 24, ch[5])
        c.rect(bx + 1, 27, bx + 2, 28, cr[5])
    # Glowing emerald conical flask
    c.rect(28, 24, 29, 26, gl[4])
    c.rect(27, 27, 30, 30, gr[3])
    # Mini leather herbology tomes on right
    c.rect(33, 24, 35, 30, rd[1])
    c.vline(34, 24, 30, og[4])
    c.rect(36, 25, 38, 30, R["navy"][2])

    # --- Shelf 3 (y=33..40): Apothecary spice drawers (left) + large glowing jars (right) ---
    c.rect(8, 33, 23, 40, wd[2])
    c.vline(15, 33, 40, dw[1])
    c.hline(8, 23, 36, dw[1])
    for dx, dy in ((11, 34), (19, 34), (11, 38), (19, 38)):
        c.hline(dx - 1, dx + 1, dy, cr[4])  # label card
        c.px(dx, dy + 1, og[4])  # brass pull
    # Large emerald & crimson bell jars on right
    c.rect(25, 34, 31, 40, gr[2])
    c.hline(26, 30, 33, ch[6])
    c.rect(33, 34, 38, 40, rd[2])
    c.hline(34, 37, 33, ch[6])

    c.outline_silhouette(dw[0], 3, 3, 44, 46)
    c.shadow_under(5, 44, 45, 46, kr[0])

    # Post-outline glowing elixir cores & glass speculars
    c.rect(10, 16, 11, 19, gr[4])
    c.px(10, 16, gr[5])
    c.px(9, 15, wh[6])
    c.px(16, 17, rd[4])
    c.px(16, 16, wh[6])
    c.vline(30, 16, 19, gl[6])
    c.px(35, 17, og[4])
    c.vline(10, 25, 29, gl[6])
    c.px(28, 28, gr[5])
    c.rect(27, 35, 29, 39, gr[4])
    c.px(27, 36, gr[5])
    c.px(26, 35, wh[6])
    c.rect(35, 35, 36, 39, rd[4])
    c.px(34, 35, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-alc-vat (2x4 = 32x64, Class A)
# Brass-capped cylindrical glass laboratory vat glowing eerie emerald green with rising bubbles.
# ---------------------------------------------------------------------------
def make_alc_vat() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ch = R["cha"]
    og = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    gr = R["green"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    rd = R["red"]
    wh = R["white"]

    # Heavy riveted iron & brass base pedestal (y=46..60)
    c.cylinder(15.5, 53, 59, 11.5, 3.5, [kr[1], kr[2], kr[3], kr[4]], kr[3], kr[2])
    c.cylinder(15.5, 47, 53, 10.0, 3.0, [ch[2], ch[3], ch[5], ch[6]], ch[5], ch[3])
    # Rivets around lower brass collar
    for rx in (8, 12, 16, 20, 23):
        c.px(rx, 50, og[5])
        c.px(rx, 57, st[5])

    # Side copper intake pipe & brass valve wheel on lower left/right
    c.rect(3, 50, 6, 56, ch[3])
    c.vline(4, 50, 56, ch[5])
    # Pressure gauge dial on front pedestal (x=13..18, y=52..57)
    c.ellipse(15.5, 55, 3.0, 3.0, ch[6])
    c.ellipse(15.5, 55, 2.0, 2.0, cr[5])
    # Red valve wheel on right
    c.ellipse(25, 52, 2.2, 2.5, rd[2])
    c.px(25, 52, og[4])

    # Cylindrical glass vat chamber (x=6..25, y=13..46)
    c.cylinder(15.5, 14, 46, 9.5, 2.8, [fl[1], fl[2], gr[2], gr[3], gr[4]], tl[3], gl[4])
    # Top space inside glass above liquid meniscus (y=14..18)
    for y in range(14, 19):
        for x in range(7, 25):
            t = (x - 7) / 17.0
            c.px(x, y, gl[3] if t < 0.5 else gl[1])
    # Glowing emerald liquid elliptical meniscus at y=19
    c.ellipse(15.5, 19, 8.8, 2.5, gr[4])
    c.ellipse(15.5, 19, 6.2, 1.5, gr[5])

    # Eerie organic specimen suspended inside emerald culture fluid (y=24..39)
    c.ellipse(16, 29, 3.8, 5.2, fl[1])
    c.ellipse(15.5, 28, 2.8, 3.8, tl[2])
    c.ellipse(15, 26, 2.2, 2.2, tl[4])  # curled head/core silhouette
    # Umbilical / root filaments inside vat
    c.line(15, 20, 15, 24, fl[2])
    c.line(16, 34, 14, 41, fl[1])
    c.line(17, 33, 19, 39, fl[1])

    # Side vertical brass tie-rods flanking glass cylinder
    for tx in (6, 25):
        c.vline(tx, 13, 47, ch[3] if tx == 25 else ch[5])

    # Top brass dome & elliptical 3/4 cap (y=4..14)
    c.cylinder(15.5, 9, 13, 10.2, 3.0, [ch[2], ch[4], ch[5], ch[6]], ch[6], ch[4])
    c.ellipse(15.5, 8, 8.5, 3.2, ch[5])
    c.ellipse(15.5, 7, 6.5, 2.5, ch[6])
    c.ellipse(15.5, 6.5, 4.0, 1.5, og[5])
    # Top pressure vent finial (y=2..5)
    c.rect(14, 3, 17, 6, ch[5])
    c.hline(13, 18, 3, og[5])
    c.hline(14, 17, 2, ch[6])
    for rx in (8, 12, 16, 20, 23):
        c.px(rx, 12, og[5])

    c.outline_silhouette(kr[0], 2, 1, 29, 62)
    c.shadow_ellipse(16, 60, 12.0, 3.0, kr[0])

    # Post-outline glowing emerald highlights, rising bubbles & glass specular bar
    c.vline(9, 15, 45, gl[6])
    c.vline(10, 16, 44, gr[5])
    c.vline(8, 16, 22, wh[6])
    # Rising bright bubbles
    for bx, by in ((12, 42), (18, 38), (13, 33), (20, 29), (12, 23), (18, 21)):
        c.px(bx, by, gr[5])
    for bx, by in ((13, 41), (12, 22), (19, 28)):
        c.px(bx, by, wh[6])
    # Gauge needle
    c.line(15, 55, 16, 54, rd[3])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-alc-dst (3x3 = 48x48, Class A)
# Ornate Victorian brass-and-glass distillation tower simmering glowing crimson elixir.
# ---------------------------------------------------------------------------
def make_alc_dst() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]

    # Heavy 3/4 dark-stone & cast-iron base plinth (x=4..43, y=33..44)
    # 6px parallel rectangular top deck (y=33..38) + front elevation (y=39..44)
    c.rect(4, 33, 43, 38, st[3])
    c.hline(4, 43, 33, st[4])
    c.vline(4, 33, 38, st[4])
    c.hline(4, 43, 38, st[5])  # front 1px bevel
    c.rect(4, 39, 43, 44, st[1])
    c.hline(4, 43, 39, kr[1])
    # Masonry seams & iron corner feet
    c.vline(24, 39, 44, st[0])
    c.rect(4, 42, 8, 45, kr[2])
    c.rect(39, 42, 43, 45, kr[2])
    # Glowing firebox grate under left boiler (x=10..20, y=39..43)
    c.rect(10, 40, 20, 43, kr[0])
    for gx in (12, 15, 18):
        c.vline(gx, 40, 43, kr[2])

    # --- Left Column: Copper Boiler + Glass Crimson Alembic Dome (x=7..23, y=8..36) ---
    c.cylinder(15, 24, 35, 7.0, 2.5, [ch[2], ch[4], ch[5], ch[6]], ch[5], ch[3])
    # Riveted brass belly band
    c.hline(8, 22, 29, ch[3])
    for rx in (9, 13, 17, 21):
        c.px(rx, 29, og[5])
    # Upper glass boiling globe (cx=15, cy=16, rx=6.5, ry=6.5)
    c.ellipse(15, 16, 6.5, 6.2, gl[3])
    # Lower half of globe filled with simmering crimson elixir
    for y in range(16, 23):
        for x in range(9, 22):
            dx = (x - 15) / 6.2
            dy = (y - 16) / 5.8
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, rd[3] if x < 16 else mp[2])
    c.ellipse(15, 16, 5.6, 1.8, rd[4])  # crimson meniscus
    # Brass collar joining globe to copper swan-neck
    c.cylinder(15, 9, 11, 3.2, 1.2, [ch[3], ch[5], ch[6]], ch[6], ch[4])

    # --- Arched Copper Swan-Neck Overhead Pipe (y=4..11, x=14..34) ---
    for i in range(40):
        t = i / 39.0
        ang = math.pi * (1.0 - t)
        px = int(round(24.5 + 9.5 * math.cos(ang)))
        py = int(round(10.0 - 5.5 * math.sin(ang)))
        c.rect(px - 1, py - 1, px + 1, py + 1, ch[5])
        c.px(px, py - 1, og[5])
        c.px(px, py + 1, ch[2])

    # --- Right Column: Glass Cooling Condenser Tower + Helical Copper Coil (x=27..40, y=10..36) ---
    # Iron support cradle
    c.vline(27, 13, 35, kr[2])
    c.vline(40, 13, 35, kr[1])
    # Glass condenser cylinder
    c.cylinder(33.5, 12, 29, 5.5, 2.0, [gl[1], gl[2], gl[3], gl[4]], gl[4], ch[5])
    c.cylinder(33.5, 10, 12, 5.8, 2.0, [ch[2], ch[4], ch[6]], ch[6], ch[3])  # brass top cap
    c.hline(28, 39, 29, ch[5])  # brass bottom collar
    # Spout dripping into lower crimson receiver globe (y=30..36)
    c.vline(33, 30, 32, ch[5])
    c.ellipse(33.5, 34, 4.2, 3.0, gl[3])
    c.ellipse(33.5, 35, 3.4, 2.0, rd[3])

    c.outline_silhouette(kr[0], 3, 2, 44, 46)
    c.shadow_under(5, 44, 45, 46, kr[0])

    # Post-outline glowing details: firebox embers, helical copper coil, crimson glow, speculars
    for fx, fcol in ((11, rd[3]), (13, og[4]), (14, og[5]), (16, og[4]), (17, rd[4]), (19, og[3])):
        c.px(fx, 41, fcol)
        c.px(fx, 42, rd[2] if fcol != og[5] else og[4])
    # Simmering crimson bubbles & specular in left globe
    c.px(13, 18, rd[5])
    c.px(16, 19, rd[5])
    c.px(14, 17, wh[6])
    c.vline(11, 13, 18, gl[6])
    c.px(11, 13, wh[6])
    # Helical copper coil inside right glass cylinder (y=14..27)
    for cy in (15, 18, 21, 24, 27):
        c.line(30, cy, 37, cy + 1, ch[6])
        c.hline(31, 35, cy, og[4])
        c.px(33, cy + 1, rd[4])  # crimson droplet inside coil
    c.vline(29, 14, 27, gl[6])
    # Receiver flask ruby glow
    c.hline(32, 35, 35, rd[4])
    c.px(33, 34, rd[5])
    c.px(31, 33, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-alc-scl (2x2 = 32x32, Class B)
# Tall glass-cased brass apothecary analytical balance resting on dark wood counter.
# ---------------------------------------------------------------------------
def make_alc_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    cr = R["cream"]
    rd = R["red"]
    wh = R["white"]
    kr = R["kuro"]

    # Dark mahogany counter base with 5px 3/4 top surface (y=20..24) + drawer front (y=25..28)
    c.rect(3, 20, 28, 24, wd[3])
    c.hline(3, 28, 20, wd[4])
    c.hline(3, 28, 24, fw[3])  # 1px front bevel
    c.rect(3, 25, 28, 28, dw[2])
    c.hline(3, 28, 25, dw[1])
    # Front drawer inset & brass knob
    c.rect(7, 26, 24, 27, wd[2])
    c.rect(15, 26, 16, 27, og[4])
    # Brass leveling feet
    c.rect(4, 29, 6, 29, ch[5])
    c.rect(25, 29, 27, 29, ch[5])

    # Glass vitrine interior backdrop (subtle dark blue-tinted glass)
    c.rect(5, 7, 26, 22, gl[0])
    c.rect(6, 19, 25, 22, wd[2])  # interior wooden floor of vitrine

    # Precision Brass Analytical Balance inside case
    # Base plinth & vertical central column
    c.hline(13, 18, 21, ch[5])
    c.vline(15, 9, 20, ch[6])
    c.vline(16, 9, 20, ch[4])
    c.px(15, 14, cr[5])  # ivory pointer scale plate
    # Horizontal balance beam (x=8..23, y=9)
    c.hline(8, 23, 9, og[5])
    c.hline(10, 21, 10, ch[4])
    c.px(15, 8, og[5])
    c.px(16, 8, ch[5])
    # Suspension threads & twin brass pans
    # Left pan (slightly lower y=18 with miniature ivory skull)
    c.line(9, 10, 8, 17, ch[4])
    c.line(11, 10, 12, 17, ch[4])
    c.hline(8, 12, 18, og[5])
    c.hline(9, 11, 19, ch[4])
    # Tiny skull on left pan
    c.rect(9, 15, 11, 17, cr[5])
    c.px(9, 16, dw[0])
    c.px(11, 16, dw[0])

    # Right pan (slightly higher y=17 with glowing crimson ruby)
    c.line(20, 10, 19, 16, ch[4])
    c.line(22, 10, 23, 16, ch[4])
    c.hline(19, 23, 17, og[5])
    c.hline(20, 22, 18, ch[4])
    # Ruby gem on right pan
    c.rect(20, 14, 22, 16, rd[3])

    # Vitrine mahogany & brass frame + 5px 3/4 top hood (y=3..7)
    c.rect(4, 3, 27, 7, wd[3])
    c.rect(6, 4, 25, 6, gl[3])  # glass skylight top plane
    c.hline(6, 24, 4, gl[5])
    c.hline(4, 27, 7, fw[3])  # front hood lip
    # Slim vertical vitrine corner pillars
    c.vline(4, 7, 22, wd[3])
    c.vline(5, 8, 22, gl[4])
    c.vline(27, 7, 22, wd[1])
    c.vline(26, 8, 22, gl[2])
    c.hline(4, 27, 22, wd[2])

    c.outline_silhouette(dw[0], 2, 2, 29, 30)
    c.shadow_under(4, 28, 30, 30, kr[0])

    # Post-outline glowing ruby facet & diagonal glass case reflection
    c.px(21, 15, rd[4])
    c.px(20, 14, rd[5])
    c.px(21, 14, wh[6])
    c.line(6, 12, 10, 8, gl[5])
    c.px(7, 11, wh[6])
    c.line(22, 20, 25, 17, gl[4])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-alc-frn (3x3 = 48x48, Class A)
# Domed gothic alchemical furnace glowing vivid crimson-orange with copper exhaust pipes.
# ---------------------------------------------------------------------------
def make_alc_frn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    br = R["brick"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]

    # Stepped octagonal flagstone hearth plinth (y=36..45) with visible 3/4 top ledge
    c.chamfer_rect(4, 36, 43, 41, 3, st[3])
    c.hline(7, 40, 36, st[4])
    c.chamfer_rect(4, 41, 43, 45, 3, st[1])
    c.hline(7, 40, 41, st[4])

    # Side copper exhaust pipes curving from upper dome into base iron flanges (x=5..10, x=37..42)
    # Left copper pipe
    c.rect(5, 16, 9, 36, ch[4])
    c.vline(6, 16, 36, ch[6])
    c.vline(9, 16, 36, ch[2])
    c.rect(5, 15, 12, 18, ch[5])
    c.hline(5, 12, 15, og[4])
    c.hline(4, 9, 25, kr[3])  # iron pipe clamp
    c.hline(4, 10, 36, kr[3])
    # Right copper pipe
    c.rect(38, 16, 42, 36, ch[3])
    c.vline(39, 16, 36, ch[5])
    c.vline(42, 16, 36, ch[1])
    c.rect(35, 15, 42, 18, ch[4])
    c.hline(35, 42, 15, ch[6])
    c.hline(38, 43, 25, kr[2])
    c.hline(37, 43, 36, kr[2])

    # Main cylindrical Gothic brick Athanor tower body (x=10..37, y=15..39)
    c.cylinder(23.5, 16, 38, 13.5, 3.8, [br[0], br[1], br[2], br[3]], br[2], kr[3])
    # Brick course mortar lines
    for by in range(19, 38, 4):
        c.hline(11, 36, by, br[0])
        offset = 2 if (by // 4) % 2 == 0 else 0
        for bx in range(13 + offset, 35, 5):
            c.vline(bx, by - 3, by, br[0])

    # Heavy riveted wrought-iron reinforcing bands around furnace
    for iy in (18, 33):
        c.hline(10, 37, iy, kr[3])
        c.hline(10, 37, iy + 1, kr[1])
        for rx in (12, 17, 23, 30, 35):
            c.px(rx, iy, kr[6])

    # Domed iron-ribbed Gothic furnace crown (y=7..17)
    for dy in range(0, 10):
        y = 16 - dy
        hw = int(round(13.2 * math.sqrt(max(0.0, 1.0 - (dy / 10.2) ** 2))))
        c.hline(24 - hw, 23 + hw, y, kr[2])
        if hw > 3:
            c.hline(24 - hw + 2, 23, y, kr[4])
            c.hline(24 - hw + 3, 20, y, kr[5])
    # Elliptical top collar + copper chimney flue (y=2..8)
    c.ellipse(23.5, 8, 5.5, 2.0, kr[4])
    c.cylinder(23.5, 3, 8, 3.8, 1.5, [ch[2], ch[4], ch[6]], kr[0], ch[6])
    c.ellipse(23.5, 3, 2.5, 0.9, rd[2])  # hot chimney throat

    # Arched wrought-iron firebox door on front (x=16..31, y=21..37)
    c.rect(16, 24, 31, 37, kr[2])
    c.ellipse(23.5, 24, 7.5, 3.8, kr[3])
    # Inner blazing chamber
    c.rect(18, 25, 29, 36, rd[1])
    c.ellipse(23.5, 25, 5.5, 2.5, rd[2])

    c.outline_silhouette(kr[0], 3, 1, 44, 46)
    c.shadow_under(6, 44, 45, 46, kr[0])

    # Post-outline roaring crimson-orange alchemical fire + iron grate bars + warm hearth glow
    c.ellipse(23.5, 31, 5.0, 4.5, rd[3])
    c.ellipse(23.5, 32, 4.0, 3.5, og[3])
    c.ellipse(23.5, 33, 3.0, 2.4, og[4])
    c.ellipse(23.5, 34, 2.0, 1.5, og[5])
    # Flame tongues licking upward
    c.vline(21, 26, 32, og[4])
    c.vline(24, 25, 33, og[5])
    c.vline(26, 27, 32, og[4])
    c.px(23, 33, wh[6])
    c.px(24, 32, wh[6])
    # Iron vertical & horizontal grate bars over the fire
    for gx in (20, 23, 27):
        c.vline(gx, 24, 36, kr[1])
    c.hline(18, 29, 29, kr[2])
    c.hline(18, 29, 33, kr[1])
    # Warm firelight spilled onto front stone step
    c.hline(19, 28, 38, og[2])
    c.hline(21, 26, 38, og[3])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-alc-mic (2x2 = 32x32, Class B)
# Polished brass Victorian microscope beside glass specimen slides and glowing dropper bottle.
# ---------------------------------------------------------------------------
def make_alc_mic() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    gr = R["green"]
    rd = R["red"]
    wh = R["white"]

    # Dark-walnut laboratory base tray (x=3..28, y=18..28) -> 7px 3/4 top surface (y=18..24)
    c.rect(3, 18, 28, 24, wd[3])
    c.hline(3, 28, 18, wd[4])
    c.vline(3, 18, 24, wd[4])
    c.hline(3, 28, 24, fw[3])  # 1px front lip
    c.rect(3, 25, 28, 28, dw[2])
    c.hline(3, 28, 25, dw[1])

    # --- Victorian Brass Microscope (x=5..17, y=3..23) ---
    # Heavy black-iron horseshoe base resting on tray
    c.ellipse(11, 22, 4.8, 2.0, kr[2])
    c.ellipse(11, 21.5, 4.2, 1.5, kr[4])
    c.rect(10, 21, 13, 22, wd[3])  # hollow center of horseshoe
    # Concave sub-stage illuminating mirror
    c.ellipse(11, 19, 1.8, 1.2, gl[5])

    # Curved brass C-arm pillar on left-back (x=6..9, y=10..21)
    c.rect(6, 12, 8, 21, ch[5])
    c.vline(6, 12, 20, og[4])
    c.rect(7, 10, 11, 12, ch[6])
    # Brass focus knob wheel
    c.rect(5, 11, 6, 13, og[5])

    # Black iron specimen stage (x=7..16, y=16..17)
    c.rect(7, 16, 16, 17, kr[2])
    c.hline(7, 16, 16, kr[4])
    # Glass slide clipped onto stage
    c.hline(9, 15, 15, gl[5])

    # Polished vertical/slightly-tilted brass optical barrel (x=10..14, y=4..14)
    c.rect(11, 3, 13, 5, kr[2])  # dark eyepiece rim
    c.hline(11, 13, 3, kr[5])
    c.rect(10, 5, 14, 12, ch[5])
    c.vline(11, 5, 12, og[5])  # bright brass highlight
    c.vline(14, 5, 12, ch[3])
    # Dual brass objective nosepiece lenses
    c.hline(10, 14, 12, og[4])
    c.vline(11, 13, 14, ch[6])
    c.vline(13, 13, 14, ch[4])

    # --- Right Side:Glowing Emerald Dropper Bottle + Extra Specimen Slides (x=18..27) ---
    # Extra glass slides lying on walnut tray
    c.rect(18, 21, 24, 22, gl[5])
    c.rect(19, 23, 25, 24, gl[4])
    # Emerald dropper bottle (x=21..26, y=11..20)
    c.cylinder(23.5, 15, 19, 2.5, 1.0, [gr[1], gr[2], gr[3], gr[4]], gl[4], gl[5])
    c.rect(23, 13, 24, 14, ch[5])  # brass collar
    c.rect(23, 11, 24, 12, rd[2])  # rubber dropper bulb

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(4, 29, 29, 30, kr[0])

    # Post-outline glowing specimens, brass gleam, mirror glint
    c.px(12, 15, gr[5])  # glowing green specimen under lens
    c.px(21, 21, rd[4])  # blood smear on spare slide
    c.px(22, 23, rd[4])
    c.px(23, 17, gr[5])
    c.px(22, 16, wh[6])
    c.px(11, 19, wh[6])  # mirror reflection
    c.px(11, 7, wh[6])   # brass tube specular
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-alc-jar (3x2 = 48x32, Class B)
# Row of four brass-lidded Victorian glass specimen jars preserving mysterious curiosities.
# ---------------------------------------------------------------------------
def make_alc_jar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    gr = R["green"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]

    # Sturdy 3/4 dark-oak specimen plinth (x=2..45, y=19..28) -> 6px top plane (y=19..24)
    c.rect(2, 19, 45, 24, wd[3])
    c.hline(2, 45, 19, wd[4])
    c.hline(2, 45, 24, fw[3])
    c.rect(2, 25, 45, 28, dw[2])
    c.hline(2, 45, 25, dw[1])
    # Brass catalog plaques under each jar
    for px0 in (6, 16, 27, 37):
        c.rect(px0, 26, px0 + 3, 27, ch[5])

    # Four cylindrical Victorian specimen jars: cx = 8, 18, 29, 39
    specs = [
        (8.0, [gr[1], gr[2], gr[3], gr[4]], gr[4], "serpent"),
        (18.0, [rd[0], rd[1], rd[2], rd[3]], rd[4], "heart"),
        (29.0, [gl[1], gl[2], gl[3], gl[4]], gl[5], "eye"),
        (39.0, [tl[0], tl[1], tl[2], tl[3]], tl[4], "skull"),
    ]
    for cx, body_cols, meniscus_col, kind in specs:
        # Jar body (y=7..21)
        c.cylinder(cx, 7, 21, 4.0, 1.5, body_cols, meniscus_col, gl[4])
        # Brass lid cap with elliptical top (y=5..7)
        c.cylinder(cx, 5, 7, 3.8, 1.3, [ch[2], ch[4], ch[6]], og[4], ch[5])
        c.rect(int(cx) - 1, 4, int(cx), 5, og[5])  # lid knob

        icx = int(cx)
        if kind == "serpent":
            # Pale coiled alchemical serpent
            c.hline(icx - 2, icx + 1, 17, cr[4])
            c.hline(icx - 1, icx + 2, 14, cr[5])
            c.hline(icx - 2, icx + 1, 11, cr[5])
            c.px(icx + 1, 11, rd[4])
        elif kind == "heart":
            # Preserved anatomical heart
            c.ellipse(cx, 14, 2.2, 2.8, pk[3])
            c.px(icx - 1, 13, pk[5])
            c.vline(icx, 10, 12, pk[4])
        elif kind == "eye":
            # Floating occult oculus specimen
            c.ellipse(cx, 14, 2.4, 2.4, wh[5])
            c.rect(icx, 13, icx + 1, 15, rd[3])
            c.line(icx - 1, 16, icx - 2, 19, pk[3])  # optic nerve tendril
        elif kind == "skull":
            # Horned homunculus skull
            c.rect(icx - 2, 12, icx + 2, 15, cr[5])
            c.hline(icx - 1, icx + 1, 16, cr[3])
            c.px(icx - 3, 11, cr[4])
            c.px(icx + 3, 11, cr[4])
            c.px(icx - 1, 14, dw[0])
            c.px(icx + 1, 14, dw[0])

    c.outline_silhouette(dw[0], 1, 2, 46, 29)
    c.shadow_under(3, 46, 29, 30, kr[0])

    # Post-outline glass vertical speculars & glowing bubbles
    for cx, glow in ((8, gr[5]), (18, rd[5]), (29, gl[6]), (39, tl[5])):
        lx = int(cx) - 3
        c.vline(lx, 8, 20, gl[6])
        c.px(lx, 9, wh[6])
        c.px(int(cx) + 2, 10, glow)
    c.px(29, 13, wh[6])  # oculus gleam
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-alc-mrt (2x2 = 32x32, Class B)
# Heavy dark stone mortar and pestle surrounded by dried nightshade and crimson powder.
# ---------------------------------------------------------------------------
def make_alc_mrt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    st = R["stone"]
    rd = R["red"]
    mp = R["maple"]
    fl = R["foliage"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Thick dark-oak herb preparation board (x=3..28, y=16..28) -> 7px 3/4 top (y=16..22)
    c.chamfer_rect(3, 16, 28, 23, 2, wd[3])
    c.hline(5, 26, 16, wd[4])
    c.hline(5, 26, 23, fw[3])
    c.chamfer_rect(3, 24, 28, 27, 2, dw[2])
    c.hline(4, 27, 24, dw[1])

    # Heavy carved obsidian/basalt mortar (cx=12.5, y=9..23)
    # Rounded thick stone base & body
    c.ellipse(12.5, 21, 6.2, 2.5, kr[1])
    for dy, rx in ((20, 6.8), (19, 7.3), (18, 7.6), (17, 7.8), (16, 8.0), (15, 8.1), (14, 8.2), (13, 8.2), (12, 8.2)):
        x0 = int(round(12.5 - rx))
        x1 = int(round(12.5 + rx))
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            col = kr[4] if 0.12 <= t < 0.42 else (kr[3] if t < 0.68 else (kr[2] if t < 0.85 else kr[1]))
            c.px(x, dy, col)
    # Carved stone lug handles on left & right of mortar
    c.rect(3, 13, 5, 16, kr[4])
    c.rect(20, 13, 22, 16, kr[2])

    # Wide 3/4 elliptical stone rim (cy=11, rx=8.2, ry=3.5)
    c.ellipse(12.5, 11, 8.2, 3.5, kr[4])
    c.ellipse(12.5, 11, 7.4, 3.0, st[3])
    # Hollow bowl interior filled with crushed crimson cinnabar powder
    c.ellipse(12.5, 11.3, 5.8, 2.2, kr[1])
    c.ellipse(12.5, 11.7, 5.0, 1.8, rd[2])

    # Heavy basalt pestle resting diagonally out of the bowl toward top-right (x=13..21, y=4..11)
    c.line(13, 11, 20, 4, kr[3])
    c.line(14, 11, 21, 4, kr[4])
    c.line(15, 11, 21, 5, kr[2])
    c.ellipse(20.5, 4.5, 1.8, 1.8, st[4])  # rounded pestle knob

    # Dried nightshade sprig & berries + spilled crimson powder pile on right of board
    c.line(21, 18, 26, 21, fl[2])
    c.line(22, 19, 26, 17, fl[3])
    c.ellipse(24, 18, 1.5, 1.0, fl[4])
    # Nightshade dark-berry cluster
    for bx, by in ((25, 19), (26, 20), (23, 20)):
        c.px(bx, by, mp[4])
    # Spilled crimson powder + tiny brass scoop
    c.ellipse(21, 22, 2.5, 1.2, rd[3])
    c.line(17, 23, 19, 22, og[4])

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(5, 28, 28, 29, kr[0])

    # Post-outline vivid crimson powder highlights & pestle glint
    c.hline(10, 15, 12, rd[4])
    c.px(12, 11, rd[5])
    c.px(14, 12, rd[5])
    c.px(21, 22, rd[5])
    c.px(20, 4, wh[5])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-alc-tes (2x4 = 32x64, Class A)
# Victorian copper-coil electrostatic generator crackling with bright cyan electric arcs.
# ---------------------------------------------------------------------------
def make_alc_tes() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    bl = R["blue"]
    rd = R["red"]
    wh = R["white"]

    # Heavy mahogany & cast-iron insulated generator plinth (x=4..27, y=46..60)
    # 6px 3/4 rectangular top deck (y=46..51) + front machine housing (y=52..60)
    c.rect(4, 46, 27, 51, wd[3])
    c.hline(4, 27, 46, wd[4])
    c.hline(4, 27, 51, fw[3])
    c.rect(4, 52, 27, 60, dw[2])
    c.hline(4, 27, 52, dw[1])
    # Iron corner bumpers & front high-voltage brass knife switch
    c.rect(4, 52, 6, 60, kr[2])
    c.rect(25, 52, 27, 60, kr[1])
    c.rect(11, 54, 20, 58, kr[1])
    c.vline(13, 53, 56, og[5])
    c.vline(17, 53, 56, og[5])
    c.hline(13, 18, 53, rd[3])  # insulated red throw handle

    # Twin Leyden capacitor jars flanking main coil on deck (x=5..9, x=22..26, y=38..48)
    for lx in (7.0, 24.0):
        c.cylinder(lx, 42, 48, 2.2, 0.9, [ch[3], ch[5], og[4]], ch[5])  # brass foil lower wrap
        c.cylinder(lx, 39, 43, 2.2, 0.9, [gl[2], gl[4], gl[5]], gl[5])  # glass upper jar
        c.vline(int(lx), 36, 39, og[5])  # brass electrode rod
        c.px(int(lx), 36, ib[6])

    # Primary wide copper base coil (cx=15.5, y=40..48)
    c.cylinder(15.5, 41, 48, 6.2, 2.0, [ch[2], ch[4], ch[6], og[4]], kr[2], ch[5])
    for py in (43, 45, 47):
        c.hline(10, 21, py, ch[2])

    # Tall secondary copper-wound solenoid tower (cx=15.5, y=15..42)
    c.cylinder(15.5, 15, 42, 4.5, 1.5, [ch[2], ch[4], ch[6], og[4]], ch[5], ch[4])
    # Crisp horizontal copper wire winding ridges
    for wy in range(17, 42, 2):
        c.hline(11, 20, wy, ch[2])
        c.hline(12, 16, wy - 1, og[4])
        c.px(13, wy - 1, og[5])
    # Ceramic/porcelain insulator rings top & bottom of solenoid
    c.hline(11, 20, 15, ib[6])
    c.hline(11, 20, 41, ib[5])

    # Top 3/4 elliptical metallic corona toroid + polished silver discharge sphere (y=4..15)
    c.ellipse(15.5, 13, 8.5, 3.0, ib[3])
    c.ellipse(15.5, 12.2, 8.2, 2.6, ib[5])
    c.hline(9, 18, 11, ib[7])
    c.ellipse(15.5, 12.5, 4.5, 1.3, kr[2])  # inner hole of toroid
    # Polished discharge sphere rising from toroid center
    c.ellipse(15.5, 7.5, 4.5, 4.5, st[3])
    c.ellipse(14.8, 6.8, 3.3, 3.3, st[5])
    c.ellipse(14.0, 6.0, 1.8, 1.8, ib[7])

    c.outline_silhouette(kr[0], 2, 2, 29, 61)
    c.shadow_under(5, 28, 61, 62, kr[0])

    # Post-outline crackling bright cyan & white electric lightning arcs!
    c.px(13, 5, wh[6])
    c.px(14, 5, wh[6])
    # Left electric arc snapping from top sphere/toroid down to left Leyden rod
    arc_left = [(11, 7), (8, 9), (6, 13), (8, 17), (5, 21), (7, 26), (5, 31), (7, 36)]
    for (ax0, ay0), (ax1, ay1) in zip(arc_left, arc_left[1:]):
        c.line(ax0, ay0, ax1, ay1, bl[4])
    for ax, ay in ((9, 8), (6, 13), (8, 17), (5, 21), (7, 26), (6, 33)):
        c.px(ax, ay, gl[6])
    c.px(8, 9, wh[6])
    c.px(5, 21, wh[6])
    c.px(7, 36, wh[6])

    # Right electric arc snapping outward & down to right Leyden rod
    arc_right = [(20, 7), (24, 10), (26, 15), (23, 20), (26, 25), (24, 30), (25, 35), (24, 36)]
    for (ax0, ay0), (ax1, ay1) in zip(arc_right, arc_right[1:]):
        c.line(ax0, ay0, ax1, ay1, bl[4])
    for ax, ay in ((23, 9), (26, 15), (23, 20), (26, 25), (24, 30), (25, 35)):
        c.px(ax, ay, gl[6])
    c.px(24, 10, wh[6])
    c.px(26, 25, wh[6])
    c.px(24, 36, wh[6])

    # Upper crown spark
    c.line(15, 3, 17, 1, gl[6])
    c.px(16, 2, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-alc-tbl", 4, 2, "Class B", make_alc_tbl),
    ("gm-w03-alc-shf", 3, 3, "Class A", make_alc_shf),
    ("gm-w03-alc-vat", 2, 4, "Class A", make_alc_vat),
    ("gm-w03-alc-dst", 3, 3, "Class A", make_alc_dst),
    ("gm-w03-alc-scl", 2, 2, "Class B", make_alc_scl),
    ("gm-w03-alc-frn", 3, 3, "Class A", make_alc_frn),
    ("gm-w03-alc-mic", 2, 2, "Class B", make_alc_mic),
    ("gm-w03-alc-jar", 3, 2, "Class B", make_alc_jar),
    ("gm-w03-alc-mrt", 2, 2, "Class B", make_alc_mrt),
    ("gm-w03-alc-tes", 2, 4, "Class A", make_alc_tes),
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
    cell_w, cell_h = 336, 416
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b01 Alchemy & Apothecary Lab (4x QA | gothic-manor.json)",
        fill=(228, 234, 246, 255),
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

        stage_top = y0 + 10
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 45, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 56, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 40, 56, 255), outline=(108, 122, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 196, 255))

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

    verify_against_catalog("gm03_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
