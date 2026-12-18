#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for FM04 batch fm04_b02.

World: farm_valley
Collection: fm04_winery_festival_apiary / Batch: fm04_b02
Title: 가을 수확축제 가판·호박전시·사과게임·축제무대·가랜드 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (strictly locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view, warm top-left daylight.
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "farm-valley.json"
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
    """Pixel-art canvas locked strictly to palette RGBA tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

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


def fill_timber_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cedar",
    vertical: bool = False,
    bias: int = 0,
) -> None:
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.6 * fx + 0.8 * fy) * 1.5)) + bias
            if vertical:
                if (x - x0) > 0 and (x - x0) % 3 == 0:
                    idx -= 1
            else:
                if (y - y0) > 0 and (y - y0) % 3 == 0:
                    idx -= 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def draw_mini_pumpkin(c: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    mp = R["maple"]
    ak = R["aka"]
    fl = R["foliage"]
    # Ribbed multi-lobe harvest pumpkin silhouette
    for dx_off, r_sub in ((-rx + 1, rx - 1), (rx - 1, rx - 1), (0, rx)):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx + dx_off - r_sub, cx + dx_off + r_sub + 1):
                nd = ((x - (cx + dx_off)) / max(1.0, float(r_sub))) ** 2 + ((y - cy) / max(1.0, float(ry))) ** 2
                if nd <= 1.0:
                    if x == cx + dx_off - r_sub and dx_off <= 0:
                        col = ak[6]
                    elif y < cy and x <= cx:
                        col = ak[5]
                    elif x > cx + 1 or y >= cy + ry - 1:
                        col = mp[3]
                    else:
                        col = mp[4]
                    c.px(x, y, col)
    # Rib crease & curly green stem
    if rx >= 3:
        c.vline(cx - 1, cy - ry + 1, cy + ry - 1, mp[3])
        c.vline(cx + 1, cy - ry + 1, cy + ry - 1, mp[2])
    c.px(cx, cy - ry - 1, fl[4])
    c.px(cx + 1, cy - ry - 1, fl[2])


def draw_straw_bale(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    sw = R["straw"]
    yl = R["yellow"]
    ch = R["cha"]
    x1, y1 = x0 + w - 1, y0 + h - 1
    # 3/4 top golden straw plane (top 3px) + front cut-straw face
    for y in range(y0, y0 + 3):
        for x in range(x0, x1 + 1):
            c.px(x, y, yl[5] if (x + y) % 3 == 0 else yl[4])
    for y in range(y0 + 3, y1 + 1):
        for x in range(x0, x1 + 1):
            m = (x * 5 + y * 3) % 4
            c.px(x, y, yl[3] if m == 0 else (sw[3] if m in (1, 2) else ch[4]))
    # Twine binding cords around bale
    t1 = x0 + max(2, w // 4)
    t2 = x1 - max(2, w // 4)
    c.vline(t1, y0, y1, ch[3])
    c.vline(t2, y0, y1, ch[3])


def draw_bunting_garland(c: Canvas, x0: int, x1: int, y_base: int, sag: float = 2.5) -> None:
    dw = R["darkwood"]
    flags = [R["red"][3], R["yellow"][4], R["blue"][3], R["green"][3], R["aka"][5]]
    span = max(1, x1 - x0)
    flag_idx = 0
    for x in range(x0, x1 + 1):
        t = (x - x0) / span
        y = y_base + int(round(math.sin(t * math.pi) * sag))
        c.px(x, y, dw[3])
        if (x - x0) % 4 == 1 and x + 2 <= x1:
            fc = flags[flag_idx % len(flags)]
            flag_idx += 1
            c.hline(x, x + 2, y + 1, fc)
            c.hline(x, x + 1, y + 2, fc)
            c.px(x + 1, y + 3, fc)


# ---------------------------------------------------------------------------
# 1. fm-w04-fst-pmp (3x2 = 48x32, Class B)
# Hay-covered wooden farm-fair prize podium showcasing colossal ribbed orange harvest pumpkin + blue ribbon
# ---------------------------------------------------------------------------
def make_fst_pmp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    mp = R["maple"]
    ak = R["aka"]
    bl = R["blue"]
    fl = R["foliage"]
    wh = R["white"]

    # Sturdy timber fair display podium base (x=5..42, y=18..29)
    fill_timber_plane(c, 5, 22, 42, 28, tone="wood", bias=0)
    c.frame(5, 22, 42, 28, dw[2])
    # Red & gold championship bunting draped on front of podium
    draw_bunting_garland(c, 7, 40, 23, sag=1.8)
    # Center wooden championship placard ("1ST")
    c.rect(20, 24, 27, 27, wh[5])
    c.frame(19, 23, 28, 28, ch[5])
    c.hline(22, 25, 25, bl[2])

    # 3/4 Top Podium Deck covered in overflowing golden hay wisps (x=4..43, y=16..22)
    fill_timber_plane(c, 4, 17, 43, 21, tone="cedar", bias=1)
    for y in range(17, 22):
        for x in range(7, 41):
            if (x * 7 + y * 3) % 3 != 0:
                c.px(x, y, yl[4] if (x + y) % 2 == 0 else sw[4])
    # Loose hay wisps spilling over front deck edge
    for hx in (10, 14, 17, 30, 34, 38):
        c.px(hx, 22, yl[4])
        c.px(hx + 1, 23, sw[3])

    # Colossal Ribbed Champion Harvest Pumpkin sitting proudly in center (cx=24, cy=12, rx=11, ry=8)
    lobes = [
        (16, 13, 4, 6, mp[3], ak[5]),
        (32, 13, 4, 6, mp[2], mp[4]),
        (19, 12, 5, 7, mp[4], ak[6]),
        (29, 12, 5, 7, mp[3], ak[5]),
        (24, 12, 5, 8, ak[5], ak[7]),
    ]
    for lcx, lcy, lrx, lry, c_shd, c_lit in lobes:
        for y in range(lcy - lry, lcy + lry + 1):
            for x in range(lcx - lrx, lcx + lrx + 1):
                dx = (x - lcx) / max(1.0, float(lrx))
                dy = (y - lcy) / max(1.0, float(lry))
                if dx * dx + dy * dy <= 1.0:
                    if dx < -0.55:
                        col = c_lit
                    elif dx > 0.55 or dy > 0.65:
                        col = c_shd
                    elif dy < -0.35 and dx <= 0.2:
                        col = ak[6] if c_lit == ak[7] else c_lit
                    else:
                        col = mp[4] if c_shd in (mp[2], mp[3]) else ak[5]
                    c.px(x, y, col)
        # Deep vertical pumpkin rib groove
        if lcx != 24:
            gx = lcx + (lrx if lcx < 24 else -lrx)
            c.vline(gx, lcy - lry + 2, lcy + lry - 2, mp[2])

    # Thick gnarled woody pumpkin peduncle stem + curling vine leaf on crown (y=2..6)
    c.poly([(22, 5), (25, 5), (27, 2), (25, 1)], fl[2])
    c.line(23, 4, 25, 2, fl[4])
    c.px(20, 5, fl[5])
    c.px(21, 5, R["green"][4])

    # Championship 1st-Prize Blue Rosette Ribbon pinned on right-front lobe! (x=26..31, y=10..18)
    c.ellipse(28.5, 12.5, 2.5, 2.5, bl[3])
    c.ellipse(28.5, 12.5, 1.3, 1.3, yl[5])  # gold medallion center
    c.px(27, 11, bl[5])
    # Twin notched blue satin ribbon tails fluttering down
    c.vline(27, 15, 18, bl[4])
    c.vline(28, 15, 17, bl[3])
    c.vline(30, 15, 18, bl[2])

    # Small companion gourds resting on left & right hay corners
    draw_mini_pumpkin(c, 9, 17, 3, 2)
    c.ellipse(38.0, 18.0, 2.2, 2.0, yl[4])
    c.px(38, 16, fl[3])

    c.shadow_under(5, 42, 29, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. fm-w04-fst-stg (5x3 = 80x48, Class C)
# Festive timber harvest-festival bandstand decorated with bunting flags, pumpkins, and straw bales
# ---------------------------------------------------------------------------
def make_fst_stg() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    rt = R["rooftile"]
    st = R["stone"]

    # Rear bandstand timber posts & low wooden back rail (y=15..30)
    for rx in (11, 39, 68):
        c.rect(rx, 15, rx + 2, 29, wd[2])
    c.rect(11, 23, 69, 25, wd[3])
    c.hline(11, 69, 23, cd[4])

    # 3/4 Elevated Plank Stage Deck (trapezoid/rectangle x=5..74, y=26..35)
    fill_timber_plane(c, 5, 26, 74, 34, tone="cedar", vertical=False, bias=1)
    for px_s in range(9, 73, 6):
        c.vline(px_s, 26, 34, wd[4])
    c.hline(5, 74, 26, cd[6])

    # Stage props on top plane: vintage brass microphone stand (center) + folk acoustic guitar & stool (right)!
    # Mic stand (x=39..41, y=20..31)
    c.ellipse(40.0, 31.0, 2.0, 1.0, R["steel"][2])
    c.vline(40, 21, 31, R["steel"][4])
    c.rect(39, 19, 41, 21, yl[5])
    # Wooden performer stool & leaning folk fiddle/guitar on right stage (x=53..62, y=22..31)
    c.ellipse(55.0, 27.0, 2.5, 1.2, ch[6])
    c.vline(54, 28, 31, wd[3])
    c.vline(56, 28, 31, wd[3])
    c.ellipse(60.0, 29.0, 2.2, 2.5, ch[5])
    c.line(60, 26, 62, 22, dw[3])

    # Stage Front Timber Apron Skirt, Center Wooden Steps, & Festive Bunting (y=35..44)
    fill_timber_plane(c, 5, 35, 74, 43, tone="wood", vertical=True, bias=0)
    c.hline(5, 74, 35, ch[6])
    draw_bunting_garland(c, 7, 32, 36, sag=2.2)
    draw_bunting_garland(c, 47, 72, 36, sag=2.2)

    # Center 3-step wooden stairs projecting forward at x=34..45, y=35..45
    for step_i, sy in enumerate((36, 39, 42)):
        sx0, sx1 = 34 - step_i, 45 + step_i
        c.rect(sx0, sy, sx1, sy + 1, cd[5])
        c.hline(sx0, sx1, sy + 2, wd[3])

    # Front timber canopy posts framing the bandstand (x=6..8 and x=71..73, y=13..35)
    for fx in (6, 71):
        c.rect(fx, 13, fx + 2, 35, wd[3])
        c.vline(fx, 13, 35, cd[5])

    # Flanking Straw Bales & Harvest Pumpkins at stage corners!
    draw_straw_bale(c, 3, 38, 10, 7)
    draw_mini_pumpkin(c, 15, 42, 3, 3)
    draw_straw_bale(c, 67, 38, 10, 7)
    draw_mini_pumpkin(c, 64, 42, 3, 3)

    # 3/4 Pitched Shingle Bandstand Canopy Roof + Central Gable Pediment (x=3..76, y=2..14)
    c.poly([(9, 4), (70, 4), (76, 13), (3, 13)], rt[2])
    # Shingle horizontal courses & sunlit left slope gradient
    for ry in range(5, 13):
        for rx in range(5, 75):
            if c.buf[ry, rx, 3] == 255:
                if ry % 2 == 0:
                    c.px(rx, ry, rt[3] if rx < 42 else rt[1])
                elif rx < 30:
                    c.px(rx, ry, rt[4])
    # Central decorative harvest pediment triangle over front eave (x=31..48, y=5..13)
    c.poly([(40, 5), (49, 13), (31, 13)], cd[5])
    c.poly([(40, 7), (46, 12), (34, 12)], wd[3])
    c.px(40, 9, yl[5])  # golden harvest star emblem in pediment
    c.hline(3, 76, 13, cd[6])
    c.hline(3, 76, 14, wd[3])
    # Upper roof bunting hanging beneath front eave
    draw_bunting_garland(c, 9, 36, 14, sag=2.0)
    draw_bunting_garland(c, 43, 70, 14, sag=2.0)

    c.shadow_under(3, 76, 44, 46, st[1])
    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: warm glowing festival fairy-light bulbs along bandstand eaves!
    for lx in range(10, 71, 6):
        ly = 15 + (1 if (lx // 6) % 2 == 1 else 0)
        c.px(lx, ly, yl[5])
        c.px(lx, ly - 1, R["aka"][7])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w04-fst-pie (3x2 = 48x32, Class B)
# Checkered-cloth country fair baking contest table lined with golden lattice apple pies & prize ribbons
# ---------------------------------------------------------------------------
def make_fst_pie() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    ak = R["aka"]
    mp = R["maple"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    st = R["stone"]

    # Timber folding fair table legs (y=20..28)
    for lx in (6, 40):
        c.rect(lx, 20, lx + 2, 28, wd[3])
        c.vline(lx, 20, 28, cd[4])

    # Crisp red-and-cream checkered tablecloth top plane (y=9..15) + pleated front drape (y=16..22)
    for y in range(9, 23):
        for x in range(4, 44):
            if y == 22 and (x % 5 == 0):
                continue
            gx = (x // 3) % 2
            gy = ((y - 9) // 2) % 2
            is_front = y >= 16
            if gx == 0 and gy == 0:
                col = wh[4] if is_front else wh[6]
            elif gx == 1 and gy == 1:
                col = rd[2] if is_front else rd[3]
            else:
                col = rd[3] if is_front else rd[4]
            c.px(x, y, col)
    # Tablecloth crease highlight along front 3/4 table edge
    c.hline(4, 43, 15, wh[5])

    def draw_lattice_pie(cx: int, cy: int, flavor: str) -> None:
        # Ceramic ruffled pie dish rim
        c.ellipse(cx, cy + 1, 5.4, 3.0, wh[3])
        c.ellipse(cx, cy, 5.4, 2.8, wh[6])
        # Fluted golden-baked pastry crust edge
        c.ellipse(cx, cy, 4.6, 2.2, ch[6])
        if flavor == "pumpkin":
            # Smooth spiced pumpkin pie filling + dollop of whipped cream in center!
            c.ellipse(cx, cy, 3.6, 1.6, ak[5])
            c.px(cx - 1, cy, mp[4])
            c.rect(cx, cy - 1, cx + 1, cy, wh[6])
        else:
            # Lattice-crust apple / cherry pie with woven golden pastry strips!
            fill_c = rd[2] if flavor == "cherry" else ch[4]
            c.ellipse(cx, cy, 3.6, 1.6, fill_c)
            for dx in (-2, 0, 2):
                c.px(cx + dx, cy - 1, yl[5])
                c.px(cx + dx - 1, cy, yl[4])
                c.px(cx + dx, cy + 1, ch[6])

    # Three Contest Pies on top plane: Golden Apple Lattice (left), Spiced Pumpkin (center), Berry Lattice (right)
    draw_lattice_pie(12, 11, "apple")
    draw_lattice_pie(24, 11, "pumpkin")
    draw_lattice_pie(36, 11, "cherry")

    # Judge scorecard clipboard + 1st-place Blue Ribbon & 2nd-place Red Ribbon beside pies!
    # Blue rosette ribbon by left apple pie
    c.rect(17, 12, 18, 13, bl[4])
    c.px(17, 14, bl[3])
    c.px(18, 14, yl[5])
    # Red 2nd-place ribbon by center pumpkin pie
    c.rect(29, 12, 30, 13, rd[3])
    c.px(29, 14, yl[5])
    # Tiny white ceramic tasting plate with cut pie slice & judge fork at front left (x=18..21)
    c.rect(19, 7, 22, 8, wh[6])
    c.px(20, 7, ch[6])

    c.shadow_under(5, 42, 28, 29, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. fm-w04-fst-apl (2x2 = 32x32, Class B)
# Wide hooped oak harvest-festival tub filled with sparkling water and bobbing red orchard apples
# ---------------------------------------------------------------------------
def make_fst_apl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    gr = R["green"]

    # Wide coopered oak stave tub cylinder (x=3..28, y=12..26)
    c.ellipse(15.5, 25.5, 12.2, 3.8, wd[3])
    for x in range(3, 29):
        rel = (x - 3) / 25.0
        drop = int(round(math.sin((1.0 - abs(rel - 0.5) * 2.0) * 1.4) * 2.0))
        y_bot = 24 + drop
        if (x - 3) % 3 == 0 and 4 < x < 27:
            col = dw[3]
        elif rel < 0.25:
            col = ch[6]
        elif rel < 0.6:
            col = ch[5]
        elif rel < 0.82:
            col = ch[4]
        else:
            col = wd[3]
        c.vline(x, 12, y_bot, col)

    # Riveted iron hoops + wrought-iron side carrying ring handles
    for hy in (17, 22):
        for x in range(3, 29):
            rel = abs((x - 15.5) / 12.5)
            dy = int(round((1.0 - rel * rel) * 2.0))
            c.px(x, hy + dy, st[4] if x < 16 else kr[2])
            c.px(x, hy + dy + 1, kr[1])
    # Side iron ring handles at x=2 and x=29
    c.rect(2, 16, 3, 19, st[3])
    c.rect(28, 16, 29, 19, kr[2])

    # 3/4 Top Oval Rim & Sparkling Clear Blue Water Basin (cx=15.5, cy=11.5)
    c.ellipse(15.5, 11.5, 12.5, 5.2, cd[5])
    c.ellipse(15.5, 11.8, 11.0, 4.1, gl[3])
    c.ellipse(15.5, 11.6, 9.2, 3.2, gl[4])
    # Concentric sparkling water ripple rings
    for rx_r, ry_r in ((8.5, 2.8), (5.2, 1.8)):
        for deg in range(0, 360, 18):
            rad = math.radians(deg)
            wx = int(round(15.5 + math.cos(rad) * rx_r))
            wy = int(round(11.8 + math.sin(rad) * ry_r))
            if (deg // 18) % 2 == 0:
                c.px(wx, wy, gl[6])

    # Six plump glossy red (& 1 crisp green) orchard apples bobbing in the water!
    apples = [(9, 11, True), (13, 9, True), (18, 10, False), (22, 11, True), (12, 13, True), (17, 13, True)]
    for ax, ay, is_red in apples:
        if is_red:
            c.rect(ax - 1, ay - 1, ax + 1, ay + 1, mp[3])
            c.px(ax - 1, ay - 1, rd[4])
            c.px(ax, ay - 1, mp[4])
        else:
            c.rect(ax - 1, ay - 1, ax + 1, ay + 1, gr[3])
            c.px(ax - 1, ay - 1, gr[5])
        c.px(ax, ay - 2, dw[3])       # tiny apple stem
        c.px(ax - 2, ay + 1, wh[6])   # water ripple glint around bobbing apple

    # Splash droplets & wet puddle on ground right of tub
    c.px(25, 27, gl[5])
    c.px(26, 28, gl[4])

    c.shadow_under(4, 27, 27, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. fm-w04-fst-arc (4x3 = 64x48, Class C)
# Timber farm-festival entrance arch bound with golden wheat sheaves, autumn leaves, & warm string lights
# Glow bulbs drawn AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_fst_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    mp = R["maple"]
    ak = R["aka"]
    fl = R["foliage"]
    st = R["stone"]

    # Timber archway side posts with diagonal brace struts (x=7..10 and x=53..56, y=8..44)
    for px0 in (7, 53):
        # Stone footing & straw bale base anchor
        c.rect(px0 - 1, 40, px0 + 4, 44, st[3])
        c.rect(px0, 8, px0 + 3, 40, wd[3])
        c.vline(px0, 8, 40, cd[5])
        c.vline(px0 + 1, 8, 40, ch[5])
        if px0 < 32:
            c.line(px0 + 3, 19, px0 + 10, 12, cd[4])
            c.line(px0 + 3, 20, px0 + 11, 12, wd[3])
        else:
            c.line(px0, 19, px0 - 7, 12, cd[4])
            c.line(px0, 20, px0 - 8, 12, wd[3])

    # Golden tied wheat sheaves & mini pumpkins flanking both post bases! (y=26..44)
    for wx in (5, 52):
        # Fanned golden wheat sheaf tied at waist (y=34) with red ribbon
        for dy in range(-7, 8):
            spread = abs(dy) // 2 + 2
            for dx in range(-spread, spread + 1):
                c.px(wx + 2 + dx, 35 + dy, yl[5] if (dx + dy) % 2 == 0 else sw[4])
        c.hline(wx + 1, wx + 4, 35, mp[4])  # crimson ribbon cinch
    draw_mini_pumpkin(c, 13, 42, 3, 2)
    draw_mini_pumpkin(c, 50, 42, 3, 2)

    # 3/4 Arched Timber Header Beam & Rustic Festival Signboard (x=3..60, y=4..13)
    c.rect(4, 6, 59, 8, cd[6])
    c.rect(3, 9, 60, 12, wd[4])
    c.hline(3, 60, 12, dw[2])
    # Wooden sign plaque centered on arch header (x=21..42, y=5..11)
    fill_timber_plane(c, 21, 5, 42, 11, tone="cha", bias=1)
    c.frame(21, 5, 42, 11, dw[3])
    # Crisp harvest lettering motif on wooden plaque
    for tx in (24, 27, 30, 33, 36, 39):
        c.vline(tx, 7, 9, dw[1])
        c.px(tx + 1, 8, yl[5])

    # Clustered irregular multi-lobed serrated autumn maple/oak foliage garlands wrapping arch shoulders!
    autumn_clusters = [
        (10, 8, 4, 3),
        (16, 7, 4, 3),
        (47, 7, 4, 3),
        (53, 8, 4, 3),
        (8, 14, 3, 4),
        (55, 14, 3, 4),
    ]
    for idx, (cx_l, cy_l, rx_l, ry_l) in enumerate(autumn_clusters):
        for dy in range(-ry_l - 1, ry_l + 2):
            for dx in range(-rx_l - 1, rx_l + 2):
                tooth = ((dx * 9 + dy * 5 + idx * 3) % 5) - 2
                if (dx * dx) / max(1.0, float(rx_l * rx_l)) + (dy * dy) / max(1.0, float(ry_l * ry_l)) <= 1.0 + 0.15 * tooth:
                    m = (dx + dy + idx) % 4
                    lcol = yl[4] if m == 0 else (ak[5] if m == 1 else (mp[4] if m == 2 else mp[2]))
                    c.px(cx_l + dx, cy_l + dy, lcol)
        # Serrated leaf teeth & green oak leaf accents
        c.px(cx_l - rx_l - 1, cy_l, ak[6])
        c.px(cx_l + rx_l + 1, cy_l, mp[3])
        c.px(cx_l, cy_l - ry_l - 1, fl[4])

    # Dark string-light wire draped under the arch header (x=11..52)
    for x in range(11, 53):
        t = (x - 11) / 41.0
        wy = 13 + int(round(math.sin(t * math.pi) * 3.0))
        c.px(x, wy, dw[2])

    c.shadow_under(3, 16, 44, 46, st[1])
    c.shadow_under(47, 60, 44, 46, st[1])
    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: Warm glowing string-light bulbs & lantern glow!
    for bx in range(13, 52, 5):
        t = (bx - 11) / 41.0
        by = 14 + int(round(math.sin(t * math.pi) * 3.0))
        c.px(bx, by, yl[5])
        c.px(bx, by + 1, ak[7])
        c.px(bx - 1, by, ak[6])
        c.px(bx + 1, by, ak[6])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w04-fst-cdr (3x3 = 48x48, Class B)
# Red-and-cream striped autumn farm-fair booth serving hot spiced apple cider mugs & cinnamon donuts
# ---------------------------------------------------------------------------
def make_fst_cdr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    ak = R["aka"]
    yl = R["yellow"]
    mp = R["maple"]
    st = R["stone"]

    # Dark cozy booth interior backdrop & back shelf (x=7..40, y=13..28)
    c.rect(7, 13, 40, 28, dw[1])
    c.rect(9, 19, 38, 20, wd[3])  # back counter shelf holding spice jars & apple basket
    for jx in (12, 16, 32, 36):
        c.rect(jx, 16, jx + 2, 18, ak[5])
        c.hline(jx, jx + 2, 16, wh[5])

    # Booth side timber posts (x=5..7 and x=40..42, y=12..30)
    fill_timber_plane(c, 5, 12, 7, 29, tone="cedar", vertical=True, bias=1)
    fill_timber_plane(c, 40, 12, 42, 29, tone="cedar", vertical=True, bias=0)

    # 3/4 Sloped Red-and-Cream Striped Canvas Awning Roof + Scalloped Valance (x=3..44, y=3..15)
    for y in range(3, 16):
        inset = max(0, (11 - y) // 2) if y < 11 else 0
        for x in range(3 + inset, 45 - inset):
            if y == 15 and ((x // 4) % 2 == 0) and (x % 4 in (0, 3)):
                continue  # crisp scalloped valance teeth
            stripe = ((x - 3) // 4) % 2
            is_valance = y >= 12
            if stripe == 0:
                col = rd[2] if is_valance else (rd[4] if y < 7 else rd[3])
            else:
                col = cr[4] if is_valance else (wh[6] if y < 7 else cr[5])
            c.px(x, y, col)
    c.hline(3, 44, 11, rd[1])  # awning front crease

    # Booth Lower Front Panel (vertical tongue-and-groove planks + chalkboard menu sign, y=29..44)
    fill_timber_plane(c, 5, 29, 42, 44, tone="wood", vertical=True, bias=0)
    c.rect(15, 33, 32, 41, dw[2])
    c.frame(14, 32, 33, 42, ch[6])
    # Chalkboard menu icons (mug + donut + chalk lines)
    c.rect(17, 35, 19, 38, ak[6])
    c.hline(22, 30, 35, wh[5])
    c.hline(22, 29, 38, yl[5])

    # 3/4 Serving Countertop (x=4..43, y=25..29) stocked with Copper Cider Urn, Mugs & Donut Tray!
    fill_timber_plane(c, 4, 25, 43, 28, tone="cedar", bias=1)
    c.hline(4, 43, 29, dw[3])

    # Gleaming Copper Spiced-Cider Urn on left counter (x=9..15, y=17..26)
    c.rect(10, 19, 14, 25, ak[4])
    c.vline(10, 19, 25, ak[6])
    c.vline(11, 19, 25, ak[7])
    c.ellipse(12.0, 18.5, 2.5, 1.2, ak[6])
    c.px(12, 17, yl[5])  # brass lid finial
    c.px(12, 24, yl[5])  # tiny front spigot

    # Two steaming hot cider mugs in center (x=19..26, y=22..26)
    for mx in (19, 24):
        c.rect(mx, 23, mx + 2, 26, wh[5])
        c.hline(mx, mx + 2, 23, ak[5])
        c.px(mx + 3, 24, wh[4])  # mug handle
        # Wisps of warm cinnamon steam rising into dark booth interior
        c.px(mx + 1, 21, wh[5])
        c.px(mx, 19, cr[4])

    # Tray of golden cinnamon-sugar donuts on right counter (x=29..39, y=23..27)
    c.rect(29, 24, 39, 27, wh[4])
    for dx_d, dy_d in ((31, 25), (34, 24), (37, 25), (33, 26)):
        c.rect(dx_d - 1, dy_d, dx_d + 1, dy_d + 1, ch[6])
        c.px(dx_d, dy_d, dw[2])  # donut hole!
        c.px(dx_d - 1, dy_d, yl[5])

    # Basket of fresh red cider apples beside booth base
    c.rect(41, 39, 45, 44, ch[4])
    c.px(42, 38, mp[4])
    c.px(44, 38, mp[3])

    c.shadow_under(4, 45, 44, 46, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. fm-w04-fst-whl (2x3 = 32x48, Class B)
# Colorful painted wooden harvest-fair prize wheel mounted on a sturdy tripod stand
# ---------------------------------------------------------------------------
def make_fst_whl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    gr = R["green"]
    ak = R["aka"]
    wh = R["white"]
    st = R["stone"]

    # Sturdy splayed timber tripod A-frame stand & crossbar (y=24..45)
    c.line(15, 22, 16, 42, wd[2])  # rear center leg
    c.line(16, 22, 17, 42, dw[3])
    c.line(13, 25, 6, 44, cd[5])   # front left leg
    c.line(14, 25, 7, 44, wd[4])
    c.line(18, 25, 25, 44, cd[4])  # front right leg
    c.line(17, 25, 24, 44, wd[3])
    c.rect(9, 36, 22, 38, wd[4])   # lower stabilizing stretcher bar
    c.hline(9, 22, 36, cd[5])

    # Vertical center mast & top clapper bracket post rising behind wheel (x=14..17, y=2..26)
    c.rect(14, 2, 17, 7, wd[4])
    c.hline(14, 17, 2, cd[6])

    # 8-Sector Painted Wooden Prize Wheel (cx=15.5, cy=18.5, r=11.2)
    cx, cy = 15.5, 18.5
    # 3/4 rim depth thickness shifted 1px bottom-right
    c.ellipse(cx + 0.8, cy + 0.8, 11.2, 11.2, wd[2])
    # Outer golden-oak wooden wheel bezel
    c.ellipse(cx, cy, 11.2, 11.2, ch[5])

    # 8 Colorful Pie-Slice Prize Wedges around 360 degrees!
    wedge_cols = [rd[3], yl[4], bl[3], gr[3], ak[5], wh[5], rd[4], yl[5]]
    for y in range(int(cy - 10), int(cy + 11)):
        for x in range(int(cx - 10), int(cx + 11)):
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy
            if r2 <= 9.6 * 9.6:
                ang = (math.atan2(dy, dx) + math.pi) / (2.0 * math.pi)
                sector = int(ang * 8.0) % 8
                c.px(x, y, wedge_cols[sector])

    # Brass perimeter pegs around outer rim (12 clicker pins!)
    for i in range(12):
        ang = i * (2.0 * math.pi / 12.0)
        px_p = int(round(cx + math.cos(ang) * 10.3))
        py_p = int(round(cy + math.sin(ang) * 10.3))
        c.px(px_p, py_p, wh[6] if i % 2 == 0 else yl[5])

    # Center brass spinner hub & crimson leather pointer flapper at top 12-o'clock!
    c.ellipse(cx, cy, 2.4, 2.4, wd[3])
    c.ellipse(cx, cy, 1.4, 1.4, yl[5])
    # Top clapper pointer overlapping top rim
    c.rect(15, 5, 16, 8, rd[3])
    c.px(15, 5, yl[5])

    c.shadow_under(5, 10, 44, 46, st[1])
    c.shadow_under(22, 27, 44, 46, st[1])
    c.shadow_under(15, 19, 42, 43, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. fm-w04-fst-wgn (4x2 = 64x32, Class B)
# Festive wooden hayride wagon packed with golden straw bales, sunflowers, and autumn bunting
# ---------------------------------------------------------------------------
def make_fst_wgn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    gr = R["green"]
    fl = R["foliage"]
    st = R["steel"]

    # Rear wagon wheels peeking in 3/4 depth (y=19..26)
    for rwx in (16, 44):
        c.ellipse(rwx, 22.5, 4.0, 4.0, dw[2])

    # Front hitch tongue bar extending left (x=2..11, y=21..24)
    c.line(2, 23, 11, 20, st[3])
    c.line(2, 24, 11, 21, dw[3])
    c.rect(2, 22, 3, 24, st[4])

    # Rear wooden stake-side rail of hayride wagon bed (x=10..58, y=7..14)
    c.rect(10, 8, 58, 9, cd[4])
    c.rect(10, 11, 58, 12, wd[3])
    for sx in range(11, 59, 6):
        c.vline(sx, 7, 14, wd[4])

    # Packed Golden Straw Bales + Happy Sunflowers & Pumpkins inside 3/4 Wagon Bed (x=11..57, y=9..18)
    for bx in (12, 23, 34, 45):
        draw_straw_bale(c, bx, 9, 10, 7)
    # Loose golden straw bed cushioning
    for x in range(12, 57, 2):
        c.px(x, 15, yl[5])
        c.px(x + 1, 16, sw[4])

    # Bright golden sunflowers & mini pumpkins tucked into wagon corners!
    for sfx in (14, 33, 53):
        c.vline(sfx, 7, 10, gr[3])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
            c.px(sfx + dx, 6 + dy, yl[5] if dy <= 0 else yl[4])
        c.px(sfx, 6, dw[3])  # dark sunflower seed center
    draw_mini_pumpkin(c, 22, 13, 3, 2)
    draw_mini_pumpkin(c, 44, 13, 3, 2)

    # Front Wooden Wagon Sideboard + Stake Posts + Festive Bunting Garland (x=9..59, y=15..23)
    fill_timber_plane(c, 9, 16, 59, 22, tone="cha", bias=0)
    c.hline(9, 59, 16, cd[6])
    c.hline(9, 59, 19, dw[2])
    for sx in range(10, 60, 8):
        c.rect(sx, 14, sx + 1, 22, wd[4])
        c.px(sx, 14, cd[6])
    draw_bunting_garland(c, 11, 57, 17, sag=2.0)
    # Rear folded wooden boarding step at right end (x=59..61, y=18..24)
    c.rect(59, 19, 61, 24, wd[3])
    c.hline(59, 61, 21, cd[5])

    # Twin Spoked Iron-Rimmed Front Wagon Wheels (left front smaller, right rear larger!)
    for wx_c, wy_c, wr in ((18, 24, 4.6), (47, 24, 5.2)):
        c.ellipse(wx_c, wy_c, wr, wr, st[2])
        c.ellipse(wx_c, wy_c, wr - 1.0, wr - 1.0, ch[5])
        c.ellipse(wx_c, wy_c, wr - 2.2, wr - 2.2, dw[1])
        ri = int(wr - 1)
        c.hline(wx_c - ri, wx_c + ri, wy_c, ch[6])
        c.vline(wx_c, wy_c - ri, wy_c + ri, ch[6])
        c.rect(wx_c - 1, wy_c - 1, wx_c + 1, wy_c + 1, st[4])

    c.shadow_under(11, 55, 28, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. fm-w04-fst-scr (2x3 = 32x48, Class B)
# Cheerful harvest-festival scarecrow sporting smiling carved pumpkin head, flannel shirt, & straw hat
# Inner pumpkin jack-o'-lantern smile glow painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_fst_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    rd = R["red"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    mp = R["maple"]
    ak = R["aka"]

    # Vertical wooden garden stake & horizontal cross-arm pole (x=3..28, y=18..45)
    c.rect(14, 34, 17, 45, wd[3])
    c.vline(14, 34, 45, cd[5])
    c.rect(3, 19, 28, 20, wd[4])
    c.hline(3, 28, 19, cd[5])

    # Patchwork Blue-Denim Overalls Trousers + Straw Tufts poking out of cuffs (y=27..38)
    c.rect(11, 27, 14, 36, bl[2])
    c.vline(11, 27, 36, bl[3])
    c.rect(17, 27, 20, 36, nv[2])
    c.vline(17, 27, 36, bl[2])
    c.rect(12, 25, 19, 29, bl[3])  # bib overall front + pocket & patch
    c.rect(17, 31, 19, 33, ch[5])  # stitched burlap knee patch!
    # Frayed golden straw tufts at ankle cuffs & sleeve wrists
    for sx, sy in ((11, 37), (13, 38), (18, 37), (20, 38)):
        c.px(sx, sy, yl[5])
        c.px(sx, sy + 1, sw[4])
    for wx in (4, 5, 26, 27):
        c.px(wx, 21, yl[5])
        c.px(wx, 22, sw[4])

    # Red-and-Cream Plaid Flannel Shirt Torso & Outstretched Sleeves (x=6..25, y=18..27)
    for y in range(18, 27):
        x_min = 6 if y <= 22 else 11
        x_max = 25 if y <= 22 else 20
        for x in range(x_min, x_max + 1):
            gx = (x // 2) % 2
            gy = (y // 2) % 2
            if gx == 0 and gy == 0:
                col = rd[4]
            elif gx == 1 and gy == 1:
                col = rd[1]
            else:
                col = rd[3]
            c.px(x, y, col)
    # Overall shoulder straps + brass buttons
    c.vline(12, 18, 25, bl[3])
    c.vline(19, 18, 25, bl[2])
    c.px(12, 24, yl[5])
    c.px(19, 24, yl[5])
    # Straw stuffing puffing out at collar
    c.hline(12, 19, 17, yl[4])

    # Cheerful Carved Ribbed Pumpkin Head (cx=15.5, cy=13.0, rx=5.5, ry=4.5)
    for y in range(9, 18):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.6
            dy = (y - 13.0) / 4.4
            if dx * dx + dy * dy <= 1.0:
                if x in (13, 18):
                    col = mp[3]  # rib groove
                elif dx < -0.35:
                    col = ak[6]
                elif dx > 0.45 or dy > 0.55:
                    col = mp[3]
                else:
                    col = mp[4]
                c.px(x, y, col)

    # Wide-Brimmed Frayed Golden Straw Hat tilted jauntily on top! (x=7..24, y=3..10)
    c.ellipse(15.5, 8.5, 8.2, 2.0, ch[4])
    c.ellipse(15.5, 8.0, 8.0, 1.7, yl[4])
    # Hat crown + burlap hatband + tiny sunflower tucked into band
    c.poly([(11, 8), (20, 8), (18, 3), (13, 3)], sw[4])
    c.hline(13, 18, 4, yl[5])
    c.hline(11, 20, 7, rd[3])  # red ribbon hatband
    c.px(19, 6, yl[5])         # sunflower accent on hat
    c.px(20, 6, ak[6])

    # Small companion pumpkin & fallen straw wisps around stake base
    draw_mini_pumpkin(c, 21, 43, 3, 2)
    c.hline(10, 13, 44, yl[4])

    c.shadow_under(10, 24, 45, 46, R["stone"][1])
    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: Warm glowing jack-o'-lantern eyes & cheerful grin!
    c.px(13, 12, yl[5])
    c.px(14, 12, ak[7])
    c.px(17, 12, ak[7])
    c.px(18, 12, yl[5])
    for gx in range(13, 19):
        gy = 15 if 14 <= gx <= 17 else 14
        c.px(gx, gy, yl[5] if gx in (15, 16) else ak[7])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w04-fst-pet (3x2 = 48x32, Class B, decal: true)
# Flat festive country-fair scatter of golden straw wisps, autumn leaves, and sunflower petals
# Flat walkable ground decal with transparent gaps (no box border, zero tall elevation)!
# ---------------------------------------------------------------------------
def make_fst_pet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    sw = R["straw"]
    ch = R["cha"]
    mp = R["maple"]
    ak = R["aka"]
    fl = R["foliage"]

    # 1) Crisscrossing golden straw wisps scattered organically across 3x2 plaza ground
    straw_wisps = [
        (6, 9, 12, 11),
        (9, 11, 14, 8),
        (17, 7, 24, 9),
        (21, 13, 28, 11),
        (31, 8, 38, 11),
        (35, 10, 41, 7),
        (8, 20, 15, 22),
        (13, 24, 20, 21),
        (23, 19, 30, 22),
        (26, 24, 33, 23),
        (34, 18, 41, 21),
        (16, 15, 22, 17),
    ]
    for x0, y0, x1, y1 in straw_wisps:
        c.line(x0, y0, x1, y1, sw[4])
        c.px((x0 + x1) // 2, (y0 + y1) // 2, yl[5])
        c.px(x1, y1, ch[5])

    # 2) Fallen serrated 3-point crimson & amber autumn maple leaves (flat on ground)
    leaves = [
        (12, 14, mp[4], mp[2]),
        (27, 8, ak[5], mp[3]),
        (37, 14, mp[4], mp[2]),
        (19, 24, ak[6], ak[4]),
        (39, 24, mp[3], mp[1]),
        (7, 25, ak[5], ch[4]),
    ]
    for lx, ly, l_lit, l_shd in leaves:
        c.px(lx, ly, l_lit)
        c.px(lx - 1, ly, l_lit)
        c.px(lx + 1, ly, l_shd)
        c.px(lx, ly - 1, l_lit)
        c.px(lx + 1, ly + 1, l_shd)
        c.px(lx - 1, ly + 1, ch[3])  # tiny leaf petiole stem

    # 3) Bright golden sunflower petals & one fallen mini sunflower head
    petals = [
        (15, 10), (10, 17), (24, 15), (30, 13), (33, 21),
        (16, 20), (28, 26), (42, 16), (21, 9), (36, 26),
    ]
    for px_p, py_p in petals:
        c.px(px_p, py_p, yl[5])
        c.px(px_p + 1, py_p, ak[6])

    # Small fallen sunflower blossom resting near center-left (x=25, y=18)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)):
        c.px(25 + dx, 18 + dy, yl[5] if dy <= 0 else yl[4])
    c.px(25, 18, ch[2])
    c.px(23, 19, fl[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w04-fst-pmp", 3, 2, "Class B", make_fst_pmp),
    ("fm-w04-fst-stg", 5, 3, "Class C", make_fst_stg),
    ("fm-w04-fst-pie", 3, 2, "Class B", make_fst_pie),
    ("fm-w04-fst-apl", 2, 2, "Class B", make_fst_apl),
    ("fm-w04-fst-arc", 4, 3, "Class C", make_fst_arc),
    ("fm-w04-fst-cdr", 3, 3, "Class B", make_fst_cdr),
    ("fm-w04-fst-whl", 2, 3, "Class B", make_fst_whl),
    ("fm-w04-fst-wgn", 4, 2, "Class B", make_fst_wgn),
    ("fm-w04-fst-scr", 2, 3, "Class B", make_fst_scr),
    ("fm-w04-fst-pet", 3, 2, "Class B (decal)", make_fst_pet),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM04 Winery, Festival & Apiary - Batch fm04_b02 Autumn Harvest Festival (4x QA + 1x | farm-valley.json)",
        fill=(240, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 36, 46, 255),
            outline=(70, 80, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(56, 65, 79, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(80, 92, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(80, 92, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 48, 60, 255), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 230, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(168, 178, 192, 255))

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

    verify_against_catalog("fm04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
