#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI03 batch pi03_b05.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b05
Title: 항구 교역 은행·세관·창고·사탕수수·럼주 증류소 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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
# 1. pi-w03-trd-stl (3x3 = 48x48, formClass B)
# Gleaming hammered-copper island rum pot still with swan-neck condenser coil over brick furnace.
# ---------------------------------------------------------------------------
def make_trd_stl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    br = R["brick"]
    ak = R["aka"]
    og = R["orange"]
    yl = R["yellow"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    tl = R["teal"]
    rd = R["red"]

    # Timber floor skids under condenser barrel (right side x=28..44, y=40..43)
    c.rect(28, 41, 44, 43, wd[2])
    c.hline(28, 44, 41, cd[3])

    # Brick kiln furnace base on left (3/4 rounded masonry cylinder x=4..27, y=24..43)
    c.poly([(6, 24), (25, 24), (27, 28), (4, 28)], br[4])
    c.hline(6, 25, 24, br[5])
    c.rect(4, 28, 27, 42, br[3])
    c.ellipse(15.5, 42, 11.5, 2.2, br[2])
    # Brick courses & sunlit left masonry curvature
    for y in range(29, 42):
        for x in range(4, 28):
            if c.get_alpha(x, y) == 255:
                if x < 9:
                    c.px(x, y, br[4])
                elif x > 22:
                    c.px(x, y, br[1])
                if (y - 28) % 3 == 0:
                    c.px(x, y, br[1])
    for row_i, by in enumerate(range(29, 42, 3)):
        off = 2 if (row_i % 2 == 1) else 0
        for bx in range(6 + off, 26, 5):
            c.vline(bx, by, min(42, by + 2), br[1])
    # Stone top coping rim around copper pot
    c.ellipse_ring(15.5, 26, 11.5, 2.8, R["stone"][3], 48)
    c.hline(7, 22, 24, R["stone"][4])

    # Arched cast-iron firebox mouth with blazing embers (x=10..20, y=33..42)
    c.rect(10, 35, 20, 42, st[1])
    c.ellipse(15, 35, 5, 2.5, st[1])
    c.frame(10, 35, 20, 42, st[2])
    # Firebox bed of glowing coals
    c.rect(12, 36, 18, 41, rd[1])
    c.rect(13, 37, 17, 40, og[3])
    c.hline(13, 17, 39, og[4])
    c.hline(14, 16, 38, yl[4])
    # Iron fire-grate bars across mouth
    for gx in (13, 15, 17):
        c.vline(gx, 36, 41, st[0])

    # Hammered-copper bulbous pot belly seated in furnace (cx=15.5, y=13..27)
    c.ellipse(15.5, 20.5, 9.8, 7.0, ak[4])
    c.ellipse(14.0, 19.5, 7.2, 5.2, ak[5])
    c.ellipse(12.2, 18.2, 4.5, 3.3, ak[6])
    # Shaded right copper hemisphere
    for y in range(14, 27):
        for x in range(20, 26):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, ak[2] if x > 22 else ak[3])
    # Riveted copper waist seam & pressure gauge dial
    c.hline(7, 24, 21, ak[2])
    c.hline(7, 23, 20, ak[6])
    for rx in range(8, 24, 3):
        c.px(rx, 20, yl[4])
    # Small brass thermometer dial on front-left
    c.rect(17, 16, 19, 18, yl[3])
    c.px(18, 17, R["white"][5])

    # Bolted brass neck flange & onion-dome copper helmet (y=5..14)
    c.rect(12, 12, 19, 14, yl[2])
    c.hline(12, 19, 12, yl[4])
    c.ellipse(15.5, 9.0, 4.8, 3.8, ak[4])
    c.ellipse(14.5, 8.2, 3.0, 2.4, ak[6])

    # Sweeping copper swan-neck vapor pipe arching over into condenser tub (x=15..36, y=3..18)
    swan_pts = [
        (15, 5), (17, 4), (20, 3), (24, 3), (28, 4), (32, 6), (35, 9), (36, 13), (36, 18)
    ]
    for i in range(len(swan_pts) - 1):
        x0, y0 = swan_pts[i]
        x1, y1 = swan_pts[i + 1]
        c.line(x0, y0 + 2, x1, y1 + 2, ak[2])
        c.line(x0, y0 + 1, x1, y1 + 1, ak[5])
        c.line(x0, y0, x1, y1, ak[6])
    # Brass union collar midway along swan-neck
    c.vline(26, 3, 6, yl[4])
    c.vline(27, 3, 6, yl[2])

    # Right 3/4 oak worm-tub condenser barrel (x=29..43, y=16..41)
    c.rect(30, 19, 42, 39, wd[3])
    c.ellipse(36, 39, 6.2, 2.2, wd[2])
    # Vertical oak staves shading
    for x in range(30, 43):
        col_stave = cd[4] if x < 33 else (wd[4] if x < 37 else (wd[3] if x < 40 else wd[1]))
        c.vline(x, 19, 39, col_stave)
        if (x - 30) % 3 == 0:
            c.vline(x, 20, 39, wd[1])
    # Iron barrel hoops
    for hy in (23, 30, 36):
        c.hline(30, 42, hy, st[3])
        c.hline(30, 42, hy + 1, st[1])
        c.px(32, hy, st[5])
    # 3/4 Open barrel water top showing turquoise cooling water & submerged copper coil
    c.ellipse(36, 19, 6.5, 2.8, cd[4])
    c.ellipse(36, 19, 5.2, 2.0, tl[2])
    c.hline(33, 39, 18, tl[4])
    # Copper condenser coil spiral visible in water + vapor pipe entry
    c.hline(34, 38, 19, ak[5])
    c.px(35, 20, ak[6])
    c.vline(36, 14, 19, ak[5])
    c.vline(37, 14, 19, ak[3])

    # Brass distillate outlet spigot & small rum catch bucket at front-right (x=31..38, y=36..44)
    c.hline(31, 33, 35, yl[4])
    c.px(31, 36, yl[3])
    c.vline(31, 37, 39, R["glass"][6])  # Clear spirit trickle
    # Small copper-hooped catch bucket
    c.rect(28, 39, 34, 44, cd[3])
    c.vline(29, 39, 44, cd[4])
    c.hline(28, 34, 41, ak[5])
    c.ellipse(31, 39, 3.0, 1.2, R["glass"][5])

    c.shadow_under(5, 44, 43, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing furnace embers & hammered copper specular glints
    c.px_if_opaque(14, 38, R["white"][6])
    c.px_if_opaque(15, 38, yl[5])
    c.px_if_opaque(16, 39, og[5])
    c.px_if_opaque(14, 39, og[5])
    c.px_if_opaque(11, 17, ak[7])
    c.px_if_opaque(12, 17, R["white"][6])
    c.px_if_opaque(14, 8, ak[7])
    c.px_if_opaque(22, 3, ak[7])
    c.px_if_opaque(34, 18, tl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-trd-prs (3x2 = 48x32, formClass B)
# Heavy hardwood sugarcane crushing roller press dripping sweet golden juice into an oak collection tub.
# ---------------------------------------------------------------------------
def make_trd_prs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    gn = R["green"]
    ch = R["cha"]

    # Rear timber uprights of 3/4 press frame (x=9..31, y=6..24)
    c.rect(10, 7, 12, 24, wd[2])
    c.rect(28, 7, 30, 24, wd[2])
    c.hline(9, 31, 8, wd[3])

    # Left sugarcane feed chute & fresh green jointed cane stalks feeding into rollers (x=2..14, y=10..19)
    c.poly([(3, 14), (12, 16), (12, 19), (3, 17)], cd[3])
    c.line(3, 11, 13, 15, gn[4])
    c.line(2, 13, 13, 16, gn[3])
    c.line(4, 15, 13, 17, R["midori"][5])
    for nx, ny in ((5, 12), (8, 13), (6, 15), (10, 16)):
        c.px(nx, ny, yl[4])

    # Trio of heavy fluted bronze-and-iron vertical crushing rollers (x=13..27, y=10..21)
    for rx0, is_brass in ((13, False), (18, True), (23, False)):
        ramp = ch if is_brass else st
        c.rect(rx0, 11, rx0 + 3, 20, ramp[3])
        c.vline(rx0, 11, 20, ramp[5])
        c.vline(rx0 + 1, 11, 20, ramp[4])
        c.vline(rx0 + 3, 11, 20, ramp[1])
        # Fluted crushing grooves
        for gy in (13, 16, 19):
            c.hline(rx0 + 1, rx0 + 2, gy, ramp[2])
        # Upper interlocking toothed iron cogwheel above top beam (y=6..9)
        c.rect(rx0, 7, rx0 + 3, 9, st[3])
        c.hline(rx0, rx0 + 3, 7, st[5])
        c.px(rx0 - 1, 8, st[4])
        c.px(rx0 + 4, 8, st[2])

    # Top 3/4 heavy hardwood cap beam & bolted iron journal plates (x=6..33, y=9..12)
    c.poly([(8, 9), (32, 9), (33, 11), (6, 11)], cd[4])
    c.hline(8, 32, 9, cd[5])
    c.hline(6, 33, 12, wd[2])
    for bx in (14, 19, 24):
        c.rect(bx, 10, bx + 1, 11, st[4])

    # Central iron king-axle & long timber sweep lever extending top-right (x=18..41, y=2..7)
    c.rect(19, 3, 21, 7, st[3])
    c.vline(19, 3, 7, st[5])
    c.line(15, 5, 39, 3, cd[5])
    c.line(15, 6, 39, 4, wd[3])
    c.rect(38, 3, 40, 5, st[4])

    # Slanted golden cane-juice catch tray & pouring lip (x=8..35, y=21..24)
    c.poly([(9, 21), (34, 22), (35, 24), (8, 23)], wd[3])
    c.line(10, 21, 34, 22, yl[4])
    c.line(12, 22, 35, 23, og[4])

    # Front two heavy timber frame legs with iron bolt brackets (x=6..9 and x=29..32, y=10..28)
    for lx in (6, 29):
        c.rect(lx, 11, lx + 2, 28, wd[3])
        c.vline(lx, 11, 28, cd[4])
        c.vline(lx + 2, 11, 28, dw[2])
        c.hline(lx, lx + 2, 16, st[3])
        c.hline(lx, lx + 2, 24, st[3])
    c.hline(8, 29, 25, wd[2])

    # Right oak juice collection tub brimming with sweet golden cane juice (x=33..45, y=19..28)
    c.rect(34, 21, 44, 28, wd[3])
    for tx in range(34, 45):
        c.vline(tx, 21, 28, cd[4] if tx < 37 else (wd[3] if tx < 42 else wd[1]))
    c.hline(34, 44, 24, st[3])
    c.hline(34, 44, 27, st[2])
    c.ellipse(39, 21, 5.2, 2.2, cd[4])
    c.ellipse(39, 21, 4.0, 1.5, og[4])
    c.hline(36, 41, 20, yl[4])
    # Golden juice stream dripping from spout into tub
    c.vline(35, 23, 25, yl[5])
    c.px(36, 21, yl[5])

    c.shadow_under(6, 44, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(19, 13, yl[5])
    c.px_if_opaque(35, 23, R["white"][6])
    c.px_if_opaque(38, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-trd-bnk (4x2 = 64x32, formClass B)
# Polished mahogany port merchant bank teller counter with brass grille bars, coin stacks, and ledger.
# ---------------------------------------------------------------------------
def make_trd_bnk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    ms = R["moss"]

    # Dark teller interior backdrop behind brass security grille (x=7..56, y=5..15)
    c.rect(7, 5, 56, 15, dw[1])

    # 3/4 Polished mahogany counter top plane (y=14..19)
    c.poly([(5, 14), (58, 14), (60, 19), (3, 19)], ch[4])
    c.hline(5, 58, 14, ch[6])
    c.hline(4, 59, 15, ch[5])
    c.hline(3, 60, 19, ch[2])
    # Green velvet teller counting pads under the two windows
    c.rect(12, 15, 25, 18, ms[2])
    c.hline(12, 25, 15, ms[3])
    c.rect(38, 15, 51, 18, ms[2])
    c.hline(38, 51, 15, ms[3])

    # Counter front mahogany elevation with 3 coffered panels & brass corner inlays (y=20..29)
    c.rect(4, 20, 59, 29, wd[2])
    c.hline(3, 60, 20, ch[3])
    c.hline(4, 59, 29, dw[1])
    for px0, px1 in ((7, 20), (24, 39), (43, 56)):
        c.rect(px0, 22, px1, 27, ch[3])
        c.frame(px0, 22, px1, 27, wd[1])
        c.hline(px0 + 1, px1 - 1, 22, ch[5])
        c.px(px0 + 1, 23, yl[3])
        c.px(px1 - 1, 23, yl[3])
    # Center guild brass medallion on front panel
    c.ellipse(31.5, 24.5, 2.2, 2.0, yl[3])
    c.px(31, 24, yl[5])

    # Upper mahogany security screen frame & 3 carved pilasters (y=2..16)
    c.rect(6, 3, 57, 5, ch[4])
    c.hline(5, 58, 3, ch[6])
    c.hline(6, 57, 5, dw[2])
    for mx in (6, 30, 55):
        c.rect(mx, 3, mx + 2, 16, ch[4])
        c.vline(mx, 3, 16, ch[6])
        c.vline(mx + 2, 3, 16, wd[1])
        # Brass finial acorn atop each pilaster
        c.rect(mx, 1, mx + 2, 2, yl[4])

    # Vertical polished brass grille bars & twin arched teller pass-through windows
    # Left window bay: x=9..29; Right window bay: x=33..54
    for bay_x0, bay_x1, win_x0, win_x1 in ((9, 29, 15, 23), (33, 54, 40, 48)):
        c.hline(bay_x0, bay_x1, 9, yl[3])
        for bx in range(bay_x0 + 1, bay_x1, 3):
            if win_x0 <= bx <= win_x1:
                c.vline(bx, 6, 9, yl[4])
            else:
                c.vline(bx, 6, 15, yl[4])
                c.px(bx, 6, yl[5])
        # Brass arch frame around teller pass-through opening (y=9..15)
        c.vline(win_x0, 10, 15, yl[3])
        c.vline(win_x1, 10, 15, yl[3])
        c.hline(win_x0, win_x1, 10, yl[4])

    # Props on counter top:
    # 1) Open merchant ledger & quill at left window (x=13..21, y=15..18)
    c.rect(13, 16, 16, 18, cr[5])
    c.rect(17, 16, 20, 18, cr[4])
    c.vline(16, 16, 18, ch[2])
    c.px(14, 17, wd[2])
    c.px(18, 17, wd[2])
    # 2) Stacked gold doubloon towers in center (x=24..28, y=13..18)
    for cx_c, ch_h in ((25, 3), (27, 4), (29, 2)):
        c.vline(cx_c, 18 - ch_h, 18, yl[3])
        c.px(cx_c, 18 - ch_h, yl[5])
    # 3) Brass bullion coin scale + tied red velvet pouch at right window (x=41..52)
    c.vline(44, 11, 17, yl[4])
    c.hline(41, 47, 12, yl[4])
    c.hline(40, 42, 15, yl[3])
    c.hline(46, 48, 15, yl[3])
    c.ellipse(51, 17, 2.0, 1.8, R["red"][3])
    c.px(51, 15, yl[4])

    c.shadow_under(4, 59, 30, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass & gold coin glints
    c.px_if_opaque(27, 14, R["white"][6])
    c.px_if_opaque(25, 15, yl[5])
    c.px_if_opaque(44, 11, R["white"][6])
    c.px_if_opaque(7, 1, yl[5])
    c.px_if_opaque(31, 1, yl[5])
    c.px_if_opaque(56, 1, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-trd-bln (2x2 = 32x32, formClass B)
# Heavy slatted timber vault pallet stacked neatly with gleaming stamped gold and silver bullion bars.
# ---------------------------------------------------------------------------
def make_trd_bln() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    cw = R["coolwhite"]

    # Heavy 3/4 slatted hardwood vault pallet (x=2..29, y=21..29)
    c.poly([(5, 21), (28, 21), (29, 25), (2, 25)], dw[2])
    # Four top pallet deck slats with dark gaps
    for sy in (21, 23, 25):
        c.hline(4 - (sy - 21) // 2, 28 + (sy - 21) // 4, sy, cd[4])
    # Front pallet stringer beam & 3 heavy skid blocks
    c.rect(2, 26, 29, 28, wd[3])
    c.hline(2, 29, 26, cd[4])
    for sx in (3, 14, 25):
        c.rect(sx, 27, sx + 3, 29, dw[1])
        c.hline(sx, sx + 3, 27, wd[2])

    def draw_ingot(x0: int, y0: int, w_bar: int, is_gold: bool) -> None:
        """Draw a single 3/4 beveled trapezoidal bullion bar (top 3px, front 3px, right side 2px)."""
        if is_gold:
            c_top, c_hi, c_fr, c_rt, c_mark = yl[4], yl[5], og[3], og[2], og[1]
        else:
            c_top, c_hi, c_fr, c_rt, c_mark = cw[4], cw[5], st[4], st[2], st[1]
        # Top beveled trapezoid
        c.hline(x0 + 1, x0 + w_bar - 1, y0, c_hi)
        c.hline(x0, x0 + w_bar - 1, y0 + 1, c_top)
        c.hline(x0, x0 + w_bar, y0 + 2, c_top)
        # Stamped royal mint mark on top face
        c.px(x0 + w_bar // 2, y0 + 1, c_mark)
        # Sloped front trapezoid face
        c.hline(x0, x0 + w_bar, y0 + 3, c_fr)
        c.hline(x0 - 1, x0 + w_bar, y0 + 4, c_fr)
        # Right bevel shadow & dark base crease
        c.vline(x0 + w_bar, y0 + 1, y0 + 4, c_rt)
        c.hline(x0 - 1, x0 + w_bar, y0 + 5, dw[1])

    # Back/Left stacked pyramid of GOLD bullion bars (3 tiers)
    # Tier 1 (bottom gold row on pallet, y=18..23)
    draw_ingot(4, 18, 6, True)
    draw_ingot(11, 18, 6, True)
    # Tier 2 (middle gold row, y=13..18)
    draw_ingot(5, 13, 6, True)
    draw_ingot(12, 13, 6, True)
    # Tier 3 (top gold crown bar, y=8..13)
    draw_ingot(8, 8, 7, True)

    # Front-Right neat stack of SILVER bullion bars (2 tiers)
    # Tier 1 silver (y=19..24)
    draw_ingot(19, 19, 7, False)
    # Tier 2 silver (y=14..19)
    draw_ingot(19, 14, 7, False)
    # Angled extra silver bar behind right stack (y=11..15)
    draw_ingot(17, 10, 6, False)

    # Diagonal showcase gold bar resting at front-center of pallet (x=9..17, y=21..25)
    c.poly([(9, 23), (15, 21), (17, 23), (11, 25)], yl[4])
    c.line(9, 24, 15, 22, og[3])
    c.line(11, 25, 17, 23, og[2])

    c.shadow_under(3, 29, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming metallic specular glints
    c.px_if_opaque(9, 8, R["white"][6])
    c.px_if_opaque(10, 8, yl[5])
    c.px_if_opaque(6, 13, R["white"][6])
    c.px_if_opaque(20, 14, R["white"][6])
    c.px_if_opaque(18, 10, R["white"][6])
    c.px_if_opaque(13, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-trd-cst (3x2 = 48x32, formClass B)
# Sturdy colonial customs inspection desk piled with wax-stamped manifests, opened spice crate, and inkpot.
# ---------------------------------------------------------------------------
def make_trd_cst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    ms = R["moss"]
    st = R["steel"]
    og = R["orange"]

    # Colonial customs hardwood inspection desk on left/center (x=3..32, y=11..29)
    # 3/4 Desk top plane (y=11..18)
    c.poly([(5, 11), (31, 11), (32, 18), (3, 18)], fw[4])
    c.hline(5, 31, 11, fw[5])
    c.hline(3, 32, 18, wd[2])
    # Green baize customs inspection blotter pad
    c.poly([(8, 13), (25, 13), (26, 17), (7, 17)], ms[2])
    c.hline(8, 25, 13, ms[3])

    # Desk front apron with twin lockable drawers & turned legs (y=19..29)
    c.rect(4, 19, 31, 24, wd[3])
    c.rect(6, 20, 16, 23, wd[4])
    c.rect(19, 20, 29, 23, wd[4])
    c.px(11, 21, yl[4])  # Brass keyhole pull left
    c.px(24, 21, yl[4])  # Brass keyhole pull right
    # Four legs (front pair + rear peek)
    c.rect(4, 25, 6, 29, wd[3])
    c.vline(4, 25, 29, cd[4])
    c.rect(29, 25, 31, 29, wd[2])
    c.rect(8, 25, 9, 27, dw[2])
    c.rect(25, 25, 26, 27, dw[2])

    # Pile of cream parchment shipping manifests & dangling red wax seals on left of desk
    c.rect(6, 9, 13, 14, cr[4])
    c.rect(7, 8, 14, 13, cr[5])
    c.hline(8, 12, 10, wd[3])
    c.hline(8, 11, 12, wd[3])
    # Unrolled manifest scroll hanging slightly over front edge with crimson wax seal
    c.rect(14, 14, 20, 20, cr[5])
    c.hline(15, 19, 16, wd[3])
    c.rect(17, 18, 18, 19, rd[3])
    c.px(17, 20, rd[2])

    # Brass customs hand-stamp & cobalt inkpot with tall white feather quill (x=22..30, y=4..16)
    c.rect(21, 14, 23, 16, yl[3])
    c.px(22, 13, wd[4])  # Stamp knob
    # Inkpot
    c.rect(26, 13, 29, 16, R["navy"][3])
    c.hline(26, 29, 13, yl[4])
    # White goose-quill feather arching up-right (x=27..32, y=4..13)
    c.line(27, 12, 31, 4, R["white"][6])
    c.line(28, 10, 32, 5, R["white"][5])
    c.line(28, 8, 30, 4, R["coolwhite"][4])

    # Right side: Pried-open contraband wooden cargo crate under inspection (x=32..45, y=14..29)
    # 3/4 Open crate interior filled with golden straw, spice pouch & emerald rum bottle
    c.poly([(34, 14), (44, 14), (45, 19), (33, 19)], dw[2])
    c.rect(35, 15, 43, 18, R["straw"][3])
    c.ellipse(37, 16, 2.0, 1.5, rd[3])  # Sealed spice sack
    c.rect(40, 14, 42, 17, R["teal"][4])  # Emerald rum bottle neck
    c.px(41, 13, og[4])
    # Crate front slatted wooden box face (y=19..29)
    c.rect(33, 19, 45, 29, cd[3])
    c.frame(33, 19, 45, 29, cd[4])
    c.hline(34, 44, 23, wd[2])
    c.hline(34, 44, 26, wd[2])
    c.line(34, 20, 44, 28, cd[4])  # Diagonal crate brace
    # Iron crowbar resting across crate rim
    c.line(31, 16, 37, 13, st[4])
    c.px(31, 17, st[5])

    c.shadow_under(4, 45, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(30, 5, R["white"][6])
    c.px_if_opaque(17, 18, rd[4])
    c.px_if_opaque(22, 14, yl[5])
    c.px_if_opaque(41, 15, R["teal"][5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-trd-bll (3x2 = 48x32, formClass B)
# Rope-bound burlap trade bales of cotton and island tobacco stacked high on wooden warehouse skids.
# ---------------------------------------------------------------------------
def make_trd_bll() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["straw"]
    cr = R["cream"]
    wh = R["white"]
    ch = R["cha"]
    yl = R["yellow"]

    # Heavy warehouse wooden skid platform (x=3..44, y=25..29)
    c.poly([(5, 25), (43, 25), (44, 27), (3, 27)], cd[3])
    c.rect(3, 27, 44, 29, wd[3])
    c.hline(3, 44, 27, cd[4])
    for kx in (6, 18, 29, 40):
        c.rect(kx, 28, kx + 3, 29, dw[1])

    # 1) Bottom-Left Large Burlap Cotton Bale (x=4..24, y=13..26)
    # 3/4 Top burlap face (y=13..18) + Front face (y=18..26)
    c.poly([(6, 13), (23, 13), (24, 18), (4, 18)], cr[4])
    c.hline(6, 23, 13, cr[5])
    c.rect(4, 18, 24, 26, cr[3])
    # Woven burlap texture & shaded right edge
    for y in range(18, 27):
        for x in range(4, 25):
            if x > 20:
                c.px(x, y, st[2])
            elif (x + y) % 3 == 0:
                c.px(x, y, st[3])
    # Fluffy snow-white raw island cotton puffing from left corner seam (x=5..11, y=15..21)
    c.ellipse(8, 18, 3.2, 2.5, wh[5])
    c.ellipse(7.5, 17.5, 2.0, 1.5, wh[6])
    # Tight iron/rope cinch bands around cotton bale
    for rx in (10, 16, 21):
        c.vline(rx, 13, 26, wd[2])
        c.vline(rx + 1, 18, 26, st[4])
    # Navy stenciled trade anchor/mark on front
    c.rect(12, 20, 14, 23, R["navy"][2])

    # 2) Bottom-Right Cured Island Tobacco Leaf Bale (x=25..43, y=14..26)
    # Rich amber-brown layered dried tobacco sheaves bound in lattice twine
    c.poly([(26, 14), (41, 14), (43, 18), (25, 18)], ch[5])
    c.rect(25, 18, 43, 26, ch[3])
    for ty in range(19, 26, 2):
        c.hline(26, 42, ty, ch[4])
        c.hline(39, 42, ty, ch[2])
    # Crisscross hemp twine binding over tobacco bale
    for bx in (28, 34, 39):
        c.vline(bx, 14, 26, st[4])
    c.hline(25, 43, 21, st[4])
    c.hline(26, 42, 16, st[5])

    # 3) Upper Stacked Burlap Trade Bale straddling top (x=13..34, y=3..15)
    c.poly([(15, 3), (32, 3), (34, 8), (13, 8)], st[4])
    c.hline(15, 32, 3, cr[5])
    c.rect(13, 8, 34, 15, st[3])
    for y in range(8, 16):
        for x in range(30, 35):
            c.px(x, y, st[1])
    # Fluffy white cotton peeking at top-right corner seam
    c.ellipse(30, 8, 2.4, 1.6, wh[5])
    c.px(30, 8, wh[6])
    # Hemp rope bindings & red customs wax tag on upper bale
    for rx in (17, 23, 29):
        c.vline(rx, 3, 15, wd[2])
        c.px(rx, 5, yl[4])
    c.hline(13, 34, 11, wd[2])
    c.rect(20, 10, 21, 12, R["red"][3])

    c.shadow_under(3, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(7, 17, wh[6])
    c.px_if_opaque(20, 10, R["red"][4])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-trd-crt (2x2 = 32x32, formClass B)
# Two-wheeled wooden warehouse hand truck tilted with painted porcelain tea chests.
# ---------------------------------------------------------------------------
def make_trd_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]

    # Rear iron-rimmed wheel peeking behind tilted frame (cx=14, cy=22, r=3.5)
    c.ellipse(14, 22, 3.5, 3.5, st[2])
    c.ellipse(14, 22, 2.2, 2.2, wd[2])

    # Back diagonal hand-truck rail & curved top handle (x=10..26, y=4..23)
    c.line(10, 22, 23, 5, wd[3])
    c.line(23, 5, 26, 4, cd[4])

    # Iron nose toe-plate under bottom chest (x=3..13, y=23..28)
    c.poly([(3, 25), (10, 28), (13, 26), (6, 23)], st[3])
    c.line(3, 25, 10, 28, st[5])

    # Lower 3/4 Blue-and-White Porcelain Export Tea Chest tilted on truck (x=5..20, y=13..26)
    c.poly([(5, 17), (13, 13), (20, 16), (12, 20)], cw[5])  # Top lid plane
    c.poly([(5, 17), (12, 20), (12, 26), (5, 23)], cw[4])   # Left-front face
    c.poly([(12, 20), (20, 16), (20, 22), (12, 26)], cw[2]) # Right-front face
    # Hand-painted cobalt blue porcelain wave & blossom motifs + lead-brass corner edging
    c.line(5, 17, 12, 20, cd[4])
    c.vline(12, 20, 26, cd[3])
    c.px(7, 20, bl[3])
    c.px(8, 21, bl[4])
    c.px(9, 20, bl[3])
    c.px(15, 20, bl[2])
    c.px(16, 19, bl[3])
    c.px(9, 16, bl[3])
    c.px(13, 16, bl[4])
    # Brass corner brackets on lower chest
    for bx, by in ((5, 18), (12, 21), (12, 25)):
        c.px(bx, by, yl[4])

    # Upper smaller Teal-and-Gold Painted Spice/Tea Chest stacked above (x=9..22, y=6..17)
    c.poly([(9, 10), (16, 6), (22, 9), (15, 13)], tl[4])
    c.poly([(9, 10), (15, 13), (15, 17), (9, 14)], tl[3])
    c.poly([(15, 13), (22, 9), (22, 13), (15, 17)], tl[1])
    # Red shipping seal & gold trim
    c.px(12, 13, rd[3])
    c.px(18, 12, yl[4])
    c.line(12, 8, 18, 15, R["straw"][4])  # Rope lashing holding chests to frame

    # Front diagonal oak rail & curved grip handle (x=12..29, y=6..26)
    c.line(12, 26, 25, 8, cd[5])
    c.line(13, 26, 26, 8, wd[3])
    c.line(25, 8, 29, 7, cd[5])
    c.line(26, 9, 29, 8, wd[3])
    # Support axle leg bracket
    c.line(17, 20, 20, 25, st[2])

    # Foreground spoked wooden wheel with iron tire (cx=20, cy=25, r=4.2)
    c.ellipse(20, 25, 4.2, 4.2, st[2])
    c.ellipse(20, 25, 3.2, 3.2, cd[4])
    c.ellipse(20, 25, 2.1, 2.1, dw[1])
    c.hline(17, 23, 25, cd[4])
    c.vline(20, 22, 28, cd[4])
    c.px(20, 25, yl[4])

    c.shadow_under(4, 25, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(20, 25, yl[5])
    c.px_if_opaque(11, 16, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-trd-shf (3x3 = 48x48, formClass B)
# Floor-to-ceiling dark-oak distillery bottle shelf glistening with amber, emerald, and gold-labeled rum bottles.
# ---------------------------------------------------------------------------
def make_trd_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    tl = R["teal"]
    rd = R["red"]
    cr = R["cream"]
    nv = R["navy"]

    # 3/4 Top cornice board of tall dark-oak distillery rack (x=4..43, y=3..8)
    c.poly([(6, 3), (41, 3), (43, 6), (4, 6)], wd[4])
    c.hline(6, 41, 3, cd[4])
    c.rect(4, 6, 43, 8, wd[2])
    c.hline(4, 43, 7, cd[3])

    # Deep recessed dark-oak planked back wall (x=6..41, y=9..40)
    c.rect(6, 9, 41, 40, dw[1])
    for vx in range(10, 40, 5):
        c.vline(vx, 9, 40, dw[0])

    # Center vertical divider post & heavy side stiles
    c.rect(23, 9, 24, 39, wd[2])

    # Three sturdy horizontal oak shelves (y=17..18, y=28..29, y=39..44 base plinth)
    for sy in (17, 28):
        c.hline(7, 40, sy - 1, dw[3])  # Visible 3/4 inner shelf depth
        c.rect(6, 0 + sy, 41, sy + 1, wd[3])
        c.hline(6, 41, sy, cd[4])

    # Base cabinet plinth with twin low drawers (y=39..44)
    c.rect(4, 39, 43, 44, wd[2])
    c.hline(4, 43, 39, cd[4])
    c.rect(8, 41, 21, 43, wd[3])
    c.rect(26, 41, 39, 43, wd[3])
    c.px(14, 42, yl[4])
    c.px(32, 42, yl[4])

    def draw_bottle(bx: int, y_base: int, h_b: int, glass_r: list[RGBA], wax_col: RGBA, label: bool = True) -> None:
        # Bottle body (3px wide) + narrow neck (1-2px wide)
        body_top = y_base - h_b + 3
        c.rect(bx, body_top, bx + 2, y_base, glass_r[2])
        c.vline(bx, body_top, y_base, glass_r[4])
        c.vline(bx + 1, body_top, y_base, glass_r[3])
        c.vline(bx + 1, y_base - h_b + 1, body_top - 1, glass_r[3])
        c.px(bx + 1, y_base - h_b, wax_col)  # Cork / wax seal
        if label and h_b >= 6:
            c.rect(bx, y_base - 3, bx + 1, y_base - 2, cr[5])
            c.px(bx + 2, y_base - 3, yl[3])

    # Shelf 1 (top, y_base=16): Spiced amber & emerald reserve rum bottles
    draw_bottle(8, 16, 7, og, rd[3])
    draw_bottle(12, 16, 6, gn, yl[4])
    draw_bottle(16, 16, 7, og, rd[3])
    draw_bottle(20, 16, 5, tl, cr[4], False)
    draw_bottle(26, 16, 7, gn, rd[3])
    draw_bottle(30, 16, 7, og, yl[4])
    draw_bottle(34, 16, 6, R["aka"], cr[4])
    draw_bottle(38, 16, 7, gn, rd[3])

    # Shelf 2 (middle, y_base=27): Squat blackstrap rum flagons & wicker-wrapped demijohns
    # Left compartment: 2 bottles + bulbous wicker demijohn
    draw_bottle(8, 27, 7, nv, rd[4])
    draw_bottle(12, 27, 8, og, yl[4])
    # Wicker-basketed glass carboy (x=16..21, y=20..27)
    c.ellipse(18.5, 24.5, 2.8, 2.8, R["straw"][3])
    c.ellipse(18.5, 22.5, 2.2, 1.5, tl[3])
    c.px(18, 20, tl[4])
    c.px(18, 19, og[4])
    # Right compartment: Ruby & golden aged rum bottles
    draw_bottle(26, 27, 8, rd, yl[4])
    draw_bottle(30, 27, 7, og, rd[3])
    draw_bottle(34, 27, 8, tl, yl[4])
    draw_bottle(38, 27, 6, nv, cr[5])

    # Shelf 3 (bottom, y_base=38): Twin horizontal oak aging casks on left + bottles on right
    for cx0 in (8, 16):
        c.ellipse(cx0 + 3, 34, 3.2, 3.2, wd[3])
        c.ellipse(cx0 + 3, 34, 2.3, 2.3, cd[4])
        c.rect(cx0 + 1, 37, cx0 + 5, 38, dw[2])
        c.px(cx0 + 3, 34, yl[4])  # Brass tap spigot
    draw_bottle(26, 38, 8, og, rd[3])
    draw_bottle(30, 38, 7, gn, yl[4])
    draw_bottle(34, 38, 8, rd, yl[4])
    draw_bottle(38, 38, 7, og, cr[5])

    # Outer heavy oak vertical stiles (x=4..6 and x=41..43, y=6..44)
    c.rect(4, 6, 6, 44, wd[3])
    c.vline(4, 6, 44, cd[4])
    c.rect(41, 6, 43, 44, wd[2])
    c.vline(41, 6, 44, wd[4])

    c.shadow_under(4, 43, 45, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glass bottle shoulder gleams
    for gx, gy in ((8, 12), (16, 12), (26, 12), (30, 12), (12, 22), (18, 22), (26, 22), (26, 33), (34, 33)):
        c.px_if_opaque(gx, gy, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-trd-sgn (2x2 = 32x32, formClass B, hang=True)
# Ornate painted wooden merchant guild wall plaque displaying golden balance scales over an anchor.
# ---------------------------------------------------------------------------
def make_trd_sgn() -> Canvas:
    c = Canvas(2, 2)  # 32x32, hang: true (wall-mounted plaque, no ground floor shadow)
    ink = R["ink"][0]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    st = R["steel"]

    # Top wrought-iron wall mounting rings & brackets (y=2..5)
    for mx in (9, 22):
        c.rect(mx, 2, mx + 1, 5, st[3])
        c.px(mx, 2, st[5])

    # Ornate carved Baroque/Colonial heraldic wooden shield plaque (x=4..27, y=5..28)
    # Outer gilded bronze & carved mahogany bevel
    shield_outer = [(7, 5), (24, 5), (27, 8), (27, 18), (22, 25), (16, 28), (15, 28), (9, 25), (4, 18), (4, 8)]
    shield_mid = [(8, 6), (23, 6), (26, 9), (26, 18), (21, 24), (16, 27), (15, 27), (10, 24), (5, 18), (5, 9)]
    shield_field = [(9, 7), (22, 7), (24, 10), (24, 18), (20, 23), (16, 25), (15, 25), (11, 23), (7, 18), (7, 10)]

    c.poly(shield_outer, ch[3])
    c.poly(shield_mid, yl[3])
    c.hline(8, 23, 6, yl[5])
    c.vline(5, 9, 17, yl[4])
    c.poly(shield_field, nv[2])
    # Subtle top-left royal blue sheen on painted field
    for y in range(8, 17):
        for x in range(8, 16):
            if c.get_alpha(x, y) == 255 and (x + y < 24):
                c.px(x, y, nv[3])
    # Decorative side scroll ears
    c.rect(3, 10, 4, 14, ch[5])
    c.rect(27, 10, 28, 14, ch[3])
    c.px(3, 10, yl[4])
    c.px(28, 10, yl[3])

    # Embossed Golden Admiralty Anchor (center x=15..16, y=8..24)
    # Anchor top ring
    c.frame(14, 8, 17, 10, yl[4])
    c.px(15, 9, nv[2])
    c.px(16, 9, nv[2])
    # Anchor vertical shank
    c.rect(15, 11, 16, 23, yl[4])
    c.vline(16, 11, 23, og[3])
    # Curved anchor arms & pointed flukes at bottom (x=10..21, y=20..24)
    c.line(10, 20, 15, 24, yl[4])
    c.line(11, 20, 15, 23, yl[5])
    c.line(21, 20, 16, 24, og[3])
    c.line(20, 20, 16, 23, yl[4])
    c.px(10, 19, yl[5])
    c.px(21, 19, yl[4])

    # Superimposed Golden Merchant Balance Scales across anchor stock (x=8..23, y=12..19)
    c.hline(8, 23, 12, yl[5])
    c.hline(9, 22, 13, og[3])
    # Left balance pan & chains (cx=9.5, y=13..18)
    c.vline(8, 13, 17, yl[3])
    c.vline(11, 13, 17, yl[3])
    c.hline(8, 11, 17, yl[5])
    c.hline(9, 10, 18, og[4])
    # Right balance pan & chains (cx=21.5, y=13..18)
    c.vline(20, 13, 17, yl[3])
    c.vline(23, 13, 17, yl[3])
    c.hline(20, 23, 17, yl[4])
    c.hline(21, 22, 18, og[3])

    # Turquoise jewel cabochons at top corners of plaque
    c.px(9, 8, tl[4])
    c.px(22, 8, tl[4])

    c.outline_silhouette(ink)

    # Crisp gilded emblem specular glints
    c.px_if_opaque(15, 8, R["white"][6])
    c.px_if_opaque(15, 12, R["white"][6])
    c.px_if_opaque(9, 17, yl[5])
    c.px_if_opaque(21, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-trd-cne (2x2 = 32x32, formClass B)
# Upright tied sheaf of tall green jointed island sugarcane stalks with leafy tops.
# ---------------------------------------------------------------------------
def make_trd_cne() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    gn = R["green"]
    fl = R["foliage"]
    md = R["midori"]
    yl = R["yellow"]
    st = R["straw"]
    cr = R["cream"]
    ak = R["aka"]

    # Back layer arching tropical cane leaves (y=2..14)
    back_leaves = [
        [(15, 11), (8, 4), (4, 6)],
        [(16, 11), (23, 4), (27, 6)],
        [(15, 10), (12, 2), (10, 4)],
        [(17, 10), (20, 2), (22, 4)],
    ]
    for pts in back_leaves:
        c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], fl[3])
        c.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], fl[2])

    # Standing bundled sheaf of 7 thick jointed sugarcane stalks (splayed base y=28, cinched waist y=19, top y=10)
    stalk_specs = [
        # (x_top, x_waist, x_base, ramp, shade_main)
        (10, 11, 8, gn, 3),
        (12, 12, 10, md, 5),
        (14, 14, 13, gn, 4),
        (16, 16, 16, ak, 4),  # Island purple-red ribbon cane stalk for authentic variety
        (18, 18, 19, gn, 4),
        (20, 19, 21, md, 4),
        (21, 20, 23, gn, 2),
    ]
    for xt, xw, xb, sr, sh in stalk_specs:
        c.line(xt, 10, xw, 19, sr[sh])
        c.line(xt + 1, 10, xw + 1, 19, sr[max(1, sh - 1)])
        c.line(xw, 19, xb, 28, sr[sh])
        c.line(xw + 1, 19, xb + 1, 28, sr[max(1, sh - 1)])
        # Pale juicy machete-cut pith visible at bottom stalk tips
        c.px(xb, 28, cr[5])

    # Distinct bamboo-like pale cane nodes every 4px along stalks
    for ny in (13, 16, 23, 26):
        for nx in range(10, 22, 2):
            if c.get_alpha(nx, ny) == 255:
                c.px(nx, ny, yl[4])

    #Lush foreground sword-leaf blades fanning out from top of sheaf (y=3..13)
    front_leaves = [
        ((12, 11), (6, 7), (3, 10), gn[4], gn[5]),
        ((14, 10), (9, 3), (6, 4), gn[5], yl[4]),
        ((16, 10), (16, 2), (15, 5), gn[5], fl[5]),
        ((18, 10), (22, 3), (26, 5), gn[4], gn[5]),
        ((19, 11), (25, 8), (28, 11), fl[4], gn[4]),
    ]
    for (x0, y0), (x1, y1), (x2, y2), col_a, col_b in front_leaves:
        c.line(x0, y0, x1, y1, col_b)
        c.line(x0, y0 + 1, x1, y1 + 1, col_a)
        c.line(x1, y1, x2, y2, col_a)

    # Double-wrapped braided hemp rope cinching the sheaf waist (x=10..21, y=18..20)
    c.hline(11, 20, 18, st[5])
    c.hline(10, 21, 19, st[3])
    c.hline(11, 20, 20, R["wood"][3])
    # Knot & dangling rope tails at center
    c.rect(15, 18, 16, 20, st[4])
    c.px(14, 21, st[4])
    c.px(17, 21, st[3])

    # Two freshly harvested short cane stalks lying horizontally in foreground right (x=15..27, y=27..29)
    c.hline(15, 26, 28, gn[4])
    c.hline(16, 27, 29, gn[3])
    c.px(15, 28, cr[6])
    c.px(16, 29, cr[5])
    c.px(20, 28, yl[4])
    c.px(24, 28, yl[4])

    c.shadow_under(7, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(16, 3, yl[5])
    c.px_if_opaque(15, 19, st[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-trd-stl", 3, 3, "Class B", make_trd_stl),
    ("pi-w03-trd-prs", 3, 2, "Class B", make_trd_prs),
    ("pi-w03-trd-bnk", 4, 2, "Class B", make_trd_bnk),
    ("pi-w03-trd-bln", 2, 2, "Class B", make_trd_bln),
    ("pi-w03-trd-cst", 3, 2, "Class B", make_trd_cst),
    ("pi-w03-trd-bll", 3, 2, "Class B", make_trd_bll),
    ("pi-w03-trd-crt", 2, 2, "Class B", make_trd_crt),
    ("pi-w03-trd-shf", 3, 3, "Class B", make_trd_shf),
    ("pi-w03-trd-sgn", 2, 2, "Class B (hang)", make_trd_sgn),
    ("pi-w03-trd-cne", 2, 2, "Class B", make_trd_cne),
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b05 Port Trade, Bank, Customs & Rum Distillery (4x QA | pirate-isles.json)",
        fill=(235, 240, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(68, 86, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 88, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 88, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 126, 150, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(108, 132, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 184, 204, 255))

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

    verify_against_catalog("pi03_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
