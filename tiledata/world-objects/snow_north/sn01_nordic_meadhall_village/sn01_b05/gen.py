#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b05.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b05
Title: 설원 마을 선술집·꿀술 통·뿔잔·노래꾼 무대 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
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
# 1. sn-w01-tav-bar (4x2 = 64x32, Class B)
# Thick timber tavern counter lined with brass taps, pewter tankards, and dripping candles.
# ---------------------------------------------------------------------------
def make_tav_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    sl = R["steel"]
    kr = R["kuro"]
    ib = R["ibushi"]
    wh = R["white"]
    cr = R["cream"]

    # Heavy panelled spruce bar cabinet front (x=4..59, y=16..28)
    c.rect(4, 16, 59, 28, dw[1])
    # Three carved recessed knotwork panels
    for px0, px1 in ((8, 20), (25, 38), (43, 55)):
        c.rect(px0, 18, px1, 25, wd[2])
        c.hline(px0, px1, 18, dw[0])
        for kx in range(px0 + 2, px1 - 1, 3):
            c.px(kx, 21, ch[5])
            c.px(kx + 1, 22, ch[6])
    # Four iron-strapped vertical pilasters
    for vx in (4, 22, 40, 57):
        c.rect(vx, 16, vx + 2, 28, dw[2])
        c.vline(vx, 16, 27, fw[3])
        c.hline(vx, vx + 2, 19, sl[4])
        c.px(vx + 1, 19, sl[6])
    # Wrought-iron tavern footrail across lower front (y=26..27)
    c.hline(5, 58, 26, sl[5])
    c.hline(5, 58, 27, kr[2])

    # Broad overhanging 3/4 horizontal oiled oak bar counter top (x=3..60, y=7..16)
    c.chamfer_rect(3, 7, 60, 15, 1, fw[3])
    c.hline(4, 59, 7, fw[5])
    c.hline(4, 59, 11, fw[2])  # plank seam
    c.hline(4, 59, 12, fw[4])
    c.rect(3, 15, 60, 16, dw[2])
    c.hline(4, 59, 15, ch[4])

    # 1) Left: Twin carved timber draft risers with brass mead taps & pewter drip tray (x=9..18, y=3..13)
    c.rect(9, 11, 18, 13, ib[3])
    c.hline(10, 17, 12, ib[5])
    for tx in (10, 15):
        c.rect(tx, 5, tx + 2, 11, dw[2])
        c.vline(tx, 5, 11, fw[4])
        c.vline(tx + 1, 3, 5, ch[6])    # wooden tap pull handle
        c.hline(tx + 1, tx + 3, 8, og[5])  # brass tap spigot
        c.px(tx + 3, 9, og[4])

    # 2) Center: Three foaming pewter mead tankards + golden honey-mead spill (x=25..42, y=6..14)
    for mx, my in ((25, 7), (31, 8), (38, 7)):
        c.rect(mx, my + 1, mx + 3, my + 5, ib[3])
        c.vline(mx + 1, my + 1, my + 5, ib[6])
        c.vline(mx + 4, my + 2, my + 4, ib[2])  # mug handle
        c.hline(mx, mx + 3, my, wh[6])          # overflowing white mead froth
        c.px(mx, my + 1, cr[5])
    c.hline(35, 37, 13, og[4])  # amber mead puddle

    # 3) Right: Cluster of dripping beeswax tallow candles on pewter dish (x=48..55, y=4..16)
    c.ellipse(51.5, 12.5, 3.8, 1.6, ib[4])
    # Two uneven candles + wax drips down front lip
    c.rect(49, 7, 51, 12, yl[4])
    c.vline(49, 7, 12, cr[5])
    c.rect(52, 9, 54, 12, yl[3])
    c.vline(52, 9, 12, cr[4])
    c.vline(50, 13, 16, cr[5])  # dripping wax icicle over counter edge!
    # Connected flame bases
    c.px(50, 6, og[4])
    c.px(50, 5, og[5])
    c.px(53, 8, og[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 59, 29, 29, ink[1])

    # Brightest candle flame tips drawn AFTER outlining
    c.px(50, 5, yl[5])
    c.px(53, 7, yl[5])

    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-tav-keg (3x3 = 48x48, Class A)
# Stacked pair of massive iron-banded mead barrels resting on notched timber cradles.
# ---------------------------------------------------------------------------
def make_tav_keg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    sl = R["steel"]

    # Heavy notched spruce cradle frame on floor & mid-tier saddle posts (x=5..42, y=20..44)
    c.chamfer_rect(5, 39, 42, 44, 1, dw[1])
    c.chamfer_rect(6, 39, 41, 41, 1, fw[3])
    c.hline(7, 40, 39, fw[5])
    for px0 in (9, 35):
        c.rect(px0, 20, px0 + 3, 43, dw[2])
        c.vline(px0, 20, 42, fw[3])
        c.px(px0 + 1, 41, sl[5])

    # Helper to draw one massive horizontal 3/4 iron-banded oak mead barrel
    def draw_mead_cask(y_mid: int, x0: int, x1: int, ry: float) -> None:
        # Bulging horizontal oak stave cylinder
        for y in range(int(y_mid - ry), int(y_mid + ry) + 1):
            dy = (y - y_mid) / ry
            bulge = int(round(2.0 * (1.0 - dy * dy)))
            if dy < -0.45:
                col = fw[4]
            elif dy < 0.0:
                col = ch[5]
            elif dy < 0.45:
                col = wd[3]
            else:
                col = dw[1]
            c.hline(x0 - bulge, x1 + bulge, y, col)
        # Horizontal oak stave seams
        for sy_off in (-4, 0, 4):
            c.hline(x0, x1, y_mid + sy_off, dw[2])
        # Four thick riveted forged-iron barrel hoops curving vertically
        for hx in (x0 + 4, x0 + 11, x1 - 9, x1 - 2):
            for y in range(int(y_mid - ry), int(y_mid + ry) + 1):
                dy = (y - y_mid) / ry
                curve = int(round(-1.2 * (1.0 - dy * dy)))
                hcol = sl[5] if dy < -0.2 else (sl[3] if dy < 0.4 else kr[1])
                c.px(hx + curve, y, hcol)
                c.px(hx + curve + 1, y, kr[2])
            c.px(hx, y_mid - 3, sl[6])
            c.px(hx, y_mid + 3, sl[5])
        # Painted golden honey-rune emblem on front belly
        c.px(25, y_mid - 1, og[5])
        c.px(26, y_mid, og[4])
        c.px(25, y_mid + 1, ch[7])

        # 3/4 Recessed circular oak barrel head on left end + gleaming brass tap spigot!
        c.ellipse(x0, y_mid, 3.6, ry - 0.5, dw[2])
        c.ellipse(x0 + 0.5, y_mid, 2.6, ry - 1.5, wd[3])
        c.vline(x0, int(y_mid - ry + 2), int(y_mid + ry - 2), fw[4])
        # Brass bung & tap spigot sticking out left-front
        c.rect(x0 - 4, y_mid + 1, x0, y_mid + 2, ch[6])
        c.hline(x0 - 4, x0 - 1, y_mid + 1, og[5])
        c.vline(x0 - 3, y_mid - 1, y_mid + 1, og[5])  # T-valve key
        c.px(x0 - 4, y_mid + 3, yl[5])                # golden mead droplet!

    # Lower massive mead barrel (y_mid=31) & upper stacked massive mead barrel (y_mid=14)
    draw_mead_cask(31, 11, 39, 8.0)
    # Mid-tier notched timber chock saddle between lower and upper cask
    c.rect(8, 21, 39, 23, dw[2])
    c.hline(8, 39, 21, fw[4])
    draw_mead_cask(13, 12, 38, 7.5)

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 41, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-tav-tbl (2x2 = 32x32, Class B)
# Sturdy round oak table set with foaming tankards, bread loaf, and bone-in ham.
# ---------------------------------------------------------------------------
def make_tav_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    ak = R["aka"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]
    sl = R["steel"]

    # Cross-footed heavy oak pedestal & angled struts (x=7..24, y=18..28)
    c.chamfer_rect(7, 25, 24, 28, 1, dw[1])
    c.hline(8, 23, 25, fw[3])
    c.rect(13, 18, 18, 26, dw[2])
    c.rect(14, 18, 16, 25, wd[3])
    c.line(9, 25, 13, 20, wd[2])
    c.line(22, 25, 18, 20, dw[1])

    # Thick 3/4 round oak tabletop with riveted iron rim band (cx=15.5, cy=12.5, rx=12.0, ry=6.0)
    c.ellipse(15.5, 14.2, 12.0, 5.8, dw[1])  # iron/oak rim thickness
    c.ellipse(15.5, 13.5, 12.0, 5.8, sl[2])
    c.ellipse(15.5, 12.2, 11.5, 5.4, fw[3])
    c.ellipse(15.0, 11.8, 10.2, 4.5, fw[4])
    # Horizontal plank seams across round oak top
    for py in (10, 14):
        c.hline(6, 25, py, wd[2])

    # 1) Right-center: Pewter platter with glazed bone-in roast ham/mutton (x=15..25, y=9..15)
    c.ellipse(19.5, 12.5, 4.8, 2.4, ib[4])
    c.ellipse(19.0, 11.8, 3.4, 1.8, ak[4])
    c.hline(18, 20, 11, ak[6])
    c.hline(22, 24, 12, cr[6])  # protruding white ham bone!
    c.px(24, 11, cr[5])

    # 2) Front-left: Scored golden-crust bread loaf (x=7..13, y=11..15)
    c.ellipse(10.0, 13.0, 2.8, 1.8, ch[5])
    c.hline(9, 11, 12, ch[7])
    c.px(10, 13, ch[3])

    # 3) Rear-left & front-center foaming pewter mead tankards
    for mx, my in ((10, 6), (13, 12)):
        c.rect(mx, my + 1, mx + 2, my + 4, ib[3])
        c.vline(mx, my + 1, my + 4, ib[6])
        c.px(mx + 3, my + 2, ib[2])
        c.hline(mx, mx + 2, my, wh[6])  # white foam head

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 24, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-tav-hrp (2x2 = 32x32, Class B)
# Low wooden bard platform holding a carved Nordic lyre, hand drum, and lantern.
# ---------------------------------------------------------------------------
def make_tav_hrp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    sw = R["straw"]
    cr = R["cream"]
    kr = R["kuro"]
    sl = R["steel"]

    # Low 3/4 raised spruce skald stage platform (x=3..28, y=17..28)
    c.chamfer_rect(3, 17, 28, 28, 1, dw[1])
    c.chamfer_rect(4, 17, 27, 23, 1, fw[3])  # 3/4 horizontal stage deck
    c.hline(5, 26, 17, fw[5])
    c.hline(4, 27, 20, wd[2])  # stage plank seam
    # Small crimson & gold skald rug runner across center of stage
    c.rect(7, 18, 19, 23, mp[2])
    c.rect(8, 18, 18, 22, rd[3])
    c.hline(8, 18, 22, ch[6])
    # Carved front riser fascia (y=24..28)
    c.rect(4, 24, 27, 27, wd[2])
    for kx in range(6, 26, 4):
        c.px(kx, 25, ch[5])
        c.px(kx + 1, 26, ch[6])

    # 1) Left-center: Upright carved Nordic Kravik lyre / skald harp on cradle (x=7..15, y=4..21)
    # Lower carved soundbox
    c.chamfer_rect(8, 13, 14, 20, 1, ch[4])
    c.vline(8, 14, 19, ch[6])
    c.px(11, 16, dw[0])  # soundbox rosette hole
    # Twin curved lyre arms & dragon-carved crossbar yoke (y=4..13)
    c.vline(8, 5, 13, ch[6])
    c.vline(14, 5, 13, ch[4])
    c.hline(7, 15, 5, ch[6])
    c.hline(8, 14, 4, ch[7])
    c.px(7, 4, og[5])   # left brass tuning finial
    c.px(15, 4, og[4])  # right brass tuning finial
    # Taut gleaming lyre strings inside open window (x=10..12, y=6..13)
    c.vline(10, 6, 13, cr[6])
    c.vline(12, 6, 13, cr[5])

    # 2) Rear-right: Nordic rawhide frame hand-drum with painted crimson sun-spiral (x=17..23, y=11..19)
    c.ellipse(20.0, 15.0, 3.4, 3.6, wd[2])
    c.ellipse(20.2, 15.0, 2.5, 2.7, sw[5])
    c.px(20, 15, rd[3])
    c.px(20, 14, rd[4])
    c.px(21, 15, rd[3])
    c.line(16, 20, 19, 18, ch[6])  # wooden drumstick

    # 3) Front-right: Glowing wrought-iron skald lantern on stage corner (x=22..26, y=14..22)
    c.rect(22, 16, 26, 22, kr[1])
    c.hline(22, 26, 15, sl[4])
    c.px(24, 14, sl[5])
    c.rect(23, 17, 25, 20, og[4])
    c.px(24, 18, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 27, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-tav-shf (4x3 = 64x48, Class A)
# Tall timber backbar cabinet packed with wax-sealed mead jugs and horn goblets.
# ---------------------------------------------------------------------------
def make_tav_shf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    sw = R["straw"]
    cr = R["cream"]
    ib = R["ibushi"]
    gl = R["glass"]
    md = R["midori"]
    sl = R["steel"]

    # 3/4 Top cornice deck & carved Nordic frieze (x=4..59, y=3..10)
    c.chamfer_rect(4, 3, 59, 7, 1, fw[4])
    c.hline(5, 58, 3, cd[5])
    c.rect(4, 7, 59, 10, dw[2])
    c.hline(5, 58, 7, fw[3])
    for kx in range(8, 56, 4):
        c.px(kx, 8, ch[6])
        c.px(kx + 1, 9, ch[5])

    # Main tall spruce backbar carcass (x=5..58, y=10..44)
    c.rect(5, 10, 58, 44, dw[1])
    # Side pilasters & central vertical divider
    for vx in (5, 31, 56):
        c.rect(vx, 10, vx + 2, 44, dw[2])
        c.vline(vx, 10, 43, fw[3])

    # Two deep recessed upper display shelves (Shelf 1: y=11..19, Shelf 2: y=21..29)
    for sy0, sy1 in ((11, 19), (21, 29)):
        c.rect(8, sy0, 30, sy1, dw[0])
        c.rect(33, sy0, 55, sy1, dw[0])
        # Shelf timber plank below
        c.rect(6, sy1 + 1, 57, sy1 + 2, fw[3])
        c.hline(6, 57, sy1 + 2, dw[2])

    # --- Top Shelf Contents (y=12..19): Wax-sealed stoneware mead jugs & horn goblets ---
    # Left bay: 3 bulbous wax-sealed stoneware mead jugs (crimson & amber beeswax seals)
    for jx, wax_c in ((10, rd[4]), (17, og[5]), (24, rd[3])):
        c.chamfer_rect(jx, 14, jx + 4, 19, 1, cr[4])
        c.vline(jx + 1, 15, 18, cr[6])
        c.rect(jx, 17, jx + 4, 19, ch[4])  # glazed brown lower dip
        c.rect(jx + 1, 12, jx + 3, 14, wax_c)  # dripping wax seal!
        c.px(jx + 2, 15, wax_c)
    # Right bay: 3 brass-mounted curved horn goblets + green glass berry-mead bottle
    for gx in (35, 41, 47):
        c.line(gx, 14, gx + 2, 18, sw[5])
        c.line(gx + 1, 14, gx + 2, 19, ch[5])
        c.hline(gx, gx + 2, 13, og[5])  # brass goblet rim
        c.hline(gx, gx + 2, 19, ch[6])  # brass foot
    c.rect(51, 14, 54, 19, md[3])
    c.vline(52, 13, 19, md[5])
    c.px(52, 12, og[5])

    # --- Second Shelf Contents (y=22..29): Fjord glass bottles, pewter tankards & reserve jug ---
    for bx, bcol_d, bcol_l in ((10, gl[3], gl[5]), (15, gl[4], gl[6]), (20, md[3], md[5])):
        c.rect(bx, 24, bx + 3, 29, bcol_d)
        c.vline(bx + 1, 23, 29, bcol_l)
        c.px(bx + 1, 22, rd[4])  # red wax cork
    # Pewter mugs & large honey-mead flagon
    c.chamfer_rect(25, 23, 29, 29, 1, ch[5])
    c.hline(26, 28, 22, og[5])
    for mx in (35, 40, 45, 50):
        c.rect(mx, 25, mx + 3, 29, ib[3])
        c.vline(mx + 1, 25, 29, ib[6])

    # Lower closed credenza cabinet doors & center mini reserve keg niche (y=32..44)
    for dx0, dx1 in ((8, 22), (41, 55)):
        c.rect(dx0, 33, dx1, 42, wd[2])
        c.vline(dx0, 33, 42, fw[3])
        c.hline(dx0, dx0 + 4, 35, sl[4])  # iron strap hinges
        c.hline(dx0, dx0 + 4, 40, sl[4])
        c.px(dx1 - 2, 37, ch[6])
    # Center mini tapped reserve cask niche (x=25..38, y=33..42)
    c.rect(25, 33, 38, 42, dw[0])
    c.ellipse(31.5, 37.5, 5.0, 4.2, ch[4])
    c.ellipse(31.5, 37.5, 3.8, 3.2, fw[4])
    c.rect(31, 37, 32, 39, og[5])  # brass tap front-center!

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 58, 45, 45, ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-tav-sgn (2x3 = 32x48, Class A)
# Wrought-iron snow-capped hanging tavern post featuring a painted golden drinking horn.
# ---------------------------------------------------------------------------
def make_tav_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    st = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    nv = R["navy"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Granite plinth & snow drift around base of tavern post (x=3..15, y=38..45)
    c.chamfer_rect(4, 39, 13, 44, 1, st[2])
    c.hline(5, 12, 39, st[4])
    # Fresh snow drift banked against post base!
    c.ellipse(8.5, 43.0, 6.0, 2.2, cw[4])
    c.ellipse(8.0, 42.5, 4.8, 1.6, wh[6])

    # Stout vertical carved spruce signpost on left (x=6..9, y=4..41)
    c.rect(6, 5, 9, 41, wd[2])
    c.vline(6, 5, 40, fw[4])
    c.vline(7, 5, 40, fw[3])
    for by in (12, 26, 37):
        c.hline(6, 9, by, sl[4])
    # Snow cap settled atop post finial!
    c.rect(5, 3, 10, 5, wh[5])
    c.hline(6, 9, 3, wh[6])

    # Scrolled wrought-iron gallows arm extending right + snow ridge on top (x=10..28, y=7..15)
    c.rect(10, 8, 28, 9, kr[2])
    c.hline(10, 27, 7, wh[6])   # snow settled along top of iron arm!
    c.hline(11, 26, 8, cw[4])
    c.px(28, 7, sl[5])          # iron scroll tip curl
    c.px(28, 10, sl[4])
    # Diagonal wrought-iron scroll brace & hanging chains
    c.line(10, 16, 18, 9, sl[4])
    c.px(13, 14, sl[5])
    c.vline(15, 10, 14, sl[5])
    c.vline(25, 10, 14, sl[4])

    # Hanging carved oak & deep-indigo shield signboard (x=13..27, y=14..32)
    c.poly([(13, 15), (27, 15), (27, 27), (20, 32), (13, 27)], dw[2])
    c.poly([(14, 16), (26, 16), (26, 26), (20, 30), (14, 26)], nv[1])
    c.frame(14, 16, 26, 26, ch[5])
    c.hline(13, 27, 14, wh[6])  # snow-dusted top edge of signboard!

    # Bold painted golden mead drinking horn emblem with white foam head!
    # Curved golden horn (x=16..24, y=19..26)
    c.poly([(16, 20), (19, 20), (22, 23), (24, 21), (24, 24), (20, 26), (16, 23)], og[4])
    c.hline(17, 19, 21, yl[5])
    c.hline(19, 22, 24, og[5])
    c.px(21, 25, ch[7])
    # Frothy white mead foam brimming over left horn mouth (x=16..19, y=18..19)
    c.hline(16, 19, 18, wh[6])
    c.hline(16, 18, 19, cw[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 15, 46, 46, ink[1])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-tav-stl (1x1 = 16x16, Class C)
# Chunky three-legged spruce tavern barstool with worn seat.
# ---------------------------------------------------------------------------
def make_tav_stl() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["steel"]

    # Three chunky splayed spruce legs + iron stretcher ring (y=7..13)
    c.line(5, 8, 3, 13, dw[2])
    c.line(4, 8, 3, 12, fw[3])
    c.vline(7, 8, 14, wd[2])
    c.vline(8, 8, 14, dw[1])
    c.line(10, 8, 12, 13, dw[1])
    c.hline(4, 11, 11, sl[3])  # forged iron leg hoop

    # Thick round 3/4 worn spruce slab seat (cx=7.5, cy=5.5, rx=5.2, ry=2.8)
    c.ellipse(7.5, 6.5, 5.2, 2.6, dw[2])  # seat slab thickness
    c.ellipse(7.5, 5.2, 5.2, 2.6, fw[3])  # top seat plane
    c.ellipse(7.2, 5.0, 3.6, 1.7, cd[5])  # worn pale wood center sheen
    c.px(4, 7, sl[5])
    c.px(11, 7, sl[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 12, 15, 15, ink[1])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-tav-brz (2x2 = 32x32, Class B)
# Cast-iron outdoor warming brazier glowing red-orange beneath falling snow.
# ---------------------------------------------------------------------------
def make_tav_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Snow-fringed round stone hearth pad on ground (cx=15.5, cy=26.0)
    c.ellipse(15.5, 26.0, 10.5, 3.6, cw[4])  # outer snow ring
    c.hline(7, 10, 26, wh[6])
    c.hline(21, 24, 26, wh[5])
    c.ellipse(15.5, 26.0, 8.0, 2.6, st[2])   # melted warm wet stone circle around legs
    c.ellipse(15.5, 25.8, 5.2, 1.6, rd[2])   # warm red underglow on stone!

    # Three forged-iron claw legs supporting basket (y=20..27)
    for lx in (8, 15, 22):
        c.rect(lx, 21, lx + 1, 27, kr[1])
        c.vline(lx, 21, 26, sl[3])

    # Flared slotted cast-iron fire basket filled with glowing red-orange coals! (x=7..24, y=11..22)
    c.poly([(7, 12), (24, 12), (22, 22), (9, 22)], rd[3])
    c.poly([(9, 13), (22, 13), (20, 20), (11, 20)], og[4])
    # Cast-iron vertical cage bars & bottom/mid iron hoops wrapping the glowing coals
    for bx in (8, 11, 14, 17, 20, 23):
        col = sl[4] if bx <= 14 else kr[2]
        c.vline(bx, 12, 21, col)
    c.hline(9, 22, 21, kr[1])
    c.hline(8, 23, 17, kr[2])
    c.hline(9, 16, 17, sl[4])

    # 3/4 Open circular cast-iron top rim & blazing coal/flame crown (cx=15.5, cy=11.5)
    c.ellipse(15.5, 11.8, 9.0, 3.0, kr[2])
    c.ellipse(15.5, 11.5, 8.2, 2.5, sl[4])
    c.ellipse(15.5, 11.8, 7.0, 2.0, rd[4])
    c.ellipse(15.5, 11.8, 5.0, 1.4, og[5])

    # Licking golden-orange flames rising from brazier basket (y=5..12)
    for fx, fh in ((12, 5), (15, 7), (18, 6), (20, 4)):
        c.poly([(fx - 2, 11), (fx, 11 - fh), (fx + 2, 11)], rd[4])
        c.vline(fx, 12 - fh, 11, og[5])
        c.px(fx, 10, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 25, 29, 29, ink[1])

    # Hot sparks & crisp falling snowflakes drawn AFTER outlining!
    for sx, sy, col in (
        (15, 4, yl[5]), (18, 5, og[5]), (13, 6, yl[5]),
        (6, 7, wh[6]), (25, 9, cw[5]), (8, 15, cw[4]), (24, 5, wh[6]),
    ):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-tav-crg (2x2 = 32x32, Class B)
# Slatted pine crate compartmentalized with six stoneware winter ale bottles.
# ---------------------------------------------------------------------------
def make_tav_crg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    sl = R["steel"]

    # Rear & interior pine crate walls + 3x2 wooden bottle grid dividers (x=5..26, y=10..18)
    c.rect(5, 10, 26, 18, dw[1])
    c.hline(5, 26, 10, fw[5])

    # Six plump salt-glazed stoneware winter ale bottles in 3x2 3/4 grid!
    # Rear row of 3 bottles (y=6..15)
    rear_bottles = [(7, rd[4]), (14, og[5]), (21, rd[4])]
    for bx, wax_c in rear_bottles:
        c.chamfer_rect(bx, 8, bx + 3, 14, 1, cr[4])
        c.vline(bx, 9, 13, cr[6])
        c.rect(bx + 1, 6, bx + 2, 8, wax_c)  # wax-sealed cork neck

    # Interior horizontal wood divider slat between rear & front rows
    c.hline(6, 25, 13, fw[4])

    # Front row of 3 bottles (y=9..18)
    front_bottles = [(7, og[5]), (14, rd[4]), (21, og[5])]
    for bx, wax_c in front_bottles:
        c.chamfer_rect(bx, 11, bx + 3, 17, 1, cr[5])
        c.vline(bx, 12, 16, cr[6])
        c.hline(bx, bx + 3, 15, ch[4])       # brown stoneware glaze band
        c.rect(bx + 1, 9, bx + 2, 11, wax_c)  # wax-sealed cork neck

    # Vertical wooden divider slats between columns
    for vx in (12, 19):
        c.vline(vx, 10, 17, fw[3])

    # Slatted front pine crate wall, corner posts & rope/iron carry handles (x=4..27, y=16..28)
    c.rect(5, 16, 26, 28, dw[0])
    for sy in (16, 20, 24):
        c.rect(5, sy, 26, sy + 2, fw[3])
        c.hline(5, 26, sy, fw[5])
    for cx0 in (4, 25):
        c.rect(cx0, 11, cx0 + 2, 28, wd[3])
        c.vline(cx0, 11, 27, fw[4])
        c.px(cx0 + 1, 17, sl[5])
        c.px(cx0 + 1, 25, sl[5])
    # Side rope carry loops
    c.vline(3, 18, 21, ch[5])
    c.vline(28, 18, 21, ch[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 26, 29, 29, ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-tav-trp (3x2 = 48x32, Class B, hang=True)
# Mounted dark-wood plaque showcasing a proud stag head with wide snow-white antlers.
# ---------------------------------------------------------------------------
def make_tav_trp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    sl_soil = R["soil"]
    ib = R["ibushi"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]

    # Shield-shaped carved dark-cedar wall trophy plaque (x=16..31, y=10..28, hang=True)
    c.poly([(16, 11), (31, 11), (31, 22), (24, 28), (23, 28), (16, 22)], dw[1])
    c.poly([(17, 12), (30, 12), (30, 21), (24, 26), (23, 26), (17, 21)], wd[2])
    c.hline(17, 30, 11, fw[4])
    # Brass corner studs on plaque
    for bx, by in ((18, 13), (29, 13), (23, 26)):
        c.px(bx, by, ch[7])

    # Sweeping wide multi-tined snow-white Nordic stag antlers! (x=4..43, y=3..18)
    # Left antler main beam & upward tines (x=4..20)
    c.thick_line(20, 13, 11, 11, 1, cr[4])
    c.thick_line(11, 11, 5, 6, 1, wh[5])
    c.line(20, 12, 11, 10, wh[6])
    c.line(11, 10, 5, 5, wh[6])
    # Left upward antler points (brow tine, bez tine, crown palmation)
    for x0, y0, x1, y1 in ((16, 11, 15, 6), (12, 10, 10, 4), (8, 8, 7, 3), (6, 7, 3, 7)):
        c.line(x0, y0, x1, y1, wh[6])
        c.px(x1, y1 + 1, cr[5])

    # Right antler main beam & upward tines (x=27..43)
    c.thick_line(27, 13, 36, 11, 1, cr[4])
    c.thick_line(36, 11, 42, 6, 1, cr[5])
    c.line(27, 12, 36, 10, wh[5])
    c.line(36, 10, 42, 5, wh[6])
    for x0, y0, x1, y1 in ((31, 11, 32, 6), (35, 10, 37, 4), (39, 8, 40, 3), (41, 7, 44, 7)):
        c.line(x0, y0, x1, y1, wh[5])
        c.px(x1, y1, wh[6])

    # Proud 3/4 sculpted Nordic stag head & fluffy winter neck ruff projecting from plaque
    # Pointed stag ears below antler bases
    c.poly([(20, 14), (15, 14), (16, 16)], sl_soil[3])
    c.px(16, 15, cr[5])
    c.poly([(27, 14), (32, 14), (31, 16)], sl_soil[2])
    c.px(31, 15, cr[4])

    # Thick silver-white winter neck mane on plaque (x=19..28, y=15..24)
    c.ellipse(23.5, 19.5, 4.5, 4.5, ib[5])
    c.ellipse(23.2, 19.2, 3.5, 3.6, cr[5])
    c.hline(21, 25, 22, wh[6])

    # Sculpted brown stag skull & forward-projecting muzzle (x=20..27, y=13..24)
    c.ellipse(23.5, 16.5, 3.4, 3.2, sl_soil[3])
    c.ellipse(23.0, 16.0, 2.4, 2.2, ch[4])
    # Expressive dark eyes on temples
    c.px(20, 16, kr[0])
    c.px(27, 16, kr[0])
    # Tapered 3/4 muzzle & dark nose tip projecting down-forward (y=18..24)
    c.poly([(21, 17), (26, 17), (25, 23), (22, 23)], sl_soil[2])
    c.vline(23, 17, 21, ch[5])  # lit nasal bridge
    c.rect(22, 22, 25, 23, kr[1])
    c.px(23, 22, kr[4])

    c.outline_silhouette(ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-tav-bar", 4, 2, "Class B", make_tav_bar),
    ("sn-w01-tav-keg", 3, 3, "Class A", make_tav_keg),
    ("sn-w01-tav-tbl", 2, 2, "Class B", make_tav_tbl),
    ("sn-w01-tav-hrp", 2, 2, "Class B", make_tav_hrp),
    ("sn-w01-tav-shf", 4, 3, "Class A", make_tav_shf),
    ("sn-w01-tav-sgn", 2, 3, "Class A", make_tav_sgn),
    ("sn-w01-tav-stl", 1, 1, "Class C", make_tav_stl),
    ("sn-w01-tav-brz", 2, 2, "Class B", make_tav_brz),
    ("sn-w01-tav-crg", 2, 2, "Class B", make_tav_crg),
    ("sn-w01-tav-trp", 3, 2, "Class B (hang)", make_tav_trp),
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
    cell_w, cell_h = 356, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Nordic Meadhall Village - Batch sn01_b05 Mead Tavern, Casks & Skald Stage (4x QA | snow-north.json)",
        fill=(230, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(25, 34, 48, 255),
            outline=(68, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 86, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 86, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 118, 144, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 42, 58, 255), outline=(106, 126, 152, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 180, 202, 255))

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

    verify_against_catalog("sn01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
