#!/usr/bin/env python3
"""1-Pass pixel-art generator for OZ04 batch oz04_b01.

World: occult_zombie / Pack: oz04_exorcism_bunker_nightmarket / Batch: oz04_b01
Title: 한국 퇴마 의식 굿당 제단·부적 기둥·청동 방울·향로 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult RPG top-down (top plane + front elevation, moody top-left moonlight & warm ritual glow)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "occult-zombie.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 120) -> None:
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


def stamp_talisman_v(c: Canvas, x: int, y: int, h: int = 6) -> None:
    """Stamp a vertical yellow Korean paper talisman with crimson cinnabar glyph strokes."""
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    c.rect(x, y, x + 2, y + h - 1, cha[6])
    c.vline(x, y, y + h - 1, cha[7])
    c.px(x + 1, y, yel[5])
    for ry in range(y + 1, y + h - 1, 2):
        c.px(x + 1, ry, red[3])
        if ry + 1 < y + h - 1:
            c.px(x + 2, ry + 1, mpl[3])


# ---------------------------------------------------------------------------
# 1. oz-w04-exo-alt (4x3 = 64x48px, formClass C)
# 노란 부적·붉은 초·오방기 차린 퇴마 의식 굿당 제단
# Ornate dark-wood Korean shaman exorcism ritual altar decked with yellow talismans,
# brass bowls, and red candles.
# ---------------------------------------------------------------------------
def make_exo_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Back carved wooden retable / exorcism sealing screen (x=12..51, y=2..23)
    c.rect(12, 3, 51, 23, dwd[1])
    # 3/4 top cornice beam
    c.rect(10, 2, 53, 4, dwd[2])
    c.hline(11, 52, 2, flw[3])
    c.hline(11, 52, 3, wod[3])
    # Side carved pillars
    for px0 in (12, 49):
        c.rect(px0, 4, px0 + 2, 23, wod[2])
        c.vline(px0, 4, 23, flw[3])

    # Dark indigo silk scroll mount + crimson exorcism sigil banner (x=15..48, y=5..21)
    c.rect(15, 5, 48, 21, nav[0])
    c.frame(15, 5, 48, 21, cha[4])
    c.rect(17, 7, 46, 19, nav[1])
    # Sacred golden circle & Sinjang sealing emblem in center of screen
    c.ellipse(31.5, 13.0, 6.2, 5.2, mpl[2])
    c.ellipse_ring(31.5, 13.0, 5.5, 4.5, cha[5])
    c.hline(28, 35, 11, cha[6])
    c.hline(29, 34, 13, red[3])
    c.hline(28, 35, 15, cha[6])
    c.vline(31, 9, 17, cha[7])
    c.vline(32, 9, 17, red[3])
    # Flanking hanging yellow talisman scrolls inside backdrop
    for tx in (19, 42):
        c.rect(tx, 8, tx + 2, 17, cha[5])
        c.vline(tx + 1, 9, 16, mpl[3])

    # Five-direction Obang mini ritual flags flanking the altar screen (x=4..9 and x=54..59)
    # Left bamboo cluster: blue & crimson flags
    c.vline(7, 4, 41, wod[3])
    c.px(7, 3, cha[6])
    c.poly([(3, 6), (7, 6), (7, 17), (4, 15)], blu[3])
    c.vline(4, 7, 14, blu[4])
    c.poly([(7, 9), (10, 10), (10, 20), (7, 19)], red[2])
    c.vline(8, 10, 18, red[3])
    # Right bamboo cluster: yellow, white & charcoal flags
    c.vline(56, 4, 41, wod[3])
    c.px(56, 3, cha[6])
    c.poly([(56, 6), (60, 6), (59, 17), (56, 15)], cha[5])
    c.vline(57, 7, 15, cha[6])
    c.poly([(53, 9), (56, 9), (56, 19), (53, 18)], cwh[4])
    c.vline(54, 10, 17, wht[5])
    c.poly([(57, 13), (60, 14), (60, 22), (57, 21)], kur[2])
    c.vline(58, 14, 20, kur[4])

    # Main 3/4 Exorcism Altar Table (x=6..57, y=21..44)
    # 1) 3/4 Top Plane (y=21..31) — ~38% of table height
    c.rect(6, 21, 57, 31, wod[2])
    c.hline(6, 57, 21, flw[3])
    c.vline(6, 21, 31, flw[3])
    c.vline(57, 21, 31, dwd[2])
    # Upper stepped shrine tier shelf at back of tabletop (x=14..49, y=19..24)
    c.rect(14, 19, 49, 24, wod[3])
    c.hline(14, 49, 19, flw[4])
    c.hline(14, 49, 24, dwd[1])
    # Crimson ritual runner cloth across center of tabletop (x=11..52, y=24..31)
    c.rect(11, 24, 52, 31, mpl[2])
    c.rect(12, 25, 51, 30, red[2])
    c.hline(11, 52, 24, cha[5])
    c.hline(11, 52, 31, cha[6])
    # Crisp 3/4 front lip bevel
    c.hline(6, 57, 32, dwd[1])

    # 2) Front Vertical Carved Apron & 4 Heavy Altar Legs (y=33..44)
    for lx in (7, 53):
        c.rect(lx, 33, lx + 3, 44, wod[2])
        c.vline(lx, 33, 44, flw[3])
        c.vline(lx + 3, 33, 44, dwd[1])
    # Recessed inner support legs & dark under-table void
    c.rect(11, 41, 52, 43, ink[0])
    c.rect(11, 33, 52, 40, dwd[2])
    # Crimson hanging front cloth skirt (x=13..50, y=33..40) with pleated folds
    c.rect(13, 33, 50, 40, mpl[2])
    for fx in range(14, 50, 4):
        c.vline(fx, 33, 39, mpl[1])
        c.vline(fx + 1, 33, 39, red[2])
    c.hline(13, 50, 40, cha[5])
    # Row of 5 overlapping yellow exorcism talismans pasted across front skirt!
    for tx in (16, 23, 30, 37, 44):
        c.rect(tx, 32, tx + 3, 38, cha[5])
        c.vline(tx + 1, 33, 37, mpl[3])
        c.px(tx + 2, 35, red[3])

    # Offerings on Altar Top Plane:
    # A) Twin Red Exorcism Taper Candles on Brass Candlesticks (cx=10 & cx=53)
    for cx_c in (10, 53):
        c.rect(cx_c - 2, 28, cx_c + 2, 29, cha[4])
        c.hline(cx_c - 1, cx_c + 1, 28, cha[6])
        c.vline(cx_c, 23, 28, cha[5])
        c.hline(cx_c - 1, cx_c + 1, 23, cha[6])
        # Red wax ritual candle body (y=17..22)
        c.rect(cx_c - 1, 17, cx_c + 1, 22, red[2])
        c.vline(cx_c - 1, 17, 22, red[3])
        c.px(cx_c + 1, 19, mpl[1])

    # B) Inner Pair of Smaller Red Candles on Upper Tier (cx=18 & cx=45)
    for cx_i in (18, 45):
        c.rect(cx_i - 1, 20, cx_i + 1, 21, cha[5])
        c.rect(cx_i - 1, 16, cx_i, 19, red[3])

    # C) Brass Offering Bowls with White Rice & Fruit/Jujubes (cx=20, 27, 36, 43)
    for bx, is_rice in ((20, True), (43, True), (26, False), (37, False)):
        by = 28 if is_rice else 27
        c.rect(bx - 2, by, bx + 2, by + 2, cha[4])
        c.hline(bx - 2, bx + 1, by, cha[6])
        if is_rice:
            c.rect(bx - 2, by - 2, bx + 2, by - 1, cwh[4])
            c.hline(bx - 1, bx + 1, by - 3, wht[6])
        else:
            c.rect(bx - 2, by - 1, bx + 2, by - 1, mpl[3])
            c.px(bx - 1, by - 2, red[3])
            c.px(bx + 1, by - 2, cha[6])

    # D) Central Brass Ritual Censer & Red Thread Spool (x=29..34, y=24..29)
    c.rect(29, 25, 34, 29, cha[4])
    c.hline(29, 33, 25, cha[6])
    c.hline(30, 33, 24, cwh[3])
    for ix in (30, 32, 33):
        c.vline(ix, 21, 23, mpl[3])

    # Silhouette contour in deep darkwood + grounded contact shadow
    c.outline_silhouette(dwd[0])
    c.shadow_under(5, 58, 45, 46, ink[0])
    c.shadow_under(8, 55, 46, 47, kur[1])

    # POST-OUTLINE EMISSIVE & GLINT PASS: glowing candle flames, incense embers, talisman glints, spirit wisps
    for cx_c, fy in ((10, 15), (53, 15), (18, 14), (45, 14)):
        c.rect(cx_c - 1, fy - 1, cx_c + 1, fy, aka[5])
        c.px(cx_c, fy - 2, aka[6])
        c.px(cx_c, fy - 1, aka[7])
        c.px(cx_c, fy, yel[5])
    for ix in (30, 32, 33):
        c.px(ix, 20, aka[6])
    # Subtle pale-cyan spirit incense wisps rising before the scroll
    c.px(31, 18, tel[4])
    c.px(32, 16, tel[5])
    c.px(31, 14, tel[4])
    # Bright yellow talisman glints along front skirt & rice bowl seals
    for tx in (16, 23, 30, 37, 44):
        c.vline(tx, 32, 37, cha[7])
        c.px(tx + 2, 33, yel[5])
        c.px(tx + 1, 34, red[3])
    c.vline(20, 22, 24, yel[5])
    c.px(20, 23, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w04-exo-flg (2x4 = 32x64px, formClass C)
# 오방색 천 나부끼는 퇴마 의식 대나무 깃대 세트
# Cluster of bamboo shamanic five-direction ritual flags in crimson, yellow, blue, white, and black.
# ---------------------------------------------------------------------------
def make_exo_flg() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    mid = R["midori"]
    stn = R["stone"]

    # Five tall jointed bamboo poles fanning upward from base jar (y=4..47)
    poles = [
        (12, 46, 5, 10, mid[3]),   # Far-left: Blue flag
        (14, 46, 10, 5, yel[3]),   # Mid-left: Crimson flag
        (16, 46, 16, 3, yel[4]),   # Center: Golden-yellow flag
        (18, 46, 22, 6, mid[4]),   # Mid-right: White flag
        (20, 46, 27, 11, yel[2]),  # Far-right: Charcoal-black flag
    ]
    for x0, y0, x1, y1, pcol in poles:
        c.line(x0, y0, x1, y1, pcol)
        c.line(x0 - 1, y0, x1 - 1, y1, mid[1])
        # Bamboo node rings every 7px + brass finial tip
        for step in (0.25, 0.5, 0.75):
            nx = int(round(x0 + (x1 - x0) * step))
            ny = int(round(y0 + (y1 - y0) * step))
            c.hline(nx - 1, nx, ny, ced[5])
        c.rect(x1 - 1, y1 - 1, x1, y1, cha[6])

    # 1) Far-left Blue Obang Flag (청기: x=2..9, y=12..32)
    c.poly([(2, 13), (7, 12), (9, 30), (3, 32)], blu[2])
    c.poly([(3, 14), (6, 13), (7, 27), (3, 29)], blu[3])
    c.vline(3, 14, 28, blu[4])
    c.px(3, 33, blu[3])

    # 5) Far-right Charcoal-Black Obang Flag (흑기: x=22..29, y=13..33)
    c.poly([(24, 13), (29, 14), (29, 33), (23, 30)], kur[1])
    c.poly([(25, 14), (28, 15), (28, 30), (24, 28)], kur[2])
    c.vline(25, 14, 28, kur[4])
    c.vline(28, 16, 31, kur[3])

    # 2) Mid-left Crimson Obang Flag (적기: x=6..13, y=7..29)
    c.poly([(6, 8), (11, 7), (13, 27), (7, 29)], mpl[3])
    c.poly([(7, 9), (10, 8), (12, 25), (7, 26)], red[2])
    c.vline(7, 9, 25, red[3])
    c.vline(8, 10, 22, red[4])

    # 4) Mid-right Pure-White Obang Flag (백기: x=19..26, y=8..29)
    c.poly([(20, 8), (25, 9), (25, 29), (19, 27)], cwh[3])
    c.poly([(21, 9), (24, 10), (24, 26), (20, 25)], wht[5])
    c.vline(21, 9, 25, wht[6])

    # 3) Center Foreground Yellow Obang Flag (황기: x=12..20, y=5..28)
    c.poly([(12, 6), (19, 6), (20, 27), (12, 28)], cha[5])
    c.rect(13, 7, 18, 25, cha[6])
    c.vline(13, 7, 25, cha[7])
    c.vline(14, 8, 22, yel[5])
    # Cinnabar vertical exorcism glyph column down center yellow banner
    for gy in (9, 12, 15, 18, 21):
        c.hline(15, 17, gy, mpl[3])
        c.px(16, gy + 1, red[3])
    # Forked streamer tails at bottom of yellow flag
    c.vline(13, 28, 31, cha[6])
    c.vline(19, 27, 30, cha[5])

    # Heavy 3/4 Glazed Onggi & Braided-Straw Stand Base (x=7..24, y=43..60)
    # Braided straw bottom ring pad
    c.ellipse(15.5, 59.0, 8.5, 2.2, yel[2])
    c.hline(9, 22, 59, yel[3])
    # Stone-weighted dark glazed earthenware holder jar (y=45..58)
    for y in range(45, 59):
        t = (y - 45) / 13.0
        hw = int(round(5.5 + 2.0 * math.sin(t * math.pi * 0.85)))
        xl, xr = 15 - hw, 16 + hw
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.25:
                col = cha[3]
            elif rel < 0.5:
                col = cha[4] if y < 53 else cha[2]
            elif rel < 0.78:
                col = cha[1]
            else:
                col = dwd[1]
            c.px(x, y, col)
    # 3/4 elliptical stone-and-rice mouth rim packing the bamboo poles (y=43..46)
    c.ellipse(15.5, 44.5, 6.2, 2.2, stn[2])
    c.ellipse(15.5, 44.2, 5.0, 1.5, wht[5])
    c.hline(12, 19, 44, wht[6])
    # Sacred crimson cloth sash & twisted straw geumjul around jar waist (y=49..51)
    c.hline(9, 22, 49, red[3])
    c.hline(9, 22, 50, mpl[2])
    for gx in range(9, 23, 2):
        c.px(gx, 51, yel[4])
    # Pasted diamond yellow talisman on front of jar
    c.rect(14, 52, 17, 56, cha[6])
    c.px(15, 54, red[3])

    c.outline_silhouette(ink[0])
    c.shadow_under(6, 25, 61, 62, ink[0])

    # Post-outline brass trident bell glints & talisman highlight
    c.px(16, 2, cha[7])
    c.px(15, 3, aka[7])
    c.px(10, 4, cha[7])
    c.px(22, 5, cha[7])
    c.vline(14, 52, 55, cha[7])
    c.px(16, 53, red[3])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w04-exo-brz (2x2 = 32x32px, formClass B)
# 푸른 영혼 연기 피어오르는 대형 청동 퇴마 향로
# Three-legged dark-bronze Korean ritual incense burner venting eerie pale-cyan spirit smoke.
# ---------------------------------------------------------------------------
def make_exo_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    stn = R["stone"]
    cha = R["cha"]
    rt = R["rooftile"]
    tel = R["teal"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]

    # Carved octagonal dark-stone floor plinth pad under tripod legs (y=25..29)
    c.ellipse(15.5, 27.2, 9.8, 2.5, stn[1])
    c.ellipse(15.5, 26.5, 8.8, 2.0, stn[2])
    c.hline(9, 21, 25, stn[3])

    # Three beast-paw bronze tripod legs (left x=8..10, right x=21..23, front-center x=14..17)
    # Left leg
    c.rect(8, 21, 10, 26, cha[3])
    c.vline(8, 21, 26, cha[5])
    c.px(7, 26, cha[4])
    # Right leg
    c.rect(21, 21, 23, 26, cha[1])
    c.vline(21, 21, 25, cha[3])
    c.px(24, 26, cha[2])
    # Center-front leg (closest in 3/4 depth)
    c.rect(14, 22, 17, 27, cha[3])
    c.vline(15, 22, 27, cha[5])

    # Twin curved bronze ear handles (좌우 귀잡이: x=4..7 and x=24..27, y=13..19)
    c.frame(5, 13, 8, 18, cha[4])
    c.vline(5, 13, 18, cha[6])
    c.frame(23, 13, 26, 18, cha[2])
    c.vline(26, 14, 18, cha[3])

    # Bulbous dark-bronze censer cauldron belly (x=7..24, y=13..22)
    for y in range(13, 23):
        hw = 8 if 15 <= y <= 20 else 7
        xl, xr = 15 - hw, 16 + hw
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.2:
                col = cha[4]
            elif rel < 0.42:
                col = cha[5] if y < 18 else cha[3]
            elif rel < 0.72:
                col = cha[2]
            else:
                col = cha[1]
            c.px(x, y, col)
    # Verdigris patina accents & embossed bronze Bagua band across belly (y=17..18)
    c.hline(8, 23, 17, rt[2])
    for bx in range(9, 23, 3):
        c.hline(bx, bx + 1, 17, cha[6])
        c.px(bx, 18, tel[1])
    # Crimson protective cord & miniature yellow seal tied around censer neck (y=14)
    c.hline(8, 23, 14, mpl[3])
    c.hline(10, 18, 14, red[3])
    c.rect(15, 15, 16, 18, cha[6])
    c.px(15, 16, red[3])

    # 3/4 Elliptical Bronze Rim & Pierced Domed Lid (y=9..14)
    c.ellipse(15.5, 12.8, 7.6, 2.2, cha[3])
    c.ellipse(15.5, 12.5, 6.4, 1.5, rt[1])
    # Pierced bronze dome lid with vent slots (x=10..21, y=9..12)
    c.ellipse(15.5, 11.2, 5.4, 2.1, cha[3])
    c.ellipse(15.0, 10.6, 3.8, 1.4, cha[5])
    c.rect(14, 8, 17, 9, cha[6])  # lion/lotus lid finial knob

    # Silhouette outline around solid bronze burner + floor shadow
    c.outline_silhouette(dwd[0])
    c.shadow_under(6, 25, 29, 30, ink[0])

    # POST-OUTLINE EERIE PALE-CYAN SPIRIT SMOKE PLUMES venting from lid!
    # Glowing cyan core inside lid vents
    for vx in (12, 15, 18):
        c.px(vx, 11, tel[4])
        c.px(vx + 1, 10, tel[5])
    # Sinuous curling spirit wisps ascending from y=10 up to y=1 (no heavy dark outline!)
    smoke_pixels = [
        # Lower dense cyan-teal vapor above lid
        (13, 9, tel[3]), (14, 9, tel[4]), (15, 9, gls[6]), (16, 9, tel[5]), (18, 9, tel[3]),
        (12, 8, tel[2]), (13, 8, tel[4]), (14, 8, tel[5]), (17, 8, tel[4]), (18, 8, tel[2]),
        # Mid S-curve spirit tendril curling left then right
        (11, 7, tel[2]), (12, 7, tel[4]), (13, 7, gls[6]), (14, 7, tel[3]), (18, 7, tel[3]), (19, 7, tel[4]),
        (11, 6, tel[3]), (12, 6, tel[5]), (13, 6, tel[4]), (17, 6, tel[2]), (18, 6, tel[5]), (19, 6, tel[3]),
        (12, 5, tel[2]), (13, 5, tel[4]), (14, 5, tel[5]), (15, 5, tel[3]), (17, 5, tel[4]),
        (14, 4, tel[3]), (15, 4, gls[6]), (16, 4, tel[5]), (17, 4, tel[2]),
        # Upper ethereal spirit wisps
        (15, 3, tel[3]), (16, 3, tel[5]), (17, 3, tel[4]),
        (14, 2, tel[3]), (15, 2, tel[4]), (18, 2, tel[2]),
        (13, 1, tel[2]), (14, 1, tel[4]), (17, 1, tel[3]),
    ]
    for sx, sy, scol in smoke_pixels:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 4. oz-w04-exo-bel (3x2 = 48x32px, formClass B)
# 부적·칠성검·방울 진열된 퇴마사 장비 탁자
# Dark lacquered exorcist preparation table holding brass shaman bells, ritual blade,
# salt bowl, and talismans.
# ---------------------------------------------------------------------------
def make_exo_bel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    blu = R["blue"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # 3/4 Dark Lacquered Exorcist Preparation Table (x=3..44, y=8..28)
    # 1) 3/4 Tabletop Plane (y=8..18)
    c.rect(3, 8, 44, 18, dwd[2])
    c.hline(3, 44, 8, wod[4])
    c.vline(3, 8, 18, wod[3])
    c.rect(5, 9, 42, 17, wod[1])
    # Dark crimson velvet ritual cloth mat across center-right of tabletop (x=15..41, y=10..17)
    c.rect(15, 10, 41, 17, mpl[1])
    c.frame(15, 10, 41, 17, cha[4])
    c.hline(3, 44, 18, flw[3])  # crisp front tabletop lip

    # 2) Front Vertical Drawer Apron & 4 Sturdy Legs (y=19..28)
    c.rect(4, 19, 43, 23, dwd[1])
    c.rect(6, 20, 22, 22, wod[2])
    c.rect(25, 20, 41, 22, wod[2])
    c.hline(13, 15, 21, cha[5])  # left brass drawer pull
    c.hline(32, 34, 21, cha[5])  # right brass drawer pull
    for lx in (4, 41):
        c.rect(lx, 23, lx + 2, 28, wod[2])
        c.vline(lx, 23, 28, flw[3])
    for blx in (9, 36):
        c.rect(blx, 24, blx + 1, 26, dwd[1])

    # Props on Tabletop:
    # A) Left: White Porcelain Bowl Heaped with Coarse Purification Salt (x=6..13, y=9..15)
    c.rect(6, 12, 13, 15, cwh[2])
    c.hline(7, 12, 15, cwh[1])
    c.hline(6, 13, 12, cwh[4])
    # Conical mound of pure white ritual salt
    c.rect(7, 10, 12, 12, wht[5])
    c.hline(8, 11, 9, wht[6])
    c.px(9, 8, wht[6])

    # B) Center: Korean Seven-Star Ritual Sword (칠성검: x=16..34, y=11..15)
    # Dark-wood low sword rest blocks
    c.rect(19, 13, 20, 15, dwd[0])
    c.rect(29, 13, 30, 15, dwd[0])
    # Brass disc guard & crimson cord-wrapped hilt on left (x=16..20, y=12..13)
    c.hline(16, 19, 12, red[3])
    c.px(16, 12, cha[6])  # pommel
    c.vline(20, 11, 14, cha[6])  # brass guard
    # Gleaming forged steel blade pointing right (x=21..34, y=12..13)
    c.hline(21, 33, 12, stl[6])
    c.hline(21, 32, 13, stl[4])
    c.px(34, 12, wht[6])  # razor point

    # C) Right: Brass Seven-Bell Shaman Rattle (칠성방울: x=35..42, y=9..17) with Obang ribbons
    c.line(36, 15, 38, 13, cha[4])  # forked brass handle
    for bx, by in ((38, 10), (40, 10), (39, 12), (41, 12), (40, 14)):
        c.rect(bx, by, bx + 1, by + 1, cha[5])
    # Five-color ribbons draping over front-right table lip
    c.vline(37, 16, 21, red[3])
    c.vline(38, 16, 22, blu[3])
    c.vline(39, 16, 20, cha[6])

    # D) Yellow Exorcism Talisman Slips stacked on front-left & overhanging front edge
    c.rect(10, 15, 14, 17, cha[6])
    c.px(12, 16, red[3])
    c.rect(17, 16, 20, 21, cha[6])  # overhanging front lip!
    c.vline(18, 17, 20, mpl[3])
    c.rect(25, 15, 29, 17, cha[5])
    c.hline(26, 28, 16, red[3])

    c.outline_silhouette(dwd[0])
    c.shadow_under(4, 43, 29, 30, ink[0])

    # Post-outline glints: 7 golden stars engraved along the Chilseonggeom blade + bell & talisman glints
    for sx in (22, 24, 26, 28, 30, 32):
        c.px(sx, 12, cha[7])
    c.px(38, 10, aka[7])
    c.px(40, 10, cha[7])
    c.vline(17, 16, 20, cha[7])
    c.px(19, 18, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w04-exo-shn (3x3 = 48x48px, formClass B)
# 붉은 새끼줄·부적 봉인된 골목 성황당 돌무더기
# Sacred Korean roadside stone cairn shrine draped with crimson-and-yellow cloth strips and paper seals.
# ---------------------------------------------------------------------------
def make_exo_shn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    cwh = R["coolwhite"]
    blu = R["blue"]

    def cobble(cx: float, cy: float, rx: float, ry: float, shade_shift: int = 0) -> None:
        """Draw a single 3/4 top-left lit granite cobble with dark crevice rim."""
        c.ellipse(cx, cy + 0.6, rx + 0.7, ry + 0.6, stn[0])
        c.ellipse(cx, cy, rx, ry, stn[max(1, min(5, 2 + shade_shift))])
        c.ellipse(cx - rx * 0.22, cy - ry * 0.25, rx * 0.65, ry * 0.58, stn[max(2, min(6, 4 + shade_shift))])
        c.px(int(cx - rx * 0.35), int(cy - ry * 0.35), stn[5])

    # Gritty mossy base soil/gravel ring (y=37..43)
    c.ellipse(23.5, 40.5, 19.5, 4.2, flg[0])
    c.ellipse(23.5, 39.8, 18.0, 3.4, flg[1])

    # Layer 1 (Bottom wide stone ring: y=33..42)
    bottom_stones = [
        (9, 38, 4.2, 2.8, 0), (15, 40, 4.6, 3.0, 1), (22, 41, 5.0, 3.0, 0),
        (29, 40, 4.8, 3.0, 0), (35, 39, 4.4, 2.8, -1), (39, 37, 3.8, 2.6, -1),
        (12, 36, 4.0, 2.7, 1), (19, 37, 4.5, 2.8, 0), (26, 37, 4.5, 2.8, 1), (33, 36, 4.2, 2.7, 0),
    ]
    for sx, sy, rx, ry, sh in bottom_stones:
        cobble(sx, sy, rx, ry, sh)

    # Layer 2 (Lower-mid cairn stones: y=26..35)
    mid1_stones = [
        (11, 32, 4.0, 2.7, 1), (17, 33, 4.4, 2.9, 0), (24, 34, 4.8, 3.0, 1),
        (31, 33, 4.3, 2.8, 0), (36, 31, 3.8, 2.5, -1),
        (14, 29, 4.0, 2.6, 1), (21, 30, 4.5, 2.8, 1), (28, 30, 4.2, 2.7, 0), (33, 28, 3.6, 2.5, -1),
    ]
    for sx, sy, rx, ry, sh in mid1_stones:
        cobble(sx, sy, rx, ry, sh)

    # Damp alley moss tufts tucked into lower stone crevices
    for mx, my in ((12, 39), (13, 38), (27, 41), (34, 38), (16, 34), (32, 34)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])

    # Layer 3 (Upper-mid cairn cone: y=18..28)
    mid2_stones = [
        (15, 24, 3.8, 2.5, 1), (21, 25, 4.2, 2.8, 1), (27, 25, 4.0, 2.7, 0), (32, 24, 3.5, 2.4, -1),
        (17, 20, 3.5, 2.4, 1), (23, 21, 4.0, 2.6, 1), (29, 20, 3.6, 2.4, 0),
    ]
    for sx, sy, rx, ry, sh in mid2_stones:
        cobble(sx, sy, rx, ry, sh)

    # Layer 4 (Apex sacred capstone stack: y=9..18)
    top_stones = [
        (19, 16, 3.3, 2.3, 1), (25, 16, 3.5, 2.4, 1), (28, 16, 2.8, 2.0, 0),
        (21, 13, 3.2, 2.2, 2), (25, 13, 3.0, 2.1, 1),
        (23, 10, 2.8, 2.2, 2),
    ]
    for sx, sy, rx, ry, sh in top_stones:
        cobble(sx, sy, rx, ry, sh)

    # Sacred Twisted Crimson-and-Straw Geumjul Rope Encircling the Cairn (y=19..24 & y=28..32)
    # Upper rope loop
    for x in range(15, 33):
        ry = 20 + int(round(2.2 * math.sin((x - 15) / 17.0 * math.pi)))
        c.px(x, ry, red[3] if x % 2 == 0 else yel[4])
        c.px(x, ry + 1, mpl[2])
    # Lower rope loop
    for x in range(11, 37):
        ry = 29 + int(round(2.8 * math.sin((x - 11) / 25.0 * math.pi)))
        c.px(x, ry, red[3] if x % 2 == 1 else cha[6])
        c.px(x, ry + 1, mpl[1])

    # Trailing Crimson, Yellow, White & Blue Prayer Cloth Strips Tied to the Geumjul
    ribbons = [
        (14, 22, 6, red[3], mpl[2]),
        (19, 23, 7, cha[6], cha[4]),
        (25, 23, 6, cwh[5], cwh[3]),
        (30, 22, 6, red[3], mpl[3]),
        (13, 31, 6, cha[6], cha[5]),
        (29, 32, 6, blu[3], blu[2]),
    ]
    for rx0, ry0, rlen, c_hi, c_lo in ribbons:
        for dy in range(rlen):
            sx = rx0 - (dy // 3) if rx0 < 24 else rx0 + (dy // 3)
            c.px(sx, ry0 + dy, c_hi if dy < rlen - 2 else c_lo)
            c.px(sx + 1, ry0 + dy, c_lo)

    # Paper Talisman Seals Plastered onto Cairn Stones
    stamp_talisman_v(c, 21, 25, 6)
    stamp_talisman_v(c, 16, 33, 5)
    stamp_talisman_v(c, 26, 15, 5)

    # Small Front Stone Offering Ledge with Brass Soju/Water Cup & Lit Red Candle Stub (x=20..26, y=38..43)
    c.rect(20, 40, 22, 42, cha[5])
    c.hline(20, 22, 40, cwh[5])
    c.rect(24, 39, 25, 42, red[3])  # candle stub

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 42, 43, 45, ink[0])

    # Post-outline candle flame & yellow talisman glints
    c.px(24, 37, aka[6])
    c.px(24, 38, aka[7])
    c.px(25, 38, yel[5])
    c.vline(21, 25, 29, cha[7])
    c.px(22, 26, yel[5])
    c.vline(26, 15, 18, cha[7])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w04-exo-dor (2x3 = 32x48px, formClass B)
# 수십 장 노란 부적 덕지덕지 붙은 봉인된 철제 문
# Rusted apartment steel door plastered thick with overlapping glowing yellow Korean
# exorcism talisman seals.
# ---------------------------------------------------------------------------
def make_exo_dor() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    til = R["tile"]
    brk = R["brick"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]

    # Heavy 3/4 Concrete & Steel Door Frame (x=4..27, y=2..44)
    # 3/4 Top concrete/steel lintel plane (y=2..5) showing clear top thickness
    c.rect(4, 2, 27, 5, con[3])
    c.hline(4, 27, 2, con[5])
    c.hline(4, 27, 5, stl[1])
    # Left & right vertical steel doorjamb posts + threshold sill
    c.rect(4, 5, 6, 44, stl[2])
    c.vline(4, 5, 44, con[4])
    c.rect(25, 5, 27, 44, stl[1])
    c.rect(4, 42, 27, 44, con[2])
    c.hline(5, 26, 42, stl[4])

    # Recessed Rusted Korean Apartment Steel Fire Door Leaf (x=7..24, y=6..41)
    c.rect(7, 6, 24, 41, til[2])
    c.vline(7, 6, 41, til[1])
    c.hline(7, 24, 6, stl[0])
    # Embossed upper & lower rectangular steel door panels
    c.frame(9, 8, 22, 21, til[1])
    c.hline(10, 21, 9, til[4])
    c.vline(10, 9, 20, til[3])
    c.frame(9, 25, 22, 39, til[1])
    c.hline(10, 21, 26, til[3])
    # Gritty rust streaks & dark scratches weeping from hinges and bottom sill
    for rx, ry0, ry1 in ((8, 10, 15), (23, 14, 20), (11, 36, 41), (19, 35, 41), (22, 29, 34)):
        c.vline(rx, ry0, ry1, brk[1])
        c.px(rx, ry0 + 1, cha[2])
    # Door hinges on left jamb & lever handle + peephole
    for hy in (11, 24, 36):
        c.rect(6, hy, 7, hy + 2, stl[3])
    c.rect(15, 13, 16, 14, ink[0])  # dark peephole
    c.px(15, 13, stl[5])
    c.rect(20, 22, 23, 24, stl[4])  # steel lever handle

    # Crisscrossed Crimson Sealing Cord & Heavy Rusted Chain Diagonal Across Door!
    c.line(7, 15, 24, 31, stl[1])
    c.line(7, 16, 24, 32, stl[4])
    c.line(24, 12, 7, 29, red[2])
    c.line(7, 26, 24, 38, mpl[3])
    # Heavy brass padlock locking the chain near handle (x=18..20, y=25..28)
    c.rect(18, 26, 20, 28, cha[5])
    c.px(19, 25, stl[5])

    # Dense Overlapping Cluster of ~15 Yellow Korean Exorcism Talismans Plastered Thick!
    talisman_coords = [
        (8, 7, 6), (12, 8, 6), (18, 7, 6), (21, 10, 6),
        (9, 15, 6), (14, 15, 7), (19, 16, 6),
        (8, 23, 6), (12, 22, 6), (16, 23, 6),
        (10, 30, 6), (14, 29, 7), (20, 30, 6),
        (8, 35, 6), (17, 35, 6),
    ]
    for tx, ty, th in talisman_coords:
        c.rect(tx, ty, tx + 2, ty + th - 1, cha[5])
        c.vline(tx + 1, ty + 1, ty + th - 2, mpl[3])
    # Two angled/horizontal sealing strips bridging door seam on right edge!
    c.rect(21, 14, 26, 16, cha[5])
    c.hline(22, 25, 15, red[3])
    c.rect(21, 28, 26, 30, cha[5])
    c.hline(22, 25, 29, red[3])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 27, 45, 46, ink[0])

    # POST-OUTLINE GLOWING YELLOW TALISMAN GLINTS & VIVID CINNABAR GLYPHS
    for idx_t, (tx, ty, th) in enumerate(talisman_coords):
        c.vline(tx, ty, ty + th - 2, cha[7])
        if idx_t % 2 == 0:
            c.px(tx + 1, ty, yel[5])
        c.px(tx + 1, ty + 2, red[3])
        c.px(tx + 2, ty + 3, red[4])
    c.hline(21, 25, 14, cha[7])
    c.hline(21, 25, 28, cha[7])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w04-exo-cab (2x3 = 32x48px, formClass B)
# 주사·부적종이·향 다발 보관된 퇴마 공방 서랍장
# Antique dark-wood Korean apothecary chest overflowing with crimson cinnabar inkpots,
# brushes, and talismans.
# ---------------------------------------------------------------------------
def make_exo_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    cwh = R["coolwhite"]

    # Antique Dark-Wood Korean Yakhap Chest Body (x=4..27, y=9..44)
    # 1) 3/4 Top Wooden Plane (y=9..15)
    c.rect(4, 9, 27, 15, wod[2])
    c.hline(4, 27, 9, flw[4])
    c.vline(4, 9, 15, flw[3])
    c.hline(4, 27, 15, flw[3])
    c.hline(4, 27, 16, dwd[0])

    # Cluttered Ritual Workshop Props on Top Plane (y=2..14):
    # Left: Ceramic Brush Jar Bristling with Cinnabar-Tipped Calligraphy Brushes (x=6..10, y=3..13)
    c.rect(6, 8, 10, 13, cwh[2])
    c.vline(6, 8, 13, cwh[4])
    c.hline(7, 9, 8, dwd[1])
    for bx, bh in ((6, 4), (8, 2), (9, 4), (10, 5)):
        c.vline(bx, bh, 7, ced[5])
        c.px(bx, bh, red[3])  # cinnabar-stained brush hair tip!
    # Center: Open Crimson Cinnabar Inkpot & Spill (경면주사 단지: x=12..17, y=9..14)
    c.rect(12, 10, 17, 14, dwd[2])
    c.hline(13, 16, 10, red[3])
    c.hline(13, 15, 11, red[4])  # vivid vermilion cinnabar powder/ink
    # Right: Stacked Blank Yellow Talisman Paper Ream & Tied Incense Bundle (x=19..25, y=6..14)
    c.rect(19, 10, 25, 13, cha[6])
    c.hline(19, 25, 10, yel[5])
    c.hline(19, 25, 13, cha[4])
    c.rect(21, 6, 24, 10, ced[4])
    c.hline(21, 24, 8, red[3])  # red paper band around incense sticks

    # 2) Front Vertical Apothecary Drawer Grid & Lower Double Cabinet (y=17..44)
    c.rect(4, 17, 27, 44, dwd[1])
    c.vline(4, 17, 44, wod[3])
    c.vline(27, 17, 44, dwd[0])

    # 3x3 Grid of Apothecary Drawers (y=17..32): 3 columns (x=6..11, 13..18, 20..25) x 3 rows
    for r_idx, dy in enumerate((18, 23, 28)):
        for c_idx, dx in enumerate((6, 13, 20)):
            # Make middle-left (1,0) and bottom-right (2,2) drawers pulled ajar!
            if (r_idx, c_idx) == (1, 0):
                # Pulled-out drawer protruding forward in 3/4 depth with overflowing yellow talismans
                c.rect(dx - 1, dy + 1, dx + 5, dy + 4, wod[3])
                c.hline(dx - 1, dx + 5, dy + 1, cha[6])
                c.px(dx + 2, dy + 3, cha[6])
                # Yellow talisman strip spilling down over lower drawer
                c.rect(dx, dy + 2, dx + 2, dy + 7, cha[6])
                c.vline(dx + 1, dy + 3, dy + 6, red[3])
            elif (r_idx, c_idx) == (2, 2):
                # Pulled-out drawer spilling red cinnabar packet
                c.rect(dx, dy + 1, dx + 5, dy + 4, wod[3])
                c.rect(dx + 1, dy, dx + 4, dy + 2, red[3])
                c.px(dx + 2, dy + 3, cha[6])
            else:
                c.rect(dx, dy, dx + 5, dy + 3, wod[2])
                c.hline(dx, dx + 5, dy, wod[3])
                c.px(dx + 1, dy + 1, cwh[4])  # white hanji drawer label tag
                c.px(dx + 4, dy + 2, cha[5])  # brass ring pull

    # Lower Double Cabinet Doors with Brass Butterfly Medallion Clasp (y=34..42)
    c.hline(5, 26, 33, wod[3])
    c.rect(6, 34, 15, 41, wod[2])
    c.rect(16, 34, 25, 41, wod[2])
    c.vline(15, 34, 41, dwd[0])
    # Joseon brass circle lockplate & corner brackets
    c.rect(14, 36, 17, 39, cha[5])
    c.px(15, 37, cha[7])
    for cx_b, cy_b in ((6, 34), (25, 34), (6, 41), (25, 41)):
        c.px(cx_b, cy_b, cha[4])

    # Carved bracket feet & dark under-chest shadow recess (y=42..44)
    c.rect(7, 42, 24, 44, ink[0])
    c.rect(4, 42, 6, 44, wod[2])
    c.rect(25, 42, 27, 44, wod[1])

    c.outline_silhouette(dwd[0])
    c.shadow_under(4, 27, 45, 46, ink[0])

    # Post-outline glints on overflowing talismans & vermilion cinnabar pot
    c.vline(6, 25, 29, cha[7])
    c.px(7, 26, yel[5])
    c.px(14, 10, red[4])
    c.px(20, 10, cha[7])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w04-exo-mir (2x2 = 32x32px, formClass B, hang: true)
# 금 간 청동 팔괘경·붉은 실 묶인 퇴마 벽면 거울
# Wall-mounted octagonal bronze Bagua exorcism mirror wrapped in crimson protective thread.
# ---------------------------------------------------------------------------
def make_exo_mir() -> Canvas:
    c = Canvas(2, 2)  # 32x32 — hang: true (NO floor contact shadow!)
    ink = R["ink"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    gls = R["glass"]
    stl = R["steel"]

    # Iron wall nail & crimson hanging cord loop at top (y=1..5)
    c.rect(15, 1, 16, 2, stl[4])
    c.px(15, 1, stl[6])
    c.line(15, 2, 11, 6, red[3])
    c.line(16, 2, 20, 6, mpl[3])

    # 3/4 Octagonal Cast-Bronze & Darkwood Bagua Frame (x=5..26, y=5..25)
    oct_back = [(11, 5), (20, 5), (26, 11), (26, 19), (20, 25), (11, 25), (5, 19), (5, 11)]
    c.poly(oct_back, dwd[2])
    # Slightly offset front bronze octagon showing 3/4 upper bevel thickness
    oct_front = [(11, 6), (20, 6), (25, 11), (25, 19), (20, 24), (11, 24), (6, 19), (6, 11)]
    c.poly(oct_front, cha[4])
    c.hline(11, 20, 5, cha[6])  # top 3/4 bevel catchlight
    c.line(6, 11, 11, 6, cha[6])
    c.line(20, 24, 25, 19, cha[2])

    # Inner dark bronze ring & 8 Engraved Bagua Trigram Bars (팔괘) at N/S/E/W & diagonals
    oct_inner = [(12, 8), (19, 8), (23, 12), (23, 18), (19, 22), (12, 22), (8, 18), (8, 12)]
    c.poly(oct_inner, cha[2])
    # Cardinal trigram gold markings
    c.hline(14, 17, 7, cha[7])   # N (Geon)
    c.hline(14, 17, 23, cha[6])  # S (Gon)
    c.vline(7, 14, 17, cha[7])   # W (Gam)
    c.vline(24, 14, 17, cha[5])  # E (Ri)
    for tx, ty in ((9, 9), (22, 9), (9, 21), (22, 21)):
        c.px(tx, ty, cha[6])

    # Central Convex Silver-Teal Bronze Mirror Disc (cx=15.5, cy=15.0, rx=5.2, ry=5.2)
    c.ellipse(15.5, 15.0, 5.5, 5.5, dwd[0])
    c.ellipse(15.5, 15.0, 4.6, 4.6, gls[3])
    c.ellipse(14.6, 14.2, 3.2, 3.2, gls[5])
    c.hline(13, 15, 12, gls[6])  # convex specular sheen
    # Jagged dark exorcism fracture / crack splitting diagonally across the mirror!
    c.line(12, 11, 16, 15, ink[0])
    c.line(16, 15, 19, 19, ink[0])
    c.line(16, 15, 13, 18, ink[0])
    c.px(17, 15, gls[6])  # sharp crack edge glint

    # Crisscrossed Crimson Protective Thread Binding the Mirror + Dangling Tassels & Talisman (y=24..30)
    c.line(7, 12, 24, 18, red[3])
    c.line(12, 6, 19, 24, mpl[3])
    # Knotted crimson tassel & miniature yellow talisman hanging below bottom rim (no ground shadow!)
    c.rect(15, 25, 16, 26, red[3])
    c.vline(14, 27, 30, red[3])
    c.vline(16, 27, 30, mpl[3])
    c.rect(17, 25, 19, 29, cha[6])

    c.outline_silhouette(dwd[0])

    # Post-outline glints on bronze bevel, mirror fracture & talisman tag
    c.px(13, 12, aka[7])
    c.px(15, 7, yel[5])
    c.vline(17, 25, 28, cha[7])
    c.px(18, 27, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w04-exo-lnt (1x2 = 16x32px, formClass A, hang: true)
# 붉은 한지 갓 씌운 심야 골목 점집 초롱 등불
# Glowing crimson Korean paper shaman-house wall lantern hung on an iron alley bracket.
# ---------------------------------------------------------------------------
def make_exo_lnt() -> Canvas:
    c = Canvas(1, 2)  # 16x32 — hang: true (NO floor contact shadow!)
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]

    # Wrought-iron alley wall mounting plate on upper-left + horizontal arm & diagonal brace (y=2..9)
    c.rect(1, 2, 3, 11, stl[1])
    c.vline(2, 3, 10, stl[3])
    c.px(2, 4, stl[5])  # bolt head
    c.px(2, 9, stl[5])
    # Horizontal iron bracket bar extending right (x=3..12, y=3..4)
    c.hline(3, 12, 3, stl[4])
    c.hline(3, 12, 4, stl[1])
    c.px(12, 4, stl[3])  # curled hook tip
    # Diagonal iron support strut
    c.line(3, 9, 8, 4, stl[2])
    # Short hanging chain link at x=9
    c.vline(9, 5, 7, stl[3])

    # Traditional Korean Shaman-House Crimson Hanji Lantern (x=5..13, y=8..23)
    # 3/4 Top dark-wood & brass cap collar (y=8..10)
    c.rect(6, 8, 12, 10, dwd[2])
    c.hline(7, 11, 8, cha[5])
    # Lantern body ribs & crimson mulberry paper shade (x=5..13, y=11..21)
    c.rect(5, 11, 13, 21, mpl[2])
    c.rect(6, 11, 12, 21, red[2])
    # Bottom dark-wood & brass collar rim (y=22..23)
    c.rect(6, 22, 12, 23, dwd[1])
    c.hline(7, 11, 22, cha[4])
    # Swaying crimson & gold silk tassel tail + tiny yellow talisman tag (y=24..29)
    c.px(9, 24, cha[6])
    c.vline(8, 25, 29, red[3])
    c.vline(9, 25, 30, mpl[3])
    c.vline(10, 25, 28, cha[5])

    c.outline_silhouette(ink[0])

    # POST-OUTLINE WARM GLOWING CRIMSON HANJI LANTERN CORE
    c.rect(7, 12, 11, 20, red[3])
    c.rect(8, 13, 10, 19, aka[5])
    c.vline(9, 14, 18, aka[6])
    c.px(9, 15, aka[7])
    c.px(9, 16, yel[5])
    # Subtle horizontal bamboo rib lines & dark shaman seal stroke over the glowing paper
    c.hline(6, 12, 14, mpl[3])
    c.hline(6, 12, 18, mpl[3])
    c.px(9, 13, mpl[1])
    c.px(8, 16, mpl[2])
    c.px(10, 16, mpl[2])
    c.px(9, 17, mpl[1])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w04-exo-cir (3x3 = 48x48px, formClass B, decal: true)
# 바닥에 소금·붉은 주사로 그린 원형 퇴마 결계진
# Flat protective circular salt ring and crimson cinnabar talisman sigil drawn on dark concrete.
# ---------------------------------------------------------------------------
def make_exo_cir() -> Canvas:
    c = Canvas(3, 3)  # 48x48 — decal: true (flat floor overlay, zero vertical walls, ragged organic edge!)
    asp = R["asphalt"]
    pav = R["pavement"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    cx, cy = 23.5, 24.0
    rx_outer, ry_outer = 20.5, 18.0

    # Ragged dark scorched-concrete & damp ash ground stain strictly underneath the ritual circle
    # (Organic noisy boundary so there is NEVER a rectangular floor box!)
    for y in range(2, 46):
        for x in range(2, 46):
            dx = (x - cx) / rx_outer
            dy = (y - cy) / ry_outer
            d2 = dx * dx + dy * dy
            jitter = ((x * 73 + y * 37) % 17 - 8) * 0.018
            if d2 + jitter <= 1.06:
                if d2 > 0.88:
                    col = pav[1] if (x + y) % 3 != 0 else asp[2]
                elif d2 > 0.35:
                    col = asp[1] if (x * 3 + y * 5) % 4 != 0 else pav[0]
                else:
                    col = asp[0] if (x + y) % 2 == 0 else asp[1]
                c.px(x, y, col)

    # Outer Thick Granular White Purification Salt Ring (소금 결계테: r ~ 0.86..0.96)
    for i in range(180):
        ang = 2.0 * math.pi * i / 180.0
        for dr, scol in ((-0.7, cwh[3]), (0.0, wht[5]), (0.6, cwh[4])):
            sx = int(round(cx + (18.5 + dr) * math.cos(ang)))
            sy = int(round(cy + (16.2 + dr * 0.88) * math.sin(ang)))
            c.px(sx, sy, wht[6] if (i % 5 == 0 and dr == 0.0) else scol)
    # Scattered stray salt grains just outside & inside the poured salt ring
    for i in range(0, 180, 11):
        ang = 2.0 * math.pi * i / 180.0
        rad_off = 20.2 if (i % 2 == 0) else 16.6
        gx = int(round(cx + rad_off * math.cos(ang)))
        gy = int(round(cy + (rad_off * 0.87) * math.sin(ang)))
        c.px(gx, gy, cwh[4] if i % 3 == 0 else wht[5])

    # Inner Crimson Cinnabar Octagram / Binding Sigil Array (붉은 경면주사 결계진)
    c.ellipse_ring(cx, cy, 14.2, 12.4, mpl[3], steps=140)
    c.ellipse_ring(cx, cy, 13.4, 11.7, red[3], steps=140)
    c.ellipse_ring(cx, cy, 7.2, 6.3, red[2], steps=96)

    # Inscribed double-square / 8-point geometric binding lines in crimson cinnabar
    pts_sq1 = [
        (int(round(cx + 13.5 * math.cos(a))), int(round(cy + 11.8 * math.sin(a))))
        for a in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5)
    ]
    pts_sq2 = [
        (int(round(cx + 13.5 * math.cos(a))), int(round(cy + 11.8 * math.sin(a))))
        for a in (math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75)
    ]
    for pts in (pts_sq1, pts_sq2):
        for k in range(4):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 4]
            c.line(x0, y0, x1, y1, mpl[3])
    # Diagonal cardinal spokes & central cinnabar exorcism seal character
    c.hline(int(cx - 5), int(cx + 5), int(cy), red[3])
    c.vline(int(cx), int(cy - 4), int(cy + 4), red[3])
    c.frame(int(cx - 3), int(cy - 2), int(cx + 3), int(cy + 2), red[4])
    c.px(int(cx), int(cy), aka[6])

    # Cinnabar rune ticks between inner & outer rings
    for k in range(8):
        ang = k * math.pi * 0.25 + math.pi * 0.125
        rx_m = int(round(cx + 10.5 * math.cos(ang)))
        ry_m = int(round(cy + 9.2 * math.sin(ang)))
        c.rect(rx_m - 1, ry_m, rx_m + 1, ry_m, red[3])
        c.px(rx_m, ry_m - 1, mpl[3])

    # Four Cardinal Yellow Paper Talismans Pinned Flat to the Concrete (N, S, W, E)
    # North & South vertical talismans
    for tx, ty in ((22, 5), (22, 38)):
        c.rect(tx, ty, tx + 3, ty + 4, cha[6])
        c.hline(tx, tx + 3, ty, cha[7])
        c.px(tx + 1, ty + 2, red[3])
        c.px(tx + 2, ty + 3, mpl[3])
    # West & East horizontal talismans
    for tx, ty in ((3, 23), (40, 23)):
        c.rect(tx, ty, tx + 4, ty + 2, cha[6])
        c.hline(tx, tx + 4, ty, cha[7])
        c.px(tx + 2, ty + 1, red[3])
        c.px(tx + 3, ty + 1, yel[5])

    # Four Tiny Melted Red Wax Ritual Candle Points at NE / NW / SE / SW (flat low profile)
    for wx, wy in ((11, 13), (36, 13), (11, 34), (36, 34)):
        c.rect(wx - 1, wy, wx + 1, wy + 1, mpl[3])
        c.px(wx, wy, red[3])
        c.px(wx, wy - 1, aka[7])  # tiny ember pinpoint

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w04-exo-alt", 4, 3, "Class C", make_exo_alt),
    ("oz-w04-exo-flg", 2, 4, "Class C", make_exo_flg),
    ("oz-w04-exo-brz", 2, 2, "Class B", make_exo_brz),
    ("oz-w04-exo-bel", 3, 2, "Class B", make_exo_bel),
    ("oz-w04-exo-shn", 3, 3, "Class B", make_exo_shn),
    ("oz-w04-exo-dor", 2, 3, "Class B", make_exo_dor),
    ("oz-w04-exo-cab", 2, 3, "Class B", make_exo_cab),
    ("oz-w04-exo-mir", 2, 2, "Class B (hang)", make_exo_mir),
    ("oz-w04-exo-lnt", 1, 2, "Class A (hang)", make_exo_lnt),
    ("oz-w04-exo-cir", 3, 3, "Class B (decal)", make_exo_cir),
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
    cell_w, cell_h = 328, 396
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "OZ04 Exorcism, Bunker & Nightmarket - Batch oz04_b01 Korean Exorcism Altar & Shaman Props (4x QA | occult-zombie.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 54, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(161, 174, 186, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("oz04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
