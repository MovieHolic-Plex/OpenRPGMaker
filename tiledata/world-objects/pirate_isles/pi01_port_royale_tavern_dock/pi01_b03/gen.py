#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b03.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b03
Title: 해적 선장실 해도탁자·지구본·타륜·보물궤짝·선장침대 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "pirate-isles.json"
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


# ---------------------------------------------------------------------------
# 1. pi-w01-cap-map (4x2 = 64x32, formClass B)
# Ornate mahogany captain chart table spread with parchment sea map, brass dividers, spyglass, and wax seal.
# ---------------------------------------------------------------------------
def make_cap_map() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    cr = R["cream"]
    sw = R["straw"]
    tl = R["teal"]
    gl = R["glass"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]

    # Turned mahogany legs & H-stretcher frame beneath chart table (y=22..28)
    for lx in (7, 20, 41, 54):
        c.rect(lx, 22, lx + 2, 28, ch[3])
        c.vline(lx, 22, 28, ch[5])
        c.px(lx + 1, 28, rt[5])  # brass foot ferrule
    c.hline(9, 54, 25, ch[2])

    # 3/4 Ornate mahogany tabletop (x=4..59, y=5..17) + front chart-drawer apron (y=18..22)
    c.poly([(7, 5), (56, 5), (59, 16), (4, 16)], ch[4])
    c.hline(7, 56, 5, ch[6])
    c.poly([(8, 6), (55, 6), (57, 15), (6, 15)], mp[2])  # inlaid dark mahogany field
    # Brass corner L-brackets on tabletop corners
    for bx, by in ((7, 5), (55, 5), (4, 16), (58, 16)):
        c.rect(bx, by, bx + 1, by, rt[5])

    # Front chart-drawer cabinet apron (3 wide map drawers with brass pulls)
    c.rect(5, 17, 58, 22, ch[3])
    c.hline(4, 59, 17, ch[5])
    c.hline(5, 58, 22, dw[1])
    for dx0 in (8, 24, 40):
        c.rect(dx0, 18, dx0 + 13, 21, mp[2])
        c.frame(dx0, 18, dx0 + 13, 21, ch[4])
        c.hline(dx0 + 5, dx0 + 7, 19, rt[5])

    # Unrolled cream parchment sea chart spread across table center (x=15..45, y=6..15)
    c.poly([(17, 6), (44, 6), (46, 15), (15, 15)], cr[5])
    c.vline(16, 7, 14, sw[4])  # curled left scroll edge
    c.vline(45, 7, 14, sw[3])  # curled right scroll edge
    # Painted turquoise sea & tan island archipelago + dotted navigation route + crimson 'X'
    c.rect(19, 8, 42, 13, cr[4])
    c.ellipse(24, 10, 3.2, 1.8, tl[3])
    c.ellipse(35, 11, 4.0, 2.0, tl[3])
    c.rect(23, 10, 25, 11, sw[3])  # island
    c.rect(34, 10, 37, 11, sw[3])  # treasure island
    for rx_dot in range(26, 34, 2):
        c.px(rx_dot, 11, rd[2])
    c.px(36, 10, rd[4])  # red X spot!
    c.px(19, 13, rt[4])  # tiny compass rose drawn on chart

    # Crimson wax seal & ribbon tail pinning lower-right corner of sea map (x=42..44, y=13..15)
    c.rect(42, 13, 43, 14, rd[3])
    c.px(42, 13, rd[4])
    c.px(44, 15, rd[2])

    # Rolled spare parchment scroll on left side of table (x=9..13, y=8..14)
    c.line(10, 8, 12, 14, cr[5])
    c.line(11, 8, 13, 14, sw[4])
    c.px(11, 11, rd[3])  # red ribbon band

    # Gleaming brass dividers (calipers) resting atop upper-right of chart (x=37..41, y=7..10)
    c.line(39, 7, 37, 10, rt[6])
    c.line(39, 7, 41, 10, rt[5])

    # Collapsible brass-and-leather spyglass telescope & pocket compass on right (x=48..55, y=8..14)
    c.line(49, 9, 54, 13, rt[5])
    c.line(50, 9, 52, 11, mp[3])  # leather barrel wrap
    c.px(55, 13, gl[5])           # glass objective lens glint
    c.ellipse(49, 13.5, 1.8, 1.3, rt[5])
    c.px(49, 13, gl[6])

    c.shadow_under(6, 57, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(39, 7, yl[5])
    c.px_if_opaque(54, 13, yl[5])
    c.px_if_opaque(14, 19, yl[5])
    c.px_if_opaque(30, 19, yl[5])
    c.px_if_opaque(46, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-cap-glb (2x2 = 32x32, formClass B)
# Antique ivory-and-teal terrestrial globe cradled in a carved walnut floor stand with brass meridian ring.
# ---------------------------------------------------------------------------
def make_cap_glb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    ch = R["cha"]
    dw = R["darkwood"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    sw = R["straw"]
    rt = R["rooftile"]
    yl = R["yellow"]

    # Carved four-legged walnut floor stand & turned central finial (x=7..24, y=15..28)
    for lx in (8, 15, 22):
        c.rect(lx, 17, lx + 1, 28, wd[3] if lx != 22 else dw[2])
        if lx == 8:
            c.vline(lx, 17, 28, ch[5])
    # Cross stretcher shelf & turned compass finial at bottom center
    c.hline(9, 22, 24, wd[4])
    c.hline(9, 22, 25, dw[2])
    c.rect(14, 22, 17, 25, ch[5])
    c.px(15, 23, rt[5])

    # Rear half of carved walnut horizon ring
    c.ellipse_ring(15.5, 15.0, 9.2, 3.2, wd[3], 48)

    # Terrestrial globe sphere (cx=15.5, cy=12.5, r=6.8) — antique teal seas + parchment continents
    for y in range(5, 21):
        for x in range(8, 24):
            dx = (x - 15.5) / 6.8
            dy = (y - 12.5) / 6.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                light = -dx * 0.6 - dy * 0.6
                # Deterministic continent blobs (Americas left, Old World upper-right)
                is_land = (
                    (-0.65 <= dx <= -0.15 and -0.45 <= dy <= 0.45)
                    or (0.10 <= dx <= 0.72 and -0.55 <= dy <= 0.20)
                    or (0.20 <= dx <= 0.50 and 0.20 <= dy <= 0.55)
                )
                if is_land:
                    col = cr[5] if light > 0.2 else (sw[4] if light > -0.2 else sw[2])
                else:
                    col = tl[4] if light > 0.25 else (tl[3] if light > -0.2 else gl[1])
                c.px(x, y, col)
    # Equator line across globe
    c.hline(9, 21, 13, rt[4])

    # Gleaming tilted brass meridian ring encircling globe vertically
    c.ellipse_ring(15.5, 12.5, 7.3, 7.4, rt[5], 56)
    c.px(15, 4, rt[6])  # north pole brass finial

    # Front half of carved walnut horizon ring wrapping foreground of globe (y=15..18)
    for ang_i in range(0, 33):
        ang = math.pi * ang_i / 32.0
        hx = int(round(15.5 + 9.2 * math.cos(ang)))
        hy = int(round(15.0 + 3.2 * math.sin(ang)))
        c.px(hx, hy, ch[5] if hx < 17 else wd[3])
        c.px(hx, hy + 1, dw[2])

    c.shadow_under(7, 24, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(12, 8, cr[6])
    c.px_if_opaque(15, 5, yl[5])
    c.px_if_opaque(10, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-cap-bed (3x3 = 48x48, formClass B)
# Carved teak captain cabin four-poster bunk draped in crimson curtains with brass corner posts.
# ---------------------------------------------------------------------------
def make_cap_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    rt = R["rooftile"]
    yl = R["yellow"]

    # Rear draped crimson velvet curtains & carved arched mahogany headboard (x=7..40, y=12..25)
    c.rect(7, 12, 40, 25, rd[1])
    # Arched carved headboard panel
    c.poly([(11, 16), (23, 13), (36, 16), (36, 24), (11, 24)], mp[2])
    c.hline(14, 33, 15, ch[5])
    c.rect(22, 14, 25, 16, rt[5])  # gilded captain crest on headboard

    # Plump ivory linen twin pillows against headboard (y=20..24)
    for px0 in (11, 25):
        c.rect(px0, 20, px0 + 10, 24, cr[5])
        c.hline(px0 + 1, px0 + 9, 20, cr[6])
        c.hline(px0, px0 + 10, 24, cr[3])

    # 3/4 Mattress & quilted crimson-and-gold brocade bedspread (x=6..41, y=24..37)
    c.hline(8, 39, 24, cr[6])  # folded ivory top sheet turn-down
    c.hline(8, 39, 25, cr[4])
    c.poly([(7, 26), (40, 26), (41, 35), (6, 35)], rd[3])
    # Diamond gold brocade quilting across bedspread top
    for gy in range(27, 35, 3):
        for gx in range(9 + (gy % 2) * 2, 39, 5):
            c.px(gx, gy, rt[5])
            c.px(gx + 1, gy, rd[4])
    # Front hanging bedspread valance & gold trim border
    c.rect(6, 35, 41, 37, rd[2])
    c.hline(6, 41, 36, rt[5])

    # Carved teak footboard & under-bunk captain sea-chest drawers (x=6..41, y=38..43)
    c.rect(6, 38, 41, 43, ch[3])
    c.hline(6, 41, 38, ch[5])
    for dx0 in (10, 25):
        c.rect(dx0, 39, dx0 + 11, 42, mp[2])
        c.frame(dx0, 39, dx0 + 11, 42, ch[4])
        c.hline(dx0 + 4, dx0 + 6, 40, rt[5])  # brass drawer pull

    # Four tall turned teak corner posts + gathered crimson velvet tie-back curtains!
    # Rear posts peek behind canopy; front posts span full height y=6..44
    for fx, is_left in ((5, True), (40, False)):
        c.rect(fx, 6, fx + 2, 44, ch[4] if is_left else wd[3])
        c.vline(fx, 6, 44, ch[6] if is_left else ch[4])
        # Brass ball finial atop post
        c.rect(fx, 3, fx + 2, 5, rt[5])
        c.px(fx, 3, rt[6])
        # Gathered crimson curtain swag tied to front post with gold cord (y=13..32)
        cx_in = fx + 3 if is_left else fx - 3
        x_a, x_b = min(fx + 1, cx_in), max(fx + 1, cx_in)
        c.rect(x_a, 13, x_b, 28, rd[3] if is_left else rd[2])
        c.hline(fx, x_b, 22, yl[4])  # golden curtain tieback sash

    # 3/4 Carved teak overhead canopy tester frame & crimson velvet canopy roof (x=5..42, y=4..13)
    c.poly([(8, 4), (39, 4), (42, 9), (5, 9)], rd[2])
    c.frame(8, 4, 39, 4, ch[5])
    c.poly([(9, 5), (38, 5), (40, 8), (7, 8)], rd[3])
    # Carved teak canopy cornice & scalloped crimson-and-gold valance (y=9..13)
    c.rect(5, 9, 42, 10, ch[4])
    c.hline(5, 42, 9, ch[6])
    for vx in range(6, 42):
        drop = 3 if (vx % 5) in (1, 2, 3) else 2
        for dy in range(1, drop + 1):
            c.px(vx, 10 + dy, rd[3] if dy < drop else rt[5])

    c.shadow_under(5, 42, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(5, 3, yl[5])
    c.px_if_opaque(40, 3, yl[5])
    c.px_if_opaque(23, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-cap-dsk (3x2 = 48x32, formClass B)
# Polished captain writing desk topped with leather ship logbook, feather quill, inkwell, and flintlock pistol.
# ---------------------------------------------------------------------------
def make_cap_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    fl = R["foliage"]
    cr = R["cream"]
    rt = R["rooftile"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    wh = R["white"]
    rd = R["red"]

    # Recessed dark center kneehole backdrop (x=16..31, y=18..26)
    c.rect(16, 18, 31, 26, dw[1])

    # Left & right mahogany drawer pedestals + center top drawer (y=16..28)
    c.rect(5, 16, 16, 28, ch[3])
    c.rect(31, 16, 42, 28, ch[3])
    c.rect(17, 16, 30, 19, ch[3])
    # Center drawer brass keyhole
    c.rect(18, 17, 29, 18, mp[2])
    c.px(23, 17, rt[5])
    # Three stacked drawers on each pedestal with brass handles
    for px0 in (6, 32):
        for dy0 in (17, 21, 25):
            c.rect(px0, dy0, px0 + 8, dy0 + 2, mp[2])
            c.hline(px0, px0 + 8, dy0, ch[4])
            c.hline(px0 + 3, px0 + 5, dy0 + 1, rt[5])

    # 3/4 Polished mahogany desktop with emerald tooled-leather writing blotter (x=4..43, y=7..15)
    c.poly([(6, 7), (41, 7), (43, 15), (4, 15)], ch[4])
    c.hline(6, 41, 7, ch[6])
    c.hline(4, 43, 15, ch[5])
    c.poly([(10, 8), (37, 8), (38, 14), (9, 14)], fl[2])
    c.hline(10, 37, 8, fl[3])

    # Desktop items:
    # 1) Brass candlestick with glowing wax candle on left (x=7..10, y=2..11)
    c.ellipse(8.5, 11, 2.0, 1.0, rt[4])
    c.vline(8, 8, 10, rt[5])
    c.rect(8, 5, 9, 7, cr[5])
    c.px(8, 3, og[4])
    c.px(8, 2, yl[5])

    # 2) Open leather-bound ship's logbook in center (x=16..27, y=8..13)
    c.rect(16, 8, 27, 13, rd[2])
    c.rect(17, 9, 21, 12, cr[5])
    c.rect(22, 9, 26, 12, cr[6])
    c.hline(18, 20, 10, dw[2])
    c.hline(23, 25, 10, dw[2])
    c.vline(21, 12, 14, rd[4])  # red bookmark ribbon

    # 3) Brass inkwell + tall white feather quill rising upper-right of logbook (x=28..33, y=3..11)
    c.rect(28, 9, 30, 11, rt[5])
    c.px(29, 9, ink)
    c.line(29, 9, 33, 3, wh[5])
    c.line(30, 8, 33, 4, wh[6])

    # 4) Brass-mounted flintlock pistol resting on right side of desk (x=34..40, y=10..14)
    c.line(34, 11, 39, 11, st[5])  # steel barrel
    c.line(37, 12, 40, 14, ch[5])  # curved walnut grip
    c.px(40, 14, rt[6])            # brass butt-cap

    c.shadow_under(5, 16, 29, 29, R["stone"][1])
    c.shadow_under(31, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(8, 2, wh[6])
    c.px_if_opaque(8, 3, yl[5])
    c.px_if_opaque(29, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-cap-chs (2x2 = 32x32, formClass B)
# Open iron-banded mahogany pirate treasure chest overflowing with gold doubloons, ruby necklace, and chalice.
# ---------------------------------------------------------------------------
def make_cap_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    kr = R["kuro"]
    st = R["steel"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]

    # Open vaulted dome chest lid tilted back at top (x=5..26, y=3..13)
    c.poly([(7, 3), (24, 3), (26, 8), (5, 8)], mp[3])
    c.hline(8, 23, 3, ch[5])
    # Iron lid straps on open top
    for sx in (6, 15, 24):
        c.vline(sx, 4, 12, kr[2])
        c.px(sx, 4, st[4])
    # Dark crimson velvet-lined lid interior cavity (x=6..25, y=8..13)
    c.rect(6, 8, 25, 13, dw[1])
    c.frame(6, 8, 25, 13, st[3])

    # Overflowing glittering mound of gold doubloons, golden chalice & emeralds (x=6..25, y=10..17)
    c.ellipse(15.5, 15.0, 9.2, 3.2, rt[4])
    c.ellipse(15.5, 14.2, 8.0, 2.6, og[4])
    for gx, gy, col_g in (
        (9, 14, yl[4]), (12, 13, rt[6]), (15, 12, yl[5]), (18, 13, rt[6]),
        (21, 14, yl[4]), (14, 15, rt[6]), (17, 15, yl[5]), (23, 15, og[5]),
    ):
        c.px(gx, gy, col_g)
    # Golden jeweled chalice sticking up from left side of treasure pile (x=9..12, y=10..15)
    c.rect(9, 10, 12, 12, rt[5])
    c.vline(9, 10, 12, yl[5])
    c.px(10, 13, rt[4])
    c.hline(9, 11, 14, rt[6])
    # Sparkling emerald/turquoise gem on right
    c.rect(20, 12, 21, 13, tl[4])
    c.px(20, 12, tl[5])

    # Heavy iron-bound mahogany chest lower box (x=5..26, y=16..27)
    c.rect(5, 16, 26, 27, mp[2])
    c.hline(5, 26, 16, ch[5])
    c.hline(5, 26, 21, dw[2])  # plank seam
    # Forged iron corner & center straps with rivets
    for sx in (5, 6, 11, 20, 25, 26):
        c.vline(sx, 16, 27, kr[2])
    for sx in (5, 11, 20, 25):
        c.px(sx, 17, st[4])
        c.px(sx, 24, st[4])

    # Golden pirate lock escutcheon plate in front center (x=14..17, y=18..22)
    c.rect(14, 18, 17, 22, rt[5])
    c.vline(14, 18, 22, rt[6])
    c.px(15, 20, dw[0])  # keyhole

    # Vivid crimson ruby necklace draping out over front right lip of chest! (x=18..23, y=15..22)
    ruby_pts = [(19, 15), (18, 17), (19, 19), (21, 20), (22, 18), (22, 16)]
    for rx_p, ry_p in ruby_pts:
        c.px(rx_p, ry_p, rd[3])
    c.px(20, 21, rd[4])  # ruby pendant drop
    c.px(19, 18, rd[5])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline treasure sparkles!
    c.px_if_opaque(10, 10, R["white"][6])
    c.px_if_opaque(15, 13, R["white"][6])
    c.px_if_opaque(17, 14, yl[5])
    c.px_if_opaque(20, 20, rd[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-cap-whl (2x2 = 32x32, formClass B)
# Polished teak and brass ship steering wheel mounted on carved helm pedestal.
# ---------------------------------------------------------------------------
def make_cap_whl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    mp = R["maple"]
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Bolted teak helm deck plinth & rear rope-drum housing (x=7..24, y=15..28)
    c.poly([(8, 24), (23, 24), (25, 27), (6, 27)], wd[4])
    c.hline(6, 25, 28, dw[2])
    # Rear steering-rope drum visible behind wheel spokes
    c.rect(18, 14, 23, 24, wd[3])
    for ry in range(15, 23, 2):
        c.hline(19, 22, ry, sw[4])
    # Front carved A-frame helm pedestal column (x=12..19, y=16..26)
    c.poly([(13, 15), (18, 15), (20, 26), (11, 26)], ch[4])
    c.vline(13, 16, 25, ch[5])
    c.px(9, 26, rt[5])   # brass deck bolt
    c.px(22, 26, rt[5])

    # 8-Spoke polished teak & brass ship's steering wheel (cx=14.5, cy=13.0, outer r=7.5 + handles to r=10)
    cx, cy = 14.5, 13.0
    for i in range(8):
        ang = i * (math.pi / 4.0)
        x_tip = int(round(cx + 9.8 * math.cos(ang)))
        y_tip = int(round(cy + 9.5 * math.sin(ang)))
        c.line(int(cx), int(cy), x_tip, y_tip, ch[5] if math.cos(ang) < 0.3 else mp[3])
        c.px(x_tip, y_tip, rt[5])  # brass handle tip cap

    # Concentric outer & inner teak wheel rims
    c.ellipse_ring(cx, cy, 7.2, 7.0, mp[2], 64)
    c.ellipse_ring(cx, cy, 6.5, 6.3, ch[5], 60)
    c.ellipse_ring(cx, cy, 3.8, 3.7, ch[4], 36)

    # Gleaming solid brass central nave hub
    c.ellipse(cx, cy, 2.3, 2.2, rt[5])
    c.px(14, 12, rt[6])

    c.shadow_under(6, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(14, 12, R["white"][6])
    c.px_if_opaque(14, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-cap-cab (2x3 = 32x48, formClass B)
# Leaded-glass captain curiosities cabinet displaying gilded goblets, coral branch, and ship-in-a-bottle.
# ---------------------------------------------------------------------------
def make_cap_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    gl = R["glass"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    pk = R["pink"]
    cr = R["cream"]
    bl = R["blue"]
    wh = R["white"]

    # 3/4 Carved mahogany crown cornice & top plane (x=4..27, y=4..9)
    c.poly([(6, 4), (25, 4), (27, 7), (4, 7)], ch[4])
    c.hline(6, 25, 4, ch[6])
    c.rect(4, 8, 27, 9, mp[2])
    # Brass finial ornament atop cornice center
    c.rect(15, 2, 16, 4, rt[5])
    c.px(15, 2, rt[6])

    # Upper vitrine body & dark interior shelves (x=5..26, y=10..32)
    c.rect(5, 10, 26, 32, ch[3])
    c.vline(5, 10, 32, ch[5])
    c.rect(7, 11, 24, 31, gl[1])  # deep glass-backed interior
    # Three interior wooden display shelves (y=17, 24, 31)
    for sy in (17, 24, 31):
        c.hline(7, 24, sy, ch[4])

    # Curiosities displayed behind glass:
    # Top shelf (y=12..16): Gilded looted goblets & blue-and-white Ming porcelain vase
    c.rect(9, 13, 11, 15, rt[5])
    c.px(10, 16, rt[4])
    c.px(9, 13, yl[5])
    c.rect(19, 12, 22, 16, cr[6])
    c.px(20, 14, bl[4])
    c.px(21, 15, bl[3])

    # Middle shelf (y=19..23): Branching pink/crimson sea coral & silver ewer
    c.line(10, 23, 10, 20, rd[4])
    c.px(8, 20, pk[4])
    c.px(9, 21, rd[4])
    c.px(12, 20, pk[4])
    c.px(11, 21, rd[3])
    c.rect(19, 20, 21, 23, wh[4])
    c.px(19, 20, wh[6])

    # Bottom shelf (y=26..30): Miniature ship-in-a-bottle!
    c.rect(9, 27, 21, 30, gl[3])
    c.hline(10, 19, 27, gl[5])
    c.px(22, 28, ch[5])  # bottle cork
    c.hline(12, 17, 29, mp[3])  # tiny hull
    c.rect(13, 28, 14, 28, cr[6])  # tiny white sails
    c.rect(16, 28, 17, 28, cr[6])

    # Twin leaded-glass door mullions & diagonal glass reflections
    c.vline(15, 10, 32, ch[4])
    c.vline(16, 10, 32, mp[2])
    c.px(14, 21, rt[5])  # brass door knobs
    c.px(17, 21, rt[5])
    c.line(8, 14, 10, 12, gl[5])
    c.line(18, 22, 20, 20, gl[5])

    # Lower carved mahogany two-drawer base cabinet & bracket feet (x=4..27, y=33..44)
    c.rect(4, 33, 27, 42, ch[3])
    c.hline(4, 27, 33, ch[5])
    for dx0 in (6, 17):
        c.rect(dx0, 35, dx0 + 8, 40, mp[2])
        c.frame(dx0, 35, dx0 + 8, 40, ch[4])
        c.hline(dx0 + 3, dx0 + 5, 37, rt[5])
    # Bracket feet
    c.rect(5, 43, 8, 44, dw[2])
    c.rect(23, 43, 26, 44, dw[2])

    c.shadow_under(5, 26, 45, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 13, wh[6])
    c.px_if_opaque(15, 2, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-cap-prt (1x2 = 16x32, formClass A)
# Carved wooden T-perch stand with a vivid crimson-and-gold macaw parrot and brass feed cup.
# ---------------------------------------------------------------------------
def make_cap_prt() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    ch = R["cha"]
    wd = R["wood"]
    cd = R["cedar"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    kr = R["kuro"]

    # Turned wooden pedestal floor base (cx=7.5, cy=27.5)
    c.ellipse(7.5, 27.5, 4.8, 2.0, wd[3])
    c.ellipse(7.2, 27.0, 3.6, 1.4, ch[5])

    # Slender turned wooden stand pole (x=7..8, y=14..27)
    c.vline(7, 14, 27, ch[5])
    c.vline(8, 14, 27, wd[3])
    c.hline(6, 9, 20, rt[5])  # brass decorative collar ring

    # Horizontal T-perch wooden crossbar + gleaming brass seed/water cup on right (y=12..14)
    c.hline(2, 13, 13, cd[5])
    c.hline(2, 13, 14, wd[3])
    c.rect(11, 11, 13, 12, rt[5])
    c.px(11, 11, yl[5])

    # Vivid scarlet-and-gold Pirate Macaw Parrot perched at x=4..9, y=3..22!
    # Long crimson & cobalt-blue tail feathers hanging behind/below T-bar (y=15..23)
    c.vline(7, 15, 22, rd[3])
    c.vline(8, 15, 23, bl[3])
    c.px(8, 21, tl[4])

    # Scarlet head & plump chest (x=5..9, y=3..12)
    c.rect(5, 3, 8, 6, rd[4])
    c.px(5, 3, rd[5])
    # Curved ivory & black hooked parrot beak facing left (x=3..4, y=4..6)
    c.px(4, 4, cr[6])
    c.px(3, 5, cr[5])
    c.px(4, 5, kr[2])
    # White eye patch & dark pupil
    c.px(6, 4, cr[6])
    c.px(6, 5, rd[3])
    # Scarlet breast + golden-yellow & teal/blue folded wing plumage (y=7..12)
    c.rect(5, 7, 9, 12, rd[3])
    c.vline(5, 7, 11, rd[4])
    # Wing stripes: gold upper shoulder -> emerald teal -> cobalt blue flight tips
    c.rect(7, 7, 9, 8, rt[6])
    c.px(7, 9, yl[5])
    c.rect(8, 9, 9, 10, tl[4])
    c.rect(8, 11, 10, 12, bl[4])
    # Claws gripping T-perch
    c.px(6, 13, kr[3])
    c.px(8, 13, kr[3])

    c.shadow_under(3, 12, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(11, 11, R["white"][6])
    c.px_if_opaque(7, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-cap-chr (2x2 = 32x32, formClass B)
# Deep crimson leather captain armchair studded with brass tacks and carved wooden armrests.
# ---------------------------------------------------------------------------
def make_cap_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    rt = R["rooftile"]
    yl = R["yellow"]

    # Arched carved mahogany crest rail & wingback frame (x=7..24, y=3..18)
    c.poly([(9, 3), (22, 3), (24, 6), (7, 6)], ch[4])
    c.hline(10, 21, 3, ch[6])
    c.rect(7, 6, 24, 18, mp[2])

    # Plush diamond-tufted deep-crimson leather high backrest (x=9..22, y=6..17)
    c.rect(9, 6, 22, 17, rd[2])
    c.rect(10, 6, 20, 15, rd[3])
    # Tufted leather dimples & highlights
    for ty in (8, 12):
        for tx in (12, 16, 19):
            c.px(tx, ty, mp[1])
            c.px(tx - 1, ty - 1, rd[4])
    # Vertical rows of gleaming brass upholstery tacks along backrest sides
    for ty in range(7, 17, 2):
        c.px(9, ty, rt[5])
        c.px(22, ty, rt[4])

    # Carved scrolled mahogany armrests on left & right (x=5..9 and x=22..26, y=14..21)
    c.rect(5, 15, 8, 17, ch[5])
    c.rect(6, 17, 8, 22, ch[4])
    c.px(5, 16, rt[5])  # scroll brass rosette

    c.rect(23, 15, 26, 17, ch[4])
    c.rect(23, 17, 25, 22, ch[3])
    c.px(26, 16, rt[4])

    # 3/4 Cushioned crimson leather seat & brass-tacked front rail (x=8..23, y=17..23)
    c.poly([(9, 17), (22, 17), (23, 21), (8, 21)], rd[3])
    c.hline(9, 21, 18, rd[4])
    c.rect(7, 22, 24, 23, mp[2])
    for tx in range(8, 24, 2):
        c.px(tx, 22, rt[5])

    # Four carved cabriole legs on brass caster wheels (y=24..28)
    for lx, col_l in ((7, ch[4]), (11, dw[2]), (19, dw[2]), (23, ch[3])):
        c.rect(lx, 24, lx + 1, 27, col_l)
        c.px(lx, 28, rt[5])

    c.shadow_under(6, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 7, yl[5])
    c.px_if_opaque(10, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-cap-rug (4x3 = 64x48, formClass C, decal=True)
# Flat woven burgundy-and-gold captain cabin floor carpet embroidered with an eight-point compass rose.
# ---------------------------------------------------------------------------
def make_cap_rug() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    cr = R["cream"]

    # Flat woven floor carpet (FLAT FLOOR DECAL — harmonious woven tones, zero box outline/shadow)
    # Golden knotted fringe tufts along left (x=2..3) & right (x=60..61) ends
    for fy in range(5, 43, 2):
        c.hline(2, 3, fy, yl[3] if fy % 4 == 1 else sw[3])
        c.hline(60, 61, fy, yl[3] if fy % 4 == 1 else sw[3])

    # Outer burgundy weave selvedge & navy-gold nautical border (x=4..59, y=4..43)
    c.rect(4, 4, 59, 43, mp[2])
    c.frame(5, 5, 58, 42, ch[5])
    c.rect(6, 6, 57, 41, nv[1])
    # Woven golden rope-chain motif inside navy border band
    for bx in range(8, 56, 3):
        c.px(bx, 7, yl[3])
        c.px(bx + 1, 8, ch[5])
        c.px(bx, 40, yl[3])
        c.px(bx + 1, 39, ch[5])
    for by in range(9, 39, 3):
        c.px(7, by, yl[3])
        c.px(8, by + 1, ch[5])
        c.px(56, by, yl[3])
        c.px(55, by + 1, ch[5])

    # Inner golden rule & rich burgundy-crimson carpet field (x=10..53, y=10..37)
    c.frame(9, 9, 54, 38, ch[5])
    c.rect(10, 10, 53, 37, mp[2])
    # Subtle woven warp/weft texture across burgundy field
    for y in range(10, 38):
        for x in range(10, 54):
            if (x + y) % 4 == 0:
                c.px(x, y, rd[1])

    # Four corner golden anchor/fleur ornaments inside field
    for cx_c, cy_c in ((13, 13), (50, 13), (13, 34), (50, 34)):
        c.hline(cx_c - 1, cx_c + 1, cy_c, ch[5])
        c.vline(cx_c, cy_c - 1, cy_c + 1, yl[3])

    # Foreshortened 3/4 Eight-Point Nautical Compass Rose in center (cx=31.5, cy=23.5)
    cx, cy = 31.5, 23.5
    # Outer & inner embroidered compass rings
    c.ellipse_ring(cx, cy, 14.5, 10.0, ch[5], 80)
    c.ellipse_ring(cx, cy, 12.5, 8.5, nv[2], 72)
    c.ellipse(cx, cy, 6.5, 4.5, nv[1])

    # Intercardinal 4 diagonal star points (NE, NW, SE, SW)
    diag_tips = [(22, 16), (41, 16), (41, 31), (22, 31)]
    for tx, ty in diag_tips:
        c.poly([(cx, cy - 2), (tx, ty), (cx + 2 if tx > cx else cx - 2, cy)], ch[5])
        c.line(int(cx), int(cy), tx, ty, yl[3])

    # Cardinal 4 principal star points (N, S, W, E) — dual-shaded gold & cream!
    # North point
    c.poly([(31, 12), (28, 23), (31, 23)], yl[4])
    c.poly([(32, 12), (35, 23), (32, 23)], ch[5])
    # South point
    c.poly([(31, 35), (28, 24), (31, 24)], ch[5])
    c.poly([(32, 35), (35, 24), (32, 24)], sw[3])
    # West point
    c.poly([(15, 23), (31, 20), (31, 23)], yl[4])
    c.poly([(15, 24), (31, 24), (31, 26)], ch[5])
    # East point
    c.poly([(48, 23), (32, 20), (32, 23)], yl[3])
    c.poly([(48, 24), (32, 24), (32, 26)], ch[4])

    # Center brass-gold medallion hub
    c.ellipse(cx, cy, 2.5, 1.8, rd[2])
    c.rect(31, 23, 32, 24, yl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-cap-map", 4, 2, "Class B", make_cap_map),
    ("pi-w01-cap-glb", 2, 2, "Class B", make_cap_glb),
    ("pi-w01-cap-bed", 3, 3, "Class B", make_cap_bed),
    ("pi-w01-cap-dsk", 3, 2, "Class B", make_cap_dsk),
    ("pi-w01-cap-chs", 2, 2, "Class B", make_cap_chs),
    ("pi-w01-cap-whl", 2, 2, "Class B", make_cap_whl),
    ("pi-w01-cap-cab", 2, 3, "Class B", make_cap_cab),
    ("pi-w01-cap-prt", 1, 2, "Class A", make_cap_prt),
    ("pi-w01-cap-chr", 2, 2, "Class B", make_cap_chr),
    ("pi-w01-cap-rug", 4, 3, "Class C (decal)", make_cap_rug),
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
    cell_w, cell_h = 320, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (13, 23, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b03 Captain's Cabin Furniture & Booty (4x QA | pirate-isles.json)",
        fill=(235, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 244
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 62, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 86, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 86, 102, 255))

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

        draw.rectangle(list(box1), fill=(36, 46, 60, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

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

    verify_against_catalog("pi01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
