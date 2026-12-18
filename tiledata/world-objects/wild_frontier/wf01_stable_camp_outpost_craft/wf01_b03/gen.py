#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b03.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b03
Title: 행상인 마차·노점·약초상·화살상·여행가판 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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
# 1. wf-w01-trd-wgn (5x3 = 80x48, Class C)
# Hooped cream-canvas covered frontier merchant wagon hung with pots, glowing lanterns, and supply barrels.
# ---------------------------------------------------------------------------
def make_trd_wgn() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    md = R["midori"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    sw = R["straw"]

    # Partial far-side spoked wheels peeking behind undercarriage
    c.ellipse_ring(25, 34, 6, 5, wd[2], 32)
    c.ellipse_ring(56, 35, 5, 4, wd[2], 32)

    # Rear strapped supply barrel on tail rack (left x=4..11, y=22..33)
    c.rect(5, 23, 11, 32, wd[3])
    c.vline(5, 24, 31, cd[4])
    c.hline(5, 11, 25, st[3])
    c.hline(5, 11, 30, st[2])
    c.line(5, 23, 11, 32, sw[4])

    # Hooped 3/4 cream-canvas covered wagon hood (x=11..62, y=4..24)
    for x in range(11, 61):
        # Slight prairie-schooner saddle dip in middle, flared front & rear peaks
        t = (x - 11) / 49.0
        flare = int(round(2.0 * (2.0 * abs(t - 0.5)) ** 2))
        y_top = 6 - flare
        for y in range(y_top, 25):
            # Cylindrical top-left sunlight gradient across arched canvas roof
            rel = (y - y_top) / max(1, 24 - y_top)
            if rel < 0.22:
                col = cr[6]
            elif rel < 0.50:
                col = cr[5]
            elif rel < 0.78:
                col = cr[4]
            else:
                col = cr[3]
            c.px(x, y, col)

    # Five ribbed canvas hoop seams + subtle stitched canvas patch
    for hx in (17, 26, 36, 46, 55):
        t = (hx - 11) / 49.0
        y_top = 6 - int(round(2.0 * (2.0 * abs(t - 0.5)) ** 2))
        c.vline(hx, y_top, 24, cr[2])
        c.vline(hx + 1, y_top, 23, cr[5])
    # Stitched tan canvas repair patch on upper side
    c.rect(29, 11, 34, 15, R["kinari"][3])
    c.frame(29, 11, 34, 15, cr[2])

    # 3/4 Front oval canvas hood opening on right (cx=60, cy=15, rx=4, ry=10) showing interior cargo
    c.ellipse(60, 15, 4, 10, cr[4])
    c.ellipse(60, 16, 3, 8.5, dw[1])
    # Peek of driver bench & red trade chest inside wagon mouth
    c.rect(58, 19, 62, 23, cd[4])
    c.rect(58, 15, 61, 18, rd[3])
    c.px(59, 16, yl[4])

    # Heavy panelled timber wagon box & forest-green merchant side trim (x=10..64, y=24..34)
    c.rect(10, 24, 64, 34, wd[3])
    c.hline(10, 64, 24, cd[5])
    c.rect(13, 26, 58, 31, md[3])
    c.hline(13, 58, 26, md[4])
    for rib_x in range(16, 58, 8):
        c.vline(rib_x, 25, 33, cd[4])

    # Hanging cast-iron skillet, copper kettle & coiled rope on wagon side rail
    c.ellipse(29, 28, 2.5, 2.5, st[2])
    c.px(28, 27, st[4])
    c.vline(29, 24, 26, st[3])
    c.ellipse(41, 28, 2.2, 2.0, og[3])
    c.px(40, 27, yl[4])
    c.ellipse_ring(49, 28, 2.2, 2.5, sw[4], 20)

    # Glowing brass trail lantern hung at front-right hood post (x=62..66, y=13..20)
    c.hline(61, 64, 12, st[3])
    c.rect(63, 14, 65, 18, og[4])
    c.hline(63, 65, 13, yl[3])
    c.hline(62, 66, 19, yl[2])

    # Twin timber hitch shafts & whiffletree crossbar extending right (x=64..76, y=31..37)
    c.line(64, 31, 75, 34, wd[3])
    c.line(64, 33, 76, 36, cd[4])
    c.vline(72, 32, 37, cd[5])

    # Foreground large rear spoked wheel (cx=21, cy=36, r=7) & front wheel (cx=53, cy=37, r=6)
    for wcx, wcy, wr in ((21, 36, 7.0), (53, 37, 6.0)):
        c.ellipse(wcx, wcy, wr, wr, st[2])
        c.ellipse(wcx, wcy, wr - 1.2, wr - 1.2, cd[4])
        c.ellipse(wcx, wcy, wr - 2.6, wr - 2.6, dw[1])
        ri = int(wr - 2)
        c.hline(wcx - ri, wcx + ri, wcy, cd[4])
        c.vline(wcx, wcy - ri, wcy + ri, cd[4])
        c.line(wcx - ri + 1, wcy - ri + 1, wcx + ri - 1, wcy + ri - 1, wd[4])
        c.line(wcx - ri + 1, wcy + ri - 1, wcx + ri - 1, wcy - ri + 1, wd[4])
        c.rect(wcx - 1, wcy - 1, wcx + 1, wcy + 1, yl[3])

    c.shadow_under(11, 66, 43, 44, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline warm lantern flame & brass wheel hub highlights
    c.px_if_opaque(64, 15, cr[6])
    c.px_if_opaque(64, 16, yl[5])
    c.px_if_opaque(64, 17, og[5])
    c.px_if_opaque(21, 35, yl[5])
    c.px_if_opaque(53, 36, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-trd-hrb (3x2 = 48x32, Class B)
# Rustic wooden trailside herbalist stall stocked with emerald herbs, red mushrooms, and colored elixir vials.
# ---------------------------------------------------------------------------
def make_trd_hrb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    md = R["midori"]
    fl = R["foliage"]
    rd = R["red"]
    gl = R["glass"]
    gn = R["green"]
    cr = R["cream"]
    sw = R["straw"]

    # Upright sapling posts & top herb-drying pole (y=4..16)
    for px0 in (6, 40):
        c.rect(px0, 4, px0 + 1, 27, wd[3])
        c.vline(px0, 4, 27, cd[5])
    c.hline(5, 42, 5, cd[5])
    c.hline(5, 42, 6, wd[3])

    # Hanging upside-down dried herb & flower bundles along top pole
    for hx, hcol, tip_c in ((12, fl[4], fl[5]), (18, md[4], cr[5]), (25, fl[3], rd[4]), (32, fl[4], R["yellow"][4]), (37, md[3], R["pink"][4])):
        c.vline(hx, 7, 8, sw[4])
        c.poly([(hx, 8), (hx + 2, 12), (hx - 2, 12)], hcol)
        c.px(hx, 12, tip_c)

    # 3/4 Plank stall table top (y=15..21) with draped moss-green herbalist cloth
    c.poly([(5, 15), (42, 15), (44, 21), (3, 21)], cd[4])
    c.poly([(11, 15), (36, 15), (37, 24), (10, 24)], md[3])
    c.hline(11, 36, 15, md[4])
    # Table apron & legs
    c.rect(5, 22, 42, 24, wd[3])
    c.rect(10, 22, 37, 24, md[2])
    c.rect(6, 25, 8, 28, wd[2])
    c.rect(39, 25, 41, 28, wd[2])

    # Left: Wicker basket overflowing with red-capped spotted forest mushrooms (x=6..14, y=14..20)
    c.ellipse(10, 19, 4, 2, sw[3])
    for mx, my in ((8, 17), (11, 16), (13, 18)):
        c.ellipse(mx, my, 1.8, 1.4, rd[3])
        c.px(mx - 1, my, cr[6])

    # Center: Stone mortar & pestle + crate of fresh emerald herb leaves (x=16..27)
    c.ellipse(18, 18, 2.5, 1.8, R["stone"][4])
    c.line(18, 17, 20, 14, R["stone"][6])
    c.rect(22, 16, 28, 20, wd[2])
    c.ellipse(25, 17, 3, 2, fl[4])
    c.px(24, 16, fl[6])
    c.px(26, 17, gn[4])

    # Right: Row of corked ruby, mana-cyan & emerald glass elixir vials (x=30..41, y=13..19)
    vials = [(31, rd[3], rd[5]), (35, gl[4], gl[6]), (39, gn[3], gn[5])]
    for vx, vbase, vhi in vials:
        c.rect(vx - 1, 15, vx + 1, 19, vbase)
        c.px(vx, 14, cd[5])  # Cork stopper
        c.px(vx - 1, 16, vhi)

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline bright potion glass specular glints
    c.px_if_opaque(30, 16, R["white"][6])
    c.px_if_opaque(34, 16, gl[6])
    c.px_if_opaque(38, 16, gn[5])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-trd-bow (3x2 = 48x32, Class B)
# Canvas-shaded frontier outfitter table displaying recurve bows, feathered arrow quivers, and wooden shields.
# ---------------------------------------------------------------------------
def make_trd_bow() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    fl = R["foliage"]
    ch = R["cha"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]

    # Corner canopy posts & sloped cream/forest-green lean-to sun shade (y=3..9)
    for px0 in (6, 40):
        c.rect(px0, 7, px0 + 1, 27, wd[3])
    c.poly([(6, 3), (41, 3), (43, 9), (4, 9)], cr[4])
    c.hline(6, 41, 3, cr[6])
    c.rect(4, 8, 43, 9, fl[3])

    # 3/4 Outfitter display table (y=15..27)
    c.poly([(5, 15), (42, 15), (43, 20), (4, 20)], cd[4])
    c.hline(5, 42, 15, cd[5])
    c.rect(5, 21, 42, 25, wd[3])
    c.rect(6, 25, 8, 28, wd[2])
    c.rect(39, 25, 41, 28, wd[2])

    # Two recurve frontier hunting bows displayed on table left & center (x=8..27, y=11..19)
    for bx, by in ((9, 17), (18, 18)):
        c.line(bx, by, bx + 4, by - 4, cd[5])
        c.line(bx + 4, by - 4, bx + 9, by, cd[5])
        c.hline(bx + 1, bx + 8, by, cr[5])  # Taut bowstring
        c.px(bx + 4, by - 4, ch[2])          # Leather grip wrap

    # Two upright stitched-leather quivers bristling with feathered arrows on right (x=30..39, y=10..19)
    for qx, fcol in ((31, rd[4]), (36, R["white"][6])):
        c.rect(qx, 13, qx + 2, 19, ch[3])
        c.vline(qx, 13, 19, ch[4])
        c.line(qx, 12, qx - 1, 9, cd[5])
        c.line(qx + 2, 12, qx + 3, 9, cd[5])
        c.px(qx - 1, 9, fcol)
        c.px(qx + 3, 9, fcol)

    # Two iron-rimmed round frontier wooden shields leaning against front of table
    for scx, qcol in ((15, fl[3]), (28, rd[3])):
        c.ellipse(scx, 24, 4.5, 4.5, st[3])
        c.ellipse(scx, 24, 3.3, 3.3, cd[4])
        c.rect(scx - 2, 22, scx, 24, qcol)
        c.rect(scx, 24, scx + 2, 26, qcol)
        c.rect(scx - 1, 23, scx + 1, 25, st[5])  # Central iron boss

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(15, 23, st[6])
    c.px_if_opaque(28, 23, st[6])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-trd-fod (3x2 = 48x32, Class B)
# Roadside timber provision booth brimming with golden cheese wheels, honey jars, bread loaves, and berries.
# ---------------------------------------------------------------------------
def make_trd_fod() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    fw = R["floorwood"]

    # Corner canopy posts & warm amber/cream striped provision awning (y=3..9)
    for px0 in (6, 40):
        c.rect(px0, 7, px0 + 1, 27, wd[3])
    for y in range(3, 9):
        t = (y - 3) / 5.0
        xl = int(round(6 - 2 * t))
        xr = int(round(41 + 2 * t))
        for x in range(xl, xr + 1):
            ramp = og if ((x - xl) // 4) % 2 == 0 else cr
            c.px(x, y, ramp[5 if y <= 4 else 4])
    c.hline(4, 43, 9, og[2])

    # 3/4 Timber counter box (top y=15..20, panelled front y=21..27)
    c.poly([(5, 15), (42, 15), (43, 20), (4, 20)], cd[4])
    c.hline(5, 42, 15, cd[5])
    c.rect(5, 21, 42, 27, wd[3])
    c.rect(8, 23, 21, 26, cd[3])
    c.rect(26, 23, 39, 26, cd[3])

    # Left: Thick golden frontier cheese wheel with wedge cut out (x=8..15, y=14..19)
    c.ellipse(11.5, 18, 3.8, 2.0, og[3])
    c.ellipse(11.5, 16.5, 3.8, 2.0, yl[4])
    c.px(10, 16, yl[5])
    c.rect(12, 16, 14, 18, og[4])  # Cut cheese wedge interior

    # Center-left: Two crusty golden-brown sourdough bread loaves (x=17..25, y=15..19)
    c.ellipse(20, 17, 3.2, 1.8, fw[4])
    c.hline(19, 21, 16, cd[6])
    c.ellipse(23, 18.5, 2.8, 1.6, fw[3])
    c.hline(22, 24, 18, cd[5])

    # Center-right: Pair of glazed amber honey pots with cream cloth covers (x=27..33, y=13..19)
    for hx in (28, 32):
        c.ellipse(hx, 17.5, 2.0, 2.0, og[4])
        c.hline(hx - 1, hx + 1, 15, cr[6])
        c.px(hx, 16, yl[5])  # Dripping golden honey glint

    # Right: Woven basket brimming with crimson & wild blackberries (x=35..41, y=15..19)
    c.ellipse(38, 18.5, 3.2, 1.6, R["straw"][3])
    for bx, by, bcol in ((36, 17, rd[4]), (38, 16, mp[2]), (40, 17, rd[3]), (37, 18, rd[5]), (39, 18, mp[3])):
        c.px(bx, by, bcol)

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(28, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-trd-gem (2x2 = 32x32, Class B)
# Compact traveler gem-trader folding table glittering with amber chunks, sapphires, and brass scale.
# ---------------------------------------------------------------------------
def make_trd_gem() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]

    # X-frame folding cedar table legs (y=18..28)
    c.line(6, 18, 13, 28, wd[3])
    c.line(13, 18, 6, 28, cd[4])
    c.line(18, 18, 25, 28, wd[2])
    c.line(25, 18, 18, 28, cd[3])

    # 3/4 Folding table top draped with deep navy velvet appraisal cloth & gold fringe (y=11..20)
    c.poly([(5, 11), (26, 11), (28, 17), (3, 17)], cd[4])
    c.poly([(7, 11), (24, 11), (25, 20), (6, 20)], nv[2])
    c.hline(7, 24, 11, nv[3])
    for fx in range(7, 25, 2):
        c.px(fx, 21, yl[4])

    # Left: Raw glowing golden amber chunks (x=7..12, y=12..16)
    c.poly([(8, 15), (10, 11), (12, 15)], og[4])
    c.px(9, 13, yl[4])
    c.rect(7, 15, 8, 16, og[3])

    # Center: Faceted blue sapphire crystal cluster & ruby uncut stone (x=13..19, y=10..16)
    c.poly([(14, 15), (15, 10), (17, 15)], bl[4])
    c.vline(15, 11, 14, gl[5])
    c.rect(17, 14, 19, 16, rd[3])
    c.px(18, 14, rd[5])

    # Right: Miniature brass gem balance scale (x=20..25, y=8..16)
    c.vline(22, 8, 15, yl[4])
    c.hline(20, 24, 9, yl[4])
    c.px(20, 12, yl[3])
    c.px(24, 12, yl[3])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline jewel & amber crystal glints
    c.px_if_opaque(15, 11, R["white"][6])
    c.px_if_opaque(15, 12, gl[6])
    c.px_if_opaque(10, 12, yl[5])
    c.px_if_opaque(18, 14, R["pink"][5])
    c.px_if_opaque(22, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-trd-bag (2x2 = 32x32, Class B)
# Oversized strapped canvas-and-wicker wandering peddler pack stuffed with rugs, kettles, and scrolls.
# ---------------------------------------------------------------------------
def make_trd_bag() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    cr = R["cream"]
    ch = R["cha"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # Diagonal wooden peddler walking staff strapped behind pack
    c.line(6, 4, 25, 28, cd[5])

    # Rolled patterned trade rug strapped horizontally across very top (x=7..24, y=4..9)
    c.rect(8, 5, 23, 9, rd[3])
    c.hline(8, 23, 5, rd[4])
    for rx in (11, 15, 19):
        c.vline(rx, 5, 9, tl[4])
    # Spiral rug roll end on left
    c.ellipse(8, 7, 2, 2.2, cr[5])
    c.px(8, 7, rd[3])

    # Bulging cream-canvas middle sack + rolled parchment scrolls sticking out left (y=9..18)
    c.line(5, 11, 8, 13, cr[6])
    c.line(5, 9, 8, 11, cr[5])
    c.ellipse(15.5, 14, 7.5, 5, cr[4])
    c.ellipse(14.5, 13.5, 5.5, 3.8, cr[5])

    # Woven wicker lower basket trunk base (x=8..23, y=17..27)
    c.rect(9, 17, 22, 27, sw[3])
    for wy in range(18, 27, 2):
        for wx in range(10, 22, 3):
            c.px(wx, wy, sw[4])
            c.px(wx + 1, wy, cd[3])

    # Twin vertical brown-leather harness straps with brass buckles
    for sx in (12, 19):
        c.vline(sx, 5, 27, ch[3])
        c.px(sx, 15, yl[4])

    # Copper tea kettle & tin pan dangling from right side of pack (x=22..27, y=14..22)
    c.ellipse(24.5, 18, 2.5, 2.2, og[3])
    c.px(24, 17, yl[4])
    c.ellipse(24, 23, 2.0, 2.2, st[4])

    c.shadow_under(7, 25, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(12, 15, yl[5])
    c.px_if_opaque(19, 15, yl[5])
    c.px_if_opaque(24, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-trd-keg (2x2 = 32x32, Class B)
# Pair of banded oak cider and freshwater travel barrels resting on timber chocks with tin cups.
# ---------------------------------------------------------------------------
def make_trd_keg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]

    # Heavy notched dark-timber cradle chocks at base (y=23..28)
    c.rect(4, 24, 27, 27, wd[2])
    c.hline(4, 27, 24, cd[3])

    def draw_keg(x0: int, x1: int, y_top: int, y_bot: int) -> None:
        mid_x = (x0 + x1) * 0.5
        rx = (x1 - x0) * 0.5
        # 3/4 Barrel body staves + iron hoops + front circular head
        c.rect(x0, y_top + 2, x1, y_bot - 2, wd[4])
        c.rect(x0, y_top + 2, int(mid_x), y_bot - 2, cd[4])
        c.ellipse(mid_x, y_top + 2, rx, 2.2, cd[5])  # Top rounded stave crown
        c.hline(x0, x1, y_top + 4, st[3])
        c.hline(x0, x1, y_top + 8, st[2])
        # Front round oak barrel head facing viewer-bottom
        c.ellipse(mid_x, y_bot - 3, rx, 3.5, wd[3])
        c.ellipse(mid_x, y_bot - 3, rx - 1, 2.6, cd[4])

    # Left barrel: Apple Cider keg with red apple stencil & brass tap spigot (x=4..14, y=10..25)
    draw_keg(4, 14, 10, 25)
    c.px(9, 21, rd[4])  # Red apple stencil on head
    c.rect(8, 23, 9, 25, yl[4])  # Brass spigot

    # Right barrel: Freshwater barrel with open bung & tin travel cups perched atop (x=17..27, y=11..26)
    draw_keg(17, 27, 11, 26)
    c.px(22, 14, gl[5])  # Water gleam at open top bung
    # Wooden ladle handle sticking up + two gleaming tin cups
    c.line(22, 13, 25, 8, cd[5])
    c.rect(11, 8, 13, 11, st[4])
    c.vline(11, 8, 11, st[6])
    c.rect(18, 9, 20, 12, st[4])
    c.vline(18, 9, 12, st[6])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(9, 24, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-trd-rug (2x3 = 32x48, Class B)
# Wooden frame rack displaying patterned wool frontier blankets and tanned deer pelts.
# ---------------------------------------------------------------------------
def make_trd_rug() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    tl = R["teal"]
    og = R["orange"]
    cr = R["cream"]
    ch = R["cha"]
    rd = R["red"]

    # Tall A-frame timber blanket display stand + bottom slatted shelf (x=4..27, y=5..44)
    for px0 in (5, 25):
        c.rect(px0, 5, px0 + 1, 43, wd[3])
        c.vline(px0, 5, 43, cd[5])
    c.rect(4, 7, 27, 8, cd[5])   # Upper display bar
    c.rect(4, 21, 27, 22, cd[4])  # Middle display bar
    c.rect(6, 39, 25, 41, wd[3])  # Bottom shelf

    # Upper bar: Patterned teal, amber & cream frontier wool blanket (x=8..23, y=7..20)
    c.rect(8, 7, 23, 19, tl[3])
    c.hline(8, 23, 7, tl[5])
    c.hline(8, 23, 11, og[4])
    c.hline(8, 23, 16, og[3])
    # Woven cream diamond motif across center band
    for dx in (11, 15, 19):
        c.px(dx, 13, cr[6])
        c.hline(dx - 1, dx + 1, 14, cr[5])
        c.px(dx, 15, cr[6])
    for fx in range(8, 24, 2):
        c.px(fx, 20, cr[5])

    # Middle bar: Warm spotted tan-and-cream tanned frontier deer pelt (x=9..23, y=21..37)
    c.poly([(10, 21), (22, 21), (23, 33), (19, 37), (13, 37), (9, 33)], ch[4])
    c.poly([(10, 21), (17, 21), (16, 35), (11, 33)], ch[5])
    # Cream fawn spots & pale belly trim
    for sx, sy in ((12, 25), (15, 24), (19, 26), (13, 29), (17, 28), (15, 32), (19, 31)):
        c.px(sx, sy, cr[6])
    c.vline(10, 24, 32, cr[5])

    # Folded crimson wool blanket stack on bottom shelf
    c.rect(9, 38, 17, 40, rd[3])
    c.hline(9, 17, 38, rd[4])

    c.shadow_under(4, 27, 43, 44, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-trd-sgn (2x3 = 32x48, Class B)
# Tall trailside merchant pennant pole flying a bright amber-and-teal trade banner with bell.
# ---------------------------------------------------------------------------
def make_trd_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    cr = R["cream"]

    # Trailside stone cairn & small wooden supply crate at pole base (y=36..44)
    c.ellipse(11, 42, 6, 2.5, sn[3])
    c.ellipse(10, 41, 4.5, 2, sn[4])
    c.rect(14, 37, 20, 42, cd[3])
    c.frame(14, 37, 20, 42, wd[2])
    c.hline(14, 20, 37, cd[5])

    # Tall peeled-cedar merchant pole (x=10..12, y=4..41) + top finial
    c.rect(10, 5, 12, 41, wd[3])
    c.vline(10, 5, 41, cd[5])
    c.rect(10, 3, 12, 4, yl[4])

    # Horizontal cross-arm extending left (bell) & right (trade pennant) at y=8..9
    c.rect(5, 8, 26, 9, cd[4])
    c.hline(5, 26, 8, cd[5])

    # Left hook: Gleaming bronze trade bell (x=5..8, y=10..14)
    c.vline(6, 10, 11, R["steel"][3])
    c.rect(5, 12, 7, 13, yl[4])
    c.hline(4, 8, 14, og[3])

    # Right arm: Long fluttering amber-gold & teal swallowtail trade banner (x=15..25, y=10..33)
    c.poly([(15, 10), (25, 10), (24, 31), (20, 27), (16, 32)], og[4])
    c.poly([(15, 10), (20, 10), (20, 27), (16, 32)], yl[4])
    # Teal chevron header & embroidered trade coin emblem
    c.rect(15, 10, 25, 14, tl[3])
    c.rect(15, 10, 20, 14, tl[4])
    c.ellipse(20, 20, 2.2, 2.2, tl[3])
    c.px(20, 20, cr[6])

    c.shadow_under(5, 21, 43, 44, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(6, 12, R["white"][6])
    c.px_if_opaque(11, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-trd-trk (4x2 = 64x32, Class B, decal=True)
# Flat parallel muddy wagon-wheel ruts and scattered pebbles pressed across a frontier dirt road.
# ---------------------------------------------------------------------------
def make_trd_trk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ea = R["earth"]
    sl = R["soil"]
    sn = R["stone"]
    sw = R["straw"]
    gl = R["glass"]

    # Flat ground decal: twin parallel slightly curving muddy wheel ruts (NO 3D box, NO drop shadow, NO ink ring)
    for x in range(4, 60):
        # Gentle organic S-sway of frontier trail
        sway = int(round(1.4 * math.sin(x / 11.0)))
        for base_y in (10, 21):
            ry = base_y + sway
            # Pushed-up soft dirt shoulders above & below rut
            c.px(x, ry - 2, ea[2])
            c.px(x, ry - 1, ea[1])
            # Deep muddy wheel trough center (2px wide)
            c.px(x, ry, sl[1])
            c.px(x, ry + 1, sl[2])
            # Sunlit lower dirt ridge catching top-left light
            c.px(x, ry + 2, ea[4])
            if x % 3 == 0:
                c.px(x, ry + 3, ea[3])
            # Iron-tire spoke/lug compression ticks inside mud rut
            if x % 5 == 0:
                c.px(x, ry, sl[0])
            # Occasional damp puddle glint inside deep wheel rut
            if x in (16, 17, 38, 39, 40):
                c.px(x, ry + 1, gl[3] if base_y == 21 else sn[4])

    # Tapered track entry/exit ends so decal blends organically onto any dirt/grass road
    for ex in (3, 60):
        c.px(ex, 10, ea[2])
        c.px(ex, 21, ea[2])

    # Scattered small trail pebbles & crushed dry straw between/beside ruts
    pebbles = [
        (11, 15, sn[4]), (19, 16, ea[3]), (26, 14, sn[3]), (33, 17, sn[5]),
        (45, 15, ea[3]), (52, 16, sn[4]), (14, 6, sn[3]), (48, 26, sn[4]),
    ]
    for px0, py0, pcol in pebbles:
        c.rect(px0, py0, px0 + 1, py0, pcol)

    for x0, y0, x1, y1 in ((21, 15, 24, 16), (36, 14, 39, 13), (50, 7, 53, 8)):
        c.line(x0, y0, x1, y1, sw[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-trd-wgn", 5, 3, "Class C", make_trd_wgn),
    ("wf-w01-trd-hrb", 3, 2, "Class B", make_trd_hrb),
    ("wf-w01-trd-bow", 3, 2, "Class B", make_trd_bow),
    ("wf-w01-trd-fod", 3, 2, "Class B", make_trd_fod),
    ("wf-w01-trd-gem", 2, 2, "Class B", make_trd_gem),
    ("wf-w01-trd-bag", 2, 2, "Class B", make_trd_bag),
    ("wf-w01-trd-keg", 2, 2, "Class B", make_trd_keg),
    ("wf-w01-trd-rug", 2, 3, "Class B", make_trd_rug),
    ("wf-w01-trd-sgn", 2, 3, "Class B", make_trd_sgn),
    ("wf-w01-trd-trk", 4, 2, "Class B (decal)", make_trd_trk),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 21, 18, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Wild Frontier - Batch wf01_b03 Covered Merchant Wagon & Trailside Stalls (4x QA | fable-city.json)",
        fill=(244, 236, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 32, 28, 255),
            outline=(86, 76, 66, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 48, 44, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 58, 52, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 78, 70, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 78, 70, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 106, 92, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 36, 255), outline=(126, 112, 96, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(190, 176, 158, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
