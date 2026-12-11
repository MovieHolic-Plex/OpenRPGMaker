#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b09.

Slug: gm01_victorian_manor_salon / Batch: gm01_b09
Title: 저택 복도·갑옷·괘종시계·은샹들리에 스탠드·붉은 카펫 (10)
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
# 1. gm-w01-hal-clk (2x4 = 32x64, Class A)
# Tall spire-topped ebony grandfather clock featuring golden moon-phase dial and brass pendulum.
# ---------------------------------------------------------------------------
def make_hal_clk() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    cr = R["cream"]
    gl = R["glass"]

    # 5px deep 3/4 ebony hood roof plane (x=6..25, y=6..10) + gothic spire crown & corner pinnacles
    c.rect(6, 6, 25, 10, kr[2])
    c.hline(6, 25, 6, kr[4])
    c.hline(6, 25, 10, dw[4])  # front cornice edge
    c.hline(6, 25, 11, kr[0])  # eave shadow

    # Corner ebony pinnacles & central gothic spire + brass finial (y=2..8)
    c.rect(7, 4, 8, 7, kr[3])
    c.px(7, 3, ch[6])
    c.rect(23, 4, 24, 7, kr[2])
    c.px(24, 3, ch[5])
    c.poly([(12, 7), (19, 7), (16, 3), (15, 3)], kr[3])
    c.vline(15, 2, 4, ch[7])
    c.px(16, 3, og[4])

    # Upper clock hood case (x=7..24, y=12..27)
    c.rect(7, 12, 24, 27, kr[1])
    c.vline(7, 12, 27, kr[3])
    c.vline(8, 13, 26, ch[5])   # gilded hood colonnette left
    c.vline(23, 13, 26, ch[4])  # gilded hood colonnette right

    # Moon-phase cobalt lunette arch (x=11..20, y=13..16)
    c.rect(11, 13, 20, 16, nv[1])
    c.hline(12, 19, 13, nv[2])
    # Golden crescent moon & tiny silver star
    c.px(14, 14, og[5])
    c.px(13, 15, og[4])
    c.px(14, 15, ch[7])
    c.px(18, 14, cr[6])

    # Square brass & cream Roman clock dial (x=10..21, y=17..25)
    c.rect(10, 17, 21, 25, ch[5])  # brass spandrel plate
    c.ellipse(15.5, 21.0, 4.5, 3.8, cr[5])  # silvered cream chapter ring
    c.ellipse(15.5, 21.0, 2.2, 1.8, ch[6])  # ornate gilded center rose
    # Cardinal Roman markers & dark steel hands (10:10)
    for mx, my in ((15, 18), (15, 24), (12, 21), (19, 21)):
        c.px(mx, my, kr[1])
    c.line(15, 21, 13, 19, kr[0])
    c.line(16, 21, 18, 19, kr[0])

    # Hood lower molding (y=27..28)
    c.rect(6, 27, 25, 28, dw[3])
    c.hline(6, 25, 27, kr[4])

    # Slender waist pendulum trunk (x=8..23, y=29..51)
    c.rect(8, 29, 23, 51, kr[1])
    c.vline(8, 29, 51, kr[3])
    c.vline(23, 29, 51, dw[0])
    # Gothic pointed-arch glass pendulum window (x=11..20, y=31..49)
    c.frame(10, 31, 21, 49, dw[3])
    c.rect(11, 32, 20, 48, gl[0])
    # Twin hanging brass cylinder weights inside upper window
    c.rect(12, 33, 13, 39, ch[5])
    c.vline(12, 33, 39, ch[7])
    c.rect(18, 35, 19, 41, ch[4])
    c.vline(18, 35, 41, ch[6])
    # Brass pendulum rod & gleaming golden bob disc (cx=15.5, cy=44.5)
    c.vline(15, 32, 43, ch[6])
    c.ellipse(15.5, 44.5, 2.6, 2.6, og[4])
    c.ellipse(15.0, 44.0, 1.4, 1.4, ch[7])
    # Subtle glass diagonal reflection
    c.line(11, 37, 14, 34, gl[4])

    # Stepped ebony base plinth (x=6..25, y=51..61) with 3px 3/4 waist-to-base ledge
    c.rect(6, 51, 25, 53, kr[3])
    c.hline(6, 25, 51, kr[4])
    c.rect(7, 54, 24, 59, kr[1])
    c.frame(9, 55, 22, 58, dw[3])
    c.hline(14, 17, 56, ch[5])  # gilded gothic base motif
    # Bracket feet (y=59..61)
    c.rect(6, 59, 25, 60, kr[2])
    c.rect(6, 60, 10, 61, kr[1])
    c.rect(21, 60, 25, 61, kr[1])

    c.outline_silhouette(kr[0], 5, 1, 26, 62)
    c.shadow_under(7, 26, 61, 62, kr[0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-hal-arm (2x3 = 32x48, Class A)
# Polished dark-steel gothic full plate armor standing guard with long halberd and crimson cape.
# ---------------------------------------------------------------------------
def make_hal_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    pv = R["pavement"]

    # Octagonal dark-slate display plinth (x=6..25, y=38..45) — 4px 3/4 top platform!
    c.chamfer_rect(6, 38, 25, 41, 2, pv[3])
    c.hline(8, 23, 38, pv[5])
    c.rect(6, 42, 25, 45, pv[1])
    c.hline(7, 24, 42, pv[2])
    c.hline(12, 19, 43, ch[5])  # brass museum plaque on plinth front

    # Crimson velvet knight's cape draping behind armor shoulders down to calves (x=8..22, y=13..37)
    c.poly([(9, 14), (21, 14), (22, 36), (8, 36)], mp[1])
    c.vline(9, 15, 36, rd[2])
    c.vline(10, 15, 36, rd[3])
    c.vline(20, 15, 36, mp[2])

    # Armored legs: cuisses, winged poleyns (knees), greaves & pointed sabatons (y=26..40)
    # Left leg (x=11..14)
    c.rect(11, 26, 14, 38, kr[2])
    c.vline(12, 26, 38, st[4])
    c.hline(11, 14, 31, st[5])  # knee poleyn
    c.rect(10, 38, 14, 40, kr[3])
    c.px(11, 39, st[5])
    # Right leg (x=16..19)
    c.rect(16, 26, 19, 38, kr[1])
    c.vline(17, 26, 38, st[3])
    c.hline(16, 19, 31, st[4])
    c.rect(16, 38, 20, 40, kr[2])
    c.px(17, 39, st[4])

    # Fluted gothic breastplate, fauld & pointed tassets (x=10..20, y=13..26)
    c.rect(11, 13, 19, 22, kr[2])
    c.vline(12, 14, 21, st[4])
    c.vline(13, 14, 20, st[6])  # bright vertical gothic breastplate ridge!
    c.vline(15, 14, 22, kr[3])
    c.vline(18, 14, 21, kr[1])
    c.hline(11, 19, 21, ch[5])  # gilded waist belt
    # Pointed gothic tassets over hips (y=22..26)
    c.rect(11, 22, 14, 25, kr[3])
    c.px(12, 23, st[5])
    c.rect(16, 22, 19, 25, kr[2])
    c.px(17, 23, st[4])

    # Layered gothic pauldrons (shoulders) & gauntlets (left x=8..11, right x=19..23, y=13..24)
    c.rect(8, 13, 11, 17, kr[3])
    c.hline(8, 11, 13, st[5])
    c.px(10, 14, ch[6])  # brass cloak clasp
    c.rect(8, 18, 10, 24, kr[2])  # left vambrace & gauntlet resting on sword/hip
    c.vline(8, 18, 23, st[4])

    c.rect(19, 13, 22, 17, kr[2])
    c.hline(19, 21, 13, st[4])
    c.px(20, 14, ch[6])
    c.rect(20, 18, 23, 22, kr[2])  # right gauntlet gripping halberd shaft!
    c.px(22, 20, st[5])

    # Pointed gothic visored sallet/armet helmet & crimson plume (x=12..18, y=5..13)
    c.poly([(13, 6), (17, 6), (18, 12), (12, 12)], kr[3])
    c.vline(13, 7, 11, st[5])
    c.px(14, 7, st[6])
    c.hline(12, 18, 9, kr[0])  # narrow dark visor slit
    c.hline(13, 17, 10, st[4])  # beaked visor ridge
    # Flowing crimson plume arching from helmet crown (x=14..19, y=3..7)
    c.poly([(14, 5), (17, 3), (19, 6), (17, 7)], rd[3])
    c.px(16, 4, rd[5])

    # Tall gothic steel halberd standing upright in right gauntlet (x=22..27, y=2..40)
    c.vline(23, 8, 40, wd[3])
    c.vline(24, 8, 40, dw[1])
    # Tall armor-piercing top spike (y=2..9)
    c.vline(23, 2, 8, st[6])
    c.vline(24, 3, 8, st[4])
    # Crescent gothic axe blade on right & rear fluke beak on left (y=8..14)
    c.poly([(24, 9), (27, 7), (27, 14), (24, 12)], st[5])
    c.vline(27, 8, 13, st[6])
    c.hline(21, 22, 10, st[4])  # rear beak
    c.rect(23, 13, 24, 15, rd[3])  # crimson halberd tassel

    c.outline_silhouette(kr[0], 5, 1, 28, 46)
    c.shadow_under(6, 26, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-hal-cnd (2x4 = 32x64, Class A)
# Towering gilded-iron hallway candelabra tree draped with sparkling glass prisms and candles.
# ---------------------------------------------------------------------------
def make_hal_cnd() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]

    # Heavy 3/4 tiered gilded-iron & slate floor base (x=7..24, y=52..61)
    c.chamfer_rect(8, 53, 23, 57, 2, kr[2])
    c.hline(10, 21, 53, st[4])
    c.rect(12, 51, 19, 54, ch[5])
    c.hline(13, 18, 51, ch[7])
    # Scrolled gilded tripod feet (y=57..61)
    c.rect(7, 58, 24, 60, kr[2])
    c.rect(6, 59, 9, 61, ch[5])
    c.px(6, 59, ch[7])
    c.rect(22, 59, 25, 61, ch[4])
    c.rect(14, 59, 17, 61, ch[6])

    # Tall fluted dark-iron & gilded central shaft (x=14..17, y=13..51)
    c.rect(15, 13, 16, 51, kr[2])
    c.vline(15, 13, 51, st[4])
    for ky in (20, 31, 41, 48):
        c.rect(14, ky, 17, ky + 2, ch[5])
        c.hline(14, 17, ky, ch[7])

    # Lower wider 5-candle scrolled gilded arm tier (x=5..26, y=24..33)
    c.hline(6, 25, 29, ch[5])
    c.line(15, 32, 7, 29, ch[6])
    c.line(16, 32, 24, 29, ch[4])
    lower_cups = (6, 11, 15, 20, 25)
    for cx in lower_cups:
        c.hline(cx - 1, cx + 1, 28, ch[6])  # brass bobeche drip-pan
        c.vline(cx, 24, 27, cr[5])          # ivory wax taper

    # Upper 3-candle crown tier + central spire candle (x=9..22, y=9..19)
    c.hline(10, 21, 16, ch[6])
    c.line(15, 19, 10, 16, ch[7])
    c.line(16, 19, 21, 16, ch[5])
    upper_cups = ((10, 15), (15, 11), (21, 15))
    for cx, cy in upper_cups:
        c.hline(cx - 1, cx + 1, cy, ch[7])
        c.vline(cx, cy - 4, cy - 1, cr[6])

    # Draping chains of sparkling cut-crystal glass prisms & teardrops!
    # Upper festoons (y=17..22)
    for px_x, py_y in ((11, 18), (12, 20), (13, 19), (18, 19), (19, 20), (20, 18)):
        c.px(px_x, py_y, gl[5])
    c.vline(10, 17, 20, wh[6])
    c.vline(21, 17, 20, gl[6])

    # Lower crystal festoons & hanging icicle prisms (y=30..37)
    for cx in lower_cups:
        c.vline(cx, 30, 34, gl[5])
        c.px(cx, 35, wh[6])
    for px_x, py_y in ((8, 31), (9, 33), (13, 32), (18, 32), (22, 33), (23, 31)):
        c.px(px_x, py_y, gl[6])

    c.outline_silhouette(kr[0], 4, 5, 27, 62)
    c.shadow_under(6, 26, 61, 62, kr[0])

    # Warm flickering amber candle flames drawn AFTER outlining!
    flame_tips = [
        (10, 9), (15, 5), (21, 9),
        (6, 22), (11, 22), (15, 22), (20, 22), (25, 22),
    ]
    for fx, fy in flame_tips:
        c.px(fx, fy, og[3])
        c.px(fx, fy + 1, og[5])

    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-hal-cns (3x2 = 48x32, Class B)
# Narrow carved dark-wood hallway console topped with twin silver candlesticks and skull bowl.
# ---------------------------------------------------------------------------
def make_hal_cns() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]

    # Back inset legs & shaped dark-mahogany lower stretcher shelf (y=20..28)
    c.rect(9, 20, 10, 26, dw[1])
    c.rect(37, 20, 38, 26, dw[1])
    c.rect(8, 24, 39, 26, dw[2])
    c.hline(8, 39, 24, wd[3])

    # 7px deep 3/4 polished black-marble slab top (x=4..43, y=10..16)
    c.rect(4, 10, 43, 16, kr[1])
    c.hline(4, 43, 10, kr[3])
    # Subtle pale silver-marble diagonal veins
    c.line(12, 11, 17, 15, kr[3])
    c.line(30, 11, 35, 15, st[3])
    c.hline(4, 43, 16, st[4])  # crisp polished black-marble front bevel

    # Carved dark-mahogany gothic arch frieze apron (x=5..42, y=17..20)
    c.rect(5, 17, 42, 20, dw[2])
    c.hline(5, 42, 17, dw[0])
    for ax in (12, 23, 34):
        c.rect(ax - 2, 18, ax + 2, 19, wd[3])
        c.px(ax, 18, ch[6])  # brass rosette

    # Fluted front legs (x=5..7 and x=40..42, y=20..29)
    c.rect(5, 20, 7, 29, dw[2])
    c.vline(5, 20, 28, wd[4])
    c.px(6, 29, ch[5])
    c.rect(40, 20, 42, 29, dw[1])
    c.vline(40, 20, 28, wd[3])
    c.px(41, 29, ch[5])

    # Props on console top:
    # Twin silver candlesticks on left (x=9..11) & right (x=36..38), y=5..14
    for sx in (10, 37):
        c.hline(sx - 1, sx + 1, 14, st[5])  # silver foot
        c.vline(sx, 10, 14, st[6])          # silver stem
        c.hline(sx - 1, sx + 1, 10, st[4])  # drip cup
        c.vline(sx, 6, 9, cr[5])            # ivory wax candle

    # Center silver pedestal bowl cradling a pale memento-mori skull & crimson rose petals (x=19..28, y=7..14)
    c.hline(21, 26, 14, st[4])
    c.poly([(19, 11), (28, 11), (26, 14), (21, 14)], st[5])
    c.hline(19, 28, 11, wh[5])
    # Scattered crimson petals inside bowl rim
    c.px(20, 10, rd[3])
    c.px(27, 10, rd[4])
    # Pale bone skull resting inside silver bowl (x=22..25, y=7..10)
    c.rect(22, 7, 25, 9, cr[5])
    c.hline(22, 24, 7, cr[6])
    c.px(22, 9, dw[0])  # left eye socket
    c.px(24, 9, dw[0])  # right eye socket
    c.hline(23, 24, 10, cr[4])  # jaw teeth

    c.outline_silhouette(dw[0], 3, 4, 44, 30)
    c.shadow_under(5, 43, 29, 30, kr[0])

    # Warm candle flames added AFTER outlining
    for fx in (10, 37):
        c.px(fx, 4, og[3])
        c.px(fx, 5, og[5])

    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-hal-crp (3x4 = 48x64, Class B, decal=true)
# Flat plush deep-crimson manor corridor runner carpet edged with ornate gold scrollwork.
# ---------------------------------------------------------------------------
def make_hal_crp() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]

    # Flat flush floor decal — NO raised vertical elevation, NO drop shadow!
    # Top & bottom golden-cream knotted fringe (y=2..3 and y=60..61)
    for fx in range(6, 42):
        col = ch[6] if fx % 2 == 0 else cr[4]
        c.vline(fx, 2, 3, col)
        c.vline(fx, 60, 61, col)

    # Outer burgundy selvedge binding & plush crimson carpet field (x=5..42, y=4..59)
    c.rect(5, 4, 42, 59, mp[0])   # soft dark burgundy selvedge (no harsh black box)
    c.rect(6, 5, 41, 58, mp[1])   # deep plush burgundy field

    # Subtle woven crimson damask pile texture across inner field (x=11..36, y=10..53)
    c.rect(11, 10, 36, 53, mp[2])
    for y in range(11, 53, 2):
        for x in range(12, 36, 4):
            offset = (y // 2) % 2 * 2
            if x + offset <= 35:
                c.px(x + offset, y, rd[2])

    # Ornate double antique-gold brocade scroll border (outer frame x=7..40, y=6..57; inner x=10..37, y=9..54)
    c.frame(7, 6, 40, 57, ch[5])
    c.frame(10, 9, 37, 54, ch[4])
    # Gold running vine scroll motifs along left/right & top/bottom border bands
    for by in range(8, 56, 3):
        c.px(8, by, ch[7] if by % 2 == 0 else og[4])
        c.px(9, by + 1, ch[5])
        c.px(39, by, ch[6] if by % 2 == 0 else og[3])
        c.px(38, by + 1, ch[5])
    for bx in range(10, 38, 3):
        c.px(bx, 7, ch[7])
        c.px(bx + 1, 8, ch[5])
        c.px(bx, 56, ch[6])
        c.px(bx + 1, 55, ch[5])

    # Four ornate gilded gothic corner rosettes
    for cx, cy in ((8, 7), (38, 7), (8, 55), (38, 55)):
        c.rect(cx, cy, cx + 1, cy + 1, ch[7])
        c.px(cx, cy, og[5])

    # Three repeating gothic diamond-fleur medallions down the runner spine (cy = 18, 31, 45)
    for cy in (18, 31, 45):
        c.poly([(23, cy - 4), (28, cy), (23, cy + 4), (19, cy)], mp[1])
        c.line(23, cy - 4, 28, cy, ch[6])
        c.line(28, cy, 23, cy + 4, ch[5])
        c.line(23, cy + 4, 19, cy, ch[5])
        c.line(19, cy, 23, cy - 4, ch[7])
        c.rect(23, cy - 1, 24, cy + 1, rd[3])
        c.px(23, cy, ch[7])

    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-hal-umb (1x2 = 16x32, Class A)
# Tall dark-glazed ceramic hallway umbrella stand holding silver-handled canes and black parasol.
# ---------------------------------------------------------------------------
def make_hal_umb() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    nv = R["navy"]
    tl = R["tile"]
    ik = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    rd = R["red"]
    fw = R["floorwood"]

    # Canes & folded black parasol rising out of stand mouth (y=3..15)
    # 1) Center-left folded black-silk Victorian parasol with carved ivory crook handle & crimson tie
    c.poly([(6, 6), (8, 6), (9, 15), (5, 15)], kr[2])
    c.vline(6, 7, 14, kr[4])
    c.hline(6, 8, 11, rd[3])  # crimson silk ribbon tie
    c.vline(7, 3, 6, wh[5])   # ivory shaft
    c.hline(5, 7, 3, wh[6])   # ivory crook handle
    c.px(5, 4, wh[4])

    # 2) Right gentleman's ebony walking stick with gleaming silver wolf/orb pommel (x=10..11, y=5..15)
    c.vline(10, 7, 15, kr[2])
    c.rect(10, 5, 11, 6, st[6])
    c.px(9, 6, st[5])

    # 3) Left mahogany cane with brass derby handle (x=3..5, y=7..15)
    c.vline(4, 8, 15, fw[3])
    c.hline(3, 5, 7, ch[7])

    # Tall cylindrical dark-cobalt glazed ceramic stand (x=3..12, y=13..28)
    c.rect(3, 15, 12, 28, nv[2])
    c.vline(4, 15, 28, tl[3])
    c.vline(5, 15, 28, tl[5])  # glossy ceramic vertical highlight!
    c.vline(11, 15, 28, nv[0])
    # Gilded gothic band near upper neck & brass foot ring
    c.hline(3, 12, 17, ch[6])
    c.px(5, 17, ch[7])
    c.hline(3, 12, 25, ch[5])
    c.ellipse(7.5, 28.0, 4.5, 1.4, ch[5])

    # 4px 3/4 ceramic ellipse mouth rim & dark interior around cane shafts (y=13..16)
    c.ellipse(7.5, 14.5, 4.8, 1.8, ch[6])
    c.ellipse(7.5, 14.5, 3.6, 1.0, ik[0])
    # Re-poke cane bases entering the dark mouth cleanly
    c.px(5, 14, fw[3])
    c.px(7, 14, kr[2])
    c.px(10, 14, kr[2])

    c.outline_silhouette(kr[0], 1, 2, 14, 30)
    c.shadow_under(3, 13, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-hal-bnr (2x4 = 32x64, Class A, hang=true)
# Long vertical burgundy velvet manor crest banner embroidered with silver bat wings.
# ---------------------------------------------------------------------------
def make_hal_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    st = R["steel"]
    wh = R["white"]
    kr = R["kuro"]

    # Brass wall boss & suspension cord triangle at top (x=7..24, y=2..7)
    c.rect(15, 2, 16, 3, ch[7])
    c.line(15, 3, 7, 7, ch[5])
    c.line(16, 3, 24, 7, ch[5])

    # Horizontal brass crossbar rod with pointed gothic spearhead finials (x=2..29, y=7..8)
    c.rect(4, 7, 27, 8, ch[6])
    c.hline(4, 27, 7, ch[7])
    # Left & right brass finials
    c.rect(2, 7, 3, 8, og[4])
    c.px(3, 6, ch[7])
    c.px(3, 9, ch[5])
    c.rect(28, 7, 29, 8, og[4])
    c.px(28, 6, ch[6])
    c.px(28, 9, ch[4])

    # Long vertical burgundy-crimson velvet banner body (x=6..25, y=9..48)
    c.rect(6, 9, 25, 48, mp[2])
    # Rich vertical velvet drape shading (left lit crimson, center deep fold, right shaded plum)
    c.rect(7, 9, 10, 48, rd[2])
    c.vline(8, 9, 48, rd[3])
    c.rect(15, 9, 16, 48, mp[1])
    c.rect(22, 9, 24, 48, mp[1])

    # Dramatic triple gothic swallowtail points at bottom (y=48..57) + swinging gold tassels (y=57..60)
    # Left point (x=6..11 -> tip at x=8, y=56)
    c.poly([(6, 48), (11, 48), (8, 56)], mp[2])
    c.line(6, 48, 8, 56, ch[6])
    c.line(11, 48, 8, 56, ch[5])
    c.vline(8, 57, 59, og[4])
    c.px(8, 57, ch[7])

    # Center longest point (x=12..19 -> tip at x=15..16, y=58)
    c.poly([(11, 48), (20, 48), (16, 58), (15, 58)], mp[2])
    c.line(11, 48, 15, 58, ch[6])
    c.line(20, 48, 16, 58, ch[5])
    c.rect(15, 59, 16, 61, og[4])
    c.hline(15, 16, 59, ch[7])

    # Right point (x=20..25 -> tip at x=23, y=56)
    c.poly([(20, 48), (25, 48), (23, 56)], mp[1])
    c.line(20, 48, 23, 56, ch[5])
    c.line(25, 48, 23, 56, ch[4])
    c.vline(23, 57, 59, og[3])
    c.px(23, 57, ch[6])

    # Gold brocade vertical side borders & top velvet sleeve loops
    c.vline(7, 9, 48, ch[6])
    c.vline(24, 9, 48, ch[5])
    for lx in range(8, 24, 4):
        c.vline(lx, 7, 9, rd[3])
    c.hline(8, 23, 12, ch[5])
    c.hline(8, 23, 45, ch[5])

    # Embroidered Silver Bat-Wings & Blood-Rose Manor Crest in center (x=9..22, y=18..39)
    # Gilded heraldic shield outline
    c.poly([(11, 20), (20, 20), (20, 31), (16, 37), (15, 37), (11, 31)], mp[0])
    c.line(11, 20, 20, 20, ch[6])
    c.line(11, 20, 11, 31, ch[6])
    c.line(20, 20, 20, 31, ch[5])
    c.line(11, 31, 15, 37, ch[6])
    c.line(20, 31, 16, 37, ch[5])

    # Spread silver bat wings sweeping outward across shield (x=9..22, y=22..29)
    # Left silver bat wing
    c.poly([(14, 26), (9, 21), (9, 27), (12, 29)], st[5])
    c.line(14, 25, 9, 21, wh[6])
    c.px(10, 27, mp[0])  # wing scallop notch
    # Right silver bat wing
    c.poly([(17, 26), (22, 21), (22, 27), (19, 29)], st[4])
    c.line(17, 25, 22, 21, st[6])
    c.px(21, 27, mp[0])

    # Blooming blood-crimson rose & silver stem at heart of crest (x=14..17, y=24..34)
    c.vline(15, 29, 34, st[5])
    c.px(14, 32, st[5])
    c.px(16, 31, st[4])
    c.rect(14, 25, 17, 28, rd[3])
    c.hline(14, 16, 25, rd[5])
    c.px(15, 26, mp[1])
    c.px(16, 27, rd[4])

    # Wall-hung outline only (NO floor shadow!)
    c.outline_silhouette(kr[0], 1, 1, 30, 62)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-hal-scn (2x2 = 32x32, Class B, hang=true)
# Forged silver wall sconce shaped like spread bat wings holding twin glowing tapers.
# ---------------------------------------------------------------------------
def make_hal_scn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    ib = R["ibushi"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    kr = R["kuro"]

    # Central forged-silver gothic shield wall backplate (x=13..18, y=12..24)
    c.poly([(13, 12), (18, 12), (18, 20), (16, 24), (15, 24), (13, 20)], st[4])
    c.vline(14, 13, 20, st[6])
    c.rect(15, 15, 16, 17, rd[3])  # crimson cabochon ruby gem
    c.px(15, 15, rd[5])

    # Spread forged-silver bat wings flanking backplate:
    # Left bat wing (x=4..12, y=10..21)
    c.poly([(12, 16), (5, 10), (4, 15), (7, 20), (12, 19)], ib[4])
    c.line(12, 15, 5, 10, st[6])  # top wing bone claw
    c.px(5, 9, wh[6])             # wing thumb claw
    c.line(12, 17, 6, 15, st[5])  # mid rib
    c.px(5, 18, kr[0])            # scalloped membrane cutout
    c.px(9, 20, kr[0])

    # Right bat wing (x=19..27, y=10..21)
    c.poly([(19, 16), (26, 10), (27, 15), (24, 20), (19, 19)], ib[3])
    c.line(19, 15, 26, 10, st[5])
    c.px(26, 9, st[6])
    c.line(19, 17, 25, 15, st[4])
    c.px(26, 18, kr[0])
    c.px(22, 20, kr[0])

    # Twin curved silver sconce arms & fluted bobeche drip-cups (x=9 and x=22, y=17..26)
    c.line(14, 22, 9, 25, st[5])
    c.line(9, 25, 9, 18, st[6])
    c.hline(7, 11, 18, st[6])
    c.hline(8, 10, 19, st[4])

    c.line(17, 22, 22, 25, st[4])
    c.line(22, 25, 22, 18, st[5])
    c.hline(20, 24, 18, st[5])
    c.hline(21, 23, 19, st[3])

    # Twin tall ivory wax taper candles with wax drip (y=9..17)
    for tx in (9, 22):
        c.rect(tx - 1, 10, tx, 17, cr[5])
        c.vline(tx - 1, 10, 17, wh[6])
        c.px(tx - 1, 18, cr[6])  # dripping wax

    # Wall-hung outline (NO floor shadow!)
    c.outline_silhouette(kr[0], 3, 7, 28, 27)

    # Twin warm amber-gold candle flames drawn AFTER outlining!
    for fx in (9, 22):
        c.px(fx - 1, 6, og[3])
        c.px(fx - 1, 7, og[4])
        c.px(fx, 7, og[3])
        c.px(fx - 1, 8, og[5])
        c.px(fx, 8, ch[7])
        c.px(fx - 1, 9, wh[6])

    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-hal-tel (1x3 = 16x48, Class A, hang=true)
# Tasseled crimson velvet servant bell-pull hanging beside a brass speaking tube.
# ---------------------------------------------------------------------------
def make_hal_tel() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]

    # Left: Ornate brass crown mount + crimson velvet embroidered servant bell-pull sash + gold tassel (x=2..6, y=2..44)
    c.rect(3, 3, 6, 5, ch[6])
    c.hline(3, 6, 3, ch[7])
    c.px(4, 2, og[4])
    # Long embroidered crimson velvet ribbon sash (x=3..6, y=6..35)
    c.rect(3, 6, 6, 35, mp[2])
    c.vline(3, 6, 35, rd[3])
    c.vline(4, 6, 35, rd[2])
    # Gold diamond brocade stitches down sash
    for sy in range(8, 35, 4):
        c.px(4, sy, ch[7])
        c.px(5, sy + 1, ch[5])
    # Brass ring & plump fringed gold bullion pull-tassel at bottom (y=36..44)
    c.hline(3, 6, 36, ch[6])
    c.rect(4, 37, 5, 38, og[4])
    c.rect(3, 39, 6, 43, ch[6])
    c.vline(3, 39, 43, ch[7])
    c.vline(5, 40, 44, og[4])
    c.px(4, 44, ch[5])

    # Right: Carved mahogany & brass Victorian wall speaking-tube intercom plaque (x=9..14, y=11..35)
    c.rect(9, 11, 13, 24, dw[2])
    c.vline(9, 11, 24, wd[4])
    # Polished brass signal gong at top of plaque (y=12..15)
    c.ellipse(11.0, 13.5, 1.8, 1.8, ch[6])
    c.px(10, 13, ch[7])
    # Flared brass speaking mouthpiece cone protruding at y=18..21
    c.rect(10, 18, 13, 21, og[4])
    c.px(11, 19, dw[0])  # speaking aperture
    c.px(10, 18, ch[7])
    # Braided flexible speaking hose looping from bottom of plaque up to hanging ear-cone on side hook (y=24..34)
    c.vline(10, 25, 32, ch[4])
    c.hline(10, 12, 33, ch[4])
    c.vline(13, 22, 32, ch[5])
    c.rect(12, 20, 14, 22, ch[7])  # hanging brass ear-trumpet on hook

    # Wall-hung outline (NO floor shadow!)
    c.outline_silhouette(kr[0], 1, 1, 15, 46)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-hal-bnc (3x2 = 48x32, Class B)
# Carved ebony gothic corridor hall bench upholstered in tufted burgundy damask.
# ---------------------------------------------------------------------------
def make_hal_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]

    # Carved gothic pointed-arch ebony backrest (x=5..42, y=3..15)
    # 3px 3/4 top crest rail + gothic spire finials at ends & center
    c.rect(5, 4, 42, 6, kr[2])
    c.hline(5, 42, 4, kr[4])
    for fx in (5, 23, 41):
        c.rect(fx, 2, fx + 1, 4, kr[3])
        c.px(fx, 2, ch[6])

    # Backrest frame with 4 recessed gothic lancet damask panels (y=7..15)
    c.rect(5, 7, 42, 15, kr[1])
    c.vline(5, 7, 15, kr[3])
    for px0 in (8, 16, 25, 33):
        c.rect(px0, 8, px0 + 5, 14, mp[1])
        c.hline(px0 + 1, px0 + 4, 7, mp[2])  # pointed arch crown
        c.px(px0 + 2, 9, rd[3])
        c.px(px0 + 3, 12, rd[2])
        c.vline(px0 - 1, 7, 14, dw[3])       # carved ebony mullion

    # Carved ebony scrolled armrests (x=4..7 and x=40..43, y=11..20)
    c.rect(4, 12, 7, 14, kr[3])
    c.hline(4, 7, 12, st[3])
    c.rect(4, 14, 6, 21, kr[2])
    c.rect(40, 12, 43, 14, kr[2])
    c.hline(40, 43, 12, kr[4])
    c.rect(41, 14, 43, 21, kr[1])

    # 6px deep 3/4 tufted burgundy-damask seat cushion (x=7..40, y=15..20)
    c.rect(7, 15, 40, 20, mp[2])
    c.hline(7, 40, 15, rd[3])
    for tx in range(10, 39, 5):
        c.px(tx, 17, mp[0])
        c.px(tx + 1, 16, rd[4])
    c.hline(7, 40, 20, rd[2])  # plush seat front edge

    # Heavy gothic carved linenfold chest-apron & stout ebony feet (x=4..43, y=21..29)
    c.rect(4, 21, 43, 26, kr[1])
    c.hline(5, 42, 21, dw[3])
    for lx in (8, 18, 28):
        c.frame(lx, 22, lx + 7, 25, kr[2])
        c.hline(lx + 2, lx + 5, 23, ch[5])  # gilded gothic strap accent
    # Turned ebony bun feet (y=26..29)
    for fx in (5, 22, 39):
        c.rect(fx, 26, fx + 3, 29, kr[2])
        c.vline(fx, 26, 28, kr[4])

    c.outline_silhouette(kr[0], 3, 1, 44, 30)
    c.shadow_under(5, 43, 29, 30, kr[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-hal-clk", 2, 4, "Class A", make_hal_clk),
    ("gm-w01-hal-arm", 2, 3, "Class A", make_hal_arm),
    ("gm-w01-hal-cnd", 2, 4, "Class A", make_hal_cnd),
    ("gm-w01-hal-cns", 3, 2, "Class B", make_hal_cns),
    ("gm-w01-hal-crp", 3, 4, "Class B (decal)", make_hal_crp),
    ("gm-w01-hal-umb", 1, 2, "Class A", make_hal_umb),
    ("gm-w01-hal-bnr", 2, 4, "Class A (hang)", make_hal_bnr),
    ("gm-w01-hal-scn", 2, 2, "Class B (hang)", make_hal_scn),
    ("gm-w01-hal-tel", 1, 3, "Class A (hang)", make_hal_tel),
    ("gm-w01-hal-bnc", 3, 2, "Class B", make_hal_bnc),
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
        "GM01 Gothic Manor Salon - Batch gm01_b09 Grand Corridor & Armor Hall (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm01_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
