#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b05.

Slug: gm01_victorian_manor_salon / Batch: gm01_b05
Title: 미술관·박제실 금장 초상화·유리 진열장·대리석 흉상·차단봉 (10)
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
# 1. gm-w01-gal-prt (3x3 = 48x48, Class A, hang=True)
# Ornate gilded baroque frame painting of a pale Victorian nobleman in crimson cloak.
# ---------------------------------------------------------------------------
def make_gal_prt() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (wall-mounted hang=True: NO floor cast shadow!)
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    kr = R["kuro"]
    nv = R["navy"]
    tl = R["tile"]
    mp = R["maple"]
    rd = R["red"]
    wh = R["white"]
    cr = R["cream"]

    # Sculpted Gilded Baroque Frame (x=5..42, y=5..44) + Top Rococo Crown Cartouche (y=2..6)
    c.rect(5, 5, 42, 44, ch[5])
    c.hline(5, 42, 5, ch[7])
    c.vline(5, 5, 44, ch[7])
    c.hline(6, 41, 6, og[4])
    c.vline(6, 6, 43, og[4])
    c.hline(5, 42, 44, ch[3])
    c.vline(42, 5, 44, ch[3])

    # Ornate Baroque Corner Acanthus Cartouches
    for cx0, cy0 in ((4, 4), (40, 4), (4, 41), (40, 41)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 3, ch[6])
        c.px(cx0, cy0, og[5])
        c.px(cx0 + 3, cy0 + 3, ch[4])
    # Top Central Baroque Crown Scroll & Ruby Cabochon (x=18..29, y=2..6)
    c.chamfer_rect(18, 3, 29, 6, 1, ch[6])
    c.hline(20, 27, 2, og[5])
    c.rect(23, 3, 24, 5, rd[3])
    c.px(23, 3, rd[4])
    # Bottom Brass Nameplate Plaque
    c.rect(19, 42, 28, 43, og[5])
    c.hline(20, 27, 43, ch[4])

    # Inner Ebony Velvet Liner & Beaded Gold Fillet (x=8..39, y=8..41)
    c.frame(8, 8, 39, 41, dw[1])
    c.frame(9, 9, 38, 40, ch[6])

    # Chiaroscuro Oil Painting Canvas (x=10..37, y=10..39)
    c.rect(10, 10, 37, 39, kr[0])
    c.rect(11, 11, 25, 28, nv[0])
    # Small Gothic Lancet Window in Upper-Left Background with Full Moon
    c.poly([(12, 15), (14.5, 12), (17, 15), (17, 22), (12, 22)], tl[2])
    c.px(14, 14, wh[6])
    c.px(15, 14, cr[5])
    c.vline(14, 12, 22, kr[1])
    c.hline(12, 17, 17, kr[1])
    # Draped burgundy velvet curtain in upper-right background of painting
    c.poly([(30, 10), (37, 10), (37, 25), (33, 20)], mp[0])
    c.line(32, 11, 35, 21, mp[1])

    # Nobleman's Sweeping High-Collared Blood-Crimson Velvet Cloak (y=21..39)
    # High flared vampire/noble gothic cloak collar behind head (y=17..23)
    c.poly([(16, 18), (20, 22), (27, 22), (31, 18), (29, 25), (18, 25)], mp[1])
    c.line(16, 18, 19, 23, rd[3])
    c.line(31, 18, 28, 23, rd[2])
    # Broad crimson cloak shoulders & draped folds
    c.poly([(12, 39), (15, 26), (23.5, 24), (32, 26), (35, 39)], mp[1])
    c.poly([(14, 39), (16, 27), (23, 25), (27, 39)], mp[2])
    c.line(16, 27, 15, 38, rd[2])
    c.line(18, 28, 17, 38, rd[3])
    c.line(29, 27, 32, 38, mp[0])

    # Dark Victorian Waistcoat, Crisp White Cravat, Ruby Stickpin & Gold Clasp Chain
    c.poly([(20, 25), (27, 25), (26, 38), (21, 38)], kr[1])
    c.poly([(22, 24), (25, 24), (24, 31), (23, 31)], wh[5])
    c.vline(23, 24, 29, wh[6])
    c.px(23, 27, rd[4])  # ruby cravat pin
    # Golden cloak chain draping across chest
    c.line(19, 27, 23, 30, ch[7])
    c.line(24, 30, 28, 27, ch[6])
    c.px(19, 27, og[5])
    c.px(28, 27, ch[7])

    # Pale Aristocratic Victorian Count Head (x=20..27, y=13..23)
    # Sculpted dark hair swept back with widow's peak
    c.rect(20, 13, 27, 17, kr[1])
    c.hline(21, 26, 12, kr[2])
    # Pale moonlit face & shadowed right cheek
    c.rect(21, 15, 26, 22, cr[5])
    c.rect(21, 15, 23, 21, wh[6])  # bright chiaroscuro left light
    c.vline(26, 15, 21, cr[3])     # cool shadow on right cheek
    c.px(23, 14, kr[1])            # widow's peak point
    # Piercing dark eyes & aristocratic brow
    c.px(22, 17, kr[1])
    c.px(25, 17, kr[1])
    c.px(23, 18, wh[6])            # sharp nose bridge
    c.hline(22, 24, 20, mp[2])     # stern thin lips
    c.hline(22, 25, 23, cr[4])     # chin & neck

    c.outline_silhouette(dw[0], 3, 1, 44, 46)
    c.shadow_under(44, 44, 6, 45, kr[1])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-gal-lnd (4x3 = 64x48, Class A, hang=True)
# Wide gilded gothic gallery frame depicting a misty moonlit mountain castle.
# ---------------------------------------------------------------------------
def make_gal_lnd() -> Canvas:
    c = Canvas(4, 3)  # 64x48 (wall-mounted hang=True: NO floor cast shadow!)
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["tile"]
    gl = R["glass"]
    fl = R["foliage"]
    wh = R["white"]
    cr = R["cream"]

    # Brass Gallery Picture-Light Mounted Above Top Center (x=26..37, y=1..5)
    c.rect(30, 1, 33, 3, ch[5])
    c.rect(26, 3, 37, 4, ch[7])
    c.hline(27, 36, 5, og[5])

    # Wide Sculpted Gilded Gothic Gallery Frame (x=3..60, y=6..43)
    c.rect(3, 6, 60, 43, ch[5])
    c.hline(3, 60, 6, ch[7])
    c.vline(3, 6, 43, ch[7])
    c.hline(4, 59, 7, og[4])
    c.hline(24, 39, 6, og[5])  # warm sheen from picture-light above
    c.hline(3, 60, 43, ch[3])
    c.vline(60, 6, 43, ch[3])
    for cx0, cy0 in ((3, 6), (58, 6), (3, 41), (58, 41)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, og[5])
    c.frame(6, 9, 57, 40, dw[1])
    c.frame(7, 10, 56, 39, ch[6])

    # Panoramic Moonlit Landscape Canvas (x=8..55, y=11..38)
    # 1) Nocturnal Prussian-Navy Sky Gradient (y=11..26)
    c.rect(8, 11, 55, 17, nv[1])
    c.rect(8, 18, 55, 23, nv[2])
    c.rect(8, 24, 55, 28, tl[2])

    # Luminous Full Moon & Halo on Upper Right (cx=45, cy=16, r=3.5)
    c.ellipse(45.0, 16.0, 5.5, 5.2, bl[2])
    c.ellipse(45.0, 16.0, 3.4, 3.4, cr[5])
    c.ellipse(44.6, 15.6, 2.4, 2.4, wh[6])
    # Drifting moonlit cloud wisps
    c.hline(37, 43, 18, tl[4])
    c.hline(47, 53, 15, tl[3])
    c.px(16, 13, wh[5])  # distant stars
    c.px(23, 12, tl[5])

    # 2) Jagged Moonlit Mountain Range (y=17..30)
    c.poly([(8, 30), (15, 20), (22, 27), (31, 18), (40, 26), (49, 21), (55, 29), (55, 31), (8, 31)], kr[2])
    # Silver moonlit ridge edges facing the moon
    c.line(15, 20, 19, 24, tl[4])
    c.line(31, 18, 36, 23, tl[5])
    c.line(49, 21, 45, 24, tl[4])

    # 3) Spired Gothic Castle Perched on Central Crag (x=25..36, y=13..26)
    c.rect(27, 18, 34, 25, kr[1])
    # Needle gothic spires & battlements
    c.vline(28, 14, 18, kr[1])
    c.px(28, 13, tl[5])
    c.rect(30, 15, 32, 24, kr[2])
    c.vline(31, 12, 15, kr[1])
    c.px(31, 12, wh[5])
    c.vline(34, 15, 19, kr[1])
    # Tiny glowing amber castle windows!
    c.px(31, 18, og[5])
    c.px(31, 20, og[4])
    c.px(28, 21, og[4])
    c.px(33, 21, og[5])

    # 4) Rolling Silver Valley Mist (y=28..31) & Dark Pine Forest Shore
    c.rect(8, 28, 55, 30, tl[3])
    c.hline(12, 48, 29, gl[5])
    c.hline(18, 40, 30, tl[4])
    for px_tree in (10, 13, 17, 47, 50, 53):
        c.poly([(px_tree, 25), (px_tree - 2, 32), (px_tree + 2, 32)], fl[0])

    # 5) Calm Dark Mountain Lake Reflecting Moonbeams in Foreground (y=32..38)
    c.rect(8, 32, 55, 38, nv[0])
    c.hline(8, 55, 32, tl[2])
    for ry, rw in ((33, 3), (35, 2), (37, 2)):
        c.hline(45 - rw, 45 + rw, ry, tl[5])
    c.px(45, 34, wh[6])
    c.px(45, 36, wh[5])
    c.px(31, 34, og[3])  # faint reflection of castle lantern

    c.outline_silhouette(dw[0], 2, 0, 61, 45)
    c.shadow_under(61, 61, 7, 44, kr[1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-gal-vit (2x3 = 32x48, Class A)
# Tall ebony museum display plinth protecting a jeweled antique goblet under crystal glass.
# ---------------------------------------------------------------------------
def make_gal_vit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    mp = R["maple"]
    rd = R["red"]
    gr = R["green"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 1) Tall Carved Ebony Museum Plinth (x=6..25, y=22..45)
    # 5px 3/4 Crimson-Velvet Display Platform Top (y=21..25)
    c.rect(6, 21, 25, 25, dw[2])
    c.rect(8, 21, 23, 24, mp[2])
    c.hline(9, 22, 21, rd[2])
    c.hline(6, 25, 25, ch[6])   # brass vitrine seating molding
    c.hline(6, 25, 26, dw[0])   # eave shadow

    # Fluted Ebony Plinth Column Body (x=7..24, y=27..41)
    c.rect(7, 27, 24, 41, dw[1])
    c.vline(8, 27, 41, wd[3])
    c.vline(23, 27, 41, wd[2])
    c.rect(10, 29, 21, 39, dw[2])
    c.frame(10, 29, 21, 39, wd[2])
    # Gilded museum plaque on front of plinth
    c.rect(13, 31, 18, 33, ch[6])
    c.hline(13, 18, 31, ch[7])
    # Stepped 3/4 Ebony Plinth Foot (y=42..45)
    c.hline(6, 25, 42, fw[2])
    c.rect(6, 43, 25, 45, dw[2])
    c.hline(5, 26, 45, dw[1])

    # 2) Crystal Glass Bell-Dome / Vitrine Case (x=8..23, y=5..24)
    # Subtle moonlit crystal tint inside dome
    c.poly([(11, 5), (20, 5), (23, 9), (23, 23), (8, 23), (8, 9)], gl[1])
    c.hline(12, 19, 5, gl[4])
    c.px(15, 4, ch[7])  # brass crystal-dome finial knob
    c.px(16, 4, ch[5])

    # 3) Jeweled Golden Crown-Rim Royal Goblet Relic Inside Vitrine (x=11..20, y=10..23)
    # Golden pedestal foot resting on crimson velvet pad
    c.ellipse(15.5, 22.0, 3.6, 1.4, ch[5])
    c.hline(13, 17, 21, ch[7])
    c.rect(15, 17, 16, 21, ch[6])
    c.px(15, 19, rd[4])  # ruby knop on stem
    # Crowned Golden Chalice Bowl Encrusted with Rubies & Emeralds (y=10..17)
    c.poly([(11, 11), (20, 11), (18, 17), (13, 17)], ch[6])
    c.poly([(11, 11), (16, 11), (15, 17), (13, 17)], ch[7])
    c.vline(13, 12, 16, og[5])
    # Crown points along golden rim!
    for px_c in (11, 13, 15, 18, 20):
        c.px(px_c, 10, og[5] if px_c <= 15 else ch[6])
    c.px(15, 9, wh[6])   # brilliant gold crown sparkle
    # Encrusted gemstones around chalice band
    c.px(13, 14, rd[4])  # blood ruby
    c.px(15, 14, gr[4])  # emerald
    c.px(18, 14, rd[3])  # ruby

    # 4) Crisp Crystal Glass Dome Outline & Specular Reflection Streaks OVER Relic!
    c.line(8, 9, 11, 5, gl[5])
    c.line(20, 5, 23, 9, gl[4])
    c.vline(8, 9, 23, gl[5])
    c.vline(23, 9, 23, gl[3])
    # Bright vertical/curved glass reflections on left & upper dome
    c.vline(9, 10, 21, wh[6])
    c.line(9, 10, 12, 6, wh[6])
    c.vline(21, 11, 21, gl[4])

    c.outline_silhouette(dw[0], 4, 3, 27, 46)
    c.shadow_under(7, 27, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-gal-bst (2x3 = 32x48, Class A)
# Pale sculpted Victorian marble bust resting atop a fluted dark-slate gallery column.
# ---------------------------------------------------------------------------
def make_gal_bst() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    sn = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # 1) Fluted Dark-Slate Gallery Column Pedestal (y=22..45, view34-guide OK ellipse cap!)
    # Stepped 3/4 elliptical slate foot (y=41..45)
    c.ellipse(15.5, 43.2, 8.2, 2.6, kr[1])
    c.ellipse(15.5, 42.4, 7.2, 2.1, kr[3])
    c.hline(10, 17, 41, sn[4])

    # Fluted cylindrical slate shaft (x=9..22, y=24..42)
    c.rect(9, 24, 22, 42, kr[2])
    for fx, fcol in ((10, sn[4]), (12, kr[4]), (14, kr[3]), (16, kr[2]), (18, kr[1]), (20, kr[1])):
        c.vline(fx, 26, 41, fcol)
    # Small brass title plaque on column shaft
    c.rect(13, 30, 18, 32, ch[5])
    c.hline(13, 17, 30, ch[7])

    # 5px Tall 3/4 Elliptical Dark-Slate Column Capital Cap (cx=15.5, cy=23.5, rx=8.0, ry=2.6)
    c.ellipse(15.5, 24.5, 8.0, 2.6, kr[2])
    c.ellipse(15.5, 23.5, 8.0, 2.5, kr[4])
    c.ellipse(15.0, 23.2, 6.2, 1.8, sn[4])
    c.hline(10, 18, 21, sn[5])

    # 2) Pale Sculpted Carrara-Marble Victorian Nobleman Bust (y=4..23)
    # Turned round marble socle foot resting on slate cap
    c.ellipse(15.5, 22.2, 4.2, 1.4, cr[3])
    c.hline(13, 17, 21, wh[5])

    # Classical Draped Marble Shoulders & Coat Lapels (x=8..23, y=14..20)
    c.poly([(8, 17), (12, 14), (19, 14), (23, 17), (20, 21), (11, 21)], cr[4])
    c.poly([(8, 17), (12, 14), (16, 14), (15, 20), (11, 20)], wh[5])
    c.line(9, 17, 13, 15, wh[6])
    # Sculpted marble cravat & lapel V-folds
    c.line(13, 15, 15, 19, cr[3])
    c.line(18, 15, 16, 19, cr[2])
    c.vline(15, 15, 18, wh[6])
    c.line(22, 17, 19, 20, cr[2])

    # Marble Neck & Classical Nobleman Head (x=12..19, y=4..14)
    c.rect(14, 12, 17, 14, cr[4])
    c.vline(14, 12, 14, wh[5])
    # Head & wavy sculpted classical hair
    c.ellipse(15.5, 8.8, 3.6, 4.2, cr[4])
    c.ellipse(14.8, 8.5, 2.5, 3.6, wh[5])
    # Sculpted wavy marble curls around crown & temples
    for hx, hy in ((12, 6), (13, 5), (15, 4), (17, 5), (19, 6), (12, 8), (19, 8)):
        c.px(hx, hy, wh[6] if hx <= 15 else cr[3])
    # Subtle marble facial features (brow shadow, straight nose highlight, chin)
    c.px(14, 8, cr[2])
    c.px(17, 8, cr[2])
    c.vline(15, 8, 10, wh[6])
    c.hline(14, 16, 11, cr[3])
    c.vline(18, 7, 11, cr[2])  # cool moonlit shadow on right cheek

    c.outline_silhouette(kr[0], 6, 3, 25, 46)
    c.shadow_ellipse(16.5, 44.2, 8.8, 2.4, sh)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-gal-eas (2x3 = 32x48, Class A)
# Mahogany studio easel displaying a dramatic half-painted gothic portrait with palette.
# ---------------------------------------------------------------------------
def make_gal_eas() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cr = R["cream"]
    wh = R["white"]
    nv = R["navy"]
    mp = R["maple"]
    rd = R["red"]
    bl = R["blue"]
    og = R["orange"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Rear Tripod Support Leg Extending Back-Right for True 3/4 Footprint (y=24..41)
    c.line(16, 22, 25, 41, dw[1])
    c.line(15, 22, 24, 41, dw[2])
    # Lower H-frame cross brace between front legs
    c.hline(9, 21, 36, dw[2])

    # Central Mahogany Ratchet Mast (x=14..16, y=2..39)
    c.rect(14, 2, 16, 39, dw[1])
    c.vline(14, 2, 38, wd[3])
    c.px(15, 3, ch[6])

    # Splayed Front Mahogany A-Frame Legs (left down to x=6,y=45; right down to x=23,y=45)
    c.line(13, 6, 6, 44, fw[3])
    c.line(14, 6, 7, 45, wd[2])
    c.line(17, 6, 24, 44, wd[2])
    c.line(16, 6, 23, 45, dw[1])

    # Stretched Portrait Canvas Seated on Easel (x=7..23, y=7..27)
    # 2px 3/4 left & top stretched-linen canvas thickness edge!
    c.rect(7, 7, 23, 27, cr[5])
    c.vline(7, 7, 27, wh[6])
    c.hline(7, 23, 7, wh[6])
    # Raw primed cream linen canvas surface (x=9..23, y=8..27)
    c.rect(9, 8, 23, 27, cd[6])

    # Dramatic HALF-PAINTED Gothic Oil Portrait (upper-left & mid painted, lower-right raw charcoal sketch!)
    # Painted nocturnal background in upper half & left
    c.poly([(9, 8), (23, 8), (23, 17), (15, 27), (9, 27)], nv[1])
    # Painted pale gothic lady/lord bust & crimson drapery on left/upper canvas
    c.poly([(10, 27), (13, 19), (17, 19), (15, 27)], mp[2])
    c.line(13, 20, 12, 26, rd[3])
    # Painted head
    c.rect(14, 12, 18, 17, cr[5])
    c.rect(14, 11, 18, 13, dw[0])  # dark hair
    c.px(15, 14, dw[0])
    c.px(17, 14, dw[0])
    c.px(16, 16, rd[3])
    # Unfinished Charcoal Underdrawing Lines on Raw Cream Right Corner (x=16..22, y=18..26)
    c.line(17, 19, 21, 25, wd[3])
    c.line(16, 22, 20, 22, wd[4])
    c.px(19, 18, mp[3])  # brush dab transition

    # Top Wooden Canvas Clamp Block (x=13..17, y=5..7)
    c.rect(13, 5, 17, 7, wd[3])
    c.hline(13, 17, 5, fw[3])
    c.px(15, 6, ch[6])

    # Deep 3/4 Horizontal Mahogany Canvas Shelf Tray (x=4..26, y=27..30)
    c.rect(4, 27, 26, 30, dw[2])
    c.hline(4, 26, 27, fw[3])
    c.hline(4, 26, 28, wd[3])

    # Wooden Oval Artist's Palette with Colorful Oil Paint Dabs + Twin Brushes on Right of Tray!
    c.ellipse(21.5, 28.5, 4.5, 2.0, fw[3])
    c.px(24, 29, dw[0])   # thumb hole
    c.px(19, 28, rd[4])   # crimson dab
    c.px(21, 27, bl[4])   # ultramarine dab
    c.px(22, 28, og[5])   # yellow-ochre dab
    c.px(20, 29, wh[6])   # titanium white dab
    # Two fine paintbrushes extending diagonally top-right from tray
    c.line(17, 29, 22, 23, wd[4])
    c.px(22, 23, rd[3])   # crimson-loaded brush tip!
    c.line(18, 30, 24, 25, fw[2])
    c.px(24, 25, wh[6])

    c.outline_silhouette(dw[0], 3, 1, 28, 46)
    c.shadow_under(7, 26, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-gal-st1 (3x2 = 48x32, Class B)
# Row of three polished brass gallery stanchions linked by draped crimson velvet ropes.
# ---------------------------------------------------------------------------
def make_gal_st1() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    og = R["orange"]
    mp = R["maple"]
    rd = R["red"]
    wh = R["white"]
    dw = R["darkwood"]
    sh = R["asphalt"][0]

    posts_x = [8, 24, 40]

    # 1) Draped Catenary Crimson Velvet Ropes Between Post 1->2 and Post 2->3 (drawn before posts overlap)
    for px0, px1 in ((8, 24), (24, 40)):
        span = px1 - px0
        for x in range(px0 + 1, px1):
            t = (x - px0) / span
            # Parabolic catenary sag: 11 at hooks down to 19 at midpoint
            ry = int(round(11 + 8.0 * 4.0 * t * (1.0 - t)))
            c.px(x, ry - 1, rd[3])  # plush top sheen
            c.px(x, ry, rd[2])      # crimson velvet core
            c.px(x, ry + 1, mp[1])  # deep underside velvet shade
        # Golden snap-hook ferrules at rope ends
        c.rect(px0 + 1, 11, px0 + 2, 12, ch[7])
        c.rect(px1 - 2, 11, px1 - 1, 12, ch[6])

    # 2) Three Polished Brass Gallery Stanchions with 3/4 Domed Circular Bases & Urn Finials
    for px_c in posts_x:
        # 5px tall 3/4 elliptical domed brass base (cy=26.5, rx=4.4, ry=2.2)
        c.ellipse(px_c, 27.0, 4.4, 2.2, ch[4])
        c.ellipse(px_c, 26.4, 3.8, 1.8, ch[6])
        c.ellipse(px_c - 0.6, 26.0, 2.2, 1.0, ch[7])
        c.px(px_c - 1, 26, wh[6])

        # Turned cylindrical brass post (y=8..25)
        c.rect(px_c - 1, 8, px_c + 1, 25, ch[5])
        c.vline(px_c - 1, 8, 25, ch[7])
        c.vline(px_c + 1, 8, 25, ch[4])
        # Collar ring for velvet rope hooks at y=10..11
        c.hline(px_c - 2, px_c + 2, 10, ch[7])
        c.hline(px_c - 2, px_c + 2, 11, ch[5])

        # Crowned spherical brass ball finial at top (y=5..7)
        c.ellipse(px_c, 6.2, 1.8, 1.8, ch[6])
        c.px(px_c - 1, 5, og[5])
        c.px(px_c, 5, wh[6])

    c.outline_silhouette(dw[0], 2, 3, 46, 30)
    for px_c in posts_x:
        c.shadow_ellipse(px_c + 0.8, 28.2, 4.8, 1.8, sh)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-gal-bnc (3x2 = 48x32, Class B)
# Double-sided tufted burgundy velvet gallery bench on carved dark claw legs.
# ---------------------------------------------------------------------------
def make_gal_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ak = R["aka"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Recessed back legs (3/4 depth)
    for lx in (9, 24, 38):
        c.rect(lx, 23, lx + 1, 26, dw[0])

    # Rear-side visible seat edge behind central bolster (y=9..12, x=5..42)
    c.chamfer_rect(5, 9, 42, 13, 1, mp[1])
    c.hline(7, 40, 9, ak[4])

    # Double-Sided Central Padded Bolster Backrest Divider Running Lengthwise (x=5..42, y=7..13)
    c.chamfer_rect(6, 7, 41, 13, 1, mp[2])
    c.rect(7, 7, 40, 10, rd[2])
    c.hline(8, 39, 7, rd[3])
    for bx in range(11, 38, 6):
        c.px(bx, 9, mp[0])
        c.px(bx - 1, 8, rd[4])
    # Carved walnut scroll end-caps & brass rosettes on ends of bolster (x=5..7 & x=40..42)
    for ex in (5, 40):
        c.rect(ex, 8, ex + 2, 13, dw[2])
        c.px(ex + 1, 10, ch[6])

    # Deep 3/4 Front-Facing Tufted Burgundy Velvet Seat Cushion Plane (8px deep: x=4..43, y=13..20)
    c.chamfer_rect(4, 13, 43, 20, 1, mp[2])
    c.rect(6, 13, 41, 18, rd[2])
    c.hline(6, 41, 13, ak[4])
    # Diamond tufting dimples across seat cushion
    for tx in range(9, 40, 6):
        c.px(tx, 16, mp[0])
        c.px(tx - 1, 15, rd[3])
        c.px(tx + 1, 15, rd[3])
    # Plump front velvet piping (y=20)
    c.hline(5, 42, 20, rd[3])

    # Carved Dark-Walnut Gothic Apron with Brass Nailheads + 3 Carved Claw Legs (y=21..29)
    c.rect(4, 21, 43, 23, dw[1])
    c.hline(5, 42, 21, fw[2])
    for sx in range(7, 42, 4):
        c.px(sx, 22, ch[6])

    for lx in (5, 22, 39):
        c.rect(lx, 24, lx + 3, 28, dw[1])
        c.vline(lx + 1, 24, 27, wd[3])
        c.hline(lx, lx + 3, 28, dw[2])
        c.px(lx + 1, 29, fw[2])  # carved claw foot

    c.outline_silhouette(dw[0], 3, 6, 44, 30)
    c.shadow_under(6, 43, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-gal-tax (2x3 = 32x48, Class A)
# Bell-jar Victorian taxidermy display showcasing a perched raven on a mossy branch.
# ---------------------------------------------------------------------------
def make_gal_tax() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    ms = R["moss"]
    kr = R["kuro"]
    nv = R["navy"]
    rd = R["red"]
    ch = R["cha"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 1) Carved Mahogany Pedestal Plinth (x=6..25, y=26..45)
    # 5px 3/4 Elliptical Wooden Bell-Jar Base & Mossy Turf Mound (cx=15.5, cy=25.5, rx=8.5, ry=2.8)
    c.ellipse(15.5, 26.2, 8.8, 2.8, dw[2])
    c.ellipse(15.5, 25.4, 8.2, 2.4, wd[3])
    c.ellipse(15.5, 25.0, 6.8, 1.9, ms[2])
    c.hline(12, 18, 24, ms[4])

    # Carved Mahogany Pedestal Stand Below Bell-Jar (y=28..45)
    c.rect(8, 28, 23, 41, dw[1])
    c.vline(9, 28, 41, wd[3])
    c.vline(22, 28, 41, wd[2])
    c.rect(11, 30, 20, 39, dw[2])
    c.rect(13, 32, 18, 34, ch[6])  # brass specimen tag ("CORVUS")
    c.hline(13, 17, 32, ch[7])
    c.hline(7, 24, 42, fw[2])
    c.rect(7, 43, 24, 45, dw[2])

    # 2) Tall Domed Crystal Bell-Jar Interior Tint (x=8..23, y=4..25)
    c.ellipse(15.5, 10.0, 7.5, 6.0, gl[1])
    c.rect(8, 10, 23, 24, gl[1])

    # 3) Gnarled Mossy Branch & Perched Taxidermy Black Raven Inside Bell-Jar!
    # Gnarled deadwood branch rising from bottom-left (12,24) to mid-right (21,17)
    c.line(12, 24, 15, 19, wd[2])
    c.line(13, 24, 16, 19, wd[3])
    c.line(15, 19, 21, 18, wd[3])
    c.line(15, 20, 21, 19, dw[2])
    c.line(14, 20, 10, 18, wd[2])  # side twig
    # Tufts of pale green lichen/moss on branch
    c.px(12, 22, ms[4])
    c.px(17, 18, ms[5])
    c.px(20, 18, ms[4])

    # Perched Victorian Raven in 3/4 Profile (x=11..21, y=9..22)
    # Tail feathers angled down-right (x=18..21, y=18..22)
    c.poly([(17, 17), (19, 17), (21, 22), (19, 22)], kr[1])
    # Plump raven body & iridescent Prussian-blue folded wing (x=12..18, y=12..18)
    c.ellipse(15.5, 15.2, 3.2, 3.4, kr[1])
    c.poly([(14, 13), (18, 14), (19, 18), (15, 17)], nv[1])
    c.line(14, 13, 18, 16, nv[3])  # glossy blue-black feather sheen
    c.line(13, 14, 15, 17, kr[3])
    # Claws gripping branch
    c.px(15, 19, ch[5])
    c.px(16, 19, ch[5])
    # Raven head, puffed throat hackles, sharp hooked beak pointing left, & glinting ruby eye!
    c.ellipse(13.5, 11.0, 2.2, 2.0, kr[1])
    c.hline(13, 15, 9, kr[3])
    c.hline(10, 12, 11, kr[4])      # sharp upper beak
    c.px(11, 12, kr[2])            # lower beak
    c.px(13, 10, rd[4])            # eerie ruby glass taxidermy eye!

    # 4) Bell-Jar Crystal Rim & Curved Specular Highlights OVER Raven
    c.ellipse_ring(15.5, 10.0, 7.5, 6.0, gl[4], steps=48)
    c.vline(8, 10, 24, gl[5])
    c.vline(23, 10, 24, gl[3])
    # Curved glass highlight arc on upper-left of bell jar
    c.line(9, 12, 12, 6, wh[6])
    c.vline(9, 12, 22, wh[6])
    c.vline(21, 12, 22, gl[4])

    c.outline_silhouette(dw[0], 5, 3, 26, 46)
    c.shadow_ellipse(16.5, 44.5, 9.2, 2.2, sh)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-gal-arm (2x3 = 32x48, Class A)
# Museum plinth showcasing fluted blackened plate armor holding a silver-hilted rapier.
# ---------------------------------------------------------------------------
def make_gal_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    dw = R["darkwood"]
    sh = R["asphalt"][0]

    # 1) Stepped 3/4 Dark-Stone & Crimson-Velvet Museum Plinth at Bottom (x=6..25, y=38..45)
    c.chamfer_rect(6, 38, 25, 41, 1, kr[3])
    c.rect(8, 38, 23, 40, mp[2])   # crimson velvet top inlay under armor boots
    c.hline(9, 22, 38, rd[2])
    c.hline(6, 25, 41, st[4])      # bright front plinth edge
    c.rect(6, 42, 25, 45, kr[2])
    c.rect(13, 43, 18, 44, ch[6])  # brass museum plaque

    # 2) Articulated Blackened-Steel Greaves, Poleyns & Sabatons (y=29..40)
    for lx in (11, 18):
        c.rect(lx, 29, lx + 2, 39, kr[2])
        c.vline(lx, 29, 39, st[4])
        c.hline(lx, lx + 2, 33, st[5])  # knee poleyn plate
        c.rect(lx - 1 if lx == 11 else lx, 39, lx + 2 if lx == 11 else lx + 3, 40, kr[3])

    # Crimson Velvet Arming Skirt & Fluted Steel Tassets (y=24..29)
    c.rect(10, 25, 21, 29, mp[1])
    for tx0 in (10, 17):
        c.rect(tx0, 24, tx0 + 3, 28, kr[3])
        c.hline(tx0, tx0 + 3, 26, kr[1])
        c.vline(tx0, 24, 28, st[4])
        c.px(tx0 + 2, 25, ch[6])  # gilded rivet

    # 3) Fluted 16th-Century Gothic Cuirass & Layered Pauldrons (y=13..24)
    # Left & right articulated shoulder pauldrons + upper cannons
    c.poly([(7, 15), (11, 13), (11, 21), (7, 22)], kr[3])
    c.line(7, 15, 11, 13, st[5])
    c.hline(7, 10, 18, kr[1])
    c.poly([(20, 13), (24, 15), (24, 22), (20, 21)], kr[2])
    c.line(20, 13, 24, 15, st[4])
    c.hline(21, 24, 18, kr[1])

    # Fluted Blackened Breastplate with Gilded Trim (x=11..20, y=13..23)
    c.poly([(11, 13), (20, 13), (19, 23), (12, 23)], kr[2])
    c.poly([(11, 13), (16, 13), (15, 23), (12, 23)], kr[4])
    c.vline(15, 14, 23, st[6])   # central Gothic breastplate ridge gleam!
    c.line(12, 15, 14, 21, st[4])
    c.line(19, 15, 17, 21, kr[1])
    c.hline(12, 19, 13, ch[6])   # gilded gorget collar rim
    c.hline(12, 19, 23, ch[6])   # gilded waist fauld

    # 4) Visored Gothic Armet Helmet & Sweeping Crimson Plume (y=3..12)
    # Crimson ostrich plume curving from crown toward upper-right (x=15..22, y=3..8)
    c.poly([(15, 5), (19, 3), (22, 6), (19, 8)], mp[2])
    c.line(16, 4, 20, 4, rd[3])
    c.px(18, 3, rd[4])
    # Pointed steel helmet dome & beak visor
    c.ellipse(15.5, 8.5, 3.5, 3.6, kr[3])
    c.ellipse(14.8, 8.0, 2.2, 2.6, st[5])
    c.px(14, 6, wh[6])
    c.hline(12, 19, 9, dw[0])    # menacing dark eye-slit visor!
    c.hline(13, 18, 10, st[5])   # pointed bellows visor ridge
    c.px(15, 11, ch[6])          # brass chin rivet

    # 5) Clasped Gauntlets Resting on Upright Silver-Hilted Rapier (x=13..18, y=21..40)
    # Silver swept-hilt basket guard & pommel (y=21..25)
    c.px(15, 20, wh[6])          # silver pommel
    c.hline(13, 18, 24, st[6])   # cross-quillons
    c.ellipse_ring(15.5, 23.0, 2.0, 1.4, wh[6], steps=16)  # swept silver basket hilt
    # Clasped steel gauntlets gripping hilt
    c.rect(14, 21, 17, 23, kr[4])
    c.px(14, 21, st[6])
    # Mirror-bright slender silver rapier blade descending vertically to plinth pad (y=25..39)
    c.vline(15, 25, 39, wh[6])
    c.vline(16, 25, 39, st[4])

    c.outline_silhouette(kr[0], 4, 2, 27, 46)
    c.shadow_under(7, 27, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-gal-urn (2x3 = 32x48, Class A)
# Tall crimson-and-gold enameled gallery urn standing atop a carved mahogany pedestal.
# ---------------------------------------------------------------------------
def make_gal_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 1) Carved Mahogany Gallery Pedestal (x=7..24, y=27..45)
    # 5px 3/4 Horizontal Mahogany Capital Top Plane (y=26..30)
    c.rect(7, 26, 24, 30, wd[2])
    c.rect(8, 27, 23, 29, dw[3])
    c.hline(7, 24, 26, fw[3])
    c.vline(7, 26, 30, fw[2])
    c.hline(6, 25, 31, fw[3])   # bright front cornice lip
    c.hline(8, 23, 32, dw[0])   # eave shadow

    # Carved Pedestal Shaft & Gilded Rosette Medallion (y=33..45)
    c.rect(8, 33, 23, 42, dw[1])
    c.vline(9, 33, 42, wd[3])
    c.rect(11, 34, 20, 41, dw[2])
    c.frame(11, 34, 20, 41, wd[2])
    c.rect(15, 37, 16, 38, ch[6])
    c.px(15, 37, ch[7])
    c.hline(7, 24, 43, fw[2])
    c.rect(7, 44, 24, 45, dw[2])

    # 2) Tall Crimson-and-Gold Enameled Porcelain Amphora Urn (y=3..28)
    # Gilded bronze socle foot & fluted stem resting on pedestal top (y=22..28)
    c.ellipse(15.5, 27.5, 4.5, 1.6, ch[5])
    c.hline(13, 17, 27, ch[7])
    c.rect(14, 22, 17, 26, ch[6])
    c.vline(15, 22, 26, ch[7])

    # Twin High-Arching Gilded Swan-Neck Scroll Handles (left x=7..10, right x=21..24, y=8..18)
    c.line(10, 12, 8, 8, ch[7])
    c.vline(7, 9, 14, ch[7])
    c.line(7, 14, 10, 18, ch[6])
    c.line(21, 12, 23, 8, ch[6])
    c.vline(24, 9, 14, ch[5])
    c.line(24, 14, 21, 18, ch[4])

    # Glossy Blood-Crimson Enameled Porcelain Ovoid Body (cx=15.5, cy=15.5, rx=6.2, ry=6.5)
    c.ellipse(15.5, 15.5, 6.2, 6.5, mp[1])
    c.ellipse(14.5, 15.0, 4.6, 5.5, mp[2])
    c.ellipse(13.5, 14.0, 2.8, 3.8, rd[2])
    # Glossy porcelain enamel specular streak on upper-left shoulder
    c.vline(12, 11, 13, pk[4])
    c.px(12, 11, wh[6])

    # Gilded Classical Decorative Frieze Band & Cameo Medallion Around Belly (y=14..17)
    c.rect(10, 14, 21, 17, ch[5])
    c.hline(10, 21, 14, ch[7])
    c.hline(10, 21, 17, ch[4])
    for gx in range(11, 21, 2):
        c.px(gx, 15, og[5])
    # Central oval crimson-and-ivory cameo medallion
    c.ellipse(15.5, 15.5, 2.2, 1.8, rd[3])
    c.px(15, 15, wh[6])
    c.px(15, 16, wh[5])

    # Flared Neck, 3/4 Elliptical Gilded Rim & Domed Finial Lid at Top (y=3..10)
    c.rect(13, 8, 18, 10, mp[2])
    c.vline(14, 8, 10, rd[3])
    c.ellipse(15.5, 7.8, 4.4, 1.6, ch[6])
    c.hline(12, 17, 7, ch[7])
    # Domed crimson-and-gold lid + pointed gold spire finial
    c.ellipse(15.5, 6.5, 3.0, 1.4, rd[2])
    c.px(14, 6, rd[4])
    c.vline(15, 3, 5, ch[7])
    c.px(16, 5, ch[5])
    c.px(15, 3, og[5])

    c.outline_silhouette(dw[0], 5, 2, 26, 46)
    c.shadow_under(8, 26, 45, 46, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-gal-prt", 3, 3, "Class A (hang)", make_gal_prt),
    ("gm-w01-gal-lnd", 4, 3, "Class A (hang)", make_gal_lnd),
    ("gm-w01-gal-vit", 2, 3, "Class A", make_gal_vit),
    ("gm-w01-gal-bst", 2, 3, "Class A", make_gal_bst),
    ("gm-w01-gal-eas", 2, 3, "Class A", make_gal_eas),
    ("gm-w01-gal-st1", 3, 2, "Class B", make_gal_st1),
    ("gm-w01-gal-bnc", 3, 2, "Class B", make_gal_bnc),
    ("gm-w01-gal-tax", 2, 3, "Class A", make_gal_tax),
    ("gm-w01-gal-arm", 2, 3, "Class A", make_gal_arm),
    ("gm-w01-gal-urn", 2, 3, "Class A", make_gal_urn),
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
        "GM01 Victorian Gothic Manor - Batch gm01_b05 Portrait Gallery & Curio Hall (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
