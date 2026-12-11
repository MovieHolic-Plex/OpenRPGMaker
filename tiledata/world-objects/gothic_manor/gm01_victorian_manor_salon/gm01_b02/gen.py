#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b02.

Slug: gm01_victorian_manor_salon / Batch: gm01_b02
Title: 응접실 진홍 벨벳 소파·체스터필드·티테이블·벽난로·거울 (10)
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
# 1. gm-w01-sal-sof (4x2 = 64x32, Class B)
# Deep buttoned crimson-velvet Victorian tufted sofa framed in carved dark walnut.
# ---------------------------------------------------------------------------
def make_sal_sof() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Serpentine carved walnut crest back-rail (y=2..7, x=8..55)
    c.chamfer_rect(8, 4, 55, 15, 2, dw[1])
    c.hline(10, 53, 4, wd[3])
    # Central raised gothic medallion crest (x=27..36, y=2..5)
    c.chamfer_rect(27, 2, 36, 5, 1, dw[2])
    c.hline(28, 35, 2, fw[3])
    c.px(31, 3, ch[6])
    c.px(32, 3, rd[3])

    # Rolled top thickness of Chesterfield backrest (y=5..7, 3/4 top cushion roll)
    c.rect(10, 5, 53, 7, rd[3])
    c.hline(11, 52, 5, rd[4])

    # Deep diamond-tufted crimson velvet backrest (x=10..53, y=7..15)
    c.rect(10, 7, 53, 15, mp[2])
    for ty in (9, 12, 14):
        offset = 0 if ty != 12 else 3
        for tx in range(13 + offset, 51, 6):
            c.px(tx, ty, mp[0])      # deep button dimple
            c.px(tx - 1, ty - 1, rd[3])
            c.px(tx + 1, ty - 1, rd[2])
            c.px(tx, ty + 1, mp[1])

    # 3/4 Plush Seat Cushions (6px visible seat plane: y=16..21, divided into 3 cushions)
    for cx0, cx1 in ((11, 24), (25, 38), (39, 52)):
        c.rect(cx0, 16, cx1, 21, mp[2])
        c.rect(cx0 + 1, 16, cx1 - 1, 19, rd[2])
        c.hline(cx0 + 1, cx1 - 2, 16, rd[3])
        c.hline(cx0, cx1, 21, rd[3])  # plump front piping
        c.vline(cx1, 16, 21, mp[0])   # seam shadow

    # Carved dark walnut front apron & cabriole legs (y=22..29)
    c.rect(5, 22, 58, 25, dw[1])
    c.hline(11, 52, 22, fw[2])
    c.hline(28, 35, 24, wd[3])
    c.px(31, 24, ch[6])
    c.px(32, 24, ch[5])
    for lx in (6, 22, 40, 55):
        c.rect(lx, 25, lx + 2, 29, dw[1])
        c.vline(lx, 25, 28, wd[3])
        c.px(lx + 1, 29, fw[2])

    # Rolled Chesterfield scrolled armrests on left (x=3..11) & right (x=52..60)
    # Left arm (3/4 top cylinder + front spiral face)
    c.chamfer_rect(3, 10, 11, 16, 2, rd[2])
    c.hline(5, 10, 10, rd[4])
    c.hline(4, 10, 11, rd[3])
    c.chamfer_rect(3, 13, 10, 23, 2, mp[1])
    c.ellipse(6.5, 16.5, 2.8, 2.8, dw[2])
    c.ellipse_ring(6.5, 16.5, 2.5, 2.5, ch[6], steps=14)  # brass nailhead spiral
    c.px(6, 16, fw[2])

    # Right arm
    c.chamfer_rect(52, 10, 60, 16, 2, mp[2])
    c.hline(53, 58, 10, rd[3])
    c.chamfer_rect(53, 13, 60, 23, 2, mp[1])
    c.ellipse(56.5, 16.5, 2.8, 2.8, dw[2])
    c.ellipse_ring(56.5, 16.5, 2.5, 2.5, ch[5], steps=14)
    c.px(56, 16, wd[3])

    c.outline_silhouette(dw[0], 2, 1, 61, 30)
    c.shadow_under(6, 60, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-sal-chs (3x2 = 48x32, Class B)
# Curved scrolled-arm dark-wood fainting chaise upholstered in plum-crimson velvet.
# ---------------------------------------------------------------------------
def make_sal_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ak = R["aka"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Asymmetric sweeping Victorian fainting-chaise walnut back rail (high left x=8 -> sloping down to x=35)
    for x in range(8, 36):
        t = (x - 8) / 27.0
        yt = int(round(4 + 9 * (t ** 1.3)))
        c.vline(x, yt, 16, dw[2])
        c.px(x, yt, fw[3] if x < 24 else wd[3])
        if yt + 2 <= 15:
            c.vline(x, yt + 2, 15, ak[3])
            if (x % 5 == 0) and yt + 4 <= 14:
                c.px(x, yt + 4, mp[0])
                c.px(x - 1, yt + 3, ak[5])

    # Deep 3/4 Lounge Seat Mattress Plane (7px visible plane: y=15..21, x=10..43)
    c.chamfer_rect(10, 15, 43, 22, 1, mp[2])
    c.rect(11, 15, 42, 20, ak[3])
    c.hline(12, 41, 15, ak[5])
    c.hline(12, 40, 16, ak[4])
    # Tufted diamond buttons on chaise seat plane
    for bx in (17, 24, 31, 38):
        c.px(bx, 18, mp[0])
        c.px(bx - 1, 17, ak[5])
    # Plump front piping & low rolled foot-lip on right (x=40..44)
    c.hline(11, 42, 21, rd[3])
    c.chamfer_rect(40, 13, 44, 22, 1, ak[2])
    c.hline(41, 43, 13, ak[5])
    c.vline(43, 15, 21, dw[2])

    # High scrolled headrest arm on left (x=3..12, y=6..23) + round bolster cushion
    c.chamfer_rect(3, 6, 11, 14, 2, ak[4])
    c.hline(5, 10, 6, ak[6])
    c.chamfer_rect(4, 10, 11, 23, 2, dw[1])
    c.ellipse(7.5, 14.5, 2.8, 2.8, dw[2])
    c.ellipse_ring(7.5, 14.5, 2.4, 2.4, ch[6], steps=14)
    # Cylindrical bolster pillow nestled against left scroll (x=10..15, y=12..20)
    c.chamfer_rect(10, 12, 15, 20, 1, rd[2])
    c.vline(11, 13, 19, rd[4])
    c.px(12, 16, ch[7])  # gold tassel button

    # Serpentine carved dark-wood apron & 4 cabriole legs (y=22..29)
    c.rect(6, 22, 43, 25, dw[1])
    c.hline(8, 42, 22, fw[2])
    c.hline(21, 28, 24, wd[4])
    c.px(24, 24, ch[6])
    for lx in (7, 18, 30, 40):
        c.rect(lx, 25, lx + 2, 29, dw[1])
        c.vline(lx, 25, 28, wd[3])
        c.px(lx + 1, 29, ch[5])  # brass caster tip

    c.outline_silhouette(dw[0], 2, 3, 45, 30)
    c.shadow_under(7, 45, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-sal-tea (2x2 = 32x32, Class B)
# Claw-footed gothic parlor table holding fine porcelain teapot, cups, and silver tray.
# ---------------------------------------------------------------------------
def make_sal_tea() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    sn = R["stone"]
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Recessed back legs + ornate lower cross-stretcher with finial (3/4 depth)
    c.rect(9, 20, 10, 26, dw[0])
    c.rect(21, 20, 22, 26, dw[0])
    c.hline(7, 24, 25, dw[2])
    c.vline(15, 22, 25, wd[3])
    c.px(15, 22, ch[6])

    # Carved gothic scalloped apron (y=17..20, x=5..26)
    c.rect(5, 17, 26, 20, dw[1])
    c.hline(5, 26, 17, dw[0])
    for ax in (9, 15, 21):
        c.px(ax, 19, wd[3])
        c.px(ax + 1, 20, dw[2])

    # Front cabriole claw-and-ball legs (y=18..29)
    for lx in (5, 24):
        c.rect(lx, 18, lx + 2, 28, dw[1])
        c.vline(lx + 1, 18, 27, wd[3])
        c.hline(lx, lx + 2, 28, dw[2])
        c.px(lx + 1, 29, ch[5])  # brass claw grasping ball

    # 3/4 Veined White-Marble Tabletop Plane (9px deep: y=8..16, x=3..28)
    c.chamfer_rect(3, 8, 28, 16, 2, dw[2])
    c.chamfer_rect(4, 8, 27, 15, 2, cr[5])
    c.hline(6, 25, 8, wh[6])
    # Cool grey marble veining across top plane
    c.line(7, 14, 13, 9, sn[4])
    c.line(18, 14, 24, 10, sn[4])
    c.px(11, 12, sn[3])
    c.px(21, 11, sn[3])
    # Molded walnut front bezel lip (y=16)
    c.hline(4, 27, 16, fw[2])

    # Silver tea tray + fine blue-and-white porcelain teapot & 2 teacups (y=5..13)
    c.ellipse(15.5, 11.8, 7.2, 2.4, st[4])
    c.ellipse(15.5, 11.6, 5.8, 1.7, st[6])
    # Porcelain teapot
    c.ellipse(13.5, 9.5, 2.8, 2.4, wh[6])
    c.px(13, 9, bl[3])
    c.px(14, 10, bl[4])
    c.px(13, 6, ch[6])  # gold lid knob
    c.hline(12, 15, 7, wh[5])
    c.line(10, 9, 9, 8, wh[6])  # spout
    c.vline(16, 8, 10, wh[4])   # handle
    # Two delicate porcelain teacups on saucers
    for cx_cup, cy_cup in ((19, 10), (21, 12)):
        c.hline(cx_cup - 1, cx_cup + 1, cy_cup + 1, wh[5])
        c.hline(cx_cup - 1, cx_cup, cy_cup, wh[6])
        c.px(cx_cup, cy_cup, bl[3])

    c.outline_silhouette(dw[0], 2, 5, 29, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-sal-fpl (4x3 = 64x48, Class A)
# Grand dark-marble Victorian fireplace with carved gargoyle corbels and roaring amber flames.
# ---------------------------------------------------------------------------
def make_sal_fpl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    sn = R["stone"]
    st = R["steel"]
    dw = R["darkwood"]
    br = R["brick"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Class A 3/4 Dark-Marble Mantelpiece Top Shelf (7px parallel top slab: x=4..59, y=5..11)
    c.rect(4, 5, 59, 11, kr[3])
    c.rect(5, 6, 58, 10, kr[4])
    c.hline(4, 59, 5, sn[5])
    c.vline(4, 5, 11, sn[4])
    # Subtle pale marble veins on top slab
    c.line(12, 10, 18, 6, sn[5])
    c.line(42, 10, 49, 6, kr[5])
    # Bright 1px front mantel lip (y=12) + stepped cornice & eave shadow (y=13..14)
    c.hline(3, 60, 12, sn[6])
    c.hline(4, 59, 13, kr[2])
    c.hline(6, 57, 14, kr[0])

    # Small brass mantel clock at very back center of shelf (x=29..34, y=2..7)
    c.rect(29, 3, 34, 7, ch[5])
    c.hline(30, 33, 2, ch[6])
    c.rect(30, 4, 33, 6, wh[5])
    c.px(31, 5, kr[1])

    # Main Blackened-Marble Chimney Surround (x=6..57, y=15..40)
    c.rect(6, 15, 57, 40, kr[2])
    # Ashlar dark marble block joints
    for by in (20, 26, 32, 37):
        c.hline(6, 17, by, kr[1])
        c.hline(46, 57, by, kr[1])
        c.hline(6, 17, by + 1, kr[3])
    c.hline(17, 46, 20, kr[1])
    # Carved gothic trefoil frieze panel above firebox (x=17..46, y=15..20)
    c.rect(18, 16, 45, 19, kr[1])
    for gx in range(21, 44, 6):
        c.rect(gx, 17, gx + 3, 18, kr[3])
        c.px(gx + 1, 17, ch[5])  # gilded rosette boss

    # Left & Right Carved Stone Gargoyle Corbel Brackets (x=8..14 & x=49..55, y=15..27)
    for gx0, is_left in ((8, True), (49, False)):
        c.rect(gx0, 15, gx0 + 6, 24, sn[2])
        c.rect(gx0 + 1, 16, gx0 + 5, 22, sn[3])
        # Gargoyle horned brow, glowing/deep eyes, folded stone wings
        c.px(gx0 + 1, 15, sn[5])
        c.px(gx0 + 5, 15, sn[4])
        c.hline(gx0 + 1, gx0 + 5, 17, sn[4])
        c.px(gx0 + 2, 18, kr[0])
        c.px(gx0 + 4, 18, kr[0])
        c.hline(gx0 + 2, gx0 + 4, 20, sn[1])  # snarling maw
        c.rect(gx0 + 1, 24, gx0 + 5, 27, kr[3])
        c.vline(gx0 + (1 if is_left else 5), 16, 26, sn[4])

    # Deep Recessed Gothic Arch Firebox (x=18..45, y=22..40)
    c.rect(17, 21, 46, 40, kr[4])   # beveled stone arch trim
    c.vline(17, 21, 40, sn[4])
    c.hline(17, 46, 21, sn[5])
    c.rect(19, 23, 44, 40, dw[0])
    # Sooty warm firebrick back wall inside firebox
    for fy in range(25, 39, 3):
        c.hline(21, 42, fy, br[0])
        c.hline(24, 39, fy + 1, br[1])

    # Raised 3/4 Dark-Marble Hearthstone Slab at Floor (x=3..60, y=40..45 -> 4px top + 2px step)
    c.rect(3, 40, 60, 43, kr[3])
    c.hline(3, 60, 40, sn[4])
    c.rect(18, 40, 45, 42, kr[4])  # warm firelit reflection on hearth
    c.hline(26, 37, 41, ch[4])
    c.hline(3, 60, 44, sn[5])
    c.hline(3, 60, 45, kr[1])

    # Charred logs + wrought-iron grate & brass andirons inside firebox (y=34..39)
    c.rect(23, 36, 40, 38, dw[2])
    c.hline(24, 38, 36, og[2])  # glowing embers on logs
    for ix in range(23, 41, 3):
        c.vline(ix, 35, 39, kr[0])
    # Twin brass andiron finials
    for ax in (21, 42):
        c.vline(ax, 33, 39, ch[5])
        c.px(ax, 32, ch[7])

    c.outline_silhouette(kr[0], 2, 1, 61, 46)
    c.shadow_under(5, 61, 46, 46, sh)

    # Roaring layered amber/gold flames inside firebox (drawn crisp & vivid)
    c.poly([(24, 36), (27, 28), (31, 33), (33, 25), (36, 31), (38, 27), (40, 36)], og[2])
    c.poly([(26, 36), (28, 30), (31, 34), (33, 27), (36, 33), (38, 30), (39, 36)], og[4])
    c.poly([(28, 36), (30, 32), (33, 29), (35, 33), (37, 36)], og[5])
    c.rect(31, 33, 34, 35, wh[6])  # white-hot heart of fire
    c.px(29, 26, og[4])            # rising sparks
    c.px(35, 25, og[5])
    c.px(25, 31, rd[3])

    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-sal-mir (2x3 = 32x48, Class A, hang=True)
# Tall pointed-arch gilded parlor mirror framed with filigree bat-wing scrollwork.
# ---------------------------------------------------------------------------
def make_sal_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48 (wall-mounted hang=True: NO floor shadow!)
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    gl = R["glass"]
    tl = R["tile"]
    wh = R["white"]
    rd = R["red"]
    kr = R["kuro"]

    # Bat-wing filigree gilded crest at top of pointed Gothic arch (y=2..11, x=4..27)
    # Left & right sculpted gilded bat wings flanking central gothic spire
    c.poly([(15, 7), (9, 3), (4, 6), (6, 10), (13, 10)], ch[5])
    c.poly([(16, 7), (22, 3), (27, 6), (25, 10), (18, 10)], ch[4])
    # Scalloped bat-wing ribs & gold highlights
    c.line(14, 7, 9, 4, ch[7])
    c.line(14, 8, 6, 7, ch[6])
    c.line(17, 7, 22, 4, ch[6])
    c.line(17, 8, 25, 7, ch[5])
    # Central spire & blood-ruby cabochon jewel
    c.rect(14, 2, 17, 9, ch[6])
    c.hline(15, 16, 1, og[5])
    c.rect(15, 5, 16, 7, rd[3])
    c.px(15, 5, rd[4])

    # Tall Pointed-Arch Gilded Baroque Frame (x=5..26, y=8..42)
    c.poly([(5, 15), (15.5, 6), (26, 15), (26, 42), (5, 42)], ch[5])
    # 3D beveled frame relief (top-left bright gold leaf, right antique bronze)
    c.line(5, 15, 15, 6, ch[7])
    c.vline(5, 15, 42, ch[7])
    c.vline(6, 15, 41, og[4])
    c.vline(25, 15, 41, ch[4])
    c.vline(26, 15, 42, ch[3])
    # Filigree scroll bosses along frame sides
    for fy in (18, 25, 32, 38):
        c.px(5, fy, og[5])
        c.px(26, fy, ch[6])

    # Inner dark ebony liner + Silvered Moonlit Mirror Glass (x=8..23, y=10..40)
    c.poly([(8, 16), (15.5, 9.5), (23, 16), (23, 40), (8, 40)], dw[1])
    c.poly([(9, 16.5), (15.5, 11), (22, 16.5), (22, 39), (9, 39)], gl[2])
    # Subtle depth gradient & ghosted salon reflection inside glass
    c.rect(10, 26, 21, 39, tl[1])
    c.rect(10, 18, 21, 25, gl[2])
    # Diagonal crystal mirror sheen streaks
    c.line(10, 23, 17, 16, gl[5])
    c.line(10, 24, 18, 16, wh[6])
    c.line(11, 25, 19, 17, gl[4])
    c.line(13, 37, 21, 29, gl[4])
    c.line(14, 37, 21, 30, gl[6])
    # Tiny reflected candle chandelier sparkle inside upper glass
    c.px(15, 15, og[5])
    c.px(13, 16, ch[7])
    c.px(17, 16, ch[7])

    # Shallow 3/4 Gilded Wall-Console Sill & Corbel Bracket at Bottom (y=41..45)
    c.rect(4, 41, 27, 43, ch[6])
    c.hline(4, 27, 41, og[5])
    c.hline(4, 27, 43, ch[3])
    c.poly([(11, 44), (20, 44), (17, 46), (14, 46)], ch[4])
    c.hline(14, 17, 44, ch[6])

    # Wall-mount contour (no floor shadow!)
    c.outline_silhouette(dw[0], 2, 0, 29, 47)
    # 1px crisp right-edge wall relief shadow
    c.shadow_under(28, 28, 15, 43, kr[1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-sal-arm (2x2 = 32x32, Class B)
# High-backed oxblood-leather Victorian wingback armchair with brass studs and footstool.
# ---------------------------------------------------------------------------
def make_sal_arm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    br = R["brick"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # High arched oxblood-leather wingback backrest (x=7..24, y=2..16)
    c.chamfer_rect(7, 2, 24, 16, 2, mp[1])
    c.chamfer_rect(8, 3, 23, 15, 2, br[3])
    c.hline(10, 21, 2, br[4])
    # Deep button tufting on high back
    for bx, by in ((12, 6), (19, 6), (15, 9), (12, 12), (19, 12)):
        c.px(bx, by, mp[0])
        c.px(bx - 1, by - 1, br[5])

    # Projecting 3/4 side "wings" (x=5..9 & x=22..26, y=4..14) angling forward into armrests
    c.poly([(5, 6), (9, 3), (9, 15), (5, 14)], br[4])
    c.poly([(22, 3), (26, 6), (26, 14), (22, 15)], br[2])
    # Rolled armrests (3/4 top plane y=12..15 + scrolled front face y=15..20)
    c.rect(4, 12, 9, 15, br[4])
    c.hline(5, 8, 12, br[5])
    c.rect(5, 15, 9, 20, mp[1])
    c.rect(22, 12, 27, 15, br[3])
    c.hline(23, 26, 12, br[4])
    c.rect(22, 15, 26, 20, mp[0])
    # Gleaming brass nailhead studs lining wings & rolled arms
    for sy in range(6, 20, 3):
        c.px(6, sy, ch[6])
        c.px(25, sy, ch[5])

    # Plump 3/4 Oxblood Seat Cushion (5px visible seat plane: x=9..22, y=14..18)
    c.rect(9, 14, 22, 18, br[3])
    c.hline(10, 21, 14, br[5])
    c.hline(9, 22, 18, rd[2])
    # Walnut seat apron & chair legs (y=19..24)
    c.rect(6, 19, 25, 21, dw[1])
    c.hline(8, 23, 19, fw[2])
    c.rect(6, 21, 8, 25, dw[1])
    c.vline(7, 21, 24, wd[3])
    c.rect(23, 21, 25, 25, dw[1])
    c.vline(24, 21, 24, wd[2])

    # Matching 3/4 Tufted Oxblood Footstool in front (x=9..22, y=22..29)
    # 5px 3/4 cushion top plane (y=22..26) + walnut trim & bun feet (y=27..29)
    c.chamfer_rect(9, 22, 22, 26, 1, mp[2])
    c.rect(10, 22, 21, 25, br[4])
    c.hline(11, 20, 22, br[5])
    c.px(13, 24, mp[0])
    c.px(18, 24, mp[0])
    c.hline(9, 22, 27, dw[2])
    for sx in (10, 14, 17, 21):
        c.px(sx, 27, ch[6])
    c.rect(10, 28, 12, 29, dw[1])
    c.px(10, 28, wd[3])
    c.rect(19, 28, 21, 29, dw[1])
    c.px(19, 28, wd[2])

    c.outline_silhouette(dw[0], 3, 1, 28, 30)
    c.shadow_under(7, 27, 25, 26, sh)
    c.shadow_under(10, 24, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-sal-lmp (1x3 = 16x48, Class A)
# Slender twisted-brass Victorian standing lamp topped with fringed burgundy shade.
# ---------------------------------------------------------------------------
def make_sal_lmp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ch = R["cha"]
    og = R["orange"]
    mp = R["maple"]
    rd = R["red"]
    dw = R["darkwood"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Ornate circular 3/4 brass claw base (cx=7.5, cy=43, rx=5.2, ry=2.4)
    c.ellipse(7.5, 43.0, 5.2, 2.4, ch[3])
    c.ellipse(7.5, 42.4, 4.4, 1.9, ch[5])
    c.ellipse(7.2, 42.0, 3.0, 1.2, ch[7])
    c.px(2, 44, ch[5])
    c.px(7, 45, ch[6])
    c.px(13, 44, ch[4])

    # Slender barley-twist brass stem (x=7..8, y=17..41)
    for y in range(17, 42):
        if y % 3 == 0:
            c.px(7, y, ch[7])
            c.px(8, y, ch[4])
        elif y % 3 == 1:
            c.px(7, y, ch[5])
            c.px(8, y, ch[6])
        else:
            c.px(7, y, ch[4])
            c.px(8, y, ch[3])
    # Turned decorative brass knops along stem
    for ky in (21, 30, 38):
        c.hline(6, 9, ky, ch[6])
        c.px(6, ky, ch[7])
        c.hline(6, 9, ky + 1, ch[3])

    # Bell-shaped pleated burgundy silk lampshade (x=2..13, y=5..15)
    c.poly([(5, 5), (10, 5), (13, 14), (2, 14)], mp[2])
    # Warm inner glow transmitting through center silk panels
    c.poly([(6, 6), (9, 6), (11, 14), (4, 14)], rd[2])
    c.poly([(6, 7), (8, 7), (9, 13), (5, 13)], rd[3])
    c.vline(7, 8, 12, og[4])
    # Pleated vertical ribs
    c.line(5, 6, 3, 14, rd[3])
    c.line(10, 6, 12, 14, mp[1])
    # 3/4 Elliptical top aperture crown of lampshade (y=4..6)
    c.ellipse(7.5, 5.2, 3.0, 1.3, ch[6])
    c.ellipse(7.5, 5.2, 2.0, 0.8, og[5])
    c.px(7, 3, ch[7])  # brass finial atop harp

    # Scalloped gold-bead fringe & tassels along bottom hem (y=15..17)
    c.hline(2, 13, 15, ch[6])
    for fx in range(2, 14):
        c.px(fx, 16, ch[7] if fx % 2 == 0 else ch[4])
        if fx % 2 == 0:
            c.px(fx, 17, ch[5])
    # Warm bulb glow peeking beneath shade
    c.hline(6, 9, 16, og[5])
    c.px(7, 16, wh[6])

    c.outline_silhouette(dw[0], 0, 2, 15, 46)
    c.shadow_ellipse(8.5, 44.5, 5.6, 2.0, sh)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-sal-cbt (3x3 = 48x48, Class A)
# Arched dark-oak curio cabinet displaying antique porcelain dolls, teacups, and silver spoons.
# ---------------------------------------------------------------------------
def make_sal_cbt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    wh = R["white"]
    bl = R["blue"]
    st = R["steel"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Class A 3/4 Horizontal Top Slab (6px visible top plane: x=5..42, y=4..9)
    c.rect(5, 4, 42, 9, wd[2])
    c.rect(7, 5, 40, 8, dw[3])
    c.hline(5, 42, 4, fw[3])
    c.vline(5, 4, 9, fw[2])
    # Front cornice lip + carved gothic cresting rail (y=10..12)
    c.hline(4, 43, 10, fw[3])
    c.rect(5, 11, 42, 12, dw[2])
    c.px(23, 3, ch[6])   # tiny central brass finial on back crest
    c.px(24, 3, ch[5])
    c.hline(6, 41, 12, dw[0])

    # Main Dark-Oak Curio Body (x=6..41, y=13..42)
    c.rect(6, 13, 41, 42, dw[1])
    c.vline(7, 13, 41, wd[3])
    c.vline(40, 13, 41, wd[2])
    c.rect(23, 13, 24, 34, dw[2])  # center door stile

    # Twin Arched Glass Vitrine Doors (left: x=9..22, right: x=25..38, y=14..33)
    for bx0, bx1 in ((9, 22), (25, 38)):
        c.rect(bx0, 15, bx1, 33, gl[0])
        mx = (bx0 + bx1) // 2
        c.hline(bx0 + 2, bx1 - 2, 14, gl[0])
        c.line(bx0, 16, mx, 14, wd[3])
        c.line(mx, 14, bx1, 16, wd[2])
        # Crimson velvet backing lining inside cabinet
        c.rect(bx0 + 1, 16, bx1 - 1, 32, mp[0])
        # Interior oak shelves at y=21 & y=27
        c.hline(bx0, bx1, 21, fw[2])
        c.hline(bx0, bx1, 27, fw[2])

    # Curio Treasures on Shelf 1 (y=16..20):
    # Left: Antique Victorian porcelain bisque doll in crimson gown (x=13..18)
    c.rect(14, 18, 17, 20, rd[2])
    c.hline(13, 18, 20, rd[3])
    c.hline(15, 16, 16, wh[6])  # pale porcelain face
    c.hline(14, 17, 15, ch[5])  # golden curls
    # Right: Upright floral blue-and-white display plates (x=28..36)
    c.ellipse(30, 18.5, 2.2, 2.2, wh[6])
    c.px(30, 18, bl[3])
    c.ellipse(35, 18.8, 1.8, 1.8, wh[5])
    c.px(35, 19, bl[4])

    # Curio Treasures on Shelf 2 (y=22..26): Porcelain teacups & gold-trimmed teapot
    for tx in (12, 16, 20):
        c.hline(tx - 1, tx + 1, 26, wh[5])
        c.rect(tx - 1, 24, tx, 25, wh[6])
        c.px(tx, 24, ch[6])
    c.ellipse(31.5, 24.8, 2.5, 1.8, wh[6])
    c.px(31, 23, ch[6])
    c.hline(29, 34, 26, st[5])

    # Curio Treasures on Shelf 3 (y=28..32): Row of gleaming antique silver spoons & goblets
    for sx in (11, 14, 17, 20):
        c.vline(sx, 29, 31, st[5])
        c.px(sx, 29, wh[6])
    for gx in (28, 32, 36):
        c.vline(gx, 30, 32, st[4])
        c.hline(gx - 1, gx + 1, 29, st[6])

    # Subtle diagonal glass pane reflection streaks OVER vitrine contents + thin mullions
    for bx0, bx1 in ((9, 22), (25, 38)):
        c.line(bx0 + 1, 23, bx0 + 6, 18, gl[5])
        c.line(bx0 + 6, 32, bx0 + 11, 27, gl[4])
        c.frame(bx0, 15, bx1, 33, wd[2])
    c.px(21, 24, ch[6])  # brass door knobs
    c.px(26, 24, ch[6])

    # Lower Carved Drawer Base & Cabriole Bracket Feet (y=34..45)
    c.hline(6, 41, 34, fw[2])
    for dx0, dx1 in ((9, 22), (25, 38)):
        c.rect(dx0, 36, dx1, 40, dw[2])
        c.hline(dx0, dx1, 36, wd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 38, ch[6])
    c.hline(5, 42, 42, wd[3])
    c.rect(5, 43, 9, 45, dw[2])
    c.rect(38, 43, 42, 45, dw[2])

    c.outline_silhouette(dw[0], 3, 2, 44, 46)
    c.shadow_under(7, 44, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-sal-pok (2x2 = 32x32, Class B)
# Brass fireside companion stand with poker, tongs, shovel, and dark firewood basket.
# ---------------------------------------------------------------------------
def make_sal_pok() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # LEFT: Brass Fireside Companion Stand (x=3..13, y=4..29)
    # 3/4 Elliptical brass ash-tray base (cx=8.0, cy=27.2, rx=4.6, ry=2.2)
    c.ellipse(8.0, 27.5, 4.6, 2.2, ch[4])
    c.ellipse(8.0, 27.0, 3.8, 1.6, ch[6])
    c.px(6, 26, ch[7])
    # Central brass shaft + top cross-bar & urn finial
    c.vline(8, 6, 26, ch[6])
    c.hline(4, 12, 7, ch[6])
    c.hline(5, 11, 6, ch[7])
    c.px(8, 4, ch[7])
    c.px(8, 5, ch[5])
    # Hanging poker (x=5), tongs (x=6..7), and coal shovel (x=10..11)
    # Poker
    c.px(5, 8, ch[7])
    c.vline(5, 9, 24, kr[3])
    c.px(5, 23, kr[5])
    # Tongs
    c.px(6, 8, ch[6])
    c.vline(6, 9, 23, st[3])
    c.vline(7, 13, 23, st[2])
    # Shovel
    c.px(11, 8, ch[7])
    c.vline(11, 9, 20, kr[3])
    c.rect(10, 21, 12, 24, kr[4])
    c.vline(10, 21, 24, st[5])

    # RIGHT: Wrought-Iron & Brass Cradle Firewood Basket piled with cut logs (x=15..29, y=14..29)
    # Iron cradle legs & curved basket ribs
    c.rect(16, 26, 17, 29, kr[2])
    c.rect(26, 26, 27, 29, kr[2])
    c.rect(15, 22, 28, 26, kr[1])
    c.hline(15, 28, 25, kr[3])
    # Stacked 3/4 firewood cylinders receding top-right, with pale cut end-grain ovals in front!
    logs = [
        (18, 22, wd[2], cd[4]),
        (22, 22, dw[2], cd[5]),
        (25, 22, wd[1], ch[6]),
        (19, 19, dw[3], cd[5]),
        (23, 19, wd[2], ch[6]),
        (21, 16, wd[3], cd[6]),
    ]
    for lx, ly, bark_col, end_col in logs:
        # 3/4 receding bark cylinder toward top-right
        c.poly([(lx, ly - 1), (lx + 4, ly - 3), (lx + 5, ly - 1), (lx + 1, ly + 1)], bark_col)
        c.line(lx, ly - 1, lx + 4, ly - 3, wd[4])
        # Cut log circular face facing front-left
        c.ellipse(lx, ly, 1.6, 1.6, end_col)
        c.px(lx, ly, ch[4])  # heartwood ring

    # Front wrought-iron retaining straps & brass finials + carry handle arch
    for rx in (16, 22, 27):
        c.vline(rx, 18, 26, kr[3])
        c.px(rx, 17, ch[6])
    c.hline(18, 25, 13, kr[3])
    c.vline(17, 14, 17, kr[2])
    c.vline(26, 14, 17, kr[2])
    c.hline(20, 23, 13, ch[6])  # brass grip on basket handle

    c.outline_silhouette(kr[0], 2, 3, 30, 30)
    c.shadow_ellipse(8.5, 28.5, 5.0, 1.8, sh)
    c.shadow_under(16, 29, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-sal-end (1x2 = 16x32, Class B)
# Small carved mahogany tripod side table topped with lace doily and glowing candle.
# ---------------------------------------------------------------------------
def make_sal_end() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Turned central mahogany pedestal & 3 carved tripod cabriole legs (y=17..29)
    c.rect(6, 17, 9, 25, dw[1])
    c.vline(7, 17, 25, wd[3])
    c.hline(6, 9, 21, fw[2])
    # Left, center-front, and right tripod legs
    c.line(6, 24, 3, 28, dw[2])
    c.line(6, 25, 2, 29, wd[3])
    c.line(9, 24, 12, 28, dw[1])
    c.line(9, 25, 13, 29, dw[2])
    c.vline(7, 25, 29, wd[3])
    c.vline(8, 25, 29, dw[2])

    # Round 3/4 Mahogany Tabletop (8px tall ellipse: cx=7.5, cy=13.5, rx=6.0, ry=3.6)
    c.ellipse(7.5, 14.5, 6.0, 3.6, dw[2])
    c.ellipse(7.5, 13.5, 6.0, 3.4, wd[2])
    c.ellipse(7.2, 13.2, 5.0, 2.6, fw[2])

    # White Victorian Lace Doily draped across tabletop + front scalloped lace points
    c.ellipse(7.5, 13.2, 4.4, 2.3, cr[4])
    c.ellipse(7.5, 13.0, 3.6, 1.8, wh[5])
    for lx in (4, 6, 8, 10, 11):
        c.px(lx, 15, wh[6])
        if lx in (6, 9):
            c.px(lx, 16, cr[5])

    # Brass chamberstick saucer + pale cream candle (y=6..13)
    c.hline(6, 9, 13, ch[5])
    c.px(6, 13, ch[7])
    c.px(10, 12, ch[6])  # tiny finger-ring handle
    c.vline(7, 7, 12, cr[6])
    c.vline(8, 7, 12, cr[4])
    c.px(7, 7, wh[6])

    c.outline_silhouette(dw[0], 0, 5, 15, 30)
    c.shadow_ellipse(8.0, 29.0, 5.8, 1.8, sh)

    # Warm glowing candle flame drawn AFTER outline
    c.px(7, 6, wh[6])
    c.px(7, 5, og[5])
    c.px(8, 5, og[4])
    c.px(7, 4, og[4])
    c.px(7, 3, og[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-sal-sof", 4, 2, "Class B", make_sal_sof),
    ("gm-w01-sal-chs", 3, 2, "Class B", make_sal_chs),
    ("gm-w01-sal-tea", 2, 2, "Class B", make_sal_tea),
    ("gm-w01-sal-fpl", 4, 3, "Class A", make_sal_fpl),
    ("gm-w01-sal-mir", 2, 3, "Class A (hang)", make_sal_mir),
    ("gm-w01-sal-arm", 2, 2, "Class B", make_sal_arm),
    ("gm-w01-sal-lmp", 1, 3, "Class A", make_sal_lmp),
    ("gm-w01-sal-cbt", 3, 3, "Class A", make_sal_cbt),
    ("gm-w01-sal-pok", 2, 2, "Class B", make_sal_pok),
    ("gm-w01-sal-end", 1, 2, "Class B", make_sal_end),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Victorian Gothic Manor - Batch gm01_b02 Grand Drawing Salon (4x QA | gothic-manor.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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

    verify_against_catalog("gm01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
