#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b06.

Slug: gm01_victorian_manor_salon / Batch: gm01_b06
Title: 음악실 그랜드 피아노·하프시코드·첼로·축음기·악보대 (10)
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


# ---------------------------------------------------------------------------
# 1. gm-w01-mus-pno (4x3 = 64x48, Class A)
# Glossy ebony Victorian grand piano with propped lid, ivory keys, and glowing candelabra.
# ---------------------------------------------------------------------------
def make_mus_pno() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    st = R["steel"]

    # Back tail leg (top-center-left under curved tail)
    c.rect(19, 25, 22, 37, kr[1])
    c.vline(19, 25, 36, kr[2])
    c.hline(19, 22, 38, ch[5])  # brass caster

    # Pedal lyre assembly (center bottom, behind front legs line)
    c.rect(25, 33, 34, 35, dw[2])
    c.vline(27, 35, 43, dw[2])
    c.vline(28, 35, 43, kr[3])
    c.vline(31, 35, 43, kr[3])
    c.vline(32, 35, 43, dw[1])
    c.rect(25, 43, 34, 44, dw[2])
    # Three brass pedals
    c.hline(26, 27, 44, ch[6])
    c.hline(29, 30, 44, og[4])
    c.hline(32, 33, 44, ch[6])

    # Curved grand piano body rim (3/4 top soundboard + vertical case front/side)
    # Tail sits back-left..center, S-curve sweeps right and forward to keyboard width x=8..54
    def body_right_x(y: int) -> int:
        if y <= 14:
            return 35
        if y <= 18:
            return 35 + (y - 14) * 3  # S-curve flare out to 47
        if y <= 22:
            return 47 + (y - 18) * 2  # flare to 55
        return 55

    # Open interior cavity / cast-iron gilded harp plate (y=12..25)
    for y in range(12, 26):
        rx = body_right_x(y)
        lx = 10 if y >= 15 else 10 + (15 - y) * 2
        c.hline(lx, rx, y, dw[1])
        if 14 <= y <= 24:
            c.hline(lx + 2, rx - 2, y, ch[4])
            if y % 2 == 0:
                c.hline(lx + 3, rx - 3, y, ch[6])

    # Diagonal taut piano strings & structural gold harp struts inside open body
    for sx in range(14, 46, 3):
        c.line(sx, 24, min(33, 14 + (sx - 14) // 2), 14, cr[4])
    c.line(15, 24, 31, 14, og[4])
    c.line(26, 24, 34, 15, og[4])
    c.line(38, 24, 46, 19, og[3])
    # Crimson damper felt strip along front action
    c.hline(12, 52, 23, rd[2])
    c.hline(12, 52, 24, rd[3])

    # Glossy ebony outer case rim wrapping soundboard (top edge + front vertical case wall)
    for y in range(12, 31):
        rx = body_right_x(y)
        lx = 9 if y >= 15 else 9 + (15 - y) * 2
        # Left outer rim wall
        c.hline(lx, lx + 2, y, kr[2])
        c.px(lx, y, kr[4])  # glossy left highlight
        # Right curved S-rim wall (6px vertical drop)
        c.hline(rx - 1, rx + 1, y, kr[1])
        c.px(rx - 1, y, kr[3])

    # Curved back rim
    c.hline(15, 34, 12, kr[3])
    c.hline(13, 35, 13, kr[2])

    # Propped-open glossy ebony grand lid angled upward to top-left/back!
    lid_pts = [(9, 13), (33, 3), (46, 8), (54, 18), (47, 15), (34, 12)]
    c.poly(lid_pts, kr[1])
    # Glossy diagonal lacquer reflection bands across propped lid
    c.line(14, 11, 29, 5, kr[3])
    c.line(15, 11, 30, 5, kr[4])
    c.line(23, 11, 37, 6, kr[2])
    c.line(35, 11, 45, 9, kr[3])
    # Underside bevel of raised lid & brass prop stick
    c.line(33, 12, 53, 18, dw[3])
    c.line(48, 22, 52, 16, og[4])
    c.line(49, 22, 53, 16, ch[6])

    # Front fallboard, music desk & keyboard bed (x=8..55, y=24..34)
    # Fallboard & cheek blocks (left x=8..12, right x=51..55)
    c.rect(8, 23, 55, 26, kr[2])
    c.hline(8, 55, 23, kr[4])  # crisp 3/4 top lip
    c.rect(8, 24, 12, 32, kr[2])
    c.rect(51, 24, 55, 32, kr[1])
    c.vline(9, 24, 31, kr[4])  # left cheek specular

    # Carved gothic music rack & open sheet music centered at y=18..24
    c.rect(23, 18, 39, 24, dw[2])
    c.frame(23, 18, 39, 24, ch[5])
    # Two-page open score
    c.rect(25, 18, 30, 23, cr[5])
    c.rect(32, 18, 37, 23, cr[4])
    c.vline(31, 18, 23, dw[1])
    for sy in (19, 21):
        c.hline(26, 29, sy, st[3])
        c.hline(33, 36, sy, st[3])
    c.px(28, 22, rd[3])

    # Ivory & ebony 88-key keyboard bed (x=13..50, y=26..30) — 5px visible 3/4 top plane!
    c.rect(13, 26, 50, 30, wh[5])
    c.hline(13, 50, 30, wh[6])  # bright key front tips
    c.hline(13, 50, 31, cr[2])  # key thickness front face
    # Ebony black sharp/flat keys (grouped 2-3 pattern) and subtle key dividers
    for kx in range(14, 50):
        mod = (kx - 14) % 7
        if mod in (1, 2, 4, 5, 6) and kx < 49:
            c.vline(kx, 26, 28, kr[0])
        elif kx % 2 == 0:
            c.px(kx, 29, cr[3])

    # Keybed front apron (y=32..34) with gothic gilded trim
    c.rect(8, 32, 55, 34, kr[1])
    c.hline(9, 54, 32, dw[3])
    c.hline(14, 49, 33, ch[4])
    c.hline(8, 55, 34, kr[0])

    # Two turned ebony front legs with brass casters (left x=10..14, right x=49..53, y=35..45)
    for lx in (10, 49):
        c.rect(lx, 35, lx + 4, 37, kr[2])
        c.hline(lx, lx + 4, 36, kr[3])
        c.rect(lx + 1, 38, lx + 3, 43, kr[1])
        c.vline(lx + 1, 38, 43, kr[3])
        c.hline(lx, lx + 4, 41, ch[4])
        c.rect(lx + 1, 44, lx + 3, 45, ch[6])

    # Brass 3-branch candelabra stem on left cheek block (flames added AFTER outline)
    c.vline(11, 18, 23, ch[6])
    c.hline(9, 13, 20, ch[5])
    c.vline(9, 17, 20, cr[5])
    c.vline(11, 16, 18, cr[6])
    c.vline(13, 17, 20, cr[5])

    # Outline & ground shadow
    c.outline_silhouette(kr[0], 5, 2, 58, 46)
    c.shadow_under(10, 56, 44, 46, kr[0])
    c.shadow_under(18, 25, 38, 40, kr[0])

    # Warm candle flames AFTER outlining
    for fx, fy in ((9, 15), (11, 14), (13, 15)):
        c.px(fx, fy, og[3])
        c.px(fx, fy + 1, og[5])

    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-mus-hrp (2x3 = 32x48, Class A)
# Tall gilded Victorian concert harp strung with delicate shimmering gold strings.
# ---------------------------------------------------------------------------
def make_mus_hrp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    wd = R["wood"]
    cr = R["cream"]
    rd = R["red"]
    bl = R["blue"]
    kr = R["kuro"]

    # Stepped gilded pedestal base with 5px 3/4 top plane (x=6..25, y=38..45)
    c.chamfer_rect(6, 38, 25, 42, 2, ch[5])
    c.chamfer_rect(7, 38, 24, 41, 1, ch[6])
    c.hline(8, 23, 38, ch[7])
    c.rect(6, 42, 25, 44, ch[3])
    c.hline(7, 24, 43, ch[4])
    # Brass tuning pedals emerging from base
    for px_x in (10, 13, 17, 20):
        c.hline(px_x, px_x + 1, 45, og[4])

    # Diagonal mahogany & gilded soundbox ascending from bottom-center (15, 39) to upper-right (25, 13)
    sb_pts = [(13, 39), (18, 39), (26, 14), (22, 13)]
    c.poly(sb_pts, wd[2])
    sb_front = [(13, 39), (15, 39), (24, 14), (22, 13)]
    c.poly(sb_front, ch[5])
    c.line(14, 38, 23, 14, ch[6])

    # Tall fluted gilded vertical forepillar on left (x=7..10, y=6..39)
    c.rect(7, 7, 10, 39, ch[4])
    c.vline(8, 7, 39, og[4])
    c.vline(7, 8, 38, ch[6])
    c.vline(10, 8, 38, ch[2])
    # Carved gothic crown capital at top of pillar (x=6..12, y=3..8)
    c.rect(6, 5, 11, 8, og[4])
    c.hline(7, 10, 4, og[5])
    c.px(8, 3, ch[7])
    c.px(9, 3, og[5])
    # Base scroll at bottom of pillar
    c.rect(6, 36, 11, 39, og[4])
    c.hline(7, 10, 36, ch[7])

    # Sweeping S-curved harmonic neck across top (from pillar x=10,y=6 dipping to y=10 then rising to x=26,y=12)
    for x in range(10, 27):
        t = (x - 10) / 16.0
        ny = int(round(6 + 4.2 * math.sin(t * math.pi * 0.85) + 3.0 * t))
        c.vline(x, ny, ny + 2, ch[5])
        c.px(x, ny, ch[7])
        c.px(x, ny + 2, ch[3])
        if x % 2 == 1:
            c.px(x, ny + 1, dw[2])  # tuning pin

    # Delicate shimmering vertical strings from harmonic neck down to diagonal soundboard
    for sx in range(11, 23):
        t = (sx - 10) / 16.0
        top_y = int(round(6 + 4.2 * math.sin(t * math.pi * 0.85) + 3.0 * t)) + 3
        bot_y = int(round(38 - (sx - 13) * 2.3))
        bot_y = min(37, max(top_y + 2, bot_y))
        if sx == 14:
            col = rd[3]  # C-string crimson
        elif sx == 18:
            col = bl[4]  # F-string cobalt
        elif sx % 2 == 0:
            col = ch[7]
        else:
            col = cr[4]
        c.vline(sx, top_y, bot_y, col)

    c.outline_silhouette(dw[0], 4, 2, 28, 46)
    c.shadow_under(7, 27, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-mus-cel (2x3 = 32x48, Class A)
# Polished mahogany cello resting on velvet-padded wooden stand beside horsehair bow.
# ---------------------------------------------------------------------------
def make_mus_cel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]
    st = R["steel"]
    kr = R["kuro"]

    # Mahogany A-frame cello stand base (3/4 floor rails + velvet cradle arms)
    c.rect(5, 39, 24, 42, dw[2])
    c.hline(6, 23, 39, wd[4])  # 3/4 top edge of stand platform
    c.rect(6, 42, 9, 45, dw[1])
    c.rect(20, 42, 23, 45, dw[1])
    # Back support post & crimson velvet cradle arms
    c.rect(13, 18, 16, 39, dw[1])
    c.hline(7, 22, 32, dw[2])
    c.rect(7, 30, 9, 33, rd[2])
    c.rect(20, 30, 22, 33, rd[2])

    # Cello steel endpin resting on brass floor cup
    c.vline(14, 38, 44, st[5])
    c.hline(13, 15, 44, ch[6])

    # Warm amber-mahogany cello body: upper bout (y=17..24), C-waist (y=24..28), lower bout (y=27..38)
    c.ellipse(14.5, 21.0, 5.8, 4.5, ch[4])
    c.ellipse(14.5, 32.5, 7.2, 5.8, ch[4])
    c.rect(10, 23, 19, 29, ch[4])
    # Carve C-bout waist indentations cleanly
    for wy in range(24, 28):
        c.px(8, wy, None)
        c.px(9, wy, None)
        c.px(20, wy, None)
        c.px(21, wy, None)

    # Rich 3/4 arched soundboard shading (top-left warm varnish glow, right deep mahogany shade)
    c.ellipse(13.0, 20.5, 3.8, 3.0, ch[5])
    c.ellipse(12.5, 20.0, 2.0, 1.6, og[4])
    c.ellipse(13.0, 32.0, 4.8, 4.0, ch[5])
    c.ellipse(12.2, 31.0, 2.5, 2.2, og[4])
    # Right side rib thickness & deep shade (3/4 depth)
    for y in range(18, 38):
        for x in range(17, 23):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, ch[2] if x >= 19 else ch[3])

    # Classic f-holes, pale maple bridge, and ebony tailpiece + fingerboard + scroll
    # Left & right f-holes
    c.vline(11, 26, 30, dw[0])
    c.px(12, 26, dw[0])
    c.px(10, 30, dw[0])
    c.vline(18, 26, 30, dw[0])
    c.px(19, 26, dw[0])
    c.px(17, 30, dw[0])

    # Maple bridge
    c.hline(12, 17, 28, cr[5])
    c.hline(13, 16, 29, cr[3])

    # Ebony tailpiece (y=31..37)
    c.poly([(13, 31), (16, 31), (15, 37), (14, 37)], dw[0])

    # Ebony fingerboard & neck rising to pegbox & carved scroll (y=4..25)
    c.rect(13, 9, 16, 25, dw[1])
    c.vline(13, 9, 24, dw[3])
    # Four silver strings over fingerboard & bridge
    c.vline(14, 9, 31, cr[4])
    c.vline(15, 9, 31, st[5])
    # Pegbox & tuning pegs (y=5..9)
    c.rect(13, 5, 16, 8, ch[3])
    c.hline(11, 12, 6, dw[1])
    c.hline(17, 18, 6, dw[1])
    c.hline(11, 12, 8, dw[1])
    c.hline(17, 18, 8, dw[1])
    # Carved volute scroll at top
    c.rect(13, 3, 16, 5, ch[5])
    c.px(14, 3, ch[6])

    # Horsehair bow resting vertically in right stand hook (x=24..26, y=10..42)
    c.vline(25, 10, 42, ch[4])
    c.vline(24, 12, 40, cr[5])  # taut white horsehair
    c.rect(24, 39, 26, 41, dw[1])  # ebony frog with pearl eye
    c.px(25, 40, cr[6])

    c.outline_silhouette(dw[0], 3, 2, 28, 46)
    c.shadow_under(6, 27, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-mus-grm (2x3 = 32x48, Class A)
# Carved walnut cabinet gramophone topped with a large flared morning-glory brass horn.
# ---------------------------------------------------------------------------
def make_mus_grm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    fl = R["foliage"]
    rd = R["red"]
    st = R["steel"]
    kr = R["kuro"]

    # Lower carved walnut cabinet (x=6..25, y=24..44)
    # 6px deep 3/4 top turntable deck (y=24..29)
    c.rect(6, 24, 25, 29, fw[2])
    c.hline(6, 25, 24, fw[4])
    c.hline(6, 25, 29, fw[3])
    c.hline(6, 25, 30, dw[1])  # crisp front molding lip

    # Green felt platter & shellac 78rpm record ellipse on top deck
    c.ellipse(15.5, 26.8, 7.0, 2.3, fl[3])
    c.ellipse(15.5, 26.8, 6.0, 1.9, kr[1])
    c.px(11, 26, kr[4])  # record vinyl sheen
    c.px(19, 27, kr[3])
    c.ellipse(15.5, 26.8, 1.8, 0.8, rd[3])  # crimson record label

    # Front elevation of carved walnut cabinet (y=31..44)
    c.rect(7, 31, 24, 43, wd[2])
    c.vline(7, 31, 43, wd[4])
    c.vline(24, 31, 43, dw[1])
    # Recessed gothic arched speaker grille doors
    c.rect(10, 33, 21, 41, dw[1])
    c.frame(9, 32, 22, 42, fw[3])
    # Gothic grille fretwork over crimson speaker cloth
    for gx in (12, 15, 16, 19):
        c.vline(gx, 34, 40, rd[1])
    c.vline(13, 33, 41, fw[2])
    c.vline(18, 33, 41, fw[2])
    c.hline(10, 21, 36, fw[2])
    # Molded plinth & bracket feet (y=43..45)
    c.rect(6, 43, 25, 44, dw[2])
    c.hline(6, 25, 43, wd[3])
    c.rect(6, 44, 9, 45, dw[1])
    c.rect(22, 44, 25, 45, dw[1])

    # Winding brass hand crank on right side (x=26..28, y=32..37)
    c.hline(25, 27, 35, ch[5])
    c.vline(27, 32, 35, ch[6])
    c.hline(27, 28, 32, dw[3])

    # Silver tone-arm & back brass bracket elbow (y=17..26)
    c.line(18, 26, 22, 23, st[5])
    c.rect(20, 18, 23, 24, ch[4])
    c.vline(21, 16, 23, ch[6])

    # Large flared morning-glory brass horn (bell mouth facing front-left x=5..21, y=4..20, throat sweeping from right x=22,y=16)
    # Outer horn cone tapering back-right to elbow
    cone_pts = [(12, 5), (23, 13), (22, 18), (11, 20)]
    c.poly(cone_pts, og[3])
    c.line(13, 7, 22, 14, og[4])
    c.line(13, 9, 22, 15, ch[7])
    c.line(13, 17, 21, 17, og[1])

    # Flared scalloped morning-glory bell opening facing front-left (cx=12.5, cy=12.5, rx=6.5, ry=7.5)
    c.ellipse(12.5, 12.5, 6.5, 7.5, og[4])
    # Scalloped petal highlights around outer rim
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        px_x = int(round(12.5 + 6.5 * math.cos(rad)))
        px_y = int(round(12.5 + 7.5 * math.sin(rad)))
        c.ellipse(px_x, px_y, 1.3, 1.3, ch[7] if ang_deg in (135, 180, 225, 270) else og[3])
    # Deep shaded interior throat of the brass bell
    c.ellipse(13.2, 13.0, 4.6, 5.3, og[2])
    c.ellipse(14.0, 13.5, 3.0, 3.4, og[1])
    c.ellipse(14.8, 14.0, 1.6, 1.8, ch[1])
    # Radiating petal ribs inside bell
    c.line(14, 13, 8, 9, og[5])
    c.line(14, 13, 7, 13, ch[7])
    c.line(14, 14, 9, 18, og[4])
    c.line(15, 12, 13, 6, ch[7])

    c.outline_silhouette(dw[0], 4, 3, 29, 46)
    c.shadow_under(7, 26, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-mus-std (2x2 = 32x32, Class B)
# Filigree wrought-iron music stand holding open handwritten gothic requiem sheet music.
# ---------------------------------------------------------------------------
def make_mus_std() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    cr = R["cream"]
    rd = R["red"]

    # Scrolled wrought-iron tripod base (3/4 depth: back leg higher, two front scrolled legs lower)
    c.line(15, 23, 15, 21, kr[2])  # back leg
    c.line(15, 24, 9, 28, kr[3])
    c.px(8, 28, kr[4])
    c.px(8, 27, ch[5])  # scrolled brass tip
    c.line(16, 24, 22, 28, kr[2])
    c.px(23, 28, kr[3])
    c.px(23, 27, ch[5])
    c.line(15, 25, 16, 29, kr[3])

    # Slender wrought-iron & brass telescoping shaft (x=15..16, y=16..25)
    c.vline(15, 16, 25, kr[3])
    c.vline(16, 16, 25, kr[1])
    c.hline(15, 16, 20, ch[6])  # brass height-adjustment collar

    # Angled filigree wrought-iron lyre desk (x=5..26, y=4..16)
    c.rect(5, 5, 26, 15, kr[2])
    c.hline(6, 25, 4, ch[5])  # filigree crest rail with lyre finial
    c.px(15, 3, ch[7])
    c.px(16, 3, ch[6])
    # Bottom sheet ledge (2px 3/4 lip)
    c.rect(4, 15, 27, 16, kr[3])
    c.hline(4, 27, 15, st[4])

    # Open two-page handwritten gothic requiem score (x=7..24, y=6..14)
    c.rect(7, 6, 15, 14, cr[5])
    c.rect(16, 6, 24, 14, cr[4])
    c.vline(15, 6, 14, cr[2])  # center spine crease
    # Staff lines & musical notation
    for sy in (8, 10, 12):
        c.hline(8, 14, sy, st[3])
        c.hline(17, 23, sy, st[3])
    for nx, ny in ((9, 8), (11, 10), (13, 9), (18, 8), (20, 11), (22, 10)):
        c.px(nx, ny, kr[1])
    # Crimson ribbon bookmark hanging over ledge
    c.vline(15, 6, 18, rd[3])
    c.px(15, 18, rd[4])

    c.outline_silhouette(kr[0], 3, 2, 28, 30)
    c.shadow_under(8, 24, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-mus-vln (2x2 = 32x32, Class B)
# Small mahogany salon table holding an open crimson-lined violin case and rosin.
# ---------------------------------------------------------------------------
def make_mus_vln() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]

    # Mahogany salon table: back legs inset & darker
    c.rect(6, 20, 7, 26, dw[1])
    c.rect(24, 20, 25, 26, dw[1])

    # 8px deep 3/4 tabletop (x=3..28, y=12..19)
    c.rect(3, 12, 28, 19, fw[2])
    c.hline(3, 28, 12, fw[4])
    c.hline(4, 27, 13, fw[3])
    c.hline(3, 28, 19, fw[4])  # crisp front edge highlight
    # Front carved apron (y=20..22)
    c.rect(3, 20, 28, 22, dw[2])
    c.hline(4, 27, 21, wd[3])
    c.hline(14, 17, 21, ch[5])  # brass apron inlay
    # Turned front legs (y=23..29)
    c.rect(4, 23, 6, 29, dw[2])
    c.vline(4, 23, 28, wd[4])
    c.rect(25, 23, 27, 29, dw[1])
    c.vline(25, 23, 28, wd[3])

    # Open shaped violin case resting on tabletop (x=6..23, y=5..17)
    # Propped open lid at back (y=4..10) lined in deep crimson velvet with bow strapped inside
    c.chamfer_rect(6, 4, 22, 10, 2, kr[2])
    c.chamfer_rect(7, 5, 21, 9, 1, mp[2])
    c.hline(8, 20, 7, cr[5])  # bow strapped inside lid
    c.px(9, 7, ch[5])
    c.px(19, 7, ch[5])

    # Lower open case tray on tabletop (x=6..22, y=11..17)
    c.chamfer_rect(6, 11, 22, 16, 2, kr[1])
    c.chamfer_rect(7, 11, 21, 15, 1, rd[2])
    c.hline(6, 22, 17, kr[2])  # case front wall thickness
    c.px(14, 17, ch[6])  # brass clasp

    # Miniature amber-mahogany violin nestled horizontally inside crimson velvet bed
    c.ellipse(11.0, 13.2, 2.6, 1.8, ch[5])  # lower bout
    c.ellipse(15.2, 13.2, 2.0, 1.5, ch[5])  # upper bout
    c.px(11, 12, og[4])
    c.hline(17, 20, 13, dw[0])  # ebony fingerboard & scroll
    c.px(20, 13, ch[5])
    c.hline(10, 12, 13, dw[0])  # tailpiece
    c.px(13, 13, cr[5])  # tiny bridge

    # Small amber rosin cake & cloth on right side of tabletop (x=24..26, y=14..16)
    c.rect(24, 15, 26, 16, cr[4])
    c.rect(24, 14, 25, 15, og[4])

    c.outline_silhouette(dw[0], 2, 3, 29, 30)
    c.shadow_under(5, 28, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-mus-box (2x2 = 32x32, Class B)
# Inlaid walnut Victorian cylinder music box open to reveal gleaming brass comb and gears.
# ---------------------------------------------------------------------------
def make_mus_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    st = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    kr = R["kuro"]

    # Propped inlaid walnut lid at back (x=5..26, y=3..11)
    c.rect(5, 3, 26, 11, wd[2])
    c.frame(5, 3, 26, 11, fw[4])
    c.rect(7, 5, 24, 9, dw[2])
    # Brass marquetry lyre medallion inside lid
    c.ellipse(15.5, 7.0, 3.5, 1.6, ch[5])
    c.hline(14, 17, 7, ch[7])
    # Brass lid stays
    c.vline(7, 10, 13, ch[6])
    c.vline(24, 10, 13, ch[6])

    # 7px deep 3/4 interior mechanical bed of cylinder music box (x=4..27, y=12..18)
    c.rect(4, 12, 27, 18, fw[3])
    c.rect(6, 13, 25, 17, rd[1])  # crimson-lined mechanical well
    # Gleaming pinned brass cylinder (x=10..20, y=14..16)
    c.rect(10, 14, 20, 16, og[4])
    c.hline(10, 20, 14, ch[7])  # specular top of cylinder
    for px_x in range(11, 20, 2):
        c.px(px_x, 15, og[5])
    # Silver steel tuning comb behind cylinder (y=13)
    c.hline(10, 20, 13, st[5])
    c.px(12, 13, st[6])
    c.px(17, 13, st[6])
    # Brass governor gears & ratchet lever on left/right compartments
    c.rect(7, 14, 9, 16, ch[5])
    c.px(8, 14, ch[7])
    c.rect(22, 14, 24, 16, gl[4])  # glass control switch compartment
    c.px(23, 15, ch[6])
    # Front rim of open box (y=18)
    c.hline(4, 27, 18, fw[4])

    # Front elevation of carved walnut music-box case (x=4..27, y=19..26)
    c.rect(4, 19, 27, 26, wd[2])
    c.hline(4, 27, 19, dw[1])  # lid seam shadow
    c.vline(4, 19, 26, wd[4])
    c.vline(27, 19, 26, dw[1])
    # Inlaid decorative front panel & brass keyhole escutcheon
    c.frame(7, 21, 24, 24, fw[3])
    c.rect(15, 22, 16, 23, ch[6])
    # Brass winding key protruding on right side (x=28..29, y=21..23)
    c.hline(28, 29, 22, ch[6])
    c.vline(29, 21, 23, og[4])

    # Four carved bracket feet (y=27..29)
    c.rect(5, 27, 8, 29, dw[2])
    c.rect(23, 27, 26, 29, dw[1])
    c.hline(8, 23, 27, dw[1])

    c.outline_silhouette(dw[0], 3, 2, 30, 30)
    c.shadow_under(5, 28, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-mus-bnc (2x1 = 32x16, Class B)
# Carved ebony tufted-crimson piano duet bench with turned legs.
# ---------------------------------------------------------------------------
def make_mus_bnc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    dw = R["darkwood"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]

    # Back inset legs (3/4 depth)
    c.rect(6, 9, 7, 12, kr[1])
    c.rect(24, 9, 25, 12, kr[1])

    # 5px deep tufted-crimson velvet seat cushion top plane (x=3..28, y=2..6)
    c.chamfer_rect(3, 2, 28, 6, 1, rd[2])
    c.hline(4, 27, 2, rd[4])  # top-left lit velvet edge
    c.hline(4, 27, 3, rd[3])
    # Deep diamond button tufting across seat
    for bx in range(7, 26, 4):
        c.px(bx, 4, mp[0])
        c.px(bx + 1, 3, rd[4])
        c.px(bx + 2, 5, mp[1])
    # 1px plush cushion front roll (y=7)
    c.hline(3, 28, 7, mp[3])

    # Carved ebony frame apron (y=8..9) with gilded trim
    c.rect(3, 8, 28, 9, kr[2])
    c.hline(4, 27, 8, dw[3])
    for gx in (8, 15, 16, 23):
        c.px(gx, 9, ch[5])

    # Turned ebony front legs (y=10..14)
    c.rect(4, 10, 6, 14, kr[2])
    c.vline(4, 10, 13, kr[4])
    c.px(5, 14, ch[5])  # brass foot ferrule
    c.rect(25, 10, 27, 14, kr[1])
    c.vline(25, 10, 13, kr[3])
    c.px(26, 14, ch[5])

    c.outline_silhouette(kr[0], 2, 1, 29, 15)
    c.shadow_under(4, 28, 14, 15, kr[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-mus-met (2x3 = 32x48, Class A)
# Slender mahogany sheet-music drawer cabinet topped with a pyramid wooden metronome.
# ---------------------------------------------------------------------------
def make_mus_met() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    st = R["steel"]
    kr = R["kuro"]

    # Slender mahogany sheet-music cabinet (x=5..26, y=18..45)
    # 6px deep 3/4 top surface (y=18..23)
    c.rect(5, 18, 26, 23, fw[2])
    c.hline(5, 26, 18, fw[4])
    c.hline(6, 25, 19, fw[3])
    c.hline(5, 26, 23, fw[4])  # crisp front edge
    c.hline(5, 26, 24, dw[0])  # eave shadow under top overhang

    # Front elevation with 5 shallow sheet-music drawers (x=6..25, y=25..43)
    c.rect(6, 25, 25, 43, wd[2])
    c.vline(6, 25, 43, wd[4])
    c.vline(25, 25, 43, dw[1])

    for dy in (26, 30, 34, 38):
        c.rect(8, dy, 23, dy + 2, fw[1])
        c.hline(8, 23, dy, wd[3])
        c.hline(8, 23, dy + 3, dw[1])  # drawer shadow gap
        # Brass label-holder pull in center
        c.hline(14, 17, dy + 1, ch[6])
        c.hline(15, 16, dy + 1, cr[5])  # tiny white label card

    # Molded base plinth & bracket feet (y=43..45)
    c.rect(5, 43, 26, 44, dw[2])
    c.hline(5, 26, 43, wd[3])
    c.rect(5, 44, 8, 45, dw[1])
    c.rect(23, 44, 26, 45, dw[1])

    # Pyramid mahogany mechanical metronome perched on cabinet's 3/4 top (x=11..20, y=4..20)
    met_pts = [(14, 4), (17, 4), (20, 20), (11, 20)]
    c.poly(met_pts, ch[3])
    # Left lit bevel & top pyramid cap
    c.line(14, 4, 11, 20, ch[5])
    c.line(15, 4, 12, 20, ch[4])
    c.hline(14, 17, 4, ch[6])
    # Recessed cream tempo scale plate
    scale_pts = [(15, 7), (16, 7), (18, 18), (13, 18)]
    c.poly(scale_pts, cr[4])
    for ty in range(9, 18, 2):
        c.px(15, ty, dw[2])
    # Angled silver pendulum arm & sliding brass weight
    c.line(15, 18, 19, 7, st[5])
    c.rect(17, 10, 18, 11, og[4])
    c.px(17, 10, ch[7])
    # Metronome base & brass winding key
    c.rect(11, 19, 20, 20, dw[2])
    c.px(21, 18, ch[6])

    c.outline_silhouette(dw[0], 4, 3, 27, 46)
    c.shadow_under(6, 27, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-mus-org (3x3 = 48x48, Class A)
# Carved Victorian parlor pump organ featuring small ornamental gilded pipes and music rack.
# ---------------------------------------------------------------------------
def make_mus_org() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]
    cr = R["cream"]
    mp = R["maple"]
    rd = R["red"]
    kr = R["kuro"]

    # Upper cabinet 6px 3/4 top cap & gothic crest (x=6..41, y=4..10)
    c.rect(6, 5, 41, 10, fw[2])
    c.hline(6, 41, 5, fw[4])
    c.hline(7, 40, 6, fw[3])
    # Center carved gothic finial pediment rising subtly above back edge
    c.rect(19, 3, 28, 5, dw[3])
    c.hline(21, 26, 2, fw[4])
    c.hline(22, 25, 4, ch[6])
    c.hline(6, 41, 10, fw[4])  # front overhang lip
    c.hline(6, 41, 11, dw[0])  # eave shadow

    # Upper pipe gallery frame (x=7..40, y=12..22)
    c.rect(7, 12, 40, 22, dw[2])
    c.vline(7, 12, 22, wd[4])
    c.vline(40, 12, 22, dw[1])
    # Dark recessed pipe alcove (x=10..37, y=12..20)
    c.rect(10, 12, 37, 20, dw[0])

    # Symmetrical rank of gleaming ornamental gilded organ pipes (tallest in center!)
    pipe_specs = [
        (11, 15), (13, 14), (15, 13), (17, 13), (19, 12),
        (22, 12), (25, 12), (28, 12),
        (30, 13), (32, 13), (34, 14), (36, 15),
    ]
    for px_x, top_y in pipe_specs:
        c.vline(px_x, top_y, 20, og[4])
        c.vline(px_x + 1, top_y, 20, ch[4])
        c.px(px_x, top_y, ch[7])
        c.px(px_x, 18, dw[0])  # pipe mouth notch
    # Carved gothic wooden cross-band & porcelain stop knobs (y=21..22)
    c.hline(10, 37, 16, fw[2])
    c.rect(9, 21, 38, 22, dw[2])
    for sx in range(11, 37, 3):
        c.px(sx, 21, cr[6])  # white porcelain draw-stop knob

    # Protruding keyboard manual shelf (x=4..43, y=23..29) — 5px visible 3/4 top + front apron
    c.rect(4, 23, 43, 27, fw[2])
    c.hline(4, 43, 23, fw[4])
    # Cheek blocks left & right
    c.rect(4, 23, 8, 29, wd[3])
    c.rect(39, 23, 43, 29, wd[2])
    # Open hymn sheet music centered at back of keyboard (x=19..28, y=18..23)
    c.rect(19, 18, 23, 23, cr[5])
    c.rect(24, 18, 28, 23, cr[4])
    c.px(21, 20, rd[3])
    # Ivory & ebony organ manual keys (x=9..38, y=24..27)
    c.rect(9, 24, 38, 27, wh[5])
    c.hline(9, 38, 27, wh[6])
    for kx in range(10, 38):
        if (kx - 10) % 7 in (1, 2, 4, 5, 6) and kx < 37:
            c.vline(kx, 24, 25, kr[0])
    # Manual shelf front rail (y=28..29)
    c.rect(4, 28, 43, 29, dw[2])
    c.hline(5, 42, 28, fw[3])
    c.hline(4, 43, 30, dw[0])  # under-shelf shadow

    # Lower parlor organ case & recessed bellows pump pedal niche (x=6..41, y=31..45)
    c.rect(6, 31, 41, 44, wd[2])
    c.vline(6, 31, 44, wd[4])
    c.vline(41, 31, 44, dw[1])
    # Carved side panels (left x=8..14, right x=33..39)
    c.frame(8, 32, 14, 42, fw[3])
    c.rect(9, 33, 13, 41, dw[2])
    c.frame(33, 32, 39, 42, fw[3])
    c.rect(34, 33, 38, 41, dw[2])

    # Center recessed pedal alcove (x=16..31, y=33..44) with twin burgundy-carpeted pump pedals
    c.rect(16, 33, 31, 44, dw[0])
    # Left slanted foot pedal
    c.rect(18, 36, 22, 43, mp[2])
    c.frame(18, 36, 22, 43, ch[5])
    c.hline(19, 21, 37, rd[3])
    # Right slanted foot pedal
    c.rect(25, 36, 29, 43, mp[2])
    c.frame(25, 36, 29, 43, ch[5])
    c.hline(26, 28, 37, rd[3])

    # Plinth feet (y=44..45)
    c.rect(5, 44, 15, 45, dw[2])
    c.rect(32, 44, 42, 45, dw[2])

    c.outline_silhouette(dw[0], 3, 1, 44, 46)
    c.shadow_under(6, 43, 45, 46, kr[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-mus-pno", 4, 3, "Class A", make_mus_pno),
    ("gm-w01-mus-hrp", 2, 3, "Class A", make_mus_hrp),
    ("gm-w01-mus-cel", 2, 3, "Class A", make_mus_cel),
    ("gm-w01-mus-grm", 2, 3, "Class A", make_mus_grm),
    ("gm-w01-mus-std", 2, 2, "Class B", make_mus_std),
    ("gm-w01-mus-vln", 2, 2, "Class B", make_mus_vln),
    ("gm-w01-mus-box", 2, 2, "Class B", make_mus_box),
    ("gm-w01-mus-bnc", 2, 1, "Class B", make_mus_bnc),
    ("gm-w01-mus-met", 2, 3, "Class A", make_mus_met),
    ("gm-w01-mus-org", 3, 3, "Class A", make_mus_org),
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
    cell_w, cell_h = 328, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 16, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Gothic Manor Salon - Batch gm01_b06 Music Room & Instruments (4x QA | gothic-manor.json)",
        fill=(232, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 25, 38, 255),
            outline=(70, 66, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 50, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 70, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 70, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 36, 52, 255), outline=(114, 108, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 168, 192, 255))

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

    verify_against_catalog("gm01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
