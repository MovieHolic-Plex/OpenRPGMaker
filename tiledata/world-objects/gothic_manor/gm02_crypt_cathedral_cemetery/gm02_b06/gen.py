#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b06.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b06
Title: 해골 납골당·뼈 기둥·두개골 제단·지하 쇠사슬·감옥 소품 (10)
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

BATCH_NAME = "gm02_b06"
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


def draw_mini_skull(c: Canvas, sx: int, sy: int, aged: bool = False) -> None:
    """5x5 bleached catacomb skull with cranium highlight, dark eye sockets, and jaw teeth."""
    cr = R["cream"]
    kn = R["kinari"]
    ch = R["cha"]
    ku = R["kuro"]
    hi = cr[5] if not aged else kn[4]
    mid = cr[3] if not aged else ch[6]
    shd = cr[1] if not aged else kn[1]
    # Cranium 5x3
    c.hline(sx + 1, sx + 3, sy, hi)
    c.hline(sx, sx + 4, sy + 1, mid)
    c.px(sx + 1, sy + 1, hi)
    c.hline(sx, sx + 4, sy + 2, mid)
    # Eye sockets
    c.px(sx + 1, sy + 2, ku[0])
    c.px(sx + 3, sy + 2, ku[0])
    # Cheekbones + nasal cavity
    c.hline(sx, sx + 4, sy + 3, shd)
    c.px(sx + 2, sy + 3, ku[1])
    c.px(sx + 1, sy + 3, mid)
    # Jaw teeth
    c.hline(sx + 1, sx + 3, sy + 4, mid)
    c.px(sx + 2, sy + 4, shd)


def draw_candle_flame(c: Canvas, fx: int, fy: int, tall: bool = True) -> None:
    """Crisp warm candle flame painted AFTER outline_silhouette."""
    og = R["orange"]
    wh = R["white"]
    c.px(fx, fy, wh[6])
    c.px(fx, fy - 1, og[5])
    c.px(fx, fy - 2, og[4])
    if tall:
        c.px(fx, fy - 3, og[3])
        c.px(fx - 1, fy - 1, og[3])
        c.px(fx + 1, fy - 1, og[4])


# ---------------------------------------------------------------------------
# 1. gm-w02-oss-wal (4x3 = 64x48, Class A)
# Macabre gothic ossuary wall neatly stacked with bleached human skulls and femurs.
# ---------------------------------------------------------------------------
def make_oss_wal() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    kn = R["kinari"]
    ch = R["cha"]
    ms = R["moss"]

    # Main masonry block silhouette (x=2..61, y=4..43)
    # 3/4 Top stone coping slab (y=4..11, 8px deep parallel horizontal top surface)
    c.rect(2, 4, 61, 11, st[3])
    c.hline(3, 60, 4, st[5])
    c.hline(3, 60, 5, st[4])
    c.hline(2, 61, 11, st[5])  # bright front top arris
    c.hline(2, 61, 12, st[1])  # cornice overhang shadow
    # Masonry block joints on top slab
    for jx in (14, 28, 44, 54):
        c.vline(jx, 4, 11, st[1])
        c.vline(jx + 1, 5, 10, st[4])
    # Damp moss patches on top coping
    c.hline(16, 20, 9, ms[2])
    c.hline(17, 19, 10, ms[3])
    c.hline(46, 50, 5, ms[2])

    # Front elevation stone pilasters & plinth (y=13..43)
    c.rect(2, 13, 61, 43, fg[1])
    # Left, center, right gothic stone piers
    for px0, px1 in ((2, 9), (29, 34), (54, 61)):
        c.rect(px0, 13, px1, 38, st[2])
        c.vline(px0 + 1, 13, 38, st[4])
        c.vline(px1 - 1, 13, 38, st[1])
        for my in (20, 28, 35):
            c.hline(px0, px1, my, st[1])
            c.hline(px0 + 1, px1 - 1, my + 1, st[3])

    # Stepped stone plinth base (y=38..43, 2px top ledge + 4px front base)
    c.rect(2, 38, 61, 39, st[4])
    c.rect(2, 40, 61, 43, st[2])
    c.hline(2, 61, 43, st[0])
    for jx in (12, 24, 38, 50):
        c.vline(jx, 40, 42, st[1])

    # Two arched ossuary recesses: left (x=10..28, y=14..37) & right (x=35..53, y=14..37)
    for rx0, rx1 in ((10, 28), (35, 53)):
        c.rect(rx0, 15, rx1, 37, ink[0])
        # Pointed/segmental gothic stone arch header (y=13..16)
        c.hline(rx0 + 2, rx1 - 2, 13, st[1])
        c.hline(rx0, rx1, 14, st[0])
        c.px(rx0, 15, st[1])
        c.px(rx1, 15, st[1])

        # Alternating femur-end courses and skull rows inside recess
        # Row 1 (y=16..18): stacked femur ends
        for fx in range(rx0 + 1, rx1, 3):
            c.px(fx, 16, kn[3])
            c.px(fx + 1, 16, cr[4])
            c.px(fx, 17, ch[6])
            c.px(fx + 1, 17, kn[2])
        c.hline(rx0 + 1, rx1 - 1, 18, ku[1])

        # Row 2 (y=19..23): 3 bleached skulls
        draw_mini_skull(c, rx0 + 1, 19, aged=False)
        draw_mini_skull(c, rx0 + 7, 19, aged=True)
        draw_mini_skull(c, rx0 + 13, 19, aged=False)

        # Row 3 (y=24..26): stacked femur shaft/knob course
        c.hline(rx0 + 1, rx1 - 1, 24, ku[0])
        for fx in range(rx0 + 1, rx1, 2):
            col_top = cr[4] if (fx % 4 == 0) else kn[3]
            col_bot = kn[2] if (fx % 4 == 0) else ch[5]
            c.px(fx, 25, col_top)
            c.px(fx, 26, col_bot)

        # Row 4 (y=27..31): 3 bleached skulls
        draw_mini_skull(c, rx0 + 1, 27, aged=True)
        draw_mini_skull(c, rx0 + 7, 27, aged=False)
        draw_mini_skull(c, rx0 + 13, 27, aged=True)

        # Row 5 (y=32..37): dense lower femur stack
        c.hline(rx0 + 1, rx1 - 1, 32, ku[0])
        for ry in (33, 35):
            for fx in range(rx0 + 1, rx1, 3):
                c.px(fx, ry, cr[4])
                c.px(fx + 1, ry, kn[3])
                c.px(fx, ry + 1, kn[1])
                c.px(fx + 1, ry + 1, ch[5])

    # Lone skull + melted wax candle stub resting atop the coping ledge
    draw_mini_skull(c, 7, 4, aged=False)
    c.rect(50, 5, 52, 9, cr[5])
    c.vline(52, 6, 9, cr[3])
    c.px(50, 10, cr[6])

    c.outline_silhouette(st[0])
    # Contact shadow bottom-right
    c.shadow_under(4, 62, 45, 46, ink[0])
    # Lit vigil flame on top coping candle (drawn after outline)
    draw_candle_flame(c, 51, 4, tall=True)
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-oss-pil (2x4 = 32x64, Class A)
# Stone catacomb column ringed with carved and real bleached skulls beneath gothic arch.
# ---------------------------------------------------------------------------
def make_oss_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    ms = R["moss"]

    # 3/4 Square abacus capital top plane (x=4..27, y=3..9, 7px deep)
    c.chamfer_rect(4, 3, 27, 9, 1, st[4])
    c.hline(5, 26, 3, st[6])
    c.hline(5, 26, 4, st[5])
    c.hline(4, 27, 9, st[5])
    # Gothic arch springer corbel moulding (y=10..15)
    c.rect(5, 10, 26, 12, st[2])
    c.vline(6, 10, 12, st[4])
    c.vline(25, 10, 12, st[1])
    c.rect(7, 13, 24, 15, st[3])
    # Pointed gothic rib relief on capital
    c.line(9, 15, 15, 10, st[5])
    c.line(22, 15, 16, 10, st[1])

    # Upper skull-frieze recess band (x=7..24, y=16..22)
    c.rect(7, 16, 24, 22, ink[0])
    draw_mini_skull(c, 8, 17, aged=False)
    draw_mini_skull(c, 14, 17, aged=True)
    c.vline(20, 17, 21, cr[3])
    c.vline(21, 17, 21, cr[4])
    c.px(21, 19, ku[0])
    c.hline(7, 24, 23, st[4])

    # Fluted gothic column shaft (x=8..23, y=24..47)
    c.rect(8, 24, 23, 47, st[2])
    c.rect(9, 24, 13, 47, st[4])
    c.vline(10, 24, 47, st[5])
    c.vline(15, 24, 47, st[1])
    c.vline(16, 24, 47, st[3])
    c.vline(20, 24, 47, st[1])
    c.vline(22, 24, 47, fg[0])

    # Lower skull & crossed-bone collar band (y=35..42)
    c.rect(7, 35, 24, 42, ku[1])
    c.hline(7, 24, 35, st[4])
    c.hline(7, 24, 42, st[3])
    draw_mini_skull(c, 8, 36, aged=True)
    draw_mini_skull(c, 14, 36, aged=False)
    c.line(20, 37, 23, 40, cr[4])
    c.line(23, 37, 20, 40, cr[3])

    # Moss & masonry joints on shaft
    c.hline(8, 23, 29, st[1])
    c.hline(9, 12, 45, ms[2])
    c.px(10, 46, ms[3])

    # Stepped 3/4 plinth base (y=48..59)
    # Upper bevel ring (3px top shelf)
    c.chamfer_rect(6, 48, 25, 51, 1, st[4])
    c.hline(7, 24, 48, st[5])
    c.rect(6, 52, 25, 54, st[2])
    # Lower wide plinth (3px top shelf + 4px front face)
    c.chamfer_rect(4, 54, 27, 56, 1, st[4])
    c.rect(4, 57, 27, 59, st[2])
    c.vline(5, 57, 59, st[3])
    c.vline(26, 57, 59, st[1])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 29, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-oss-alt (3x2 = 48x32, Class B)
# Dark basalt ossuary altar piled with skulls, melted ivory wax drips, and blood chalice.
# ---------------------------------------------------------------------------
def make_oss_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    kw = R["kawara"]
    ink = R["ink"]
    rd = R["red"]
    mp = R["maple"]
    ib = R["ibushi"]
    cr = R["cream"]

    # Stepped basalt plinth (x=3..44, y=24..28)
    c.chamfer_rect(3, 24, 44, 26, 1, kw[3])
    c.rect(3, 26, 44, 28, ku[2])
    c.hline(4, 43, 24, kw[4])

    # Altar body front elevation (x=5..42, y=15..25)
    c.rect(5, 15, 42, 25, ku[1])
    c.hline(5, 42, 15, ku[0])  # mensa overhang shadow
    # Left and right recessed gothic skull niches on altar front
    for nx0, nx1 in ((8, 17), (30, 39)):
        c.rect(nx0, 16, nx1, 24, ink[0])
        c.frame(nx0, 16, nx1, 24, ku[3])
        draw_mini_skull(c, nx0 + 2, 18, aged=True)

    # Crimson velvet altar frontal cloth draped down center (x=19..28, y=7..26)
    # 3/4 Mensa top slab first (x=4..43, y=7..14 -> 8px deep parallel top face!)
    c.chamfer_rect(4, 7, 43, 14, 1, kw[3])
    c.hline(5, 42, 7, kw[5])
    c.hline(5, 42, 8, kw[4])
    c.hline(4, 43, 14, kw[5])  # crisp front edge lip

    # Crimson runner across top plane and hanging down front
    c.rect(19, 7, 28, 14, rd[2])
    c.vline(19, 7, 14, ib[5])
    c.vline(28, 7, 14, ib[4])
    c.rect(19, 15, 28, 25, mp[2])
    c.vline(20, 15, 24, rd[3])
    c.vline(19, 15, 25, ib[5])
    c.vline(28, 15, 25, ib[3])
    c.hline(20, 27, 25, ib[5])
    # Silver cross embroidered on front cloth
    c.vline(23, 17, 23, ib[6])
    c.vline(24, 17, 23, ib[5])
    c.hline(21, 26, 19, ib[6])

    # Bleached skulls piled on left & right of top slab
    draw_mini_skull(c, 8, 6, aged=False)
    draw_mini_skull(c, 13, 8, aged=True)
    draw_mini_skull(c, 31, 8, aged=False)
    draw_mini_skull(c, 36, 6, aged=True)

    # Silver blood chalice at center top (x=21..26, y=5..12)
    c.hline(22, 25, 12, ib[5])  # chalice foot
    c.vline(23, 9, 11, ib[6])
    c.vline(24, 9, 11, ib[4])
    c.rect(21, 6, 26, 8, ib[5])
    c.vline(21, 6, 8, ib[7])
    c.vline(26, 6, 8, ib[3])
    # Dark crimson blood meniscus inside chalice rim
    c.hline(22, 25, 6, rd[3])
    c.px(23, 6, rd[4])
    # Drop of crimson spilling down chalice rim
    c.vline(25, 7, 9, rd[2])

    # Thick melted ivory wax puddles & drips cascading over front lip
    for wx, wy, wl in ((7, 12, 5), (15, 13, 4), (30, 13, 5), (40, 12, 4)):
        c.hline(wx - 1, wx + 1, wy, cr[5])
        c.vline(wx, wy, wy + wl, cr[5])
        c.vline(wx + 1, wy + 1, wy + wl - 1, cr[3])
    # Two ivory wax candle stubs on top corners
    c.rect(6, 7, 7, 11, cr[5])
    c.rect(40, 7, 41, 11, cr[5])

    c.outline_silhouette(ku[0])
    c.shadow_under(5, 45, 30, 30, ink[0])
    # Glowing flames painted AFTER outline
    draw_candle_flame(c, 6, 6, tall=True)
    draw_candle_flame(c, 40, 6, tall=True)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-oss-cag (2x4 = 32x64, Class A)
# Suspended rusted wrought-iron hanging prisoner cage dangling from thick chains.
# ---------------------------------------------------------------------------
def make_oss_cag() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    ib = R["ibushi"]
    cr = R["cream"]
    ink = R["ink"]

    # Top forged iron ceiling swivel & heavy chain (x=14..17, y=1..14)
    c.rect(12, 1, 19, 3, ku[3])
    c.hline(13, 18, 1, st[4])
    for cy in range(4, 13, 3):
        c.rect(14, cy, 17, cy + 2, ku[2])
        c.px(15, cy, st[4])
        c.px(16, cy + 1, ch[4])  # rust

    # Conical iron suspension harness straps meeting top hoop (y=12..18)
    c.line(15, 12, 7, 18, ku[3])
    c.line(16, 12, 24, 18, ku[2])
    c.line(15, 12, 12, 19, st[3])
    c.line(16, 12, 19, 19, ku[2])

    # Back half of top & middle & bottom hoops + back vertical bars (darker depth!)
    c.ellipse_ring(15.5, 19.0, 9.5, 3.0, ku[1])
    c.ellipse_ring(15.5, 33.0, 9.5, 2.8, ku[1])
    c.ellipse(15.5, 46.5, 9.5, 3.2, ku[1])
    c.ellipse(15.5, 46.5, 8.0, 2.2, ku[2])
    for bx in (9, 13, 18, 22):
        c.vline(bx, 17, 45, ku[1])

    # Bleached skeleton remains huddled on the iron cage floor (y=38..47)
    c.line(10, 45, 17, 43, cr[3])
    c.line(14, 46, 21, 44, cr[4])
    c.hline(12, 18, 42, cr[2])  # ribs
    c.hline(13, 17, 44, cr[4])
    draw_mini_skull(c, 11, 38, aged=False)

    # Front vertical riveted iron cage bars (x=6, 10, 15, 16, 21, 25)
    for fx, hi_col in ((6, st[3]), (10, st[4]), (15, st[4]), (21, st[3]), (25, ku[3])):
        c.vline(fx, 19, 47, hi_col)
        c.vline(fx + 1, 19, 47, ku[2])
        # Rust patches along bars
        c.px(fx, 26, ch[4])
        c.px(fx, 39, ch[3])

    # Front half of 3 horizontal iron hoops (y=19..22, y=33..35, y=46..49)
    for hy, ry in ((19.0, 3.0), (33.0, 2.8), (46.5, 3.2)):
        for i in range(0, 49):
            ang = math.pi * i / 48.0  # front arc 0..pi
            x = int(round(15.5 + 9.5 * math.cos(ang)))
            y = int(round(hy + ry * math.sin(ang)))
            c.px(x, y, st[4] if x < 18 else ku[3])
            c.px(x, y + 1, ku[2])
            if x in (10, 15, 21):
                c.px(x, y, ib[6])  # bright rivets

    # Heavy rusted padlock on front middle hoop (x=14..17, y=34..38)
    c.rect(14, 35, 17, 38, ch[4])
    c.px(14, 35, ch[6])
    c.px(15, 34, st[4])
    c.px(16, 34, st[3])

    # Bottom dangling iron finial spike & chain tail (y=50..54)
    c.rect(14, 50, 17, 51, ku[2])
    c.vline(15, 52, 54, st[3])
    c.vline(16, 52, 54, ku[1])

    c.outline_silhouette(ku[0])
    # Suspended floor shadow ellipse separated beneath cage
    c.shadow_ellipse(15.5, 59.5, 8.5, 2.2, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-oss-chn (2x2 = 32x32, Class B, hang=True)
# Heavy forged-iron wall shackles and dangling chains bolted into damp stone.
# ---------------------------------------------------------------------------
def make_oss_chn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    ib = R["ibushi"]

    # Heavy forged-iron wall mounting bar & twin circular anchor plates (y=3..10)
    # 2px 3/4 top edge thickness on the iron wall bracket!
    c.rect(5, 4, 26, 5, st[4])
    c.rect(5, 6, 26, 8, ku[2])
    c.hline(5, 26, 8, ku[1])
    for ax in (7, 24):
        c.ellipse(ax, 6.5, 3.2, 3.2, ku[2])
        c.ellipse(ax, 6.0, 2.6, 2.2, st[3])
        c.px(ax - 1, 5, ib[6])  # bolt head highlight
        c.px(ax + 1, 7, ch[3])  # rust streak

    # Central sagging chain festoon between left & right mounts
    festoon_pts = [(9, 9), (11, 11), (13, 13), (15, 14), (16, 14), (18, 13), (20, 11), (22, 9)]
    for idx, (fx, fy) in enumerate(festoon_pts):
        col = st[4] if idx % 2 == 0 else ku[3]
        c.px(fx, fy, col)
        c.px(fx, fy + 1, ku[1])

    # Left & right vertical dangling chains + hinged open wrist manacles
    for side_x, cuff_y in ((7, 21), (24, 22)):
        for ly in range(10, cuff_y, 3):
            c.rect(side_x - 1, ly, side_x + 1, ly + 1, ku[2])
            c.px(side_x - 1, ly, st[4])
            c.px(side_x + 1, ly + 1, ch[4])
            c.px(side_x, ly + 2, st[3])
        # Open semicircular forged-iron shackle cuff
        c.ellipse_ring(side_x, cuff_y + 3.0, 3.5, 3.5, ku[2])
        c.ellipse_ring(side_x, cuff_y + 2.5, 3.2, 3.0, st[4])
        # Clear center opening so shackle reads unmistakably as an open ring
        c.rect(side_x - 1, cuff_y + 2, side_x + 1, cuff_y + 4, None)
        # Hinge & lock lug on outer jaw
        c.rect(side_x - 4, cuff_y + 2, side_x - 3, cuff_y + 4, ch[4])
        c.px(side_x - 4, cuff_y + 2, ib[5])
        c.rect(side_x + 3, cuff_y + 2, side_x + 4, cuff_y + 4, ku[3])

    # hang=True -> NO floor drop shadow!
    c.outline_silhouette(ku[0])
    # Re-clear inner shackle holes after outline_silhouette if filled
    for side_x, cuff_y in ((7, 21), (24, 22)):
        c.px(side_x, cuff_y + 3, None)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-oss-bar (3x3 = 48x48, Class A)
# Heavy vertical riveted iron dungeon cell bars with locked food hatch.
# ---------------------------------------------------------------------------
def make_oss_bar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    stl = R["steel"]
    ku = R["kuro"]
    ch = R["cha"]
    ib = R["ibushi"]
    ink = R["ink"]

    # Top stone & iron lintel beam (x=2..45, y=4..11 -> 5px 3/4 top face y=4..8)
    c.rect(2, 4, 45, 8, st[4])
    c.hline(3, 44, 4, st[5])
    c.hline(2, 45, 8, st[5])
    for jx in (14, 28, 36):
        c.vline(jx, 4, 8, st[2])
    c.rect(2, 9, 45, 11, ku[2])
    c.hline(3, 44, 10, stl[3])

    # Bottom stone threshold curb (x=2..45, y=38..43 -> 3px 3/4 top shelf y=38..40)
    c.rect(2, 38, 45, 40, st[4])
    c.hline(3, 44, 38, st[5])
    c.rect(2, 41, 45, 43, st[2])
    c.hline(2, 45, 43, st[1])

    # Left & right heavy stone/iron end piers (x=2..6, x=41..45)
    for px0, px1 in ((2, 6), (41, 45)):
        c.rect(px0, 9, px1, 41, st[2])
        c.vline(px0 + 1, 9, 40, st[4])
        c.vline(px1 - 1, 9, 40, st[1])
        for my in (17, 25, 33):
            c.hline(px0, px1, my, st[1])

    # Vertical forged-iron prison bars (x=10, 15, 20, 26, 31, 36)
    bar_xs = (10, 15, 20, 26, 31, 36)
    for bx in bar_xs:
        # Food hatch cutout interrupts bar x=20/26? Keep frame around x=19..28, y=24..33
        c.vline(bx, 12, 38, stl[4])
        c.vline(bx + 1, 12, 38, ku[2])
        c.px(bx, 22, ch[4])
        c.px(bx, 35, ch[3])

    # Two horizontal riveted iron cross-straps (y=17..18, y=33..34)
    for sy in (17, 33):
        c.rect(7, sy, 40, sy + 1, ku[2])
        c.hline(7, 40, sy, stl[3])
        for bx in bar_xs:
            c.px(bx, sy, ib[6])  # bright rivet head

    # Locked hinged food hatch (x=19..28, y=24..33)
    c.rect(19, 24, 28, 33, ku[1])
    c.frame(19, 24, 28, 33, stl[4])
    # Small pass-through slot opening inside hatch
    c.rect(21, 26, 26, 29, None)
    # Small fold-down tray shelf jutting forward in 3/4 (y=30..32)
    c.rect(20, 30, 27, 31, stl[4])
    c.hline(20, 27, 32, ku[2])
    # Rusted brass padlock on right side of hatch (x=27..29, y=27..30)
    c.rect(27, 28, 29, 30, ch[5])
    c.px(28, 27, stl[5])
    c.px(27, 28, ch[7])

    c.outline_silhouette(ku[0])
    # Keep slot inside hatch transparent
    c.rect(22, 27, 25, 28, None)
    c.shadow_under(4, 46, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-oss-pil2 (2x2 = 32x32, Class B)
# Grim pile of ancient bleached ribs, skulls, and rusted sword scraps on crypt floor.
# ---------------------------------------------------------------------------
def make_oss_pil2() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    kn = R["kinari"]
    ch = R["cha"]
    ku = R["kuro"]
    stl = R["steel"]
    ink = R["ink"]

    # Dark base mound bed of bone fragments
    c.ellipse(15.5, 22.0, 11.5, 5.5, ku[1])
    c.ellipse(15.0, 20.5, 10.0, 4.8, kn[1])

    # Crisscrossed femurs & curved rib arches
    bones = [
        (5, 23, 14, 19, cr[4]),
        (17, 25, 26, 21, kn[3]),
        (8, 25, 21, 24, cr[3]),
        (10, 17, 22, 21, ch[6]),
        (6, 20, 13, 24, kn[4]),
    ]
    for x0, y0, x1, y1, col in bones:
        c.line(x0, y0, x1, y1, col)
        c.px(x0, y0, cr[5])
        c.px(x1, y1, cr[5])

    # Ribcage arcs at center-left
    for rx in (11, 13, 15):
        c.line(rx, 16, rx - 1, 20, cr[5])
        c.px(rx, 21, kn[2])

    # Rusted broken sword jutting diagonally out of the top-right of the pile
    c.line(17, 17, 25, 7, stl[3])
    c.line(18, 17, 26, 8, ku[3])
    c.line(17, 16, 24, 7, stl[5])  # blade edge glint
    # Rust spots on blade
    c.px(21, 12, ch[4])
    c.px(23, 10, ch[5])
    # Crossguard & pommel (tilted)
    c.line(22, 6, 27, 11, ch[4])
    c.px(22, 6, ch[6])
    c.line(25, 8, 27, 6, ch[5])
    c.px(28, 5, ch[6])

    # Three distinct bleached skulls arranged in 3/4 depth
    draw_mini_skull(c, 6, 17, aged=True)
    draw_mini_skull(c, 18, 18, aged=False)
    draw_mini_skull(c, 12, 11, aged=False)
    # Dark crack on top skull cranium
    c.px(15, 11, ku[1])
    c.px(15, 12, ku[1])

    c.outline_silhouette(ku[0])
    c.shadow_under(5, 27, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-oss-cnd (1x3 = 16x48, Class A)
# Macabre iron-and-bone stand topped with a skull cradling three flickering tapers.
# ---------------------------------------------------------------------------
def make_oss_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ku = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    cr = R["cream"]
    kn = R["kinari"]
    ink = R["ink"]

    # Splayed 3/4 wrought-iron tripod base (y=37..44)
    # Back leg (higher, darker)
    c.line(7, 37, 4, 40, ku[2])
    c.line(8, 37, 12, 40, ku[2])
    # Front splayed claw legs (lower, brighter)
    c.line(7, 38, 2, 43, stl[4])
    c.line(7, 39, 3, 44, ku[2])
    c.line(8, 38, 13, 43, stl[3])
    c.line(8, 39, 12, 44, ku[1])
    c.vline(7, 38, 44, stl[4])
    c.vline(8, 38, 44, ku[2])

    # Alternating iron & spinal-vertebra column shaft (x=6..9, y=19..38)
    c.rect(7, 19, 8, 38, ku[2])
    for vy in range(21, 37, 4):
        # Bone vertebra ring
        c.hline(6, 9, vy, cr[4])
        c.px(6, vy, cr[5])
        c.hline(6, 9, vy + 1, kn[2])
        # Rusted iron collar below
        c.hline(7, 8, vy + 2, stl[4])
        c.px(8, vy + 2, ch[4])

    # Curved wrought-iron candelabra side arms + drip pan (y=15..20)
    c.line(7, 20, 3, 16, stl[3])
    c.line(8, 20, 12, 16, ku[3])
    c.hline(2, 4, 15, stl[4])
    c.hline(11, 13, 15, stl[3])
    c.hline(5, 10, 18, stl[4])

    # Central bleached skull mounted on stand (x=5..10, y=12..17)
    draw_mini_skull(c, 5, 12, aged=False)

    # Three ivory wax tapers + wax drips (left x=3, center x=7..8, right x=12)
    c.vline(3, 10, 14, cr[5])
    c.px(3, 15, cr[6])
    c.rect(7, 7, 8, 11, cr[5])
    c.vline(8, 8, 11, cr[3])
    c.px(6, 12, cr[6])
    c.vline(12, 10, 14, cr[4])
    c.px(12, 10, cr[5])

    c.outline_silhouette(ku[0])
    c.shadow_under(3, 14, 45, 46, ink[0])

    # Paint three warm flickering candle flames AFTER outline_silhouette
    draw_candle_flame(c, 3, 9, tall=False)
    draw_candle_flame(c, 7, 6, tall=True)
    draw_candle_flame(c, 12, 9, tall=False)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-oss-bed (3x2 = 48x32, Class B)
# Grim rusted iron dungeon cot strewn with damp straw and a torn blanket.
# ---------------------------------------------------------------------------
def make_oss_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    bk = R["brick"]
    sl = R["soil"]
    ink = R["ink"]

    # Under-cot dark floor shadow first (y=23..28)
    c.rect(6, 24, 42, 27, ink[0])

    # Back headboard & footboard legs (higher y, darker)
    c.rect(6, 5, 7, 23, ku[2])
    c.rect(40, 7, 41, 23, ku[2])
    # Headboard vertical iron spindles (x=5..7, y=6..18)
    c.hline(4, 7, 6, stl[3])
    c.vline(5, 7, 17, ku[3])

    # Broad 3/4 cot frame top plane (x=6..41, y=11..20 -> 10px deep 3/4 top surface!)
    c.rect(6, 11, 41, 20, ku[1])
    c.frame(6, 11, 41, 20, stl[3])
    # Exposed rusted iron mesh slats on left side (x=8..19)
    for gx in range(8, 20, 3):
        c.vline(gx, 12, 19, ku[3])
    for gy in (14, 17):
        c.hline(7, 20, gy, ch[3])

    # Damp straw bundles strewn across center-left of mattress top & poking out front
    straw_strokes = [
        (10, 13, 18, 12, ch[6]),
        (12, 15, 22, 13, ch[7]),
        (9, 17, 19, 18, ch[5]),
        (14, 16, 23, 19, sw[4]),
        (11, 19, 16, 22, ch[6]),
        (17, 18, 21, 22, ch[7]),
        (15, 12, 24, 15, sw[3]),
    ]
    for x0, y0, x1, y1, col in straw_strokes:
        c.line(x0, y0, x1, y1, col)

    # Torn dusty wine-brown prison blanket draped across right half (x=21..39, y=11..24)
    c.poly([(21, 11), (39, 11), (39, 20), (20, 20)], bk[2])
    c.hline(22, 38, 11, bk[4])
    c.hline(22, 37, 12, bk[3])
    # Diagonal blanket folds on top plane
    c.line(24, 12, 22, 19, bk[1])
    c.line(25, 12, 23, 19, bk[3])
    c.line(31, 12, 29, 19, sl[2])
    c.line(32, 12, 30, 19, bk[4])
    # Ragged blanket overhang down front rail (y=20..24) with torn notch
    c.rect(22, 20, 37, 23, bk[1])
    c.hline(22, 37, 20, bk[3])
    c.px(27, 23, ink[0])  # ragged tear notch
    c.px(28, 22, ink[0])
    c.px(28, 23, ink[0])
    c.hline(31, 35, 24, bk[1])

    # Rusted front iron side-rail visible where blanket isn't covering (y=20..21)
    c.rect(6, 20, 21, 21, ku[2])
    c.hline(6, 21, 20, stl[4])
    c.hline(12, 15, 21, ch[4])
    c.rect(38, 20, 41, 21, ku[2])
    c.hline(38, 41, 20, stl[3])

    # Front left & right tubular iron posts (lower y=27, brighter -> clear 3/4 depth offset!)
    for fx, top_y in ((4, 8), (41, 10)):
        c.rect(fx, top_y, fx + 1, 27, ku[2])
        c.vline(fx, top_y, 27, stl[4])
        c.px(fx, top_y - 1, stl[5])  # iron ball finial
        c.px(fx + 1, top_y + 6, ch[4])

    c.outline_silhouette(ku[0])
    c.shadow_under(6, 44, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-oss-grt (2x2 = 32x32, Class B, decal=True)
# Heavy rusted iron floor sewer grate with misty abyss below.
# ---------------------------------------------------------------------------
def make_oss_grt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fg = R["flagstone"]
    ku = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    ib = R["ibushi"]
    gl = R["glass"]
    ink = R["ink"]

    # Flush stone curb frame embedded in crypt floor (x=2..29, y=2..29)
    c.chamfer_rect(2, 2, 29, 29, 2, fg[2])
    c.hline(4, 27, 2, fg[4])
    c.vline(2, 4, 27, fg[3])
    c.hline(4, 27, 29, fg[1])
    c.vline(29, 4, 27, fg[1])
    # Stone mortar joints on curb
    for j in (10, 21):
        c.vline(j, 2, 4, fg[1])
        c.vline(j, 27, 29, fg[1])
        c.hline(2, 4, j, fg[1])
        c.hline(27, 29, j, fg[1])

    # Inner pit opening + 3/4 north vertical stone wall thickness (y=5..8)
    c.rect(5, 5, 26, 26, ink[0])
    c.rect(5, 5, 26, 7, fg[0])
    c.hline(5, 26, 5, ku[1])

    # Subtle eerie subterranean blue-grey mist wisps rising from the dark abyss
    c.hline(9, 16, 13, gl[1])
    c.hline(11, 14, 12, gl[2])
    c.hline(15, 23, 19, gl[1])
    c.hline(17, 21, 20, gl[2])
    c.px(19, 19, gl[3])
    c.hline(8, 13, 22, gl[1])

    # Heavy riveted wrought-iron grate frame & grid bars (x=5..26, y=5..26)
    c.frame(5, 5, 26, 26, ku[2])
    # Vertical iron grate bars
    for bx in (8, 12, 16, 20, 23):
        c.vline(bx, 6, 25, stl[3])
        c.vline(bx + 1, 6, 25, ku[2])
        if bx in (12, 20):
            c.px(bx, 11, ch[4])
            c.px(bx, 21, ch[3])

    # Horizontal cross-bars
    for by in (10, 16, 22):
        c.hline(6, 25, by, stl[4])
        c.hline(6, 25, by + 1, ku[2])
        c.px(14, by, ch[4])

    # Corner iron rivets on curb seat
    for rx, ry in ((6, 6), (25, 6), (6, 25), (25, 25)):
        c.px(rx, ry, ib[5])

    # decal=True -> flush floor edge, subtle dark stone seam outline, NO drop shadow!
    c.outline_silhouette(fg[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-oss-wal", 4, 3, "A", make_oss_wal),
    ("gm-w02-oss-pil", 2, 4, "A", make_oss_pil),
    ("gm-w02-oss-alt", 3, 2, "B", make_oss_alt),
    ("gm-w02-oss-cag", 2, 4, "A", make_oss_cag),
    ("gm-w02-oss-chn", 2, 2, "B (hang)", make_oss_chn),
    ("gm-w02-oss-bar", 3, 3, "A", make_oss_bar),
    ("gm-w02-oss-pil2", 2, 2, "B", make_oss_pil2),
    ("gm-w02-oss-cnd", 1, 3, "A", make_oss_cnd),
    ("gm-w02-oss-bed", 3, 2, "B", make_oss_bed),
    ("gm-w02-oss-grt", 2, 2, "B (decal)", make_oss_grt),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"GM02 Gothic Manor Crypt & Cemetery - Batch {BATCH_NAME} Ossuary & Dungeon (4x QA | gothic-manor.json)",
        fill=(224, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 46, 255),
            outline=(64, 76, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 330
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 59, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(104, 118, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 198, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
